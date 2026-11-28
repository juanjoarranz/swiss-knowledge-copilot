import { fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import App from "./App";

const question = "What does the oversight section say?";
const quote = "Un comité assure le suivi.";
const url = "https://example.org/charter.pdf";

const citation = {
  citation_id: "S1",
  quote,
  title: "Example oversight charter",
  publisher: "Example public authority",
  canonical_url: url,
  locator: "example-charter#oversight",
  language: "fr" as const,
  authority: "unofficial_translation",
  source_version: "2025 edition",
  source_date_kind: "published",
  source_date_value: "2025",
  source_date_precision: "year",
  pdf_page_start: 3,
  pdf_page_end: 4,
};

const complete = {
  status: "complete",
  language: "en",
  caveats: [],
  needs_legal_disclaimer: false,
  claims: [
    { text: "A committee monitors implementation.", citations: [citation] },
  ],
};

function mockFetch() {
  const fetchMock = vi.fn<typeof fetch>();
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}

function submit(value = question, language: "en" | "fr" = "en") {
  fireEvent.change(screen.getByRole("combobox"), {
    target: { value: language },
  });
  fireEvent.change(screen.getByRole("textbox"), { target: { value } });
  fireEvent.click(
    screen.getByRole("button", {
      name: language === "en" ? "Get answer" : "Obtenir une réponse",
    }),
  );
}

afterEach(() => {
  vi.unstubAllGlobals();
  window.localStorage.clear();
  delete document.documentElement.dataset.theme;
});

describe("Public demo", () => {
  it("shows a single question form, the frozen snapshot date, and both notices", () => {
    render(<App />);

    expect(screen.getByRole("textbox", { name: "Question" })).toBeRequired();
    const select = screen.getByRole("combobox", { name: "Language" });
    expect(select).toHaveValue("en");
    expect(within(select).getByRole("option", { name: "English" })).toHaveValue(
      "en",
    );
    expect(
      within(select).getByRole("option", { name: "Français" }),
    ).toHaveValue("fr");
    expect(screen.getByText(/2026-09-04/)).toBeInTheDocument();
    expect(screen.getByText(/not legal advice/i)).toBeInTheDocument();
    expect(
      screen.getByText(/personal and confidential information/i),
    ).toBeInTheDocument();
  });

  it("starts in light theme by default, persists theme choice in localStorage, and fills example questions without submitting", () => {
    const fetchMock = mockFetch();
    const { unmount } = render(<App />);

    const main = screen.getByRole("main");
    expect(main).toHaveAttribute("data-theme", "light");
    expect(document.documentElement.dataset.theme).toBe("light");

    const toggle = screen.getByRole("button", { name: "Switch to dark theme" });
    fireEvent.click(toggle);

    expect(main).toHaveAttribute("data-theme", "dark");
    expect(document.documentElement.dataset.theme).toBe("dark");
    expect(window.localStorage.getItem("skc-theme")).toBe("dark");

    const exampleText =
      "What minimum information must a controller provide when collecting personal data under the FADP?";
    fireEvent.click(screen.getByRole("button", { name: exampleText }));
    expect(screen.getByRole("textbox", { name: "Question" })).toHaveValue(
      exampleText,
    );
    expect(fetchMock).not.toHaveBeenCalled();

    unmount();

    // Re-mounting restores saved dark preference from localStorage
    render(<App />);
    expect(screen.getByRole("main")).toHaveAttribute("data-theme", "dark");
    expect(
      screen.getByRole("button", { name: "Switch to light theme" }),
    ).toBeInTheDocument();
  });

  it("keeps the About & RAG overview collapsed by default, opens on click with storage-agnostic embedding wording, and collapses on submit", async () => {
    mockFetch().mockResolvedValue(Response.json(complete));
    render(<App />);

    const aboutBtn = screen.getByRole("button", { name: /About & RAG/i });
    expect(aboutBtn).toHaveAttribute("aria-expanded", "false");
    expect(
      screen.queryByText(/Hybrid Retrieval \+ Rerank/i),
    ).not.toBeInTheDocument();

    fireEvent.click(aboutBtn);
    expect(aboutBtn).toHaveAttribute("aria-expanded", "true");
    expect(screen.getByText(/dense embedding vectors/i)).toBeInTheDocument();
    expect(screen.queryByText(/FAISS/i)).not.toBeInTheDocument();
    expect(screen.getByText("Swiss FADP (SR 235.1)")).toBeInTheDocument();

    submit();
    expect(
      await screen.findByRole("heading", { name: "Complete answer" }),
    ).toBeInTheDocument();
    expect(aboutBtn).toHaveAttribute("aria-expanded", "false");
    expect(
      screen.queryByText(/dense embedding vectors/i),
    ).not.toBeInTheDocument();
  });

  it("sends only the question and language, then shows the clean answer and deduplicated source", async () => {
    const fetchMock = mockFetch().mockResolvedValue(Response.json(complete));
    render(<App />);
    submit(`  ${question}  `);

    expect(
      await screen.findByRole("heading", { name: "Complete answer" }),
    ).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledTimes(1);
    const [path, request] = fetchMock.mock.calls[0];
    expect(path).toBe("/api/answer");
    expect(request?.method).toBe("POST");
    expect(JSON.parse(String(request?.body))).toEqual({
      question,
      language: "en",
    });

    expect(screen.getByText(complete.claims[0].text)).toBeInTheDocument();
    expect(screen.getByText(quote, { exact: false })).toBeInTheDocument();

    // Example questions collapse automatically after submitting a question and can be reopened
    const showExamplesBtn = screen.getByRole("button", {
      name: /Show example questions \(3\)/i,
    });
    expect(showExamplesBtn).toHaveAttribute("aria-expanded", "false");
    fireEvent.click(showExamplesBtn);
    expect(
      screen.getByRole("button", { name: /Hide example questions/i }),
    ).toHaveAttribute("aria-expanded", "true");

    const link = screen.getByRole("link", { name: citation.title });
    expect(link).toHaveAttribute("href", url);
    const sourceCard = link.closest("article");
    expect(sourceCard).not.toBeNull();

    const scopedSource = within(sourceCard as HTMLElement);
    expect(
      scopedSource.getByText(/Example public authority/),
    ).toBeInTheDocument();
    expect(
      scopedSource.getByText("example-charter#oversight"),
    ).toBeInTheDocument();
    expect(
      scopedSource.getByText(/unofficial translation/i),
    ).toBeInTheDocument();
    expect(scopedSource.getByText(/2025 edition/)).toBeInTheDocument();
    expect(scopedSource.getByText(/published.*2025/i)).toBeInTheDocument();
    expect(scopedSource.getByText(/pages?.*3\s*[-–]\s*4/i)).toBeInTheDocument();
  });

  it("deduplicates shared sources across claims, numbers them sequentially by appearance, and supports filtering and collapsing quotes", async () => {
    const fadpBase = {
      citation_id: "S8",
      title: "Federal Act on Data Protection (SR 235.1)",
      publisher: "Swiss Confederation (fedlex)",
      canonical_url: "https://www.fedlex.admin.ch/eli/cc/2022/491/en",
      locator: "fadp#art-19",
      language: "en" as const,
      authority: "unofficial translation (fedlex)",
      source_version: "in force 2023-09-01",
      source_date_kind: "in_force",
      source_date_value: "2023-09-01",
      source_date_precision: "day",
      pdf_page_start: 8,
      pdf_page_end: 9,
    };
    const dpoBase = {
      ...fadpBase,
      citation_id: "S5",
      title: "Ordinance on Data Protection (SR 235.11)",
      publisher: "Swiss Federal Council (fedlex)",
      canonical_url: "https://www.fedlex.admin.ch/eli/cc/2022/568/en",
      locator: "dpo#art-13",
      pdf_page_start: 7,
      pdf_page_end: 7,
    };

    mockFetch().mockResolvedValue(
      Response.json({
        status: "complete",
        language: "en",
        caveats: [],
        needs_legal_disclaimer: false,
        claims: [
          {
            text: "Controller must disclose identity, purpose, and recipients.",
            citations: [
              {
                ...fadpBase,
                quote: "the controller's identity and contact details;",
              },
              { ...fadpBase, quote: "the purpose of processing;" },
            ],
          },
          {
            text: "Information must be provided within one month for indirect collection.",
            citations: [
              {
                ...fadpBase,
                quote: "at the latest one month after receiving the data.",
              },
            ],
          },
          {
            text: "Information must be transparent and easily accessible.",
            citations: [
              {
                ...dpoBase,
                quote: "in a precise, transparent, comprehensible form.",
              },
            ],
          },
        ],
      }),
    );

    render(<App />);
    submit("What minimum information must a controller provide?");

    expect(
      await screen.findByRole("heading", {
        name: "Supporting sources & verbatim evidence (2)",
      }),
    ).toBeInTheDocument();

    // Source S1 is rendered once even though it backs two claims with three quotes
    expect(
      screen.getAllByRole("link", {
        name: "Federal Act on Data Protection (SR 235.1)",
      }),
    ).toHaveLength(1);

    // Effective date is shown once without repeating 'in force 2023-09-01' twice in S1
    const s1Card = screen
      .getByRole("link", { name: "Federal Act on Data Protection (SR 235.1)" })
      .closest("article") as HTMLElement;
    expect(s1Card).toHaveAttribute("data-citation-id", "S8");
    expect(within(s1Card).getByText("[S1]")).toBeInTheDocument();
    expect(within(s1Card).getAllByText(/2023-09-01/)).toHaveLength(1);
    expect(
      within(s1Card).getByText("Supports: Point 1, Point 2"),
    ).toBeInTheDocument();

    const initialS2Card = screen
      .getByRole("link", { name: "Ordinance on Data Protection (SR 235.11)" })
      .closest("article") as HTMLElement;
    expect(initialS2Card).toHaveAttribute("data-citation-id", "S5");
    expect(within(initialS2Card).getByText("[S2]")).toBeInTheDocument();
    expect(screen.queryByText("[S8]")).not.toBeInTheDocument();
    expect(screen.queryByText("[S5]")).not.toBeInTheDocument();

    // Filter down to Point 3 -> only S2 remains visible
    fireEvent.click(screen.getByRole("button", { name: "Point 3 (1)" }));
    expect(
      screen.queryByRole("link", {
        name: "Federal Act on Data Protection (SR 235.1)",
      }),
    ).not.toBeInTheDocument();
    expect(
      screen.getByRole("link", {
        name: "Ordinance on Data Protection (SR 235.11)",
      }),
    ).toBeInTheDocument();

    // Clear filter and test collapsing S2 quotes
    fireEvent.click(screen.getByRole("button", { name: "All quotes (4)" }));
    const s2Card = screen
      .getByRole("link", { name: "Ordinance on Data Protection (SR 235.11)" })
      .closest("article") as HTMLElement;
    fireEvent.click(
      within(s2Card).getByRole("button", { name: "Collapse quotes" }),
    );
    expect(
      screen.queryByText("in a precise, transparent, comprehensible form."),
    ).not.toBeInTheDocument();
    fireEvent.click(
      within(s2Card).getByRole("button", { name: "Expand quotes (1)" }),
    );
    expect(
      screen.getByText("in a precise, transparent, comprehensible form."),
    ).toBeInTheDocument();
  });

  it("shows a French partial answer and identifies its unsupported part and caveats", async () => {
    const text = "Un comité assure le suivi de la mise en œuvre.";
    const unsupported = "Le montant exact du budget annuel";
    const caveat = "La charte citée ne concerne que la Ville de Genève.";
    const fetchMock = mockFetch().mockResolvedValue(
      Response.json({
        ...complete,
        status: "partial",
        language: "fr",
        caveats: [caveat],
        claims: [{ text, citations: [citation] }],
        unsupported_parts: [unsupported],
      }),
    );
    render(<App />);
    submit("Que prévoit la charte ?", "fr");

    expect(
      await screen.findByRole("heading", { name: "Réponse partielle" }),
    ).toBeInTheDocument();
    expect(screen.getByText(text)).toBeInTheDocument();
    expect(
      screen.getByRole("heading", { name: "Éléments non étayés" }),
    ).toBeInTheDocument();
    expect(screen.getByText(unsupported)).toBeInTheDocument();
    expect(
      screen.getByRole("heading", { name: "Réserves" }),
    ).toBeInTheDocument();
    expect(screen.getByText(caveat)).toBeInTheDocument();
    expect(screen.getByText(/Traduction non officielle/)).toBeInTheDocument();
    expect(JSON.parse(String(fetchMock.mock.calls[0][1]?.body)).language).toBe(
      "fr",
    );
  });

  it("shows an abstention reason without claims or citations and renders legal disclaimer when flagged", async () => {
    const reason =
      "The retrieved evidence is insufficient to answer the question.";
    mockFetch().mockResolvedValue(
      Response.json({
        status: "abstention",
        language: "en",
        caveats: [],
        needs_legal_disclaimer: true,
        abstention_reason: reason,
      }),
    );
    render(<App />);
    submit();

    expect(
      await screen.findByRole("heading", { name: "Abstention" }),
    ).toBeInTheDocument();
    expect(screen.getByText(reason)).toBeInTheDocument();
    expect(
      screen.getByText(
        /Informational notice: this answer is based on the frozen Corpus/i,
      ),
    ).toBeInTheDocument();
    expect(
      screen.queryByRole("link", { name: citation.title }),
    ).not.toBeInTheDocument();
  });

  it("clears the previous result and disables submission while a request is pending", async () => {
    const fetchMock = mockFetch()
      .mockResolvedValueOnce(Response.json(complete))
      .mockImplementationOnce(() => new Promise<Response>(() => {}));
    render(<App />);
    submit();

    expect(
      await screen.findByText(complete.claims[0].text),
    ).toBeInTheDocument();
    submit("What does the charter say about assessment?");

    const button = screen.getByRole("button", { name: "Get answer" });
    expect(screen.getByRole("status")).toBeInTheDocument();
    expect(button).toBeDisabled();
    expect(screen.queryByText(complete.claims[0].text)).not.toBeInTheDocument();
    expect(
      screen.queryByRole("link", { name: citation.title }),
    ).not.toBeInTheDocument();

    fireEvent.click(button);
    expect(fetchMock).toHaveBeenCalledTimes(2);
  });

  it.each([
    [413, "request_too_large", /too large/i],
    [422, "invalid_request", /invalid/i],
    [429, "quota_exhausted", /limit/i],
    [502, "invalid_upstream_answer", /verify/i],
    [503, "service_unavailable", /unavailable/i],
    [504, "dependency_timeout", /timed out/i],
  ] as const)(
    "shows safe text and the request ID for HTTP %s",
    async (status, code, message) => {
      mockFetch().mockResolvedValue(
        Response.json(
          {
            error: { code, request_id: "demo-request-001" },
            detail: "Sensitive provider diagnostic",
          },
          { status },
        ),
      );
      render(<App />);
      submit();

      const alert = await screen.findByRole("alert");
      expect(alert).toHaveTextContent(message);
      expect(alert).toHaveTextContent("demo-request-001");
      expect(alert).not.toHaveTextContent("Sensitive provider diagnostic");
      expect(
        screen.queryByRole("heading", { name: "Complete answer" }),
      ).not.toBeInTheDocument();
    },
  );

  it("localizes a transport error in French", async () => {
    mockFetch().mockRejectedValue(
      new TypeError("Sensitive transport diagnostic"),
    );
    render(<App />);
    submit("Que prévoit la charte ?", "fr");

    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent(/connexion/i);
    expect(alert).not.toHaveTextContent("Sensitive transport diagnostic");
  });

  it.each([
    ["invalid JSON", () => new Response("{")],
    [
      "a citation missing its locator",
      () => {
        const incompleteCitation = { ...citation, locator: undefined };
        return Response.json({
          ...complete,
          claims: [{ ...complete.claims[0], citations: [incompleteCitation] }],
        });
      },
    ],
  ] as const)(
    "handles a successful HTTP status with %s",
    async (_label, makeResponse) => {
      mockFetch().mockResolvedValue(makeResponse());
      render(<App />);
      submit();

      expect(await screen.findByRole("alert")).toBeInTheDocument();
      expect(
        screen.queryByText(complete.claims[0].text),
      ).not.toBeInTheDocument();
      expect(
        screen.queryByRole("link", { name: citation.title }),
      ).not.toBeInTheDocument();
    },
  );
});

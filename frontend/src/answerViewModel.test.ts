import { describe, expect, it } from "vitest";
import type { Citation, Claim } from "./api";
import {
  buildNormalizedAnswerModel,
  buildVersionAndDateItems,
} from "./answerViewModel";

function makeCitation(overrides: Partial<Citation> = {}): Citation {
  return {
    citation_id: "S1",
    quote: "it shall provide the following information as a minimum:",
    title: "Federal Act on Data Protection (SR 235.1)",
    publisher: "Swiss Confederation (fedlex)",
    canonical_url: "https://www.fedlex.admin.ch/eli/cc/2022/491/en",
    locator: "fadp#art-19",
    authority: "unofficial translation (fedlex)",
    source_version: "in force 2023-09-01",
    source_date_kind: "in_force",
    source_date_value: "2023-09-01",
    source_date_precision: "day",
    language: "en",
    pdf_page_start: 8,
    pdf_page_end: 9,
    ...overrides,
  };
}

describe("buildNormalizedAnswerModel", () => {
  it("deduplicates repeated Corpus sources across multiple claims while preserving per-point quotes and sequential display IDs", () => {
    const fadpBase = makeCitation({
      citation_id: "S8",
    });
    const dpoBase = makeCitation({
      citation_id: "S5",
      title: "Ordinance on Data Protection (SR 235.11)",
      publisher: "Swiss Federal Council (fedlex)",
      canonical_url: "https://www.fedlex.admin.ch/eli/cc/2022/568/en",
      locator: "dpo#art-13",
      pdf_page_start: 7,
      pdf_page_end: 7,
    });

    const claims: Claim[] = [
      {
        text: "Minimum identity, purpose, and recipient disclosures.",
        citations: [
          {
            ...fadpBase,
            quote: "it shall provide the following information as a minimum:",
          },
          {
            ...fadpBase,
            quote: "the controller's identity and contact details;",
          },
        ],
      },
      {
        text: "Indirect collection categories and one-month deadline.",
        citations: [
          {
            ...fadpBase,
            quote: "at the latest one month after receiving the data.",
          },
        ],
      },
      {
        text: "Precise, transparent, comprehensible and easily accessible form.",
        citations: [
          {
            ...dpoBase,
            quote:
              "in a precise, transparent, comprehensible and easily accessible form.",
          },
        ],
      },
    ];

    const model = buildNormalizedAnswerModel(claims, "en");

    expect(model.totalQuoteCount).toBe(4);
    expect(model.sources).toHaveLength(2);

    expect(model.claims[0].claimNumber).toBe(1);
    expect(model.claims[0].sourceRefs).toEqual([
      {
        citationId: "S8",
        displayId: "S1",
        locator: "fadp#art-19",
        quoteCount: 2,
      },
    ]);
    expect(model.claims[2].sourceRefs).toEqual([
      {
        citationId: "S5",
        displayId: "S2",
        locator: "dpo#art-13",
        quoteCount: 1,
      },
    ]);

    const [fadpSource, dpoSource] = model.sources;
    expect(fadpSource.citationId).toBe("S8");
    expect(fadpSource.displayId).toBe("S1");
    expect(fadpSource.supportedClaimNumbers).toEqual([1, 2]);
    expect(fadpSource.totalQuoteCount).toBe(3);
    expect(fadpSource.evidenceByClaim).toEqual([
      {
        claimNumber: 1,
        quotes: [
          "it shall provide the following information as a minimum:",
          "the controller's identity and contact details;",
        ],
      },
      {
        claimNumber: 2,
        quotes: ["at the latest one month after receiving the data."],
      },
    ]);

    expect(dpoSource.citationId).toBe("S5");
    expect(dpoSource.displayId).toBe("S2");
    expect(dpoSource.supportedClaimNumbers).toEqual([3]);
    expect(dpoSource.totalQuoteCount).toBe(1);
  });

  it("removes duplicate date text when source_version repeats source_date_kind and value", () => {
    expect(
      buildVersionAndDateItems(
        {
          source_version: "in force 2023-09-01",
          source_date_kind: "in_force",
          source_date_value: "2023-09-01",
          source_date_precision: "day",
        },
        "en",
      ),
    ).toEqual(["In force: 2023-09-01"]);

    expect(
      buildVersionAndDateItems(
        {
          source_version: "OECD/LEGAL-0449, amended 2024-05-03",
          source_date_kind: "amended",
          source_date_value: "2024-05-03",
          source_date_precision: "day",
        },
        "en",
      ),
    ).toEqual(["OECD/LEGAL-0449", "Amended: 2024-05-03"]);

    expect(
      buildVersionAndDateItems(
        {
          source_version: "2025",
          source_date_kind: "unspecified",
          source_date_value: "2025",
          source_date_precision: "year",
        },
        "fr",
      ),
    ).toEqual(["Date de la source : 2025 (précision à l’année)"]);

    expect(
      buildVersionAndDateItems(
        {
          source_version: "2025 edition",
          source_date_kind: "published",
          source_date_value: "2025",
          source_date_precision: "year",
        },
        "en",
      ),
    ).toEqual(["2025 edition", "Published: 2025 (year precision)"]);
  });
});

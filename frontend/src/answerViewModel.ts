import type { Citation, Claim, Language } from "./api";

export interface ClaimSourceRef {
  citationId: string;
  displayId: string;
  locator: string;
  quoteCount: number;
}

export interface NormalizedClaim {
  claimNumber: number;
  text: string;
  sourceRefs: ClaimSourceRef[];
}

export interface ClaimEvidenceGroup {
  claimNumber: number;
  quotes: string[];
}

export interface DeduplicatedSource {
  citationId: string;
  displayId: string;
  title: string;
  publisher: string;
  canonicalUrl: string;
  locator: string;
  language: Language;
  authorityLabel: string;
  isUnofficialAuthority: boolean;
  versionAndDateItems: string[];
  pdfPageStart: number | null;
  pdfPageEnd: number | null;
  supportedClaimNumbers: number[];
  totalQuoteCount: number;
  evidenceByClaim: ClaimEvidenceGroup[];
}

export interface NormalizedAnswerModel {
  claims: NormalizedClaim[];
  sources: DeduplicatedSource[];
  totalQuoteCount: number;
}

const DATE_KIND_LABELS: Record<string, Record<Language, string>> = {
  published: { en: "Published", fr: "Publié le" },
  in_force: { en: "In force", fr: "En vigueur le" },
  amended: { en: "Amended", fr: "Modifié le" },
  statement: { en: "Statement", fr: "Déclaration du" },
  versioned: { en: "Version", fr: "Version du" },
  unspecified: { en: "Source date", fr: "Date de la source" },
};

const PRECISION_LABELS: Record<string, Record<Language, string>> = {
  year: { en: "year precision", fr: "précision à l’année" },
  month: { en: "month precision", fr: "précision au mois" },
};

function normalizeComparisonToken(value: string): string {
  return value
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[_:.,;()-]+/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

function isRedundantDatePhrase(phrase: string, dateValue: string): boolean {
  const normPhrase = normalizeComparisonToken(phrase);
  const normDate = normalizeComparisonToken(dateValue);

  if (!normPhrase) {
    return true;
  }

  const knownPrefixes = [
    "",
    "in force",
    "en vigueur",
    "en vigueur le",
    "published",
    "publie",
    "publie le",
    "publiee",
    "publiee le",
    "amended",
    "modifie",
    "modifie le",
    "modifiee",
    "modifiee le",
    "statement",
    "statement of",
    "declaration",
    "declaration du",
    "version",
    "versioned",
    "version du",
    "source date",
    "date de la source",
    "unspecified",
  ];

  return knownPrefixes.some((prefix) => {
    const candidate = prefix ? `${prefix} ${normDate}` : normDate;
    return normPhrase === candidate;
  });
}

export function formatAuthorityLabel(
  authority: string,
  uiLanguage: Language,
): string {
  const trimmed = authority.trim();
  if (trimmed === "unofficial_translation") {
    return uiLanguage === "fr"
      ? "Traduction non officielle"
      : "Unofficial translation";
  }

  const cleaned = trimmed.replaceAll("_", " ");
  if (!cleaned) {
    return cleaned;
  }
  return cleaned.charAt(0).toUpperCase() + cleaned.slice(1);
}

export function isUnofficialAuthorityStatus(authority: string): boolean {
  return /unofficial|non officielle|courtesy/i.test(
    authority.replaceAll("_", " "),
  );
}

export function formatSourceDateLabel(
  dateKind: string,
  dateValue: string,
  datePrecision: string,
  uiLanguage: Language,
): string {
  const kindEntry = DATE_KIND_LABELS[dateKind];
  const rawKind = dateKind.replaceAll("_", " ").trim();
  const kindLabel = kindEntry
    ? kindEntry[uiLanguage]
    : rawKind.charAt(0).toUpperCase() + rawKind.slice(1);

  const separator = uiLanguage === "fr" ? " : " : ": ";
  const precisionEntry = PRECISION_LABELS[datePrecision];
  const precisionSuffix = precisionEntry
    ? ` (${precisionEntry[uiLanguage]})`
    : "";

  return `${kindLabel}${separator}${dateValue.trim()}${precisionSuffix}`;
}

export function buildVersionAndDateItems(
  citation: Pick<
    Citation,
    | "source_version"
    | "source_date_kind"
    | "source_date_value"
    | "source_date_precision"
  >,
  uiLanguage: Language,
): string[] {
  const formattedDate = formatSourceDateLabel(
    citation.source_date_kind,
    citation.source_date_value,
    citation.source_date_precision,
    uiLanguage,
  );
  const rawVersion = citation.source_version.trim();

  if (
    !rawVersion ||
    isRedundantDatePhrase(rawVersion, citation.source_date_value)
  ) {
    return [formattedDate];
  }

  const commaIndex = rawVersion.indexOf(",");
  if (commaIndex > 0) {
    const prefix = rawVersion.slice(0, commaIndex).trim();
    const suffix = rawVersion.slice(commaIndex + 1).trim();
    if (prefix && isRedundantDatePhrase(suffix, citation.source_date_value)) {
      return [prefix, formattedDate];
    }
  }

  return [rawVersion, formattedDate];
}

export function buildNormalizedAnswerModel(
  claims: Claim[],
  uiLanguage: Language,
): NormalizedAnswerModel {
  const sourceMap = new Map<
    string,
    {
      displayId: string;
      firstCitation: Citation;
      quotesByClaim: Map<number, string[]>;
    }
  >();

  const normalizedClaims: NormalizedClaim[] = claims.map((claim, index) => {
    const claimNumber = index + 1;
    const claimQuotesBySource = new Map<
      string,
      { displayId: string; locator: string; quotes: string[] }
    >();

    for (const citation of claim.citations) {
      const id = citation.citation_id;

      let globalSourceEntry = sourceMap.get(id);
      if (!globalSourceEntry) {
        globalSourceEntry = {
          displayId: `S${sourceMap.size + 1}`,
          firstCitation: citation,
          quotesByClaim: new Map<number, string[]>(),
        };
        sourceMap.set(id, globalSourceEntry);
      }

      let claimSourceEntry = claimQuotesBySource.get(id);
      if (!claimSourceEntry) {
        claimSourceEntry = {
          displayId: globalSourceEntry.displayId,
          locator: citation.locator,
          quotes: [],
        };
        claimQuotesBySource.set(id, claimSourceEntry);
      }
      if (!claimSourceEntry.quotes.includes(citation.quote)) {
        claimSourceEntry.quotes.push(citation.quote);
      }

      let sourceClaimQuotes = globalSourceEntry.quotesByClaim.get(claimNumber);
      if (!sourceClaimQuotes) {
        sourceClaimQuotes = [];
        globalSourceEntry.quotesByClaim.set(claimNumber, sourceClaimQuotes);
      }
      if (!sourceClaimQuotes.includes(citation.quote)) {
        sourceClaimQuotes.push(citation.quote);
      }
    }

    const sourceRefs: ClaimSourceRef[] = Array.from(
      claimQuotesBySource.entries(),
    ).map(([citationId, entry]) => ({
      citationId,
      displayId: entry.displayId,
      locator: entry.locator,
      quoteCount: entry.quotes.length,
    }));

    return {
      claimNumber,
      text: claim.text,
      sourceRefs,
    };
  });

  let totalQuoteCount = 0;

  const sources: DeduplicatedSource[] = Array.from(sourceMap.entries()).map(
    ([citationId, { displayId, firstCitation, quotesByClaim }]) => {
      const evidenceByClaim: ClaimEvidenceGroup[] = Array.from(
        quotesByClaim.entries(),
      ).map(([claimNumber, quotes]) => ({
        claimNumber,
        quotes,
      }));

      const sourceTotalQuotes = evidenceByClaim.reduce(
        (sum, group) => sum + group.quotes.length,
        0,
      );
      totalQuoteCount += sourceTotalQuotes;

      return {
        citationId,
        displayId,
        title: firstCitation.title,
        publisher: firstCitation.publisher,
        canonicalUrl: firstCitation.canonical_url,
        locator: firstCitation.locator,
        language: firstCitation.language,
        authorityLabel: formatAuthorityLabel(
          firstCitation.authority,
          uiLanguage,
        ),
        isUnofficialAuthority: isUnofficialAuthorityStatus(
          firstCitation.authority,
        ),
        versionAndDateItems: buildVersionAndDateItems(
          firstCitation,
          uiLanguage,
        ),
        pdfPageStart: firstCitation.pdf_page_start,
        pdfPageEnd: firstCitation.pdf_page_end,
        supportedClaimNumbers: evidenceByClaim.map(
          (group) => group.claimNumber,
        ),
        totalQuoteCount: sourceTotalQuotes,
        evidenceByClaim,
      };
    },
  );

  return {
    claims: normalizedClaims,
    sources,
    totalQuoteCount,
  };
}

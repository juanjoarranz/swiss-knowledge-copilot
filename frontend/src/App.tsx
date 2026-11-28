import { useEffect, useRef, useState, type SubmitEvent } from "react";
import "./App.css";
import heroBanner from "./assets/hero-banner.jpg";
import {
  buildNormalizedAnswerModel,
  type DeduplicatedSource,
  type NormalizedClaim,
} from "./answerViewModel";
import {
  ApiError,
  submitAnswer,
  type AnswerResponse,
  type ApiErrorCode,
  type Language,
} from "./api";

const SNAPSHOT_DATE = "2026-09-04";
const THEME_STORAGE_KEY = "skc-theme";

type Theme = "light" | "dark";

function readInitialTheme(): Theme {
  try {
    const saved = window.localStorage.getItem(THEME_STORAGE_KEY);
    if (saved === "dark" || saved === "light") {
      return saved;
    }
  } catch {
    // Ignore storage access failures in restricted environments.
  }
  return "light";
}

interface PipelineStep {
  step: string;
  label: string;
  detail: string;
}

interface UiCopy {
  eyebrow: string;
  title: string;
  description: string;
  aboutButtonText: string;
  hideAboutLabel: string;
  aboutEyebrow: string;
  aboutHeadline: string;
  aboutSummary: string;
  aboutPipelineSteps: PipelineStep[];
  aboutCorpusLabel: string;
  aboutCorpusDocs: string[];
  snapshotNotice: string;
  legalNotice: string;
  privacyNotice: string;
  switchToDarkLabel: string;
  switchToLightLabel: string;
  darkModeButtonText: string;
  lightModeButtonText: string;
  formHeading: string;
  questionLabel: string;
  questionPlaceholder: string;
  languageLabel: string;
  examplesLabel: string;
  showExamplesLabel: (count: number) => string;
  hideExamplesLabel: string;
  exampleQuestions: string[];
  submitLabel: string;
  loadingLabel: string;
  resultSectionLabel: string;
  answerEyebrow: string;
  sourcesEyebrow: string;
  abstentionEyebrow: string;
  completeHeading: string;
  partialHeading: string;
  abstentionHeading: string;
  abstentionSubtitle: string;
  unsupportedHeading: string;
  unsupportedHint: string;
  caveatsHeading: string;
  legalDisclaimerText: string;
  requestIdLabel: string;
  sourceLanguageLabel: string;
  sourcesHeading: (count: number) => string;
  sourcesSubtitle: string;
  answerSummary: (
    claimCount: number,
    quoteCount: number,
    sourceCount: number,
  ) => string;
  quoteCountLabel: (count: number) => string;
  filterAllLabel: (totalQuotes: number) => string;
  pointFilterLabel: (claimNumber: number, quoteCount: number) => string;
  filterByPointAriaLabel: (claimNumber: number) => string;
  supportsPointsLabel: (claimNumbers: number[]) => string;
  collapseQuotesLabel: string;
  expandQuotesLabel: (count: number) => string;
  evidenceForPointLabel: (claimNumber: number) => string;
  pageLabel: (start: number, end: number | null) => string;
  errorMessages: Record<ApiErrorCode, string>;
}

const UI_COPY: Record<Language, UiCopy> = {
  en: {
    eyebrow: "Swiss & EU AI Governance · Auditable RAG",
    title: "Swiss Knowledge Copilot",
    description:
      "Ask one independent question in English or French and inspect the supporting sources from the frozen Corpus.",
    aboutButtonText: "About & RAG",
    hideAboutLabel: "Hide overview",
    aboutEyebrow: "AI Engineering Portfolio · About this system",
    aboutHeadline:
      "Auditable question-answering over Swiss & EU AI governance — engineered to verify, not improvise.",
    aboutSummary:
      "Built to demonstrate production-grade Retrieval-Augmented Generation (RAG) where every factual claim is mechanically traced back to an official source passage — or explicitly withheld when evidence is insufficient.",
    aboutPipelineSteps: [
      {
        step: "01",
        label: "Frozen Corpus v2",
        detail:
          "8 public Swiss & EU documents (15 EN/FR files, SHA-256 verified)",
      },
      {
        step: "02",
        label: "Hybrid Retrieval + Rerank",
        detail:
          "BM25 + dense embedding vectors fused with RRF and a multilingual cross-encoder",
      },
      {
        step: "03",
        label: "Grounded Generation",
        detail:
          "Structured JSON claims with verbatim multilingual source quotes",
      },
      {
        step: "04",
        label: "Fail-Closed Validation",
        detail:
          "Mechanical quote alignment + explicit Complete / Partial / Abstention states",
      },
    ],
    aboutCorpusLabel: "Included public sources (8):",
    aboutCorpusDocs: [
      "Swiss FADP (SR 235.1)",
      "Data Protection Ordinance (SR 235.11)",
      "EU AI Act (Reg. 2024/1689)",
      "FINMA Guidance 08/2024",
      "OECD AI Principles",
      "Federal Chancellery GenAI Factsheet",
      "FDPIC AI Statement",
      "City of Geneva AI Charter (FR)",
    ],
    snapshotNotice: `Corpus snapshot fetched on ${SNAPSHOT_DATE}.`,
    legalNotice:
      "This demonstration is for informational purposes only and is not legal advice.",
    privacyNotice: "Please do not enter personal and confidential information.",
    switchToDarkLabel: "Switch to dark theme",
    switchToLightLabel: "Switch to light theme",
    darkModeButtonText: "Dark mode",
    lightModeButtonText: "Light mode",
    formHeading: "Query the frozen Corpus",
    questionLabel: "Question",
    questionPlaceholder:
      "Ask a compliance or governance question backed by Swiss and EU public sources...",
    languageLabel: "Language",
    examplesLabel: "Try an example:",
    showExamplesLabel: (count) => `Show example questions (${count})`,
    hideExamplesLabel: "Hide example questions",
    exampleQuestions: [
      "What minimum information must a controller provide when collecting personal data under the FADP?",
      "What lifecycle robustness and intervention safeguards does OECD Principle 1.4 recommend, and what data-quality properties did FINMA assess in section 2.3 of Guidance 08/2024?",
      "According to the Federal Administration factsheet, what checks should staff perform before reusing generative-AI results, and what exact annual training budget in CHF must each department allocate?",
    ],
    submitLabel: "Get answer",
    loadingLabel: "Searching the Corpus and verifying citations...",
    resultSectionLabel: "Answer result",
    answerEyebrow: "Synthesized answer",
    sourcesEyebrow: "Verifiable sources & evidence",
    abstentionEyebrow: "Corpus boundary",
    completeHeading: "Complete answer",
    partialHeading: "Partial answer",
    abstentionHeading: "Abstention",
    abstentionSubtitle: "Insufficient evidence in retrieved Corpus passages",
    unsupportedHeading: "Unsupported parts",
    unsupportedHint:
      "Requested aspects not substantiated by the retrieved Corpus passages:",
    caveatsHeading: "Caveats",
    legalDisclaimerText:
      "Informational notice: this answer is based on the frozen Corpus and is not legal advice.",
    requestIdLabel: "Request ID",
    sourceLanguageLabel: "Source language",
    sourcesHeading: (count) =>
      `Supporting sources & verbatim evidence (${count})`,
    sourcesSubtitle: "Deduplicated by Corpus source unit · Expanded by default",
    answerSummary: (claimCount, quoteCount, sourceCount) =>
      `${claimCount} ${claimCount === 1 ? "point" : "points"} · ${quoteCount} ${quoteCount === 1 ? "quote" : "quotes"} · ${sourceCount} ${sourceCount === 1 ? "source" : "sources"}`,
    quoteCountLabel: (count) => `${count} ${count === 1 ? "quote" : "quotes"}`,
    filterAllLabel: (totalQuotes) => `All quotes (${totalQuotes})`,
    pointFilterLabel: (claimNumber, quoteCount) =>
      `Point ${claimNumber} (${quoteCount})`,
    filterByPointAriaLabel: (claimNumber) =>
      `Filter evidence for Point ${claimNumber}`,
    supportsPointsLabel: (claimNumbers) =>
      `Supports: ${claimNumbers.map((n) => `Point ${n}`).join(", ")}`,
    collapseQuotesLabel: "Collapse quotes",
    expandQuotesLabel: (count) => `Expand quotes (${count})`,
    evidenceForPointLabel: (claimNumber) =>
      `Verbatim evidence for Point ${claimNumber}`,
    pageLabel: (start, end) =>
      end !== null && end !== start ? `Pages ${start}–${end}` : `Page ${start}`,
    errorMessages: {
      request_too_large:
        "The request is too large. Please shorten your question and try again.",
      invalid_request:
        "The request is invalid. Please check your question and language.",
      quota_exhausted:
        "The usage limit has been reached. Please try again later.",
      invalid_upstream_answer:
        "The service could not verify the generated answer. Please try again.",
      service_unavailable:
        "The service is currently unavailable. Please try again later.",
      dependency_timeout:
        "The request timed out while waiting for a dependency. Please try again.",
      transport_error:
        "Could not reach the service. Check your connection and try again.",
      invalid_response:
        "The service returned an unexpected response that could not be displayed.",
      unknown_error: "An unexpected error occurred. Please try again.",
    },
  },
  fr: {
    eyebrow: "Gouvernance IA Suisse & UE · RAG Auditable",
    title: "Swiss Knowledge Copilot",
    description:
      "Posez une question indépendante en anglais ou en français et vérifiez les sources du corpus figé.",
    aboutButtonText: "À propos & RAG",
    hideAboutLabel: "Masquer l’aperçu",
    aboutEyebrow: "Portfolio AI Engineering · À propos du système",
    aboutHeadline:
      "Questions-réponses auditables sur la gouvernance IA en Suisse et dans l’UE — conçu pour vérifier, pas improviser.",
    aboutSummary:
      "Conçu pour démontrer un système RAG (Retrieval-Augmented Generation) de qualité production où chaque affirmation est mécaniquement reliée à un extrait officiel — ou retenue explicitement faute de preuve suffisante.",
    aboutPipelineSteps: [
      {
        step: "01",
        label: "Corpus figé v2",
        detail:
          "8 documents publics suisses et UE (15 fichiers EN/FR, vérifiés par SHA-256)",
      },
      {
        step: "02",
        label: "Recherche hybride + Rerank",
        detail:
          "BM25 + vecteurs d’embeddings denses fusionnés par RRF et cross-encoder multilingue",
      },
      {
        step: "03",
        label: "Génération ancrée",
        detail:
          "Affirmations JSON structurées avec extraits littéraux dans la langue source",
      },
      {
        step: "04",
        label: "Validation fail-closed",
        detail:
          "Alignement mécanique des citations + statuts Complet / Partiel / Abstention",
      },
    ],
    aboutCorpusLabel: "Sources publiques incluses (8) :",
    aboutCorpusDocs: [
      "LPD suisse (RS 235.1)",
      "Ordonnance OPDo (RS 235.11)",
      "Règlement UE sur l’IA (2024/1689)",
      "Communication FINMA 08/2024",
      "Principes IA de l’OCDE",
      "Fiche IA générative (Chancellerie)",
      "Déclaration du PFPDT",
      "Charte IA — Ville de Genève",
    ],
    snapshotNotice: `Instantané du corpus collecté le ${SNAPSHOT_DATE}.`,
    legalNotice:
      "Cette démonstration est fournie à titre informatif uniquement et ne constitue pas un avis juridique.",
    privacyNotice:
      "Veuillez ne pas saisir de données personnelles ou confidentielles.",
    switchToDarkLabel: "Passer au thème sombre",
    switchToLightLabel: "Passer au thème clair",
    darkModeButtonText: "Mode sombre",
    lightModeButtonText: "Mode clair",
    formHeading: "Interroger le corpus figé",
    questionLabel: "Question",
    questionPlaceholder:
      "Posez une question de conformité ou de gouvernance appuyée sur les sources publiques suisses et européennes...",
    languageLabel: "Langue",
    examplesLabel: "Exemples rapides :",
    showExamplesLabel: (count) => `Afficher les exemples (${count})`,
    hideExamplesLabel: "Masquer les exemples",
    exampleQuestions: [
      "Quelles informations minimales un responsable du traitement doit-il fournir lors de la collecte de données à caractère personnel au titre de la LPD ?",
      "Selon la section 5 de la Charte IA de la Ville de Genève, quel comité supervise l’application de la charte, quel bilan périodique prévoit-il et quel dispositif rend les usages de l’IA visibles au public ?",
      "Selon l’article 22, alinéa 1, de la LPD et la section 4 de la Charte IA de la Ville de Genève, quand une analyse d’impact doit-elle être réalisée dans chaque texte, et quel objectif la charte lui donne-t-elle ?",
    ],
    submitLabel: "Obtenir une réponse",
    loadingLabel: "Recherche dans le corpus et vérification des citations...",
    resultSectionLabel: "Résultat de la réponse",
    answerEyebrow: "Réponse synthétisée",
    sourcesEyebrow: "Sources et preuves vérifiables",
    abstentionEyebrow: "Périmètre du corpus",
    completeHeading: "Réponse complète",
    partialHeading: "Réponse partielle",
    abstentionHeading: "Abstention",
    abstentionSubtitle:
      "Éléments insuffisants dans les passages consultés du corpus",
    unsupportedHeading: "Éléments non étayés",
    unsupportedHint:
      "Aspects demandés que les passages consultés du corpus ne permettent pas d’étayer :",
    caveatsHeading: "Réserves",
    legalDisclaimerText:
      "Avis informatif : cette réponse repose sur le corpus figé et ne constitue pas un avis juridique.",
    requestIdLabel: "Identifiant de requête",
    sourceLanguageLabel: "Langue de la source",
    sourcesHeading: (count) =>
      `Sources citées et extraits justificatifs (${count})`,
    sourcesSubtitle:
      "Sources dédupliquées par unité documentaire · Déployées par défaut",
    answerSummary: (claimCount, quoteCount, sourceCount) =>
      `${claimCount} ${claimCount === 1 ? "point" : "points"} · ${quoteCount} ${quoteCount === 1 ? "extrait" : "extraits"} · ${sourceCount} ${sourceCount === 1 ? "source" : "sources"}`,
    quoteCountLabel: (count) =>
      `${count} ${count === 1 ? "extrait" : "extraits"}`,
    filterAllLabel: (totalQuotes) => `Tous les extraits (${totalQuotes})`,
    pointFilterLabel: (claimNumber, quoteCount) =>
      `Point ${claimNumber} (${quoteCount})`,
    filterByPointAriaLabel: (claimNumber) =>
      `Filtrer les extraits pour le Point ${claimNumber}`,
    supportsPointsLabel: (claimNumbers) =>
      `Étaye : ${claimNumbers.map((n) => `Point ${n}`).join(", ")}`,
    collapseQuotesLabel: "Réduire les extraits",
    expandQuotesLabel: (count) => `Afficher les extraits (${count})`,
    evidenceForPointLabel: (claimNumber) =>
      `Extrait(s) justificatif(s) pour le Point ${claimNumber}`,
    pageLabel: (start, end) =>
      end !== null && end !== start ? `Pages ${start}–${end}` : `Page ${start}`,
    errorMessages: {
      request_too_large:
        "La requête est trop volumineuse. Veuillez raccourcir votre question.",
      invalid_request:
        "La requête est invalide. Veuillez vérifier votre question et la langue.",
      quota_exhausted:
        "La limite d’utilisation a été atteinte. Veuillez réessayer plus tard.",
      invalid_upstream_answer:
        "Le service n’a pas pu vérifier la réponse générée. Veuillez réessayer.",
      service_unavailable:
        "Le service est actuellement indisponible. Veuillez réessayer plus tard.",
      dependency_timeout:
        "Le délai d’attente du service a expiré. Veuillez réessayer.",
      transport_error:
        "Impossible de contacter le service. Vérifiez votre connexion et réessayez.",
      invalid_response:
        "Le service a renvoyé une réponse inattendue impossible à afficher.",
      unknown_error: "Une erreur inattendue est survenue. Veuillez réessayer.",
    },
  },
};

interface UiError {
  code: ApiErrorCode;
  requestId?: string;
}

function toUiError(error: unknown): UiError {
  if (error instanceof ApiError) {
    return { code: error.code, requestId: error.requestId };
  }
  return { code: "unknown_error" };
}

function formatError(error: UiError, language: Language): string {
  const copy = UI_COPY[language];
  const baseMessage =
    copy.errorMessages[error.code] ?? copy.errorMessages.unknown_error;
  return error.requestId
    ? `${baseMessage} (${copy.requestIdLabel}: ${error.requestId})`
    : baseMessage;
}

function CaveatsCallout({
  caveats,
  copy,
}: {
  caveats: string[];
  copy: UiCopy;
}) {
  return (
    <div className="caveats-callout">
      <h3 className="caveats-callout__heading">{copy.caveatsHeading}</h3>
      <ul className="caveats-list">
        {caveats.map((caveat) => (
          <li key={caveat}>{caveat}</li>
        ))}
      </ul>
    </div>
  );
}

function SynthesizedClaimsList({
  claims,
  selectedClaimNumber,
  onSelectClaim,
  copy,
}: {
  claims: NormalizedClaim[];
  selectedClaimNumber: number | null;
  onSelectClaim: (
    claimNumber: number,
    options?: { citationId?: string; scrollToEvidence?: boolean },
  ) => void;
  copy: UiCopy;
}) {
  return (
    <ol className="claims-list">
      {claims.map((claim) => {
        const isSelected = selectedClaimNumber === claim.claimNumber;
        return (
          <li
            className={`claim-item${isSelected ? " claim-item--selected" : ""}`}
            key={`${claim.claimNumber}-${claim.text}`}
          >
            <button
              type="button"
              className={`claim-item__number${isSelected ? " claim-item__number--active" : ""}`}
              aria-label={copy.filterByPointAriaLabel(claim.claimNumber)}
              aria-pressed={isSelected}
              onClick={() =>
                onSelectClaim(claim.claimNumber, { scrollToEvidence: true })
              }
            >
              {claim.claimNumber}
            </button>
            <div className="claim-item__body">
              <p className="claim-item__text">{claim.text}</p>
              {claim.sourceRefs.length > 0 && (
                <div className="claim-item__refs">
                  {claim.sourceRefs.map((ref) => (
                    <button
                      key={ref.citationId}
                      type="button"
                      className={`claim-ref-chip${isSelected ? " claim-ref-chip--active" : ""}`}
                      aria-pressed={isSelected}
                      onClick={() =>
                        onSelectClaim(claim.claimNumber, {
                          citationId: ref.citationId,
                          scrollToEvidence: true,
                        })
                      }
                    >
                      <span className="claim-ref-chip__id">
                        [{ref.displayId}]
                      </span>
                      <span>{ref.locator}</span>
                      <span className="claim-ref-chip__count">
                        · {copy.quoteCountLabel(ref.quoteCount)}
                      </span>
                    </button>
                  ))}
                </div>
              )}
            </div>
          </li>
        );
      })}
    </ol>
  );
}

function SourceEvidenceCard({
  source,
  selectedClaimNumber,
  highlightedClaimNumber,
  isCollapsed,
  onToggleCollapse,
  copy,
}: {
  source: DeduplicatedSource;
  selectedClaimNumber: number | null;
  highlightedClaimNumber: number | null;
  isCollapsed: boolean;
  onToggleCollapse: (citationId: string) => void;
  copy: UiCopy;
}) {
  const pages =
    source.pdfPageStart !== null
      ? copy.pageLabel(source.pdfPageStart, source.pdfPageEnd)
      : null;

  const visibleClaimGroups =
    selectedClaimNumber === null
      ? source.evidenceByClaim
      : source.evidenceByClaim.filter(
          (group) => group.claimNumber === selectedClaimNumber,
        );

  return (
    <article className="source-card" data-citation-id={source.citationId}>
      <div
        className={`source-card__header${!isCollapsed ? " source-card__header--expanded" : ""}`}
      >
        <div className="source-card__meta-group">
          <div className="source-card__primary-row">
            <span className="source-card__id">[{source.displayId}]</span>
            <a
              className="source-card__link"
              href={source.canonicalUrl}
              target="_blank"
              rel="noreferrer noopener"
            >
              {source.title}
            </a>
            <code className="source-card__locator">{source.locator}</code>
            {pages && <span className="source-card__pages">{pages}</span>}
          </div>

          <div className="source-card__secondary-row">
            <span>{source.publisher}</span>
            <span>
              {copy.sourceLanguageLabel}: {source.language.toUpperCase()}
            </span>
            {source.versionAndDateItems.map((item) => (
              <span key={item}>{item}</span>
            ))}
            <span
              className={`source-card__authority ${
                source.isUnofficialAuthority
                  ? "source-card__authority--unofficial"
                  : "source-card__authority--official"
              }`}
            >
              {source.authorityLabel}
            </span>
          </div>
        </div>

        <div className="source-card__actions">
          <span className="source-card__supports">
            {copy.supportsPointsLabel(source.supportedClaimNumbers)}
          </span>
          <button
            type="button"
            className="source-card__toggle"
            aria-expanded={!isCollapsed}
            onClick={() => onToggleCollapse(source.citationId)}
          >
            {isCollapsed
              ? copy.expandQuotesLabel(source.totalQuoteCount)
              : copy.collapseQuotesLabel}
          </button>
        </div>
      </div>

      {!isCollapsed && (
        <div className="source-card__evidence-list">
          {visibleClaimGroups.map((group) => {
            const isHighlighted = highlightedClaimNumber === group.claimNumber;
            return (
              <div
                id={`evidence-point-${source.citationId}-${group.claimNumber}`}
                data-evidence-point={group.claimNumber}
                className={`evidence-group${isHighlighted ? " evidence-group--highlighted" : ""}`}
                key={group.claimNumber}
              >
                <div className="evidence-group__header">
                  <span className="evidence-group__title">
                    <span className="evidence-group__badge">
                      {group.claimNumber}
                    </span>
                    {copy.evidenceForPointLabel(group.claimNumber)}
                  </span>
                  <span className="evidence-group__count">
                    {copy.quoteCountLabel(group.quotes.length)}
                  </span>
                </div>
                <ul className="evidence-quotes">
                  {group.quotes.map((quote, index) => (
                    <li key={`${group.claimNumber}-${index}`}>
                      <blockquote
                        className="evidence-quote"
                        lang={source.language}
                      >
                        {quote}
                      </blockquote>
                    </li>
                  ))}
                </ul>
              </div>
            );
          })}
        </div>
      )}
    </article>
  );
}

function GroundedAnswerView({
  response,
  copy,
  selectedClaimNumber,
  highlightedClaimNumber,
  collapsedSourceIds,
  onSelectClaim,
  onClearClaimFilter,
  onToggleSourceCollapse,
}: {
  response: Extract<AnswerResponse, { status: "complete" | "partial" }>;
  copy: UiCopy;
  selectedClaimNumber: number | null;
  highlightedClaimNumber: number | null;
  collapsedSourceIds: string[];
  onSelectClaim: (
    claimNumber: number,
    options?: { citationId?: string; scrollToEvidence?: boolean },
  ) => void;
  onClearClaimFilter: () => void;
  onToggleSourceCollapse: (citationId: string) => void;
}) {
  const model = buildNormalizedAnswerModel(response.claims, response.language);
  const isPartial = response.status === "partial";

  const visibleSources =
    selectedClaimNumber === null
      ? model.sources
      : model.sources.filter((source) =>
          source.supportedClaimNumbers.includes(selectedClaimNumber),
        );

  return (
    <>
      <div
        className={`response-card ${
          isPartial ? "response-card--partial" : "response-card--complete"
        }`}
      >
        <div className="response-card__header-bar">
          <div className="response-card__header-main">
            <span className="section-eyebrow section-eyebrow--answer">
              {copy.answerEyebrow}
            </span>
            <div className="response-card__title-row">
              <span
                className={`status-indicator ${
                  isPartial
                    ? "status-indicator--partial"
                    : "status-indicator--complete"
                }`}
                aria-hidden="true"
              >
                {isPartial ? "◐" : "✓"}
              </span>
              <h2 className="response-card__heading">
                {isPartial ? copy.partialHeading : copy.completeHeading}
              </h2>
            </div>
          </div>
          {model.claims.length > 0 && (
            <span className="response-card__summary">
              {copy.answerSummary(
                model.claims.length,
                model.totalQuoteCount,
                model.sources.length,
              )}
            </span>
          )}
        </div>

        {model.claims.length > 0 && (
          <SynthesizedClaimsList
            claims={model.claims}
            selectedClaimNumber={selectedClaimNumber}
            onSelectClaim={onSelectClaim}
            copy={copy}
          />
        )}

        {isPartial && response.unsupported_parts.length > 0 && (
          <div className="unsupported-callout">
            <h3 className="unsupported-callout__heading">
              {copy.unsupportedHeading}
            </h3>
            <p className="unsupported-callout__hint">{copy.unsupportedHint}</p>
            <ul className="unsupported-list">
              {response.unsupported_parts.map((part) => (
                <li key={part}>{part}</li>
              ))}
            </ul>
          </div>
        )}

        {response.caveats.length > 0 && (
          <CaveatsCallout caveats={response.caveats} copy={copy} />
        )}
      </div>

      {model.sources.length > 0 && (
        <div className="response-card sources-panel">
          <div className="sources-panel__header">
            <div className="sources-panel__title-group">
              <span className="section-eyebrow section-eyebrow--sources">
                {copy.sourcesEyebrow}
              </span>
              <h3 className="sources-panel__heading">
                {copy.sourcesHeading(model.sources.length)}
              </h3>
              <p className="sources-panel__subtitle">{copy.sourcesSubtitle}</p>
            </div>

            {model.claims.length > 1 && (
              <div className="sources-filter-bar">
                <button
                  type="button"
                  className={`filter-pill${selectedClaimNumber === null ? " filter-pill--active" : ""}`}
                  aria-pressed={selectedClaimNumber === null}
                  onClick={onClearClaimFilter}
                >
                  {copy.filterAllLabel(model.totalQuoteCount)}
                </button>
                {model.claims.map((claim) => {
                  const claimQuoteCount = claim.sourceRefs.reduce(
                    (sum, ref) => sum + ref.quoteCount,
                    0,
                  );
                  const isActive = selectedClaimNumber === claim.claimNumber;
                  return (
                    <button
                      key={claim.claimNumber}
                      type="button"
                      className={`filter-pill${isActive ? " filter-pill--active" : ""}`}
                      aria-pressed={isActive}
                      onClick={() => onSelectClaim(claim.claimNumber)}
                    >
                      {copy.pointFilterLabel(
                        claim.claimNumber,
                        claimQuoteCount,
                      )}
                    </button>
                  );
                })}
              </div>
            )}
          </div>

          <div className="sources-list">
            {visibleSources.map((source) => (
              <SourceEvidenceCard
                key={source.citationId}
                source={source}
                selectedClaimNumber={selectedClaimNumber}
                highlightedClaimNumber={highlightedClaimNumber}
                isCollapsed={collapsedSourceIds.includes(source.citationId)}
                onToggleCollapse={onToggleSourceCollapse}
                copy={copy}
              />
            ))}
          </div>
        </div>
      )}
    </>
  );
}

function App() {
  const [theme, setTheme] = useState<Theme>(readInitialTheme);
  const [question, setQuestion] = useState("");
  const [language, setLanguage] = useState<Language>("en");
  const [isLoading, setLoading] = useState(false);
  const [errorState, setErrorState] = useState<UiError | null>(null);
  const [response, setResponse] = useState<AnswerResponse | null>(null);
  const [selectedClaimNumber, setSelectedClaimNumber] = useState<number | null>(
    null,
  );
  const [highlightedClaimNumber, setHighlightedClaimNumber] = useState<
    number | null
  >(null);
  const [collapsedSourceIds, setCollapsedSourceIds] = useState<string[]>([]);
  const [areExamplesOpen, setExamplesOpen] = useState(true);
  const [isAboutOpen, setAboutOpen] = useState(false);
  const questionInputRef = useRef<HTMLTextAreaElement | null>(null);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    try {
      window.localStorage.setItem(THEME_STORAGE_KEY, theme);
    } catch {
      // Ignore storage access failures in restricted environments.
    }
  }, [theme]);

  const copy = UI_COPY[language];
  const responseCopy = response ? UI_COPY[response.language] : copy;
  const errorMessage = errorState ? formatError(errorState, language) : null;

  function handleToggleTheme() {
    setTheme((prev) => (prev === "light" ? "dark" : "light"));
  }

  function handleFillExample(example: string) {
    setQuestion(example);
    setErrorState(null);
    questionInputRef.current?.focus();
  }

  function handleSelectClaim(
    claimNumber: number,
    options?: { citationId?: string; scrollToEvidence?: boolean },
  ) {
    const nextSelected =
      selectedClaimNumber === claimNumber ? null : claimNumber;
    setSelectedClaimNumber(nextSelected);
    setHighlightedClaimNumber(nextSelected);

    if (options?.citationId) {
      setCollapsedSourceIds((prev) =>
        prev.filter((id) => id !== options.citationId),
      );
    } else if (nextSelected !== null) {
      setCollapsedSourceIds([]);
    }

    if (nextSelected !== null && options?.scrollToEvidence) {
      window.requestAnimationFrame(() => {
        const selector = options.citationId
          ? `#evidence-point-${options.citationId}-${nextSelected}`
          : `[data-evidence-point="${nextSelected}"]`;
        const target = document.querySelector(selector);
        if (target && typeof target.scrollIntoView === "function") {
          target.scrollIntoView({ behavior: "smooth", block: "nearest" });
        }
      });
    }
  }

  function handleClearClaimFilter() {
    setSelectedClaimNumber(null);
    setHighlightedClaimNumber(null);
  }

  function handleToggleSourceCollapse(citationId: string) {
    setCollapsedSourceIds((prev) =>
      prev.includes(citationId)
        ? prev.filter((id) => id !== citationId)
        : [...prev, citationId],
    );
  }

  async function handleSubmit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    if (isLoading) {
      return;
    }

    const trimmedQuestion = question.trim();
    setErrorState(null);
    setResponse(null);
    setSelectedClaimNumber(null);
    setHighlightedClaimNumber(null);
    setCollapsedSourceIds([]);

    if (!trimmedQuestion) {
      setErrorState({ code: "invalid_request" });
      return;
    }

    setExamplesOpen(false);
    setAboutOpen(false);
    setLoading(true);

    try {
      const answerResponse = await submitAnswer({
        question: trimmedQuestion,
        language,
      });
      setResponse(answerResponse);
    } catch (error) {
      setErrorState(toUiError(error));
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="app" data-theme={theme}>
      <header className="app__header">
        <div className="hero-banner">
          <img
            className="hero-banner__img"
            src={heroBanner}
            alt=""
            aria-hidden="true"
          />
          <div className="hero-banner__scrim" aria-hidden="true" />
          <div className="hero-banner__content">
            <div className="hero-banner__top-bar">
              <div className="hero-eyebrow">
                <span className="hero-eyebrow__accent" aria-hidden="true" />
                <span>{copy.eyebrow}</span>
              </div>
              <div className="hero-banner__controls">
                <button
                  type="button"
                  className={`hero-action-button${isAboutOpen ? " hero-action-button--active" : ""}`}
                  aria-expanded={isAboutOpen}
                  aria-controls="about-rag-panel"
                  onClick={() => setAboutOpen((prev) => !prev)}
                >
                  <span aria-hidden="true">ⓘ</span>
                  <span>{copy.aboutButtonText}</span>
                </button>
                <button
                  type="button"
                  className="theme-toggle"
                  aria-label={
                    theme === "light"
                      ? copy.switchToDarkLabel
                      : copy.switchToLightLabel
                  }
                  aria-pressed={theme === "dark"}
                  onClick={handleToggleTheme}
                >
                  <span aria-hidden="true">
                    {theme === "light" ? "☾" : "☀"}
                  </span>
                  <span>
                    {theme === "light"
                      ? copy.darkModeButtonText
                      : copy.lightModeButtonText}
                  </span>
                </button>
              </div>
            </div>

            <div className="hero-banner__copy">
              <h1 className="app__title">{copy.title}</h1>
              <p className="app__description">{copy.description}</p>
            </div>
          </div>
        </div>

        {isAboutOpen && (
          <section
            id="about-rag-panel"
            className="about-panel"
            aria-label={copy.aboutButtonText}
          >
            <div className="about-panel__header">
              <div className="about-panel__intro">
                <span className="section-eyebrow section-eyebrow--sources">
                  {copy.aboutEyebrow}
                </span>
                <h2 className="about-panel__headline">{copy.aboutHeadline}</h2>
                <p className="about-panel__summary">{copy.aboutSummary}</p>
              </div>
              <button
                type="button"
                className="about-panel__close"
                onClick={() => setAboutOpen(false)}
              >
                <span aria-hidden="true">▴</span>
                <span>{copy.hideAboutLabel}</span>
              </button>
            </div>

            <div className="about-pipeline-grid">
              {copy.aboutPipelineSteps.map((step) => (
                <div className="about-step-card" key={step.step}>
                  <div className="about-step-card__header">
                    <span className="about-step-card__num">{step.step}</span>
                    <span className="about-step-card__label">{step.label}</span>
                  </div>
                  <p className="about-step-card__detail">{step.detail}</p>
                </div>
              ))}
            </div>

            <div className="about-corpus-row">
              <span className="about-corpus-row__label">
                {copy.aboutCorpusLabel}
              </span>
              {copy.aboutCorpusDocs.map((doc) => (
                <span className="about-corpus-pill" key={doc}>
                  {doc}
                </span>
              ))}
            </div>
          </section>
        )}

        <div className="notices">
          <p className="notice-item">
            <span
              className="notice-item__icon notice-item__icon--snapshot"
              aria-hidden="true"
            >
              ●
            </span>
            <span>{copy.snapshotNotice}</span>
          </p>
          <p className="notice-item">
            <span
              className="notice-item__icon notice-item__icon--legal"
              aria-hidden="true"
            >
              ⚖
            </span>
            <span>{copy.legalNotice}</span>
          </p>
          <p className="notice-item">
            <span
              className="notice-item__icon notice-item__icon--privacy"
              aria-hidden="true"
            >
              🔒
            </span>
            <span>{copy.privacyNotice}</span>
          </p>
        </div>
      </header>

      <form
        className="answer-form"
        onSubmit={handleSubmit}
        aria-busy={isLoading}
      >
        <div className="answer-form__header">
          <h2 className="answer-form__heading">{copy.formHeading}</h2>
          <div className="language-control">
            <label className="language-control__label" htmlFor="language">
              {copy.languageLabel}
            </label>
            <select
              className="form-field__input language-control__select"
              id="language"
              value={language}
              onChange={(event) => setLanguage(event.target.value as Language)}
            >
              <option value="en">English</option>
              <option value="fr">Français</option>
            </select>
          </div>
        </div>

        {isLoading && (
          <div className="loading-status" role="status" aria-live="polite">
            <span className="loading-status__dot" aria-hidden="true" />
            <span>{copy.loadingLabel}</span>
          </div>
        )}

        <div className="form-field">
          <label className="form-field__label" htmlFor="question">
            {copy.questionLabel}{" "}
            <span className="form-field__required" aria-hidden="true">
              *
            </span>
          </label>
          <textarea
            ref={questionInputRef}
            className="form-field__input form-field__input--textarea"
            id="question"
            required
            placeholder={copy.questionPlaceholder}
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
          />
        </div>

        <div className="example-questions">
          <div className="example-questions__header">
            {areExamplesOpen && (
              <span className="example-questions__label">
                {copy.examplesLabel}
              </span>
            )}
            <button
              type="button"
              className="example-questions__toggle"
              aria-expanded={areExamplesOpen}
              onClick={() => setExamplesOpen((prev) => !prev)}
            >
              <span aria-hidden="true">{areExamplesOpen ? "▾" : "▸"}</span>
              <span>
                {areExamplesOpen
                  ? copy.hideExamplesLabel
                  : copy.showExamplesLabel(copy.exampleQuestions.length)}
              </span>
            </button>
          </div>
          {areExamplesOpen && (
            <div className="example-questions__list">
              {copy.exampleQuestions.map((example) => (
                <button
                  key={example}
                  type="button"
                  className="example-chip"
                  title={example}
                  onClick={() => handleFillExample(example)}
                >
                  {example}
                </button>
              ))}
            </div>
          )}
        </div>

        {errorMessage && (
          <div className="error-message" role="alert">
            {errorMessage}
          </div>
        )}

        <div className="answer-form__footer">
          <button
            className={`submit-button${isLoading ? " submit-button--disabled" : ""}`}
            type="submit"
            disabled={isLoading}
          >
            {copy.submitLabel}
          </button>
        </div>
      </form>

      {response && (
        <section
          className="response-section"
          aria-label={responseCopy.resultSectionLabel}
        >
          {(response.status === "complete" ||
            response.status === "partial") && (
            <GroundedAnswerView
              response={response}
              copy={responseCopy}
              selectedClaimNumber={selectedClaimNumber}
              highlightedClaimNumber={highlightedClaimNumber}
              collapsedSourceIds={collapsedSourceIds}
              onSelectClaim={handleSelectClaim}
              onClearClaimFilter={handleClearClaimFilter}
              onToggleSourceCollapse={handleToggleSourceCollapse}
            />
          )}

          {response.status === "abstention" && (
            <div className="response-card response-card--abstention">
              <div className="response-card__header-bar">
                <div className="response-card__header-main">
                  <span className="section-eyebrow section-eyebrow--abstention">
                    {responseCopy.abstentionEyebrow}
                  </span>
                  <div className="response-card__title-row">
                    <span
                      className="status-indicator status-indicator--abstention"
                      aria-hidden="true"
                    >
                      ⊘
                    </span>
                    <h2 className="response-card__heading">
                      {responseCopy.abstentionHeading}
                    </h2>
                  </div>
                </div>
                <span className="response-card__summary">
                  {responseCopy.abstentionSubtitle}
                </span>
              </div>

              <div className="abstention-reason-box">
                <p className="abstention-reason-box__text">
                  {response.abstention_reason}
                </p>
              </div>

              {response.caveats.length > 0 && (
                <CaveatsCallout
                  caveats={response.caveats}
                  copy={responseCopy}
                />
              )}
            </div>
          )}

          {response.needs_legal_disclaimer && (
            <div className="response-card response-card--disclaimer">
              <p className="disclaimer-text">
                {responseCopy.legalDisclaimerText}
              </p>
            </div>
          )}
        </section>
      )}
    </main>
  );
}

export default App;

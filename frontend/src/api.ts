export type Language = "en" | "fr";

export interface AnswerRequest {
  question: string;
  language: Language;
}

export interface Citation {
  citation_id: string;
  quote: string;
  title: string;
  publisher: string;
  canonical_url: string;
  locator: string;
  authority: string;
  source_version: string;
  source_date_kind: string;
  source_date_value: string;
  source_date_precision: string;
  language: Language;
  pdf_page_start: number | null;
  pdf_page_end: number | null;
}

export interface Claim {
  text: string;
  citations: Citation[];
}

interface BaseAnswerResponse {
  language: Language;
  caveats: string[];
  needs_legal_disclaimer: boolean;
}

export interface CompleteResponse extends BaseAnswerResponse {
  status: "complete";
  claims: Claim[];
}

export interface PartialResponse extends BaseAnswerResponse {
  status: "partial";
  claims: Claim[];
  unsupported_parts: string[];
}

export interface AbstentionResponse extends BaseAnswerResponse {
  status: "abstention";
  abstention_reason: string;
}

export type AnswerResponse =
  CompleteResponse | PartialResponse | AbstentionResponse;

export type ApiErrorCode =
  | "request_too_large"
  | "invalid_request"
  | "quota_exhausted"
  | "invalid_upstream_answer"
  | "service_unavailable"
  | "dependency_timeout"
  | "transport_error"
  | "invalid_response"
  | "unknown_error";

export class ApiError extends Error {
  readonly code: ApiErrorCode;
  readonly requestId?: string;

  constructor(code: ApiErrorCode, requestId?: string) {
    super(code);
    this.name = "ApiError";
    this.code = code;
    this.requestId = requestId;
  }
}

const KNOWN_SERVER_ERROR_CODES = new Set<ApiErrorCode>([
  "request_too_large",
  "invalid_request",
  "quota_exhausted",
  "invalid_upstream_answer",
  "service_unavailable",
  "dependency_timeout",
]);

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function isNonEmptyString(value: unknown): value is string {
  return typeof value === "string" && value.trim().length > 0;
}

function isLanguage(value: unknown): value is Language {
  return value === "en" || value === "fr";
}

function isNullableInteger(value: unknown): value is number | null {
  return (
    value === null || (typeof value === "number" && Number.isInteger(value))
  );
}

function isStringArray(value: unknown): value is string[] {
  return (
    Array.isArray(value) && value.every((item) => typeof item === "string")
  );
}

function isSafeHttpUrl(value: unknown): value is string {
  if (!isNonEmptyString(value)) {
    return false;
  }
  try {
    const parsed = new URL(value);
    return parsed.protocol === "https:" || parsed.protocol === "http:";
  } catch {
    return false;
  }
}

function isCitation(value: unknown): value is Citation {
  if (!isRecord(value)) {
    return false;
  }
  return (
    isNonEmptyString(value.citation_id) &&
    isNonEmptyString(value.quote) &&
    isNonEmptyString(value.title) &&
    isNonEmptyString(value.publisher) &&
    isSafeHttpUrl(value.canonical_url) &&
    isNonEmptyString(value.locator) &&
    isNonEmptyString(value.authority) &&
    isNonEmptyString(value.source_version) &&
    isNonEmptyString(value.source_date_kind) &&
    isNonEmptyString(value.source_date_value) &&
    isNonEmptyString(value.source_date_precision) &&
    isLanguage(value.language) &&
    isNullableInteger(value.pdf_page_start) &&
    isNullableInteger(value.pdf_page_end)
  );
}

function isClaim(value: unknown): value is Claim {
  if (!isRecord(value)) {
    return false;
  }
  return (
    isNonEmptyString(value.text) &&
    Array.isArray(value.citations) &&
    value.citations.every(isCitation)
  );
}

function isAnswerResponse(value: unknown): value is AnswerResponse {
  if (!isRecord(value)) {
    return false;
  }
  if (
    !isLanguage(value.language) ||
    !isStringArray(value.caveats) ||
    typeof value.needs_legal_disclaimer !== "boolean"
  ) {
    return false;
  }

  switch (value.status) {
    case "complete":
      return Array.isArray(value.claims) && value.claims.every(isClaim);
    case "partial":
      return (
        Array.isArray(value.claims) &&
        value.claims.every(isClaim) &&
        isStringArray(value.unsupported_parts)
      );
    case "abstention":
      return isNonEmptyString(value.abstention_reason);
    default:
      return false;
  }
}

function errorCodeFromStatus(status: number): ApiErrorCode {
  switch (status) {
    case 413:
      return "request_too_large";
    case 422:
      return "invalid_request";
    case 429:
      return "quota_exhausted";
    case 502:
      return "invalid_upstream_answer";
    case 503:
      return "service_unavailable";
    case 504:
      return "dependency_timeout";
    default:
      return "unknown_error";
  }
}

function extractServerError(
  payload: unknown,
  status: number,
): { code: ApiErrorCode; requestId?: string } {
  let code = errorCodeFromStatus(status);
  let requestId: string | undefined;

  if (isRecord(payload) && isRecord(payload.error)) {
    const rawCode = payload.error.code;
    if (
      typeof rawCode === "string" &&
      KNOWN_SERVER_ERROR_CODES.has(rawCode as ApiErrorCode)
    ) {
      code = rawCode as ApiErrorCode;
    }
    if (isNonEmptyString(payload.error.request_id)) {
      requestId = payload.error.request_id.trim();
    }
  }

  return { code, requestId };
}

export async function submitAnswer(
  request: AnswerRequest,
): Promise<AnswerResponse> {
  let response: Response;
  try {
    response = await fetch("/api/answer", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        question: request.question.trim(),
        language: request.language,
      }),
    });
  } catch {
    throw new ApiError("transport_error");
  }

  if (!response.ok) {
    let payload: unknown = null;
    try {
      payload = await response.json();
    } catch {
      payload = null;
    }
    const { code, requestId } = extractServerError(payload, response.status);
    throw new ApiError(code, requestId);
  }

  let data: unknown;
  try {
    data = await response.json();
  } catch {
    throw new ApiError("invalid_response");
  }

  if (!isAnswerResponse(data)) {
    throw new ApiError("invalid_response");
  }

  return data;
}

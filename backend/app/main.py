import json
import logging
import os
from collections.abc import Callable
from contextlib import ExitStack, asynccontextmanager
from pathlib import Path
from time import perf_counter
from typing import Protocol
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from openai import APIConnectionError, APITimeoutError, RateLimitError
from pydantic import TypeAdapter, ValidationError
from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from backend.app.schemas import AnswerResult
from knowledge_copilot.generation import runtime
from knowledge_copilot.generation.provider import GenerationRequestError
from knowledge_copilot.generation.quote_alignment import QuoteAlignmentError
from knowledge_copilot.generation.rerank_backend import load_rerank_operation
from knowledge_copilot.generation.resources import load_answer_resources
from knowledge_copilot.generation.response import GenerationResponseError
from knowledge_copilot.generation.tracing import capture_rag_trace
from knowledge_copilot.generation.validation import AnswerValidationError
from knowledge_copilot.retrieval.api_usage import capture_request_usage
from knowledge_copilot.retrieval.embeddings import create_embedding_client

from .admission import AdmissionDenied
from .admission_budget import usd_to_micros
from .admission_store import AdmissionSuspended, AdmissionUnavailable
from .api import create_router
from .azure_admission import open_azure_admission

# This module lives at <project_root>/backend/app/main.py, so the resolved
# parents are:
#   parents[0] -> <project_root>/backend/app
#   parents[1] -> <project_root>/backend      <- NOT the project root
#   parents[2] -> <project_root>              <- project root
ROOT = Path(__file__).resolve().parents[2]
MAX_BODY_BYTES = 16 * 1024
MAX_INPUT_TOKENS = 16_000
MAX_OUTPUT_TOKENS = 4096
ABSTENTION_REASONS = {
    "en": "The retrieved evidence is insufficient.",
    "fr": "Les passages consultés ne suffisent pas à répondre à la question.",
}
logger = logging.getLogger("uvicorn.error")
CORPUS_VERSION = "v2"


def demo_corpus_root() -> Path:
    configured_root = os.getenv("DEMO_CORPUS_ROOT", "").strip()
    return Path(configured_root) if configured_root else ROOT


class InvalidUpstreamAnswerError(Exception):
    pass


class ReconcileRequest(Protocol):
    def __call__(self, request_id: str, *, actual_micros: int | None) -> None: ...


def _error_response(
    status_code: int, code: str, request_id: str | None = None
) -> JSONResponse:
    resolved_request_id = request_id.strip() if isinstance(request_id, str) else ""
    if not resolved_request_id:
        resolved_request_id = str(uuid4())
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "request_id": resolved_request_id,
            }
        },
    )


def _parse_content_length(scope: Scope) -> int | None:
    # The b prefix marks a bytes literal: in ASGI, header names and values
    # arrive as bytes, so they are compared as bytes (b"content-length").
    for name, value in scope.get("headers", ()):
        if name.lower() == b"content-length":
            try:
                return int(value.decode("ascii").strip())
            except ValueError:
                return None
    return None


def _handle_core_error(request: Request, exc: Exception) -> JSONResponse:
    request_id = getattr(request.state, "request_id", None)
    target = (
        exc.__cause__
        if isinstance(exc, GenerationRequestError) and exc.__cause__ is not None
        else exc
    )

    if isinstance(target, APITimeoutError):
        status_code, code = 504, "dependency_timeout"
    elif isinstance(target, (RateLimitError, AdmissionDenied)):
        status_code, code = 429, "quota_exhausted"
    elif isinstance(
        target,
        (
            InvalidUpstreamAnswerError,
            GenerationRequestError,
            GenerationResponseError,
            AnswerValidationError,
            QuoteAlignmentError,
            ValidationError,
        ),
    ):
        status_code, code = 502, "invalid_upstream_answer"
    elif isinstance(
        target,
        (
            APIConnectionError,
            FileNotFoundError,
            ValueError,
            RuntimeError,
            AdmissionUnavailable,
        ),
    ):
        status_code, code = 503, "service_unavailable"
    else:
        status_code, code = 502, "invalid_upstream_answer"

    trace = getattr(request.state, "api_trace", None)
    if trace is not None:
        trace["error_code"] = code

    response = _error_response(status_code, code, request_id)
    logger.warning(
        "Handled core error: status=%s code=%s exc_type=%s",
        status_code,
        code,
        type(target).__name__,
    )
    return response


class RequestIdMiddleware:
    """ASGI middleware that attaches an `X-Request-ID` header and logs API traces."""

    def __init__(self, app: ASGIApp, *, release_id: str) -> None:
        self.app = app
        self.release_id = release_id

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        started = perf_counter()
        request_id = str(uuid4())
        state = scope.setdefault("state", {})
        state["request_id"] = request_id

        # The middleware observes both normal responses and the `413`/`422` ones, which end before the RAG.
        trace: dict[str, str | int | float | None] | None = None
        if scope["method"] == "POST" and scope["path"] == "/api/answer":
            trace = {
                "event": "api_request_completed",
                "request_id": request_id,
                "answer_status": None,
                "error_code": None,
                "admission": "not_attempted",
                "quota_reason": None,
                "reserved_micros": None,
                "actual_micros": None,
                "reconciliation": "not_attempted",
                "release_id": self.release_id,
                "corpus_version": CORPUS_VERSION,
            }
            state["api_trace"] = trace

        response_started = False

        async def send_with_request_id(message: Message) -> None:
            nonlocal response_started

            if message["type"] == "http.response.start":
                # The response status and headers have already been sent or are about to be sent.
                response_started = True
                headers = MutableHeaders(scope=message)
                headers["X-Request-ID"] = request_id

                # The timing measures from the moment the request enters the middleware until FastAPI starts sending the response.
                if trace is not None:
                    trace["status_code"] = message["status"]
                    trace["duration_ms"] = round((perf_counter() - started) * 1_000, 3)
                    logger.info("%s", json.dumps(trace))

            await send(message)

        try:
            await self.app(scope, receive, send_with_request_id)
        except Exception as exc:
            if trace is None or response_started:
                raise

            trace["answer_status"] = None
            trace["error_code"] = "service_unavailable"
            logger.error(
                "Unexpected API failure: request_id=%s exc_type=%s",
                request_id,
                type(exc).__name__,
            )
            response = _error_response(503, "service_unavailable", request_id)
            await response(scope, receive, send_with_request_id)


class BodySizeLimitMiddleware:
    def __init__(self, app: ASGIApp, *, max_bytes: int = MAX_BODY_BYTES) -> None:
        self.app = app
        self.max_bytes = max_bytes

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        content_length = _parse_content_length(scope)
        if content_length is not None and content_length > self.max_bytes:
            await self._send_too_large(scope, receive, send)
            return

        chunks: list[bytes] = []
        total_bytes = 0
        more_body = True

        while more_body:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            if message["type"] != "http.request":
                continue

            chunk = message.get("body", b"")
            total_bytes += len(chunk)
            if total_bytes > self.max_bytes:
                await self._send_too_large(scope, receive, send)
                return

            if chunk:
                chunks.append(chunk)
            more_body = message.get("more_body", False)

        body = b"".join(chunks)
        body_sent = False

        async def replay_receive() -> Message:
            nonlocal body_sent
            if not body_sent:
                body_sent = True
                return {"type": "http.request", "body": body, "more_body": False}
            return await receive()

        await self.app(scope, replay_receive, send)

    async def _send_too_large(self, scope: Scope, receive: Receive, send: Send) -> None:
        request_id = scope.get("state", {}).get("request_id")
        response = _error_response(413, "request_too_large", request_id)
        trace = scope.get("state", {}).get("api_trace")
        if trace is not None:
            trace["error_code"] = "request_too_large"
        await response(scope, receive, send)


def _format_selected_passage(passage: dict) -> str:
    citation_id = passage.get("citation_id", "?")
    locator = passage.get("locator")
    passage_language = passage.get("language")
    if locator and passage_language:
        return f"{citation_id}:{locator}({passage_language})"
    if locator:
        return f"{citation_id}:{locator}"
    return str(citation_id)


def answer_with_core(question, language, cache_query_embeddings=False) -> AnswerResult:
    """Answer a question with the knowledge copilot core pipeline.

    The core returns a raw answer payload together with the retrieved passages
    that back it. This function reshapes that payload into the frontend
    contract described by ``AnswerResult``:

    - An ``abstention`` reports a reason instead of claims.
    - Any other status expands every claim with the passage metadata of its
      cited evidence, so the frontend can render full citations.
    - A ``partial`` answer additionally reports the unsupported parts.

    Args:
        question: The natural language question to answer.
        language: Optional language hint used for retrieval and generation.
        cache_query_embeddings: When ``True``, reuse cached query embeddings
            instead of recomputing them for the question.

    Returns:
        A dictionary that matches the ``AnswerResult`` schema.

    Raises:
        InvalidUpstreamAnswerError: If a citation references a passage that is
            missing from the upstream result.
    """
    result = runtime.answer_question(
        question,
        root=ROOT,
        corpus_root=demo_corpus_root(),
        client_factory=create_embedding_client,
        rerank_factory=load_rerank_operation,
        corpus_version=CORPUS_VERSION,
        strategy="a",
        retrieval_path="reranked",
        source_language=None,
        language=language,
        max_input_tokens=MAX_INPUT_TOKENS,
        max_output_tokens=MAX_OUTPUT_TOKENS,
        cache_query_embeddings=cache_query_embeddings,
        cache_generation_prompt=False,
    )

    answer = result["answer"]
    status = answer["status"]

    # Fields that are present for every status.
    frontend_result = {
        "status": status,
        "language": language,
        "caveats": [] if status == "abstention" else answer["caveats"],
        "needs_legal_disclaimer": answer["needs_legal_disclaimer"],
    }

    if status == "abstention":
        # An abstention carries a fixed language-specific reason rather than grounded claims.
        frontend_result["abstention_reason"] = ABSTENTION_REASONS[language]
    else:
        # Index the passages by citation id to resolve the evidence quickly.
        passage_by_citation_id = {
            passage["citation_id"]: passage for passage in result["passages"]
        }
        claims = []
        for claim in answer["claims"]:
            text = claim["text"]
            citations = []
            for citation in claim["evidence"]:
                citation_id = citation["citation_id"]
                passage = passage_by_citation_id.get(citation_id)
                if passage is None:
                    # A dangling citation means the upstream result is invalid.
                    raise InvalidUpstreamAnswerError(
                        f"Missing passage for citation_id: {citation_id}"
                    )
                # Combine the quote with the metadata of the cited passage.
                citations.append(
                    {
                        "citation_id": citation_id,
                        "quote": citation["quote"],
                        "title": passage["title"],
                        "publisher": passage["publisher"],
                        "canonical_url": passage["canonical_url"],
                        "locator": passage["locator"],
                        "authority": passage["authority"],
                        "source_version": passage["source_version"],
                        "source_date_kind": passage["source_date_kind"],
                        "source_date_value": passage["source_date_value"],
                        "source_date_precision": passage["source_date_precision"],
                        "language": passage["language"],
                        "pdf_page_start": passage["pdf_page_start"],
                        "pdf_page_end": passage["pdf_page_end"],
                    }
                )

            claims.append({"text": text, "citations": citations})

        frontend_result["claims"] = claims

    if status == "partial":
        # Partial answers list the parts that could not be grounded.
        frontend_result["unsupported_parts"] = answer["unsupported_parts"]

    # Fail fast if the reshaped payload does not match the frontend schema.
    TypeAdapter(AnswerResult).validate_python(frontend_result)

    cited_ids = (
        list(
            dict.fromkeys(
                citation["citation_id"]
                for claim in frontend_result.get("claims", [])
                for citation in claim["citations"]
            )
        )
        if status != "abstention"
        else []
    )
    selected_summary = ", ".join(
        _format_selected_passage(passage) for passage in result.get("passages", [])
    )
    excluded_count = len(result.get("context", {}).get("excluded", []))
    logger.info(
        "Answer completed: status=%s language=%s selected=[%s] cited=[%s] excluded=%s",
        status,
        language,
        selected_summary,
        ", ".join(cited_ids),
        excluded_count,
    )

    return frontend_result


def default_check_readiness() -> None:
    # Step 1: load_answer_resources(...) + load the reranker with local_files_only=True
    load_answer_resources(demo_corpus_root(), "a", corpus_version=CORPUS_VERSION)

    reranker_config = json.loads(
        (ROOT / "configs/reranker.v1.json").read_text(encoding="utf-8")
    )
    load_rerank_operation(reranker_config, local_files_only=True)

    # Step 2: open and close create_embedding_client(...) using .env if it exists
    env_path = ROOT / ".env"
    with create_embedding_client(env_path if env_path.exists() else None):
        pass


def create_app(
    *,
    check_readiness: Callable[[], None] | None = None,
    answer_question=answer_with_core,
    admit_request: Callable[[str], int | None] | None = None,
    reconcile_request: ReconcileRequest | None = None,
) -> FastAPI:

    # Release identifier for this instance (defaults to "local" when unset).
    release_id = os.getenv("DEMO_RELEASE_ID", "local").strip() or "local"
    readiness_check = check_readiness or default_check_readiness
    is_ready = False
    # Admission callables are populated only after startup succeeds.
    active_admit: Callable[[str], int | None] | None = None
    active_reconcile: ReconcileRequest | None = None

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        nonlocal is_ready, active_admit, active_reconcile
        is_ready = False
        active_admit = None
        active_reconcile = None
        with ExitStack() as stack:
            try:
                readiness_check()
                if admit_request is not None:
                    # Reuse the admission and reconciliation functions supplied by the caller.
                    active_admit = admit_request
                    active_reconcile = reconcile_request
                else:
                    # Keep Azure admission resources open until the application lifespan ends.
                    active_admit, active_reconcile = stack.enter_context(
                        open_azure_admission(
                            max_input_tokens=MAX_INPUT_TOKENS,
                            max_output_tokens=MAX_OUTPUT_TOKENS,
                        )
                    )
                is_ready = True
            except Exception as exc:  # noqa: BLE001 - Keep app live on readiness failure.
                # Leave the app running, but prevent it from processing requests.
                active_admit = None
                active_reconcile = None
                logger.error("Readiness check failed: %s", type(exc).__name__)

            try:
                yield
            finally:
                # Clear runtime state and close context-managed resources during shutdown.
                is_ready = False
                active_admit = None
                active_reconcile = None

    app = FastAPI(
        title="Swiss Knowledge Copilot API",
        lifespan=lifespan,
        description=(
            "API for grounded question answering (grounded QA) over Swiss "
            "knowledge sources, with citations to the source documents."
        ),
        version="0.1.0",
    )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request, _exc: RequestValidationError
    ) -> JSONResponse:
        request_id = getattr(request.state, "request_id", None)
        trace = getattr(request.state, "api_trace", None)
        if trace is not None:
            trace["error_code"] = "invalid_request"
        return _error_response(422, "invalid_request", request_id)

    async def handle_core_error(request: Request, exc: Exception) -> JSONResponse:
        return _handle_core_error(request, exc)

    for exc_type in (
        InvalidUpstreamAnswerError,
        GenerationRequestError,
        GenerationResponseError,
        AnswerValidationError,
        QuoteAlignmentError,
        APITimeoutError,
        RateLimitError,
        APIConnectionError,
        FileNotFoundError,
        ValueError,
        RuntimeError,
        AdmissionDenied,
        AdmissionUnavailable,
    ):
        app.add_exception_handler(exc_type, handle_core_error)

    def check_is_ready():
        return is_ready and active_admit is not None

    def answer_if_ready(request: Request, question, language) -> AnswerResult:
        if not check_is_ready():
            raise AdmissionUnavailable("The answer service is not ready")

        admit = active_admit
        if admit is None:
            raise AdmissionUnavailable("The answer service is not ready")

        trace = request.state.api_trace
        request_id = request.state.request_id
        try:
            reserved_micros = admit(request_id)

        except AdmissionDenied as exc:
            trace["admission"] = "denied"
            if exc.reason in ("minute_limit", "daily_limit", "monthly_allowance"):
                trace["quota_reason"] = exc.reason
            raise  # Let the error handler return HTTP 429

        except AdmissionSuspended:
            trace["admission"] = "suspended"
            raise  # Let the error handler return HTTP 503

        except AdmissionUnavailable:
            trace["admission"] = "unavailable"
            raise  # Let the error handler return HTTP 503

        else:
            # Record admission only after the reservation succeeds.
            trace["admission"] = "admitted"
            if type(reserved_micros) is int and reserved_micros > 0:
                trace["reserved_micros"] = reserved_micros

            def emit_stage(stage: str, outcome: str, duration_ms: float) -> None:
                event = {
                    "event": "rag_stage_completed",
                    "request_id": request_id,
                    "release_id": release_id,
                    "corpus_version": CORPUS_VERSION,
                    "stage": stage,
                    "outcome": outcome,
                    "duration_ms": duration_ms,
                }
                logger.info("%s", json.dumps(event))

        with capture_request_usage() as usage, capture_rag_trace(emit_stage):
            try:
                result = answer_question(question, language)
                status = (
                    result.get("status")
                    if isinstance(result, dict)
                    else getattr(result, "status", None)
                )
                if status in ("complete", "partial", "abstention"):
                    trace["answer_status"] = status
                return result

            finally:
                if active_reconcile is not None:
                    confirmed_cost_usd = usage.confirmed_cost_usd()
                    actual_micros = (
                        None
                        if confirmed_cost_usd is None
                        else usd_to_micros(confirmed_cost_usd)
                    )
                    trace["actual_micros"] = actual_micros

                    try:
                        active_reconcile(request_id, actual_micros=actual_micros)

                    except AdmissionUnavailable as exc:
                        # The amount may be known, but the table update could not be confirmed
                        trace["reconciliation"] = "failed"
                        logger.warning(
                            "Request usage reconciliation failed: request_id=%s exc_type=%s",
                            request_id,
                            type(exc).__name__,
                        )

                    else:
                        if actual_micros is None:
                            # The cost is unknown and the reservation is retained
                            trace["reconciliation"] = "retained"
                        else:
                            # The cost is confirmed and the reconciliation completed successfully
                            trace["reconciliation"] = "settled"

    app.add_middleware(BodySizeLimitMiddleware, max_bytes=MAX_BODY_BYTES)
    app.add_middleware(RequestIdMiddleware, release_id=release_id)
    app.include_router(
        create_router(answer_question=answer_if_ready, check_is_ready=check_is_ready)
    )

    frontend_dist = ROOT / "frontend" / "dist"
    if frontend_dist.is_dir():
        app.mount(
            "/",
            StaticFiles(directory=frontend_dist, html=True),
            name="frontend",
        )

    return app

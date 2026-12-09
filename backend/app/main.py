import json
import logging
from collections.abc import Callable
from contextlib import asynccontextmanager
from pathlib import Path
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
from knowledge_copilot.generation.validation import AnswerValidationError
from knowledge_copilot.retrieval.api_usage import capture_request_usage
from knowledge_copilot.retrieval.embeddings import create_embedding_client

from .admission import AdmissionDenied
from .admission_budget import usd_to_micros
from .admission_store import AdmissionUnavailable
from .api import create_router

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

    response = _error_response(status_code, code, request_id)
    logger.warning(
        "Handled core error: status=%s code=%s exc_type=%s",
        status_code,
        code,
        type(target).__name__,
    )
    return response


class RequestIdMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request_id = str(uuid4())
        scope.setdefault("state", {})["request_id"] = request_id

        async def send_with_request_id(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                headers["X-Request-ID"] = request_id
            await send(message)

        await self.app(scope, receive, send_with_request_id)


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


def answer_with_core(question, language) -> AnswerResult:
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

    Returns:
        A dictionary that matches the ``AnswerResult`` schema.

    Raises:
        InvalidUpstreamAnswerError: If a citation references a passage that is
            missing from the upstream result.
    """
    result = runtime.answer_question(
        question,
        root=ROOT,
        client_factory=create_embedding_client,
        rerank_factory=load_rerank_operation,
        corpus_version="v2",
        strategy="a",
        retrieval_path="reranked",
        source_language=None,
        language=language,
        max_input_tokens=MAX_INPUT_TOKENS,
        max_output_tokens=MAX_OUTPUT_TOKENS,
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
    load_answer_resources(ROOT, "a", corpus_version="v2")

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
    admit_request: Callable[[str], None] | None = None,
    reconcile_request: ReconcileRequest | None = None,
) -> FastAPI:

    readiness_check = check_readiness or default_check_readiness
    is_ready = False

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        nonlocal is_ready
        is_ready = False
        try:
            readiness_check()
            is_ready = True
        except Exception as exc:  # noqa: BLE001 - Keep app live on readiness failure.
            logger.error("Readiness check failed: %s", type(exc).__name__)
        yield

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
        return is_ready and admit_request is not None

    def answer_if_ready(request: Request, question, language) -> AnswerResult:
        if not check_is_ready():
            raise AdmissionUnavailable("The answer service is not ready")

        request_id = request.state.request_id
        admit_request(request_id)
        with capture_request_usage() as usage:
            try:
                return answer_question(question, language)
            finally:
                if reconcile_request is not None:
                    confirmed_cost_usd = usage.confirmed_cost_usd()
                    actual_micros = (
                        None
                        if confirmed_cost_usd is None
                        else usd_to_micros(confirmed_cost_usd)
                    )
                    try:
                        reconcile_request(request_id, actual_micros=actual_micros)
                    except AdmissionUnavailable as exc:
                        logger.warning(
                            "Request usage reconciliation failed: request_id=%s exc_type=%s",
                            request_id,
                            type(exc).__name__,
                        )

    app.add_middleware(BodySizeLimitMiddleware, max_bytes=MAX_BODY_BYTES)
    app.add_middleware(RequestIdMiddleware)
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

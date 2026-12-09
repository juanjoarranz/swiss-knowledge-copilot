from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from backend.app.schemas import AnswerRequest, AnswerResult


class ProviderTimeoutError(Exception):
    """Raised when an answer provider exceeds its response time limit."""


class ProviderUnavailableError(Exception):
    """Raised when an answer provider cannot be reached or is offline."""


class InvalidProviderResponseError(Exception):
    """Raised when an answer provider returns a malformed or unexpected response."""


def create_router(*, answer_question, check_is_ready) -> APIRouter:
    router = APIRouter()

    @router.get("/healthz")
    def healthz():
        return {"status": "ok"}

    @router.get("/readyz")
    def readyz():
        if check_is_ready():
            return {"status": "ready"}
        return JSONResponse(status_code=503, content={"status": "not_ready"})

    @router.post("/api/answer", response_model=AnswerResult)
    def answer(payload: AnswerRequest, request: Request):
        return answer_question(request, payload.question, payload.language)

    return router

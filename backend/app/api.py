from fastapi import APIRouter

from backend.app.schemas import AnswerRequest, AnswerResult


class ProviderTimeoutError(Exception):
    """Raised when an answer provider exceeds its response time limit."""


class ProviderUnavailableError(Exception):
    """Raised when an answer provider cannot be reached or is offline."""


class InvalidProviderResponseError(Exception):
    """Raised when an answer provider returns a malformed or unexpected response."""


def create_router(*, answer_question) -> APIRouter:
    router = APIRouter()

    @router.post("/api/answer", response_model=AnswerResult)
    def answer(payload: AnswerRequest):
        return answer_question(payload.question, payload.language)

    return router

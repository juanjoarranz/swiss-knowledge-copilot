from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
)


class AnswerRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1_000)
    ]
    language: Literal["en", "fr"]


class AnswerResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    language: Literal["en", "fr"]
    caveats: list[str]
    needs_legal_disclaimer: bool


class Citation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    citation_id: str
    quote: str
    title: str
    publisher: str
    canonical_url: str
    locator: str
    authority: str
    source_version: str
    source_date_kind: str
    source_date_value: str
    source_date_precision: str
    language: Literal["en", "fr"]
    pdf_page_start: int | None
    pdf_page_end: int | None


class Claim(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str
    citations: list[Citation]


class CompleteResponse(AnswerResponse):
    status: Literal["complete"]
    claims: list[Claim]


class PartialResponse(AnswerResponse):
    status: Literal["partial"]
    claims: list[Claim]
    unsupported_parts: list[str]


class AbstentionResponse(AnswerResponse):
    status: Literal["abstention"]
    abstention_reason: str


AnswerResult = Annotated[
    CompleteResponse | PartialResponse | AbstentionResponse,
    Field(discriminator="status"),
]

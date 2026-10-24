from copy import deepcopy

from knowledge_copilot.generation.prompt import ALLOWED_LANGUAGES
from knowledge_copilot.generation.validation import (
    AnswerValidationError,
    validate_answer,
)
from knowledge_copilot.utils.validations import validate_nonempty_string

# The only alignment method implemented so far: the quote and the passage
# excerpt differ in whitespace only.
QUOTE_ALIGNMENT_METHOD = "whitespace"


class QuoteAlignmentError(ValueError):
    """Raised when a quote cannot be aligned to exactly one passage excerpt."""


def _normalize_whitespace_with_spans(
    text: str,
) -> tuple[str, list[tuple[int, int]]]:
    """Collapse whitespace runs and keep the original span of every character.

    Every sequence of characters recognized by ``str.isspace()`` becomes a
    single space, and the leading and trailing whitespace is dropped. The
    other characters are left untouched, so words, case, punctuation, accents
    and hyphens keep their original form.

    Args:
        text: The text to normalize.

    Returns:
        A tuple with the normalized text and the list of ``[start, end)``
        intervals of the original text that produced each normalized
        character, in the same order. A normalized space can cover several
        original characters, such as ``" \\n"``.
    """
    # Each unit is a (normalized character, original start, original end) triple.
    units: list[tuple[str, int, int]] = []
    index = 0
    length = len(text)
    while index < length:
        char = text[index]
        if char.isspace():
            run_start = index
            while index < length and text[index].isspace():
                index += 1
            units.append((" ", run_start, index))
        else:
            units.append((char, index, index + 1))
            index += 1

    # Drop the leading and the trailing whitespace units.
    first = 0
    last = len(units)
    while first < last and units[first][0] == " ":
        first += 1
    while last > first and units[last - 1][0] == " ":
        last -= 1
    units = units[first:last]

    normalized = "".join(unit[0] for unit in units)
    spans = [(unit[1], unit[2]) for unit in units]
    return normalized, spans


def _find_all_occurrences(haystack: str, needle: str) -> list[int]:
    """Return every start index where ``needle`` occurs in ``haystack``.

    Args:
        haystack: The text to search into.
        needle: The text to search for.

    Returns:
        The ascending list of start indices of every occurrence, overlapping
        ones included. The list is empty when the needle does not occur.
    """
    positions: list[int] = []
    start = haystack.find(needle)
    while start != -1:
        positions.append(start)
        start = haystack.find(needle, start + 1)
    return positions


def align_quote_to_passage(quote, passage_text) -> str:
    """Align a quote to the exact excerpt of the passage that supports it.

    The quote must appear literally in the passage, or differ from it only in
    whitespace. The returned excerpt is always a slice of the original
    passage, so it keeps the source formatting.

    Args:
        quote: The quoted text to align.
        passage_text: The passage the quote is expected to come from.

    Returns:
        The excerpt of ``passage_text`` that the quote refers to. It is the
        quote itself when the quote occurs literally in the passage, and the
        matching excerpt of the original passage otherwise.

    Raises:
        ValueError: If the quote or the passage is not a non-empty string
            that contains non-whitespace characters.
        QuoteAlignmentError: If the quote does not occur in the passage even
            after normalizing the whitespace, or if it occurs at more than one
            position, because no single excerpt can be chosen with certainty.
    """
    validate_nonempty_string(
        quote,
        "quote must be a non-empty string, not whitespace-only",
    )
    validate_nonempty_string(
        passage_text,
        "passage_text must be a non-empty string, not whitespace-only",
    )

    # The quote already matches the passage verbatim.
    if quote in passage_text:
        return quote

    normalized_quote, _ = _normalize_whitespace_with_spans(quote)
    normalized_passage, spans = _normalize_whitespace_with_spans(passage_text)

    occurrences = _find_all_occurrences(normalized_passage, normalized_quote)
    if not occurrences:
        raise QuoteAlignmentError(
            "Quote not found in the passage, not even after whitespace normalization"
        )
    if len(occurrences) > 1:
        raise QuoteAlignmentError(
            f"Quote found {len(occurrences)} times in the passage, so the "
            "intended excerpt is ambiguous"
        )

    # Translate the normalized match back into a slice of the original passage.
    match_start = occurrences[0]
    match_end = match_start + len(normalized_quote) - 1
    return passage_text[spans[match_start][0] : spans[match_end][1]]


def _extract_claims(answer) -> list:
    """Return the claims of the answer after checking the traversal structure.

    Args:
        answer: The deserialized model response.

    Returns:
        The list of claims of the answer.

    Raises:
        AnswerValidationError: If the answer is not a mapping or its claims
            are not a list.
    """
    if not isinstance(answer, dict):
        raise AnswerValidationError(
            "answer must be a non-empty dict deserialized from the model response"
        )
    claims = answer.get("claims")
    if not isinstance(claims, list):
        raise AnswerValidationError(
            f"claims must be an array, got {type(claims).__name__}"
        )
    return claims


def _extract_evidence(claim, claim_index: int) -> list:
    """Return the evidence of a claim after checking the traversal structure.

    Args:
        claim: The claim to read.
        claim_index: Position of the claim in the claims list, used in the
            error messages.

    Returns:
        The list of evidence references of the claim.

    Raises:
        AnswerValidationError: If the claim is not a mapping or its evidence
            is not a list.
    """
    if not isinstance(claim, dict):
        raise AnswerValidationError(
            f"claims[{claim_index}] must be an object, got {type(claim).__name__}"
        )
    evidence = claim.get("evidence")
    if not isinstance(evidence, list):
        raise AnswerValidationError(
            f"claims[{claim_index}].evidence must be an array, "
            f"got {type(evidence).__name__}"
        )
    return evidence


def _extract_reference(reference, claim_index: int, evidence_index: int) -> tuple:
    """Return the citation ID and the quote of an evidence reference.

    Args:
        reference: The evidence reference to read.
        claim_index: Position of the claim in the claims list, used in the
            error messages.
        evidence_index: Position of the reference in the evidence list, used
            in the error messages.

    Returns:
        A tuple with the citation ID and the quote of the reference.

    Raises:
        AnswerValidationError: If the reference is not a mapping, or if its
            citation ID or its quote is not a non-empty string.
    """
    location = f"claims[{claim_index}].evidence[{evidence_index}]"
    if not isinstance(reference, dict):
        raise AnswerValidationError(
            f"{location} must be an object, got {type(reference).__name__}"
        )
    citation_id = reference.get("citation_id")
    if not isinstance(citation_id, str) or not citation_id.strip():
        raise AnswerValidationError(
            f"{location}.citation_id must be a non-empty string"
        )
    quote = reference.get("quote")
    if not isinstance(quote, str) or not quote.strip():
        raise AnswerValidationError(f"{location}.quote must be a non-empty string")
    return citation_id, quote


def prepare_answer_evidence(answer, passages, *, language) -> dict:
    """Align the answer quotes to the passages and validate the result.

    Walk the claims and their evidence of the answer, align every quote to
    the excerpt of the passage named by its citation ID, and record the
    adjustments that were needed. The answer is never modified in place:
    the alignment runs on a deep copy, so the caller keeps the original
    response even when an error is raised after some quote was aligned.

    Args:
        answer: The deserialized model response with the fields defined by
            ``answer_text_format()``.
        passages: Collection of passage mappings with unique citation IDs
            and the source text in the text field.
        language: Requested answer language, either "en" or "fr".

    Returns:
        A dict with the prepared and validated answer under the "answer" key,
        and the list of the applied adjustments under the "quote_alignments"
        key. Every adjustment holds the claim and evidence indexes, the
        citation ID, the original quote, the aligned quote, and the
        "whitespace" method. The answer keeps its own seven fields.

    Raises:
        ValueError: If the requested language is unsupported or the passages
            contain duplicated citation IDs.
        AnswerValidationError: If the answer structure is malformed, if a
            citation ID does not exist in the passages, if the text of a
            passage is unusable, or if the prepared answer does not pass the
            full answer validation.
        QuoteAlignmentError: If a quote cannot be aligned to exactly one
            excerpt of the passage named by its citation ID.
    """
    # 1) Reject the configuration errors before choosing any source.
    # -----------------------------------------------------------------------
    if language not in ALLOWED_LANGUAGES:
        raise ValueError(f"language must be 'en' or 'fr', got {language!r}")

    # The passages are traversed twice: to index them and to validate the
    # prepared answer. Materialize them so a one-shot iterator works too.
    passages = list(passages)

    passage_by_citation_id: dict = {}
    for passage in passages:
        if not isinstance(passage, dict):
            raise ValueError(  # noqa: TRY004
                f"passage must be a mapping, got {type(passage).__name__}"
            )
        citation_id = passage.get("citation_id")
        if citation_id in passage_by_citation_id:
            raise ValueError(f"Duplicate citation_id: {citation_id!r}")
        passage_by_citation_id[citation_id] = passage

    # 2) Work on a deep copy, so the caller's answer is never modified.
    # -----------------------------------------------------------------------
    prepared = deepcopy(answer)

    # 3) Check the minimal structure needed to walk the evidence.
    # -----------------------------------------------------------------------
    claims = _extract_claims(prepared)
    quote_alignments: list[dict] = []

    # 4) Align every quote against the passage named by its citation ID.
    # -----------------------------------------------------------------------
    for claim_index, claim in enumerate(claims):
        evidence = _extract_evidence(claim, claim_index)
        for evidence_index, reference in enumerate(evidence):
            citation_id, quote = _extract_reference(
                reference, claim_index, evidence_index
            )

            # The passage is the one named by the citation ID, never another.
            passage = passage_by_citation_id.get(citation_id)
            if passage is None:
                raise AnswerValidationError(
                    f"claims[{claim_index}].evidence[{evidence_index}]."
                    f"citation_id {citation_id!r} does not exist in passages"
                )
            passage_text = passage.get("text")
            if not isinstance(passage_text, str) or not passage_text.strip():
                raise AnswerValidationError(
                    f"passage {citation_id!r} must have a non-empty text"
                )

            # 5) A failed alignment propagates as a QuoteAlignmentError.
            aligned_quote = align_quote_to_passage(quote, passage_text)

            # 6) Record only the quotes that the alignment actually changed.
            if aligned_quote != quote:
                reference["quote"] = aligned_quote
                quote_alignments.append(
                    {
                        "claim_index": claim_index,
                        "evidence_index": evidence_index,
                        "citation_id": citation_id,
                        "original_quote": quote,
                        "aligned_quote": aligned_quote,
                        "method": QUOTE_ALIGNMENT_METHOD,
                    }
                )

    # 7) The prepared answer must pass the full answer validation.
    # -----------------------------------------------------------------------
    validate_answer(prepared, passages, language=language)

    return {"answer": prepared, "quote_alignments": quote_alignments}

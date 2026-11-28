from copy import deepcopy

from knowledge_copilot.generation.prompt import ALLOWED_LANGUAGES
from knowledge_copilot.generation.validation import (
    AnswerValidationError,
    validate_answer,
)
from knowledge_copilot.utils.validations import validate_nonempty_string

# Keep whitespace-only adjustments distinguishable from apostrophe equivalence.
QUOTE_ALIGNMENT_METHOD = "whitespace"
APOSTROPHE_ALIGNMENT_METHOD = "whitespace+apostrophe"
LINE_WRAP_ALIGNMENT_METHOD = "whitespace+apostrophe+line-wrap"
INITIAL_CASE_ALIGNMENT_METHOD = "whitespace+apostrophe+initial-case"
LINE_WRAP_INITIAL_CASE_ALIGNMENT_METHOD = (
    "whitespace+apostrophe+line-wrap+initial-case"
)
KERNING_SPACE_ALIGNMENT_METHOD = "whitespace+apostrophe+line-wrap+kerning-space"
KERNING_SPACE_INITIAL_CASE_ALIGNMENT_METHOD = (
    "whitespace+apostrophe+line-wrap+kerning-space+initial-case"
)


class QuoteAlignmentError(ValueError):
    """Raised when a quote cannot be aligned to exactly one passage excerpt."""


def _normalize_whitespace_with_spans(
    text: str,
    *,
    join_wrapped_words: bool = False,
    drop_wrapped_newline: bool = False,
) -> tuple[str, list[tuple[int, int]]]:
    """Collapse whitespace runs and keep the original span of every character.

    Every sequence of characters recognized by ``str.isspace()`` becomes a
    single space, and the leading and trailing whitespace is dropped. The
    Other characters are left untouched. When ``join_wrapped_words`` is true,
    a hyphen between letters at a physical line break is removed together
    with the line break. When ``drop_wrapped_newline`` is true, the hyphen is
    preserved and only the physical line break is removed. Both modes are only
    used after stricter matches fail.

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
        if (
            (join_wrapped_words or drop_wrapped_newline)
            and char == "-"
            and index
            and text[index - 1].isalpha()
        ):
            next_index = index + 1
            while next_index < length and text[next_index] in " \t":
                next_index += 1
            if next_index < length and text[next_index] == "\r":
                next_index += 1
            if next_index < length and text[next_index] == "\n":
                next_index += 1
                while next_index < length and text[next_index] in " \t":
                    next_index += 1
                if next_index < length and text[next_index].islower():
                    if drop_wrapped_newline:
                        units.append(("-", index, index + 1))
                    index = next_index
                    continue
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


def _differs_only_in_initial_letter_case(quote: str, source: str) -> bool:
    initial_variant = quote[0].upper()
    return (
        quote[0].islower()
        and len(initial_variant) == 1
        and initial_variant == source[0]
        and quote[1:] == source[1:]
    )


def _find_kerning_space_matches(
    folded_passage: str,
    spans: list[tuple[int, int]],
    passage_text: str,
    folded_quote: str,
) -> list[tuple[int, int]]:
    """Find matches allowing at most one PDF single-space split per quote word.

    A passage space may be bridged only when it is a single horizontal ASCII
    space ``" "`` in ``passage_text`` sitting between an alphabetic character
    and a lowercase letter.
    """
    passage_len = len(folded_passage)
    quote_len = len(folded_quote)
    is_kerning_space = [
        (
            folded_passage[index] == " "
            and 0 < index < passage_len - 1
            and passage_text[spans[index][0] : spans[index][1]] == " "
            and folded_passage[index - 1].isalpha()
            and folded_passage[index + 1].islower()
        )
        for index in range(passage_len)
    ]
    if not any(is_kerning_space):
        return []

    matches: list[tuple[int, int]] = []
    first_char = folded_quote[0]
    for start in range(passage_len):
        if folded_passage[start] != first_char:
            continue

        pi = start
        qi = 0
        word_bridges = 0
        while qi < quote_len and pi < passage_len:
            quote_char = folded_quote[qi]
            if folded_passage[pi] == quote_char:
                if not quote_char.isalpha():
                    word_bridges = 0
                pi += 1
                qi += 1
            elif (
                qi > 0
                and folded_quote[qi - 1].isalpha()
                and quote_char.islower()
                and word_bridges == 0
                and is_kerning_space[pi]
                and pi + 1 < passage_len
                and folded_passage[pi + 1] == quote_char
            ):
                word_bridges = 1
                pi += 2
                qi += 1
            else:
                break

        if qi == quote_len:
            matches.append((start, pi - 1))

    return matches


def align_quote_to_passage(quote, passage_text) -> str:
    """Align a quote to the exact excerpt of the passage that supports it.

    The quote must appear literally in the passage, differ only in whitespace,
    or use U+2019 where the passage uses U+0027 (or the reverse). A word split
    by a hyphen at a physical line break can match its joined form. As a last
    fallback, a lowercase initial letter of the quote may match its uppercase
    form in the source, and a word split by a single horizontal PDF kerning
    space in the passage (between an alphabetic character and a lowercase
    letter) may match its joined form at most once per word. The returned
    excerpt is always a slice of the original passage, preserving its exact
    characters and formatting.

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
        QuoteAlignmentError: If the quote does not occur after the permitted
            normalizations, or if more than one source excerpt matches at the
            same matching level.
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
        # Both apostrophe forms occupy one character, so the source spans above
        # remain valid after folding them for comparison.
        folded_quote = normalized_quote.replace("\u2019", "'")
        folded_passage = normalized_passage.replace("\u2019", "'")
        occurrences = _find_all_occurrences(folded_passage, folded_quote)
        if not occurrences:
            # Try both ways a line-wrapped PDF word can be flattened:
            # removing hyphen+newline ("compréhensible") or dropping only the
            # newline while keeping the hyphen ("compréhen-sible").
            wrap_variants: list[tuple[str, str, list[tuple[int, int]]]] = []
            for join_flag, drop_nl_flag in ((True, False), (False, True)):
                var_quote, _ = _normalize_whitespace_with_spans(
                    quote,
                    join_wrapped_words=join_flag,
                    drop_wrapped_newline=drop_nl_flag,
                )
                var_passage, var_spans = _normalize_whitespace_with_spans(
                    passage_text,
                    join_wrapped_words=join_flag,
                    drop_wrapped_newline=drop_nl_flag,
                )
                wrap_variants.append(
                    (
                        var_quote.replace("\u2019", "'"),
                        var_passage.replace("\u2019", "'"),
                        var_spans,
                    )
                )

            for var_quote, var_passage, var_spans in wrap_variants:
                occurrences = _find_all_occurrences(var_passage, var_quote)
                if occurrences:
                    normalized_quote = var_quote
                    spans = var_spans
                    break

            if not occurrences:
                for var_quote, var_passage, var_spans in wrap_variants:
                    initial_variant = var_quote[0].upper()
                    if var_quote[0].islower() and len(initial_variant) == 1:
                        occurrences = _find_all_occurrences(
                            var_passage, initial_variant + var_quote[1:]
                        )
                        if occurrences:
                            normalized_quote = var_quote
                            spans = var_spans
                            break

            if not occurrences:
                kerning_matches: list[tuple[int, int]] = []
                matched_spans: list[tuple[int, int]] = []
                for var_quote, var_passage, var_spans in wrap_variants:
                    kerning_matches = _find_kerning_space_matches(
                        var_passage, var_spans, passage_text, var_quote
                    )
                    if kerning_matches:
                        matched_spans = var_spans
                        break
                if not kerning_matches:
                    for var_quote, var_passage, var_spans in wrap_variants:
                        initial_variant = var_quote[0].upper()
                        if var_quote[0].islower() and len(initial_variant) == 1:
                            kerning_matches = _find_kerning_space_matches(
                                var_passage,
                                var_spans,
                                passage_text,
                                initial_variant + var_quote[1:],
                            )
                            if kerning_matches:
                                matched_spans = var_spans
                                break
                if not kerning_matches:
                    raise QuoteAlignmentError(
                        "Quote not found in the passage after whitespace, "
                        "apostrophe, line-wrap, initial-case, and "
                        "kerning-space normalization"
                    )
                if len(kerning_matches) > 1:
                    raise QuoteAlignmentError(
                        f"Quote found {len(kerning_matches)} times in the "
                        "passage, so the intended excerpt is ambiguous"
                    )
                match_start, match_end = kerning_matches[0]
                return passage_text[
                    matched_spans[match_start][0] : matched_spans[match_end][1]
                ]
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
        citation ID, the original quote, the aligned quote, and a method
        identifying the permitted whitespace, apostrophe, line-wrap, and
        initial-case adjustments. The answer keeps its own seven fields.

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
                normalized_quote, _ = _normalize_whitespace_with_spans(quote)
                normalized_aligned, _ = _normalize_whitespace_with_spans(aligned_quote)
                folded_quote = normalized_quote.replace("\u2019", "'")
                folded_aligned = normalized_aligned.replace("\u2019", "'")
                if normalized_quote == normalized_aligned:
                    method = QUOTE_ALIGNMENT_METHOD
                elif folded_quote == folded_aligned:
                    method = APOSTROPHE_ALIGNMENT_METHOD
                elif _differs_only_in_initial_letter_case(
                    folded_quote, folded_aligned
                ):
                    method = INITIAL_CASE_ALIGNMENT_METHOD
                else:
                    joined_quote, _ = _normalize_whitespace_with_spans(
                        quote, join_wrapped_words=True
                    )
                    joined_aligned, _ = _normalize_whitespace_with_spans(
                        aligned_quote, join_wrapped_words=True
                    )
                    dropped_nl_quote, _ = _normalize_whitespace_with_spans(
                        quote, drop_wrapped_newline=True
                    )
                    dropped_nl_aligned, _ = _normalize_whitespace_with_spans(
                        aligned_quote, drop_wrapped_newline=True
                    )
                    joined_folded_quote = joined_quote.replace("\u2019", "'")
                    joined_folded_aligned = joined_aligned.replace("\u2019", "'")
                    dropped_nl_folded_quote = dropped_nl_quote.replace("\u2019", "'")
                    dropped_nl_folded_aligned = dropped_nl_aligned.replace("\u2019", "'")
                    if (
                        joined_folded_quote == joined_folded_aligned
                        or dropped_nl_folded_quote == dropped_nl_folded_aligned
                    ):
                        method = LINE_WRAP_ALIGNMENT_METHOD
                    elif _differs_only_in_initial_letter_case(
                        joined_folded_quote,
                        joined_folded_aligned,
                    ) or _differs_only_in_initial_letter_case(
                        dropped_nl_folded_quote,
                        dropped_nl_folded_aligned,
                    ):
                        method = LINE_WRAP_INITIAL_CASE_ALIGNMENT_METHOD
                    elif (
                        joined_folded_quote[0].islower()
                        and len(joined_folded_quote[0].upper()) == 1
                        and joined_folded_quote[0].upper() == joined_folded_aligned[0]
                    ):
                        method = KERNING_SPACE_INITIAL_CASE_ALIGNMENT_METHOD
                    else:
                        method = KERNING_SPACE_ALIGNMENT_METHOD
                quote_alignments.append(
                    {
                        "claim_index": claim_index,
                        "evidence_index": evidence_index,
                        "citation_id": citation_id,
                        "original_quote": quote,
                        "aligned_quote": aligned_quote,
                        "method": method,
                    }
                )

    # 7) The prepared answer must pass the full answer validation.
    # -----------------------------------------------------------------------
    validate_answer(prepared, passages, language=language)

    return {"answer": prepared, "quote_alignments": quote_alignments}

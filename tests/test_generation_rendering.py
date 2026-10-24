"""EN/FR presentation that preserves content through Rich table wrapping."""

from copy import deepcopy

import pytest

from knowledge_copilot.generation.rendering import render_answer


@pytest.fixture
def result():
    passage = {
        "citation_id": "S1", "retrieval_id": "retrieval-1",
        "source_unit_id": "demo.fr#article-1", "doc_id": "demo",
        "language": "fr", "locator": "demo#article-1",
        "text": "Les données doivent être protégées. Une autre phrase.",
        "char_start": 0, "char_end": 53,
        "title": "Demonstration Source", "publisher": "Example Publisher",
        "canonical_url": "https://example.org/demo.fr.pdf",
        "authority": "unofficial_translation", "fetch_date": "2026-09-04",
        "source_version": "Edition 2025", "source_date_kind": "published",
        "source_date_value": "2025", "source_date_precision": "year",
        "raw_file": "demo.fr.pdf", "raw_sha256": "a" * 64,
        "source_format": "pdf", "pdf_page_start": 4, "pdf_page_end": 6,
    }
    return {
        "question": "What does the passage require?",
        "language": "en",
        "answer": {
            "status": "complete", "language": "en",
            "claims": [{
                "text": "The passage requires data protection.",
                "evidence": [{"citation_id": "S1", "quote": "doivent être protégées"}],
            }],
            "unsupported_parts": [], "caveats": [],
            "abstention_reason": None, "needs_legal_disclaimer": False,
        },
        "passages": [passage],
        "context": {
            "selected_retrieval_ids": ["retrieval-1"], "excluded": [],
            "source_tokens_upper_bound": 100,
            "source_token_count_method": "responses.input_tokens.count",
            "max_passages": 8, "max_source_tokens": 6000,
        },
        "generation": {
            "requested_model": "gpt-6-luna", "response_model": "gpt-6-luna",
            "response_id": "resp-offline", "reasoning_effort": "none",
            "max_output_tokens": 2048, "answer_format_name": "auditable_answer_v1",
        },
    }


def set_language(result, language):
    result["language"] = result["answer"]["language"] = language
    if language == "fr":
        result["question"] = "Que demande le passage ?"
        result["answer"]["claims"][0]["text"] = "Le passage exige la protection des données."


def display_content(text):
    """Ignore layout whitespace and Unicode table borders, preserving content.

    Rich may wrap within a URL or surround each continuation line with borders.
    Citation validity is checked separately; these assertions compare displayed
    characters without making the chosen table width part of the wording.
    """
    return "".join(
        char for char in text
        if not char.isspace() and not "\u2500" <= char <= "\u257f"
    )


def assert_visible(text, *values):
    content = display_content(text)
    for value in values:
        assert display_content(value) in content, f"Missing displayed content: {value!r}"


def assert_not_visible(text, *values):
    content = display_content(text)
    for value in values:
        assert display_content(value) not in content, f"Unexpected displayed content: {value!r}"


@pytest.mark.parametrize("language", ["en", "fr"])
def test_returns_text_without_printing_or_mutating_the_result(result, language, capsys):
    set_language(result, language)
    before = deepcopy(result)
    text = render_answer(result)
    assert isinstance(text, str) and text.strip()
    assert result == before
    assert capsys.readouterr() == ("", "")


@pytest.mark.parametrize("language", ["en", "fr"])
def test_preserves_the_question_claim_and_original_language_quotation(result, language):
    set_language(result, language)
    text = render_answer(result)
    assert_visible(
        text, result["question"], result["answer"]["claims"][0]["text"],
        "[S1]", "doivent être protégées",
    )


@pytest.mark.parametrize(
    "language, status, label",
    [("en", "complete", "Complete answer"), ("en", "partial", "Partial answer"),
     ("en", "abstention", "Abstention"), ("fr", "complete", "Réponse complète"),
     ("fr", "partial", "Réponse partielle"), ("fr", "abstention", "Abstention")],
)
def test_status_is_explicit_and_localized(result, language, status, label):
    set_language(result, language)
    answer = result["answer"]
    answer["status"] = status
    if status == "partial":
        answer["unsupported_parts"] = ["The consulted passages do not specify a deadline."]
    elif status == "abstention":
        answer.update(claims=[], abstention_reason="Insufficient retrieved evidence.")
    assert_visible(render_answer(result), label)


def test_partial_answer_displays_supported_claims_and_unsupported_parts(result):
    answer = result["answer"]
    answer.update(status="partial", unsupported_parts=["No deadline is supported."])
    text = render_answer(result)
    assert_visible(text, answer["claims"][0]["text"], answer["unsupported_parts"][0])
    assert_not_visible(text, "Complete answer")


def test_abstention_displays_the_original_reason_without_unused_source_citations(result):
    reason = "The consulted passages do not substantiate an answer."
    result["answer"].update(status="abstention", claims=[], abstention_reason=reason)
    text = render_answer(result)
    assert_visible(text, reason)
    assert_not_visible(text, "[S1]", result["passages"][0]["canonical_url"])


def test_caveats_are_preserved(result):
    result["answer"]["caveats"] = ["This answer is limited to the consulted passages."]
    assert_visible(render_answer(result), result["answer"]["caveats"][0])


def test_source_reference_contains_inspectable_public_provenance(result):
    text = render_answer(result)
    source = result["passages"][0]
    for key in ("title", "publisher", "canonical_url", "locator", "doc_id", "source_version"):
        assert_visible(text, source[key])
    assert_visible(text, "fr", "2026-09-04")


@pytest.mark.parametrize(
    "language, expected",
    [("en", "Unofficial translation"), ("fr", "Traduction non officielle")],
)
def test_unofficial_translations_are_labelled_explicitly(result, language, expected):
    set_language(result, language)
    assert_visible(render_answer(result), expected)


@pytest.mark.parametrize("authority", ["official", "institutional_publication"])
def test_other_authority_values_are_preserved_without_being_called_unofficial(result, authority):
    result["passages"][0]["authority"] = authority
    text = render_answer(result)
    assert_visible(text, authority)
    assert_not_visible(text, "Unofficial translation")


@pytest.mark.parametrize(
    "kind, label",
    [("in_force", "In force"), ("amended", "Amended"), ("published", "Published"),
     ("statement", "Statement"), ("versioned", "Version"), ("unspecified", "Source date")],
)
def test_source_date_meaning_is_not_lost(result, kind, label):
    result["passages"][0]["source_date_kind"] = kind
    assert_visible(render_answer(result), label)


def test_year_precision_is_preserved_without_inventing_a_day(result):
    text = render_answer(result)
    assert_visible(text, "2025")
    assert_visible(text.lower(), "year")
    assert_not_visible(text, "2025-01-01")


def test_day_precision_keeps_the_recorded_date(result):
    result["passages"][0].update(
        source_date_value="2025-03-12", source_date_precision="day",
    )
    assert_visible(render_answer(result), "2025-03-12")


@pytest.mark.parametrize(
    "language, label",
    [("en", "Source Unit PDF pages"), ("fr", "Pages PDF de la Source Unit")],
)
def test_pdf_range_is_identified_as_the_source_unit_range(result, language, label):
    set_language(result, language)
    assert_visible(render_answer(result), label, "4-6")


def test_single_pdf_page_is_displayed_without_a_fabricated_range(result):
    result["passages"][0].update(pdf_page_start=4, pdf_page_end=4)
    text = render_answer(result)
    assert_visible(text, "Source Unit PDF pages", "4")
    assert_not_visible(text, "4-4")


def test_html_sources_do_not_receive_a_fictitious_pdf_page(result):
    result["passages"][0].update(
        source_format="html", pdf_page_start=None, pdf_page_end=None,
        canonical_url="https://example.org/demo.html",
    )
    text = render_answer(result)
    assert_visible(text, "https://example.org/demo.html")
    assert_not_visible(text, "Source Unit PDF pages", "None")


def test_each_claim_keeps_its_own_quote_even_when_a_source_is_reused(result):
    result["answer"]["claims"].append({
        "text": "The passage also includes another sentence.",
        "evidence": [{"citation_id": "S1", "quote": "Une autre phrase."}],
    })
    text = render_answer(result)
    assert_visible(text, "doivent être protégées", "Une autre phrase.")
    assert display_content(text).count(display_content("https://example.org/demo.fr.pdf")) == 1


def test_all_evidence_for_a_claim_is_shown(result):
    second = deepcopy(result["passages"][0])
    second.update(
        citation_id="S2", retrieval_id="retrieval-2", text="Additional supporting passage.",
        title="Second Source", canonical_url="https://example.org/second.pdf",
    )
    result["passages"].append(second)
    result["answer"]["claims"][0]["evidence"].append({
        "citation_id": "S2", "quote": "Additional supporting passage.",
    })
    text = render_answer(result)
    assert_visible(text, "[S1]", "[S2]", "Additional supporting passage.", "https://example.org/second.pdf")


def test_retrieved_but_uncited_passages_are_not_presented_as_answer_sources(result):
    unused = deepcopy(result["passages"][0])
    unused.update(citation_id="S2", title="Unused Source", canonical_url="https://example.org/unused")
    result["passages"].append(unused)
    text = render_answer(result)
    assert_not_visible(text, "Unused Source", "https://example.org/unused")


@pytest.mark.parametrize(
    "language, notice",
    [("en", "Informational only; not legal advice."),
     ("fr", "À titre informatif uniquement ; ne constitue pas un conseil juridique.")],
)
def test_every_answer_has_the_localized_informational_notice(result, language, notice):
    set_language(result, language)
    assert_visible(render_answer(result), notice)


@pytest.mark.parametrize(
    "language, notice",
    [("en", "For advice on your situation, consult a qualified legal professional."),
     ("fr", "Pour un avis adapté à votre situation, consultez un professionnel du droit qualifié.")],
)
def test_personalized_legal_requests_receive_an_additional_notice(result, language, notice):
    set_language(result, language)
    assert_not_visible(render_answer(result), notice)
    result["answer"]["needs_legal_disclaimer"] = True
    assert_visible(render_answer(result), notice)


@pytest.mark.parametrize(
    "language, notice",
    [("en", "This frozen corpus cannot verify legal changes after its fetch date."),
     ("fr", "Ce corpus figé ne permet pas de vérifier les changements juridiques postérieurs à sa date de collecte.")],
)
def test_snapshot_and_temporal_limit_remain_visible_even_without_cited_sources(result, language, notice):
    set_language(result, language)
    result["answer"].update(status="abstention", claims=[], abstention_reason="Insufficient evidence.")
    result["passages"] = []
    text = render_answer(result)
    assert_visible(text, "2026-09-04", notice)


@pytest.mark.parametrize("width", [48, 80, 120])
def test_narrow_layout_keeps_long_urls_and_literal_source_content(result, width):
    quote = "Literal [bold]evidence[/bold] with :rocket: and " + "Q" * 150
    claim = "The passage includes a literal marker: " + "long descriptive content " * 8
    title = "A source title with enough words to wrap across several table lines"
    url = "https://example.org/" + "long-path-segment-" * 12 + "document.pdf?lang=fr"
    result["passages"][0].update(text=quote, title=title, canonical_url=url, char_end=len(quote))
    result["answer"]["claims"][0].update(
        text=claim, evidence=[{"citation_id": "S1", "quote": quote}],
    )
    text = render_answer(result, width=width)
    assert_visible(text, quote, claim, title, url, "[S1]")
    assert all(len(line) <= width for line in text.splitlines())


def test_returned_text_has_no_ansi_control_sequences(result):
    assert "\x1b" not in render_answer(result)

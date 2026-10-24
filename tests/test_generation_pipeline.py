"""Offline integration of context, provenance, generation, validation, and usage."""

import json
from copy import deepcopy
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from openai import OpenAIError

from knowledge_copilot.corpus.schema import SourceUnit
from knowledge_copilot.generation.pipeline import answer_from_candidates
from knowledge_copilot.generation.provider import GenerationRequestError
from knowledge_copilot.generation.quote_alignment import QuoteAlignmentError
from knowledge_copilot.generation.response import GenerationResponseError
from knowledge_copilot.generation.validation import AnswerValidationError
from knowledge_copilot.retrieval.api_usage import append_usage_record


def make_candidate(source, retrieval_id):
    return {
        "retrieval_id": retrieval_id,
        "source_unit_id": source.unit_id,
        "doc_id": source.doc_id,
        "language": source.language,
        "locator": source.locator,
        "text": source.text,
        "char_start": 0,
        "char_end": len(source.text),
        "score": 0.75,
        "best_window": {"text": source.text[:5], "char_start": 0, "char_end": 5},
    }


def make_answer(*, language="en", quote="requires transparency"):
    return {
        "status": "complete",
        "language": language,
        "claims": [{
            "text": "The passage requires transparency." if language == "en"
            else "Le passage exige la transparence.",
            "evidence": [{"citation_id": "S1", "quote": quote}],
        }],
        "unsupported_parts": [],
        "caveats": [],
        "abstention_reason": None,
        "needs_legal_disclaimer": False,
    }


def set_answer(client, answer):
    client.responses.create.return_value.output[0].content[0].text = json.dumps(answer)


def read_records(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


@pytest.fixture
def sources():
    first = SourceUnit(
        unit_id="demo.en#one", locator="demo#one",
        text="Alpha requires transparency.",
        raw_file="demo.en.pdf", raw_sha256="a" * 64,
        doc_id="demo", language="en", source_format="pdf",
        title="Demonstration Document", publisher="Example Publisher",
        canonical_url="https://example.org/demo.en.pdf",
        authority="unofficial_translation", fetch_date="2026-09-04",
        source_version="2025", source_date_kind="published",
        source_date_value="2025", source_date_precision="year",
        pdf_page_start=4, pdf_page_end=6,
    )
    second = replace(
        first, unit_id="demo.fr#two", locator="demo#two",
        text="Bêta exige la transparence.", language="fr",
        raw_file="demo.fr.pdf", canonical_url="https://example.org/demo.fr.pdf",
        authority="official", pdf_page_start=7, pdf_page_end=7,
    )
    return {source.unit_id: source for source in (first, second)}


@pytest.fixture
def candidates(sources):
    return [make_candidate(source, f"retrieval-{i}") for i, source in enumerate(sources.values(), 1)]


@pytest.fixture
def client():
    response = SimpleNamespace(
        id="resp-offline", _request_id="req-offline", model="gpt-6-luna",
        status="completed",
        output=[SimpleNamespace(
            type="message", role="assistant", status="completed",
            content=[SimpleNamespace(type="output_text", text=json.dumps(make_answer()))],
        )],
        usage=SimpleNamespace(
            input_tokens=1000, output_tokens=100,
            input_tokens_details=SimpleNamespace(cached_tokens=0, cache_write_tokens=0),
        ),
    )

    def count(**kwargs):
        # Individual source requests and the complete formatted request differ.
        tokens = 100 if isinstance(kwargs["input"], str) else 900
        return SimpleNamespace(object="response.input_tokens", input_tokens=tokens)

    return SimpleNamespace(
        max_retries=0,
        responses=SimpleNamespace(
            input_tokens=SimpleNamespace(count=Mock(side_effect=count)),
            create=Mock(return_value=response),
        ),
    )


def run_pipeline(client, candidates, sources, ledger, **kwargs):
    return answer_from_candidates(
        "What is required?", candidates, sources,
        client=client, usage_path=ledger, language="en", **kwargs,
    )


def test_connects_real_components_and_returns_an_inspectable_result(
    client, candidates, sources, tmp_path,
):
    ledger = tmp_path / "usage.jsonl"
    result = run_pipeline(client, candidates, sources, ledger)
    assert result["question"] == "What is required?"
    assert result["language"] == "en"
    assert result["answer"] == make_answer()
    assert result["quote_alignments"] == []
    assert [p["citation_id"] for p in result["passages"]] == ["S1", "S2"]
    assert [p["text"] for p in result["passages"]] == [c["text"] for c in candidates]
    first = result["passages"][0]
    assert first["source_date_value"] == "2025"
    assert first["source_date_precision"] == "year"
    assert first["authority"] == "unofficial_translation"
    assert (first["pdf_page_start"], first["pdf_page_end"]) == (4, 6)
    assert result["context"] == {
        "selected_retrieval_ids": ["retrieval-1", "retrieval-2"],
        "excluded": [],
        "source_tokens_upper_bound": 200,
        "source_token_count_method": "responses.input_tokens.count",
        "max_passages": 8,
        "max_source_tokens": 6000,
    }
    assert result["generation"] == {
        "requested_model": "gpt-6-luna", "response_model": "gpt-6-luna",
        "response_id": "resp-offline", "reasoning_effort": "none",
        "max_output_tokens": 2048, "answer_format_name": "auditable_answer_v1",
    }
    request = client.responses.create.call_args.kwargs
    payload = json.loads(request["input"][1]["content"])
    assert payload == {
        "question": result["question"], "answer_language": "en",
        "passages": result["passages"],
    }
    assert client.responses.create.call_count == 1
    assert client.responses.input_tokens.count.call_count == 3
    [record] = read_records(ledger)
    assert record["counted_input_tokens"] == 900
    assert record["input_tokens"] == 1000
    assert record["response_id"] == result["generation"]["response_id"]
    assert record["cost_basis"] == "provider_tokens"


def test_does_not_mutate_ranked_candidates_or_sources(client, candidates, sources, tmp_path):
    before_candidates, before_sources = deepcopy(candidates), deepcopy(sources)
    run_pipeline(client, candidates, sources, tmp_path / "usage.jsonl")
    assert candidates == before_candidates
    assert sources == before_sources


def test_answer_language_is_independent_of_source_language(client, candidates, sources, tmp_path):
    answer = make_answer(language="fr")
    set_answer(client, answer)
    result = answer_from_candidates(
        "Que faut-il faire ?", candidates[:1], sources,
        client=client, usage_path=tmp_path / "usage.jsonl", language="fr",
    )
    assert result["answer"] == answer
    assert result["passages"][0]["language"] == "en"


def test_partial_answer_keeps_its_gaps(client, candidates, sources, tmp_path):
    answer = make_answer()
    answer.update(status="partial", unsupported_parts=["No deadline is supported."])
    set_answer(client, answer)
    assert run_pipeline(client, candidates, sources, tmp_path / "usage.jsonl")["answer"] == answer


@pytest.mark.parametrize("zero_passage_limit", [False, True])
def test_empty_context_still_uses_the_normal_validated_generation_path(
    client, candidates, sources, tmp_path, zero_passage_limit,
):
    answer = make_answer()
    answer.update(
        status="abstention", claims=[],
        abstention_reason="The consulted passages provide no supporting evidence.",
    )
    set_answer(client, answer)
    rows = candidates if zero_passage_limit else []
    options = {"max_passages": 0} if zero_passage_limit else {}
    ledger = tmp_path / "usage.jsonl"
    result = run_pipeline(client, rows, sources, ledger, **options)
    assert result["answer"] == answer
    assert result["passages"] == []
    assert result["context"]["source_tokens_upper_bound"] == 0
    assert client.responses.input_tokens.count.call_count == 1
    assert client.responses.create.call_count == 1
    assert len(read_records(ledger)) == 1


def test_ranking_order_is_preserved_without_sorting_by_score(client, candidates, sources, tmp_path):
    candidates.reverse()
    set_answer(client, make_answer(quote="exige la transparence"))
    result = run_pipeline(client, candidates, sources, tmp_path / "usage.jsonl")
    assert [p["retrieval_id"] for p in result["passages"]] == ["retrieval-2", "retrieval-1"]


def test_redundant_units_are_excluded_with_the_original_reason(client, candidates, sources, tmp_path):
    duplicate = deepcopy(candidates[0])
    duplicate["retrieval_id"] = "duplicate"
    rows = [candidates[0], duplicate, candidates[1]]
    result = run_pipeline(client, rows, sources, tmp_path / "usage.jsonl")
    assert result["context"]["excluded"] == [{"retrieval_id": "duplicate", "reason": "redundant"}]
    assert result["context"]["source_tokens_upper_bound"] == 200


def test_default_eight_passage_limit_is_applied(client, sources, tmp_path):
    template = next(iter(sources.values()))
    units = [replace(template, unit_id=f"demo.en#{i}", locator=f"demo#{i}") for i in range(9)]
    rows = [make_candidate(source, f"r{i}") for i, source in enumerate(units)]
    result = run_pipeline(client, rows, {s.unit_id: s for s in units}, tmp_path / "usage.jsonl")
    assert len(result["passages"]) == 8
    assert result["context"]["excluded"] == [{"retrieval_id": "r8", "reason": "passage_limit"}]
    # Equal exact source texts share the per-run counting cache.
    assert client.responses.input_tokens.count.call_count == 2


def test_default_source_budget_does_not_become_the_full_request_count(
    client, candidates, sources, tmp_path,
):
    def count(**kwargs):
        return SimpleNamespace(
            object="response.input_tokens",
            input_tokens=3500 if isinstance(kwargs["input"], str) else 7000,
        )

    client.responses.input_tokens.count.side_effect = count
    ledger = tmp_path / "usage.jsonl"
    result = run_pipeline(client, candidates, sources, ledger)
    assert result["context"]["source_tokens_upper_bound"] == 3500
    assert result["context"]["excluded"] == [{"retrieval_id": "retrieval-2", "reason": "token_budget"}]
    assert read_records(ledger)[0]["counted_input_tokens"] == 7000


def test_oversized_first_candidate_does_not_prevent_a_later_candidate(
    client, candidates, sources, tmp_path,
):
    def count(**kwargs):
        tokens = 900
        if isinstance(kwargs["input"], str):
            tokens = 6001 if kwargs["input"] == candidates[0]["text"] else 100
        return SimpleNamespace(object="response.input_tokens", input_tokens=tokens)

    client.responses.input_tokens.count.side_effect = count
    set_answer(client, make_answer(quote="exige la transparence"))
    result = run_pipeline(client, candidates, sources, tmp_path / "usage.jsonl")
    assert result["context"]["selected_retrieval_ids"] == ["retrieval-2"]
    assert result["context"]["excluded"] == [{"retrieval_id": "retrieval-1", "reason": "token_budget"}]


def test_explicit_source_budget_is_applied_and_reported(client, candidates, sources, tmp_path):
    result = run_pipeline(
        client, candidates, sources, tmp_path / "usage.jsonl", max_source_tokens=100,
    )
    assert result["context"]["max_source_tokens"] == 100
    assert result["context"]["source_tokens_upper_bound"] == 100
    assert result["context"]["selected_retrieval_ids"] == ["retrieval-1"]
    assert result["context"]["excluded"] == [{"retrieval_id": "retrieval-2", "reason": "token_budget"}]


@pytest.mark.parametrize("case", ["unknown_source", "wrong_metadata", "altered_text"])
def test_invalid_provenance_stops_before_generation(client, candidates, sources, tmp_path, case):
    if case == "unknown_source":
        candidates[0]["source_unit_id"] = "missing"
    elif case == "wrong_metadata":
        candidates[0]["doc_id"] = "other"
    else:
        candidates[0]["text"] = "X" + candidates[0]["text"][1:]
    ledger = tmp_path / "usage.jsonl"
    with pytest.raises(ValueError):
        run_pipeline(client, candidates, sources, ledger)
    client.responses.create.assert_not_called()
    assert not ledger.exists()


@pytest.mark.parametrize("question", [None, "", " \n\t"])
def test_invalid_question_stops_before_remote_counting(client, candidates, sources, tmp_path, question):
    with pytest.raises(ValueError):
        answer_from_candidates(
            question, candidates, sources,
            client=client, usage_path=tmp_path / "usage.jsonl", language="en",
        )
    client.responses.input_tokens.count.assert_not_called()
    client.responses.create.assert_not_called()


@pytest.mark.parametrize("language", [None, "de", "EN"])
def test_invalid_language_stops_before_remote_counting(client, candidates, sources, tmp_path, language):
    with pytest.raises(ValueError):
        answer_from_candidates(
            "What is required?", candidates, sources,
            client=client, usage_path=tmp_path / "usage.jsonl", language=language,
        )
    client.responses.input_tokens.count.assert_not_called()
    client.responses.create.assert_not_called()


@pytest.mark.parametrize("failure", ["provider", "incomplete", "json", "citation", "refusal"])
def test_failed_generation_is_accounted_and_never_converted_into_abstention(
    client, candidates, sources, tmp_path, failure,
):
    expected_error = GenerationResponseError
    if failure == "provider":
        client.responses.create.side_effect = OpenAIError("Synthetic failure")
        expected_error = GenerationRequestError
    elif failure == "incomplete":
        client.responses.create.return_value.status = "incomplete"
        expected_error = GenerationRequestError
    elif failure == "json":
        client.responses.create.return_value.output[0].content[0].text = "{"
    elif failure == "citation":
        answer = make_answer()
        answer["claims"][0]["evidence"][0]["citation_id"] = "S99"
        set_answer(client, answer)
        expected_error = AnswerValidationError
    else:
        client.responses.create.return_value.output[0].content = [
            SimpleNamespace(type="refusal", refusal="Synthetic refusal"),
        ]
    ledger = tmp_path / "usage.jsonl"
    with pytest.raises(expected_error):
        run_pipeline(client, candidates, sources, ledger)
    [record] = read_records(ledger)
    assert record["operation"] == "generation"
    assert record["cost_basis"] == ("upper_bound" if failure == "provider" else "provider_tokens")
    assert client.responses.create.call_count == 1


@pytest.mark.parametrize("stage", ["source", "full_request"])
def test_counting_failure_propagates_without_generation_or_a_generation_record(
    client, candidates, sources, tmp_path, stage,
):
    def count(**kwargs):
        if stage == "source" or isinstance(kwargs["input"], list):
            raise RuntimeError("Synthetic counting failure")
        return SimpleNamespace(object="response.input_tokens", input_tokens=100)

    client.responses.input_tokens.count.side_effect = count
    ledger = tmp_path / "usage.jsonl"
    with pytest.raises(RuntimeError, match="Synthetic counting failure"):
        run_pipeline(client, candidates, sources, ledger)
    client.responses.create.assert_not_called()
    assert not ledger.exists()


def test_budget_failure_prevents_generation_and_preserves_existing_spending(
    client, candidates, sources, tmp_path,
):
    ledger = tmp_path / "usage.jsonl"
    append_usage_record(ledger, {
        "schema_version": "api-usage.v1", "call_id": "earlier", "operation": "embedding",
        "model": "text-embedding-3-small", "cost_usd": "30", "cost_basis": "provider_tokens",
    })
    before = ledger.read_bytes()
    with pytest.warns(UserWarning), pytest.raises(RuntimeError):
        run_pipeline(client, candidates, sources, ledger)
    client.responses.create.assert_not_called()
    assert ledger.read_bytes() == before


def test_output_allowance_and_final_reserve_flag_reach_the_provider(
    client, candidates, sources, tmp_path,
):
    ledger = tmp_path / "usage.jsonl"
    append_usage_record(ledger, {
        "schema_version": "api-usage.v1", "call_id": "earlier", "operation": "embedding",
        "model": "text-embedding-3-small", "cost_usd": "30", "cost_basis": "provider_tokens",
    })
    with pytest.warns(UserWarning):
        result = run_pipeline(
            client, candidates, sources, ledger, max_output_tokens=512, final_evaluation=True,
        )
    assert client.responses.create.call_args.kwargs["max_output_tokens"] == 512
    assert result["generation"]["max_output_tokens"] == 512
    assert len(read_records(ledger)) == 2


def test_each_question_starts_with_new_local_citations_and_no_conversation_history(
    client, candidates, sources, tmp_path,
):
    ledger = tmp_path / "usage.jsonl"
    run_pipeline(client, candidates, sources, ledger)
    answer_from_candidates(
        "Another independent question?", candidates[:1], sources,
        client=client, usage_path=ledger, language="en",
    )
    first, second = client.responses.create.call_args_list
    second_request = second.kwargs
    assert "previous_response_id" not in second_request
    assert len(second_request["input"]) == 2
    payload = json.loads(second_request["input"][1]["content"])
    assert payload["question"] == "Another independent question?"
    assert [p["citation_id"] for p in payload["passages"]] == ["S1"]
    assert first.kwargs["input"] != second_request["input"]
    assert len(read_records(ledger)) == 2


def test_pipeline_returns_original_source_quotes_and_their_alignment_audit(
    client, sources, tmp_path,
):
    source = replace(next(iter(sources.values())), text="Alpha requires\ntransparency.")
    rows = [make_candidate(source, "retrieval-1")]
    before_response = deepcopy(client.responses.create.return_value)
    ledger = tmp_path / "usage.jsonl"
    result = run_pipeline(client, rows, {source.unit_id: source}, ledger)

    assert result["answer"]["claims"][0]["evidence"][0]["quote"] == "requires\ntransparency"
    assert result["quote_alignments"] == [{
        "claim_index": 0, "evidence_index": 0, "citation_id": "S1",
        "original_quote": "requires transparency",
        "aligned_quote": "requires\ntransparency", "method": "whitespace",
    }]
    assert result["passages"][0]["text"] == source.text
    assert client.responses.create.return_value == before_response
    assert client.responses.create.call_count == 1
    [record] = read_records(ledger)
    assert record["operation"] == "generation"
    assert record["cost_basis"] == "provider_tokens"


@pytest.mark.parametrize(
    "text",
    ["Alpha requires\nconfidentiality.", "Alpha requires\ntransparency; Beta requires\ttransparency."],
)
def test_unalignable_or_ambiguous_quotes_still_fail_after_usage_is_recorded(
    client, sources, tmp_path, text,
):
    source = replace(next(iter(sources.values())), text=text)
    rows = [make_candidate(source, "retrieval-1")]
    ledger = tmp_path / "usage.jsonl"
    with pytest.raises(QuoteAlignmentError):
        run_pipeline(client, rows, {source.unit_id: source}, ledger)
    assert client.responses.create.call_count == 1
    [record] = read_records(ledger)
    assert record["operation"] == "generation"
    assert record["status"] == "completed"
    assert record["cost_basis"] == "provider_tokens"

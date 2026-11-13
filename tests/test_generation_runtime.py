"""Offline question execution through real embedding-cache and answer logic.

Only disk resource loading, provider endpoints, reranker loading, and the
embedding tokenizer are simulated. No credentials, downloads, or network
requests are required. Usage records and embedding-cache files are real.
"""

import json
from copy import deepcopy
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock

import pytest
from openai import OpenAIError

from knowledge_copilot.corpus.schema import SourceUnit
from knowledge_copilot.generation import runtime
from knowledge_copilot.generation.provider import GenerationRequestError
from knowledge_copilot.generation.resources import load_answer_resources
from knowledge_copilot.generation.response import GenerationResponseError
from knowledge_copilot.retrieval import embeddings
from knowledge_copilot.retrieval.api_usage import EMBEDDING_MODEL
from knowledge_copilot.retrieval.bm25 import BM25Index
from knowledge_copilot.retrieval.vector_index import build_vector_index

QUESTION = "What transparency requirement is stated?"


def usage_records(root):
    path = root / "data/eval/results/api-usage.v1.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


@pytest.fixture
def app(tmp_path, monkeypatch):
    root = tmp_path
    (root / "configs").mkdir()
    (root / "data/eval/results").mkdir(parents=True)
    config = {
        "schema_version": "reranker.v1",
        "model_id": "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1",
        "revision": "1427fd652930e4ba29e8149678df786c240d8825",
        "max_sequence_tokens": 512, "candidate_limit": 20,
        "window_overlap_tokens": 64, "batch_size": 8, "device": "cpu",
    }
    config_path = root / "configs/reranker.v1.json"
    config_path.write_text(json.dumps(config), encoding="utf-8")
    first = SourceUnit(
        unit_id="demo.en#one", locator="demo#one", text="Transparency is required.",
        raw_file="demo.en.pdf", raw_sha256="a" * 64, doc_id="demo", language="en",
        source_format="pdf", title="Synthetic Source", publisher="Example Publisher",
        canonical_url="https://example.org/demo.en.pdf", authority="unofficial_translation",
        fetch_date="2026-09-04", source_version="2025", source_date_kind="published",
        source_date_value="2025", source_date_precision="year", pdf_page_start=4, pdf_page_end=6,
    )
    second = replace(
        first, unit_id="demo.fr#one", text="La transparence est requise.", language="fr",
        raw_file="demo.fr.pdf", canonical_url="https://example.org/demo.fr.pdf", authority="official",
    )
    sources = {source.unit_id: source for source in (first, second)}
    rows = [
        {
            "row": i, "retrieval_id": f"r{i}", "source_unit_id": source.unit_id,
            "doc_id": source.doc_id, "language": source.language, "locator": source.locator,
            "text": source.text, "char_start": 0, "char_end": len(source.text),
            "source": {"publisher": source.publisher},
        }
        for i, source in enumerate(sources.values())
    ]
    resources = {
        "sources_by_id": sources, "rows": rows,
        "keyword_index": BM25Index({row["retrieval_id"]: row["text"] for row in rows}),
        "vector_index": build_vector_index([[1, 0], [0, 1]]),
        "embedding_model": EMBEDDING_MODEL, "embedding_dimensions": 2,
        "input_manifest": {"input_fingerprint": "f" * 64},
    }
    loader = Mock(spec=load_answer_resources, return_value=resources)
    monkeypatch.setattr(runtime, "load_answer_resources", loader)
    encoding = SimpleNamespace(encode_ordinary=lambda text: list(text))
    monkeypatch.setattr(embeddings.tiktoken, "encoding_for_model", Mock(return_value=encoding))

    def respond(**kwargs):
        payload = json.loads(kwargs["input"][1]["content"])
        language = payload["answer_language"]
        passages = payload["passages"]
        answer = {
            "status": "complete" if passages else "abstention", "language": language,
            "claims": [], "unsupported_parts": [], "caveats": [],
            "abstention_reason": None, "needs_legal_disclaimer": False,
        }
        if passages:
            answer["claims"] = [{
                "text": "The passage states a requirement." if language == "en"
                else "Le passage énonce une exigence.",
                "evidence": [{"citation_id": passages[0]["citation_id"], "quote": passages[0]["text"]}],
            }]
        else:
            answer["abstention_reason"] = "The consulted passages provide insufficient evidence."
        return SimpleNamespace(
            status="completed", id="resp-offline", _request_id="req-offline", model="gpt-6-luna",
            usage=SimpleNamespace(
                input_tokens=1000, output_tokens=100,
                input_tokens_details=SimpleNamespace(cached_tokens=0, cache_write_tokens=0),
            ),
            output=[SimpleNamespace(
                type="message", role="assistant", status="completed",
                content=[SimpleNamespace(type="output_text", text=json.dumps(answer))],
            )],
        )

    client = SimpleNamespace(
        max_retries=0,
        embeddings=SimpleNamespace(create=Mock(return_value=SimpleNamespace(
            model=EMBEDDING_MODEL, usage=SimpleNamespace(prompt_tokens=3, total_tokens=3),
            data=[SimpleNamespace(index=0, embedding=[1.0, 0.0])],
        ))),
        responses=SimpleNamespace(
            input_tokens=SimpleNamespace(count=Mock(return_value=SimpleNamespace(
                object="response.input_tokens", input_tokens=1000,
            ))),
            create=Mock(side_effect=respond),
        ),
    )
    manager = MagicMock()
    manager.__enter__.return_value = client
    manager.__exit__.return_value = False
    client_factory = Mock(spec=embeddings.create_embedding_client, return_value=manager)

    def rerank(question, all_rows, fused_hits):
        by_id = {row["retrieval_id"]: row for row in all_rows}
        return [{**by_id[key], "score": score} for key, score in reversed(fused_hits)]

    rerank_operation = Mock(side_effect=rerank)
    rerank_factory = Mock(return_value=rerank_operation)
    return SimpleNamespace(
        root=root, resources=resources, loader=loader, client=client,
        manager=manager, client_factory=client_factory, rerank_factory=rerank_factory,
        rerank=rerank_operation, config=config, config_path=config_path,
    )


def ask(app, **overrides):
    options = {
        "root": app.root, "client_factory": app.client_factory,
        "rerank_factory": app.rerank_factory, "language": "en", "strategy": "a",
        "retrieval_path": "bm25",
    }
    options.update(overrides)
    question = options.pop("question", QUESTION)
    return runtime.answer_question(question, **options)


def test_bm25_answers_without_query_embedding_or_reranker_and_closes_the_client(app):
    app.config_path.unlink()
    result = ask(app, rerank_factory=None)
    assert result["answer"]["status"] == "complete"
    assert result["question"] == QUESTION
    app.loader.assert_called_once_with(app.root, "a")
    app.client_factory.assert_called_once_with(None)
    app.client.embeddings.create.assert_not_called()
    app.rerank_factory.assert_not_called()
    assert app.client.responses.create.call_count == 1
    app.manager.__exit__.assert_called_once()
    assert [record["operation"] for record in usage_records(app.root)] == ["generation"]
    assert result["retrieval"] == {
        "strategy": "a", "path": "bm25",
        "filters": {"doc_id": None, "source_language": None, "publisher": None},
        "eligible_count": 2, "input_fingerprint": "f" * 64, "reranker_config": None,
    }


def test_v2_runtime_loads_versioned_resources_and_records_the_version(app):
    result = ask(app, corpus_version="v2")

    app.loader.assert_called_once_with(app.root, "a", corpus_version="v2")
    assert result["retrieval"]["corpus_version"] == "v2"
    assert result["answer"]["status"] == "complete"


@pytest.mark.parametrize("final_evaluation", [False, True])
def test_runtime_forwards_final_evaluation_budget_scope(
    app, monkeypatch, final_evaluation
):
    original = runtime.answer_from_candidates
    observed = []

    def observe(*args, **kwargs):
        observed.append(kwargs.get("final_evaluation"))
        return original(*args, **kwargs)

    monkeypatch.setattr(runtime, "answer_from_candidates", observe)

    result = ask(app, final_evaluation=final_evaluation)

    assert result["answer"]["status"] == "complete"
    assert observed == [final_evaluation]
    assert app.client.responses.create.call_count == 1


@pytest.mark.parametrize("path", ["bm25", "vector"])
def test_runtime_returns_data_without_writing_terminal_output(app, capsys, path):
    result = ask(app, retrieval_path=path)
    assert result["answer"]["status"] == "complete"
    assert capsys.readouterr() == ("", "")


@pytest.mark.parametrize("path", ["vector", "rrf", "reranked"])
def test_vector_routes_account_for_a_query_cache_miss_and_generation(app, path):
    result = ask(app, retrieval_path=path)
    app.client.embeddings.create.assert_called_once_with(
        model=EMBEDDING_MODEL, input=[QUESTION], dimensions=2, encoding_format="float",
    )
    assert result["answer"]["status"] == "complete"
    assert result["context"]["max_passages"] == 8
    assert result["context"]["max_source_tokens"] == 6000
    assert [record["operation"] for record in usage_records(app.root)] == ["embedding", "generation"]
    assert result["retrieval"]["path"] == path
    if path == "reranked":
        app.rerank_factory.assert_called_once_with(app.config)
        assert app.rerank.call_count == 1
        assert result["retrieval"]["reranker_config"] == app.config
        assert result["passages"][0]["language"] == "fr"
    else:
        app.rerank_factory.assert_not_called()
        assert result["retrieval"]["reranker_config"] is None


def test_repeated_question_reuses_the_embedding_cache_but_generates_independently(app):
    ask(app, retrieval_path="vector")
    ask(app, retrieval_path="vector")
    assert app.client.embeddings.create.call_count == 1
    assert app.client.responses.create.call_count == 2
    assert app.manager.__exit__.call_count == 2
    assert [record["operation"] for record in usage_records(app.root)] == ["embedding", "generation", "generation"]


def test_preexisting_query_cache_entry_avoids_an_embedding_request(app):
    key = embeddings.embedding_cache_key(EMBEDDING_MODEL, QUESTION, 2)
    embeddings.save_cached_embedding(app.root / "data/derived/embedding-cache.v1", key, [1.0, 0.0])
    ask(app, retrieval_path="vector")
    app.client.embeddings.create.assert_not_called()
    assert [record["operation"] for record in usage_records(app.root)] == ["generation"]


def test_existing_dotenv_path_is_passed_to_the_client_factory(app):
    env_path = app.root / ".env"
    env_path.write_text("# synthetic test configuration\n", encoding="utf-8")
    ask(app)
    app.client_factory.assert_called_once_with(env_path)


def test_requested_language_filters_strategy_and_output_allowance_reach_the_pipeline(app):
    result = ask(
        app, question="Quelle exigence est énoncée ?", language="fr", strategy="b",
        retrieval_path="vector", doc_id="demo", source_language="en",
        publisher="Example Publisher", max_output_tokens=512,
    )
    app.loader.assert_called_once_with(app.root, "b")
    assert result["answer"]["language"] == "fr"
    assert [passage["language"] for passage in result["passages"]] == ["en"]
    assert result["generation"]["max_output_tokens"] == 512
    assert result["retrieval"]["filters"] == {
        "doc_id": "demo", "source_language": "en", "publisher": "Example Publisher",
    }


def test_empty_filter_result_still_produces_a_validated_abstention(app):
    result = ask(app, retrieval_path="reranked", doc_id="absent")
    assert result["answer"]["status"] == "abstention"
    assert result["retrieval"]["eligible_count"] == 0
    assert result["passages"] == []
    app.rerank.assert_not_called()
    assert app.client.responses.create.call_count == 1


@pytest.mark.parametrize(
    "overrides",
    [{"question": None}, {"question": ""}, {"question": " \n\t"},
     {"language": "de"}, {"strategy": "c"}, {"retrieval_path": "unknown"},
     {"max_output_tokens": 0}, {"max_output_tokens": True}, {"max_output_tokens": 128001}],
)
def test_invalid_query_configuration_is_rejected_before_loading_or_client_creation(app, overrides):
    with pytest.raises(ValueError):
        ask(app, **overrides)
    app.loader.assert_not_called()
    app.client_factory.assert_not_called()


def test_client_factory_must_be_callable(app):
    with pytest.raises(ValueError):
        ask(app, client_factory=None)
    app.loader.assert_not_called()


@pytest.mark.parametrize("factory", [None, 7])
def test_reranked_route_requires_a_callable_reranker_factory_before_starting(app, factory):
    with pytest.raises(ValueError):
        ask(app, retrieval_path="reranked", rerank_factory=factory)
    app.client_factory.assert_not_called()


def test_resource_integrity_failure_stops_before_client_creation(app):
    error = ValueError("Stale local resources")
    app.loader.side_effect = error
    with pytest.raises(ValueError) as exc:
        ask(app)
    assert exc.value is error
    app.client_factory.assert_not_called()


def test_reranker_loading_failure_stops_before_any_provider_operation(app):
    error = RuntimeError("Reranker unavailable")
    app.rerank_factory.side_effect = error
    with pytest.raises(RuntimeError) as exc:
        ask(app, retrieval_path="reranked")
    assert exc.value is error
    app.client_factory.assert_not_called()


@pytest.mark.parametrize("stage", ["embedding", "generation"])
def test_provider_failure_is_recorded_and_the_client_is_closed(app, capsys, stage):
    if stage == "embedding":
        app.client.embeddings.create.side_effect = OpenAIError("Synthetic embedding failure")
        expected = OpenAIError
        path = "vector"
    else:
        app.client.responses.create.side_effect = OpenAIError("Synthetic generation failure")
        expected = GenerationRequestError
        path = "bm25"
    with pytest.raises(expected):
        ask(app, retrieval_path=path)
    [record] = usage_records(app.root)
    assert record["operation"] == stage
    assert record["cost_basis"] == "upper_bound"
    app.manager.__exit__.assert_called_once()
    if stage == "embedding":
        app.client.responses.create.assert_not_called()
    assert capsys.readouterr() == ("", "")


def test_invalid_answer_json_remains_accounted_and_closes_the_client(app):
    original = app.client.responses.create.side_effect

    def invalid_response(**kwargs):
        response = original(**kwargs)
        response.output[0].content[0].text = "{"
        return response

    app.client.responses.create.side_effect = invalid_response
    with pytest.raises(GenerationResponseError):
        ask(app)
    [record] = usage_records(app.root)
    assert record["operation"] == "generation"
    assert record["cost_basis"] == "provider_tokens"
    app.manager.__exit__.assert_called_once()


def test_resources_and_reranker_configuration_are_preserved(app):
    before_rows = deepcopy(app.resources["rows"])
    before_sources = deepcopy(app.resources["sources_by_id"])
    before_config = app.config_path.read_bytes()
    ask(app, retrieval_path="reranked")
    assert app.resources["rows"] == before_rows
    assert app.resources["sources_by_id"] == before_sources
    assert app.config_path.read_bytes() == before_config

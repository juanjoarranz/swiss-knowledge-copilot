"""Offline loading and binding of the configured local reranker.

Transformers is replaced by a synthetic module; no weights or tokenizer files
are downloaded. The scoring algorithm has its own tests in retrieval/.
"""

import sys
from copy import deepcopy
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock

import pytest

from knowledge_copilot.generation import rerank_backend
from knowledge_copilot.retrieval.reranker import rerank_candidates


@pytest.fixture
def config():
    return {
        "schema_version": "reranker.v1",
        "model_id": "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1",
        "revision": "1427fd652930e4ba29e8149678df786c240d8825",
        "max_sequence_tokens": 512,
        "candidate_limit": 20,
        "window_overlap_tokens": 64,
        "batch_size": 8,
        "device": "cpu",
    }


@pytest.fixture
def backend(monkeypatch):
    tokenizer = SimpleNamespace(model_max_length=512)
    model = Mock()
    model.to.return_value = model
    fake = ModuleType("transformers")
    fake.AutoTokenizer = SimpleNamespace(from_pretrained=Mock(return_value=tokenizer))
    fake.AutoModelForSequenceClassification = SimpleNamespace(
        from_pretrained=Mock(return_value=model)
    )
    monkeypatch.setitem(sys.modules, "transformers", fake)
    # Also replace eager aliases if the learner imported them at module scope.
    # That keeps these tests offline while the missing-dependency case below
    # still detects the need for imports inside the factory.
    for name in ("AutoTokenizer", "AutoModelForSequenceClassification"):
        if hasattr(rerank_backend, name):
            monkeypatch.setattr(rerank_backend, name, getattr(fake, name))
    if hasattr(rerank_backend, "transformers"):
        monkeypatch.setattr(rerank_backend, "transformers", fake)
    rank = Mock(
        spec=rerank_candidates, return_value=[{"retrieval_id": "r1", "score": -0.5}]
    )
    monkeypatch.setattr(rerank_backend, "rerank_candidates", rank)
    return SimpleNamespace(
        tokenizer=tokenizer,
        model=model,
        rank=rank,
        tokenizer_loader=fake.AutoTokenizer.from_pretrained,
        model_loader=fake.AutoModelForSequenceClassification.from_pretrained,
    )


@pytest.mark.parametrize("local_files_only", [False, True])
def test_loads_the_pinned_tokenizer_and_safetensors_model_on_cpu(
    config, backend, local_files_only
):
    before = deepcopy(config)
    operation = rerank_backend.load_rerank_operation(
        config, local_files_only=local_files_only
    )
    assert callable(operation)
    assert config == before
    backend.tokenizer_loader.assert_called_once_with(
        config["model_id"],
        revision=config["revision"],
        use_fast=True,
        trust_remote_code=False,
        local_files_only=local_files_only,
    )
    backend.model_loader.assert_called_once_with(
        config["model_id"],
        revision=config["revision"],
        use_safetensors=True,
        trust_remote_code=False,
        local_files_only=local_files_only,
    )
    backend.model.to.assert_called_once_with("cpu")
    backend.rank.assert_not_called()


def test_returned_operation_forwards_inputs_and_every_effective_setting(
    config, backend
):
    operation = rerank_backend.load_rerank_operation(config)
    rows = [{"retrieval_id": "r1", "text": "Complete source passage."}]
    hits = [("r1", 0.025)]
    result = operation("Question?", rows, hits)
    backend.rank.assert_called_once_with(
        backend.model,
        backend.tokenizer,
        "Question?",
        rows,
        hits,
        candidate_limit=20,
        batch_size=8,
        max_sequence_tokens=512,
        overlap_tokens=64,
    )
    assert result == [{"retrieval_id": "r1", "score": -0.5}]


def test_multiple_queries_reuse_the_loaded_model_and_tokenizer(config, backend):
    operation = rerank_backend.load_rerank_operation(config)
    operation("First question?", [], [])
    operation("Second question?", [], [])
    assert backend.tokenizer_loader.call_count == 1
    assert backend.model_loader.call_count == 1
    assert backend.rank.call_count == 2


def test_operation_settings_are_not_changed_by_later_config_mutation(config, backend):
    operation = rerank_backend.load_rerank_operation(config)
    config.update(
        candidate_limit=1,
        batch_size=1,
        max_sequence_tokens=128,
        window_overlap_tokens=0,
    )
    operation("Question?", [], [])
    assert backend.rank.call_args.kwargs == {
        "candidate_limit": 20,
        "batch_size": 8,
        "max_sequence_tokens": 512,
        "overlap_tokens": 64,
    }


@pytest.mark.parametrize("value", [None, [], {}])
def test_invalid_configuration_container_fails_before_loading(backend, value):
    with pytest.raises(ValueError):
        rerank_backend.load_rerank_operation(value)
    backend.tokenizer_loader.assert_not_called()
    backend.model_loader.assert_not_called()


@pytest.mark.parametrize(
    "field",
    [
        "schema_version",
        "model_id",
        "revision",
        "max_sequence_tokens",
        "candidate_limit",
        "window_overlap_tokens",
        "batch_size",
        "device",
    ],
)
def test_missing_configuration_fields_fail_before_loading(config, backend, field):
    del config[field]
    with pytest.raises(ValueError):
        rerank_backend.load_rerank_operation(config)
    backend.tokenizer_loader.assert_not_called()
    backend.model_loader.assert_not_called()


@pytest.mark.parametrize(
    "field, value",
    [
        ("schema_version", "unknown"),
        ("model_id", " \t"),
        ("revision", "main"),
        ("revision", "g" * 40),
        ("revision", "a" * 40 + "g"),
        ("revision", "g" + "a" * 40),
        ("revision", "a" * 20 + "-" + "a" * 20),
        ("revision", "a" * 39),
        ("revision", "a" * 41),
        ("revision", "\u0663" * 40),
        ("revision", "\uff15" * 40),
        ("device", "cuda"),
        ("candidate_limit", 0),
        ("candidate_limit", True),
        ("batch_size", 0),
        ("batch_size", True),
        ("max_sequence_tokens", 0),
        ("max_sequence_tokens", True),
        ("window_overlap_tokens", -1),
        ("window_overlap_tokens", True),
        ("window_overlap_tokens", 512),
    ],
)
def test_invalid_configuration_values_fail_before_loading(
    config, backend, field, value
):
    config[field] = value
    with pytest.raises(ValueError):
        rerank_backend.load_rerank_operation(config)
    backend.tokenizer_loader.assert_not_called()
    backend.model_loader.assert_not_called()


def test_sequence_limit_is_checked_against_the_loaded_tokenizer(config, backend):
    backend.tokenizer.model_max_length = 256
    with pytest.raises(ValueError):
        rerank_backend.load_rerank_operation(config)
    backend.model_loader.assert_not_called()


def test_missing_transformers_is_an_explicit_operational_error(
    config, backend, monkeypatch
):
    monkeypatch.setitem(sys.modules, "transformers", None)
    with pytest.raises(RuntimeError, match="[Tt]ransformers"):
        rerank_backend.load_rerank_operation(config)
    backend.model_loader.assert_not_called()


@pytest.mark.parametrize("stage", ["tokenizer", "model"])
def test_loader_errors_propagate_without_another_revision_or_model(
    config, backend, stage
):
    error = OSError("Synthetic local model failure")
    loader = backend.tokenizer_loader if stage == "tokenizer" else backend.model_loader
    loader.side_effect = error
    with pytest.raises(OSError) as exc:
        rerank_backend.load_rerank_operation(config)
    assert exc.value is error
    assert loader.call_count == 1


def test_factory_does_not_print_its_own_diagnostics(config, backend, capsys):
    rerank_backend.load_rerank_operation(config)
    assert capsys.readouterr() == ("", "")

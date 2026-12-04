from knowledge_copilot.retrieval.reranker import rerank_candidates
from knowledge_copilot.utils.hexadecimal import is_hex_string
from knowledge_copilot.utils.validations import (
    validate_int_notboolean_notnegative,
    validate_int_notboolean_positive,
    validate_nonempty_string,
)

REQUIRED_CONFIG_FIELDS = (
    "schema_version",
    "model_id",
    "revision",
    "device",
    "candidate_limit",
    "batch_size",
    "max_sequence_tokens",
    "window_overlap_tokens",
)

REVISION_LENGTH = 40


def validate_config(config) -> None:
    """Validate the reranker configuration before anything is loaded.

    Checks that ``config`` is a mapping holding every required field, then
    checks the schema version, the model identity pinned by ``model_id``
    and ``revision``, the device, and the numeric limits that bound the
    reranking work. The ``revision`` must be exactly 40 hexadecimal ASCII
    characters, so neither extra characters nor non-hexadecimal ones are
    accepted.

    Args:
        config: Mapping with the ``reranker.v1`` settings: ``schema_version``,
            ``model_id``, ``revision``, ``device``, ``candidate_limit``,
            ``batch_size``, ``max_sequence_tokens``, and
            ``window_overlap_tokens``.

    Raises:
        ValueError: If ``config`` is not a mapping, a required field is
            missing, a field holds an invalid type or value, the
            ``revision`` is not a 40-character hexadecimal commit, or
            ``window_overlap_tokens`` is not smaller than
            ``max_sequence_tokens``.
    """
    if not isinstance(config, dict):
        raise ValueError(  # noqa: TRY004
            f"config must be a mapping, got {type(config).__name__}"
        )

    missing = [field for field in REQUIRED_CONFIG_FIELDS if field not in config]
    if missing:
        raise ValueError(f"config is missing required fields: {', '.join(missing)}")

    if config["schema_version"] != "reranker.v1":
        raise ValueError(
            "config['schema_version'] must be 'reranker.v1', "
            f"got {config['schema_version']!r}"
        )

    validate_nonempty_string(
        config["model_id"],
        "config['model_id'] must be a non-empty string",
    )

    revision = config["revision"]
    validate_nonempty_string(
        revision,
        "config['revision'] must be a non-empty string",
    )
    if not is_hex_string(revision, REVISION_LENGTH):
        raise ValueError(
            f"config['revision'] must be a {REVISION_LENGTH}-character hexadecimal commit, "
            f"got {revision!r}"
        )

    if config["device"] != "cpu":
        raise ValueError(f"config['device'] must be 'cpu', got {config['device']!r}")

    validate_int_notboolean_positive(
        config["candidate_limit"],
        "config['candidate_limit'] must be a positive integer, not a boolean",
    )
    validate_int_notboolean_positive(
        config["batch_size"],
        "config['batch_size'] must be a positive integer, not a boolean",
    )
    validate_int_notboolean_positive(
        config["max_sequence_tokens"],
        "config['max_sequence_tokens'] must be a positive integer, not a boolean",
    )
    validate_int_notboolean_notnegative(
        config["window_overlap_tokens"],
        "config['window_overlap_tokens'] must be a non-negative integer, not a boolean",
    )

    if config["window_overlap_tokens"] >= config["max_sequence_tokens"]:
        raise ValueError(
            "config['window_overlap_tokens'] must be less than "
            "config['max_sequence_tokens']"
        )


def load_rerank_operation(config, *, local_files_only: bool = False):
    """Build the reranking operation from the pinned local cross-encoder.

    Validates the configuration, loads the tokenizer and the sequence
    classification model at the pinned ``model_id`` and ``revision``, and
    returns a callable that reranks fused hits with them. The model and the
    tokenizer are loaded once, so repeated calls reuse the same weights.

    Args:
        config: Mapping with the ``reranker.v1`` settings, as described in
            :func:`validate_config`.
        local_files_only: When ``True``, the tokenizer and the model are
            loaded from the local cache only and no download is attempted.
            When ``False`` (the default), the files are downloaded if they
            are missing from the local cache.

    Returns:
        A ``rerank(question, rows, fused_hits)`` callable that forwards the
        question, the candidate rows, and the fused hits to
        :func:`knowledge_copilot.retrieval.reranker.rerank_candidates`, with
        the effective settings captured at load time. Later mutations of
        ``config`` do not change them.

    Raises:
        ValueError: If the configuration is invalid, or if
            ``max_sequence_tokens`` exceeds the tokenizer's
            ``model_max_length``.
        RuntimeError: If the Transformers dependencies are not installed.
        OSError: If the tokenizer or the model files cannot be loaded.
    """

    # 1. Validate the configuration before loading anything.
    validate_config(config)

    # 2. Import Transformers inside the factory.
    # If the import fails with `ImportError`, convert it into a
    # `RuntimeError` whose message identifies the missing Transformers
    # dependencies. Preserve the original cause with `raise ... from ...`.
    try:
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
    except ImportError as error:
        raise RuntimeError(
            "Transformers dependencies are missing; install 'transformers' to use "
            "the reranked retrieval path."
        ) from error

    # 3. Load the tokenizer.
    tokenizer = AutoTokenizer.from_pretrained(
        config["model_id"],
        revision=config["revision"],
        use_fast=True,
        trust_remote_code=False,
        local_files_only=local_files_only,
    )
    if config["max_sequence_tokens"] > tokenizer.model_max_length:
        raise ValueError(
            "config['max_sequence_tokens'] must not exceed tokenizer.model_max_length, "
            f"got {config['max_sequence_tokens']!r} > {tokenizer.model_max_length!r}"
        )

    # 4. Load the model.
    model = AutoModelForSequenceClassification.from_pretrained(
        config["model_id"],
        revision=config["revision"],
        use_safetensors=True,
        trust_remote_code=False,
        local_files_only=local_files_only,
    ).to(config["device"])

    # 5. Build the function to return.
    # Bind the loaded model and tokenizer to the existing `rerank_candidates`.
    # Capture the effective settings now, so that later mutations of
    # `config` cannot change the behaviour of the returned operation.
    candidate_limit = config["candidate_limit"]
    batch_size = config["batch_size"]
    max_sequence_tokens = config["max_sequence_tokens"]
    overlap_tokens = config["window_overlap_tokens"]

    def rerank(question, rows, fused_hits):
        return rerank_candidates(
            model,
            tokenizer,
            question,
            rows,
            fused_hits,
            candidate_limit=candidate_limit,
            batch_size=batch_size,
            max_sequence_tokens=max_sequence_tokens,
            overlap_tokens=overlap_tokens,
        )

    return rerank

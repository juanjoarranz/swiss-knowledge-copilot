from knowledge_copilot.retrieval.rerank_windows import prepare_rerank_windows
from knowledge_copilot.utils.validations import (
    validate_int_notboolean,
    validate_nonempty_string,
    validate_number_notboolean,
)


def select_best_window(scored_windows: list[dict]) -> dict:
    """Return a copy of the highest-scoring window with its provenance.

    Ranks candidate windows by their relevance score and returns the best
    one. Ties are broken deterministically in favour of the window that
    starts and ends earliest in the document (lower ``char_start`` and
    ``char_end`` offsets), so repeated calls on identical input always
    yield the same result.

    Args:
        scored_windows: A non-empty list of window dictionaries. Each
            window must contain at least the keys ``score`` (a numeric
            relevance score, not a boolean), ``char_start``, and
            ``char_end``. The input list is not modified.

    Returns:
        A shallow copy of the highest-ranked window dictionary,
        including its original provenance fields.

    Raises:
        ValueError: If ``scored_windows`` is None or an empty list.
        TypeError: If any window's ``score`` is not a valid number
            (as enforced by ``validate_number_notboolean``).
    """

    if scored_windows is None or scored_windows == []:
        raise ValueError("scored_windows must not be empty")

    for window in scored_windows:
        validate_number_notboolean(window["score"])

    best_window = max(
        scored_windows,
        key=lambda window: (
            window["score"],
            -window["char_start"],
            -window["char_end"],
        ),
    )
    return best_window.copy()


def score_windows(
    model,
    tokenizer,
    query: str,
    windows: list[dict],
    *,
    batch_size: int = 8,
    max_sequence_tokens: int = 512,
) -> list[dict]:
    """Score prepared query-window pairs in batches, preserving provenance.

    Tokenize pairs with special tokens and padding, without truncation,
    then run the model in evaluation mode under inference mode. Scores
    are raw logits, not normalized probabilities; higher values indicate
    greater relevance. Windows are neither sorted nor filtered.

    Args:
        model: A reranking model exposing ``eval()`` and returning an
            object whose ``logits`` tensor has shape ``(batch_length, 1)``.
        tokenizer: A pair tokenizer exposing ``model_max_length`` and
            returning PyTorch ``input_ids`` and ``attention_mask`` tensors.
            Use the same tokenizer used to prepare the windows.
        query: A string containing at least one non-whitespace character.
        windows: Prepared window dictionaries containing ``text`` and
            ``pair_tokens`` (the query-window token count, including special
            tokens). Length-mismatch diagnostics also use ``token_start``
            and ``token_end``. Other provenance fields are preserved.
        batch_size: Maximum number of pairs per batch. Must be a positive
            integer, excluding booleans. Defaults to 8.
        max_sequence_tokens: Maximum padded sequence length per batch.
            Must be a positive integer, excluding booleans, no greater
            than ``tokenizer.model_max_length``. Defaults to 512.

    Returns:
        Shallow copies of the windows in input order, each with a ``score``
        field containing a finite numeric logit. Any existing ``score`` is
        replaced. The input dictionaries are not modified. Returns an empty
        list for ``None`` or empty windows, after validating the parameters
        and query.

    Raises:
        ValueError: If a numeric parameter or query is invalid, a padded
            batch exceeds the token limit, a token-length check fails,
            logits have an unexpected shape, or a score is invalid or
            non-finite.

    Notes:
        PyTorch is imported only for non-empty windows. The model remains
        in evaluation mode after the call; its previous mode is not restored.
    """

    # Validate numeric parameters
    for value in (batch_size, max_sequence_tokens):
        validate_int_notboolean(value)

        if value == max_sequence_tokens and not (
            0 < max_sequence_tokens <= tokenizer.model_max_length
        ):
            raise ValueError(
                f"max_sequence_tokens must satisfy "
                f"0 < max_sequence_tokens <= tokenizer.model_max_length "
                f"({tokenizer.model_max_length}); got {max_sequence_tokens!r}."
            )

        if value == batch_size and not batch_size > 0:
            raise ValueError(
                f"batch_size must be an integer greater than 0; got {batch_size!r}."
            )

    # Reject an empty or whitespace-only query
    validate_nonempty_string(query)

    # Return `[]` if there are no windows.
    if windows is None or windows == []:
        return []

    # Import `torch` inside the function
    import torch

    model.eval()

    result: list[dict] = []

    # Iterate over the windows in batches:
    # `range` advances in steps of `batch_size`; the last batch may be smaller.
    for start in range(0, len(windows), batch_size):
        windows_batch = windows[start : start + batch_size]

        # Prepare the inputs for each batch:
        features = tokenizer(
            [query] * len(windows_batch),
            [window["text"] for window in windows_batch],
            add_special_tokens=True,
            padding=True,
            truncation=False,
            return_tensors="pt",
        )

        # Check that `features["input_ids"].shape[1]` does not exceed the maximum.
        if not features["input_ids"].shape[1] <= max_sequence_tokens:
            raise ValueError(
                f"Padded batch sequence length ({features['input_ids'].shape[1]}) "
                f"exceeds max_sequence_tokens ({max_sequence_tokens})."
            )

        actual_lengths = features["attention_mask"].sum(dim=1).tolist()

        # The mask contains 'ones' for actual tokens and 'zeros' for padding. Check that each length matches its window's `pair_tokens`.
        for window, actual_length in zip(
            windows_batch,
            actual_lengths,
            strict=True,
        ):
            if actual_length != window["pair_tokens"]:
                raise ValueError(
                    f"Actual pair length ({actual_lengths[0]}) does not match "
                    f"pair_tokens ({window['pair_tokens']}) for window "
                    f"({window['token_start']}, {window['token_end']})."
                )

        with torch.inference_mode():
            logits = model(**features).logits

        # Validate that the shape is `(len(batch), 1)`.
        if logits.shape != (len(windows_batch), 1):
            raise ValueError(
                f"Expected logits shape {(len(windows_batch), 1)}, "
                f"got {tuple(logits.shape)}."
            )

        # Validate that all scores are finite.
        scores = logits[:, 0].tolist()
        [validate_number_notboolean(score) for score in scores]

        for window, score in zip(windows_batch, scores):
            result.append({**window, "score": score})

    return result


def rerank_candidates(
    model,
    tokenizer,
    query: str,
    rows: list[dict],
    fused_hits: list[tuple[str, float]],
    *,
    candidate_limit: int = 20,
    batch_size: int = 8,
    max_sequence_tokens: int = 512,
    overlap_tokens: int = 64,
) -> list[dict]:
    """Rerank leading RRF candidates using their highest-scoring windows.

    Takes the top ``candidate_limit`` results from a fused (e.g. RRF) hit
    list, slices each candidate's text into overlapping query-aware
    windows, scores every window with the cross-encoder reranker, and
    selects the highest-scoring window per candidate. Each output row
    retains the original retrieval row, including its full text, and
    adds the selected evidence snippet in ``best_window`` together with
    reranking metadata.

    Results are sorted by descending best-window score, with ties broken
    by ascending ``retrieval_id``. ``rrf_rank`` preserves each candidate's
    original RRF position. Window selection and result ordering are
    deterministic for identical scores; model inference itself is not
    guaranteed to be deterministic.

    Args:
        model: A reranking model exposing ``eval()`` and returning an
            object whose ``logits`` tensor has shape ``(batch_length, 1)``.
            Typically a cross-encoder loaded with ``AutoModelForSequenceClassification``.
        tokenizer: Tokenizer supporting character-offset mappings,
            ``model_max_length``, and ``num_special_tokens_to_add(pair=True)``.
            Must also tokenize query-window pairs into PyTorch
            ``input_ids`` and ``attention_mask`` tensors.
        query: A non-empty, non-whitespace string used both to slice
            each candidate into query-aware windows and to score them.
        rows: Retrieval-unit rows keyed by ``retrieval_id``. Each row
            must contain at least ``retrieval_id``, ``text``, and
            ``char_start``. The list is not modified. ``retrieval_id``
            values must be unique; duplicates raise ``ValueError``.
        fused_hits: Ordered ``(retrieval_id, fused_score)`` pairs from a
            prior retrieval stage (e.g. RRF fusion). Only the first
            ``candidate_limit`` entries are considered, in their given
            order. Every selected ``retrieval_id`` must be present in
            ``rows``; unknown IDs raise ``ValueError``. Repeated IDs are
            processed separately, not deduplicated.
        candidate_limit: Maximum number of leading ``fused_hits`` to
            rerank. Must be a positive integer, excluding booleans.
            Defaults to ``20``.
        batch_size: Maximum number of query-window pairs scored per
            forward pass. Must be a positive integer, excluding booleans.
            Defaults to ``8``.
        max_sequence_tokens: Maximum padded sequence length per batch,
                        including query, passage window, and pair special tokens.
                        The passage window budget subtracts query tokens and pair
                        special tokens from this limit. Must be a positive integer,
                        excluding booleans, no greater than ``tokenizer.model_max_length``.
                        Defaults to ``512``.
        overlap_tokens: Number of overlapping tokens between consecutive
            windows of the same candidate. Must be a non-negative
                        integer, excluding booleans, smaller than the effective
                        passage window budget. Defaults to ``64``.

    Returns:
                A list of result dictionaries sorted by descending ``score``,
                then ascending ``retrieval_id``. Each dictionary contains:

        * All original fields of the corresponding ``rows`` entry
                    (including ``retrieval_id``, the full original ``text``, and
                    ``char_start``), except fields overwritten by the reranking
                    metadata below.
        * ``rrf_rank``: 1-based position of the candidate within the
          first ``candidate_limit`` ``fused_hits`` entries.
        * ``rrf_score``: The fused score of the candidate as supplied
          in ``fused_hits`` (passed through unchanged).
        * ``score``: The relevance logit of the best-scoring window for
          that candidate, produced by :func:`score_windows`. Higher
          values indicate greater relevance.
        * ``window_count``: The number of windows the candidate was
          split into before scoring.
        * ``best_window``: The selected window dictionary, including
          ``text``, ``char_start`` / ``char_end`` (offsets within the
          candidate's ``text``), ``token_start`` / ``token_end``,
          ``pair_tokens``, and ``source_char_start`` / ``source_char_end``
          (the window's character offsets translated back to the
          original Source Unit, computed as
                    the corresponding row's ``char_start`` plus the window's
                    ``char_start`` or ``char_end``). End offsets are exclusive.

                On success, returns exactly ``len(fused_hits[:candidate_limit])``
                entries, including repeated IDs. Returns an empty list when
                ``fused_hits`` is empty. Empty ``rows`` with selected hits raises
                ``ValueError``. Input rows and hits are not modified.

    Raises:
        ValueError: If ``candidate_limit`` is not a positive integer;
            if ``rows`` contains duplicate ``retrieval_id`` values
            (message contains ``"unique"``); if any leading
            ``fused_hits`` entry references a ``retrieval_id`` not
            present in ``rows`` (message contains
            ``"Unknown retrieval ID"``); or if any of
            ``prepare_rerank_windows`` / :func:`score_windows` /
            :func:`select_best_window` raises while processing a
            candidate, including invalid query or passage text, invalid
            numeric parameters, insufficient passage budget, invalid
            window bounds, token-length mismatches, unexpected logits
            shape, or non-finite scores.

    Notes:
        ``candidate_limit``, row ID uniqueness, and selected hit IDs are
        checked before processing. Query, passage, and window/scoring
        parameters are validated only when a candidate is processed.
        PyTorch is not imported here; it is imported lazily inside
        :func:`score_windows` only when at least one window is scored.
        Scoring leaves the model in evaluation mode; its previous mode
        is not restored. Beyond selecting the leading candidates and
        their best windows, no score threshold or deduplication is applied.
        The caller decides whether to apply a final score threshold,
        take the top-N, or pass results to a generation stage.
    """

    # Validate that `candidate_limit` is an integer, excluding booleans, and greater than zero.
    validate_int_notboolean(candidate_limit)
    if candidate_limit <= 0:
        raise ValueError("candidate_limit must be an integer greater than 0.")

    # Build `rows_by_id`. If duplicate IDs exist, raise `ValueError` with a message containing `"unique"`.
    rows_by_id = {}
    for row in rows:
        retrieval_id = row["retrieval_id"]
        if retrieval_id in rows_by_id:
            raise ValueError(
                f"Rows must have unique 'retrieval_id' values; "
                f"found duplicate: {retrieval_id!r}"
            )
        rows_by_id[retrieval_id] = row

    # Select `fused_hits[:candidate_limit]`. Verify that their IDs exist in `rows_by_id`; if any is missing, raise `ValueError` with `"Unknown retrieval ID"` in the message.
    candidate_rrf_hits = fused_hits[:candidate_limit]
    for retrieval_id, _ in candidate_rrf_hits:
        if retrieval_id not in rows_by_id:
            raise ValueError(f"Unknown retrieval ID: {retrieval_id!r}")

    result: list[dict] = []
    # Iterate over those candidates with `enumerate(..., start=1)` to preserve their RRF position.
    for rrf_rank, (retrieval_id, rrf_score) in enumerate(candidate_rrf_hits, start=1):

        retrieval_row_candidate = rows_by_id[retrieval_id]

        # Prepare the windows for `retrieval_row_candidate["text"]`.
        prepared_retrieval_row_windows = prepare_rerank_windows(
            tokenizer,
            query,
            passage=retrieval_row_candidate["text"],
            max_sequence_tokens=max_sequence_tokens,
            overlap_tokens=overlap_tokens,
        )

        # Score them with `score_windows`.
        retrieval_row_scored_windows = score_windows(
            model,
            tokenizer,
            query,
            windows=prepared_retrieval_row_windows,
            batch_size=batch_size,
            max_sequence_tokens=max_sequence_tokens,
        )

        # Select the best one with `select_best_window`.
        best_retrieval_row_window = select_best_window(retrieval_row_scored_windows)

        # Add to that window its positions within the Source Unit.
        best_retrieval_row_window["source_char_start"] = (
            retrieval_row_candidate["char_start"]
            + best_retrieval_row_window["char_start"]
        )
        best_retrieval_row_window["source_char_end"] = (
            retrieval_row_candidate["char_start"]
            + best_retrieval_row_window["char_end"]
        )

        # Append the original row to the result, and add new properties:
        result.append(
            {
                **retrieval_row_candidate,
                "rrf_rank": rrf_rank,
                "rrf_score": rrf_score,
                "score": best_retrieval_row_window["score"],
                "window_count": len(retrieval_row_scored_windows),
                "best_window": best_retrieval_row_window,
            }
        )

    # Build a result per candidate and sort them by descending score. In case of a tie, use ascending `retrieval_id`.
    return sorted(result, key=lambda item: (-item["score"], item["retrieval_id"]))

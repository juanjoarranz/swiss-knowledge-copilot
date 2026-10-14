from knowledge_copilot.utils.validations import validate_int_notboolean


def plan_token_windows(
    token_count: int,  # total number of tokens
    window_size: int,  # max number of tokens per window
    overlap: int = 64,  # number of tokens overlap
) -> list[tuple[int, int]]:
    """Plan overlapping token windows with exclusive end positions.

    Args:
        token_count: Total number of tokens; must be nonnegative.
        window_size: Maximum number of tokens per window; must be positive.
        overlap: Number of tokens shared by consecutive windows. Defaults to
            64 and must satisfy ``0 <= overlap < window_size``.

    Returns:
        A list of ``(start, end)`` pairs representing ``tokens[start:end]``.
        Returns an empty list when ``token_count`` is zero. The final window
        may contain fewer than ``window_size`` tokens.

    Raises:
        ValueError: If a numeric argument is outside its allowed range.

    Note:
        All arguments must be integers, excluding booleans, as enforced by
        ``validate_int_notboolean``.
    """

    for param in (token_count, window_size, overlap):
        validate_int_notboolean(param)

        if param == token_count and token_count < 0:
            raise ValueError("token_count must be greater than or equal to 0")

        if param == window_size and window_size <= 0:
            raise ValueError("window_size must be greater than 0")

        if param == overlap and not 0 <= overlap < window_size:
            raise ValueError("overlap must satisfy 0 <= overlap < window_size")

    if token_count == 0:
        return []

    # Each window includes the token at start but not the token at end.
    token_windows = []
    start = 0
    end = 0
    while end < token_count:
        end = min(start + window_size, token_count)
        token_windows.append((start, end))
        start = end - overlap

    return token_windows


def materialize_token_windows(
    text: str,
    offsets: list[tuple[int, int]],  # text offsets
    windows: list[tuple[int, int]],  # token windows (from plan_token_windows)
) -> list[dict]:
    """Extract original text windows using tokenizer character offsets.

    Args:
        text: Original text to slice, matching the text used by the tokenizer.
        offsets: One ``(start, end)`` character-offset pair per token, in
            token order, with exclusive ends. Each pair must satisfy
            ``0 <= start <= end <= len(text)``. Tokens may share offsets.
        windows: ``(start, end)`` token-index pairs, typically produced by
            ``plan_token_windows``, with exclusive ends. Each pair must
            satisfy ``0 <= start < end <= len(offsets)``.

    Returns:
        A list of dictionaries in the same order as ``windows``, each with
        ``token_start``, ``token_end``, ``char_start``, ``char_end``, and
        ``text``. Character bounds come from the first and last tokens in
        each window; ``text`` is the exact slice
        ``text[char_start:char_end]``, preserving internal whitespace and
        original characters. Returns an empty list when ``windows`` is empty
        and all supplied offsets are valid.

    Raises:
        ValueError: If an offset or window value is not an integer (excluding
            booleans), a pair is outside its allowed range, or a window's
            computed character range is empty or reversed.

    Note:
        Offsets are character positions in ``text``, not byte positions.
        Both offset and window end positions are exclusive. Text outside
        the first and last token's character bounds is not included.
    """

    for offset in offsets:
        [validate_int_notboolean(value) for value in offset]
        if not (0 <= offset[0] <= offset[1] <= len(text)):
            raise ValueError(
                f"Invalid offset {offset!r}: expected 0 <= start <= end <= "
                f"len(text) ({len(text)})."
            )

    for window in windows:
        [validate_int_notboolean(value) for value in window]
        if not (0 <= window[0] < window[1] <= len(offsets)):
            raise ValueError(
                f"Invalid window {window!r}: expected 0 <= start < end <= "
                f"len(offsets) ({len(offsets)})."
            )

    if windows is None:
        return []

    text_windows = []
    for window_tokens in windows:
        token_start = window_tokens[0]
        token_end = window_tokens[1]

        char_start = offsets[token_start][0]
        char_end = offsets[token_end - 1][1]

        if not char_start < char_end:
            raise ValueError(
                f"Invalid character range ({char_start}, {char_end}) for token "
                f"window {window_tokens!r}: expected char_start < char_end."
            )

        window_text = text[char_start:char_end]

        text_windows.append(
            {
                "token_start": token_start,
                "token_end": token_end,
                "char_start": char_start,
                "char_end": char_end,
                "text": window_text,
            }
        )

    return text_windows


def prepare_rerank_windows(
    tokenizer,
    query: str,
    passage: str,
    *,
    max_sequence_tokens: int = 512,
    overlap_tokens: int = 64,
) -> list[dict]:
    """Prepare overlapping passage windows for query-passage reranking.

    Args:
        tokenizer: Tokenizer supporting character-offset mappings,
            ``model_max_length``, and ``num_special_tokens_to_add(pair=True)``.
        query: Nonempty query text, preserved without stripping whitespace.
        passage: Nonempty passage text from which to extract windows.
        max_sequence_tokens: Query-passage token budget, including reserved
            pair special tokens. Defaults to 512 and must satisfy
            ``0 < max_sequence_tokens <= tokenizer.model_max_length``.
        overlap_tokens: Tokens shared by consecutive passage windows. Defaults
            to 64 and must be nonnegative and smaller than the passage budget.

    Returns:
        A list of dictionaries containing ``token_start``, ``token_end``,
        ``char_start``, ``char_end``, ``text``, and ``pair_tokens``. Token bounds
        refer to the original passage's token positions; character bounds
        refer to positions in ``passage``. Both end positions are exclusive.
        A passage that fits is returned unchanged, including outer whitespace.
        Longer passages are sliced using the first and last token offsets of
        each window, preserving original characters and internal whitespace.

    Raises:
        ValueError: If either text is None, empty, or whitespace-only; a numeric
            argument is not an integer (excluding booleans) or is out of range;
            the query leaves no passage budget; offsets or window bounds are
            invalid; or a retokenized pair exceeds ``max_sequence_tokens``.

    Note:
        The passage budget subtracts query tokens and pair special tokens from
        ``max_sequence_tokens``. Each resulting query-window pair is retokenized
        without truncation and with special tokens included in ``pair_tokens``.
    """

    for text in (query, passage):
        if text is None or text.strip() == "":
            raise ValueError(
                "Query and passage must not be empty or contain only whitespace."
            )

    for value in (max_sequence_tokens, overlap_tokens):
        validate_int_notboolean(value)

    if not 0 < max_sequence_tokens <= tokenizer.model_max_length:
        raise ValueError(
            f"max_sequence_tokens must satisfy "
            f"0 < max_sequence_tokens <= tokenizer.model_max_length "
            f"({tokenizer.model_max_length}); got {max_sequence_tokens!r}."
        )

    query_token_ids = tokenizer(
        query,
        add_special_tokens=False,
        truncation=False,
        verbose=False,
    )["input_ids"]

    passage_encoding = tokenizer(
        passage,
        add_special_tokens=False,
        truncation=False,
        return_offsets_mapping=True,
        verbose=False,
    )

    # Reserve space for the query and pair special tokens.
    special_tokens = tokenizer.num_special_tokens_to_add(pair=True)
    max_passage_window_size = (
        max_sequence_tokens - len(query_token_ids) - special_tokens
    )

    if max_passage_window_size <= 0 or not (
        0 <= overlap_tokens < max_passage_window_size
    ):
        raise ValueError(
            f"window_size must be positive and overlap_tokens must satisfy "
            f"0 <= overlap_tokens < window_size; got window_size={max_passage_window_size} "
            f"and overlap_tokens={overlap_tokens}."
        )

    passage_token_ids = passage_encoding["input_ids"]

    # Offsets map token positions to character slices in the original passage.
    passage_offsets = passage_encoding["offset_mapping"]

    # windows construction and verification:
    # Preserve the entire passage when it fits; otherwise extract offset slices.
    while True:
        windows = []
        max_excess = 0
        if len(passage_token_ids) <= max_passage_window_size:

            windows.append(
                {
                    "token_start": 0,
                    "token_end": len(passage_token_ids),
                    "char_start": 0,
                    "char_end": len(passage),
                    "text": passage,
                }
            )

        else:
            token_windows = plan_token_windows(
                token_count=len(passage_token_ids),
                window_size=max_passage_window_size,
                overlap=overlap_tokens,
            )

            windows = materialize_token_windows(
                text=passage, offsets=passage_offsets, windows=token_windows
            )

        # Retokenize each pair to check its actual length without truncation.
        for window in windows:
            pair_token_ids = tokenizer(
                query,
                window["text"],
                add_special_tokens=True,
                truncation=False,
                verbose=False,
            )["input_ids"]

            window["pair_tokens"] = len(pair_token_ids)
            max_excess = max(max_excess, window["pair_tokens"] - max_sequence_tokens)

        if max_excess == 0:
            return windows

        max_passage_window_size -= max_excess

        if max_passage_window_size <= overlap_tokens:
            raise ValueError(
                "Cannot fit query-window pairs while preserving "
                "the configured overlap."
            )

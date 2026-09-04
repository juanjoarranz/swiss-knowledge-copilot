"""BM25 keyword retrieval implementation."""

import re


def tokenize(text: str) -> list[str]:
    """Convert text into lowercase tokens split on whitespace and punctuation."""
    return [token for token in re.split(r"[\W_]+", text.lower()) if token]

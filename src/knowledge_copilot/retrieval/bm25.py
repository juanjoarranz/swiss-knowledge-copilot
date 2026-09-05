"""BM25 keyword retrieval implementation."""

import math
import re
from collections import Counter
from dataclasses import dataclass


def tokenize(text: str) -> list[str]:
    """Convert text into lowercase tokens split on whitespace and punctuation."""
    return [token for token in re.split(r"[\W_]+", text.lower()) if token]


def inverse_document_frequency(
    document_count: int,
    document_frequency: int,
) -> float:
    """Calculate IDF from the total and matching retrieval unit counts."""
    """IDF (Inverse Document Frequency) measures how rare a term is across a corpus — rare terms are more informative."""
    return math.log(
        1 + (document_count - document_frequency + 0.5) / (document_frequency + 0.5)
    )


def term_frequency_weight(
    term_frequency: int,
    document_length: int,
    average_document_length: float,
    k1: float = 1.2,
    b: float = 0.75,
) -> float:
    """Calculate the BM25 term frequency weight with length normalization."""
    length_ratio = document_length / average_document_length
    length_normalization = 1 - b + b * length_ratio

    numerator = term_frequency * (k1 + 1)
    denominator = term_frequency + k1 * length_normalization

    return numerator / denominator


@dataclass
class SearchResult:
    """Store the search status and ranked retrieval unit scores."""

    status: str
    hits: list[tuple[str, float]]


class BM25Index:
    """Store retrieval unit statistics and score keyword queries."""

    def __init__(self, units: dict[str, str]) -> None:
        self.term_frequencies = {
            unit_id: Counter(tokenize(text)) for unit_id, text in units.items()
        }
        self.document_lengths = {
            unit_id: sum(frequencies.values())
            for unit_id, frequencies in self.term_frequencies.items()
        }
        self.document_count = len(units)

        total_length = sum(self.document_lengths.values())
        self.average_document_length = (
            total_length / self.document_count if self.document_count > 0 else 0.0
        )

        self.document_frequencies: Counter[str] = Counter()
        for frequencies in self.term_frequencies.values():
            self.document_frequencies.update(frequencies.keys())

    def score(self, query: str) -> dict[str, float]:
        """Return a BM25 score for every retrieval unit."""
        query_terms = dict.fromkeys(tokenize(query))
        scores: dict[str, float] = {}

        for unit_id, frequencies in self.term_frequencies.items():
            unit_score = 0.0

            for term in query_terms:
                term_frequency = frequencies[term]
                if term_frequency == 0:
                    continue

                idf = inverse_document_frequency(
                    document_count=self.document_count,
                    document_frequency=self.document_frequencies[term],
                )
                weight = term_frequency_weight(
                    term_frequency=term_frequency,
                    document_length=self.document_lengths[unit_id],
                    average_document_length=self.average_document_length,
                )
                unit_score += idf * weight

            scores[unit_id] = unit_score

        return scores

    def search(self, query: str) -> SearchResult:
        """Return the five highest-scoring retrieval units."""
        scores = self.score(query)

        if not any(score > 0 for score in scores.values()):
            return SearchResult(
                status="no evidence",
                hits=[],
            )

        ranked_hits = sorted(
            scores.items(),
            key=lambda item: (-item[1], item[0]),
        )

        return SearchResult(
            status="ok",
            hits=ranked_hits[:5],
        )

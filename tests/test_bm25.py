import pytest  # type: ignore[import]

from knowledge_copilot.retrieval.bm25 import (
    BM25Index,
    inverse_document_frequency,
    term_frequency_weight,
    tokenize,
)


def test_tokenize_lowercases_and_splits_on_whitespace_and_punctuation():
    text = "AI systems: safe, accountable—and useful."

    assert tokenize(text) == [
        "ai",
        "systems",
        "safe",
        "accountable",
        "and",
        "useful",
    ]


def test_tokenize_preserves_accents_and_does_not_apply_stemming():
    text = "Données sûres; company companies."

    assert tokenize(text) == [
        "données",
        "sûres",
        "company",
        "companies",
    ]


def test_inverse_document_frequency_rewards_rare_terms():
    rare_term_idf = inverse_document_frequency(
        document_count=3,
        document_frequency=1,
    )
    common_term_idf = inverse_document_frequency(
        document_count=3,
        document_frequency=3,
    )

    assert rare_term_idf == pytest.approx(0.980829, abs=1e-6)
    assert common_term_idf == pytest.approx(0.133531, abs=1e-6)
    assert rare_term_idf > common_term_idf


def test_term_frequency_weight_rewards_repetition_with_diminishing_returns():
    single_occurrence = term_frequency_weight(
        term_frequency=1,
        document_length=10,
        average_document_length=10.0,
    )
    two_occurrences = term_frequency_weight(
        term_frequency=2,
        document_length=10,
        average_document_length=10.0,
    )

    assert single_occurrence == pytest.approx(1.0)
    assert two_occurrences == pytest.approx(1.375)
    assert single_occurrence < two_occurrences < 2 * single_occurrence


def test_term_frequency_weight_favors_shorter_units_for_equal_frequency():
    short_unit_weight = term_frequency_weight(
        term_frequency=1,
        document_length=5,
        average_document_length=10.0,
    )
    long_unit_weight = term_frequency_weight(
        term_frequency=1,
        document_length=15,
        average_document_length=10.0,
    )

    assert short_unit_weight == pytest.approx(1.257143, abs=1e-6)
    assert long_unit_weight == pytest.approx(0.830189, abs=1e-6)
    assert short_unit_weight > long_unit_weight


@pytest.mark.parametrize("document_length", [0, 5, 15])
def test_term_frequency_weight_is_zero_when_term_is_absent(
    document_length: int,
):
    weight = term_frequency_weight(
        term_frequency=0,
        document_length=document_length,
        average_document_length=10.0,
    )

    assert weight == 0.0


def test_bm25_index_scores_units_by_summing_query_term_contributions():
    units = {
        "demo.en#section-1": "data protection",
        "demo.en#section-2": "data security",
        "demo.en#section-3": "public guidance",
    }
    index = BM25Index(units)

    # for name, value in vars(index).items():
    #     print(f"{name} = {value}")

    scores = index.score("data protection")

    assert scores == pytest.approx(
        {
            "demo.en#section-1": 1.450833,
            "demo.en#section-2": 0.470004,
            "demo.en#section-3": 0.0,
        },
        abs=1e-6,
    )


def test_bm25_index_counts_each_unit_once_for_document_frequency():
    units = {
        "demo.en#section-1": "data data protection",
        "demo.en#section-2": "data security rules",
        "demo.en#section-3": "public safety guidance",
    }
    index = BM25Index(units)

    scores = index.score("data")

    assert scores == pytest.approx(
        {
            "demo.en#section-1": 0.646255,
            "demo.en#section-2": 0.470004,
            "demo.en#section-3": 0.0,
        },
        abs=1e-6,
    )


@pytest.mark.parametrize("query", ["astronomy", "", "   ", "!?..."])
def test_bm25_index_scores_zero_when_query_has_no_matching_terms(
    query: str,
):
    units = {
        "demo.en#section-1": "data protection",
        "demo.en#section-2": "public guidance",
    }
    index = BM25Index(units)

    scores = index.score(query)

    assert scores == {
        "demo.en#section-1": 0.0,
        "demo.en#section-2": 0.0,
    }


def test_bm25_index_returns_no_scores_when_index_is_empty():
    index = BM25Index({})

    assert index.score("data") == {}


def test_bm25_index_scores_zero_when_all_units_are_empty():
    index = BM25Index(
        {
            "demo.en#section-1": "",
            "demo.en#section-2": "",
        }
    )

    assert index.score("data") == {
        "demo.en#section-1": 0.0,
        "demo.en#section-2": 0.0,
    }


def test_bm25_search_returns_the_five_highest_scoring_units():
    units = {
        "demo.en#section-1": "data public public public public public",
        "demo.en#section-2": "data data public public public public",
        "demo.en#section-3": "data data data public public public",
        "demo.en#section-4": "data data data data public public",
        "demo.en#section-5": "data data data data data public",
        "demo.en#section-6": "data data data data data data",
    }
    index = BM25Index(units)

    result = index.search("data")

    assert result.status == "ok"
    assert [unit_id for unit_id, _ in result.hits] == [
        "demo.en#section-6",
        "demo.en#section-5",
        "demo.en#section-4",
        "demo.en#section-3",
        "demo.en#section-2",
    ]

    scores = [score for _, score in result.hits]
    assert scores == sorted(scores, reverse=True)


@pytest.mark.parametrize("query", ["astronomy", "", "   ", "!?..."])
def test_bm25_search_returns_no_evidence_when_no_query_term_matches(
    query: str,
):
    units = {
        "demo.en#section-1": "data protection",
        "demo.en#section-2": "public guidance",
    }
    index = BM25Index(units)

    result = index.search(query)

    assert result.status == "no evidence"
    assert result.hits == []


def test_bm25_search_breaks_ties_by_unit_id_regardless_of_input_order():
    units = {
        "demo.en#section-3": "data protection",
        "demo.en#section-1": "data protection",
        "demo.en#section-2": "data protection",
    }
    reversed_units = dict(reversed(list(units.items())))

    result = BM25Index(units).search("data")
    reversed_result = BM25Index(reversed_units).search("data")

    assert result.status == "ok"
    assert [unit_id for unit_id, _ in result.hits] == [
        "demo.en#section-1",
        "demo.en#section-2",
        "demo.en#section-3",
    ]
    assert reversed_result.status == result.status
    assert reversed_result.hits == result.hits


@pytest.mark.parametrize(
    "query",
    [
        "DATA, protection!",
        "data data protection protection",
    ],
)
def test_bm25_search_normalizes_and_deduplicates_query_terms(query: str):
    units = {
        "demo.en#section-1": "data protection",
        "demo.en#section-2": "data security",
        "demo.en#section-3": "public guidance",
    }
    index = BM25Index(units)

    expected = index.search("data protection")
    result = index.search(query)

    assert result.status == expected.status
    assert result.hits == expected.hits

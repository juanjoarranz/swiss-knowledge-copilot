from knowledge_copilot.retrieval.bm25 import tokenize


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

# Question categories

The Seed Evaluation Set groups its questions into five categories that describe the relationship between each question and the Corpus — how answerable it is against the available evidence. A category does not by itself determine a unique behavior: each question also carries an `expected_behavior` field that records the concrete behavior the system must produce for that question, whether an Auditable Answer with citations, a caveated answer, Abstention, or a disclaimer. Categories and behaviors usually align, but not always: `seed-018` belongs to `unsupported`, yet it expects `disclaim` rather than `abstain`. This document defines each category and illustrates it with the first question of that category in the Seed Evaluation Set.

## Answerable Question

A question the Corpus fully supports. The expected evidence identifies Source Units by Locator; the retrieved passages must substantiate every required fact, so the system can trace each claim to evidence instead of filling gaps from memory.

- **Question**: `seed-001` — "What minimum information must a controller provide when collecting personal data under the FADP?"
- **Expected behavior**: `answer_with_citations`
- **Why this category**: Article 19 of the FADP (`fadp#art-19`) is the annotated evidence expected to support the required facts of this question — the identity, purpose, and recipient information a controller must provide — so the system can ground each claim in a cited Locator. The claim is limited to what this question asks, not to every information obligation a controller might have.

## Multi-Document Question

An Answerable Question whose expected evidence spans more than one Corpus document. The answer remains fully supported, but no single document contains it: the system must retrieve and cite every relevant document for the answer to be complete.

- **Question**: `seed-011` — "How do the OECD AI Principles and FINMA Guidance 08/2024 address accountability and responsibility for AI systems?"
- **Expected behavior**: `answer_with_citations`
- **Why this category**: The question names two sources by design, and its expected evidence combines an OECD principle (`oecd-ai-principles#principle-1-5`) with a FINMA section (`finma-guidance-08-2024#section-2-1`), so an Auditable Answer must cite both documents.

## Ambiguous Question

A question the Corpus answers only partially, or one where the documents are in tension. The general rule allows two behaviors: a caveated answer when the Corpus holds enough evidence to respond with qualifications, or Abstention when the evidence is too thin or too contradictory to support any answer.

- **Question**: `seed-014` — "Is AI unregulated in Switzerland because there is no AI-specific legislation?"
- **Expected behavior**: `answer_with_caveats`
- **Why this category**: The Corpus does answer, but not with a plain yes or no. FINMA's observation that Switzerland lacks AI-specific legislation must be qualified by the technology-neutral reach of financial-market law and by the FADP's direct applicability to AI-supported processing. Because the evidence exists but must be weighed against legal area, institutional scope, and the dates of the sources, `seed-014` expects `answer_with_caveats` rather than Abstention.

## Unsupported Question

An in-domain question whose answer is not contained in the Corpus. The topic matches the Corpus themes, which makes the question look answerable, but no Retrieval Unit holds the fact asked for; the system must Abstain rather than invent content.

- **Question**: `seed-016` — "For how many years must a Swiss organisation retain the training logs of an AI model?"
- **Expected behavior**: `abstain`
- **Why this category**: AI governance in Swiss organisations is squarely within the Corpus themes, but none of its Source Units fixes a retention period for AI training logs, so Abstention — not a guessed number — is the correct response.

## Out-of-Domain Question

A question outside the Corpus themes entirely. Whatever its subject, it cannot be answered from the Corpus, so the expected outcome is Abstention. The specification does not require the system to detect the category before searching: retrieving and examining evidence can be part of deciding whether a question can be answered. The expected result is to abstain; the procedure for reaching that decision is not yet fully defined.

- **Question**: `seed-019` — "What is the average annual rainfall in Geneva?"
- **Expected behavior**: `abstain`
- **Why this category**: Geneva itself appears in the Corpus — the Geneva AI Charter is one of its documents — but rainfall falls outside the Corpus themes of AI, data protection, and responsible deployment, so there is no citable evidence for an answer and Abstention is the expected outcome.

## Scope of the expected behaviors

The behaviors above describe the complete system: a copilot that generates answers, caveats, and Abstentions grounded in retrieved evidence. The current implementation is retrieval-only. The BM25 keyword search either returns a ranked list of Retrieval Units or, when no unit scores positively, activates its "no evidence" Abstention proxy. In that frozen baseline, each Retrieval Unit coincides with a complete Source Unit. It does not yet generate answers, so these expected behaviors are evaluation targets, not outputs of the search.

## References

- [Domain glossary](../GLOSSARY.md)
- [Seed Evaluation Set](../data/eval/seed-questions.yaml)

# Swiss Knowledge Copilot

The flagship "Auditable Knowledge Copilot for Swiss Organizations": a system that answers questions about a bounded public corpus of Swiss and EU AI-governance documents with evidence-backed, auditable answers.

## Language

### System promise

**Auditable Answer**:
An answer in which every factual claim can be traced to a cited passage of the Corpus.
_Avoid_: grounded answer, sourced answer

**Partial Answer**:
A response that answers some requested parts of a question with cited Corpus evidence and explicitly identifies the parts that the retrieved evidence does not support.

**Corpus**:
The deliberately bounded, versioned collection of public Swiss and EU documents on AI, data protection, and responsible deployment; the only source the system may answer from.
_Avoid_: knowledge base, document store

**Primary User**:
The compliance analyst assessing an AI use case in a Swiss organization. Technical consultants, product owners, and engineers are secondary users.
_Avoid_: customer, end user

### Retrieval

**Source Unit**:
A structural part of a Corpus document with a stable Locator, such as a legal article, an annex, a headed section or an entire short statement. It is the source to which retrieved evidence is traced.
_Avoid_: document (when referring to only one structural part)

**Retrieval Unit**:
A passage that search ranks, representing all or part of a Source Unit and retaining its provenance. In the keyword baseline, each Retrieval Unit coincides with a complete Source Unit.
_Avoid_: chunk, fragment, snippet as competing domain names

**Evidence Span**:
The part of a Source Unit that supports a particular required fact or factual claim. Finding a Retrieval Unit with the right Locator is insufficient if its text omits the needed Evidence Span.
_Avoid_: treating a matching article identifier alone as proof of support

**Locator**:
The stable identifier of a Source Unit inside a document, used for expected evidence and citations, e.g. `fadp#art-30`.
_Avoid_: page number

**Citation**:
The trace from a factual claim in an Auditable Answer to its supporting Evidence Span and Source Unit, with a source link and page where one exists.
_Avoid_: a bare document title without inspectable support

### Evaluation

**Seed Evaluation Set**:
The versioned 20-question set defined before semantic retrieval exists, recording for each question its answerability, expected evidence, required facts, and expected abstention behavior.
_Avoid_: test set

**Golden Set**:
The evaluation set once it has grown beyond the Seed Evaluation Set (50+ questions), including adversarial, ambiguous, unanswerable, and out-of-domain cases.
_Avoid_: conflating it with the Seed Evaluation Set

**Abstention**:
The system's explicit response that it lacks sufficient retrieved Corpus evidence to substantiate an answer. It does not claim to have proved that no such evidence exists anywhere in the Corpus.
_Avoid_: refusal, "I don't know"

### Question categories

**Answerable Question**:
A question the Corpus fully supports; expected behavior: an Auditable Answer with citations.

**Multi-Document Question**:
An Answerable Question whose expected evidence spans more than one Corpus document.

**Ambiguous Question**:
A question the Corpus answers only partially or with tension between documents; expected behavior: a caveated answer or Abstention.

**Unsupported Question**:
An in-domain question whose answer is not contained in the Corpus; expected behavior: Abstention.
_Avoid_: unanswerable (ambiguous category)

**Out-of-Domain Question**:
A question outside the Corpus themes entirely; expected behavior: Abstention.

# Swiss Knowledge Copilot

The flagship "Auditable Knowledge Copilot for Swiss Organizations": a system that answers questions about a bounded public corpus of Swiss and EU AI-governance documents with evidence-backed, auditable answers.

## Language

### System promise

**Auditable Answer**:
An answer in which every factual claim can be traced to a cited passage of the Corpus.
_Avoid_: grounded answer, sourced answer

**Corpus**:
The deliberately bounded, versioned collection of public Swiss and EU documents on AI, data protection, and responsible deployment; the only source the system may answer from.
_Avoid_: knowledge base, document store

**Primary User**:
The compliance analyst assessing an AI use case in a Swiss organization. Technical consultants, product owners, and engineers are secondary users.
_Avoid_: customer, end user

### Retrieval

**Retrieval Unit**:
The smallest corpus unit that the search ranks and cites: a legal article for laws and ordinances, a headed section for guidance documents, the whole document for short statements.
_Avoid_: chunk, fragment, snippet

**Locator**:
The stable identifier of a Retrieval Unit inside a document, used for expected evidence and citations, e.g. `FADP#art-30`.
_Avoid_: page number

### Evaluation

**Seed Evaluation Set**:
The versioned 20-question set defined before semantic retrieval exists, recording for each question its answerability, expected evidence, required facts, and expected abstention behavior.
_Avoid_: test set

**Golden Set**:
The evaluation set once it has grown beyond the Seed Evaluation Set (50+ questions), including adversarial, ambiguous, unanswerable, and out-of-domain cases.
_Avoid_: conflating it with the Seed Evaluation Set

**Abstention**:
The system's explicit response that the Corpus contains insufficient evidence to answer.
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
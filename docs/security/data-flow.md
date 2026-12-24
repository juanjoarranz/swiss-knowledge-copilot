# Swiss Knowledge Copilot: Data flow

Swiss Knowledge Copilot answers one question at a time in English or French using a fixed collection of Swiss public documents. Visitors can inspect the original quotations and their sources. The service is informational and cannot provide legal advice.

**Staging requires a Microsoft Entra ID sign-in.** An external provider processes the question even though document search runs locally. Visitors should leave out personal and confidential information.

The diagram covers the question-answering service. The [planned static preview](../operations/release-decision.md) serves reviewed examples and citations from files. Browsing it sends no question, readiness probe or other request to the RAG service. Before live release, document the actual hosting and routing boundaries, including which services receive request metadata and how long they retain it.

## Where data crosses a boundary

![Four boundaries connect the client, admission store, model provider and telemetry to the service. Two local checks protect prompt construction and answer validation.](assets/trust-boundaries.png)

The diagram separates the four interfaces where data crosses a trust boundary (TB) from the two checks the application performs on evidence and drafts (TC).

## What happens to a question

The **blue** bands show four types of requests to the model provider. **Violet** marks local search and validation, **teal** marks budget operations, and **red** shows where the service stops if it cannot confirm a reservation.

```mermaid
---
config:
  sequence:
    diagramMarginX: 12
    messageMargin: 34
---
sequenceDiagram
    accTitle: How Swiss Knowledge Copilot handles a question
    accDescr: A confirmed reservation is required before the provider receives any data. The provider embeds the question, counts candidate and prompt tokens, and may generate a draft. The service checks evidence and validates drafts locally.
    participant V as Browser<br/>TB-01
    participant A as FastAPI + RAG
    participant S as Usage store<br/>TB-02
    participant P as Model provider<br/>TB-03

    V->>A: Question and<br/>answer language
    A->>A: Validate input and check readiness
    rect rgba(13, 180, 150, 0.16)
        A->>S: Check admission<br/>and reserve budget
    end
    alt Reservation denied or unconfirmed
        rect rgba(239, 68, 68, 0.16)
            S-->>A: Denial or no confirmation
            A-->>V: Controlled error
        end
    else Reservation confirmed
        rect rgba(13, 180, 150, 0.16)
            S-->>A: Budget reserved
        end
        rect rgba(44, 153, 255, 0.17)
            A->>P: 1. Embed the question
            P-->>A: Query vector
        end
        rect rgba(150, 99, 245, 0.16)
            A->>A: Search Corpus v2<br/>and rerank locally
        end
        rect rgba(44, 153, 255, 0.17)
            A->>P: 2. Count tokens in candidate texts
            P-->>A: Token count per candidate
        end
        rect rgba(150, 99, 245, 0.16)
            A->>A: TC-01 · Select passages<br/>and check provenance
        end
        rect rgba(44, 153, 255, 0.17)
            A->>P: 3. Count tokens in the full prompt and schema
            P-->>A: Input token count
        end
        opt Within input and cost limits
            rect rgba(44, 153, 255, 0.17)
                A->>P: 4. Generate a draft from the prompt and schema
                P-->>A: Draft and usage data
            end
            rect rgba(150, 99, 245, 0.16)
                A->>A: TC-02 · Check structure,<br/>citations and quotations
            end
        end
        alt Cost confirmed
            rect rgba(13, 180, 150, 0.16)
                A->>S: Record cost and reconcile<br/>the reservation
            end
        else Cost of a paid call uncertain
            Note over A,S: The full reservation stays committed.
        end
        A-->>V: Validated result<br/>or controlled error
    end
```

The diagram follows a valid request to a ready service. Invalid input and failed readiness checks stop earlier. If the service cannot confirm a reservation, it makes no provider call. If a paid call has an uncertain cost, the full reservation stays committed.

**Selection and disclosure happen at different times.** Local search combines BM25 and FAISS results and reranks them. A candidate can reach the provider for token counting and then be excluded from the final prompt. The provider can also receive the complete prompt and output schema during input counting even if generation never starts.

## What the visitor receives

For a complete answer, the interface shows claims with quotations and source details. A partial answer also identifies what the evidence leaves unanswered. An abstention explains why the retrieved evidence is insufficient. Quotations stay in their original language.

The service withholds an invalid draft. A controlled error can include a request ID for troubleshooting. A matching quotation establishes where the words came from. A reviewer still needs to decide whether those words support the claim.

## What can remain after a request

| Location                    | Data and retention                                                                                                                                                                                                                                  |
| --------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Browser                     | The page holds the current question and answer in memory. The application saves the theme preference locally and keeps no conversation history.                                                                                                     |
| Serving process             | Query vectors, candidate token counts and drafts are request-scoped. The container smoke test found no query embedding cache or local usage ledger after a repeated question.                                                                       |
| Usage store                 | Shared counters and individual reservations persist across replicas. Records include request IDs, timestamps and amounts. They omit question and answer text. The deletion schedule for reservations is unverified.                                 |
| Model provider              | The provider processes questions, source text, messages and draft answers. The service disables response storage for generation. Provider monitoring and retention policies can still apply.                                                        |
| Telemetry                   | Application traces record identifiers, timings and outcomes. Evidence summaries can reveal topics through source locators. Staging supports live streaming with standard Container Apps log storage disabled. Operators may keep separate captures. |
| Identity and administration | Sign-in and infrastructure records follow separate retention policies. They can identify visitors and operators. The service makes no anonymity or zero-retention guarantee.                                                                        |

For the risks associated with these flows, see `docs/security/threat-model.md`.

# Public demo release decision

**24 December 2026 · Checkpoint 3, exercise 5.3 · Alternative E**

The owner selected a public, self-guided preview first. **Live questions remain on hold.** Restricted staging stays behind Microsoft Entra ID. The static preview was published and accepted on 27 December 2026. The [Checkpoint 3 report](../evaluation/checkpoint-3-static-preview.md) records its checks and limitations. Live operation still requires the separate release checks and owner approval.

## Alternative E · Visitor flow

Cloudflare manages DNS for the published preview and the planned live subdomain. Azure Static Web Apps Free hosts the preview independently of the RAG service on Azure Container Apps.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 260
    rankSpacing: 32
    nodeSpacing: 28
    padding: 12
---
flowchart TD
    Entry(["copilot.juanjoarranz.info"]) --> Preview["Static preview<br/>Azure Static Web Apps Free"]
    Preview --> Story["Watch the walkthrough<br/>or read Case Study 1"]
    Preview --> Examples["Choose a sample question"]
    Examples --> Evidence["Explore a saved answer,<br/>citations and sources"]
    Preview --> Gate{"Live access approved<br/>and available?"}
    Gate -->|Yes| Button["Try the live Copilot"]
    Button -->|Visitor clicks| Start["Start automatically<br/>and check readiness"]
    Start -->|Ready| App["copilot-app.juanjoarranz.info<br/>Azure Container Apps"]
    App --> Ask["Ask your own question<br/>in English or French"]
    Ask --> Result["Review the answer and citations<br/>or see why evidence is insufficient"]
    Gate -->|No or unknown| Fallback["Offer the static examples"]
    Start -->|Timeout or error| Fallback
    Ask -->|Paused or out of quota| Fallback

    classDef entry fill:#1E3A5F,stroke:#5284B8,color:#FFFFFF
    classDef preview fill:#DBEAFE,stroke:#3974B9,color:#173B69
    classDef sample fill:#E6FAF6,stroke:#0D9488,color:#134E4A
    classDef decision fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef live fill:#EDE9FE,stroke:#8055CF,color:#442584
    class Entry entry
    class Preview,Story preview
    class Examples,Evidence,Fallback sample
    class Gate decision
    class Button,Start,App,Ask,Result live
```

## What a visitor can do

| Delivery | Visitor experience | What starts the RAG service |
| --- | --- | --- |
| Checkpoint 3 · Static preview | Watch a 2–5 minute walkthrough, read [Case Study 1](../case-studies/case-study-1.md) and explore reviewed English and French examples with their citations and source passages. No account or access request. | Nothing. The preview uses static files only. |
| Checkpoint 4 · Live service, subject to approval | Choose **Try the live Copilot**, ask an independent question in English or French and inspect the evidence. No account, application form or individual approval. | The visitor chooses live mode. Startup and readiness checks then run automatically with a time limit. |

Label each example as a previously generated result from the real pipeline. Publish only reviewed material cleared for redistribution. Keep the preview available during a live outage, maintenance or quota exhaustion. If the availability signal is missing or stale, offer the preview only. The service must enforce restrictions independently of the link.

## Why split the release?

The [staging forecast](../evaluation/checkpoint-2-restricted-staging.md#monthly-cost-decision) and [threat model](../security/threat-model.md) show that HTTP traffic can keep replicas running even when every paid question is rejected. The [operator rehearsal](operator-runbook.md#incident-record-and-evidence-limits) demonstrated a manual admission pause. Infrastructure shutdown time and residual charges remain unverified. A static visit should never start a replica.

## When to reconsider live access

All seven live checks were open at this decision. Checkpoint 4 must demonstrate the following for the proposed release.

| Check | Evidence required |
| --- | --- |
| RC-01 · Candidate identity | Match the tested image, Corpus, retrieval, prompt and model settings. Record and test differences in the public route. |
| RC-02 · Access and secrets | Keep staging private, expose only intended routes, protect credentials and verify direct origin access cannot bypass controls. |
| RC-03 · Usage and budget | Verify request and provider limits, bounded replica usage, alert delivery, automatic containment, manual recovery and residual costs. Include staging and public traffic in the forecast. |
| RC-04 · Health and traceability | Trace successful and denied requests without retaining question content in logs. |
| RC-05 · EN/FR and provenance | Review answers, abstentions and citations on the candidate or demonstrate that earlier evidence applies. |
| RC-06 · Fail-closed operation | Demonstrate safe failures, suspension before paid work and rollback with protections and usage intact. |
| RC-07 · Handoff | Deliver Case Study 1 and the walkthrough, update the operating and security documents, and record the evidence and outstanding risks. |

The monthly target is EUR 25. The independent maxima are EUR 35 for Azure, EUR 5 for the provider and EUR 40 combined. Follow the [containment procedure](operator-runbook.md#contain-an-overrun) if any forecast exceeds its maximum or billed spending reaches it.

**Opening live access requires seven passes and a separate, explicit owner decision for that candidate.** Record the date, version, evidence and rollback owner. Otherwise retain the preview and keep public inference disabled.

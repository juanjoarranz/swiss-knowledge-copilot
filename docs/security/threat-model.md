# Swiss Knowledge Copilot: Threat model

**Public interactive access remains on hold.** The largest unresolved risk is the cost of serving sustained HTTP traffic. A request can keep the application running even when admission controls prevent every paid model call.

This assessment considers what would change if a restricted English and French question-answering service became publicly accessible. It covers visitor privacy, service credentials, availability, spending, source integrity and answer quality.

## Five risks after existing controls

![Resource exhaustion is rated high. Prompt injection, credential exposure, sensitive question data and unsafe output are rated medium. The table maps each risk to the relevant trust points and release checks.](assets/threat-families.png)

The ratings express engineering judgments for proposed public access. **High** means the project needs stronger controls or evidence before opening access. **Medium** means a material risk remains for the owner to assess. A rating alone cannot authorize a release.

The trust boundaries (TB) and local checks (TC) appear in `docs/security/data-flow.md`. The release checks (RC) in the diagram cover access and secrets (02), usage and budget (03), health and traceability (04), bilingual answers and provenance (05), and safe failure and recovery (06). Candidate identity (01) and operational handoff (07) apply across all five threats.

### T-01. Abusive traffic and resource exhaustion: High

Shared quotas and persistent reservations limit paid work. In staging, four concurrent attempts produced three admissions and one rejection. Suspending admission also blocked the next question before retrieval or generation.

Rejected requests still consume infrastructure resources. The [staging forecast](../evaluation/checkpoint-2-restricted-staging.md#monthly-cost-decision) projected EUR 15.85 per month at the measured workload and EUR 29.34 under stress without subscription grants. The original EUR 25 ceiling is now the monthly target. The approved maxima are EUR 35 for Azure, EUR 5 for the provider and EUR 40 combined.

The original prototype checked readiness on page load. Under the same stress assumptions, eight additional isolated starts per day at seven replica-minutes each would raise Azure spending to EUR 35.65 and combined spending to EUR 36.85. Azure alone would exceed its maximum.

The [selected design](../operations/release-decision.md) keeps preview visits static. Only an explicit live launch would start readiness checks. Direct HTTP requests and repeated launches could still keep replicas running. Verify traffic limits on every route to the origin, measure replica time and rehearse automatic containment before opening the service. The earlier scenario illustrates exposure under stress. Public traffic and shutdown costs remain unmeasured.

### T-02. Prompt injection: Medium

A question or a retrieved passage can try to redirect the model. The application separates developer instructions from visitor input and supplies retrieved text as untrusted evidence. A fixed corpus and local provenance checks constrain which passages enter the prompt.

The model can still misinterpret an instruction embedded in a source. The bilingual quality review covered selected questions. Resistance to a broad range of adversarial inputs remains unverified.

### T-03. Credential exposure: Medium

The backend uses a server-side secret reference and a managed identity for the admission store. Staging rejected anonymous access to both the interface and the API after restoration. Privacy tests checked selected error paths for sensitive content.

The release review must still check the distributed client, container image, route exposure, identity permissions and operational evidence. An operator screenshot can disclose information that the application deliberately omits from its logs.

### T-04. Sensitive question data: Medium

The application warns visitors to omit confidential information. It keeps no application-managed chat history and excludes raw questions and answers from the inspected trace events.

Question text leaves the service for embedding. Token counting can expose additional source text and the assembled prompt. A source locator can also suggest a visitor's topic. Provider retention, identity records and operator captures need separate consideration.

### T-05. Unsafe or unvalidated output: Medium

The service checks the response structure, citation identifiers and quoted text before display. An isolated staging test withheld a draft with an invalid citation and returned a controlled error.

An authentic quotation can still support only part of a claim. For example, a reviewed partial answer cited the available evidence and explicitly left a monetary amount unanswered. Human review remains necessary to judge whether quotations support the requested facts.

## What the evidence supports

The live English and French review and isolated failure probes ran on an earlier staging build. The later candidate demonstrated admission controls, replica replacement and a configuration rollback using the same image. The full live quality review was not repeated after restoration.

The project must establish which results carry forward. Staging stays restricted. The planned public preview includes a recorded walkthrough, a case study and reviewed examples. Public inference requires all seven checks to pass and explicit owner approval.

The staging measurements and evaluation limitations are documented in `docs/evaluation/checkpoint-2-restricted-staging.md` and `docs/evaluation/build-13-final-report.md`.

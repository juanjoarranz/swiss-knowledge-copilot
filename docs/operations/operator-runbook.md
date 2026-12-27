# Swiss Knowledge Copilot operator runbook

**Keep staging behind Microsoft Entra ID. Public interactive access is on hold.** This guide covers the English and French demo. Use the approved deployment record for the environment you operate.

| Situation | First action |
| --- | --- |
| Suspected credential exposure | [Restrict access and verify secret references](#identify-the-deployment-and-protect-credentials). |
| A visitor reports an error | [Trace the original request](#diagnose-a-failed-request). Avoid replaying the question. |
| Unexpected traffic or a cost alert | [Check each spending limit](#respond-to-cost-alerts). If a maximum triggers containment, act immediately. |
| Stop new paid work | [Inspect and suspend admission](#control-paid-admission). Requests already admitted can still run. |
| Stop replica costs | [Restrict traffic and stop the affected app](#contain-an-overrun). Suspending admission leaves the HTTP service running. |
| Restore service | [Recover behind the access restriction](#recover-and-verify). Preserve any existing pause until its owner approves lifting it. |

## Identify the deployment and protect credentials

1. Verify the Azure tenant, subscription, resource group, app and revisions receiving traffic. Compare the release, image digest, corpus version, scale limits and `DEMO_MONTHLY_PROVIDER_MICROS` with the approved deployment. The same image can run with different limits.
2. Confirm the Entra access policy and managed identity. Check the server-side `OPENAI_API_KEY` secret reference, its Key Vault source and the identity's access. Inspect references only. Keep values, access tokens and full configuration dumps out of terminals, screenshots and incident reports.
3. Match `DEMO_STORAGE_ACCOUNT` and `DEMO_ADMISSION_TABLE` to the approved store. Identify every revision sharing the `demo/state` row. Check the current suspension flag before any change.
4. If exposure is suspected, restrict access, suspend new paid work and notify the credential owner. Revoke or rotate the affected credential, update its reference and verify the replacement on every serving revision. Keep traffic restricted if any binding or permission is uncertain.

## Diagnose a failed request

```mermaid
flowchart TD
    A(["User reports an incident"])
    B["1 · Check /healthz and /readyz"]
    C["2 · Get X-Request-ID from the response"]
    D["Find api_request_completed by request_id"]
    E{"Was the request admitted?"}
    F["3a · Check admission and quota_reason"]
    G["3b · Find matching rag_stage_completed events"]
    H["Record the last stage and outcome if available"]
    I["4 · Check usage and reconciliation before retrying"]
    J["Record the diagnosis as unconfirmed"]

    A --> B --> C --> D --> E
    E -->|No| F
    E -->|Yes| G --> H --> I
    E -->|Missing evidence| J

    classDef start fill:#183153,stroke:#0F2340,color:#FFFFFF,stroke-width:2px
    classDef lookup fill:#E0F2FE,stroke:#0369A1,color:#0C4A6E
    classDef decision fill:#FEF3C7,stroke:#B45309,color:#78350F,stroke-width:2px
    classDef blocked fill:#FFE4E6,stroke:#BE123C,color:#881337
    classDef trace fill:#CCFBF1,stroke:#0F766E,color:#134E4A
    classDef usage fill:#EDE9FE,stroke:#6D28D9,color:#4C1D95,stroke-width:2px
    classDef unknown fill:#F1F5F9,stroke:#64748B,color:#334155,stroke-dasharray:5 3
    class A start
    class B,C,D lookup
    class E decision
    class F blocked
    class G,H trace
    class I usage
    class J unknown
```

### 1. Check health and readiness

Use an authorized path and record the check time in UTC. These probes describe the service at the time of the check. They do not exercise the model provider or reserve quota.

| Result | Interpretation and next step |
| --- | --- |
| `GET /healthz` and `GET /readyz` both return 200 | The API responds and its admission handler is initialized. Continue tracing even if readiness is green. A pause or exhausted quota can still block a question. |
| Health 200, readiness 503 | Check startup, corpus and index compatibility, and admission configuration. Keep traffic restricted. |
| Authentication challenge or 401 | Verify the caller's access path. Backend health remains unknown. |
| No response | Check ingress, the serving revision, running state and replica startup. Avoid repeated probes during containment. |

### 2. Find the original request

For `POST /api/answer`, match the response header `X-Request-ID` to `request_id` in `api_request_completed`. Verify `release_id` and `corpus_version`. Read `status_code`, `error_code`, `admission` and `quota_reason` together.

Staging used live console streaming without historical application log storage. Check the relevant revision and replicas promptly. If the ID, completion event or admission result is missing, record the diagnosis as **unconfirmed**. Retry the lookup with the same ID. Never resubmit a visitor's question to recreate a trace.

### 3a. Admission did not succeed

| HTTP and admission | What to check |
| --- | --- |
| 413 or 422 · `not_attempted` | Check body size or the input contract. An empty object lacks the required question and language. |
| 429 · `denied` | For `minute_limit` or `daily_limit`, check the UTC window. For `monthly_allowance`, compare the next reservation plus committed usage with the configured limit. Never reset counters to clear a denial. |
| 503 · `not_attempted` | Check readiness and startup evidence at the time of the request. |
| 503 · `suspended` | Confirm who paused admission and why. Preserve the pause. |
| 503 · `unavailable` | Check storage connectivity, managed identity permissions and state integrity. Keep paid work blocked if the store cannot confirm a reservation. |

### 3b. Admission succeeded

Find matching `rag_stage_completed` events for the same request, release and corpus. Follow embedding → retrieval → reranking → generation → validation. Record the last observed stage, outcome and duration. An admitted request can have zero recorded stages. In that case the failure location remains unknown.

| Observation | Next action |
| --- | --- |
| 429 after admission | Investigate provider rate limiting. |
| 503 with `generation/error` | Inspect the generation input limit and error code. The stage can fail before the generation call. Earlier work may already have incurred a charge. |
| 502 with `generation/ok` then `validation/error` | Withhold the draft. Check the validation error and citation alignment. |
| 504 with `dependency_timeout` | Identify the dependency if the trace allows it. Check for uncertain usage before any retry. |

### 4. Check usage before retrying

Compare `reserved_micros`, `actual_micros` and `reconciliation` in the completion event. A missing amount is unknown. A retry creates a new request and can incur another charge.

- **`settled`** — The store confirmed settlement. Only unused allowance from the tracked month can be released.
- **`retained`** — The cost is uncertain. Keep the full reservation committed.
- **`failed`** — Verify the reservation and shared state even if a cost is present. Do not manually refund a reservation.
- **`not_attempted`** — Check admission and whether this environment uses reconciliation before interpreting the amounts.

## Respond to cost alerts

Staging and public use share a calendar-month budget. Track billed amounts and month-end forecasts separately. Include costs already incurred once in the forecast. Document the billing currency, conversion to EUR and contingency.

| Scope | Monthly target | Maximum |
| --- | ---: | ---: |
| Azure | EUR 20 | EUR 35 |
| Model provider | EUR 5 | EUR 5 |
| Combined | EUR 25 | EUR 40 |

- **EUR 16 Azure actual-cost alert** — Acknowledge the alert. Check scope, billing lag, HTTP requests, replica-minutes and provider usage. Refresh the forecast.
- **EUR 20 Azure actual-cost alert or any target overrun** — Review all three limits. Record the cause, remaining margin, owner and next check.
- **Any forecast above a maximum or billed amount at or above one** — [Contain the overrun](#contain-an-overrun) immediately, even without an alert. This rule takes priority over review.

For example, EUR 35.65 forecast for Azure and EUR 1.20 for the provider requires containment at EUR 36.85 combined. The Azure maximum applies independently. [Azure budget alerts](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets) do not stop consumption. Check notification routing and delivery separately from the application's provider allowance.

## Control paid admission

The [operator CLI](../../scripts/demo_admission.py) uses the operator's Azure CLI login and the same [state validation](../../backend/app/admission_store.py) as the service. Run the commands from the repository root with PowerShell 7, uv, the locked Python environment and an authorized Azure CLI session. The operator needs read access to inspect the row and update access to change it.

**Scope.** A change affects all callers sharing the selected table and partition. It does not cancel in-flight work, stop replicas or grant public access. The commands below contact Azure. The uv `--offline` flag applies only to dependency resolution.

### Inspect current state

Enter the account and table from the verified deployment. This block reads the row without writing it.

```powershell
$account = Read-Host 'DEMO_STORAGE_ACCOUNT'
$table = Read-Host 'DEMO_ADMISSION_TABLE'
$target = @('--account', $account, '--table', $table)
$state = $null
$raw = uv run --offline --frozen python -m scripts.demo_admission status @target
if ($LASTEXITCODE -ne 0) { throw 'Cannot verify the admission state.' }
$state = $raw | ConvertFrom-Json
$state | Format-List target, suspended, monthly_committed_micros, next_action
```

Compare the displayed account, table and `demo/state` with the incident target. The stored commitment is in micro-USD and can include unsettled reservations. The month rolls over on admission. Never treat this counter as the current Azure bill.

The confirmation binds the target, action and row version. It grants no permissions. Each write uses a conditional merge of `suspended` and reads the row back. On a stale confirmation, conflict, timeout or unexpected result, **stop and inspect again**. A write may have succeeded even if its acknowledgement was lost. Never retry automatically or overwrite counters.

### Suspend new paid work

If already paused, preserve the existing pause. Otherwise confirm the target and run this block once in the same session.

```powershell
& {
    if ($state.next_action -cne 'suspend' -or $state.suspended -ne $false) {
        throw 'Check the current pause and its owner.'
    }
    uv run --offline --frozen python -m scripts.demo_admission suspend @target --confirm $state.confirmation
    if ($LASTEXITCODE -ne 0) { throw 'Pause unconfirmed. Check status.' }
}
```

Expect `suspended=true`. Repeat [Inspect current state](#inspect-current-state) to confirm. During an authorized rehearsal, verify one valid synthetic question returns HTTP 503 with `admission=suspended`, no recorded reservation and no matching RAG stages. Compare independent provider call counts before and after. If that count is unavailable, mark it unverified. During a real overrun, proceed to shutdown without waiting for a test question.

## Contain an overrun

1. Restrict direct backend access, including alternate hostnames. Keep the [published preview](https://copilot.juanjoarranz.info/) available and switch off live launches. Verify that even an old bookmark cannot reach the live service. Hiding a link alone leaves the backend exposed.
2. [Suspend new paid work](#suspend-new-paid-work) on each affected store. If a pause cannot be confirmed, keep access blocked and continue shutdown.
3. Use the Azure Container Apps [Stop operation](https://learn.microsoft.com/en-us/rest/api/resource-manager/containerapps/container-apps/stop?view=rest-resource-manager-containerapps-2025-07-01) for each affected app, including staging when needed. Check that `properties.runningStatus` reaches `Stopped` and verify that replicas cease running. Escalate an unconfirmed stop. Preserve rollback artifacts, credentials and accounting records.
4. Inspect in-flight work, outstanding reservations and residual charges. Container Registry can continue billing while provisioned. Check storage, secret operations, monitoring and other resources as billing data arrives. Record when the stop was confirmed and when the spending trend was last checked.

## Recover and verify

1. Identify the incident owner and cause. Resolve the cost driver and reassess each limit before starting replicas. Keep Entra restrictions, any admission pause and the entry-page hold in place.
2. Restore an approved revision or copy its known-good template into a new revision. Recheck the [deployment and secret references](#identify-the-deployment-and-protect-credentials). Never restore the usage table to a historical balance. If the app was stopped, use the [Start operation](https://learn.microsoft.com/en-us/rest/api/resource-manager/containerapps/container-apps/start?view=rest-resource-manager-containerapps-2025-07-01) under the approved recovery plan. Confirm which revision receives traffic.
3. Verify anonymous UI and API requests return 401 in restricted staging. Check authenticated health and readiness for 200. An authorized authenticated `POST /api/answer` with `{}` should return 422, `invalid_request`, `admission=not_attempted` and no reservation. This verifies input rejection only.
4. Confirm that the incident is resolved, the budget allows paid work and the pause owner approves lifting it. Repeat [Inspect current state](#inspect-current-state). Check the target and reason for suspension again. If already enabled, skip the write.

### Resume with approval

```powershell
& {
    if ($state.next_action -cne 'resume' -or $state.suspended -ne $true) {
        throw 'Reassess the suspension before resuming.'
    }
    uv run --offline --frozen python -m scripts.demo_admission resume @target --confirm $state.confirmation
    if ($LASTEXITCODE -ne 0) { throw 'Resume unconfirmed. Check status.' }
}
```

Expect `suspended=false`. Inspect the state again, compare the commitment with intervening usage and record the recovery time. Quota limits still apply. Keep staging restricted. Resuming admission never authorizes a public launch.

For the planned Checkpoint 4 service, keep public traffic blocked until the operator verifies fresh monitoring data, remaining budget, routing controls and recovery approval. Restore live access last and check the preview fallback. Automated shutdown and public recovery still require a rehearsal.

## Incident record and evidence limits

Record the operator, UTC signal and action times, affected revision, decision, usage before and after, remaining risks and next action. Keep request IDs in restricted records. Exclude credentials, confirmations, questions, answers and raw logs from shared reports. See the [data flow](../security/data-flow.md) and [threat model](../security/threat-model.md).

On 2026-12-23 an operator rehearsed a simulated cost alert in restricted staging. The pause and resume were live. The times below include manual actions and are cumulative from the simulated signal.

| Milestone | Elapsed time | Evidence |
| --- | ---: | --- |
| Pause confirmed | 45.01 s | New admissions suspended. |
| Rejection verified | 239.43 s | HTTP 503 with `admission=suspended`, no recorded reservation amount and zero matching RAG stages. |
| Admission restored | 310.18 s | Suspension cleared. Committed usage was 18,691 micro-USD before and after. |

This single drill did not measure independent provider call counts, actual alert delivery latency, infrastructure shutdown time or residual billing. The [earlier rollback](../evaluation/checkpoint-2-restricted-staging.md#admission-and-recovery) restored configuration with the same image. Recovery to a different image remains unverified.


## Public static preview

The public EN/FR preview, saved examples, case study and recorded walkthrough are published independently of staging. The owner accepted the final private-window and network review on 27 December 2026. Public live questions remain on hold. Use [static preview operations](static-preview.md) for publication and recovery and the [Checkpoint 3 report](../evaluation/checkpoint-3-static-preview.md) for evidence and limitations.

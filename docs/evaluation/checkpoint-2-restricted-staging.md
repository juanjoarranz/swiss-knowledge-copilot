# Checkpoint 2 — Restricted staging

**Decision on 2026-12-16.** Keep staging behind Microsoft Entra authentication. Hold public interactive access. The measured workload with the full provider allowance fits the monthly budget at EUR 15.85. Sustained traffic could exceed the Azure allocation even if the provider admits no further questions.

## What was tested

The React UI and FastAPI service shared one HTTPS origin on Azure Container Apps Consumption in Switzerland North. Each replica had 2 vCPU and 4 GiB of memory, with a range of zero to two replicas. The app used a managed identity, a server-side secret reference and persistent admission state in Azure Table Storage.

| Application commit | Evidence |
| --- | --- |
| `11409a4` | Authenticated browser review, trace correlation and controlled failures on the first live staging build |
| `fd1769b` | Offline container smoke, persistent suspension, concurrent admission, replica replacement and rollback rehearsal |

The later candidate and its restricted and restored revisions used image digest `sha256:70b7c156a8d08851e016a74424fbe8e8e7b8b2c6b140504fe275611e5022f10a`. The rollback restored the known-good configuration using that same image. The later changes affected admission and tests. The full live quality review was not repeated after restoration.

The demo used frozen Corpus v2 (579 rows), Strategy A with reranking, `text-embedding-3-small` and `gpt-6-luna`. The following checks are a targeted development regression review. See the [Build 13 report](build-13-final-report.md) for the broader evaluation and its limitations.

| Check | Recorded result |
| --- | --- |
| Complete answers | `dev-001` (EN) supported both points with two quotes from one source. `dev-002` (FR) supported all three reviewed facts. |
| Partial answer | `dev-004` supported all three checks and explicitly left the CHF amount unanswered. |
| Abstention | `dev-005` (EN) and `seed-017` (FR) each passed 3/3 independent attempts. `dev-010` also abstained. |
| Trace | A successful browser request matched one completion event and five RAG stages. Browser time was 12.78 s. The reservation settled from 4,212 to 872 micro-USD. |
| Readiness | Authenticated health and readiness returned 200. One cold probe took 87.792 s and three warm probes took 14–48 ms. These timings measure probes, not answer latency. |
| Offline failures | An incompatible artifact kept health at 200 and returned 503 for readiness and answering with zero provider calls. A repeated question used a fresh embedding without a disk cache or usage ledger. |
| Isolated staging failures | Invalid citation returned 502, connection failure returned 503, timeout returned 504 and unavailable admission storage returned 503 with zero provider calls. |

## Admission and recovery

The app allows three admissions per UTC minute and 25 per UTC day across all visitors. Before provider work it reserves 4,212 micro-USD against a monthly allowance of 1,000,000 micro-USD. Known costs release the unused reservation. Uncertain costs retain it. See the [admission policy](../../backend/app/admission.py), [reservation calculation](../../backend/app/admission_budget.py) and [persistent store](../../backend/app/admission_store.py).

1. Suspension blocked the next question with HTTP 503 before any reservation or RAG work. Pause and resume preserved the committed balance of 11,744 micro-USD.
2. Two admissions after resuming added 1,743 micro-USD. Four concurrent attempts in one UTC minute then yielded three admissions and one HTTP 429 with `minute_limit` and zero RAG events. The admitted requests added 2,612 micro-USD.
3. Replacing the replica preserved the counters and ETag. A temporary revision with a zero monthly allowance denied a valid request with HTTP 429. Restoring the original allowance preserved 16,099 micro-USD committed and 983,901 remaining.
4. After restoration, anonymous UI and API access returned 401. Authenticated probes returned 200. An authenticated empty request returned 422 with matching header and body request IDs, no reservation and no RAG work. A local simulation checked restored admission without a paid post-rollback question.

## Monthly cost decision

One deployment shares a calendar-month ceiling of EUR 25 across staging and public use. Azure must stay within EUR 20 and the provider within EUR 5. The following 31-day estimates include the planning conversion of EUR 1 per USD and a 20% contingency applied once. The contingency covers uncertainty including possible taxes and exchange variation.

| Azure activity | Subscription grant | Provider basis | Azure EUR | Provider EUR | Total EUR | Limits exceeded |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Scaled to zero | None | Idle | 6.85 | 0.00 | 6.85 | None |
| Staging mean | None | Five questions/day | 14.65 | 0.19 | 14.84 | None |
| Staging mean | None | Full application allowance | 14.65 | 1.20 | 15.85 | None |
| Stress | Full | Full application allowance | 21.66 | 1.20 | 22.86 | Azure |
| Stress | None | Full application allowance | 28.14 | 1.20 | 29.34 | Azure and combined |

### Basis and limitations

- **Azure observations.** The December resource-group snapshot through December 16 at 08:20 UTC reported EUR 0.649796 before tax, including EUR 0.649184 for the registry. Missing cost rows remain uncertain. December 12–15 had 1,440 minute buckets per metric each day. The four days totaled 233 replica-minutes and 86 HTTP requests. The monthly projection uses 1,805.75 replica-minutes and 667 requests. Stress doubles the busiest day to 159 replica-minutes and 68 requests every day. Public traffic has yet to be measured.
- **Azure calculation.** The [regional retail rates](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices) used on December 16 were USD 0.000024 per active vCPU-second, USD 0.000003 per active GiB-second and USD 0.40 per million requests. All observed requests count toward the estimate. The [monthly subscription grant](https://learn.microsoft.com/en-us/azure/container-apps/billing) covers 180,000 vCPU-seconds, 360,000 GiB-seconds and two million requests when fully available. Budget without relying on it.
- **Residual costs.** The registry continues at the measured EUR 0.151863 per day while provisioned, including when the app stops. The forecast includes a EUR 1 monthly provision for storage, secrets, monitoring, notifications and transfer. Projecting the highest daily storage and vault charges together gives less than EUR 0.006 per month. The estimate assumes no paid log ingestion.
- **Provider observations.** December 11–16 dashboard totals showed 16 embeddings and 16 generation requests. Displayed spend was USD 0.00001 for embeddings and USD 0.00 for generation. Attribution to staging is inferred from the counts. The reason for the zero displayed generation spend remains unknown. The forecast uses the application ledger and [paid token rates](https://developers.openai.com/api/docs/pricing/). It assumes no separate token-counting charge.
- **Provider calculation.** Dividing 16,099 micro-USD by 16 assumed pairs and rounding up gives 1,007 micro-USD per question. At this cost, 775 admissions over 31 days require EUR 0.94 including contingency. If all reservations remain outstanding, 237 admissions leave 1,756 micro-USD, too little for another reservation. The full allowance provision of EUR 1.20 covers traffic through this ledger only.

## Before public access

The observed conservative case leaves EUR 9.15 overall, including EUR 5.35 of Azure headroom. Review actual costs at the EUR 16 Azure alert. Alerts at EUR 16 and EUR 20 were configured and a test email arrived. The notification test did not exercise a real threshold crossing.

HTTP traffic can keep replicas active after paid admissions stop. If the forecast exceeds the allocation or spending reaches the ceiling, suspend paid work, stop the relevant resources including staging when necessary, and check residual charges before reopening. The stress case is a scenario, not a reported overrun.

Checkpoint 3 must address public traffic and replica runtime, rehearse the operator response, update the forecast and complete the threat model, data flow, runbook and Case Study 1. Keep interactive access restricted until the release checks pass and the project owner records the final decision. A recorded walkthrough and case study remain the fallback.

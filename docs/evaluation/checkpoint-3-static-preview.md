# Checkpoint 3 — Public static preview

**Exercise 7 closed on 27 December 2026.** The owner accepted the English and French preview, recorded walkthrough and documentation. A signed-out review confirmed the visitor flow and no requests to staging during page load, reload and exploration. Public live questions remain on hold for Checkpoint 4.

## Published delivery

The [public preview](https://copilot.juanjoarranz.info/) runs on Azure Static Web Apps Free. Cloudflare provides DNS through a DNS-only CNAME. Azure provides HTTPS. The [French page](https://copilot.juanjoarranz.info/fr.html) and [walkthrough](https://copilot.juanjoarranz.info/#walkthrough) require no login or access request.

The preview includes five saved development examples, source passages, official source links, a case study and contact links. The source language and locators remain visible. The page distinguishes the frozen corpus fetched on 4 September 2026 from linked publications that may change. The owner accepted the five examples. Detailed publisher reuse notices were not recorded as a comprehensive independent legal review.

The walkthrough lasts 292.37 seconds. The web MP4 is 17,954,403 bytes, H.264/AAC at 1920×1080, with English captions and eight chapter controls. The French page identifies the English narration and captions. Video loading begins on interaction. The MP4 is excluded from Git and retained with the local release materials.

## Release identity

| Item | Recorded value |
| --- | --- |
| Static deployment | 20261227-195121 |
| Public hostname | copilot.juanjoarranz.info |
| Azure resource | swa-swiss-copilot-preview |
| Plan | Free |
| Region | West Europe |
| Files | 17 |
| Total deployed bytes | 22,842,171 |
| Deployment | Manual SWA CLI 2.1.0 |
| Current RAG staging revision | ca-swiss-copilot-staging--restore-fd1769b |

The deployment used the local working tree before the exercise closure commit. Its timestamp identifies a deployment bundle, not an application commit or RAG revision. The local bundle includes a per-file SHA-256 inventory. Azure's original hostname remains available.

The retained web MP4 has SHA-256 `58b74bd81945cb6777ed4a8357d8557a2de8cdc1fe360809075fa244a03cad9e`. Check this value before reconstructing the bundle from a fresh checkout.

## Verification

| Check | Evidence and scope |
| --- | --- |
| HTTPS | Domain Ready, validated certificate and HTTP-to-HTTPS redirect |
| Static content | 17 public URLs matched the release inventory, with four configured security headers |
| Responsive layout | Browser checks passed at 1440, 1024, 390 and 320 px |
| Examples | Five cases and eleven citation controls per language, including official source links |
| Case study | Three figures and four tables rendered in the browser check |
| Video | Chrome playback, chapter seeking, caption toggling and same-origin media requests passed in both languages |
| Transfer | MP4 returned 206 Partial Content with video/mp4, VTT returned 200 with text/vtt |
| Signed-out review | Owner confirmed correct behavior in a private window |
| Isolation | Automated browser flows allowed only same-origin resources, owner confirmed no staging requests in Network |
| Restricted staging | Anonymous GET / and POST /api/answer with an empty JSON body both returned 401 |

The staging checks on 27 December returned in approximately 42 ms and 76 ms. The owner had previously observed two 30-second timeouts. Those requests were inconclusive for authentication. Their cause was not established. A cold start remains plausible given minReplicas=0 and the earlier 87.792-second probe. The diagnostic checks did not change the service configuration.

The owner subsequently accepted the published video and final private-window review. Automated playback used muted media and does not assess subjective audio quality. Safari/iPhone native fullscreen captions were not independently tested.

## Recovery and remaining scope

The [static preview operations](../operations/static-preview.md) describe publication and restoration of a known bundle. Static rollback is documented but was not rehearsed for this release. Restricted application rollback evidence remains in [Checkpoint 2](checkpoint-2-restricted-staging.md).

The original video master, release inventories, deployment copies and detailed verification outputs remain local in the ignored exercise workspace. Preserve them to reproduce publication or recovery.

Exercise 7 completes static publication. It does not pass the seven live release checks. [The release decision](../operations/release-decision.md) retains HOLD until Checkpoint 4 assesses the actual live candidate and the owner approves opening questions.

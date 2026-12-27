# Static preview operations

The [public site](https://copilot.juanjoarranz.info/) serves English and French pages, saved answers, source links, the case study and the walkthrough. Azure Static Web Apps Free hosts the files. Cloudflare manages the DNS-only CNAME. See the [release evidence](../evaluation/checkpoint-3-static-preview.md) for the tested deployment.

## Source and retained media

Edit [preview/](../../preview/). Serve that directory locally with the README command. [The browser smoke](../../tests/check_static_preview.py) checks layout, examples and navigation with a Python installation containing Playwright and Chromium.

The video file preview/assets/video/swiss-knowledge-copilot-walkthrough.web.mp4 is intentionally ignored by Git. Retain the 17,954,403-byte web copy and its original master outside Git. A fresh checkout needs that web copy before publication. The VTT captions and poster are tracked with the site.

The tested bundle was 20261227-195121. Preserve its site directory and files.json SHA-256 inventory, plus verification results, in local release storage. The exercise workspace uses .scratch/flagship-v1-public-demo/swa-releases/. Git alone does not preserve the complete deployed bundle.

## Publication

The tested workflow uses [SWA CLI](https://learn.microsoft.com/en-us/azure/static-web-apps/static-web-apps-cli-deploy) 2.1.0 and the operator's existing Azure CLI login. The local exercise helper publish_preview.ps1 checks the Free SKU and expected Azure hostname, copies an explicit file list into a fresh bundle, records hashes and deploys it. It remains in the ignored workspace.

To publish without the helper, first assemble a reviewed bundle containing only the public files. Keep inventory and reports outside its site subdirectory. Verify that the MP4, captions and poster exist, check all hashes and confirm that the destination is swa-swiss-copilot-preview in rg-swiss-knowledge-copilot-preview.

Run the following from the bundle's parent directory containing site. Set $swa to the installed swa.cmd path. The same deployment command can restore a retained bundle.

```powershell
$rg = 'rg-swiss-knowledge-copilot-preview'
$app = 'swa-swiss-copilot-preview'
$target = az staticwebapp show -g $rg -n $app --query "{sku:sku.name,host:defaultHostname}" -o json | ConvertFrom-Json
if ($LASTEXITCODE -ne 0 -or $target.sku -ne 'Free' -or
    $target.host -ne 'yellow-flower-0910aff03.5.azurestaticapps.net') {
    throw 'Unexpected deployment target'
}
if (!(Test-Path -LiteralPath './site/staticwebapp.config.json')) {
    throw 'Run from the parent of the reviewed site bundle'
}
try {
    $env:SWA_CLI_TELEMETRY_OPTOUT = '1'
    $env:SWA_CLI_DEPLOYMENT_TOKEN = az staticwebapp secrets list -g $rg -n $app --query properties.apiKey -o tsv --only-show-errors
    if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($env:SWA_CLI_DEPLOYMENT_TOKEN)) {
        throw 'Deployment authorization unavailable'
    }
    & $swa deploy ./site --env production --swa-config-location ./site --no-use-keychain
    if ($LASTEXITCODE -ne 0) { throw 'Deployment failed' }
} finally {
    Remove-Item Env:SWA_CLI_DEPLOYMENT_TOKEN -ErrorAction SilentlyContinue
}
```

Keep the deployment token out of files, command arguments and logs. Execute from the parent of site because the deployment client rejects a working directory inside the uploaded folder.

After publication, verify the Azure hostname and custom hostname, TLS, inventory hashes and response headers. Test EN/FR navigation, saved citations, captions, chapters and playback. Check that media returns the correct MIME types and byte-range responses. Confirm that the page does not fetch the MP4 before interaction or contact staging. Record the bundle identifier and results.

## Recovery

Select the retained bundle whose contents have been verified, validate its inventory, and run the publication command from its parent. Restore the complete bundle, including its configuration and media. Recheck both hostnames and the visitor flow. No DNS change is required.

Bundle 20261227-195121 restores the site with video. Bundle 20261227-130504 predates the video and would remove that feature. Static recovery has not been rehearsed. This procedure does not restore application revisions or admission state.

## DNS, capacity and live access

Keep copilot pointing to yellow-flower-0910aff03.5.azurestaticapps.net in DNS-only mode. Azure manages the certificate. Changing proxy or routing behavior requires another domain and playback check.

[Free quotas](https://learn.microsoft.com/en-us/azure/static-web-apps/quotas) include 250 MB per environment and 100 GB monthly transfer. Video requests consume that allowance, including repeated views and chapter seeks. The tested bundle occupies about 23 MB. Free hosting does not provide unlimited video delivery.

Public live questions remain on hold. Use the [operator runbook](operator-runbook.md) for the restricted RAG service and the [release decision](release-decision.md) before opening live access.

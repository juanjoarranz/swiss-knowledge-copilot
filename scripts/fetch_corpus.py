#!/usr/bin/env python3
"""Fetch the bounded public corpus into data/raw/ (Milestone 1).

Each of the 15 corpus files (8 documents, several in EN and FR) is
described in DOCUMENTS below with its metadata and fetch strategy:

- mode "auto":   download from `download_url`, verify the magic signature
                 (%PDF- / <!doctype) so an HTML error page is never saved
                 as if it were the document, and write it to data/raw/ as
                 <doc_id>.<lang>.<format>.
- mode "manual": no fetchable URL exists (ADR-0007: the OECD website
                 builds the booklets client-side). The file was placed in
                 data/raw/ once by hand; this script only verifies it
                 against the pinned SHA-256 and fails loudly otherwise.

Run from the repository root:

    uv run python scripts/fetch_corpus.py

The run is all-or-nothing: any failure exits non-zero.
"""

import hashlib
import http.cookiejar
import sys
import time
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = REPO_ROOT / "data" / "raw"

USER_AGENT = "Mozilla/5.0 (swiss-knowledge-copilot corpus fetch)"
TIMEOUT_SECONDS = 300
RETRY_ATTEMPTS = 12
RETRY_WAIT_SECONDS = 30  # fallback wait when the server sends no Retry-After
MIN_BYTES = 5_000  # real documents are never smaller; catches empty shells

# One shared opener with a cookie jar: EUR-Lex needs session cookies from
# its first (202 "not ready") response to be replayed on later attempts.
OPENER = urllib.request.build_opener(
    urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())
)

FETCH_DATE = datetime.now(UTC).date().isoformat()

# The bounded public corpus (ADR-0001, ADR-0007). Canonical URL = the
# document's stable public page; download_url = what the script fetches.
DOCUMENTS = [
    {
        "doc_id": "fadp",
        "lang": "en",
        "format": "pdf",
        "title": "Federal Act on Data Protection (SR 235.1)",
        "publisher": "Swiss Confederation (fedlex)",
        "version": "in force 2023-09-01",
        "canonical_url": "https://www.fedlex.admin.ch/eli/cc/2022/491/en",
        "download_url": "https://www.fedlex.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/2022/491/20230901/en/pdf-a/fedlex-data-admin-ch-eli-cc-2022-491-20230901-en-pdf-a.pdf",
        "authority": "unofficial translation (fedlex)",
        "license": "Fedlex terms: free exploitation, cite source",
        "mode": "auto",
    },
    {
        "doc_id": "fadp",
        "lang": "fr",
        "format": "pdf",
        "title": "Loi fédérale sur la protection des données (RS 235.1)",
        "publisher": "Confédération suisse (fedlex)",
        "version": "en vigueur 2023-09-01",
        "canonical_url": "https://www.fedlex.admin.ch/eli/cc/2022/491/fr",
        "download_url": "https://www.fedlex.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/2022/491/20230901/fr/pdf-a/fedlex-data-admin-ch-eli-cc-2022-491-20230901-fr-pdf-a.pdf",
        "authority": "authentic text (fedlex)",
        "license": "Fedlex terms: free exploitation, cite source",
        "mode": "auto",
    },
    {
        "doc_id": "dpo",
        "lang": "en",
        "format": "pdf",
        "title": "Ordinance on Data Protection (SR 235.11)",
        "publisher": "Swiss Federal Council (fedlex)",
        "version": "in force 2023-09-01",
        "canonical_url": "https://www.fedlex.admin.ch/eli/cc/2022/568/en",
        "download_url": "https://www.fedlex.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/2022/568/20230901/en/pdf-a/fedlex-data-admin-ch-eli-cc-2022-568-20230901-en-pdf-a.pdf",
        "authority": "unofficial translation (fedlex)",
        "license": "Fedlex terms: free exploitation, cite source",
        "mode": "auto",
    },
    {
        "doc_id": "dpo",
        "lang": "fr",
        "format": "pdf",
        "title": "Ordonnance sur la protection des données (RS 235.11)",
        "publisher": "Conseil fédéral suisse (fedlex)",
        "version": "en vigueur 2023-09-01",
        "canonical_url": "https://www.fedlex.admin.ch/eli/cc/2022/568/fr",
        "download_url": "https://www.fedlex.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/2022/568/20230901/fr/pdf-a/fedlex-data-admin-ch-eli-cc-2022-568-20230901-fr-pdf-a.pdf",
        "authority": "authentic text (fedlex)",
        "license": "Fedlex terms: free exploitation, cite source",
        "mode": "auto",
    },
    {
        "doc_id": "ai-act",
        "lang": "en",
        "format": "pdf",
        "title": "Regulation (EU) 2024/1689 (Artificial Intelligence Act)",
        "publisher": "European Union (EUR-Lex)",
        "version": "in force 2024-08-01",
        "canonical_url": "https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng",
        "download_url": "https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX:32024R1689",
        "authority": "official",
        "license": "CC BY 4.0 (attribution)",
        "mode": "auto",
    },
    {
        "doc_id": "ai-act",
        "lang": "fr",
        "format": "pdf",
        "title": "Règlement (UE) 2024/1689 (règlement sur l'intelligence artificielle)",
        "publisher": "Union européenne (EUR-Lex)",
        "version": "en vigueur 2024-08-01",
        "canonical_url": "https://eur-lex.europa.eu/eli/reg/2024/1689/oj/fra",
        "download_url": "https://eur-lex.europa.eu/legal-content/FR/TXT/PDF/?uri=CELEX:32024R1689",
        "authority": "official",
        "license": "CC BY 4.0 (attribution)",
        "mode": "auto",
    },
    {
        "doc_id": "oecd-ai-principles",
        "lang": "en",
        "format": "pdf",
        "title": "Recommendation of the Council on Artificial Intelligence",
        "publisher": "OECD",
        "version": "OECD/LEGAL-0449, amended 2024-05-03",
        "canonical_url": "https://legalinstruments.oecd.org/en/instruments/OECD-LEGAL-0449",
        "download_url": "https://legalinstruments.oecd.org/en/instruments/OECD-LEGAL-0449",
        "authority": "official",
        "license": "OECD terms and conditions",
        "mode": "manual",  # ADR-0007: client-side booklet, no fetchable URL
        "pinned_sha256": "88227000e69be9aad5864155bd3e06ebead1e76c5b7cf662d63c1605408e5060",
    },
    {
        "doc_id": "oecd-ai-principles",
        "lang": "fr",
        "format": "pdf",
        "title": "Recommandation du Conseil sur l'intelligence artificielle",
        "publisher": "OCDE",
        "version": "OECD/LEGAL-0449, modifiée 2024-05-03",
        "canonical_url": "https://legalinstruments.oecd.org/fr/instruments/OECD-LEGAL-0449",
        "download_url": "https://legalinstruments.oecd.org/fr/instruments/OECD-LEGAL-0449",
        "authority": "official",
        "license": "OECD terms and conditions",
        "mode": "manual",  # ADR-0007: client-side booklet, no fetchable URL
        "pinned_sha256": "110dd38c89bddbf6db55628ce35962b65fb2085faaf48ee94f57378d93c2b10f",
    },
    {
        "doc_id": "finma-guidance-08-2024",
        "lang": "en",
        "format": "pdf",
        "title": "FINMA Guidance 08/2024: Governance and risk management when using AI",
        "publisher": "FINMA",
        "version": "published 2024-12-18",
        "canonical_url": "https://www.finma.ch/en/news/2024/12/20241218-mm-finma-am-08-24/",
        "download_url": "https://www.finma.ch/en/~/media/finma/dokumente/dokumentencenter/myfinma/4dokumentation/finma-aufsichtsmitteilungen/20241218-finma-aufsichtsmitteilung-08-2024.pdf?sc_lang=en&hash=AA85AC0A19240FFFA14E4692BF385651",
        "authority": "official (FINMA translation)",
        "license": "cite source",
        "mode": "auto",
    },
    {
        "doc_id": "finma-guidance-08-2024",
        "lang": "fr",
        "format": "pdf",
        "title": "FINMA Circulaire / Communication 08/2024: gouvernance et gestion des risques lors de l'utilisation de l'IA",
        "publisher": "FINMA",
        "version": "publiée le 2024-12-18",
        "canonical_url": "https://www.finma.ch/fr/news/2024/12/20241218-mm-finma-am-08-24/",  # verify in browser if ever in doubt
        "download_url": "https://www.finma.ch/fr/~/media/finma/dokumente/dokumentencenter/myfinma/4dokumentation/finma-aufsichtsmitteilungen/20241218-finma-aufsichtsmitteilung-08-2024.pdf?sc_lang=fr&hash=13E1E8A0EBF3AE250A1EB6E26BD3428D",
        "authority": "official",
        "license": "cite source",
        "mode": "auto",
    },
    {
        "doc_id": "bk-generative-ai-factsheet",
        "lang": "en",
        "format": "pdf",
        "title": "Factsheet on the use of generative AI tools in the Federal Administration",
        "publisher": "Federal Chancellery (BK)",
        "version": "v1.2, 2024-01-18",
        "canonical_url": "https://www.bk.admin.ch/en/use-of-ai-systems",
        "download_url": "https://www.bk.admin.ch/dam/en/sd-web/8Qmy4Jdh7Z6H/Factsheet%20on%20the%20use%20of%20generative%20AI%20tools%20in%20the%20Federal%20Administration.pdf",
        "authority": "courtesy translation",
        "license": "cite source",
        "mode": "auto",
    },
    {
        "doc_id": "bk-generative-ai-factsheet",
        "lang": "fr",
        "format": "pdf",
        "title": "Fiche technique sur l'utilisation d'outils d'IA générative au sein de l'administration fédérale",
        "publisher": "Chancellerie fédérale (BK)",
        "version": "v1.2, 2024-01-18",
        "canonical_url": "https://www.bk.admin.ch/fr/utilisation-de-systemes-ia",  # verify: language switcher on the EN page (step 0)
        "download_url": "https://www.bk.admin.ch/dam/fr/sd-web/8Qmy4Jdh7Z6H/Fiche%20technique%20sur%20l'utilisation%20d'outils%20d'IA%20generative%20au%20sein%20de%20l'administration%20federale.pdf",
        "authority": "official",
        "license": "cite source",
        "mode": "auto",
    },
    {
        "doc_id": "fdpic-ai-statement",
        "lang": "en",
        "format": "html",
        "title": "FDPIC statement: current data protection legislation is directly applicable to AI",
        "publisher": "FDPIC/EDÖB",
        "version": "statement of 2023-11-09",
        "canonical_url": "https://www.edoeb.admin.ch/en/09112023-current-data-protection-legislation-is-directly-applicable-to-ai",
        "download_url": "https://www.edoeb.admin.ch/en/09112023-current-data-protection-legislation-is-directly-applicable-to-ai",
        "authority": "unofficial page language",
        "license": "cite source",
        "mode": "auto",
    },
    {
        "doc_id": "fdpic-ai-statement",
        "lang": "fr",
        "format": "html",
        "title": "Déclaration du PFPDT: la loi actuelle sur la protection des données est directement applicable à l'IA",
        "publisher": "PFPDT/EDÖB",
        "version": "déclaration du 2023-11-09",
        "canonical_url": "https://www.edoeb.admin.ch/fr/09112023-la-loi-actuelle-sur-la-protection-des-donnees-est-directement-applicable-a-lia",
        "download_url": "https://www.edoeb.admin.ch/fr/09112023-la-loi-actuelle-sur-la-protection-des-donnees-est-directement-applicable-a-lia",
        "authority": "official",
        "license": "cite source",
        "mode": "auto",
    },
    {
        "doc_id": "geneva-ai-charter",
        "lang": "fr",
        "format": "pdf",
        "title": "Charte IA — Ville de Genève",
        "publisher": "Ville de Genève",
        "version": "2025",
        "canonical_url": "https://www.geneve.ch/sites/default/files/2025-04/charte-IA-ville-geneve.pdf",
        "download_url": "https://www.geneve.ch/sites/default/files/2025-04/charte-IA-ville-geneve.pdf",
        "authority": "official (FR only)",
        "license": "cite source",
        "mode": "auto",
    },
]


def sha256_hex(data: bytes) -> str:
    """Return the SHA-256 fingerprint of a byte string."""
    return hashlib.sha256(data).hexdigest()


def check_signature(data: bytes, fmt: str, url: str) -> None:
    """Fail loudly if the payload is not the format we expect.

    JS-heavy sites answer wrong URLs with their HTML application shell;
    without this guard we could silently index an empty page instead of
    the document itself (this exact trap was hit while resolving URLs).
    """
    head = data[:64].lower()
    if fmt == "pdf" and not head.startswith(b"%pdf-"):
        raise RuntimeError(f"expected PDF, got non-PDF payload from {url}")
    if fmt == "html" and b"<!doctype" not in head and not head.startswith(b"<html"):
        raise RuntimeError(f"expected HTML, got non-HTML payload from {url}")


def download(url: str, fmt: str) -> bytes:
    """Fetch a URL and return the raw body, retrying while not ready.

    EUR-Lex answers the first request with HTTP 202 ("Accepted": the PDF
    is being assembled) plus a session cookie; a later request that
    reuses that cookie finally receives the PDF. A plain urllib call is
    stateless, so we use the shared OPENER and treat 202 and
    wrong-format payloads as "not ready yet": wait and retry.
    """
    last_error: Exception | None = None
    for attempt in range(1, RETRY_ATTEMPTS + 1):
        try:
            request = urllib.request.Request(
                url,
                headers={
                    "User-Agent": USER_AGENT,
                    "Accept": "text/html,application/xhtml+xml,application/pdf,*/*;q=0.8",
                },
            )
            with OPENER.open(request, timeout=TIMEOUT_SECONDS) as response:
                if response.status == 202:
                    retry_after = response.headers.get("Retry-After")
                    try:
                        wait = int(retry_after) if retry_after else RETRY_WAIT_SECONDS
                    except ValueError:
                        wait = RETRY_WAIT_SECONDS
                    print(
                        f"         attempt {attempt}/{RETRY_ATTEMPTS}: HTTP 202 (not ready), waiting {wait}s",
                        flush=True,
                    )
                    last_error = RuntimeError(f"HTTP 202 from {url}")
                    time.sleep(wait)
                    continue
                if response.status != 200:
                    raise RuntimeError(f"HTTP {response.status} from {url}")
                data = response.read()
                check_signature(data, fmt, url)  # wrong format = wait page, retry
                return data
        except Exception as exc:  # noqa: BLE001 - retry boundary
            last_error = exc
            print(
                f"         attempt {attempt}/{RETRY_ATTEMPTS} failed: {exc}", flush=True
            )
            time.sleep(RETRY_WAIT_SECONDS)
    raise RuntimeError(
        f"download failed after {RETRY_ATTEMPTS} attempts: {url}"
    ) from last_error


def fetch_auto(entry: dict) -> dict:
    """Download one corpus file (unless already fetched) and verify it.

    data/raw/ is frozen after the first successful fetch: if the target
    file already exists it is reused, not re-downloaded. Some sources
    (FDPIC pages) are dynamic and yield different bytes on every fetch,
    which would make every rerun rewrite the manifest hashes. Freezing
    keeps the corpus, and therefore the manifest, stable.
    """
    target = RAW_DIR / f"{entry['doc_id']}.{entry['lang']}.{entry['format']}"
    if target.exists():
        data = target.read_bytes()
        check_signature(data, entry["format"], str(target))
        print("         cached, reusing existing file", flush=True)
    else:
        data = download(entry["download_url"], entry["format"])
        if len(data) < MIN_BYTES:
            raise RuntimeError(
                f"suspiciously small payload ({len(data)} bytes) from {entry['download_url']}"
            )
        target.write_bytes(data)
    return {
        **entry,
        "sha256": sha256_hex(data),
        "size": len(data),
        "fetch_date": FETCH_DATE,
    }


def verify_manual(entry: dict) -> dict:
    """Verify a hand-placed corpus file against its pinned SHA-256 (ADR-0007)."""
    target = RAW_DIR / f"{entry['doc_id']}.{entry['lang']}.{entry['format']}"
    if not target.exists():
        raise RuntimeError(
            f"manual artifact missing: {target}. Download it once from "
            f"{entry['canonical_url']} (see ADR-0007) and rerun."
        )
    data = target.read_bytes()
    actual = sha256_hex(data)
    if actual != entry["pinned_sha256"]:
        raise RuntimeError(
            f"hash mismatch for {target}: pinned {entry['pinned_sha256']}, "
            "found " + actual + ". If a new official version is intended, "
            "re-download it and update the pin deliberately."
        )
    return {**entry, "sha256": actual, "size": len(data), "fetch_date": FETCH_DATE}


def write_manifest(records: list[dict]) -> None:
    """Generate docs/corpus-manifest.md from the verified fetch records."""
    manifest_dir = REPO_ROOT / "docs"
    manifest_dir.mkdir(exist_ok=True)
    manifest_path = manifest_dir / "corpus-manifest.md"
    manual_heading = "## Manual inspection"
    manual_section = ""

    if manifest_path.exists():
        existing_manifest = manifest_path.read_text(encoding="utf-8")
        _, separator, suffix = existing_manifest.partition(manual_heading)

        if separator:
            manual_section = separator + suffix

    lines = [
        "# Corpus Manifest",
        "",
        "Registry of the bounded public corpus (ADR-0001). Generated by",
        "`scripts/fetch_corpus.py`; the raw files in `data/raw/` are",
        "git-ignored and reproducible from this manifest (with the manual",
        "exceptions documented per entry and in ADR-0007).",
        "",
        f"- Generated: {datetime.now(UTC).isoformat(timespec='seconds')}",
        f"- Files: {len(records)} (8 documents, EN/FR variants)",
        "- Integrity: SHA-256 per file; any byte change at the source or on",
        "  disk will produce a different hash and must be re-verified.",
        "- Stability: `data/raw/` is frozen after the first successful fetch.",
        "  Some sources (FDPIC pages) are dynamic and yield different bytes on",
        "  every fetch; the frozen copy is the one indexed by the baseline.",
        "",
        "| file | doc_id | lang | format | title | publisher | version | canonical_url | sha256 | size | fetch_date | authority | license | mode |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for record in records:
        name = f"{record['doc_id']}.{record['lang']}.{record['format']}"
        row = "|"
        for field in [
            name,
            record["doc_id"],
            record["lang"],
            record["format"],
            record["title"],
            record["publisher"],
            record["version"],
            record["canonical_url"],
            record["sha256"],
            f"{record['size']:,}",
            record["fetch_date"],
            record["authority"],
            record["license"],
            record["mode"],
        ]:
            row += f" {field} |"
        lines.append(row)

    if manual_section:
        lines.extend(["", manual_section.rstrip()])

    manifest_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Manifest written to {manifest_path}")


def main() -> int:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    records: list[dict] = []
    failures: list[str] = []
    for entry in DOCUMENTS:
        name = f"{entry['doc_id']}.{entry['lang']}.{entry['format']}"
        print(f"[{entry['mode']:>6}] {name} ...", flush=True)
        try:
            if entry["mode"] == "manual":
                record = verify_manual(entry)
            else:
                record = fetch_auto(entry)
        except Exception as exc:  # noqa: BLE001 - aggregate file failures
            failures.append(f"{name}: {exc}")
            print(f"         FAILED: {exc}")
            continue
        print(
            f"         ok (sha256={record['sha256'][:12]}..., {record['size']:,} bytes)"
        )
        records.append(record)

    if failures:
        print(
            f"\n{len(failures)}/{len(DOCUMENTS)} files FAILED - corpus is incomplete:"
        )
        for message in failures:
            print(f"  - {message}")
        return 1
    print(f"\nAll {len(records)} corpus files verified in {RAW_DIR}.")
    write_manifest(records)
    return 0


if __name__ == "__main__":
    sys.exit(main())

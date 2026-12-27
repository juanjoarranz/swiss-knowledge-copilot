"""Offline browser smoke test. Run with Python, Playwright and Chromium installed."""

import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

SITE = Path(__file__).resolve().parents[1] / "preview"
HEADERS = json.loads((SITE / "staticwebapp.config.json").read_bytes())["globalHeaders"]


class StaticFiles(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(SITE), **kwargs)

    def end_headers(self):
        for key, value in HEADERS.items():
            self.send_header(key, value)
        super().end_headers()

    def log_message(self, *args):
        pass


def check_layout(page):
    page.evaluate("document.fonts.ready")
    assert page.locator('a[href^="tel:"]').count() == 0
    assert page.locator('a[href^="mailto:"]').count() == 1
    assert (
        page.locator('a[href^="https://cv.juanjoarranz.info/"][href$=".pdf"]').count()
        == 1
    )
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), page.url
    assert page.evaluate("""Array.from(document.querySelectorAll('.kpi-value, .tab-top'))
        .every(el => el.scrollWidth <= el.clientWidth)""")
    assert page.locator("h1").count() == 1
    assert page.evaluate("""Array.from(document.querySelectorAll('a[href^="#"]'))
        .every(link => document.getElementById(link.hash.slice(1)))""")
    for image in page.locator("img").all():
        image.evaluate("img => { img.loading = 'eager'; return img.decode() }")


def check_explorer(page, language):
    assert page.locator("html").get_attribute("lang") == language
    tabs = page.get_by_role("tab")
    assert tabs.count() == 5
    first = "dev-001" if language == "en" else "dev-002"
    assert first in page.get_by_role("tabpanel").locator(".tab-id").inner_text()
    page.locator('.hero-actions a[href="#preview"]').click()
    assert page.url.endswith("#preview")
    tabs.first.press("End")
    assert tabs.last.get_attribute("aria-selected") == "true"
    tabs.last.press("ArrowRight")
    assert tabs.first.get_attribute("aria-selected") == "true"
    cases = set()
    citations = 0
    for tab in tabs.all():
        tab.click()
        panel = page.get_by_role("tabpanel")
        assert panel.get_attribute("id") == tab.get_attribute("aria-controls")
        assert panel.locator(".is-highlighted").count() == 0
        cases.add(tab.locator(".tab-id").inner_text())
        assert panel.evaluate("el => el.scrollWidth <= el.clientWidth"), (
            tab.inner_text()
        )
        for chip in panel.locator(".cite-chip").all():
            chip.click()
            card = panel.locator(".quote-card.is-highlighted")
            assert card.get_attribute("id") == chip.get_attribute("aria-controls")
            assert (
                card.locator(".quote-source")
                .inner_text()
                .startswith(f"[{chip.inner_text()}]")
            )
            assert card.locator("blockquote").inner_text().strip()
            citations += 1
    assert cases == {f"dev-{i:03}" for i in range(1, 6)}
    assert citations == 11


def check_browser(browser, origin, width, height):
    page = browser.new_page(
        viewport={"width": width, "height": height},
        reduced_motion="reduce",
        service_workers="block",
    )
    page.set_default_timeout(4000)
    issues = []

    def local_only(route):
        request = route.request
        path = urlsplit(request.url).path
        if (
            request.url.startswith(origin)
            and request.method == "GET"
            and request.resource_type
            in {
                "document",
                "script",
                "stylesheet",
                "font",
                "image",
                "media",
                "texttrack",
            }
            and (path == "/" or (SITE / path[1:]).is_file())
        ):
            route.continue_()
        else:
            issues.append(request.url)
            route.abort()

    page.route("**/*", local_only)
    page.on("pageerror", lambda error: issues.append(str(error)))
    page.on(
        "console", lambda msg: issues.append(msg.text) if msg.type == "error" else None
    )
    page.on("response", lambda r: issues.append(r.url) if r.status >= 400 else None)
    page.goto(origin, wait_until="networkidle")
    page.reload(wait_until="networkidle")
    for language in ("en", "fr"):
        if language == "fr":
            page.locator('.lang-switch [hreflang="fr"]').click()
        check_layout(page)
        check_explorer(page, language)
    page.locator('.hero-actions a[href="case-study.html"]').click()
    check_layout(page)
    assert page.locator("article img").count() == 3
    assert page.locator("article table").count() == 4
    page.locator(".brand-group").click()
    assert page.url == origin + "index.html"
    page.wait_for_load_state("networkidle")
    assert not issues, issues
    page.close()
    print(
        f"PASS | {width}px | EN + FR | 5 cases and 11 citations per language | Case Study | Local only"
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without Python optimization")
    assert "connect-src 'none'" in HEADERS["Content-Security-Policy"]
    with (
        ThreadingHTTPServer(("127.0.0.1", 0), StaticFiles) as server,
        sync_playwright() as pw,
    ):
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            browser = pw.chromium.launch()
            for size in ((1440, 900), (1024, 768), (390, 844), (320, 640)):
                check_browser(browser, f"http://127.0.0.1:{server.server_port}/", *size)
            browser.close()
        finally:
            server.shutdown()

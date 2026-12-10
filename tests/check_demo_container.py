"""Check the local demo image and its same-origin HTTP surface."""

import argparse
import json
import re
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def check_artifacts():
    from backend.app.main import ROOT, demo_corpus_root
    from knowledge_copilot.generation.rerank_backend import load_rerank_operation
    from knowledge_copilot.generation.resources import load_answer_resources

    resources = load_answer_resources(demo_corpus_root(), "a", corpus_version="v2")
    row_count = len(resources["rows"])
    assert row_count == 579, row_count
    assert resources["vector_index"].ntotal == row_count
    fingerprint = resources["input_manifest"]["input_fingerprint"]

    config = json.loads((ROOT / "configs/reranker.v1.json").read_text(encoding="utf-8"))
    assert callable(load_rerank_operation(config))

    print(f"Corpus v2 / Strategy A: {row_count} rows, FAISS and BM25 loaded")
    print(f"Vector input fingerprint: {fingerprint}")
    print(f"Reranker loaded: {config['model_id']} @ {config['revision']}")


def check_http(origin):
    origin = origin.rstrip("/")
    with urlopen(f"{origin}/", timeout=10) as response:
        assert response.status == 200
        assert response.headers.get_content_type() == "text/html"
        page = response.read().decode("utf-8")

    assert "Swiss Knowledge Copilot" in page
    assets = re.findall(r'(?:src|href)="(/assets/[^"]+\.(?:js|css))"', page)
    assert any(path.endswith(".js") for path in assets), "Vite bundle not referenced"
    for path in assets:
        with urlopen(f"{origin}{path}", timeout=10) as response:
            assert response.status == 200
            assert response.headers.get_content_type() != "text/html", path
            assert response.read(1), path

    request = Request(
        f"{origin}/api/answer",
        data=b'{"question":"   ","language":"en"}',
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=10) as response:
            raise AssertionError(f"Invalid question returned HTTP {response.status}")
    except HTTPError as error:
        with error:
            assert error.code == 422, error.code
            payload = json.load(error)

    assert set(payload) == {"error"}
    assert set(payload["error"]) == {"code", "request_id"}
    assert payload["error"]["code"] == "invalid_request"
    assert payload["error"]["request_id"].strip()

    print("Same-origin HTTP: React page, compiled assets, and API validation passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--origin", help="Check the running HTTP service at this origin"
    )
    args = parser.parse_args()
    if args.origin:
        check_http(args.origin)
    else:
        check_artifacts()


if __name__ == "__main__":
    main()

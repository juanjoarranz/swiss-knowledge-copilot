"""Exercise the packaged API and the real RAG core without a provider connection."""

import argparse
import json
import os
import re
import socket
import threading
import time
from contextlib import contextmanager, nullcontext
from dataclasses import dataclass
from datetime import UTC, datetime
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock, patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import uvicorn
from azure.core.exceptions import ServiceRequestError
from fastapi.testclient import TestClient

from backend.app import main
from backend.app.admission_store import TableAdmissionStore
from knowledge_copilot.generation import runtime
from knowledge_copilot.generation.provider import MODEL
from knowledge_copilot.generation.resources import load_answer_resources
from knowledge_copilot.retrieval.api_usage import EMBEDDING_MODEL

INVALID_QUOTE = "This deliberately invalid smoke-test quotation is absent."
PRIVATE_URL = "synthetic-private-url-4-4"
PRIVATE_SECRET = "synthetic-private-secret-4-4"
PRIVATE_EXCEPTION = "synthetic-private-exception-4-4"


@dataclass(frozen=True)
class Case:
    name: str
    question: str
    language: str
    status: str
    locator: str
    claims: tuple[tuple[str, str], ...] = ()
    unsupported: tuple[str, ...] = ()


CASES = (
    Case(
        "dev-001 / complete EN",
        "Under Article 15(4) of the Data Protection Ordinance, what must a "
        "controller document about a data security breach, and for how long?",
        "en",
        "complete",
        "dpo#art-15",
        (
            (
                "Document the circumstances, effects and measures taken.",
                "of the circumstances of the incidents, their effects and the measures taken.",
            ),
            (
                "Retain the documentation for at least two years from the paragraph 1 report.",
                (
                    "shall be retained from the time of the report under paragraph 1 "
                    "for a minimum of two years."
                ),
            ),
        ),
    ),
    Case(
        "dev-002 / complete FR",
        "Selon la section 5 de la charte IA de Genève, qui supervise son "
        "application, quelle évaluation est prévue et quel registre est public ?",
        "fr",
        "complete",
        "geneva-ai-charter#gouvernance-supervision-5",
        (
            (
                "Le Comité de suivi de l’IA supervise l’application des principes.",
                (
                    "Un Comité de suivi de l’IA est institué afin de superviser "
                    "l’application des principes"
                ),
            ),
            (
                "Un bilan annuel des usages est prévu.",
                "effectuer un bilan annuel des usages de l’IA",
            ),
            (
                "Un registre public recense les systèmes IA utilisés par la Ville.",
                "un registre public des systèmes IA utilisés par la Ville",
            ),
        ),
    ),
    Case(
        "dev-004 / partial",
        "What checks does the federal generative AI factsheet recommend before "
        "using results, and what is the exact departmental training budget in CHF?",
        "en",
        "partial",
        "bk-generative-ai-factsheet#using-results",
        (
            (
                "Check results for accuracy and completeness and compare them with other sources.",
                "eye for accuracy and completeness and compare them with other sources.",
            ),
        ),
        ("Exact departmental training budget in CHF",),
    ),
    Case(
        "dev-010 / abstention",
        "How do I replace a bicycle inner tube?",
        "en",
        "abstention",
        "dpo#art-15",
    ),
    Case(
        "invalid citation / controlled error",
        "For breach documentation, what retention period does Article 15(4) "
        "of the Data Protection Ordinance specify?",
        "en",
        "invalid",
        "dpo#art-15",
    ),
)


def literal_quote(text, excerpt):
    pattern = r"\s+".join(re.escape(word) for word in excerpt.split())
    match = re.search(pattern, text)
    assert match is not None, f"Fixture excerpt was not found: {excerpt!r}"
    return match.group()


class ProviderFixture:
    def __init__(self, resources):
        self.resources = resources
        self.by_question = {case.question: case for case in CASES}
        self.embedding_calls = []
        self.token_count_calls = 0
        self.full_input_tokens = 1_000
        self.generated = {}

    def embed(self, *, model, input, dimensions, encoding_format):
        assert model == EMBEDDING_MODEL
        assert dimensions == self.resources["embedding_dimensions"]
        assert encoding_format == "float"
        (question,) = input
        case = self.by_question[question]
        row = next(
            row
            for row in self.resources["rows"]
            if row["locator"] == case.locator and row["language"] == case.language
        )
        vector = self.resources["vector_index"].reconstruct(row["row"]).tolist()
        self.embedding_calls.append(question)
        return SimpleNamespace(
            model=model,
            usage=SimpleNamespace(prompt_tokens=32, total_tokens=32),
            data=[SimpleNamespace(index=0, embedding=vector)],
        )

    def count_tokens(self, **kwargs):
        self.token_count_calls += 1
        tokens = 100 if isinstance(kwargs["input"], str) else self.full_input_tokens
        return SimpleNamespace(object="response.input_tokens", input_tokens=tokens)

    def generate(self, **kwargs):
        assert kwargs["prompt_cache_options"] == {"mode": "explicit"}
        assert kwargs["store"] is False
        request = json.loads(kwargs["input"][1]["content"])
        case = self.by_question[request["question"]]
        assert request["answer_language"] == case.language
        assert case.question not in self.generated

        passages = request["passages"]
        answer = {
            "status": "complete" if case.status == "invalid" else case.status,
            "language": case.language,
            "claims": [],
            "unsupported_parts": list(case.unsupported),
            "caveats": [],
            "abstention_reason": None,
            "needs_legal_disclaimer": False,
        }
        cited = None
        if case.status == "abstention":
            answer["abstention_reason"] = "The passages mention a separate assessment."
            answer["caveats"] = ["The assessment applies to a different activity."]
        else:
            matching = [
                passage
                for passage in passages
                if passage["locator"] == case.locator
                and passage["language"] == case.language
            ]
            received = [(p["locator"], p["language"]) for p in passages]
            assert matching, f"{case.name}: expected cited passage; received {received}"
            cited = matching[0]
            claims = (
                (
                    (
                        "The fixture intentionally supplies invalid evidence.",
                        INVALID_QUOTE,
                    ),
                )
                if case.status == "invalid"
                else case.claims
            )
            answer["claims"] = [
                {
                    "text": claim,
                    "evidence": [
                        {
                            "citation_id": cited["citation_id"],
                            "quote": (
                                excerpt
                                if case.status == "invalid"
                                else literal_quote(cited["text"], excerpt)
                            ),
                        }
                    ],
                }
                for claim, excerpt in claims
            ]
        self.generated[case.question] = (answer, cited)

        return SimpleNamespace(
            id=f"offline-response-{len(self.generated)}",
            _request_id=f"offline-request-{len(self.generated)}",
            model=MODEL,
            status="completed",
            output=[
                SimpleNamespace(
                    type="message",
                    role="assistant",
                    status="completed",
                    content=[
                        SimpleNamespace(type="output_text", text=json.dumps(answer))
                    ],
                )
            ],
            usage=SimpleNamespace(
                input_tokens=1_000,
                output_tokens=100,
                input_tokens_details=SimpleNamespace(
                    cached_tokens=0,
                    cache_write_tokens=0,
                ),
            ),
        )

    def client_factory(self, _env_path):
        return nullcontext(
            SimpleNamespace(
                max_retries=0,
                embeddings=SimpleNamespace(create=self.embed),
                responses=SimpleNamespace(
                    input_tokens=SimpleNamespace(count=self.count_tokens),
                    create=self.generate,
                ),
            )
        )


def post_case(origin, case):
    data = {"question": case.question, "language": case.language}
    request = Request(
        f"{origin}/api/answer?privacy_probe={PRIVATE_URL}",
        data=json.dumps(data).encode(),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {PRIVATE_SECRET}",
        },
        method="POST",
    )
    return request_json(request, timeout=180)


def request_json(request, *, timeout):
    try:
        with urlopen(request, timeout=timeout) as response:
            return (
                response.status,
                json.load(response),
                response.headers["X-Request-ID"],
            )
    except HTTPError as error:
        with error:
            return error.code, json.load(error), error.headers["X-Request-ID"]


def check_result(case, status, payload, fixture):
    label = case.name
    if case.status == "invalid":
        assert status == 502, (label, status, payload)
        assert set(payload) == {"error"}, label
        assert set(payload["error"]) == {"code", "request_id"}, label
        assert payload["error"]["code"] == "invalid_upstream_answer", label
        assert payload["error"]["request_id"].strip(), label
    else:
        assert status == 200, (label, status, payload)
        assert payload["status"] == case.status, label
        assert payload["language"] == case.language, label
        if case.status == "abstention":
            assert "claims" not in payload, label
            assert payload["abstention_reason"] == (
                "The retrieved evidence is insufficient."
            ), label
            assert payload["caveats"] == [], label
        else:
            answer, passage = fixture
            if case.status == "partial":
                assert payload["unsupported_parts"] == list(case.unsupported), label
            for actual, expected in zip(
                payload["claims"], answer["claims"], strict=True
            ):
                assert actual["text"] == expected["text"], label
                (citation,) = actual["citations"]
                (evidence,) = expected["evidence"]
                assert citation["quote"] == evidence["quote"], label
                for key in (
                    "citation_id",
                    "title",
                    "publisher",
                    "canonical_url",
                    "locator",
                    "language",
                    "authority",
                    "source_version",
                    "source_date_kind",
                    "source_date_value",
                    "source_date_precision",
                    "pdf_page_start",
                    "pdf_page_end",
                ):
                    assert citation[key] == passage[key], (label, key)

    print(f"PASS {label}: HTTP {status}")


@contextmanager
def running_server():
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
        app = main.create_app(admit_request=lambda _request_id: None)
        server = uvicorn.Server(
            uvicorn.Config(app, log_level="info", access_log=False, use_colors=False)
        )
        thread = threading.Thread(
            target=server.run, kwargs={"sockets": [listener]}, daemon=True
        )
        thread.start()
        try:
            deadline = time.monotonic() + 60
            while (
                not server.started and thread.is_alive() and time.monotonic() < deadline
            ):
                time.sleep(0.05)
            assert server.started, "Uvicorn did not start"
            yield f"http://127.0.0.1:{port}"
        finally:
            server.should_exit = True
            thread.join(timeout=10)


def check_probes(origin, *, ready):
    expected_readiness = (200, "ready") if ready else (503, "not_ready")
    for route, expected in (("/healthz", (200, "ok")), ("/readyz", expected_readiness)):
        status, payload, _ = request_json(f"{origin}{route}", timeout=10)
        expected_status, expected_state = expected
        assert (status, payload) == (expected_status, {"status": expected_state}), route


def run_smoke():
    corpus_root = main.demo_corpus_root()
    resources = load_answer_resources(corpus_root, "a", corpus_version="v2")
    assert len(resources["rows"]) == resources["vector_index"].ntotal == 579
    fingerprint = resources["input_manifest"]["input_fingerprint"]
    assert (
        fingerprint
        == "ade0903da28b00ef3f576149d2d77cc7ebf52b3cdb28ec4243960d72d4edb8cd"
    )
    print(f"PASS frozen Corpus v2: 579 rows, input_fingerprint={fingerprint}")
    fixture = ProviderFixture(resources)
    real_rerank_factory = main.load_rerank_operation
    rerank_runs = []

    def observe_rerank(config, *, local_files_only=False):
        operation = real_rerank_factory(config, local_files_only=local_files_only)

        def rerank(question, rows, hits):
            rerank_runs.append(question)
            return operation(question, rows, hits)

        return rerank

    with (
        patch.object(main, "create_embedding_client", fixture.client_factory),
        patch.object(main, "load_rerank_operation", observe_rerank),
        patch.object(
            runtime,
            "load_answer_resources",
            Mock(wraps=runtime.load_answer_resources),
        ) as loads,
        patch.object(
            runtime,
            "retrieve_answer_candidates",
            Mock(wraps=runtime.retrieve_answer_candidates),
        ) as retrievals,
        running_server() as origin,
    ):
        check_probes(origin, ready=True)
        assert not fixture.embedding_calls
        assert fixture.token_count_calls == 0
        assert not fixture.generated
        print("PASS health and readiness: HTTP 200 with zero provider calls")

        for case in CASES:
            status, payload, request_id = post_case(origin, case)
            assert case.question in fixture.generated, (case.name, status, payload)
            check_result(case, status, payload, fixture.generated[case.question])
            assert request_id
            print(f"TRACE {case.name}: request_id={request_id}")

        questions = [case.question for case in CASES]
        assert fixture.embedding_calls == questions
        assert fixture.token_count_calls > len(CASES)
        assert rerank_runs == questions
        assert len(loads.call_args_list) == len(CASES)
        assert len(retrievals.call_args_list) == len(CASES)
        for load, retrieval in zip(
            loads.call_args_list, retrievals.call_args_list, strict=True
        ):
            assert load.args[0] == corpus_root
            assert load.args[1] == "a"
            assert load.kwargs["corpus_version"] == "v2"
            assert retrieval.kwargs["retrieval_path"] == "reranked"
            assert retrieval.kwargs.get("source_language") is None

        fixture.full_input_tokens = 16_001
        with patch.object(fixture, "generate", wraps=fixture.generate) as generate:
            status, payload, request_id = post_case(origin, CASES[0])
            assert status == 503, (status, payload)
            assert set(payload) == {"error"}
            assert set(payload["error"]) == {"code", "request_id"}
            assert payload["error"]["code"] == "service_unavailable"
            assert request_id and payload["error"]["request_id"] == request_id
            generate.assert_not_called()
        print("PASS generation input limit: HTTP 503 with zero generation calls")
        assert fixture.embedding_calls == [*questions, CASES[0].question]
        assert not (main.ROOT / "data/derived/embedding-cache.v1").exists()
        assert not (main.ROOT / "data/eval/results/api-usage.v1.jsonl").exists()
        print(
            "PASS repeated question: fresh embedding with no disk cache or usage ledger"
        )

        with patch.object(
            runtime, "answer_question", side_effect=LookupError(PRIVATE_EXCEPTION)
        ):
            status, payload, request_id = post_case(origin, CASES[0])
        assert status == 503
        assert payload == {
            "error": {"code": "service_unavailable", "request_id": request_id}
        }
        assert request_id
        print(f"PASS unexpected exception: HTTP 503, request_id={request_id}")

    print(f"{len(CASES)} cases passed through HTTP and Corpus v2 / A/Reranked offline")


def run_unready_smoke():
    with (
        patch.object(
            main, "load_answer_resources", wraps=main.load_answer_resources
        ) as load_resources,
        patch.object(main, "create_embedding_client") as provider_client,
        patch.object(runtime, "answer_question") as answer,
        running_server() as origin,
    ):
        check_probes(origin, ready=False)
        status, payload, request_id = post_case(origin, CASES[0])
        assert status == 503, (status, payload)
        assert set(payload) == {"error"}
        assert set(payload["error"]) == {"code", "request_id"}
        assert payload["error"]["code"] == "service_unavailable"
        assert request_id and payload["error"]["request_id"] == request_id
        load_resources.assert_called_once_with(
            main.demo_corpus_root(), "a", corpus_version="v2"
        )
        answer.assert_not_called()
        provider_client.assert_not_called()

    print(
        "PASS incompatible artifact: health 200, readiness and answer 503, zero provider calls"
    )


def run_fail_closed():
    """Exercise isolated faults against the packaged API without live services."""
    if not __debug__:
        raise RuntimeError("Run without optimization")
    print("Revision", os.getenv("CONTAINER_APP_REVISION", "local"))
    case = next(c for c in CASES if c.status == "invalid")
    fixture = ProviderFixture(
        load_answer_resources(main.demo_corpus_root(), "a", corpus_version="v2")
    )
    table = Mock()
    table.get_entity.side_effect = ServiceRequestError(PRIVATE_EXCEPTION)
    store = TableAdmissionStore(
        table, partition_key="demo", clock=lambda: datetime.now(UTC)
    )

    def reserve(request_id):
        store.reserve(request_id, reservation_micros=4212, monthly_limit_micros=1000000)

    def probe(admit, status, code, admission):
        app = main.create_app(check_readiness=lambda: None, admit_request=admit)
        with (
            TestCase().assertLogs(main.logger, level="INFO") as logs,
            TestClient(app) as client,
        ):
            response = client.post(
                "/api/answer",
                json={"question": case.question, "language": case.language},
            )
        rid = response.headers["X-Request-ID"]
        assert rid and response.status_code == status, response.status_code
        assert response.json() == {"error": {"request_id": rid, "code": code}}
        messages = [record.getMessage() for record in logs.records]
        for marker in (case.question, INVALID_QUOTE, PRIVATE_EXCEPTION, "Traceback"):
            assert marker not in str(messages)
        events = [json.loads(m) for m in messages if m.startswith("{")]
        assert all(event["request_id"] == rid for event in events)
        final = events.pop()
        assert final["event"] == "api_request_completed"
        assert final["admission"] == admission and final["answer_status"] is None
        assert final["status_code"] == status and final["error_code"] == code
        return rid, [(e["stage"], e["outcome"]) for e in events], messages

    with patch.object(
        main, "create_embedding_client", side_effect=fixture.client_factory
    ) as factory:
        rid, stages, messages = probe(
            lambda _: None, 502, "invalid_upstream_answer", "admitted"
        )
        draft, passage = fixture.generated[case.question]
        assert INVALID_QUOTE not in passage["text"]
        assert draft["claims"][0]["text"] not in str(messages)
        assert stages[-2:] == [("generation", "ok"), ("validation", "error")]
        assert any("QuoteAlignmentError" in m for m in messages)
        print(f"PASS invalid citation HTTP 502 validation=error request_id={rid}")

        factory.reset_mock()
        with patch.object(runtime, "answer_question") as core:
            denied, stages, _ = probe(
                reserve, 503, "service_unavailable", "unavailable"
            )
        assert denied != rid and not stages
        table.get_entity.assert_called_once_with(partition_key="demo", row_key="state")
        table.submit_transaction.assert_not_called()
        core.assert_not_called()
        factory.assert_not_called()
        print(
            f"PASS admission unavailable HTTP 503 zero provider calls request_id={denied}"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument(
        "--fail-closed", action="store_true", help="Check isolated faults"
    )
    modes.add_argument(
        "--expect-unready", action="store_true", help="Expect an incompatible artifact"
    )
    args = parser.parse_args()
    if args.fail_closed:
        run_fail_closed()
    elif args.expect_unready:
        run_unready_smoke()
    else:
        run_smoke()

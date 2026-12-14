"""Run in a separate staging process with no external provider or table calls."""

import json
import os
from unittest import TestCase
from unittest.mock import patch

import httpx2
from fastapi.testclient import TestClient
from openai import OpenAI

from backend.app import main


class ProviderFailures(TestCase):
    def check_fault(self, fault, status, code):
        paths = []

        def fail(request):
            paths.append(request.url.path)
            raise fault("private-fault-marker", request=request)

        def client_factory(_path):
            return OpenAI(
                api_key="synthetic-key",
                base_url="https://provider.invalid/v1",
                max_retries=0,
                http_client=httpx2.Client(transport=httpx2.MockTransport(fail)),
            )

        app = main.create_app(
            check_readiness=lambda: None,
            admit_request=lambda _request_id: None,
        )
        question = "Synthetic provider failure probe"
        with (
            patch.object(main, "create_embedding_client", client_factory),
            patch.object(main, "load_rerank_operation"),
            patch.object(
                main.runtime,
                "load_answer_resources",
                return_value={"embedding_dimensions": 1536},
            ),
            self.assertLogs(main.logger, level="INFO") as logs,
            TestClient(app) as client,
        ):
            response = client.post(
                "/api/answer", json={"language": "en", "question": question}
            )

        self.assertEqual(paths, ["/v1/embeddings"])
        self.assertEqual(response.status_code, status)
        rid = response.headers["X-Request-ID"]
        self.assertTrue(rid)
        self.assertEqual(response.json(), {"error": {"code": code, "request_id": rid}})
        for marker in (question, "private-fault-marker", "synthetic-key", "Traceback"):
            self.assertNotIn(marker, response.text + str(logs.output))
        events = [
            json.loads(record.getMessage())
            for record in logs.records
            if record.getMessage().startswith("{")
        ]
        self.assertEqual(
            [e["event"] for e in events],
            ["rag_stage_completed", "api_request_completed"],
        )
        stage, final = events
        self.assertEqual((stage["stage"], stage["outcome"]), ("embedding", "error"))
        self.assertEqual([e["request_id"] for e in events], [rid, rid])
        self.assertEqual(final["status_code"], status)
        self.assertEqual(final["error_code"], code)
        self.assertIsNone(final["answer_status"])
        print(f"PASS {fault.__name__} HTTP {status} {code} request_id={rid}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without optimization")
    print("Revision", os.getenv("CONTAINER_APP_REVISION", "local"))
    suite = ProviderFailures()
    suite.check_fault(httpx2.ConnectError, 503, "service_unavailable")
    suite.check_fault(httpx2.ReadTimeout, 504, "dependency_timeout")

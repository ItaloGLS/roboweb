import asyncio
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

import app


class FakeRobo:
    def __init__(self, results=None, warning=None):
        self.results = results or []
        self.last_warning = warning

    async def run(self, tema, apenas_abertos):
        return self.results


class AppRoutesTest(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app.app)

    def test_home_page_renders(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn("ROBOVARRE", response.text)

    def test_search_renders_results_from_request_scope_instance(self):
        fake_robo = FakeRobo(
            results=[
                {
                    "title": "Evento Teste",
                    "link": "https://example.com",
                    "source": "Teste",
                    "esta_aberto": True,
                    "status_detalhado": "Aberto",
                    "description": "Descricao",
                }
            ]
        )

        with patch("app.get_robo", return_value=fake_robo):
            response = self.client.post("/search", data={"query": "ia", "only_open": "True"})

        self.assertEqual(response.status_code, 200)
        self.assertIn("Evento Teste", response.text)

    def test_search_timeout_returns_warning(self):
        fake_robo = FakeRobo()

        async def fake_wait_for(awaitable, timeout):
            awaitable.close()
            raise asyncio.TimeoutError

        with patch("app.get_robo", return_value=fake_robo), patch("app.asyncio.wait_for", fake_wait_for):
            response = self.client.post("/search", data={"query": "ia", "only_open": "True"})

        self.assertEqual(response.status_code, 200)
        self.assertIn("A busca excedeu o tempo limite", response.text)


if __name__ == "__main__":
    unittest.main()

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Never let these tests reach a configured database.
os.environ["DATABASE_URL"] = "postgresql+asyncpg://test:test@127.0.0.1:1/test"

from fastapi.testclient import TestClient

from app.main import app


class TestAppRoutes(unittest.TestCase):
    """Runs against the real FastAPI app. Startup is skipped, so no database is needed."""

    def setUp(self):
        self.client = TestClient(app, raise_server_exceptions=False)

    def test_health_responds(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_database_wipe_route_does_not_exist(self):
        response = self.client.post("/api/admin/clear-db")
        self.assertEqual(response.status_code, 404)

    def test_no_admin_routes_are_published(self):
        paths = self.client.get("/openapi.json").json()["paths"]
        self.assertIn("/api/campaigns", paths)
        self.assertEqual([p for p in paths if "admin" in p or "clear" in p], [])


if __name__ == "__main__":
    unittest.main()

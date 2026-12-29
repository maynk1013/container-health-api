import json
import threading
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer

from app import Handler, SERVICE_NAME, VERSION


class HealthApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def request(self, method, path):
        connection = HTTPConnection(*self.server.server_address, timeout=2)
        try:
            connection.request(method, path)
            response = connection.getresponse()
            return response.status, dict(response.getheaders()), response.read()
        finally:
            connection.close()

    def test_health(self):
        code, headers, body = self.request("GET", "/health")
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(body), {"status": "healthy"})
        self.assertTrue(headers["Content-Type"].startswith("application/json"))
        self.assertEqual(headers["Cache-Control"], "no-store")

    def test_readiness(self):
        code, _, body = self.request("GET", "/ready")
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(body), {"status": "ready"})

    def test_status(self):
        code, _, body = self.request("GET", "/status")
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(body), {
            "service": SERVICE_NAME, "version": VERSION, "status": "running"
        })

    def test_home(self):
        code, _, body = self.request("GET", "/")
        self.assertEqual(code, 200)
        self.assertIn("/health", json.loads(body)["endpoints"])

    def test_query_parameters_do_not_break_health_check(self):
        code, _, body = self.request("GET", "/health?source=monitor")
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(body)["status"], "healthy")

    def test_missing_path(self):
        code, _, body = self.request("GET", "/unknown")
        self.assertEqual(code, 404)
        self.assertEqual(json.loads(body)["error"], "not found")

    def test_head_returns_no_body(self):
        code, headers, body = self.request("HEAD", "/health")
        self.assertEqual(code, 200)
        self.assertGreater(int(headers["Content-Length"]), 0)
        self.assertEqual(body, b"")

    def test_post_not_allowed(self):
        code, _, body = self.request("POST", "/health")
        self.assertEqual(code, 405)
        self.assertEqual(json.loads(body)["error"], "method not allowed")


if __name__ == "__main__":
    unittest.main()

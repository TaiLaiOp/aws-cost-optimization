import unittest
from unittest.mock import patch

from scripts.performance_test import measure, request, summarize, PHASES


class Performance(unittest.TestCase):
    def test_profiles_and_limits(self):
        self.assertEqual(PHASES, {"warmup": (30, 1, 1), "main": (600, 5, 5)})
        for params in [(601, 5, 5), (1, 6, 1), (1, 1, 6)]:
            with self.assertRaises(ValueError):
                measure("127.0.0.1", 8000, *params)

    def test_percentile_excludes_errors(self):
        result = summarize([("200", t) for t in range(1, 21)] + [("503", 900)], 5)
        self.assertEqual(result["p95_ms"], 19)
        self.assertEqual(result["avg_ms"], 10.5)
        self.assertEqual(result["actual_rps"], 4.2)
        self.assertEqual(result["error_pct"], 4.762)
        self.assertIsNone(summarize([("timeout", 5000)], 5)["p95_ms"])

    @patch("scripts.performance_test.request")
    def test_stops_after_errors(self, get):
        get.side_effect = [("200", 1)] + [("503", 1)] * 3
        result = measure("127.0.0.1", 8000, 3, 5, 5)
        self.assertEqual(result["stop_reason"], "error_limit")
        self.assertEqual(result["requests"], 4)

    @patch("scripts.performance_test.http.client.HTTPConnection")
    def test_unexpected_page_redirect_and_timeout(self, connection):
        response = connection.return_value.getresponse.return_value
        response.status = 200
        response.read.return_value = b"unrelated"
        result = measure("127.0.0.1", 8000, 2, 5, 5)
        self.assertEqual(result["stop_reason"], "unexpected_page")
        self.assertEqual(result["requests"], 1)
        response.status = 302
        self.assertEqual(request("127.0.0.1", 8000)[0], "302")
        connection.return_value.getresponse.side_effect = TimeoutError()
        self.assertEqual(request("127.0.0.1", 8000)[0], "timeout")
        self.assertEqual(connection.call_count, 3)

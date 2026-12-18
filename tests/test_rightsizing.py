from datetime import datetime, timedelta, timezone
import unittest
from unittest.mock import Mock

from rightsizing import analyze


class Rightsizing(unittest.TestCase):
    def run_case(self, hours=168, peak=15, balance=10):
        cw = Mock()
        cw.get_metric_statistics.return_value = {"Datapoints": [
            dict(Timestamp=datetime(2026, 12, 1, tzinfo=timezone.utc) + timedelta(hours=i),
                 Average=2, Maximum=peak, Minimum=balance, Sum=100) for i in range(hours)]}
        return analyze(cw, dict(id="demo", type="t3.micro", state="running"),
                       datetime(2026, 12, 8, tzinfo=timezone.utc), {})

    def test_sparse(self):
        self.assertEqual(self.run_case(134)["decision"], "insufficient_data")

    def test_spike_or_no_credit(self):
        self.assertEqual(self.run_case(peak=80)["decision"], "keep_and_monitor")
        self.assertEqual(self.run_case(balance=0)["decision"], "keep_and_monitor")

    def test_low_load(self):
        data = self.run_case()
        self.assertTrue(data["decision"].startswith("test_t3.nano"))
        self.assertEqual(data["NetworkIn"]["Sum"], 16800)

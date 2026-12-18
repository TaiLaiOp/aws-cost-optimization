"""Reproduce the illustrative week 2 estimates and synthetic monitoring cases."""
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import json
from pathlib import Path
from unittest.mock import Mock

from rightsizing import analyze

out = Path("reports/week-2")
hours = 730
gp3 = Decimal("0.08")
micro = Decimal("0.0104")
nano = Decimal("0.0052")
before = hours * micro + 9 * gp3
cleanup = hours * micro + 8 * gp3
trial = hours * nano + 8 * gp3
with (out / "cost.csv").open("w", encoding="utf8") as file:
    print("scenario,hours,gp3_GiB,compute_USD,gp3_USD,total_USD,savings_USD", file=file)
    for name, size, price, total in [("baseline_micro", 9, micro, before),
                                     ("cleanup_micro", 8, micro, cleanup),
                                     ("conditional_nano", 8, nano, trial)]:
        print(name, hours, size, hours * price, size * gp3, total, before - total,
              sep=",", file=file)

end = datetime(2026, 12, 18, tzinfo=timezone.utc)
cases = {}
for label, n, peak in [("short_lab", 6, 12), ("low_load", 168, 12), ("burst", 168, 85)]:
    cw = Mock()
    cw.get_metric_statistics.return_value = {"Datapoints": [
        dict(Timestamp=end - timedelta(hours=i+1), Average=2, Maximum=peak,
             Minimum=15, Sum=1048576) for i in range(n)]}
    cases[label] = analyze(cw, dict(type="t3.micro", id="synthetic", state="running"), end, {})
(out / "rightsizing.json").write_text(json.dumps(
    dict(source="synthetic", instance_type="t3.micro", cases=cases), indent=2) + "\n")

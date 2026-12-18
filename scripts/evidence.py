"""Render local unittest output and the illustrative cost comparison."""
import csv
import io
from pathlib import Path
import unittest

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

out = Path("reports/week-2")
log = io.StringIO()
suite = unittest.defaultTestLoader.discover("tests")
result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
print(log.getvalue())
if not result.wasSuccessful():
    raise SystemExit(1)
(out / "tests.txt").write_text(log.getvalue())
fig = plt.figure(figsize=(13, 5.6), facecolor="#102237")
fig.text(.045, .88, "Tuần 2   /   Kiểm thử cục bộ", color="white", fontsize=20, weight="bold")
fig.text(.045, .8, "Python unittest     •     AWS API mô phỏng     •     Không kết nối Learner Lab",
         color="#72ded0", fontsize=13)
fig.text(.045, .725, log.getvalue(), va="top", family="monospace", linespacing=1.42,
         color="#e7efff", fontsize=11)
fig.savefig(out / "tests.png", dpi=135)

rows = list(csv.DictReader((out / "cost.csv").open()))
fig, ax = plt.subplots(figsize=(10, 3.8))
fig.subplots_adjust(left=.25, right=.96, top=.71, bottom=.2)
fig.text(.04, .88, "Chi phí EC2 và gp3  /  USD mỗi tháng", fontsize=18, weight="bold")
fig.text(.04, .79, "Ước tính cho 730 giờ chạy Linux On-Demand. Chưa tính IPv4 và các dịch vụ khác.")
for i, row in enumerate(rows):
    x = float(row["compute_USD"])
    ax.barh(i, x, color="#18518a", height=.55, label="EC2" if not i else None)
    ax.barh(i, float(row["gp3_USD"]), left=x, color="#20b59f", height=.55,
            label="gp3" if not i else None)
    ax.text(float(row["total_USD"])+.1, i, f'{float(row["total_USD"]):.3f}', va="center")
ax.set_yticks(range(3), ["t3.micro  ·  9 GiB", "t3.micro  ·  8 GiB", "Thử t3.nano  ·  8 GiB"])
ax.invert_yaxis()
ax.set_xlim(0, 9.6)
ax.spines[:].set_visible(False)
ax.tick_params(length=0)
ax.legend(ncol=2, loc="lower left", bbox_to_anchor=(0, -.4), frameon=False)
fig.savefig(out / "cost.png", dpi=150)

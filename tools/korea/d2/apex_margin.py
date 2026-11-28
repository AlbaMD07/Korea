"""Copied from KMT portimao/apex_margin.py (Article 12), W from d2common.
Round 2 of the line's edges: where margin2.py finds under 1.5 m of asphalt beside the solved line (the solver checks
the edges every 5 m, so a tight apex between two checks can lose up to ~0.6 m), pull that edge in by the shortfall
+ 0.2 m for 10 m either side.  Then delete line_cache.npz and relined.erp and re-run full_build.py.

    python margin2.py > margin2.txt && python apex_margin.py"""
import csv, re
from pathlib import Path
import numpy as np
import sys; sys.path.insert(0, str(Path(__file__).resolve().parent)); from d2common import W
f = W / "gamedata_asph/centerline.csv"
rows = list(csv.DictReader(open(f)))
s = np.array([float(r["s_m"]) for r in rows])
bad = [tuple(map(float, m)) for m in re.findall(r"s (\d+) free L ([\d.]+) R ([\d.]+)", (W / "margin2.txt").read_text())]
cut = {}
for sb, fl, fr in bad:
    for side, free in (("width_left_m", fl), ("width_right_m", fr)):
        if free < 1.5:
            for i in np.where(abs(s - sb) <= 10)[0]:
                cut[i, side] = max(cut.get((i, side), 0.0), 1.5 - free + 0.2)
for (i, side), c in cut.items():
    rows[i][side] = f"{float(rows[i][side]) - c:.3f}"
with open(f, "w", newline="") as o:
    w = csv.DictWriter(o, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(f"{len(bad)} points, {len(cut)} edge samples pulled in")

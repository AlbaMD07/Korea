"""Resample the lint's gamedata centreline (one row per AI gate, ~20 m apart: centerline_from_ai.py) to every STEP m
along the same s axis, linear in every column. Dubai's lapsim maps the line to the nearest centreline point, so a
20 m centreline quantises its lap axis (Korea lesson 7).
    python dense_centerline.py <gamedata in> <gamedata out> [step_m]"""
import csv, shutil, sys
from pathlib import Path
import numpy as np
src, out = Path(sys.argv[1]), Path(sys.argv[2]); step = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
out.mkdir(parents=True, exist_ok=True)
for f in src.iterdir():
    if f.name != "centerline.csv": shutil.copy(f, out / f.name)
rows = list(csv.DictReader(open(src / "centerline.csv")))
keys = list(rows[0].keys()); S = np.array([float(r["s_m"]) for r in rows])
s = np.arange(0, S[-1], step)
cols = {k: np.interp(s, S, [float(r[k]) for r in rows]) for k in keys if k != "s_m"}
for a, b in (("nx", "ny"), ("tx", "ty")):
    n = np.hypot(cols[a], cols[b]); cols[a] /= n; cols[b] /= n
with open(out / "centerline.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(keys)
    for i, x in enumerate(s):
        w.writerow([round(x, 3) if k == "s_m" else round(float(cols[k][i]), 4) for k in keys])
print(len(rows), "->", len(s), "rows")

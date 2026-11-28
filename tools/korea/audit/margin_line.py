"""KMT margin3's test on an existing AI line (Pajko's): every 1 m along the line, the free asphalt (SDT+, paint MKNG
counted as asphalt: community lesson 5) each side of the car's centre, read from the collision's top surface with
the lint's own Ctx.top; reports places under 1.4 m and the surface that blocks. The user's rule: cars 1.5 m from the
white lines (SHRINK_M = 1.5).
    python margin_line.py <package dir> <gamedata> <out json>"""
import collections, json, sys
import numpy as np
import terrain_compat  # noqa: F401
import run_lint  # noqa: F401  (Korea's names for the lint: Losail's TRN)
import kuwaitpkg.lint as L
from egoformats import bxml
from kuwaitpkg import aigen as A
pkg, gd, out = sys.argv[1:4]
cx = L.Ctx(__import__("pathlib").Path(pkg), __import__("pathlib").Path(gd))
sp = A.load_spline(bxml.parse(next(r for r in cx.erp.resources if r.type == "AISplineData").fragments[0].data()))
from kuwaitpkg import aerozones as AZ
s = np.arange(0, sp.main.L, 1.0)
P3 = np.array([AZ.route_point(sp, x) for x in s])           # x, y(up), z
P = P3[:, [0, 2]]
bad, mins, who = [], [], collections.Counter()
for i in range(len(P)):
    t = P[(i + 1) % len(P)] - P[i - 1]; t /= np.linalg.norm(t); nn = np.array([-t[1], t[0]])
    free = []
    for sg in (1, -1):
        last, blk = 0.0, None
        for dd in np.arange(0, 3.01, 0.1):
            q = P[i] + nn * sg * dd
            h, sid = cx.top(q[0], q[1], P3[i, 1], window=3.0)
            if sid not in ("SDT+", "MKNG"):
                blk = sid; break
            last = dd
        free.append((last, blk))
    m = min(free)
    mins.append(m[0])
    if m[0] < 1.4:
        who[m[1]] += 1; bad.append((int(s[i]), round(free[0][0], 1), round(free[1][0], 1), m[1]))
runs, cur = [], None
for b in bad:
    if cur and b[0] - cur[1] <= 3: cur[1] = b[0]; cur[2] = min(cur[2], min(b[1], b[2])); cur[3].add(b[3])
    else:
        if cur: runs.append(cur)
        cur = [b[0], b[0], min(b[1], b[2]), {b[3]}]
if cur: runs.append(cur)
rep = {"points": len(mins), "min_free_m": round(float(min(mins)), 2), "under_1_4m": len(bad), "blocking": dict(who),
       "runs": [{"route_m": [a, b], "min_free_m": c, "blocked_by": sorted(map(str, d))} for a, b, c, d in runs]}
json.dump(rep, open(out, "w"), indent=1); print(json.dumps(rep, indent=1)[:3000])

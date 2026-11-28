"""KMT portimao/margin3.py's test (Article 12: copied) on Korea's solved line (work/d2/line_cache.npz): every 1 m, the
free asphalt (paint counted as asphalt) each side of the car's centre, from the collision's top surface (lint Ctx).
Pass: nothing under 1.4 m (the 1.5 m rule, 0.1 m steps). Writes margin2.txt in apex_margin.py's format.
    python margin3_korea.py"""
import collections, csv, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import d2common  # noqa: F401
from d2common import W
import kuwaitpkg.lint as L
cx = L.Ctx(W / "package", W / "gamedata_wl")
d = np.load(W / "line_cache.npz")
P = d["xy"] + d["nrm"] * d["n"][:, None]
cl = list(csv.DictReader(open(W / "gamedata_asph/centerline.csv"))); Z = np.array([float(r["z"]) for r in cl])
s = d["s"]; Zs = np.interp(s, [float(r["s_m"]) for r in cl], Z)
seg = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1)
bad, mins, WHO = [], [], collections.Counter()
for i in range(len(P)):
    for f in np.arange(0, 1, 1 / max(1, int(seg[i]))):
        p = P[i] + (P[(i + 1) % len(P)] - P[i]) * f
        t = (P[(i + 1) % len(P)] - P[i]) / seg[i]; nn = np.array([-t[1], t[0]])
        free, blk = [], []
        for sg in (1, -1):
            last, b = 0.0, None
            for dd in np.arange(0, 3.01, 0.1):
                q = p + nn * sg * dd; h, sid = cx.top(q[0], -q[1], Zs[i], window=3.0)
                if sid not in ("SDT+", "MKNG"):
                    b = sid; break
                last = dd
            free.append(last); blk.append(b)
        mins.append(min(free))
        if min(free) < 1.4:
            WHO[blk[int(np.argmin(free))]] += 1
            bad.append((round(float(s[i] + f * seg[i])), round(free[0], 1), round(free[1], 1)))
lines = [f"blocking surfaces: {dict(WHO)}", f"{len(mins)} points; free asphalt min {min(mins):.1f} m; under 1.4 m at {len(bad)}"]
lines += [f"  s {b[0]} free L {b[1]} R {b[2]}" for b in bad]
(W / "margin2.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines[:40]))

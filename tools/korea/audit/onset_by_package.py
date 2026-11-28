"""Braking onset per corner for every car package's records against the 2026 McLaren's (Dubai lesson 73, Aragon 48:
the generic fom_car drives equal performance and the game draws red from it; gate: within 7.5 m of the reference).
Top difficulty, dry, grip 1, ERS 1 (or the lowest ERS mode a package has), median over masses.
    python onset_by_package.py <track.erp>"""
import sys, numpy as np
from egoformats.erp import Erp
from egoformats import bxml
from kuwaitpkg import aigen as A
from scipy.ndimage import median_filter
DECEL = 8.0
res = Erp.read(sys.argv[1]).resources
sp = A.load_spline(bxml.parse(next(r for r in res if r.type == "AISplineData").fragments[0].data())); L = sp.main.L
def trace(r):
    rr = [x for x in A.vpt_parse(r.fragments[0].data())[0]["recs"] if abs(x["head"][6] - 1) < 1e-3 and x["head"][3] == 0]
    em = 1 if any(int(x["head"][4]) == 1 for x in rr) else min(int(x["head"][4]) for x in rr)
    rr = [x for x in rr if int(x["head"][4]) == em]; top = max(round(x["head"][2], 3) for x in rr)
    V = np.median([A._speeds(np.asarray(x["t"])[None], L)[0] for x in rr if round(x["head"][2], 3) == top], 0) * 3.6
    return median_filter(V, 5, mode="wrap")
def onsets(v):
    N = len(v); s = np.arange(N) * L / N; out = []
    for i in range(N):
        if v[i] < v[i - 1] and v[i] <= v[(i + 1) % N]:
            j = i
            while v[(j - 1) % N] > v[j % N] - 0.01: j -= 1
            if v[j % N] - v[i] <= 25: continue
            # onset by deceleration (Dubai lesson 109: the speed's last rise catches the ERS fade on a straight):
            # walk forward from the top until braking exceeds DECEL m/s2
            ds = L / N; k = j
            while k < i:
                a = ((v[(k + 1) % N] / 3.6) ** 2 - (v[k % N] / 3.6) ** 2) / (2 * ds)
                if a < -DECEL: break
                k += 1
            out.append((float(s[i]), float(s[k % N])))
    return out
ref = onsets(trace(next(r for r in res if r.type == "VPTimes" and "f1_2026_vehicle_package/mclaren/" in r.name)))
print("reference apexes (m):", [round(a) for a, _ in ref])
for r in res:
    if r.type != "VPTimes" or not any(k in r.name for k in ("/mclaren/", "fom_car", "world_car", "f2_car", "/ferrari/")): continue
    o = onsets(trace(r)); row = []
    for a, b in ref:
        m = [ob for ao, ob in o if abs(((ao - a + L / 2) % L) - L / 2) < 40]
        row.append(round(((m[0] - b + L / 2) % L) - L / 2) if m else None)
    worst = max((abs(x) for x in row if x is not None), default=0)
    print(f"{r.name.split('/ai/')[-1].rsplit('/',1)[0]:42s} onset vs McLaren 2026 (m): {row}  {'FAIL' if worst > 7.5 else 'ok'}")

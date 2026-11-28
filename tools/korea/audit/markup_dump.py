"""Constitution Part III step 7 on Korea: every track-markup zone in lap metres from the timing line (maintrack fraction
x lap), against the braking zones of the top-difficulty 2026 McLaren record (laid out from the timing line, EA's
convention: the records' index i is lap metre i L / N). Flags zones crossing the line, braking zones without a line
display (drl) starting ahead, and suggested-gear leads (EA ~150 m; Bahrain ~160).
    python markup_dump.py <track.erp> <out json>"""
import json, sys
from collections import defaultdict
import numpy as np
from egoformats import bxml
from egoformats.erp import Erp
from kuwaitpkg import aigen as A
from scipy.ndimage import median_filter

res = Erp.read(sys.argv[1]).resources
sp = A.load_spline(bxml.parse(next(r for r in res if r.type == "AISplineData").fragments[0].data())); L = sp.main.L
m = next(r for r in res if r.type == "VPTimes" and "2026_vehicle_package/mclaren/" in r.name)
rr = [x for x in A.vpt_parse(m.fragments[0].data())[0]["recs"] if abs(x["head"][6] - 1) < 1e-3 and x["head"][3] == 0 and int(x["head"][4]) == 1]
top = max(round(x["head"][2], 3) for x in rr); r = [x for x in rr if round(x["head"][2], 3) == top][0]
v = median_filter(A._speeds(np.asarray(r["t"])[None], L)[0] * 3.6, 5, mode="wrap"); N = len(v); s = np.arange(N) * L / N
brakes = []
for i in range(N):
    if v[i] < v[i - 1] and v[i] <= v[(i + 1) % N]:          # a local minimum
        j = i
        while v[(j - 1) % N] > v[j % N] - 0.01: j -= 1        # back to where the drop starts
        drop = v[j % N] - v[i]
        if drop > 25: brakes.append({"brake_m": round(float(s[j % N])), "apex_m": round(float(s[i])), "entry_kph": round(float(v[j % N])), "min_kph": round(float(v[i]))})
tm = bxml.parse(next(r for r in res if r.type == "TM").fragments[0].data())
by = defaultdict(list)
for mk in tm.root.find("MarkupList").elements():
    types = sorted({a.get("Type") for a in mk.iter() if a.name == "Attribute"})
    a, b = float(mk.get("Start")), float(mk.get("End"))
    by[(mk.get("SplineName"), ",".join(t for t in types if t))].append({"name": mk.get("Name"), "start_m": round(a * L), "end_m": round(b * L), "crosses_line": a > b})
print("braking zones (top McLaren record):"); [print("  ", b) for b in brakes]
rep = {"route_m": L, "braking": brakes, "zones": {f"{k[0]} | {k[1]}": sorted(v, key=lambda z: z["start_m"]) for k, v in by.items()}}
for k, z in rep["zones"].items():
    print(f"== {k}: {len(z)}")
    for q in z[:30]:
        print(f"   {q['name'][:26]:26s} {q['start_m']:5d}-{q['end_m']:5d}{'  CROSSES THE LINE' if q['crosses_line'] else ''}")
def lead(kind):
    zs = [z for k, v in rep["zones"].items() if kind in k for z in v]; out = []
    for b in brakes:
        d = [((b["brake_m"] - z["start_m"]) % L) for z in zs if ((b["brake_m"] - z["start_m"]) % L) < 600]
        out.append({"brake_m": b["brake_m"], "lead_m": round(min(d)) if d else None})
    return out
rep["drl_lead"], rep["gear_lead"] = lead("drl"), lead("gear")
print("drl lead before each braking zone:", rep["drl_lead"]); print("gear lead:", rep["gear_lead"])
json.dump(rep, open(sys.argv[2], "w"), indent=1)

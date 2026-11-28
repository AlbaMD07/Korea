"""The player's braking in a recording against the braking cue's red as the game draws it (Dubai's cue_rule on the
build's records: red = slowest point - braking at 3.8 g from the approach speed - 26 m; cue_check.json) and a human's
braking point on EA's car (lap sim). Positions: every recorded sample projected onto the AI route (route m from gate 0,
cue_check's axis). Per corner and lap: the player's brake onset (the last brake > 0.2 application before the slowest point), slowest
speed. Reports onset - red (+ = the player braked after the red started).
    python cue_race.py <rec.kmtrec> <package erp> <cue_check.json> [laps e.g. 2-5]"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from egoformats.erp import Erp
from egoformats import bxml
from kuwaitpkg import aigen as A, aerozones as AZ
from kmttelemetry import recording as R
rec, erp, cuef = sys.argv[1:4]
l0, l1 = map(int, (sys.argv[4] if len(sys.argv) > 4 else "2-5").split("-"))
s = R.load(Path(rec))[0]; c = s.cars[s.player]
res = Erp.read(erp).resources
sp = A.load_spline(bxml.parse(next(r for r in res if r.type == "AISplineData").fragments[0].data())); L = sp.main.L
rs = np.arange(0, L, 1.0); RP = np.array([AZ.route_point(sp, x) for x in rs])[:, [0, 2]]
T = cKDTree(RP)
xz = np.column_stack([c["x"], c["z"]])
d, j = T.query(xz); route = rs[j]
cues = json.load(open(cuef))
out = []
for q in cues:
    a, sm = q["red_at"], q["s_min"]
    row = {"s_min": sm, "entry": q["entry_kmh"], "red": a, "human": q["human_brake_at"], "lead": q["lead_m"],
           "ea": [q["ea_p25"], q["ea_p75"]], "laps": {}}
    for lap in range(l0, l1 + 1):
        m = (c["lap"] == lap) & (route > sm - 450) & (route < sm + 60) & (d < 15)
        if m.sum() < 20:
            continue
        idx = np.flatnonzero(m); r_, B, Th, V = route[idx], c["brake"][idx], c["throttle"][idx], c["speed"][idx]
        k = int(np.argmin(np.where(r_ < sm + 40, V, 1e9)))
        on = [i for i in range(k) if B[i] > 0.2 and (i == 0 or B[i - 1] <= 0.2)]
        lift = [i for i in range(k) if Th[i] < 0.2 and (i == 0 or Th[i - 1] >= 0.2)]
        if not on:
            row["laps"][lap] = {"brake_at": None, "lift_at": float(r_[lift[-1]]) if lift else None, "min_kmh": float(V[k])}
            continue
        row["laps"][lap] = {"brake_at": float(r_[on[-1]]), "min_kmh": float(V[k]), "min_at": float(r_[k]),
                            "max_brake": float(B[:k + 1].max())}
    b = [v["brake_at"] for v in row["laps"].values() if v.get("brake_at") is not None]
    row["you_brake_median"] = float(np.median(b)) if b else None
    row["you_minus_red"] = round(row["you_brake_median"] - a) if b else None
    row["you_minus_human"] = round(row["you_brake_median"] - q["human_brake_at"]) if b else None
    out.append(row)
print("corner(slowest route m) entry | red  human-sim | you (median laps %d-%d) | you-red you-human | lead (EA band)" % (l0, l1))
for r in out:
    print(f"{r['s_min']:5d} {r['entry']:4d} km/h | {r['red']:5d} {r['human']:5d} | {r['you_brake_median'] if r['you_brake_median'] is not None else float('nan'):7.0f} "
          f"{[round(v['brake_at']) if v.get('brake_at') else None for v in r['laps'].values()]} | {r['you_minus_red']} {r['you_minus_human']} | {r['lead']} ({r['ea'][0]}..{r['ea'][1]})")
json.dump(out, open(Path(cuef).with_name("cue_race.json"), "w"), indent=1)

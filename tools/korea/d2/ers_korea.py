"""ERS on Korea's rebuilt lap (KMT ersaudit's model, McLaren 2026 profile), as KMT portimao/por_ers.py (Article 12:
copied and adapted). The settings grid aims at net ~0 MJ a lap and ~1.27 MJ deployed per km (the stock median). The
qualifying cap is what the lap harvests (the net-zero rule's cap). The race cap is the user's rule, 1.42 MJ/km x
5.615 km = 7.97 MJ (the margin over net zero; KMT community lesson 7). The hot-lap keys follow EA's own pattern
(= race deploy and derate). The overtake points come from race_build. Writes ers.json.
    python ers_korea.py <package erp>"""
import itertools, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import d2common  # noqa: F401
from d2common import W
from egoformats.erp import Erp
from egoformats import bxml
from kuwaitpkg import aigen as A, ersaudit as E
RACE_CAP_MJ = round(1.42 * 5.615, 2)          # Korea: 7.97 MJ
e = Erp.read(sys.argv[1])
sp = A.load_spline(bxml.parse(next(r for r in e.resources if r.type == "AISplineData").fragments[0].data()))
m = Erp(); m.resources = [r for r in e.resources if "/f1_2026_vehicle_package/mclaren/" in r.name]
v = E.profile(m, sp.main.L); ds = sp.main.L / len(v)
base = E.settings("zandvoort")
K = ("net_mj", "cap_use", "deploy_mj_per_km", "harvest_uncapped_mj")
author = dict(base, MediumDeployFactor=0.7, MediumDerateFactor=0.1, HarvestLimitMGUK=9.0e6)   # Pajko 1.0.0
ra = {k: round(float(x), 3) for k, x in E.lap(v, ds, author).items() if k in K}
print("Pajko's settings on the rebuilt lap", ra)
rows = []
for dep, der, tq in itertools.product([0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95], [0.1, 0.2, 0.25, 0.3], [0.8, 0.9, 1.0]):
    st = dict(base, MediumDeployFactor=dep, MediumDerateFactor=der, HarvestTorqueFactor=tq, HarvestLimitMGUK=50e6)
    r = E.lap(v, ds, st); cap = round(r["harvest_uncapped_mj"] * 10) / 10 * 1e6
    st["HarvestLimitMGUK"] = cap; r = E.lap(v, ds, st)
    rows.append((round(abs(r["net_mj"] - 0.05) + abs(r["deploy_mj_per_km"] - 1.27) * 0.5, 3), dep, der, tq, cap / 1e6,
                 round(r["net_mj"], 2), round(r["cap_use"], 2), round(r["deploy_mj_per_km"], 2)))
rows.sort()
for x in rows[:6]: print(x)
_, dep, der, tq, qcap, net, use, dpk = rows[0]
race = dict(base, MediumDeployFactor=dep, MediumDerateFactor=der, HarvestTorqueFactor=tq, HarvestLimitMGUK=RACE_CAP_MJ * 1e6)
rr = {k: round(float(x), 3) for k, x in E.lap(v, ds, race).items() if k in K}
rb = json.loads((W / "race_build.json").read_text())["ers_override"]
ers = {"MediumDeployFactor": dep, "MediumDerateFactor": der, "HarvestTorqueFactor": tq,
       "HarvestLimitMGUK": int(RACE_CAP_MJ * 1e6), "HarvestLimitQualifyingMGUK": int(qcap * 1e6),
       "HotLapDeployFactor": dep, "HotLapDerateFactor": der, **rb}
(W / "ers.json").write_text(json.dumps({"ers": ers, "author_model": ra, "net_zero_model": {"net_mj": net, "cap_use": use,
                                        "deploy_mj_per_km": dpk, "cap_mj": qcap}, "race_model": rr, "grid_top": rows[:6]}, indent=1))
print(json.dumps(ers))

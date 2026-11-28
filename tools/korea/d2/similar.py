"""Stock tracks most like Korea: the McLaren 2026 pace profile (difficulty 1.0, ERS mode 1, dry, grip 1),
median-filtered; features as research/corner_atlas/track_features.json (speed mix, corner mix per km, longest
flat-out run, top speed), standardised over the 28 stock tracks; distance = Euclidean."""
import json, sys, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__file__)); import d2common  # noqa
from pathlib import Path
from scipy.ndimage import median_filter
from egoformats.erp import Erp
from egoformats import bxml
from kuwaitpkg import aigen as A, aicalib as AC, corneratlas as CA
def profile(m, L):
    rr = [r for r in A.vpt_parse(next(r for r in m.resources if r.type == "VPTimes").fragments[0].data())[0]["recs"]
          if abs(r["head"][6] - 1) < 1e-3 and r["head"][3] == 0 and r["head"][4] == 1]
    d = max({round(r["head"][2], 3) for r in rr})
    r = [r for r in rr if round(r["head"][2], 3) == d][0]
    v = A._speeds(np.asarray(r["t"])[None], L)[0] * 3.6
    return median_filter(v, 9, mode="wrap"), L / len(v)
def feats(v, ds):
    t = ds / (v / 3.6); T = t.sum(); L = ds * len(v) / 1000; N = len(v); w = max(3, int(40 / ds))
    mins = [i for i in range(N) if v[i] == min(v[(i + j) % N] for j in range(-w, w + 1)) and v[i] < 0.92 * v.max()]
    mv = v[mins]
    acc = np.r_[v[1:] - v[:-1], v[0] - v[-1]] >= -0.3
    best = run = 0
    for a in np.r_[acc, acc]:
        run = run + 1 if a else 0; best = max(best, run)
    return {"mean_kph": float(ds * N / T * 3.6), "time_over_280": float(t[v > 280].sum() / T),
            "time_under_150": float(t[v < 150].sum() / T), "time_150_220": float(t[(v >= 150) & (v <= 220)].sum() / T),
            "slow_corners_per_km": float((mv < 130).sum() / L), "medium_per_km": float(((mv >= 130) & (mv < 210)).sum() / L),
            "fast_per_km": float((mv >= 210).sum() / L), "longest_flat_m": float(min(best, N) * ds), "top_kph": float(v.max())}
F = {}
for d in sorted(p for p in AC.LIBRARY.iterdir() if p.is_dir()):
    sp, m = CA.load_track(d, d.name); F[d.name] = feats(*profile(m, sp.main.L))
e = Erp.read(sys.argv[1])
sp = A.load_spline(bxml.parse(next(r for r in e.resources if r.type == "AISplineData").fragments[0].data()))
m = Erp(); m.resources = [r for r in e.resources if "/f1_2026_vehicle_package/mclaren/" in r.name]
F["korea"] = feats(*profile(m, sp.main.L))
keys = list(F["korea"]); stock = [k for k in F if k != "korea" and not k.endswith("_reverse")]
X = np.array([[F[k][f] for f in keys] for k in stock]); mu, sd = X.mean(0), X.std(0)
z = lambda k: (np.array([F[k][f] for f in keys]) - mu) / sd
dist = sorted((float(np.linalg.norm(z(k) - z("korea"))), k) for k in stock)
print("korea", {f: round(F["korea"][f], 3) for f in keys})
for dd, k in dist:
    print(f"{dd:5.2f} {k:18s}", {f: round(F[k][f], 2) for f in keys})
json.dump({"features": F, "distance": dist}, open(Path(sys.argv[2]), "w"), indent=1)

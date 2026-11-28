"""Hardest 50 m braking (m/s2) by difficulty step, ERS mode and mass: EA's stock McLaren 2026 records (median over
the tracks) vs Korea's.  Writes brkcurve.json {f"{step},{ers},{mass}": [ea, sepang]}."""
import sys, json, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__file__)); import d2common  # noqa
from egoformats.erp import Erp
from egoformats import bxml
from kuwaitpkg import aigen as A, aicalib as AC, corneratlas as CA
def hard(m, L):
    rr = A.vpt_parse(next(r for r in m.resources if r.type == "VPTimes" and "/mclaren/" in r.name).fragments[0].data())[0]["recs"]
    diffs = sorted({round(x["head"][2], 3) for x in rr})
    out = {}
    for x in rr:
        h = x["head"]
        if h[3] != 0 or abs(h[6] - 1) > 1e-3: continue
        t = np.asarray(x["t"])[None]; V = A._speeds(t, L)[0][2:-3]; d = L / (t.shape[1] - 1)
        n = max(1, int(round(50 / d))); v0, v1 = V[:-n], V[n:]
        dec = (v0 ** 2 - v1 ** 2) / 100.0; ok = v0 > 250 / 3.6
        k = f"{diffs.index(round(h[2], 3))},{int(h[4])},{'heavy' if h[1] > 1.05 else 'light'}"
        if ok.any(): out.setdefault(k, []).append(float(dec[ok].max()))
    return {k: float(np.median(v)) for k, v in out.items()}
ea = {}
for d in sorted(p for p in AC.LIBRARY.iterdir() if p.is_dir() and not p.name.endswith("_reverse")):
    sp, m = CA.load_track(d, d.name)
    for k, v in hard(m, sp.main.L).items(): ea.setdefault(k, []).append(v)
e = Erp.read(sys.argv[1]); sp = A.load_spline(bxml.parse(next(r for r in e.resources if r.type == "AISplineData").fragments[0].data()))
m = Erp(); m.resources = [r for r in e.resources if "/f1_2026_vehicle_package/mclaren/" in r.name]
sep = hard(m, sp.main.L)
out = {}
for k in sorted(ea, key=lambda s: tuple(s.split(","))):
    out[k] = [float(np.median(ea[k])), sep.get(k)]
    print(f"step,ers,mass {k:14s} EA {np.median(ea[k]):5.1f} (n={len(ea[k])}) | Korea {sep.get(k, float('nan')):5.1f}")
json.dump(out, open(sys.argv[2], "w"), indent=1)

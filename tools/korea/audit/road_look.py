"""What makes a stretch of road jolt: the height profile along the line (wheel tracks at -0.8 / 0 / +0.8 m, the
collision's top surface), its 1 m second difference, the triangle sizes and surfaces under it, and the spacing of the
jolt peaks (a regular spacing = the mesh's rows; isolated = a bump). Plus crests: the road's vertical curvature over
10 m x the AI's speed^2 = vertical acceleration (KMT community: Portimao's felt jolts followed speed^2 x crests).
    python road_look.py <erp> <from-to> [<from-to> ...]"""
import sys
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d, median_filter
from egoformats import bxml
from egoformats.erp import Erp
from egoformats.trn import TrackCollision, WALL_MATERIALS
from egoformats.trnquery import Ground
from kuwaitpkg import aigen as A
e = Erp.read(sys.argv[1]); res = e.resources
tc = TrackCollision.parse(next(r for r in res if r.type == "TRN~").fragments[0].data())
P, ids, _ = tc.all_triangles(); P = np.asarray(P, float); ids = np.asarray(ids).astype(str)
keep = ~np.isin(ids, list(WALL_MATERIALS)); g = Ground(P[keep], ids[keep], min_ny=0.3)
sp = A.load_spline(bxml.parse(next(r for r in res if r.type == "AISplineData").fragments[0].data()))
G = np.array([sp.pos[k] for k in sp.main.gates]); G = np.vstack([G, G[:1]])
t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G[:, [0, 2]], axis=0), axis=1))])
cs = CubicSpline(t, G, bc_type="periodic"); STEP = 0.25
s = np.arange(0, t[-1], STEP); Q = cs(s).copy()
for c in (0, 2): Q[:, c] = gaussian_filter1d(Q[:, c], 3 / STEP, mode="wrap")
D = np.gradient(Q, STEP, axis=0); nrm = np.c_[-D[:, 2], D[:, 0]]; nrm /= np.linalg.norm(nrm, axis=1)[:, None]
def prof(o):
    h = np.full(len(s), np.nan); sid = np.empty(len(s), object); area = np.full(len(s), np.nan)
    for k, q in enumerate(Q):
        x, z = q[0] + nrm[k, 0] * o, q[2] + nrm[k, 1] * o
        hh, tt = g.hits(float(x), float(z)); hh = np.asarray(hh, float)
        ok = np.abs(hh - q[1]) < 3
        if ok.any():
            j = int(np.argmax(np.where(ok, hh, -1e9))); h[k] = hh[j]
            tri = g.P[tt[j]] if hasattr(g, "P") else None
            sid[k] = str(g.ids[tt[j]]) if hasattr(g, "ids") else "?"
            if tri is not None:
                area[k] = 0.5 * np.linalg.norm(np.cross(tri[1] - tri[0], tri[2] - tri[0]))
    ok = ~np.isnan(h); h = np.interp(np.arange(len(h)), np.nonzero(ok)[0], h[ok])
    return h, sid, area
H = {o: prof(o) for o in (-0.8, 0.0, 0.8)}
n = int(1 / STEP)
J = {o: np.abs(np.roll(v[0], -n) - 2 * v[0] + np.roll(v[0], n)) * 1e3 for o, v in H.items()}
# crests: vertical curvature of the centre profile smoothed over 10 m, x the top McLaren record's speed^2
hc = gaussian_filter1d(H[0.0][0], 10 / STEP, mode="wrap")
kv = np.gradient(np.gradient(hc, STEP), STEP)                               # 1/m (+ = dip, - = crest)
extra = [Erp.read(x).resources for x in sys.argv[2:] if x.endswith(".erp")]
res_v = res + [q for ex in extra for q in ex]
r = next(r for r in res_v if r.type == "VPTimes" and "f1_2026_vehicle_package/mclaren/" in r.name)
rec = min([x for x in A.vpt_parse(r.fragments[0].data())[0]["recs"] if abs(x["head"][6] - 1) < 1e-3 and x["head"][3] == 0 and x["head"][4] == 1], key=lambda x: x["t"][-1])
tt = np.asarray(rec["t"]); v = (sp.main.L / (len(tt) - 1)) / np.diff(tt)
import vporigin
O = vporigin.origin(res)
vr = np.interp((s - 0) % sp.main.L, ((np.arange(len(v)) + 0.5) * sp.main.L / len(v) + O) % sp.main.L, v, period=sp.main.L)
az = kv * vr ** 2 / 9.81
print(f"crests: vertical g from road curvature x AI speed^2: p1 {np.percentile(az, 1):+.2f} g (crest), p99 {np.percentile(az, 99):+.2f} g (dip); "
      f"|az| > 0.5 g over {100 * (np.abs(az) > 0.5).mean():.1f}% of the lap; grade {100*np.gradient(hc, STEP).min():.1f}..{100*np.gradient(hc, STEP).max():.1f}%")
W = int(100 / STEP)
print("   strongest crests / dips per 100 m:", sorted([(int(s[i]), round(float(az[i:i + W].min()), 2), round(float(az[i:i + W].max()), 2)) for i in range(0, len(s) - W, W)], key=lambda q: -max(-q[1], q[2]))[:6])
road = np.all([np.array([x == "SDT+" for x in H[o][1]]) for o in H], axis=0)
Jw = np.max([J[o] for o in J], axis=0)
print(f"road only (all three wheel tracks on SDT+, {100 * road.mean():.0f}% of the lap): jolt RMS {np.sqrt((Jw[road] ** 2).mean()):.2f}, "
      f"p99 {np.percentile(Jw[road], 99):.1f}, share over 3 mm/m2 {100 * (Jw[road] > 3).mean():.2f}%")
Wr = int(100 / STEP)
print("   worst 100 m on the road (p99, % over 3):", sorted([(int(s[i]), round(float(np.percentile(Jw[i:i + Wr][road[i:i + Wr]], 99)), 1), round(float((Jw[i:i + Wr][road[i:i + Wr]] > 3).mean() * 100), 1))
      for i in range(0, len(s) - Wr, Wr) if road[i:i + Wr].sum() > 40], key=lambda q: -q[1])[:8])
for arg in [a for a in sys.argv[2:] if not a.endswith(".erp")]:
    a, b = map(float, arg.split("-")); k = (s >= a) & (s < b)
    Jw = np.max([J[o] for o in J], axis=0)
    pk = np.flatnonzero(k & (Jw > 3))
    gaps = np.diff(s[pk]) if len(pk) > 1 else np.array([])
    gaps = gaps[gaps > 0.6]
    sids = {}
    for o in H:
        for x in H[o][1][k]:
            sids[x] = sids.get(x, 0) + 1
    ar = np.concatenate([H[o][2][k] for o in H]); ar = ar[~np.isnan(ar)]
    print(f"== {int(a)}-{int(b)} m: jolt p99 {np.percentile(Jw[k], 99):.1f}, over 3: {100 * (Jw[k] > 3).mean():.0f}%; "
          f"peak spacing median {np.median(gaps) if len(gaps) else float('nan'):.1f} m (IQR {np.percentile(gaps, 25) if len(gaps) else 0:.1f}-{np.percentile(gaps, 75) if len(gaps) else 0:.1f}); "
          f"surfaces {sids}; triangle area median {np.median(ar):.1f} m2 (p90 {np.percentile(ar, 90):.1f}); "
          f"crest/dip {az[k].min():+.2f}/{az[k].max():+.2f} g")

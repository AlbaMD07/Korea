"""Copied from KMT portimao/asphalt_cl.py (Article 12); Korea: W from d2common, paint as asphalt but the edge white line kept.
The solver's centreline and edges from the asphalt itself (1.0.4, round 2).

The author's white lines are a coarse polygon (a gate every ~13 m) that leaves the asphalt in the last chicane, so
edges measured out from its middle slide sideways there.  Here: centre on the asphalt, resample every 2.5 m, and
measure each edge along the new normals.  An edge ends at the first non-asphalt surface (kerb, grass, gravel) or
0.15 m past the author's white line, whichever comes first; then the narrowest of each sample and its neighbours.
Writes gamedata_asph/ (centerline.csv, racing_line.csv: the author's line in the new frame)."""
import csv, shutil, numpy as np
from pathlib import Path
from scipy.ndimage import gaussian_filter1d, minimum_filter1d
import d2common  # noqa: F401
from d2common import W
import kuwaitpkg.lint as L

OUT = W / "gamedata_asph"; OUT.mkdir(exist_ok=True)
cx = L.Ctx(W / "package", W / "gamedata_wl")
cl = list(csv.DictReader(open(W / "gamedata_wl/centerline.csv")))
S = np.array([float(r["s_m"]) for r in cl]); XY = np.array([[float(r["x"]), float(r["y"])] for r in cl])
Zg = np.array([float(r["z"]) for r in cl]); NG = np.array([[float(r["nx"]), float(r["ny"])] for r in cl])
WL = np.array([float(r["width_left_m"]) for r in cl]); WR = np.array([float(r["width_right_m"]) for r in cl])
Lap = float(S[-1] + np.linalg.norm(XY[0] - XY[-1]))


def surf(p, z):
    return cx.top(p[0], -p[1], z, window=3.0)


def extent(C, n, z, side, lim):
    """Korea: paint (MKNG) is asphalt (KMT community lesson 5: Sochi's centre marking), except the white line at
    the edge: where the asphalt ends in a kerb or grass right after paint, the edge is where that paint starts (the
    white line's inner edge), so the 1.5 m margin counts from the white line, the user's rule."""
    last, y, paint = 0.0, z, None
    for d in np.arange(0, lim, 0.25):
        h, sid = surf(C + n * side * d, y)
        if sid == "MKNG":
            paint = d if paint is None else paint
        elif sid == "SDT+":
            paint = None
        else:
            break
        last, y = d, h
    return paint - 0.25 if paint is not None and paint > 0 else last


def frame(xy):
    t = np.roll(xy, -1, 0) - np.roll(xy, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]
    return t, np.stack([-t[:, 1], t[:, 0]], 1)


# white-line corridor as polylines (the author's), for the "0.15 m past the white line" bound
WLP, WRP = XY + NG * WL[:, None], XY - NG * WR[:, None]


def seg_hit(P, d, poly):
    """distance along ray P + t d (t >= 0) to the first crossing of closed polyline poly, else inf"""
    a, b = poly, np.roll(poly, -1, 0); e = b - a
    den = d[0] * e[:, 1] - d[1] * e[:, 0]
    with np.errstate(divide="ignore", invalid="ignore"):
        t = ((a[:, 0] - P[0]) * e[:, 1] - (a[:, 1] - P[1]) * e[:, 0]) / den
        u = ((a[:, 0] - P[0]) * d[1] - (a[:, 1] - P[1]) * d[0]) / den
    ok = (t >= 0) & (u >= 0) & (u <= 1) & np.isfinite(t)
    return t[ok].min() if ok.any() else np.inf


# 1) gate frame, raw asphalt -> asphalt-centred points
z0 = np.interp
# Korea (lesson 6): at road junctions (2,731-2,742 m) the asphalt runs on past the white line, up to 29 m; centring on
# it moved the centre off the road and the edges measured 0 m. Bound each side by the white line + 0.15 m here too,
# as step 3 does.
el = np.array([min(extent(XY[i], NG[i], Zg[i], 1, 30), WL[i] + 0.15) for i in range(len(cl))])
er = np.array([min(extent(XY[i], NG[i], Zg[i], -1, 30), WR[i] + 0.15) for i in range(len(cl))])
mid = XY + NG * ((el - er) / 2)[:, None]
# 2) resample every 2.5 m, smooth lightly, new normals
seg = np.linalg.norm(np.diff(np.r_[mid, mid[:1]], axis=0), axis=1); sm = np.r_[0, np.cumsum(seg)]
Lm = sm[-1]; n = int(round(Lm / 2.5)); s = np.arange(n) * Lm / n
P = np.stack([np.interp(s, sm, np.r_[mid[:, i], mid[0, i]]) for i in range(2)], 1)
P = gaussian_filter1d(P, 2.0, axis=0, mode="wrap")
T, N = frame(P)
# heights: nearest gate
near = np.argmin(((P[:, None, :] - XY[None]) ** 2).sum(2), 1); Z = Zg[near]
# 3) edges along the new normals
eL = np.zeros(n); eR = np.zeros(n)
for i in range(n):
    for side, arr, poly in ((1, eL, WLP), (-1, eR, WRP)):
        a = extent(P[i], N[i], Z[i], side, 30)
        w = seg_hit(P[i], N[i] * side, poly) + 0.15
        arr[i] = min(a, w)
eL2 = minimum_filter1d(eL, 3, mode="wrap"); eR2 = minimum_filter1d(eR, 3, mode="wrap")
seg = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1); s = np.r_[0, np.cumsum(seg)[:-1]]
with open(OUT / "centerline.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["s_m", "x", "y", "z", "nx", "ny", "tx", "ty", "width_left_m", "width_right_m"])
    for i in range(n):
        w.writerow([f"{s[i]:.3f}", f"{P[i,0]:.4f}", f"{P[i,1]:.4f}", f"{Z[i]:.4f}", f"{N[i,0]:.6f}", f"{N[i,1]:.6f}",
                    f"{T[i,0]:.6f}", f"{T[i,1]:.6f}", f"{eL2[i]:.3f}", f"{eR2[i]:.3f}"])
# 4) the author's line in the new frame (initial guess for the solver)
rl = list(csv.DictReader(open(W / "gamedata_wl/racing_line.csv")))
rs = np.array([float(r["s_centerline_m"]) for r in rl]); ro = np.array([float(r["lateral_offset_m"]) for r in rl])
A = np.stack([np.interp(rs, np.r_[S, Lap], np.r_[XY[:, i], XY[0, i]]) + np.interp(rs, np.r_[S, Lap], np.r_[NG[:, i], NG[0, i]]) * ro for i in range(2)], 1)
off = []
for i in range(n):
    t = seg_hit(P[i] - N[i] * 40, N[i], A)
    off.append(t - 40 if np.isfinite(t) else 0.0)
off = np.clip(off, -eR2 + 1.5, eL2 - 1.5)
with open(OUT / "racing_line.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["s_centerline_m", "lateral_offset_m", "z"])
    for i in range(n):
        w.writerow([f"{s[i]:.3f}", f"{off[i]:.3f}", f"{Z[i]:.4f}"])
for x in ("pit_lane.csv", "corners.csv"):
    if (W / "gamedata_wl" / x).exists(): shutil.copy(W / "gamedata_wl" / x, OUT / x)
tw = eL2 + eR2
print(f"{n} samples, lap {s[-1]+seg[-1]:.1f} m; width min {tw.min():.1f} med {np.median(tw):.1f}")
for i in np.argsort(tw)[:15]:
    print(f"  s {s[i]:.0f}: L {eL2[i]:.1f} R {eR2[i]:.1f} (raw L {eL[i]:.1f} R {eR[i]:.1f})")
np.save(W / "asph_raw.npy", np.c_[s, eL, eR, eL2, eR2])

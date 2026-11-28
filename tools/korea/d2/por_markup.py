"""Copied unedited from KMT portimao/por_markup.py (Article 12).
Portimao's track markup, judged as the stock tracks are (1.1.0).

1. Straight-mode (x_mode) and DRS (drs_act) zones end inside their braking zone (kuwaitpkg.aerozones: after
   the reference team's median record starts braking, where it is down to 160 km/h or 60 m before the slowest
   point).  The author's ended up to 60 m BEFORE braking (main straight: the car drops out of straight mode at
   full speed, KMT test H36's slow-down before T1).
2. Every Full x_mode zone gets its Partial twin (Bahrain: ID + 4, starting ~0.011 lap later, same end); Portimao's
   had only the Full ones.
3. The 2026 overtake (override) points by EA's own rule, from the 28 stock tracks' handling files
   (vtf_tracksettings.json, ovt2.py, in true lap progress): detection at the apex (median -3 m) of the slow corner onto the longest
   straight, activation 107 m past it (medians).  Portimao: T15 Bucine onto the main straight.
Fractions: AI route (from gate 0) -> the track-space 'main' spline (from the timing line) through the route's
points.  Returns (res, report, (detection, activation)) for the manifest."""
import copy
import numpy as np
from egoformats import bxml
from kuwaitpkg import aigen as A, route6 as R6, aerozones as AZ
SPL = "maintrack"
DET_M, ACT_M = -3.0, 107.0
PARTIAL_LAP = 0.011


def _props(m):
    return {p.get("Type"): p for p in m.iter() if p.name == "Property"}


def rebuild(res, ovt_apex_s=None):
    res = list(res)
    brakes, sp = AZ.zone_ends(res)
    knots = A.ts_knots(bxml.parse(next(r for r in res if r.name == R6.N_TS).fragments[0].data()))[SPL]
    frac = lambda s: A.spline_fraction(knots, AZ.route_point(sp, s))          # noqa: E731
    fb = np.array([frac(x) for x in brakes])
    i_tm = next(i for i, r in enumerate(res) if r.name == R6.N_TM)
    tm = bxml.parse(res[i_tm].fragments[0].data())
    ml = tm.root.find("MarkupList")
    Ls = sum(float(np.linalg.norm(np.subtract(p, q))) for p, q in zip(knots, knots[1:]))
    rep = {"zones": {}, "partial_added": []}
    full = []
    for m in ml.elements():
        types = {a.get("Type") for a in m.iter() if a.name == "Attribute"}
        if m.get("SplineName") != SPL or not types & set(AZ.ZONE_TYPES):
            continue
        start, end = float(m.get("Start")), float(m.get("End"))
        nxt = float(fb[np.argmin((fb - start) % 1.0)])
        rep["zones"][m.get("Name")] = {"end_old": end, "end_new": round(nxt, 5),
                                       "moved_m": round(((nxt - end + 0.5) % 1.0 - 0.5) * Ls, 1)}
        m.set("End", f"{nxt:.5f}".rstrip("0"))
        pr = _props(m)
        if "x_mode" in types and pr.get("type") is not None and pr["type"].get("Value") == "Full":
            full.append(m)
    have = {m.get("Name") for m in ml.elements()}
    ids = [int(_props(m)["ID"].get("Value")) for m in full]
    for m in full:
        name = m.get("Name") + "_partial"
        if name in have:
            continue
        p = copy.deepcopy(m)
        p.set("Name", name)
        p.set("Start", f"{(float(m.get('Start')) + PARTIAL_LAP) % 1.0:.5f}".rstrip("0"))
        pr = _props(p)
        pr["ID"].set("Value", str(int(pr["ID"].get("Value")) + max(ids)))
        pr["type"].set("Value", "Partial")
        ml.children.insert(ml.children.index(m) + 1, p)
        rep["partial_added"].append(name)
    det = act = None
    if ovt_apex_s is not None:
        det, act = frac(ovt_apex_s + DET_M), frac(ovt_apex_s + ACT_M)
        w = 0.002
        for m in ml.elements():
            t = {a.get("Type") for a in m.iter() if a.name == "Attribute"}
            if "ers_over_det" in t:
                rep["ers_over_det_old"] = float(m.get("Start")); m.set("Start", f"{det:.4f}"); m.set("End", f"{det + w:.4f}")
            if "ers_over_act" in t:
                rep["ers_over_act_old"] = float(m.get("Start")); m.set("Start", f"{act:.4f}"); m.set("End", f"{act + w:.4f}")
        rep["ers_over"] = {"detection": round(det, 4), "activation": round(act, 4)}
    res[i_tm] = A.replace_data(res[i_tm], [bxml.encode_stream(tm)] + [f.data() for f in res[i_tm].fragments[1:]])
    rep["route_start_on_spline"] = round(frac(0.0), 5)
    return res, rep, (det, act)

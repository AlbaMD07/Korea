"""Copied from KMT portimao/race_build.py (Article 12) for Korea D2: d2common, W, korea.erp; the overtake corner is the slow corner onto the longest straight (T3), found from the records. Otherwise Portimao's: zone ends, partial twins, pit limiter, sound by rule, pit pace, packages and slider (pkgpace).
Portimao: make it race like a stock track (the KMT playbook's day 2), on fixed/package/bahrain24.erp.

  1 markup (sep_markup): straight-mode and DRS zones end in their braking zone; Partial twins; the overtake points
    by EA's rule; the pit limiter covers every pit box (it missed box 1 and boxes 9-10)
  2 sound: a pass-by zone per corner (type by speed, KMT's soundzones rule) and fence whooshes where the
    collision's walls run within 10 m of the asphalt edge (Bahrain has both; Sepang had neither)
  3 pit lane (kuwaitpkg.pitpace): every pit block driven along Sepang's pit route, 79 km/h through the limiter
    (the author's had timing spikes: entry speeds of 419-457 km/h, some thousands).  KMT's "no speeding up before
    the 910 line" (for its 46 deg pit-entry kink) is off: Portimao's pit entry is a long steady curve (at most 7 deg a gate, no kink)
  4 team balance (kuwaitpkg.teambalance; 1.1.1: in full_build, before the levelling): the 2026 team gaps of the stock tracks that drive most like Sepang
    (similar.py: Brazil 1.64, Texas 1.70; then Madrid 2.42)
  5 tyre wear: the author's dry and intermediate tables are within 7% of the Brazil + Texas blend per km; the wet
    wore 31% faster (as fast as the intermediate) and is brought to the blend
  6 car packages (pkgpace): each package's AI pace against the F1 2026 cars' as EA has it (F2 ran at F1 2026 pace),
    and Sepang's own difficulty-slider table
Writes fixed2/package/bahrain24.erp and race_build.json."""
import json, shutil, sys, struct
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import d2common as DC  # noqa: E402  (Korea's names, EA's files)
from d2common import W
from scipy.spatial import cKDTree
from egoformats.erp import Erp
from egoformats import bxml
from egoformats.trn import TrackCollision, WALL_MATERIALS
from kuwaitpkg import aigen as A, route6 as R6, pitpace as PP, teambalance as TB, tyrewear as TW, reline as RL, aerozones as AZ
from kuwaitpkg.pkgfmt import Pkg, Val
from kuwaitpkg.assemble import pkg_bytes_fresh
import por_markup as SM
import pkgpace as PKP
TEAM_LAPS = DC.TEAM_LAPS
NEIGHBOURS = json.loads((W / "neighbours.json").read_text()) if (W / "neighbours.json").exists() else {}
LIM_MARGIN_M = 30.0
PASSBY_M = 120.0
WHOOSH_GAP_M, WHOOSH_MIN_M, WHOOSH_BRIDGE_M, STATION_M = 10.0, 40.0, 20.0, 10.0
WET_SCALE = None          # set from the blend below
SPL = "maintrack"


def _attr_types(m):
    return {a.get("Type") for a in m.iter() if a.name == "Attribute"}


def _new_elem(proto, name, start, end, spline, atype, props):
    """A markup element shaped like proto (a stock-shaped element of this file), with one attribute."""
    import copy
    e = copy.deepcopy(proto)
    e.set("Name", name); e.set("Start", f"{start:.5f}".rstrip("0")); e.set("End", f"{end:.5f}".rstrip("0")); e.set("SplineName", spline)
    ats = e.find("Attributes")
    a0 = copy.deepcopy(ats.elements()[0])
    a0.set("Type", atype)
    ps = a0.find("Properties")
    p0 = copy.deepcopy(ps.elements()[0]) if ps is not None and ps.elements() else None
    if ps is not None:
        ps.children = [c for c in ps.children if c.kind != "e"]
        for k, v in props.items():
            p = copy.deepcopy(p0); p.set("Type", k); p.set("Value", str(v)); ps.children.append(p)
    ats.children = [c for c in ats.children if c.kind != "e"] + [a0]
    return e


def pit_limiter(res, rep):
    """pit_lim_on (and the entry / exit zones that meet it) out to LIM_MARGIN_M either side of the pit boxes."""
    from kuwaitpkg import layers as LY
    from kuwaitpkg.config import Schema
    from kuwaitpkg.pkgfmt import get_path
    L = Schema.load().section("layer") if hasattr(Schema, "load") else Schema().section("layer"); K = L["kinds"]
    pk = A.ts_knots(bxml.parse(next(r for r in res if r.name == R6.N_TS).fragments[0].data()))["pit"]
    Lp = sum(float(np.linalg.norm(np.subtract(a, b))) for a, b in zip(pk, pk[1:]))
    fr = []
    for r in res:
        if not r.name.endswith("vehicles.layer"):
            continue
        for it in get_path(Pkg.parse(r.fragments[0].data()).root, L["instances_key"]).items:
            k = LY._kind_of(get_path(it, "name").value, list(K.values()))
            if k and k[0] == K["pit_box"]:
                M = get_path(it, f"overrides.{L['world_object']}.{L['transform_key']}").value
                M = struct.unpack("<16f", M) if isinstance(M, (bytes, bytearray)) else M
                fr.append(A.spline_fraction(pk, np.array([M[12], M[13], M[14]])))
    fr = sorted(fr)
    i_tm = next(i for i, r in enumerate(res) if r.name == R6.N_TM)
    tm = bxml.parse(res[i_tm].fragments[0].data())
    by = {m.get("Name"): m for m in tm.root.find("MarkupList").elements()}
    lim = by["pit_limiter_on"]
    a0, b0 = float(lim.get("Start")), float(lim.get("End"))
    a1, b1 = min(a0, fr[0] - LIM_MARGIN_M / Lp), max(b0, fr[-1] + LIM_MARGIN_M / Lp)
    f = lambda x: f"{x:.4f}"                                                   # noqa: E731
    lim.set("Start", f(a1)); lim.set("End", f(b1))
    for nm in ("pitlane_entry_zone", "pitlane_entry_osd"):
        if nm in by and abs(float(by[nm].get("End")) - a0) < 1e-4:
            by[nm].set("End", f(a1))
    if "pitlane_exit_zone" in by and abs(float(by["pitlane_exit_zone"].get("Start")) - b0) < 1e-4:
        by["pitlane_exit_zone"].set("Start", f(b1))
    res[i_tm] = A.replace_data(res[i_tm], [bxml.encode_stream(tm)] + [x.data() for x in res[i_tm].fragments[1:]])
    rep["pit_limiter"] = {"boxes": [round(x, 4) for x in fr], "old": [a0, b0], "new": [round(a1, 4), round(b1, 4)],
                          "length_m_old_new": [round((b0 - a0) * Lp), round((b1 - a1) * Lp)]}
    return res


def sound(res, corners_route, rep):
    """Pass-by per corner and fence whooshes, on the track-space main spline (fractions from the timing line)."""
    i_tm = next(i for i, r in enumerate(res) if r.name == R6.N_TM)
    tm = bxml.parse(res[i_tm].fragments[0].data())
    ml = tm.root.find("MarkupList")
    ml.children = [c for c in ml.children if not (c.kind == "e" and _attr_types(c) & {"audio_passby", "audio_left_woosh", "audio_right_woosh"})]
    proto = next(m for m in ml.elements() if "drs_det" in _attr_types(m))      # one attribute with one property
    knots = np.array(A.ts_knots(bxml.parse(next(r for r in res if r.name == R6.N_TS).fragments[0].data()))[SPL])
    seg = np.linalg.norm(np.diff(knots, axis=0), axis=1); cum = np.r_[0, np.cumsum(seg)]; Ls = cum[-1]
    sp = A.load_spline(bxml.parse(next(r for r in res if r.name == R6.N_AI).fragments[0].data()))
    frac = lambda s: A.spline_fraction(knots.tolist(), AZ.route_point(sp, s))  # noqa: E731
    ap = sorted((frac(s), kind) for s, kind in corners_route)
    n = 0
    for i, (fa, kind) in enumerate(ap):
        prev = ap[i - 1][0] - (1 if i == 0 else 0); nxt = ap[(i + 1) % len(ap)][0] + (1 if i == len(ap) - 1 else 0)
        a = max(fa - PASSBY_M / Ls, (prev + fa) / 2); b = min(fa + PASSBY_M / Ls, (fa + nxt) / 2)
        ml.children.append(_new_elem(proto, f"true_passby_corner_{i + 1:02d}", a % 1.0, b % 1.0, SPL, "audio_passby",
                                     {"passby_zone": kind, "passby_zone_exit": "", "lower_activation_threshold": "30",
                                      "upper_activation_threshold": "210"})); n += 1
    # whooshes: walls of the collision within WHOOSH_GAP_M of the asphalt edge (gamedata_asph widths)
    tc = TrackCollision.parse((W / "trn_orig.bin").read_bytes())
    P, ids, _ = tc.all_triangles(); P = np.asarray(P, float); ids = np.asarray(ids)
    wall = np.isin(ids, list(WALL_MATERIALS))
    WP = P[wall].mean(1)[:, [0, 2]]
    WP[:, 1] *= -1                                                       # game z -> csv y
    tree = cKDTree(WP)
    import csv
    cl = list(csv.DictReader(open(W / "gamedata_asph/centerline.csv")))
    C = np.array([[float(r["x"]), float(r["y"])] for r in cl]); N = np.array([[float(r["nx"]), float(r["ny"])] for r in cl])
    wl = np.array([float(r["width_left_m"]) for r in cl]); wr = np.array([float(r["width_right_m"]) for r in cl])
    KS = knots[:, [0, 2]].copy(); KS[:, 1] *= -1
    st = np.arange(0, Ls, STATION_M)
    Q = np.stack([np.interp(st, cum, KS[:, 0]), np.interp(st, cum, KS[:, 1])], 1)
    near = cKDTree(C).query(Q)[1]
    spans = {}
    for side, name, w in ((1, "left", wl), (-1, "right", wr)):
        close = []
        for q, j in zip(Q, near):
            edge = q + N[j] * side * 0          # the station is on the spline (near the centre); measure from the asphalt edge
            pts = [C[j] + N[j] * side * (w[j] + d) for d in np.arange(0.5, WHOOSH_GAP_M + 0.01, 1.0)]
            close.append(any(len(tree.query_ball_point(p, 1.0)) for p in pts))
        m = len(close); br = int(WHOOSH_BRIDGE_M / STATION_M)
        close = [c or (any(close[(i - d) % m] for d in range(1, br + 1)) and any(close[(i + d) % m] for d in range(1, br + 1)))
                 for i, c in enumerate(close)]
        runs, i = [], 0
        while i < m:
            if close[i]:
                j = i
                while j + 1 < m and close[j + 1]: j += 1
                if (j - i + 1) * STATION_M >= WHOOSH_MIN_M: runs.append((st[i] / Ls, min(st[j] + STATION_M, Ls) / Ls))
                i = j + 1
            else:
                i += 1
        spans[name] = runs
        for k, (a, b) in enumerate(runs):
            ml.children.append(_new_elem(proto, f"audio_whoosh_{name}_{k + 1:02d}", a, b, SPL, f"audio_{name}_woosh", {"woosh_type": "fence"})); n += 1
    res[i_tm] = A.replace_data(res[i_tm], [bxml.encode_stream(tm)] + [x.data() for x in res[i_tm].fragments[1:]])
    rep["sound"] = {"passby": len(ap), "whoosh_left": len(spans["left"]), "whoosh_right": len(spans["right"]),
                    "whoosh_m": {k: round(sum(b - a for a, b in v) * Ls) for k, v in spans.items()}}
    return res


def wet_wear(res, rep):
    """Wet entries of every TyreWearData re-laid at WET_SCALE (tyrewear.relay on Sepang's own work profile)."""
    _l, pace = RL.car_envelope(res)
    q, w = TW.work_profile(bxml.parse(next(r for r in res if r.name == R6.N_AI).fragments[0].data()), pace)
    F = np.cumsum(w) / w.sum()
    files = 0
    for i, r in enumerate(res):
        if r.type != "TyreWearData" or not r.name.startswith(R6.AI_PREF):
            continue
        p = Pkg.parse(r.fragments[0].data())
        for t in p.root.get("tyre_list").items:
            if t.get("compound").value not in ("Wet", b"Wet") and str(t.get("compound").value) != "Wet":
                continue
            for m in t.get("mass_list").items:
                for d in m.get("difficulty_list_").items:
                    for e in d.get("startingWears_list").items:
                        TW.relay(e, WET_SCALE, q, F)
        data = pkg_bytes_fresh(p); Pkg.parse(data)
        res[i] = A.replace_data(r, [data]); files += 1
    rep["wet_wear"] = {"scale": round(WET_SCALE, 4), "files": files}
    return res


def corners(res):
    """(route s of each corner's slowest point, pass-by type) from the reference team's median record."""
    from scipy.ndimage import median_filter
    sp = A.load_spline(bxml.parse(next(r for r in res if r.name == R6.N_AI).fragments[0].data())); L = sp.main.L
    m = next(r for r in res if r.type == "VPTimes" and "/f1_2026_vehicle_package/mclaren/" in r.name)
    rr = [r for r in A.vpt_parse(m.fragments[0].data())[0]["recs"] if abs(r["head"][6] - 1) < 1e-3 and r["head"][3] == 0 and r["head"][4] == 1]
    r = [x for x in rr if round(x["head"][2], 3) == max(round(y["head"][2], 3) for y in rr)][0]
    v = median_filter(A._speeds(np.asarray(r["t"])[None], L)[0] * 3.6, 7, mode="wrap"); Nv = len(v); w = 8
    mins = [i for i in range(Nv) if v[i] == min(v[(i + j) % Nv] for j in range(-w, w + 1)) and v[i] < 0.95 * v.max()]
    g = []
    for i in mins:
        if g and i - g[-1][-1] <= 3: g[-1].append(i)
        else: g.append([i])
    out = []
    for grp in g:
        i = grp[len(grp) // 2]; kph = v[i]
        kind = "corner_type_3" if kph < 130 else ("corner_type_2" if kph < 210 else "corner_type_1")
        out.append((i / Nv * L, kind))
    return out, L


# ---- Korea: Pajko's pit-limiter brake line is id 18 (max_speed 16.67 m/s = 60 km/h, no curvature gate, pit 340 m;
# found by its settings, Delhi lesson 17; Delhi's was 16), not EA's 910. KMT's
# pitpace puts 910 on the last pit gate before the limiter starts and the pit-entry corner from the gate before it to the
# limiter's end; here the same rule moves line 18 and its corner (18). Pajko's other pit lines (16, 17, 19: the entry
# curve and the exit) stay as they are. Its settings brake to EA's 910 speed, 22.222 m/s (80 km/h, the pit limit the
# conditions set: EA's majority, 23 of 31 rows).
PIT_LINE = "18"
PIT_SPEED = "22.222"


def korea_move_910(doc, knots, lim):
    import math
    sp = A.load_spline(doc)
    pit = sp.pit.gates[1:-1]
    frac = [A.spline_fraction(knots["pit_1"], sp.pos[g]) for g in pit]
    i910 = max(i for i, f in enumerate(frac) if f <= lim[0])
    i_end = min(i for i, f in enumerate(frac) if f >= lim[1])
    bl = next(e for e in doc.root.find("brake_lines").elements() if e.get("id") == PIT_LINE)
    old = int(bl.get("gate_id"))
    bl.set("gate_id", str(pit[i910]))
    cs = next(e for e in doc.root.find("corner_start_lines").elements() if e.get("id") == PIT_LINE)
    ce = next(e for e in doc.root.find("corner_end_lines").elements() if e.get("id") == PIT_LINE)
    cs.set("gate_id", str(pit[max(0, i910 - 1)]))
    ce.set("gate_id", str(pit[i_end]))
    s = lambda g: round(float(sp.pit.s[sp.pit.gates.index(g)]), 1)          # noqa: E731
    return doc, {"910": {"line_id": PIT_LINE, "from_gate": old, "from_s": s(old), "to_gate": pit[i910], "to_s": s(pit[i910]),
                         "fraction": round(frac[i910], 4), "limiter_start": lim[0], "kinks_deg": []},
                 "pit_entry_corner": {"id": PIT_LINE, "s": [s(int(cs.get("gate_id"))), s(int(ce.get("gate_id")))]}}


def pit_line_speed(res, rep):
    n = 0
    for i, r in enumerate(res):
        if r.type != "AIBrakeSettings":
            continue
        doc = bxml.parse(r.fragments[0].data())
        ch = False
        for ts in doc.root.elements():
            for b in ts.elements():
                if b.get("id") == PIT_LINE and b.get("max_speed") != PIT_SPEED:
                    b.set("max_speed", PIT_SPEED); ch = True
        if ch:
            res[i] = A.replace_data(r, [bxml.encode_stream(doc)] + [f.data() for f in r.fragments[1:]]); n += 1
    rep["pit_line_speed"] = {"line": PIT_LINE, "max_speed_mps": PIT_SPEED, "files": n}
    return res


def main():
    global WET_SCALE
    src = W / "fixed/package/korea.erp"
    e = Erp.read(src)
    res = list(e.resources)
    rep = {}
    import vporigin                                   # read the records as EA lays them out (from the timing line)
    rep["vp_origin_m"] = round(vporigin.install(res), 1)
    cs, L = corners(res)
    # Korea: the slow corner onto the longest straight is T3 (onto the 1.17 km back straight), not the last corner
    gaps = [((cs[(k + 1) % len(cs)][0] - c[0]) % L, c[0]) for k, c in enumerate(cs)]
    apex15 = max(gaps)[1]
    rep["overtake_corner_route_m"] = round(apex15)
    rep["corners"] = [(round(s), k) for s, k in cs]
    res, rep["markup"], (det, act) = SM.rebuild(res, ovt_apex_s=apex15)
    res = pit_limiter(res, rep)
    res = sound(res, cs, rep)
    _sc = A.sample_counts
    A.sample_counts = lambda sp, kn: (_sc(sp, kn)[0], len(A.vpt_parse(next(r for r in res if r.type == "VPTimes" and r.name.startswith(R6.AI_PREF)).fragments[0].data())[1]["recs"][0]["t"]))
    _drive = PP.drive                  # Portimao's pit entry has no kink (pitpace: kinks_deg []): the AI may speed up on
    PP.drive = lambda k, ds, car, cap, v0, v1, entry: _drive(k, ds, car, cap, v0, v1, 0)   # Korea's entry: no kink either (checked: pitgates)
    PP.move_910 = korea_move_910
    res = pit_line_speed(res, rep)
    res, prep = PP.rebuild(res)
    PP.drive = _drive
    A.sample_counts = _sc
    t = prep.pop("teams")
    rep["pitpace"] = prep
    rep["pitpace"]["pit_s_old_new_median"] = [float(np.median([v["pit_s_old_new"][0] for v in t.values()])), float(np.median([v["pit_s_old_new"][1] for v in t.values()]))]
    rep["pitpace"]["entry_peak_kph_old_max"] = max(v["entry_peak_kph_old_new"][0] for v in t.values())
    tb = json.loads((W / "teambalance.json").read_text())   # 1.1.1: done in full_build, before the levelling
    rep["teambalance"] = tb
    wb = json.loads((W / "wear_blend.json").read_text()) if (W / "wear_blend.json").exists() else {}
    if wb.get("wet_scale"):
        WET_SCALE = wb["wet_scale"]
        res = wet_wear(res, rep)
    else:
        rep["wet_wear"] = "kept (the author's within the neighbours' range: wear_blend.json)"
    res = PKP.build(res, json.loads((W / "pkgratio.json").read_text()), W / "stockdb.json", rep)
    out = W / "fixed2/package"
    if out.exists():
        shutil.rmtree(out.parent)
    shutil.copytree(W / "fixed/package", out, ignore=shutil.ignore_patterns("*.erp"))
    o = Erp(e.version); o.resources = res; o.write(out / "korea.erp")
    rep["ers_override"] = {"OverrideDetectionLapProgress": round(det, 4), "OverrideActivationLapProgress": round(act, 4)}
    (W / "race_build.json").write_text(json.dumps(rep, indent=1, default=float))
    print(json.dumps({k: v for k, v in rep.items() if k not in ("teambalance",)}, indent=1, default=float)[:6000])
    print("teambalance:", json.dumps(tb.get("weights") or tb, default=float)[:400])


if __name__ == "__main__":
    main()

"""Korea's per-corner markup to EA's convention (audit §7, fixes 8, 14 and 15). Other projects' tools are run unedited:
KMT's drlfix and vporigin, Dubai's lapsim, Aragón's gear-zone rule (copied below from tools/aragon/markupfix.py,
Article 12, with Korea's turns).

    python markupfix_korea.py <package dir> <gamedata> <out package dir> <report json>

1 line display (`drl`): KMT drlfix.rebuild, records read from the timing line (vporigin.install). Pajko's own zones
  are Korea's, so they are joined, not dropped (Dubai's drop was for a donor's zones). From 60 m before the earliest
  braking over every difficulty step to 150 m past the slowest point; none across the timing line.
2 suggested gear: Dubai lesson 53 / Aragón 25. From 150 m before the lap simulation's human braking point to 70 m past
  the slowest point, one zone per official turn with a 15 km/h drop, `gear` empty; a complex hands over at the slowest
  point.
3 ERS overtake point, EA's Bahrain (lesson 11): detection 3 m before the slowest point of the slow corner onto the main
  straight (the run that crosses the timing line), activation 107 m later. Written to the markup (ers_over_det /
  ers_over_act) and to the manifest's lap fractions (OverrideDetection/ActivationLapProgress), which Pajko keeps equal.
4 straight-mode zones end inside their braking zone (KMT community §2): any x_mode or drs_act zone ending before the
  next braking onset (deceleration over 8 m/s2, Dubai lesson 109) is extended to onset + 15 m. The x-mode minimap
  textures keep Pajko's rulers (KMT: they are baked); the change is under 20 m.
5 the safety car parked inside the pit limiter (Aragón PITLANE_CHECKLIST §2): halfway between the last box and the
  limiter's end, at the boxes' lateral, facing along the lane.

Gate: no drl or gear zone across the line; every gear zone >= 120 m before braking or a hand-over; every straight-mode
zone ends in braking; the safety car in the limiter. A failure exits 1 (no zip).
"""
import copy
import csv
import json
import re
import shutil
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
CODE = "korea"
T = f"eaid://environment_package/tracks/{CODE}/"
TS_NAME, TM_NAME, AI_NAME = T + f"ai/{CODE}_ai_track.trackspacespline", T + f"track_space_data/{CODE}_common.trackmarkup", \
    T + f"ai/{CODE}_ai_track.aispline"
LEAD_M, TAIL_M, GAP_M, MIN_DROP_KMH = 150.0, 70.0, 10.0, 15.0
OVT_DET_M, OVT_ACT_M = -3.0, 107.0
XMODE_INTO_M, DECEL = 15.0, 8.0


def turns():
    rows = [r for r in csv.DictReader(l for l in open(ROOT / "tracks/korea/corners_official.csv") if not l.startswith("#"))]
    return [(r["label"], float(r["apex_s"])) for r in rows]


# ------------------------------------------------------------------ 2 suggested gear (Aragón markupfix, Korea's turns)
DROPS = {}


def braking_corners(pkg, gd):
    """Braking corners straight from the lap simulation's human trace (Dubai lapsim, unedited): each local minimum
    (lowest within +-WIN_M) with a drop of at least MIN_DROP_KMH from the highest speed since the previous minimum;
    braking starts where the deceleration first exceeds DECEL_H after that peak (Dubai lesson 109: never the speed's
    last rise); labelled by the nearest official turn's apex. Walking from a listed apex (Aragon's way) failed on
    Korea: the re-sorted lap axis wobbles and T10-T11's slow plateau spans two apexes (Korea lesson 7)."""
    import lapsim
    from scipy.ndimage import median_filter, uniform_filter1d
    try:
        lapsim.simulate(pkg, gd, quiet=True, gear_from_recordings=False)
    except Exception:                                  # its turn table is Dubai's; the traces are set before it
        pass
    lap, v = lapsim.LAST["lap"], lapsim.LAST["human"]
    o = np.argsort(lap)
    lap, v = lap[o], v[o]
    L = float(lap[-1])
    g = np.arange(0.0, L, 1.0)                          # a regular 1 m lap axis
    v = np.interp(g, lap, v)
    v = uniform_filter1d(median_filter(v, 9, mode="wrap"), 7, mode="wrap")
    n, WIN_M, DECEL_H = len(g), 40, 4.0
    mins = [i for i in range(n) if v[i] == min(v[(i + k) % n] for k in range(-WIN_M, WIN_M + 1))]
    mins = [m for k, m in enumerate(mins) if k == 0 or m - mins[k - 1] > WIN_M]
    T = turns()
    out = []
    for k, m in enumerate(mins):
        p = mins[k - 1] if k else mins[-1] - n
        seg = [(i % n) for i in range(p, m)]
        top = max(seg, key=lambda i: v[i])
        drop = float(v[top] - v[m])
        lab = min(T, key=lambda t: abs(((t[1] - g[m] + L / 2) % L) - L / 2))
        DROPS[lab[0]] = max(DROPS.get(lab[0], 0), round(drop))
        if drop < MIN_DROP_KMH:
            continue
        j = top
        while j != m and ((v[(j + 1) % n] / 3.6) ** 2 - (v[j] / 3.6) ** 2) / 2 > -DECEL_H:
            j = (j + 1) % n
        out.append({"turn": lab[0], "brake_at": float(g[j]), "min_at": float(g[m]), "min": float(v[m]),
                    "drop_kmh": round(drop)})
    return sorted(out, key=lambda c: c["brake_at"])


def gear_zones(res, gd, corners):
    from egoformats import bxml
    from kuwaitpkg import aigen as A
    kn = A.ts_knots(bxml.parse(next(r for r in res if r.type == "TrackSpace").fragments[0].data()))["maintrack"]
    cl = list(csv.DictReader(open(Path(gd) / "centerline.csv")))
    S = np.array([float(r["s_m"]) for r in cl])
    P = np.array([[float(r["x"]), float(r["z"]), -float(r["y"])] for r in cl])
    Lc = S[-1]
    frac = lambda s: A.spline_fraction(kn, P[int(np.argmin(np.abs(S - (s % Lc))))])   # noqa: E731
    i_tm = next(i for i, r in enumerate(res) if r.type == "TM")
    tm = bxml.parse(res[i_tm].fragments[0].data())
    ml = tm.root.find("MarkupList")
    is_g = lambda m: any(a.get("Type") == "suggested_gear" for a in m.iter() if a.name == "Attribute")   # noqa: E731
    old = [m for m in ml.elements() if is_g(m) and m.get("SplineName") == "maintrack"]
    proto, pos = old[0], ml.children.index(old[0])
    ids = {id(m) for m in old}
    ml.children = [c for c in ml.children if id(c) not in ids]
    # the zones run from gate 0's centreline axis; the timing line is where the track-space fraction wraps
    line_s = float(S[int(np.argmin([abs(((frac(s) + 0.5) % 1.0) - 0.5) for s in S]))])
    new, rep, prev_end = [], [], -1e9
    for k, c in enumerate(corners):
        a = max(c["brake_at"] - LEAD_M, prev_end + GAP_M)
        nxt = corners[k + 1]["brake_at"] if k + 1 < len(corners) else Lc + LEAD_M
        b = min(c["min_at"] + TAIL_M, max(c["min_at"] + 10.0, nxt - LEAD_M), nxt - GAP_M)
        crosses = (a - line_s) % Lc > (b - line_s) % Lc
        if crosses:                                   # never across the timing line: start at it
            a = line_s + 1.0
        prev_end = b
        rm = "0.9" if c["min"] < 110 else "0.95" if c["min"] < 170 else "1.0"
        el = copy.deepcopy(proto)
        el.set("Name", f"gear_{(k + 1) * 10}")
        el.set("Start", f"{frac(a):.5f}")
        el.set("End", f"{frac(b):.5f}")
        for p in el.iter():
            if p.name == "Property" and p.get("Type") == "gear":
                p.set("Value", "")
            if p.name == "Property" and p.get("Type") == "radius_modifier":
                p.set("Value", rm)
        new.append(el)
        rep.append({"turn": c["turn"], "zone_m": [round(a), round(b)], "before_braking_m": round(c["brake_at"] - a),
                    "radius_modifier": rm, "handover": a > c["brake_at"] - LEAD_M + 1e-6, "cut_at_line": crosses})
    ml.children[pos:pos] = new
    res[i_tm] = A.replace_data(res[i_tm], [bxml.encode_stream(tm)] + [f.data() for f in res[i_tm].fragments[1:]])
    return {"old": len(old), "zones": rep}


# ------------------------------------------------------------------ helpers on the records, from the timing line
def mclaren_top(res, L):
    from kuwaitpkg import aigen as A
    from scipy.ndimage import median_filter
    m = next(r for r in res if r.type == "VPTimes" and "/f1_2026_vehicle_package/mclaren/" in r.name)
    rr = [x for x in A.vpt_parse(m.fragments[0].data())[0]["recs"] if abs(x["head"][6] - 1) < 1e-3 and x["head"][3] == 0 and int(x["head"][4]) == 1]
    top = max(round(x["head"][2], 3) for x in rr)
    V = np.median([A._speeds(np.asarray(x["t"])[None], L)[0] for x in rr if round(x["head"][2], 3) == top], 0) * 3.6
    return median_filter(V, 5, mode="wrap")


def corners_of(v, L):
    """(slowest lap m, braking onset lap m) per braking zone; onset by deceleration (Dubai lesson 109)."""
    N = len(v); ds = L / N; out = []
    for i in range(N):
        if v[i] < v[i - 1] and v[i] <= v[(i + 1) % N]:
            j = i
            while v[(j - 1) % N] > v[j % N] - 0.01:
                j -= 1
            if v[j % N] - v[i] <= 25:
                continue
            k = j
            while k < i and ((v[(k + 1) % N] / 3.6) ** 2 - (v[k % N] / 3.6) ** 2) / (2 * ds) > -DECEL:
                k += 1
            out.append({"slowest": (i * ds) % L, "onset": (k * ds) % L, "entry": float(v[j % N]), "min": float(v[i])})
    return out


def lap_to_frac(res, lap_m):
    """Timing-line lap metres -> maintrack fraction (route s = lap + O, KMT vporigin)."""
    from egoformats import bxml
    from kuwaitpkg import aigen as A, aerozones as AZ
    import vporigin
    sp = A.load_spline(bxml.parse(next(r for r in res if r.type == "AISplineData").fragments[0].data()))
    kn = A.ts_knots(bxml.parse(next(r for r in res if r.type == "TrackSpace").fragments[0].data()))["maintrack"]
    O = vporigin.origin(res)
    return A.spline_fraction(kn, AZ.route_point(sp, (lap_m + O) % sp.main.L))


def zones_of(ml, typ):
    return [m for m in ml.elements() if m.get("SplineName") == "maintrack"
            and any(a.get("Type") == typ for a in m.iter() if a.name == "Attribute")]


# ------------------------------------------------------------------ 3, 4: overtake point, straight-mode ends
def overtake_and_xmode(res, man, corners, L):
    from egoformats import bxml
    from kuwaitpkg import aigen as A
    i_tm = next(i for i, r in enumerate(res) if r.type == "TM")
    tm = bxml.parse(res[i_tm].fragments[0].data())
    ml = tm.root.find("MarkupList")
    # Korea K3 (lesson 11): EA's Bahrain has one overtake point, detection 0.910 of the lap, onto the main straight, so
    # nobody can have overtake mode before the end of lap 1. "The slow corner onto the longest straight" put Korea's
    # just after T1 (0.077): the user, starting P3, had overtake mode on lap 1. The point is the slow corner whose run
    # crosses the timing line (onto the main straight); the longest-straight rule only where none does.
    run = [((corners[(k + 1) % len(corners)]["onset"] - c["slowest"]) % L, c) for k, c in enumerate(corners)]
    cross = [x for x in run if x[1]["slowest"] + x[0] >= L]
    slow = (cross[0] if cross else max(run, key=lambda x: x[0]))[1]
    det, act = (slow["slowest"] + OVT_DET_M) % L, (slow["slowest"] + OVT_ACT_M) % L
    rep = {"overtake_corner_slowest_m": round(slow["slowest"]), "straight_m": round(max(run, key=lambda x: x[0])[0]),
           "detection_m": round(det), "activation_m": round(act)}
    for typ, s in (("ers_over_det", det), ("ers_over_act", act)):
        zs = zones_of(ml, typ)
        if len(zs) != 1:
            raise SystemExit(f"{typ}: {len(zs)} zones (expected 1)")
        z = zs[0]
        w = (float(z.get("End")) - float(z.get("Start"))) % 1.0           # keep Pajko's zone width
        f = lap_to_frac(res, s)
        z.set("Start", f"{f:.5f}")
        z.set("End", f"{(f + w) % 1.0:.5f}")
        rep[typ] = [z.get("Start"), z.get("End")]
    man["ers"]["OverrideDetectionLapProgress"] = round(float(zones_of(ml, "ers_over_det")[0].get("Start")), 4)
    man["ers"]["OverrideActivationLapProgress"] = round(float(zones_of(ml, "ers_over_act")[0].get("Start")), 4)
    # straight-mode / DRS ends: the lap metres of each end, against the next braking onset
    from kuwaitpkg import aerozones as AZ
    import vporigin
    sp = A.load_spline(bxml.parse(next(r for r in res if r.type == "AISplineData").fragments[0].data()))
    kn = A.ts_knots(bxml.parse(next(r for r in res if r.type == "TrackSpace").fragments[0].data()))["maintrack"]
    O = vporigin.origin(res)
    lap = np.arange(0, L, 1.0)
    fr = np.array([A.spline_fraction(kn, AZ.route_point(sp, (x + O) % sp.main.L)) for x in lap])
    to_lap = lambda f: float(lap[int(np.argmin(np.abs(((fr - f + 0.5) % 1.0) - 0.5)))])   # noqa: E731
    rep["ends"] = []
    for typ in ("x_mode", "drs_act"):
        for z in zones_of(ml, typ):
            e = to_lap(float(z.get("End")))
            nxt = min(corners, key=lambda c: abs(((c["onset"] - e + L / 2) % L) - L / 2))
            d = ((e - nxt["onset"] + L / 2) % L) - L / 2
            row = {"zone": z.get("Name"), "end_m": round(e), "onset_m": round(nxt["onset"]), "end_after_onset_m": round(d)}
            if d < 0 and d > -100:
                z.set("End", f"{lap_to_frac(res, nxt['onset'] + XMODE_INTO_M):.5f}")
                row["moved_to_m"] = round((nxt["onset"] + XMODE_INTO_M) % L)
            rep["ends"].append(row)
    res[i_tm] = A.replace_data(res[i_tm], [bxml.encode_stream(tm)] + [f.data() for f in res[i_tm].fragments[1:]])
    return rep


# ------------------------------------------------------------------ 5 the safety car
def safety_car(res):
    from egoformats import bxml
    from kuwaitpkg import aigen as A
    from kuwaitpkg.assemble import pkg_bytes_fresh
    from kuwaitpkg.pkgfmt import Pkg, Val, get_path, to_jsonable
    K = A.ts_knots(bxml.parse(next(r for r in res if r.name == TS_NAME).fragments[0].data()))
    P = np.array(K["pit_1"])[:, [0, 2]]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]

    def frame(x, z):
        i = min(int(np.argmin(np.linalg.norm(P - [x, z], axis=1))), len(P) - 2)
        t = (P[i + 1] - P[i]) / np.linalg.norm(P[i + 1] - P[i])
        v = np.array([x, z]) - P[i]
        return s[i] + v @ t, t[0] * v[1] - t[1] * v[0]

    def point(sv, lat):
        i = min(int(np.searchsorted(s, sv)) - 1, len(P) - 2)
        t = (P[i + 1] - P[i]) / np.linalg.norm(P[i + 1] - P[i])
        nrm = np.array([-t[1], t[0]])
        return P[i] + t * (sv - s[i]) + nrm * lat, t
    tm = bxml.parse(next(r for r in res if r.name == TM_NAME).fragments[0].data())
    lim = [m for m in tm.root.find("MarkupList").elements() if m.get("SplineName") == "pit_1"
           and any(a.get("Type") == "pit_lim_on" for a in m.iter() if a.name == "Attribute")][0]
    Lp = s[-1]
    lim_end = float(lim.get("End")) * Lp
    boxes, sc = [], None
    for i, r in enumerate(res):
        if r.type != "WOInstances" or not re.search(r"-(vehicles|race-facilities)", r.name):
            continue
        pk = Pkg.parse(r.fragments[0].data())
        root = pk.root
        items = get_path(root, "items") or get_path(root, "instances")
        for it in items.items:
            j = to_jsonable(it)
            nm = str(j.get("name", ""))
            tf = j.get("overrides", {}).get("WorldObject", {}).get("transform")
            if tf is None:
                continue
            v = [float(x) for x in tf.split(" ", 1)[1].split(",")]
            if re.search(r"PitBox\d+$", nm):
                boxes.append(frame(v[12], v[14]))
            if nm.endswith("$safety_car") and "race-facilities" in r.name:
                sc = (i, it, v, pk)
    last = max(b[0] for b in boxes)
    lat = float(np.median([b[1] for b in boxes]))
    i, it, v, pk = sc
    old = frame(v[12], v[14])
    target = (last + lim_end) / 2
    rep = {"limiter_end_m": round(lim_end, 1), "last_box_m": round(last, 1), "boxes_lateral_m": round(lat, 2),
           "old": [round(old[0], 1), round(old[1], 2)], "new": [round(target, 1), round(lat, 2)]}
    if last < old[0] <= lim_end:
        rep["moved"] = False
        return rep
    (x, z), t = point(target, lat)
    # heading along the lane: the item's local +z along travel, as Pajko's own (its transform's third row)
    fwd = np.array([v[8], v[10]])
    sgn = 1.0 if fwd @ t >= 0 else -1.0
    tx, tz = t * sgn
    nv = [tz, 0, -tx, 0, 0, 1, 0, 0, tx, 0, tz, 0, x, v[13], z, 1]
    from kuwaitpkg.pkgfmt import set_path
    from egoformats.erp import Resource
    set_path(it, "overrides.WorldObject.transform", Val.mat4([float(q) for q in nv]))
    res[i] = Resource.like(res[i].name, res[i], [pkg_bytes_fresh(pk)] + [f.data() for f in res[i].fragments[1:]])
    chk = frame(nv[12], nv[14])
    rep["moved"] = True
    rep["check_new"] = [round(chk[0], 1), round(chk[1], 2)]
    return rep


def main(pkg, gd, out, report):
    from egoformats.erp import Erp
    import vporigin
    import drlfix
    pkg, out = Path(pkg), Path(out)
    man = json.loads((pkg / "manifest.json").read_text())
    e = Erp.read(pkg / f"{CODE}.erp")
    res = list(e.resources)
    from egoformats import bxml
    from kuwaitpkg import aigen as A
    L = A.load_spline(bxml.parse(next(r for r in res if r.type == "AISplineData").fragments[0].data())).main.L
    corners = corners_of(mclaren_top(res, L), L)      # lap metres from the timing line: BEFORE vporigin.install,
    vporigin.install(res)                              # which re-indexes the records by route distance for drlfix
    rep = {}
    res, rep["drl"] = drlfix.rebuild(res, TS_NAME, TM_NAME, AI_NAME, "maintrack")
    rep["gear"] = gear_zones(res, gd, braking_corners(str(pkg), gd))
    rep["drop_kmh_per_turn"] = DROPS
    rep["braking_onsets_m"] = [round(c["onset"]) for c in corners]
    rep["overtake_and_straight_mode"] = overtake_and_xmode(res, man, corners, L)
    rep["safety_car"] = "skipped"
    try:
        rep["safety_car"] = safety_car(res)
    except Exception as ex:                       # reported, never silently: the gate below fails on it
        rep["safety_car"] = f"ERROR {ex!r}"
    bad = []
    tm = bxml.parse(next(r for r in res if r.type == "TM").fragments[0].data()).root.find("MarkupList")
    for typ in ("drl", "suggested_gear"):
        bad += [f"{typ} {m.get('Name')} across the line" for m in zones_of(tm, typ) if float(m.get("Start")) > float(m.get("End"))]
    bad += [f"gear {z['turn']} {z['before_braking_m']} m before braking" for z in rep["gear"]["zones"]
            if z["before_braking_m"] < 120 and not z["handover"] and not z["cut_at_line"]]
    bad += [f"gear {z['turn']} zone {z['zone_m']} longer than 700 m or reversed" for z in rep["gear"]["zones"]
            if not 0 < (z["zone_m"][1] - z["zone_m"][0]) <= 700]
    bad += [f"{z['zone']} ends {z['end_after_onset_m']} m before braking" for z in rep["overtake_and_straight_mode"]["ends"]
            if z["end_after_onset_m"] < 0 and "moved_to_m" not in z]
    if not isinstance(rep["safety_car"], dict):
        bad.append(f"safety car: {rep['safety_car']}")
    rep["gate"] = bad or "PASS"
    Path(report).write_text(json.dumps(rep, indent=1, default=str))
    print(json.dumps(rep, indent=1, default=str)[:6000])
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(pkg, out, ignore=shutil.ignore_patterns("*.erp", "manifest.json"))
    o = Erp(e.version)
    o.resources = res
    o.write(out / f"{CODE}.erp")
    (out / "manifest.json").write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n")
    print("FAIL markup gate:" if bad else "PASS markup gate", bad or "")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:5]))

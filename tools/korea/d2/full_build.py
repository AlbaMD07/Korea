"""Copied from KMT portimao/full_build.py (Article 12) for Korea D2: d2common (Korea's names, EA's files from the user's game), the work folder W, EA's Bahrain AI tables from batch1/batch5. Otherwise unchanged: Portimao's method.
Portimao (Pajko 1.0.2, its own code portimao, copy slot zandvoort; EA's dormant Portimao rows), the KMT method:
EA's AI car model (the author's is the same generated one as his Sepang's); its own minimum-time racing line (reline:
SHRINK_M 1.5 m inside the asphalt edges, gamedata_asph from asphalt_cl.py), AI gates and brake lines moved onto it,
every pace record re-timed over it (grade included) with EA's braking by difficulty; the 2026 team gaps of the stock
tracks most like Portimao; then fb_kmt: worlds, levelled to the stock median, top speeds to stock.
TRACK_JSON = tracks/portimao.  Rounds: r0 (BRK_FILE=none, no neighbours.json) for brkcurve.py and similar.py."""
import dataclasses, json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import d2common as DC  # noqa: E402  (first: Korea's names, EA's files)
from d2common import W
import fb_korea as FB                                   # collision repack, worlds, level + top speed
from egoformats.erp import Erp
from kuwaitpkg import route6 as R6, reline as RL
_env = RL.car_envelope
def car_envelope(res):
    line_car, pace_car = _env(res)
    return line_car, dataclasses.replace(pace_car, brk=np.asarray(pace_car.brk) * FB.BRAKE_FACTOR)
RL.car_envelope = car_envelope

# Korea: Pajko numbers his pit-lane brake lines among the track's (ids 14-17 on pit gates 268-308), where KMT's
# reline takes every id under 900 as a track line and fails on the first pit gate ("268 is not in list"). Seat only
# the brake lines on the main route; the pit ones stay as they are (seat_brakes writes only the lines it seats).
_seat = RL.seat_brakes
def seat_brakes(doc, line):
    _ls = A.load_spline
    def main_only(d):
        sp = _ls(d)
        sp.brake = [(b, g) for b, g in sp.brake if g in sp.main.gates]
        return sp
    A.load_spline = main_only
    try:
        return _seat(doc, line)
    finally:
        A.load_spline = _ls
RL.seat_brakes = seat_brakes

# Korea (lesson 7): Pajko's gates fan round the T3 hairpin (gate 60's normal swings ~50 deg from its neighbours') and
# his racing limit there is 0.44 m inside his track limit, so reline's move_gates asserted on the solved line, which
# keeps 1.47 m of asphalt on the inside (its own normals). The kerb margin is margin3's to judge (the collision's
# surfaces), not the author's racing corridor: here a gate's racing limit is widened just enough to hold the line
# (0.05 m), never past its track limit; every widening is counted in reline_info's "racing_limits_widened".
import inspect, textwrap
_src = textwrap.dedent(inspect.getsource(RL.move_gates))
_old = '        assert lims["left_racing_limit"] < 0 < lims["right_racing_limit"], (gid, lims)\n'
_new = ('''        if not (lims["left_racing_limit"] < 0 < lims["right_racing_limit"]):
            for wp in g.find("waypoints").elements():
                t_ = wp.get("type")
                if t_ == "left_racing_limit" and lims[t_] >= 0:
                    wp.set("length", f"{max(-0.05, lims['left_track_limit'] + 0.01):.4f}")
                if t_ == "right_racing_limit" and lims[t_] <= 0:
                    wp.set("length", f"{min(0.05, lims['right_track_limit'] - 0.01):.4f}")
            WIDENED.append((gid, {k_: round(v_, 2) for k_, v_ in lims.items()}))
            lims = {wp.get("type"): float(wp.get("length")) for wp in g.find("waypoints").elements()}
            assert lims["left_track_limit"] < 0 < lims["right_track_limit"], (gid, lims)
            assert lims["left_racing_limit"] < 0 < lims["right_racing_limit"], (gid, lims)
''')
assert _old in _src
WIDENED = []
RL.WIDENED = WIDENED
exec(compile(_src.replace(_old, _new), RL.__file__, "exec"), RL.__dict__)
_build = RL.build
def _build_w(*a, **k):
    res, rep = _build(*a, **k)
    rep["racing_limits_widened"] = list(RL.WIDENED)
    return res, rep
RL.build = _build_w
# Portimao, like Istanbul Park and Sepang, has its author's corner zones (12) and brake lines (15), not KMT's generated one-corner-per-brake-line
# layout that route12.fix_corners rebuilds: keep the zones, seat the brake lines on the new line's apexes
import kuwaitpkg.route12 as R12
R12.fix_corners = lambda doc, before=4: (doc, {"kept": "author's corner zones"})


# ---- the grade (KMT's Istanbul round 2): Portimao climbs and drops ~40 m.  The pace re-time includes the grade:
# acceleration less g*sin(grade), braking plus it (only in the per-record re-time, not in the levelling
# against the stock tracks, which are timed flat).
G = 9.81
SLOPE = {}
_qs = RL.qs_batch
def qs_batch(k, ds, g, lam, vmax):
    sl = SLOPE.get("on") and SLOPE.get("sin")
    if sl is None or len(sl) != len(k):
        return _qs(k, ds, g, lam, vmax)
    R, N = len(lam), len(k)
    lam = lam[:, None]
    ak = np.maximum(np.abs(k), 1e-6)[None, :]
    lat = lambda v: np.interp(v, g.v, g.lat) * lam                          # noqa: E731
    vl = np.repeat(vmax[:, None], N, 1)
    for _ in range(30):
        vl = np.minimum(vmax[:, None], np.sqrt(lat(vl) / ak))
    v = vl.copy(); lam1 = lam[:, 0]
    bm = SLOPE.get("brk_mult")
    bm = bm if bm is not None and len(bm) == R else 1.0
    for _ in range(2):
        for i in range(N):
            j = (i + 1) % N; vi = v[:, i]
            la = np.interp(vi, g.v, g.lat) * lam1
            left = np.clip(1 - (vi ** 2 * abs(k[i]) / np.maximum(la, 1e-6)) ** 2, 0, 1)
            a = np.minimum(np.interp(vi, g.v, g.acc) * lam1 - G * sl[i], np.interp(vi, g.v, g.brk) * lam1 * np.sqrt(left))
            v[:, j] = np.minimum(v[:, j], np.sqrt(np.maximum(vi ** 2 + 2 * np.maximum(a, 0) * ds[i], 0)))
        for i in range(N - 1, -1, -1):
            j = (i + 1) % N; vj = v[:, j]
            la = np.interp(vj, g.v, g.lat) * lam1
            left = np.clip(1 - (vj ** 2 * abs(k[j]) / np.maximum(la, 1e-6)) ** 2, 0, 1)
            b = np.interp(vj, g.v, g.brk) * lam1 * bm * np.sqrt(left) + G * sl[i]
            v[:, i] = np.minimum(v[:, i], np.sqrt(vj ** 2 + 2 * np.maximum(b, 0.05) * ds[i]))
    return v
RL.qs_batch = qs_batch
import kuwaitpkg.aicalib as AC
from kuwaitpkg import aigen as A
_rt = AC._retime
import os
_BF = os.environ.get("BRK_FILE", "brkcurve_r0.json")
BRK = {} if _BF == "none" or not (W / _BF).exists() else json.loads((W / _BF).read_text())   # {"step,ers,mass": [EA median, Portimao r0]}


def brake_mult(recs):
    """Each record's braking capacity scaled by EA's hardest-50-m braking for its difficulty step, ERS mode and fuel
    load (median over the 25 stock tracks' McLaren 2026 records) over the r0 build's (brkcurve.py on the build made
    with no scaling).  EA's AI brakes harder as difficulty rises (23.7 -> 37.3 m/s2 from the lowest to the top step)."""
    diffs = sorted({round(r["head"][2], 3) for r in recs})
    out = []
    for r in recs:
        h = r["head"]
        st = min(diffs.index(round(h[2], 3)), 7)
        key = f"{st},{int(h[4])},{'heavy' if h[1] > 1.05 else 'light'}"
        if key not in BRK:
            key = f"{st},1,{'heavy' if h[1] > 1.05 else 'light'}"
        ea, sep = BRK.get(key, [1.0, 1.0])
        out.append(ea / sep if sep else 1.0)
    return np.array(out)


def _retime(job):
    SLOPE["on"] = True
    SLOPE["brk_mult"] = brake_mult(A.vpt_parse(job[0])[0]["recs"])
    try:
        return _rt(job)
    finally:
        SLOPE["on"] = False
AC._retime = _retime

def set_slope(sp):
    """sin(grade) at the re-time's nodes (aicalib.top_speed's: n = L / NODE_M along the route), from the AI gates'
    heights, smoothed over ~25 m."""
    from kuwaitpkg import corneratlas as CA
    from scipy.ndimage import gaussian_filter1d
    ln = CA.line_of(sp); L = ln["L"]; n = int(round(L / AC.NODE_M)); s_n = np.arange(n) * L / n
    y = np.array([sp.pos[g][1] for g in sp.main.gates]); rs = np.asarray(sp.main.s)
    h = np.interp(s_n, np.r_[rs, L], np.r_[y, y[0]])
    h = gaussian_filter1d(h, 25 / AC.NODE_M, mode="wrap")
    SLOPE["sin"] = np.gradient(h, L / n)
    print(f"grade at the re-time nodes: {100 * SLOPE['sin'].min():.1f}% .. {100 * SLOPE['sin'].max():.1f}%")


def _relax_bls(res):
    """reline checks the per-team brake settings' ids match the line's exactly; compare only the line's own ids."""
    from egoformats import bxml
    from kuwaitpkg import aigen as A
    sp = A.load_spline(bxml.parse(next(r for r in res if r.type == "AISplineData").fragments[0].data()))
    ids = {b for b, _ in sp.brake}
    _b = A.bls_ids
    A.bls_ids = lambda d: [i for i in _b(d) if i in ids]


EA_SRC = DC.BAH_AI                                         # EA's Bahrain AI tables, from the user's game (batch1, batch5)


EA_TYPES = ("AIAcceleration", "AIBraking", "AICornering", "AICruising", "AIThrottle", "AIVPChar", "ERSBoost")


def ea_acceleration(res):
    """1.1.1: the author's AI acceleration tables (generated, not EA's) left overtake mode adding 4 km/h where every
    stock track adds 9.5-27: each team's acceleration table became EA's (Bahrain's, as KMT and Autopolis carry).
    1.1.3: the rest of the author's AI car model is generated too: cornering 5.75 g at 250 km/h (EA's tables run
    5.05-5.47, Monaco the highest) and braking 5.8 g from 300 km/h (EA ~5.1).  The game draws the racing line's
    braking colours from it (the user, 5 Nov: the line "not showing me when to brake when I actually had to brake")
    and Portimao alone of the user's recorded tracks showed yellow flags at its slow corners every lap (128 flag
    changes; Istanbul, Autopolis and Losail none).  Every table of the car model is now EA's (Bahrain's):
    acceleration, braking, cornering, cruising, throttle, car characteristics and ERS boost.  The 2024 story cars
    have no EA source here and keep the author's."""
    src = {(r.type, r.name.split("/ai/")[1]): r for p in EA_SRC for r in Erp.read(p).resources if r.type in EA_TYPES and "/ai/" in r.name}
    from kuwaitpkg import aigen as A
    import collections
    n = collections.Counter()
    for i, r in enumerate(res):
        if r.type in EA_TYPES and "/ai/" in r.name:
            k = (r.type, r.name.split("/ai/")[1])
            if k in src:
                res[i] = A.replace_data(r, [f.data() for f in src[k[0], k[1]].fragments]); n[r.type] += 1
    print("AI car model from EA's:", dict(n))
    return res



TB_FILE = W / "neighbours.json"                          # similar.py's nearest stock tracks {track: distance}


def team_balance(res):
    """The 2026 team gaps from the stock tracks that drive most like Portimao (similar.py), before the levelling, so
    the field is levelled with McLaren where EA has it."""
    if not TB_FILE.exists():
        print("team balance: r0 (no neighbours yet)")
        return res
    from kuwaitpkg import teambalance as TB
    rep = {}
    res = TB.build(list(res), DC.TEAM_LAPS, rep, json.loads(TB_FILE.read_text()))
    (W / "teambalance.json").write_text(json.dumps(rep, indent=1, default=float))
    print("team balance:", rep.get("weights"))
    return res


def main():
    e = Erp.read(W / "package/korea.erp")
    e.resources = ea_acceleration(list(e.resources))
    trn = next(r for r in e.resources if r.type == "TRN~")
    (W / "trn_orig.bin").write_bytes(trn.fragments[0].data())
    mid = W / "relined.erp"                              # the re-lined track, kept between runs
    _relax_bls(e.resources)
    if mid.exists():
        e = Erp.read(mid)
    else:
        res, rep = RL.build(list(e.resources), W / "gamedata_asph", W / "trn_orig.bin", W / "line_cache.npz")
        (W / "reline_info.json").write_text(json.dumps(rep, indent=1, default=float))
        print(json.dumps({k: v for k, v in rep.items() if k != "pace"}, indent=1, default=float)[:3000])
        o = Erp(e.version); o.resources = res; o.write(mid)
        e = Erp.read(mid)
    from egoformats import bxml
    from kuwaitpkg import aigen as A
    set_slope(A.load_spline(bxml.parse(next(r for r in e.resources if r.type == "AISplineData").fragments[0].data())))
    e.resources = team_balance(e.resources)
    print("braking scale:", "EA by difficulty (brkcurve_r0.json)" if BRK else "none (r0)")
    FB.main(e)                                           # the rest, on these resources

if __name__ == "__main__":
    main()

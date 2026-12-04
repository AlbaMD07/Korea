"""K4's track markup, by EA's Bahrain (publish audit, 4 Dec 2026; Dubai lesson 134: each element is Bahrain's element of
that type, with Korea's positions):

  pitlane_exit_zone      Pajko's has no attribute (1.0.0 as shipped; the only attribute-less element of 171, Bahrain 0
                         of 168), so the game cannot read it: Bahrain's element, Korea's extent (the limiter's end to
                         the player pit trigger's end, Bahrain's rule)
  canned_event_wheel_lockup (maintrack)  Pajko's two sat after their corners (461-528 m, 31-98 m past T1's slowest
                         point; 1,942 m, 214 m past T3's), carried by lap fraction (constitution Article 10). Bahrain
                         has five, in its heaviest braking zones, 70-87 m long, ending 10-28 m before the slowest point:
                         Korea's five heavy stops (T1, T3, T4, T10, T15), each ending END_BEFORE_M before the slowest
                         point, LOCK_M long
  canned_event_wheel_lockup (pit_1)  Pajko's sat inside the limiter (0.389-0.419): Bahrain's rule, from the pit entry
                         zone's start over 81% of it, race_type Both (Dubai 134)
  ai_celebration / _cancel   missing (Bahrain has both: the winner's in-lap): Bahrain's, from 116 m before the timing
                         line (cancel 35 m before) to CELEB_END_M after it, ending before T1's braking

    python markup_k4.py <package dir> <out package dir> <report json>"""
import copy, json, shutil, sys
from pathlib import Path
import numpy as np
from egoformats.erp import Erp
from egoformats import bxml
from kuwaitpkg import aigen as A, aerozones as AZ

BAH = "/home/user/Korea/third_party_private/game/Dubai_game_files/batch2/2025_asset_groups/environment_package/tracks/bahrain/wep/bahrain_common.erp"
HEAVY = {"T1": 472, "T3": 1768, "T4": 2495, "T10": 3771, "T15": 4744}   # slowest point, route m (cue_check, K3)
END_BEFORE_M, LOCK_M = 20.0, 80.0
CELEB_START_M, CELEB_CANCEL_M, CELEB_END_M = -116.0, -35.0, 270.0            # lap m from the timing line
T1_HUMAN_BRAKE_ROUTE_M = 348.0


def elements(path):
    res = Erp.read(path).resources
    i = next(k for k, r in enumerate(res) if r.type == "TM")
    return res, i, bxml.parse(res[i].fragments[0].data())


def types(m):
    return [a.get("Type") for a in m.iter() if a.name == "Attribute"]


def f5(x):
    return f"{x % 1.0:.5f}"


def main(pkg, outp, repp):
    pkg, outp = Path(pkg), Path(outp)
    e = Erp.read(pkg / "korea.erp"); res = list(e.resources)
    i_tm = next(k for k, r in enumerate(res) if r.type == "TM")
    tm = bxml.parse(res[i_tm].fragments[0].data()); ml = tm.root.find("MarkupList")
    _, _, btm = elements(BAH); bml = btm.root.find("MarkupList")
    proto = {}
    for m in bml.elements():
        for t in types(m):
            proto.setdefault((t, m.get("SplineName")), m)
    sp = A.load_spline(bxml.parse(next(r for r in res if r.type == "AISplineData").fragments[0].data()))
    kn = A.ts_knots(bxml.parse(next(r for r in res if r.type == "TrackSpace").fragments[0].data()))
    main_kn = kn.get("maintrack") or kn["main"]
    import vporigin
    O = vporigin.origin(res); L = sp.main.L
    frac = lambda route_s: A.spline_fraction(main_kn, AZ.route_point(sp, route_s % L))   # noqa: E731
    rep = {"timing_line_route_m": round(O, 1)}
    els = ml.elements()
    by_name = {m.get("Name"): m for m in els}

    def place(new, name, start, end, spline):
        new.set("Name", name); new.set("Start", start); new.set("End", end); new.set("SplineName", spline)

    # 1 pitlane_exit_zone: Bahrain's element at Pajko's extent
    old = by_name["pitlane_exit_zone"]
    assert not types(old), "the pit exit zone has an attribute already"
    new = copy.deepcopy(proto[("pitlane_exit_zone", "pit_1")]); place(new, "pitlane_exit_zone", old.get("Start"), old.get("End"), "pit_1")
    ml.children[ml.children.index(old)] = new
    rep["pitlane_exit_zone"] = [old.get("Start"), old.get("End")]
    # 2 main-track lockups: Pajko's out, five at the heavy stops in
    lock_old = [m for m in ml.elements() if "canned_event_wheel_lockup" in types(m) and m.get("SplineName") == "maintrack"]
    at = ml.children.index(lock_old[0])
    rep["lockups_removed"] = [(m.get("Name"), m.get("Start"), m.get("End")) for m in lock_old]
    for m in lock_old:
        ml.children.remove(m)
    adds = []
    for k, (turn, slow) in enumerate(HEAVY.items(), 1):
        end = slow - END_BEFORE_M; start = end - LOCK_M
        new = copy.deepcopy(lock_old[0]); place(new, f"lockup_zone_{k:02d}", f5(frac(start)), f5(frac(end)), "maintrack")
        adds.append(new); rep.setdefault("lockups", []).append({"turn": turn, "route_m": [round(start), round(end)],
                                                                "fraction": [new.get("Start"), new.get("End")]})
    ml.children[at:at] = adds
    # 3 pit lockup: Bahrain's rule
    pl = by_name["lockup_zone_pit"]; ez = by_name["pitlane_entry_zone"]
    a, b = float(ez.get("Start")), float(ez.get("End"))
    new = copy.deepcopy(proto[("canned_event_wheel_lockup", "pit_1")])
    place(new, "lockup_zone_pit", f5(a), f5(a + 0.81 * (b - a)), "pit_1")
    ml.children[ml.children.index(pl)] = new
    rep["lockup_pit"] = {"was": [pl.get("Start"), pl.get("End")], "now": [new.get("Start"), new.get("End")],
                         "props": {p.get("Type"): p.get("Value") for p in new.iter() if p.name == "Property"}}
    # 4 AI celebration
    assert O + CELEB_END_M < T1_HUMAN_BRAKE_ROUTE_M, "the celebration would run into T1's braking"
    for t, nm, s0 in (("ai_celebration", "ai_override_celebration", CELEB_START_M),
                      ("ai_celebration_cancel", "ai_override_celebration_cancel", CELEB_CANCEL_M)):
        new = copy.deepcopy(proto[(t, "maintrack")]); place(new, nm, f5(frac(O + s0)), f5(frac(O + CELEB_END_M)), "maintrack")
        ml.children.append(new); rep[t] = [new.get("Start"), new.get("End")]
    res[i_tm] = A.replace_data(res[i_tm], [bxml.encode_stream(tm)] + [f.data() for f in res[i_tm].fragments[1:]])
    res[i_tm].update_hash()
    # check: every element has an attribute
    chk = bxml.parse(res[i_tm].fragments[0].data()).root.find("MarkupList").elements()
    empty = [m.get("Name") for m in chk if not types(m)]
    assert not empty, empty
    rep["elements"] = len(chk)
    if outp.exists():
        shutil.rmtree(outp)
    shutil.copytree(pkg, outp, ignore=shutil.ignore_patterns("*.erp"))
    o = Erp(e.version); o.resources = res; o.write(outp / "korea.erp")
    Path(repp).write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4])

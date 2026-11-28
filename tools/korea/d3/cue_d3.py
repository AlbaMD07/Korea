"""D3: the braking cue at Korea's heavy stops set from the user's own race (28 Nov, D2, difficulty 60, laps 2-5).

The user: "the red markers for the heavy braking zones are not optimal". Measured (tools/korea/audit/cue_race.py), the
user braked 14-37 m BEFORE the red at every heavy stop, lap after lap within ~5 m, and within -6..+14 m of the lap
simulation's human braking point. Against the user's confirmed Dubai verdicts (T1 about -7 m, T16 -17 m 'fine'), Korea's
reds sat 6-19 m later. Dubai's cue_auto (lessons 48-52) sets each corner from recordings in which the user brakes AT
the red; this race is not one, so the red now comes from Dubai's fitted rule (cue_check: 13.6 m held-out error) and the
target is the user's own median braking point (EARLY_M 0: the red where they brake).

    shift = (red_now - user_brake + EARLY_M) / RED_PER_M, rounded to 5 m (Dubai: RED_PER_M 0.85, DIAG2)

Applied with Dubai's cue_shift (unedited, Korea's corners): every unmoved corner's apex pinned (lesson 50), the generic
car moved with the teams (lesson 73). EXIT_RESTORE (lessons 62, 76) for shifts up to 25 m, so the green doesn't come
early and the hold stays short. Then brake_cap_korea (the car's limits, Dubai lesson 126's brake_cap idea), retable.
Gate: every unmoved apex at the unshifted speed (within 2 km/h), as cue_auto's.
    python cue_d3.py <D2 package dir> <cue_race.json> <out dir> <version>"""
import json, os, subprocess, sys
from pathlib import Path
import numpy as np
REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tools/korea/d2"))
import d2common  # noqa: F401
RED_PER_M, EARLY_M, MAX_SHIFT_M = 0.85, 0.0, 60.0
# EXIT_RESTORE off (0): with it, the held slowest speed ends at the unshifted slowest point, cue_check's rule reads the
# corner there and T1's and T16's reds didn't move, while the holds cost the AI 3% (D3's first try; Korea lesson 18)
RESTORE_MAX_M = float(os.environ.get("D3_RESTORE_MAX_M", "0"))
LEVEL_TO = 77.142          # the pace reference's top-step lap (D2): the shifts' time is given back with one factor
# the 2026 McLaren's slowest points (lap m from the timing line, D2's records) and the route m cue_check reports them at
CORNERS = {"T1": 500.0, "T3": 879.0, "T4": 2159.0, "T5": 2733.0, "T6": 2833.0, "T8": 3053.0, "T10": 3463.0,
           "T11": 3688.0, "T13": 4063.0, "T15": 4452.0, "T16": 4847.0}
ROUTE = {579: "T1", 960: "T3", 2239: "T4", 2794: "T5", 3135: "T8", 3545: "T10", 4145: "T13", 4534: "T15", 4929: "T16"}
# the user's 'heavy braking zones': entry 290-335 km/h, drops 110-240. T5 left out: its slowest point is 100 m before
# T6's and a 45 m shift moved the rule's red 34 m LATER (the two merge); its red was inside EA's band (-13 m), and the
# user's early braking there is the T5-T6 complex (D3's second try)
HEAVY = ("T1", "T3", "T4", "T15", "T16")


def top_lap(erp):
    from egoformats.erp import Erp
    from kuwaitpkg import aigen as A
    r = next(r for r in Erp.read(erp).resources if r.type == "VPTimes" and "f1_2026_vehicle_package/mclaren/" in r.name)
    return min(x["t"][-1] for x in A.vpt_parse(r.fragments[0].data())[0]["recs"]
               if abs(x["head"][6] - 1) < 1e-3 and x["head"][3] == 0 and x["head"][4] == 1)


def apex_speeds(erp, xs):
    from egoformats.erp import Erp
    from egoformats import bxml
    from kuwaitpkg import aigen as A
    res = Erp.read(erp).resources
    L = A.load_spline(bxml.parse(next(r for r in res if r.type == "AISplineData").fragments[0].data())).main.L
    r = next(r for r in res if r.type == "VPTimes" and "f1_2026_vehicle_package/mclaren/" in r.name)
    rec = next(x for x in A.vpt_parse(r.fragments[0].data())[0]["recs"]
               if abs(x["head"][2] - 1) < 1e-3 and x["head"][4] == 1 and abs(x["head"][6] - 1) < 1e-3 and x["head"][3] == 0)
    ds = L / (len(rec["t"]) - 1); v = ds / np.diff(rec["t"]) * 3.6
    return {k: float(np.min(v[max(0, int((x - 20) / ds)):int((x + 20) / ds)])) for k, x in xs.items()}


def main(pkg, race, out, version):
    pkg, out = Path(pkg), Path(out)
    rows = json.loads(Path(race).read_text())
    shifts, rep = {}, {}
    for r in rows:
        t = ROUTE.get(r["s_min"])
        if t not in HEAVY or r.get("you_brake_median") is None:
            continue
        sh = (r["red"] - r["you_brake_median"] + EARLY_M) / RED_PER_M
        sh = float(np.clip(5.0 * round(sh / 5.0), 0, MAX_SHIFT_M))
        shifts[t] = sh
        rep[t] = {"red_now_route_m": r["red"], "you_brake_route_m": round(r["you_brake_median"]), "human_sim_route_m": r["human"],
                  "shift_m": sh, "red_predicted_route_m": round(r["red"] - RED_PER_M * sh),
                  "lead_now": r["lead"], "lead_predicted": round(r["red"] - RED_PER_M * sh - r["human"])}
    print(json.dumps(rep, indent=1))
    sys.path.insert(0, "/home/user/Dubai-Autodrome/tools/dubai")
    os.environ["EXIT_RESTORE"] = ",".join(t for t, s in shifts.items() if 0 < s <= RESTORE_MAX_M)
    import importlib
    import cue_shift as CS
    importlib.reload(CS)
    CS.CORNERS = dict(CORNERS); CS.PROTECT = dict(CORNERS); CS.SHIFTS = {}
    shifted = out / "shifted"
    CS.main(str(pkg), str(shifted), "d3", *[f"{k}={v}" for k, v in shifts.items()])
    PY = sys.executable
    # the shifts brake earlier: give the time back with one factor on every record (Dubai lesson 76: G19f x1.0114 kept
    # the lap; ai_level.py skips fom_car, which keeps its own pace), then the car's limits again; twice if needed
    import ai_level as AL
    src = shifted
    for k in range(2):
        f = LEVEL_TO / top_lap(src / "korea.erp")
        rep_level = rep.setdefault("_level", []); rep_level.append(round(f, 5))
        AL.main(str(src), str(out / f"levelled{k}"), f)
        subprocess.run([PY, str(REPO / "tools/korea/d2/brake_cap_korea.py"), str(out / f"levelled{k}"), str(out / "package")], check=True)
        if abs(top_lap(out / "package/korea.erp") / LEVEL_TO - 1) < 0.001:
            break
        src = out / "package"
        if k == 0:
            import shutil
            shutil.rmtree(out / "capped0", ignore_errors=True); shutil.copytree(out / "package", out / "capped0"); src = out / "capped0"
    subprocess.run([PY, str(REPO / "tools/korea/d2/retable.py"), str(out / "package")], check=True)
    man = json.loads((out / "package/manifest.json").read_text()); man["version"] = version
    (out / "package/manifest.json").write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n")
    xs = {k: v for k, v in CORNERS.items() if not shifts.get(k)}
    before, after = apex_speeds(pkg / "korea.erp", xs), apex_speeds(out / "package/korea.erp", xs)
    bad = {k: (round(before[k]), round(after[k])) for k in xs if abs(before[k] - after[k]) > 2.0}
    res = {"shifts_m": shifts, "exit_restore": os.environ["EXIT_RESTORE"], "corners": rep,
           "unmoved_apex_kmh_before_after": {k: (round(before[k], 1), round(after[k], 1)) for k in xs}, "changed": bad}
    (out / "cue_d3.json").write_text(json.dumps(res, indent=1))
    print("FAIL: the AI's speed changed at unmoved corners", bad) if bad else print("PASS: every unmoved apex at the unshifted speed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:5]))

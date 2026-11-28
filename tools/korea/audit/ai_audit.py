"""Korea's AI against EA, from the package alone (constitution Part III step 4), without EA's AI library on disk.

    python ai_audit.py <track.erp> <out json>

Copies ea_audit.py's checks 1, 2, 5, 6, 7 and team gaps (KMT, unchanged maths); for 3 and 4 it compares against the EA
figures written in the reviews (stock pace 1.0025 / 1.0084; braking by step, Portimao's EA medians 23.7 -> 37.3) and,
for the AI level, against Dubai's committed EA data (data/ai_difficulty_ea.json, 28 tracks), with Korea's own McLaren
tables as the physics car (they read as EA's Bahrain family: grip.py). Adds spikes (one-sample steps > 40 km/h) and the
record shape spread (Dubai's method_audit idea: EA ~4.5%; one trace x a constant ~0%).
"""
import json, sys
from pathlib import Path
import numpy as np
from egoformats.erp import Erp
from egoformats import bxml
from kuwaitpkg import aigen as A, aicalib as AC, corneratlas as CA, reline as RL

KMT = Path(__file__).resolve().parents[3].parent / "kuwait-f1-mod"
DUBAI = Path(__file__).resolve().parents[3].parent / "Dubai-Autodrome"
out = {}
e = Erp.read(sys.argv[1]); res = list(e.resources)
sp = A.load_spline(bxml.parse(next(r for r in res if r.type == "AISplineData").fragments[0].data())); L = sp.main.L
out["route_m"] = L
mcl = Erp(); mcl.resources = [r for r in res if "/f1_2026_vehicle_package/mclaren/" in r.name]
lc, pc = RL.car_envelope([r for r in res if RL.REF_TEAM in r.name])

t = AC.top_speeds(mcl, L); g = (t[2] - t[1]) * 3.6
out["tops_kph"] = [round(x * 3.6, 1) for x in t]; out["overtake_gain_kph"] = round(g, 1)
print(f"1 tops {t[0]*3.6:.1f} / {t[1]*3.6:.1f} / {t[2]*3.6:.1f} km/h; gain {g:+.1f} (EA +9.5..+27, median 19.1)")

RL.REF_TEAM, _ref = "f1_2026_vehicle_package/mclaren/", RL.REF_TEAM
sets = RL._sets(res, "AIAcceleration"); RL.REF_TEAM = _ref
dry = [x for x in sets if x.get("weather_tyre") == "stri Dry" and x.get("grip") == "fp32 1" and x.get("fuel_map") in ("stri standard", None) and x.get("engine_efficiency") in ("fp32 1", None)]
vm = []
for em, xm in (("stri hotlap", "stri off"), ("stri medium", "stri off"), ("stri overtake", "stri active")):
    c = sorted([x for x in dry if x.get("ers_mode") == em and x.get("x_mode") == xm], key=lambda x: float(str(x.get("mass")).split()[-1]))
    vm.append(round(RL._f(c[0]["speedList"]).max() * 3.6, 1) if c else None)
out["accel_table_tops_kph"] = vm
print(f"2 acceleration tables {vm} (EA Bahrain 294.4 / 289.2 / 339.3, Spa 294.5 / 295.5 / 341.1)")

ml, tl = AC.model_laps(sp, lc, pc), AC.target_laps(mcl)
out["pace_target_over_model"] = [round(tl[0] / ml[0], 4), round(tl[2] / ml[2], 4)]
print(f"3 McLaren target/model {tl[0]/ml[0]:.4f} / {tl[2]/ml[2]:.4f} (stock median 1.0025 / 1.0084)")
laps = {}
for r in res:
    if r.type == "VPTimes" and "/f1_2026_vehicle_package/" in r.name and "fom_car" not in r.name:
        laps[r.name.split("/")[-2]] = np.median([x["t"][-1] for x in A.vpt_parse(r.fragments[0].data())[0]["recs"]])
med = np.median(list(laps.values()))
gaps = {k: round(100 * (v / med - 1), 2) for k, v in sorted(laps.items(), key=lambda kv: kv[1])}
out["team_gaps_pct"] = gaps
print("  team gaps %:", ", ".join(f"{k} {v:+.2f}" for k, v in gaps.items()), f"spread {max(gaps.values())-min(gaps.values()):.2f}")

recs = A.vpt_parse(next(r for r in mcl.resources if r.type == "VPTimes").fragments[0].data())[0]["recs"]
diffs = sorted({round(x["head"][2], 3) for x in recs}); hard = {}
for x in recs:
    h = x["head"]
    if h[3] != 0 or abs(h[6] - 1) > 1e-3 or int(h[4]) != 1: continue
    tt = np.asarray(x["t"])[None]; V = A._speeds(tt, L)[0][2:-3]; d = L / (tt.shape[1] - 1)
    n = max(1, int(round(50 / d))); v0, v1 = V[:-n], V[n:]; ok = v0 > 250 / 3.6
    if ok.any(): hard.setdefault(diffs.index(round(h[2], 3)), []).append(float(((v0 ** 2 - v1 ** 2) / 100)[ok].max()))
out["braking_by_step"] = {str(diffs[k]): round(float(np.median(v)), 1) for k, v in sorted(hard.items())}
print("4 braking by step (hardest 50 m above 250 km/h, m/s2):", out["braking_by_step"], "(EA medians 23.7 at the bottom -> 37.3-37.6 at the top)")

b, xs, spikes, nspk = [], [], 0, 0
for x in recs:
    tt = np.asarray(x["t"])[None]; V = A._speeds(tt, L)[0][2:-3]; d = L / (tt.shape[1] - 1)
    a = (V[1:] ** 2 - V[:-1] ** 2) / (2 * d)
    b.append((-a / np.maximum(np.interp(V[1:], pc.v, pc.brk), 1e-6)).max()); xs.append((a - np.interp(V[:-1], pc.v, pc.acc)).max())
out["record_braking_vs_model"] = {"median": round(float(np.median(b)), 2), "max": round(float(np.max(b)), 2)}
out["record_accel_excess"] = {"median": round(float(np.median(xs)), 1), "max": round(float(np.max(xs)), 1)}
print(f"5 per-record braking/model median {np.median(b):.2f} max {np.max(b):.2f} (EA 0.85-0.98); accel excess median {np.median(xs):+.1f} max {np.max(xs):+.1f} (EA +1..+3)")

# spikes and shape spread over every 2026 team's records
allspk, shapes = [], []
for r in res:
    if r.type != "VPTimes" or "fom_car" in r.name: continue
    rr = A.vpt_parse(r.fragments[0].data())[0]["recs"]
    for x in rr:
        tt = np.asarray(x["t"])[None]; V = A._speeds(tt, L)[0] * 3.6
        st = np.abs(np.diff(V[2:-3])).max(); allspk.append(st)
    if "/f1_2026_vehicle_package/mclaren/" in r.name:
        dry = [x for x in rr if x["head"][3] == 0 and abs(x["head"][6] - 1) < 1e-3]
        P = np.array([A._speeds(np.asarray(x["t"])[None], L)[0][2:-3] for x in dry])
        P = P / P.mean(axis=1, keepdims=True); shapes = float(np.median(P.std(axis=0)) * 100)
allspk = np.array(allspk)
out["spikes"] = {"records": int(len(allspk)), "over_40kph": int((allspk > 40).sum()), "max_step_kph": round(float(allspk.max()), 1)}
out["shape_spread_pct"] = round(shapes, 2)
print(f"  spikes: {out['spikes']}; McLaren dry shape spread {shapes:.2f}% (EA ~4.5%; one trace x constant ~0)")

ln = CA.line_of(sp); s = np.arange(0, ln["L"], 5.0); k = 1 / np.minimum(np.interp(s, ln["s"], ln["R"], period=ln["L"]), 1e5)
dk = np.abs(np.diff(np.r_[k, k[0]])); out["line_tv_per_km"] = round(float(dk.sum() / (ln["L"] / 1000)), 4); out["line_max_step"] = round(float(dk.max()), 4)
print(f"6 line TV {out['line_tv_per_km']} /km, max step {out['line_max_step']} (EA 0.063-0.30; 0.004-0.019)")

RATIOS = json.load(open(KMT / "tools/audit/community/sepang/pkgratio.json"))
def plaps(pk):
    per = {}
    for r in res:
        if r.type == "VPTimes" and f"/{pk}/" in r.name and "fom_car" not in r.name:
            rr = A.vpt_parse(r.fragments[0].data())[0]["recs"]; Ls = {}
            for x in rr:
                h = x["head"]
                if abs(h[6] - 1) > 1e-3 or h[3] != 0: continue
                Ls.setdefault((round(h[2], 3), int(h[4]), round(h[1], 2)), []).append(float(x["t"][-1]))
            e0 = min(q[1] for q in Ls); mm = max(q[2] for q in Ls)
            for q, v in Ls.items():
                if q[1] == e0 and q[2] == mm and q[0] > 0: per.setdefault(q[0], []).append(np.median(v))
    ds = sorted(per); return [np.median(per[d]) for d in ds]
ref = plaps("f1_2026_vehicle_package"); out["packages"] = {}
for pk, R in RATIOS.items():
    p = plaps(pk)
    if not p: continue
    r = [p[i] / ref[i] for i in range(min(len(p), len(ref)))]
    out["packages"][pk] = {"ours": [round(r[0], 3), round(r[-1], 3)], "ea": [round(R[0], 3), round(R[len(r) - 1], 3)]}
    print(f"7 {pk:40s} ours {r[0]:.3f}..{r[-1]:.3f}  EA {R[0]:.3f}..{R[len(r)-1]:.3f}")

# AI level against 28 EA tracks (Dubai's ai_difficulty maths, Korea's own McLaren tables as the physics car)
sys.path.insert(0, str(DUBAI / "tools/dubai"))
import stock_cue as SC, ai_difficulty as AD
car = SC.envelope(res, "f1_2026_vehicle_package/mclaren/")
tp, lt = AD.curve(res, car)
EA = json.load(open(DUBAI / "data/ai_difficulty_ea.json"))
top = [v["ratio"]["1.0"] for k, v in EA.items() if not k.endswith("_reverse") and "1.0" in v.get("ratio", {})]
out["ai_level"] = {"phys_s": round(tp, 2), "lap_s": lt, "ratio": {str(d): round(v / tp, 4) for d, v in lt.items()},
                   "ea_top_p10_p90": [round(float(np.percentile(top, 10)), 4), round(float(np.percentile(top, 90)), 4)]}
print("8 AI level: physics lap", round(tp, 2), "s; ratio", out["ai_level"]["ratio"], "EA top p10-p90", out["ai_level"]["ea_top_p10_p90"])
json.dump(out, open(sys.argv[2], "w"), indent=1)

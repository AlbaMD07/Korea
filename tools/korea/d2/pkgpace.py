"""Copied from KMT portimao/pkgpace.py (Article 12); Korea adds f1_2025_story_vehicle_package (its story cars). The difficulty_ratio it writes is the records' own steps, which Korea's 2026 table already holds (KMT lesson 20: not a lever moved).
Sepang 1.1.0, step 6: every car package's AI pace against the F1 2026 cars' as EA has it, and Sepang's own
difficulty-slider table (tracks.Track_N.ai_track_difficulties).

The author's packages all ran at one pace (F2 as fast as the 2026 F1 cars; F1 2025 3% slower).  EA's slider tables
give, on all 25 stock tracks, each package's lap at each difficulty step against the F1 2026 cars' (pkgratio.json:
median; F2 +9.5..+11.3%, F1 2025 -1.4..+0.2%, story +0.6..+2.3%).  Each package's records at a difficulty step are
scaled uniformly (where the AI brakes and turns, and its teams' gaps, unchanged) so its lap = the F1 2026 lap at the
same step x that ratio.  The slider table then lists, per package, its own record difficulties and its laps (ERS
mode 0, the heaviest mass: EA's own definition, checked on Bahrain, Brazil, Texas, Suzuka and Shanghai), the three
ballast steps at EA's median time and mass ratios."""
import json
import numpy as np
from kuwaitpkg import aigen as A, route6 as R6
PKGS = ("f1_2025_vehicle_package", "f1_2025_world_vehicle_package", "f1_2024_story_vehicle_package", "f1_2025_story_vehicle_package",
        "f2_2024_vehicle_package", "f2_2025_vehicle_package", "f2_2026_vehicle_package")
REF = "f1_2026_vehicle_package"


def _laps(blocks):
    L = {}
    for x in blocks[0]["recs"]:
        h = x["head"]
        if abs(h[6] - 1) > 1e-3 or h[3] != 0:
            continue
        L.setdefault((round(h[2], 3), int(h[4]), round(h[1], 2)), []).append(float(x["t"][-1]))
    diffs = sorted({k[0] for k in L}); e0 = min(k[1] for k in L); m = max(k[2] for k in L)
    return [d for d in diffs if d > 0], {d: float(np.median(L[(d, e0, m)])) for d in diffs if (d, e0, m) in L}


def _pkg_laps(res, pk):
    """Field-median lap per difficulty (ERS 0, heaviest) over the package's teams (fom/safety cars left out)."""
    per = {}
    for r in res:
        if r.type == "VPTimes" and f"/{pk}/" in r.name and "fom_car" not in r.name:
            diffs, lap = _laps(A.vpt_parse(r.fragments[0].data()))
            for d, v in lap.items():
                per.setdefault(d, []).append(v)
    diffs = sorted(d for d in per if d > 0)
    return diffs, {d: float(np.median(v)) for d, v in per.items()}


def build(res, ratios, stockdb, rep):
    res = list(res)
    rdiffs, rlap = _pkg_laps(res, REF)
    out = {"scale": {}, "table": {}}
    for pk in PKGS:
        diffs, lap = _pkg_laps(res, pk)
        if not diffs:
            continue
        R = ratios[pk]
        f = {}
        for k, d in enumerate(diffs):
            target = rlap[rdiffs[min(k, len(rdiffs) - 1)]] * R[k]
            f[d] = target / lap[d]
        f[0.0] = f[diffs[0]]
        for i, r in enumerate(res):
            if r.type != "VPTimes" or f"/{pk}/" not in r.name:
                continue
            blocks = A.vpt_parse(r.fragments[0].data())
            for x in blocks[0]["recs"]:
                x["t"] = np.asarray(x["t"], float) * f[min(f, key=lambda q: abs(q - round(x["head"][2], 3)))]
            res[i] = A.replace_data(r, [A.vpt_build(blocks)] + [y.data() for y in r.fragments[1:]])
        out["scale"][pk] = {str(d): round(v, 4) for d, v in f.items()}
    # the slider table, from the packages as they now are
    st = json.load(open(stockdb))
    stock = [t for t in ("abu_dhabi", "austria", "bahrain", "baku", "brazil", "catalunya", "hungaroring", "imola", "jeddah",
                         "las_vegas", "losail", "madrid", "melbourne", "mexico", "miami", "monaco", "montreal", "monza",
                         "shanghai", "silverstone", "singapore", "spa_francorchamps", "suzuka", "texas", "zandvoort")]
    P = "ai_track_difficulties.%s."
    def arr(t, pk, f):
        v = st[t]["track"].get(P % pk + f)
        return np.array([float(x) for x in str(v).split(",")]) if v else None
    for pk in (REF,) + PKGS:
        diffs, lap = _pkg_laps(res, pk)
        if not diffs:
            continue
        tl, ml = [], []
        for t in stock:
            a, m = arr(t, pk, "time"), arr(t, pk, "mass_ratio")
            if a is not None and len(a) == 10 and a[0] < 119:
                tl.append(a[7:] / a[6]); ml.append(m)
        tail = np.median(tl, 0); mass = np.median(ml, 0)
        times = [lap[d] for d in diffs] + [lap[diffs[-1]] * x for x in tail]
        ratio = diffs + [1.0] * 3
        out["table"][pk] = {"difficulty_ratio": ",".join(f"{x:g}" for x in ratio),
                            "time": ",".join(f"{x:.3f}" for x in times),
                            "mass_ratio": ",".join(f"{x:g}" for x in np.round(mass, 6))}
    rep["package_pace"] = out
    return res

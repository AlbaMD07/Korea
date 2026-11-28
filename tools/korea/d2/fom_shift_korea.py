"""The generic car's (fom_car) braking onset brought to the McLaren's where it is late beyond EA's own spread (Aragón's
fom_gate measure: where the median record falls 10 km/h below its top before a 30 km/h corner; EA's Bahrain: fom
within 0, +5, -5 m of McLaren, gate 15 m). Korea D2: T1 +20 m and T4 +20..+25 m late. Each late corner (> 10 m) is
moved earlier by its lateness (5 m steps), its slowest point and speed kept (Dubai brake_lead's idea, lesson 109;
a first try with cue_shift's whole-corner warp moved the apex too: fom 1.13x McLaren's corner speed), never faster than
its own record, the acceleration cap kept, on every fom_car record of the package.
    python fom_shift_korea.py <package dir> <out package dir>"""
import json, os, shutil, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import d2common  # noqa: F401
sys.path.insert(0, "/home/user/Dubai-Autodrome/tools/dubai")
import cue_shift as CS
from scipy.ndimage import median_filter
from egoformats.erp import Erp
from egoformats import bxml
from kuwaitpkg import aigen as A, reline as RL
DROP_KPH, LATE_M = 30.0, 10.0
PACKAGES = ("f1_2026_vehicle_package", "f1_2025_vehicle_package")


def profile(res, key, L):
    r = next(r for r in res if r.type == "VPTimes" and key in r.name)
    R = [x for x in A.vpt_parse(r.fragments[0].data())[0]["recs"] if abs(x["head"][6] - 1) < 1e-3]
    return median_filter(np.median(A._speeds(np.array([x["t"] for x in R]), L), 0) * 3.6, 3, mode="wrap")


def late(res, pk, L):
    vs, vm = profile(res, f"{pk}/fom_car/", L), profile(res, f"{pk}/mclaren/", L)
    n = len(vm); ds = L / n; out = {}
    mins = [i for i in range(n) if vm[i] == min(vm[(i + j) % n] for j in range(-12, 13)) and vm[i] < 0.9 * vm.max()]
    for i in mins:
        j = i
        while vm[(j - 1) % n] > vm[j % n]:
            j -= 1
        if vm[j % n] - vm[i] < DROP_KPH:
            continue
        def on(v):
            top = max(v[k % n] for k in range(j - 3, j + 4)); k = j - 3
            while v[k % n] > top - 10 and k < i:
                k += 1
            return k * ds
        out[f"c{int(round(i * ds))}"] = (i * ds, on(vs) - on(vm), on(vs))
    return out


def onset_field(x, L, lt, shifts, ramp=250.0):
    """Dubai brake_lead's idea (lesson 109): a braking zone stretched earlier, its slowest point kept. Per late corner:
    the shift is d at the old onset o, 0 at the corner's slowest point a (linear between: the apex and its speed stay)
    and 0 again RAMP m before o (cosine-eased). Corners in timing-line metres (x of the records)."""
    f = np.zeros_like(x)
    for c, d in shifts.items():
        a, late_m = lt[c][0], lt[c][1]
        o = a - (a - (lt[c][2] if len(lt[c]) > 2 else a - 150.0))       # the fom onset (lap m)
        o = lt[c][2]
        u = (x - o + L / 2) % L - L / 2                              # position relative to the onset
        span = (a - o) % L
        g = np.where((u <= 0) & (u > -ramp), d * 0.5 * (1 + np.cos(np.pi * u / ramp)), 0.0)
        g = np.where((u > 0) & (u < span), d * (1 - u / span), g)
        f = np.maximum(f, g)
    return f


def main(pkg, out):
    e = Erp.read(Path(pkg) / "korea.erp"); res = e.resources
    L = A.load_spline(bxml.parse(next(r for r in res if r.type == "AISplineData").fragments[0].data())).main.L
    CAR = RL.car_envelope([r for r in res if RL.REF_TEAM in r.name])[1]
    rep = {}
    for pk in PACKAGES:
        lt = late(res, pk, L)
        shifts = {c: 5.0 * round(d / 5.0) for c, (x, d, o) in lt.items() if d > LATE_M}
        # Korea (lesson 8): where this measure and Aragon's fom_gate disagree, fom_gate's is EA's (Delhi lesson 14);
        # FOM_FORCE='{"pk": {"c2589": 25}}' shifts a corner by fom_gate's lateness (lt keys of this package)
        for c, d in json.loads(os.environ.get("FOM_FORCE", "{}")).get(pk, {}).items():
            if c in lt:
                shifts[c] = float(d)
        rep[pk] = {"late_m": {c: round(d) for c, (x, d, o) in lt.items()}, "shift_m": shifts}
        if not shifts:
            continue
        for i, r in enumerate(res):
            if r.type != "VPTimes" or f"{pk}/fom_car/" not in r.name:
                continue
            B = A.vpt_parse(r.fragments[0].data())
            for rec in B[0]["recs"]:
                t = rec["t"]; ds = L / (len(t) - 1)
                v = ds / np.maximum(np.diff(t), 1e-4); x = (np.arange(len(v)) + 0.5) * ds
                v2 = np.interp(x + onset_field(x, L, lt, shifts), x, v)
                v2 = np.minimum(v2, v)                                # never faster than its own record anywhere
                for j in range(len(v2) - 1):
                    lim = np.sqrt(v2[j] ** 2 + 2 * (float(np.interp(v2[j], CAR.v, CAR.acc)) + CS.ACC_MARGIN) * ds)
                    if v2[j + 1] > lim:
                        v2[j + 1] = lim
                rec["t"] = np.concatenate([[0.0], np.cumsum(ds / v2)])
            res[i] = A.replace_data(r, [A.vpt_build(B)] + [f.data() for f in r.fragments[1:]])
        rep[pk]["after_m"] = {c: round(d) for c, (x, d, o) in late(res, pk, L).items()}
    out = Path(out)
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(pkg, out, ignore=shutil.ignore_patterns("*.erp"))
    o = Erp(e.version); o.resources = res; o.write(out / "korea.erp")
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:3])

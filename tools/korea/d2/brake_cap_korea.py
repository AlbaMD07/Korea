"""Every AI pace record's braking capped at the car's braking limit (Dubai lesson 56: a record braking beyond the car
is a corner the AI cannot make in a race; its t6fix capped the records over the stretch within the car's limit). D2:
620 of 35,136 F1 records brake past the limit, all into T3 (route 750-800 m), at most 1.20x (1.0.2: ~16,000 records
at a dozen places, up to 1.52x). A backward pass from each slowest point lowers the speed before it until braking is
within LIMIT x the car's table (the lint's own car, KMT reline.car_envelope's pace car): the slowest point and its
speed stay; braking starts a little earlier. A forward pass caps acceleration at the car's table + 3 m/s2 (EA's records' edge). Only main-block samples that
break a limit change.
    python brake_cap_korea.py <package dir> <out package dir>"""
import json, shutil, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import d2common  # noqa: F401
from egoformats.erp import Erp
from egoformats import bxml
from kuwaitpkg import aigen as A, reline as RL
LIMIT = 0.99
ACC_EXCESS = 3.0          # m/s2 over the car's table: EA's own records run +1..+3 (KMT ea_audit check 5)


def main(pkg, out):
    e = Erp.read(Path(pkg) / "korea.erp"); res = e.resources
    sp = A.load_spline(bxml.parse(next(r for r in res if r.type == "AISplineData").fragments[0].data())); L = sp.main.L
    lc, pc = RL.car_envelope([r for r in res if RL.REF_TEAM in r.name])
    rep = {"records_changed": 0, "files": 0, "max_lap_change_s": 0.0}
    for i, r in enumerate(res):
        if r.type != "VPTimes":
            continue
        B = A.vpt_parse(r.fragments[0].data()); ch = False
        for x in B[0]["recs"]:
            t = np.asarray(x["t"], float); n = len(t); ds = L / (n - 1)
            v = ds / np.maximum(np.diff(t), 1e-6)                    # interval speeds (m/s)
            v2 = v.copy()
            for j in range(len(v2) - 2, 1, -1):                     # backward: braking into j+1 within the limit
                lim = np.sqrt(v2[j + 1] ** 2 + 2 * LIMIT * float(np.interp(v2[j + 1], pc.v, pc.brk)) * ds)
                if v2[j] > lim:
                    v2[j] = lim
            for j in range(1, len(v2) - 1):                         # forward: acceleration within the car + ACC_EXCESS
                lim = np.sqrt(v2[j] ** 2 + 2 * (float(np.interp(v2[j], pc.v, pc.acc)) + ACC_EXCESS) * ds)
                if v2[j + 1] > lim:
                    v2[j + 1] = lim
            if np.any(v2 < v - 1e-9):
                t2 = np.concatenate([[0.0], np.cumsum(ds / v2)])
                rep["max_lap_change_s"] = max(rep["max_lap_change_s"], float(t2[-1] - t[-1]))
                x["t"] = t2; ch = True; rep["records_changed"] += 1
        if ch:
            res[i] = A.replace_data(r, [A.vpt_build(B)] + [f.data() for f in r.fragments[1:]]); rep["files"] += 1
    out = Path(out)
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(pkg, out, ignore=shutil.ignore_patterns("*.erp"))
    o = Erp(e.version); o.resources = res; o.write(out / "korea.erp")
    rep["max_lap_change_s"] = round(rep["max_lap_change_s"], 3)
    print(json.dumps(rep))


if __name__ == "__main__":
    main(*sys.argv[1:3])

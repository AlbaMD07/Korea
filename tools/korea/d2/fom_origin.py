"""The generic car's (fom_car) pace records laid out from the timing line (Aragón lesson 48; its tools/aragon/pace/
ar_build.py fom_origin, copied unedited in its body: Article 12). KMT's reline re-times every folder over the new line
from the AI route's gate 0 and the Portimão re-time from the line skips fom_car, so Korea's fom_car sat 70 m late at
every corner (570 against McLaren's 500 m at T1; 949 against 879 at T3).
    python fom_origin.py <package dir>   (in place)"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import d2common  # noqa: F401
from egoformats.erp import Erp
from egoformats import bxml
from kuwaitpkg import aigen as A
from kuwaitpkg.pkgfmt import Pkg
from kuwaitpkg.assemble import pkg_bytes_fresh
import vporigin


def fom_origin(res, O, L):
    out = {}
    folders = {}
    for j, r in enumerate(res):
        if "/fom_car/" in r.name:
            folders.setdefault(r.name.rsplit("/", 1)[0], {})[r.type] = j
    for fo, idx in folders.items():
        if "VPTimes" not in idx:
            continue
        r = res[idx["VPTimes"]]
        old = r.fragments[0].data()
        blocks = A.vpt_parse(old)
        for rec in blocks[0]["recs"]:
            t = np.asarray(rec["t"], float)
            dt = np.diff(t)
            dt[0], dt[-1] = dt[1], dt[-2]
            t = np.concatenate([[0.0], np.cumsum(dt)]) * (t[-1] / dt.sum())
            n = len(t)
            x = np.arange(n) * L / (n - 1)
            T = t[-1]
            xe = np.concatenate([x[:-1] - L, x, x[1:] + L])
            te = np.concatenate([t[:-1] - T, t, t[1:] + T])
            rec["t"] = np.interp(x + O, xe, te) - np.interp(O, xe, te)
        new = A.vpt_build(blocks)
        res[idx["VPTimes"]] = A.replace_data(r, [new] + [f.data() for f in r.fragments[1:]])
        tauO, tauN = A.ref_progress_time(old), A.ref_progress_time(new)
        for typ, lk, sk in (("ERSUseGran", "ers_mode_list", "ers_use_samples"), ("FuelBurnGran", "fuel_mix_list", "fuel_burn_samples")):
            if typ in idx:
                p = Pkg.parse(res[idx[typ]].fragments[0].data()); A.granular_warp(p, lk, sk, tauO, tauN)
                res[idx[typ]] = A.replace_data(res[idx[typ]], [pkg_bytes_fresh(p)])
        out[fo.split("/ai/")[-1]] = {"shift_m": round(O, 1), "records": len(blocks[0]["recs"])}
    print(f"fom_car records laid out from the timing line ({O:.1f} m): {out}")
    return out


if __name__ == "__main__":
    pk = Path(sys.argv[1]) / "korea.erp"
    e = Erp.read(pk); res = list(e.resources)
    sp = A.load_spline(bxml.parse(next(r for r in res if r.type == "AISplineData").fragments[0].data()))
    fom_origin(res, vporigin.origin(res), sp.main.L)
    o = Erp(e.version); o.resources = res; o.write(pk)

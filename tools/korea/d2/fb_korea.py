"""Copied from KMT portimao/fb_kmt.py (Article 12) for Korea D2: W from d2common, korea.erp; no worlds added (D1 has all 12). Otherwise unchanged: level to the stock median, re-time with stock top speeds, from the timing line.
Portimao fixes in the .erp: the three missing worlds (classic, f1_previous_story, f2_previous), AI levelled +
re-timed.  The collision (599 cells) is the author's.  Run with TRACK_JSON = tracks/portimao/track.json."""

import dataclasses
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from egoformats.erp import Erp, Fragment
from egoformats.trn import TrackCollision
from egoformats import bxml
from kuwaitpkg import aigen as A, aicalib as AC, corneratlas as CA, reline as RL, allworlds as AW, collision as C
from kuwaitpkg.assemble import pkg_bytes_fresh
from kuwaitpkg.pkgfmt import Pkg
from d2common import W
# the car model brakes ~15% harder than EA's own AI records (hardest 50 m from >250 km/h: 33.3 vs 28.9
# m/s2 on six stock tracks); 0.85 matches them (29.2).  At full braking the re-timed Istanbul Park braked into T1
# 326 -> 123 km/h in 130 m and the AI ran straight on (user video, 3 Nov).
BRAKE_FACTOR = 0.85
OUT = W / "fixed" / "package" / "korea.erp"


def repack(data: bytes) -> tuple[bytes, dict]:
    C.MAX_CELL_TRIS, C.MAX_CELL_VERTS, C.MAX_CELL_INDEX = 1500, 1000, 1000
    tc = TrackCollision.parse(data)
    P, ids, _ = tc.all_triangles(); P = np.asarray(P, float); ids = np.asarray(ids).astype(str)
    lo = P.reshape(-1, 3).min(0).astype(np.float32) - np.float32(C.BBOX_PAD)
    hi = P.reshape(-1, 3).max(0).astype(np.float32) + np.float32(C.BBOX_PAD)
    rep = {}
    pend = C.partition(P, ids, lo[[0, 2]].astype(float), hi[[0, 2]].astype(float), rep, clip=False)
    cells = {C.path_to_name(p.path): p.cell for p in pend}
    C.set_edge_flags(list(cells.values()))
    out = TrackCollision(tc.sign, cells, tc.jpak_tail).to_bytes()
    chk = TrackCollision.parse(out)
    P2, ids2, _ = chk.all_triangles()
    # Portimao's collision holds 7 zero-area triangles (5 DDT+, 2 GRS+); the packer drops those and only those
    ar = 0.5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
    keep = ar >= 1e-9
    assert len(P2) == int(keep.sum()) and sorted(map(str, ids2)) == sorted(ids[keep].tolist())
    assert len(chk.cells) <= C.MAX_CELLS
    return out, {"zero_area_dropped": int((~keep).sum()), "cells_before": len(tc.cells), "cells_after": len(chk.cells), "triangles": len(P2),
                 "max_cell_triangles": max(len(c.triangles) for c in chk.cells.values()),
                 "max_cell_vertices": max(len(c.vertices) for c in chk.cells.values())}


def main(e=None):
    e = e or Erp.read(W / "package/korea.erp")
    res = list(e.resources)
    rep = {}
    # 4. worlds
    rep["worlds_added"] = "none: D1 added them (build_d1.py)"
    rep["rehashed"] = []
    for r in res:                                        # the three menu flags: stale checksums
        if r.content_md5() != r.md5:
            r.update_hash(); rep["rehashed"].append(r.name.rsplit("/", 1)[1])
    # 2. AI: level to the stock median (aicalib.build), then re-time with stock top speeds (aicalib.top_speed)
    sp = A.load_spline(bxml.parse(next(r for r in res if r.type == "AISplineData").fragments[0].data()))
    lc, pc = RL.car_envelope([r for r in res if RL.REF_TEAM in r.name])
    stock = {0: [], 2: []}
    for d in sorted(p for p in AC.LIBRARY.iterdir() if p.is_dir()):
        try:
            s2, m2 = CA.load_track(d, d.name)
        except Exception:  # noqa: BLE001
            continue
        ml2, tl2 = AC.model_laps(s2, lc, pc), AC.target_laps(m2)
        for k in (0, 2):
            stock[k].append(tl2[k] / ml2[k])
    stock = {k: float(np.median(v)) for k, v in stock.items()}
    mcl = lambda: [r for r in res if "/f1_2026_vehicle_package/mclaren/" in r.name]  # noqa: E731
    m = Erp(); m.resources = mcl()
    ml, tl = AC.model_laps(sp, lc, pc), AC.target_laps(m)
    ours = {k: tl[k] / ml[k] for k in (0, 2)}
    f = {k: stock[k] / ours[k] for k in (0, 2)}; f[1] = (f[0] + f[2]) / 2
    rep["level"] = {"stock_ratio": stock, "ratio_before": ours, "scale": f}
    for j, r in enumerate(res):
        if r.type != "VPTimes" or "/fom_car/" in r.name:
            continue
        blocks = A.vpt_parse(r.fragments[0].data())
        for rec in blocks[0]["recs"]:
            rec["t"] = np.asarray(rec["t"], float) * f.get(int(rec["head"][4]), f[1])
        res[j] = A.replace_data(r, [A.vpt_build(blocks)] + [x.data() for x in r.fragments[1:]])
    m.resources = mcl()
    pc = dataclasses.replace(pc, brk=np.asarray(pc.brk) * BRAKE_FACTOR)
    tops_stock = AC.stock_tops(AC.LIBRARY); tops = AC.top_speeds(m, sp.main.L)
    g = {k: tops_stock[k] / tops[k] for k in (0, 1, 2)}
    rep["top_kph_before"] = {k: round(v * 3.6, 1) for k, v in tops.items()}
    ln = CA.line_of(sp); L = ln["L"]; n = int(round(L / AC.NODE_M)); s_n = np.arange(n) * L / n
    import vporigin                                  # EA's convention: samples from the timing line
    O_LINE = vporigin.origin(res); rep["vp_origin_m"] = round(O_LINE, 1)
    print(f"pace records from the timing line: {O_LINE:.1f} m past gate 0")
    R = np.interp(s_n, ln["s"], ln["R"], period=L)
    line = {"k": 1 / np.minimum(R, 1e5), "seg": np.full(n, L / n), "L_route_old": L}
    folders = {}
    for j, r in enumerate(res):
        folders.setdefault(r.name.rsplit("/", 1)[0], {})[r.type] = j
    jobs = {fo: idx for fo, idx in folders.items() if "VPTimes" in idx and not fo.endswith("/fom_car")}
    with ProcessPoolExecutor(4) as ex:
        done = dict(zip(jobs, ex.map(AC._retime, [(res[idx["VPTimes"]].fragments[0].data(), line, (s_n - O_LINE) % L, L, pc, g)
                                                  for idx in jobs.values()])))
    rep["retime"] = {}
    for fo, idx in jobs.items():
        old = res[idx["VPTimes"]].fragments[0].data(); newv, info = done[fo]
        r = res[idx["VPTimes"]]
        res[idx["VPTimes"]] = A.replace_data(r, [newv] + [x.data() for x in r.fragments[1:]])
        tauO, tauN = A.ref_progress_time(old), A.ref_progress_time(newv)
        for typ, lk, sk in (("ERSUseGran", "ers_mode_list", "ers_use_samples"), ("FuelBurnGran", "fuel_mix_list", "fuel_burn_samples")):
            if typ in idx:
                p = Pkg.parse(res[idx[typ]].fragments[0].data()); A.granular_warp(p, lk, sk, tauO, tauN)
                res[idx[typ]] = A.replace_data(res[idx[typ]], [pkg_bytes_fresh(p)])
        rep["retime"][fo.split("/ai/")[-1]] = info
    m.resources = mcl()
    tl2 = AC.target_laps(m)
    rep["ratio_after"] = {k: round(tl2[k] / ml[k], 4) for k in (0, 2)}
    rep["top_kph_after"] = {k: round(v * 3.6, 1) for k, v in AC.top_speeds(m, sp.main.L).items()}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    o = Erp(e.version); o.resources = res; o.write(OUT)
    (W / "fixed" / "fix_info.json").write_text(json.dumps(rep, indent=1, default=float))
    print(json.dumps({k: v for k, v in rep.items() if k != "retime"}, indent=1, default=float))
    print(len(rep["retime"]), "folders re-timed")


if __name__ == "__main__":
    main()

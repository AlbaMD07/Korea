"""Korea's collision re-celled under the game's cell limit, every triangle unchanged (KMT H41: past ~1,024 cells the
game drops the rest and a car falls through; Pajko's 1.0.0 has 1,115, and the 91 past 1,024 are on the track).

    python recell.py <korea.erp in> <korea.erp out> <report json>

KMT's packer (kuwaitpkg.collision.partition, unedited; fb_*.repack's set-up, as KMT's Autopolis 1,065 -> 894 and
Mugello 1,118 -> 858 fixes) with one setting changed: a leaf may list up to 72 triangles at every level
(LEAF_MAX_TRIS; EA's Bahrain 57), inside the 82 Pajko's own collision carries (744 of his leaves are over 57). KMT's
default settings give 1,073-1,133 cells here: his cells are vertex-bound. Where triangles stack on one spot, splitting
cannot shrink a leaf (the packer's own behaviour at any setting: 175 here, the same at 57); a leaf count is one byte.
Checked: the same triangles with the same surface ids (zero-area ones aside), cells <= 1,000, every leaf <= 255, no
cell deeper than Pajko's deepest.
"""
import json, sys
import numpy as np
import terrain_compat  # noqa: F401
from egoformats.erp import Erp, Fragment
from egoformats.trn import TrackCollision
from kuwaitpkg import collision as C

import os
LEAF = 72          # leaf setting: 1,115 -> 829 cells (57, KMT's default: 1,133; 64: 954; 72: 829; 82: 704)
TRY = int(os.environ.get("RECELL_LEAF", LEAF))


def recell(data):
    tc = TrackCollision.parse(data)
    depth0 = max(n.count("_") - 1 for n in tc.cells)
    C.LEAF_MAX_TRIS = TRY
    C.MAX_CELL_TRIS, C.MAX_CELL_VERTS, C.MAX_CELL_INDEX = 1050, 1000, 1000
    P, ids, _ = tc.all_triangles(); P = np.asarray(P, float); ids = np.asarray(ids).astype(str)
    lo = P.reshape(-1, 3).min(0).astype(np.float32) - np.float32(C.BBOX_PAD)
    hi = P.reshape(-1, 3).max(0).astype(np.float32) + np.float32(C.BBOX_PAD)
    rep = {}
    pend = C.partition(P, ids, lo[[0, 2]].astype(float), hi[[0, 2]].astype(float), rep, clip=False)
    cells = {C.path_to_name(p.path): p.cell for p in pend}
    C.set_edge_flags(list(cells.values()))
    out = TrackCollision(tc.sign, cells, tc.jpak_tail).to_bytes()
    chk = TrackCollision.parse(out)
    P2, ids2, _ = chk.all_triangles(); P2 = np.asarray(P2, float)
    ar = 0.5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
    keep = ar >= 1e-9
    key = lambda Q, I: sorted(zip(np.round(np.sort(Q.reshape(len(Q), -1), 1), 4).tolist(), map(str, I)))
    same = key(P[keep], ids[keep]) == key(P2, np.asarray(ids2).astype(str))
    lv = max(len(lf.tris) for c in chk.cells.values() for lf in c.leaves.values())
    depth = max(n.count("_") - 1 for n in chk.cells)
    r = {"cells_before": len(tc.cells), "cells_after": len(chk.cells), "triangles": len(P2),
         "zero_area_dropped": int((~keep).sum()), "same_triangles_and_surfaces": same, "max_leaf": lv,
         "depth_before": depth0, "depth_after": depth, "packer": {k: (v if isinstance(v, int) else len(v)) for k, v in rep.items()}}
    if not same or len(chk.cells) > C.MAX_CELLS or lv > 255 or depth > depth0:
        raise SystemExit(f"recell failed its checks: {r}")
    return out, r


def main(src, dst, repp):
    e = Erp.read(src)
    r = next(x for x in e.resources if x.type == "TRN~")
    out, rep = recell(r.fragments[0].data())
    r.fragments[0].set_data(out)
    r.update_hash()
    e.write(dst)
    json.dump(rep, open(repp, "w"), indent=1)
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4])

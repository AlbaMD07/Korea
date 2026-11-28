"""Grid side and pit side from a package's own placements (KMT H98: a copy donor's PoleOnRight / pitMirrored are the
donor's, not the track's). For GridSlot1 and GridSlot2, and for the pit boxes, the lateral offset from the track-space
main spline, sign by the 2D cross product of the travel direction (x, z) with the offset. The sign's meaning (left or
right of the driver) is calibrated on EA's Bahrain against its database row (PoleOnRight, pitMirrored).
    python sides.py <erp with trackspace> [<erp with the vehicles layer> ...]"""
import re, sys
import numpy as np
from egoformats.erp import Erp
from egoformats import bxml
from kuwaitpkg import aigen as A
from kuwaitpkg.pkgfmt import Pkg, get_path, to_jsonable
res = [r for p in sys.argv[1:] for r in Erp.read(p).resources]
ts = next(r for r in res if r.name.endswith("_ai_track.trackspacespline") and r.type == "TrackSpace")
K = A.ts_knots(bxml.parse(ts.fragments[0].data()))
M = np.array(K.get("maintrack") or K.get("main") or K["main_1"])[:, [0, 2]]
def lat(x, z):
    i = min(int(np.argmin(np.linalg.norm(M - [x, z], axis=1))), len(M) - 2)
    t = M[i + 1] - M[i]; t /= np.linalg.norm(t); v = np.array([x, z]) - M[i]
    return float(t[0] * v[1] - t[1] * v[0])
pos = {}
for r in res:
    if r.type != "WOInstances" or "vehicles" not in r.name: continue
    root = Pkg.parse(r.fragments[0].data()).root
    items = get_path(root, "items") or get_path(root, "instances")
    for it in items.items:
        j = to_jsonable(it); n = str(j.get("name", ""))
        m = re.search(r"(GridSlot\d+|PitBox\d+)$", n)
        tf = j.get("overrides", {}).get("WorldObject", {}).get("transform")
        if m and tf:
            v = [float(x) for x in tf.split(" ", 1)[1].split(",")]
            pos[m.group(1)] = lat(v[12], v[14])
g1, g2 = pos.get("GridSlot1"), pos.get("GridSlot2")
boxes = [v for k, v in pos.items() if k.startswith("PitBox")]
print(f"GridSlot1 {g1:+.2f}, GridSlot2 {g2:+.2f}: pole {'+' if g1 > g2 else '-'} side; pit boxes median {np.median(boxes):+.1f} m")

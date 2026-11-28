"""The slider tables re-derived from the final records after brake_cap_korea.py (EA's definition: each package's own
records, ERS 0, the heaviest efficiency, field median per step; the ballast tail kept at its ratios to the top step),
and lb_min_time = 0.933 x the F1 2026 time at difficulty 100. In place on the package's manifest.
    python retable.py <package dir>"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import d2common  # noqa: F401
from egoformats.erp import Erp
import pkgpace as PKP
pkg = Path(sys.argv[1]); res = Erp.read(pkg / "korea.erp").resources
man = json.loads((pkg / "manifest.json").read_text()); ov = {o["path"]: o for o in man["activation"]["track_overrides"]}
rep = {}
for pk in (PKP.REF,) + PKP.PKGS:
    diffs, lap = PKP._pkg_laps(res, pk)
    p = f"ai_track_difficulties.{pk}.time"
    if not diffs or p not in ov:
        continue
    old = [float(x) for x in ov[p]["value"].split(",")]
    tail = [x / old[len(diffs) - 1] for x in old[len(diffs):]]
    new = [lap[d] for d in diffs] + [lap[diffs[-1]] * x for x in tail]
    ov[p]["value"] = ",".join(f"{x:.3f}" for x in new)
    rep[pk] = round(max(abs(a / b - 1) for a, b in zip(new, old)) * 100, 3)
lb = round(0.933 * float(ov["ai_track_difficulties.f1_2026_vehicle_package.time"]["value"].split(",")[6]), 3)
ov["lb_min_time"]["value"] = f"{lb}"
(pkg / "manifest.json").write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n")
print(json.dumps({"max_change_pct": rep, "lb_min_time": lb}))

"""Korea's own database values (data/korea_values.json) written into a package's manifest, as K1 does (build_k1.py's
setters): run on every build after the AI step, so a value changed since the last build reaches it.
    python apply_values.py <package dir>"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_k1 import VAL, set_track, set_td, strings
pk = Path(sys.argv[1]); man = json.loads((pk / "manifest.json").read_text()); act = man["activation"]
for k, v in {**VAL["measured_from_the_package"], **{k: v for k, v in VAL["track"].items() if k != "lb_min_time"}}.items():
    set_track(act, k, v["value"])
for ds, fields in VAL["track_data"].items():
    for k, v in fields.items():
        set_td(act, ds, k, v["value"])
for k, v in VAL.get("track_f1cg", {}).get("fields", {}).items():     # K4: Swofty's classic packages
    set_track(act, k, v["value"])
strings(act)
(pk / "manifest.json").write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n")
print({o["path"]: o["value"] for o in act["track_overrides"] if o["path"] in ("downForceLevel", "performance_type", "tyre_wear", "lb_min_time", "direction")})

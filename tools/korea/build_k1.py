"""K1, "does Korea load in every mode, hold under the car everywhere, and carry its own names and values?"
(docs/PLAN.md §3). Built from Pajko's 1.0.0 alone: no EA files are needed.

    python build_k1.py <Pajko's package dir> <out dir> <version>

Changes, nothing else:
- the four mode worlds 1.0.0 lacks (KMT H84: a mode asking for a missing world can't load), made by KMT's
  allworlds.add_worlds (unedited), as Delhi D1:
    classic, f1_previous_myteam <- f1_myteam;  f1_previous_story <- f1_story;  f2_previous <- f2
- the collision re-celled under the game's cell limit, every triangle and surface unchanged (recell.py; KMT H41:
  1,115 cells, the 91 past 1,024 on the track itself);
- the manifest: our version; the official length and corners (Pajko's 4,428 m / 15 matched nothing here); the ERS
  race harvest cap by the user's rule (1.42 MJ/km x 5.615 km); Korea's own values in place of Zandvoort's
  (data/korea_values.json); every value a string (Dubai lesson 114).
The AI, scenery and markup are byte-identical to 1.0.0 (checked below, resource by resource).
"""
import json
import shutil
import sys
from pathlib import Path

from egoformats.erp import Erp
from kuwaitpkg import allworlds as AW
from kuwaitpkg.pkgfmt import Pkg
import recell

REPO = Path(__file__).resolve().parents[2]
VAL = json.loads((REPO / "data/korea_values.json").read_text())
LENGTH_M = 5615.0
RACE_CAP_MJ_PER_KM = 1.42
WORLDS = ["classic", "f1_previous_story", "f1_previous_myteam", "f2_previous"]
LIKE = {"classic": "f1_myteam", "f1_previous_myteam": "f1_myteam", "f1_previous_story": "f1_story", "f2_previous": "f2"}


def strings(act):
    for lst in ("overrides", "track_overrides"):
        for x in act.get(lst, []):
            if not isinstance(x["value"], str):
                x["value"] = f"{x['value']:g}" if isinstance(x["value"], float) else str(x["value"])


def set_track(act, path, value):
    for o in act["track_overrides"]:
        if o["path"] == path:
            o["value"] = value
            return
    act["track_overrides"].append({"path": path, "value": value})


def set_td(act, ds, path, value):
    for o in act["overrides"]:
        if o["path"] == path and o.get("datasets") == [ds]:
            o["value"] = value
            return
    act["overrides"].append({"datasets": [ds], "path": path, "value": value})


def main(src, out, version):
    src, out = Path(src), Path(out)
    man = json.loads((src / "manifest.json").read_text())
    code = man["track_code"]
    e = Erp.read(src / f"{code}.erp")
    old = {r.name: [f.data() for f in r.fragments] for r in e.resources}
    AW.LIKE = LIKE
    res, added = AW.add_worlds(list(e.resources), WORLDS)
    layers = {r.name for r in res if r.name.endswith(".layer")}
    for r in res:
        if r.type == "World":
            for v in Pkg.parse(r.fragments[0].data()).root.get("layers").items:
                if str(v.value) not in layers:
                    raise SystemExit(f"{r.name} names a layer the archive lacks: {v.value}")
    trn = next(r for r in res if r.type == "TRN~")
    data, rc = recell.recell(trn.fragments[0].data())
    trn.fragments[0].set_data(data)
    trn.update_hash()          # the archive keeps an MD5 of every resource (lint integrity)
    changed = [r.name for r in res if r.name in old and old[r.name] != [f.data() for f in r.fragments]]
    new = [r.name for r in res if r.name not in old]
    if changed != [trn.name] or len(new) != 2 * len(WORLDS):
        raise SystemExit(f"K1 may only add worlds and re-cell the collision: changed {changed[:5]}, new {new}")
    if out.exists():
        shutil.rmtree(out)
    pk = out / "package"
    shutil.copytree(src, pk, ignore=shutil.ignore_patterns("*.erp", "manifest.json", "swofty.json", "assets"))
    o = Erp(e.version)
    o.resources = res
    o.write(pk / f"{code}.erp")
    man["version"] = version
    act = man["activation"]
    cap = round(RACE_CAP_MJ_PER_KM * LENGTH_M / 1000, 2)
    man["ers"]["HarvestLimitMGUK"] = int(round(cap * 1e6))
    for k, v in VAL["measured_from_the_package"].items():
        set_track(act, k, v["value"])
    for k, v in VAL["track"].items():
        set_track(act, k, v["value"])
    for ds, fields in VAL["track_data"].items():
        for k, v in fields.items():
            set_td(act, ds, k, v["value"])
    strings(act)
    (pk / "manifest.json").write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n")
    worlds = sorted(r.name.rsplit("/", 1)[1] for r in res if r.type == "World")
    rep = {"version": version, "code": code, "added": added, "worlds": worlds, "resources": len(res),
           "ers_race_cap_mj": cap, "recell": rc, "changed_resources": changed,
           "unchanged_resources": len(old) - len(changed)}
    (out / "build_info.json").write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4])

"""Korea (Korea International Circuit) as a Swofty Launcher addon, Pajko's own code `korea`.

    python make_swofty_korea.py <package dir (manifest.json, korea.erp, mipmaps/, ui/)> <out dir> <version> <README>

The shape Dubai lesson 70 found loads (Kyalami's): x.y.z version, id `track.<name>`, minimal swofty.json, ops in
assets/track.json, the package under track/.

The ops:
- `track.add` (the package, activated from its manifest as EGO does: copy slot zandvoort);
- `lang.set` for Korea's own names and stats (data/korea_values.json "names");
- `db.set` for every Track-row value (Dubai lesson 104: Swofty may not apply the manifest's track_overrides) and every
  per-dataset override, in the select form Pajko's own Korea addon uses (351 db.sets on the new code `korea`, so
  they resolve at activation), plus the menu stats (else Zandvoort's show). Every field is checked against
  Zandvoort's rows first (audit/opcheck_zandvoort.py: a db.set that matches no row fails Swofty's build).
Every value is a string (Dubai lesson 114).
"""
import json
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
TEXT = json.loads((REPO / "data/korea_values.json").read_text())["names"]
KEY = "lng_track_korea_"
NAME_FIELDS = {"title": "title", "country_name": "country", "circuit": "circuit", "city_name": "city",
               "city_name_short": "city", "gp_long_name": "gp", "gp_long_name_multiline": "gp",
               "gp_long_name_multiline_previous": "gp", "gp_short_name": "gp_short", "acronym_name": "tla"}
STATS = {"TrackStats_0.SingleTrackStat_0.value": "stat_difficulty", "aero_bias": "aero_bias",
         "TrackStats_0.SingleTrackStat_1.value": "stat_laps", "TrackStats_0.SingleTrackStat_2.value": "stat_corners",
         "TrackStats_0.SingleTrackStat_3.value": "stat_length", "TrackStats_0.SingleTrackStat_4.value": "stat_record",
         "TrackStats_0.SingleTrackStat_5.value": "stat_record_holder"}
TD = "track_data.game_setup.TrackDataSet[_metadata_={ds}].TrackData[_metadata_={code}]"


def manifest(src, version):
    m = json.loads(json.dumps(src))
    m["version"] = version
    m["track_name"] = "Korea International Circuit"
    act = m["activation"]
    for o in act.get("track_overrides", []):
        if o["path"] in NAME_FIELDS:
            o["value"] = KEY + NAME_FIELDS[o["path"]]
    for f in NAME_FIELDS:
        if not any(o["path"] == f for o in act["track_overrides"]):
            act["track_overrides"].append({"path": f, "value": KEY + NAME_FIELDS[f]})
    for f, k in STATS.items():
        if any(o["path"] == f for o in act["track_overrides"]):
            next(o for o in act["track_overrides"] if o["path"] == f)["value"] = KEY + k
        else:
            act["track_overrides"].append({"path": f, "value": KEY + k})
    for o in act.get("overrides", []):
        f = o["path"].removeprefix("TrackNameData_0.")
        if o["path"].startswith("TrackNameData_0.") and f in NAME_FIELDS:
            o["value"] = KEY + NAME_FIELDS[f]
    bad = [o for lst in ("overrides", "track_overrides") for o in act.get(lst, []) if not isinstance(o["value"], str)]
    if bad:
        raise SystemExit(f"non-string values (Swofty refuses them, Dubai lesson 114): {bad[:3]}")
    return m


def ops_for(m, code):
    ops = [{"op": "track.add", "source": "track"}]
    ops += [{"op": "lang.set", "language": "*", "key": KEY + k, "value": v} for k, v in TEXT.items()]
    act = m["activation"]
    for o in act["track_overrides"]:
        ops.append({"op": "db.set", "select": f"tracks.Track[_metadata_={code}]", "field": o["path"], "value": o["value"]})
    for o in act["overrides"]:
        for ds in o.get("datasets", []):   # dataset-less (TrackNameData) ones: the manifest's activation applies them
            ops.append({"op": "db.set", "select": TD.format(ds=ds, code=code), "field": o["path"], "value": o["value"]})
    return ops


def main(pkg, out, version, readme):
    pkg, out = Path(pkg), Path(out)
    src = json.loads((pkg / "manifest.json").read_text())
    code = src["track_code"]
    if code != "korea":
        raise SystemExit(f"the package is {code}: Korea ships under Pajko's code, korea")
    if not (version.count(".") == 2 and all(p.isdigit() for p in version.split("."))):
        raise SystemExit(f"version {version!r} is not x.y.z (Dubai lesson 70)")
    m = manifest(src, version)
    ops = ops_for(m, code)
    out.mkdir(parents=True, exist_ok=True)
    (out / "manifest_check.json").write_text(json.dumps(m, indent=1))
    (out / "ops_check.json").write_text(json.dumps({"ops": ops}, indent=1))
    r = subprocess.run([sys.executable, str(HERE / "audit/opcheck_zandvoort.py"), str(out / "manifest_check.json"),
                        str(out / "ops_check.json")], capture_output=True, text=True)
    print(r.stdout.strip())
    if r.returncode:
        raise SystemExit("an op misses Zandvoort's rows: Swofty's build would fail")
    sw = {"schema_version": 1, "id": "track.korea_international", "name": "Korea International Circuit (Korea)",
          "version": version, "author": "Pajko; EA-standard edition (private)", "compat": {"game": "f1_25"},
          "operations": {"assets": ["assets/track.json"]}}
    path = out / f"Korea International Circuit - {version}_PRIVATE.swoftyaddon"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_STORED, allowZip64=True) as z:
        z.writestr("swofty.json", json.dumps(sw, indent=2) + "\n")
        z.writestr("assets/track.json", json.dumps({"schema_version": 1, "ops": ops}, indent=2, ensure_ascii=False) + "\n")
        z.write(readme, "Korea_International_Circuit_README.txt")
        z.writestr("track/manifest.json", json.dumps(m, indent=1, ensure_ascii=False) + "\n")
        for f in sorted(pkg.rglob("*")):
            if f.is_file() and f.name != "manifest.json":
                z.write(f, "track/" + f.relative_to(pkg).as_posix())
    with zipfile.ZipFile(path) as t:
        if t.testzip() is not None:
            raise SystemExit("the addon fails its zip test")
    print(f"{path.name}: {path.stat().st_size:,} bytes, {len(ops)} ops")
    return path


if __name__ == "__main__":
    main(*sys.argv[1:])

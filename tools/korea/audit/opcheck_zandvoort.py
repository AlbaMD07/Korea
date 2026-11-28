"""An op check without the user's database: a new code's rows are clones of its copy slot's (Zandvoort), so a db.set or
manifest override resolves only if Zandvoort's row carries that field, in that dataset (Delhi D2: 17 manifest lines
missed the database). The field lists come from own_values.py's report on the user's database (Buddh-F1,
data/audit_1.0.2/own_values_zandvoort.json, 27 Nov 2026), saved as data/zandvoort_fields.json.

    python opcheck_zandvoort.py <manifest.json> [<assets/track.json>]   -> exit 1 on any miss"""
import json, re, sys
from pathlib import Path
F = json.loads((Path(__file__).resolve().parents[3] / "data/zandvoort_fields.json").read_text())
F = {k: set(v) for k, v in F.items()}
ALL_DS = sorted(k[10:-1] for k in F if k.startswith("TrackData["))


def norm(f):
    return re.sub(r"_\*", "_0", f)


def check_track(f):
    return norm(f) in F["Track"]


def check_td(ds, f):
    return f"TrackData[{ds}]" in F and norm(f) in F[f"TrackData[{ds}]"]


def main(man, ops=None):
    m = json.loads(Path(man).read_text()); act = m["activation"]; miss = []; n = 0
    for o in act.get("track_overrides", []):
        n += 1
        if not check_track(o["path"]): miss.append(("track_override", o["path"]))
    for o in act.get("overrides", []):
        n += 1
        if "datasets" not in o:          # no datasets: applied where the row carries the field (TrackNameData: f1, f2, classic, f1_2026)
            if not any(check_td(ds, o["path"]) for ds in ALL_DS): miss.append(("override", "any", o["path"]))
            continue
        for ds in o["datasets"]:
            if not check_td(ds, o["path"]): miss.append(("override", ds, o["path"]))
    if ops:
        for o in json.loads(Path(ops).read_text())["ops"]:
            if o["op"] != "db.set": continue
            n += 1; s = o["select"]
            if s.startswith("tracks.Track["):
                ok = check_track(o["field"])
            else:
                ds = re.search(r"TrackDataSet\[_metadata_=([^\]]+)\]", s).group(1); ok = check_td(ds, o["field"])
            if not ok: miss.append(("db.set", s, o["field"]))
    print(f"{n} values checked, {len(miss)} miss Zandvoort's rows")
    for x in miss: print("  MISS", *x)
    return 1 if miss else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))

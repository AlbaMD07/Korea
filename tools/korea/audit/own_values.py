# Copied from KMT tools/audit/community/kmt/own_values.py (Article 12), with the donor as a parameter: Korea copies zandvoort.
"""Every database value a new track code inherits from its copy donor (Bahrain), and which of them are really
Bahrain's (the user, 19 Nov: "Kuwait should have its own calculated and worked values not Bahrain's").

Swofty's track.add (copy_from_track / copy_slot = bahrain) clones Bahrain's rows for the new code: the Track row (and its
sub-tables), TrackData in every dataset, every per-track table (track_tables.json: pit spline, practice programmes,
specialist objectives, tyre-wear scales, canned DNFs, replay hero shots, trivia ...). For every value of those rows:
  global     the same at every stock track (or every track but one or two): EA's default, not Bahrain's -> keep
  own        varies by track (Bahrain's is Bahrain's): Kuwait needs its own
and whether KMT already sets it (the manifest's track_overrides and overrides, the addon's db.set steps).

    python own_values.py <stock gamedatabases.2025.bin> <build manifest.json> <out.json>"""
import collections, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = Path("/home/user/kuwait-f1-mod")
sys.path[:0] = [str(REPO / "addons" / "kuwait-career"), str(REPO / "tools" / "egoformats")]
import ego_career_patch as P
from egoformats.gamedb import GameDb, fnv1a64

PLAYABLE = ["melbourne", "shanghai", "bahrain", "catalunya", "monaco", "montreal", "silverstone", "hungaroring",
            "spa_francorchamps", "monza", "singapore", "suzuka", "abu_dhabi", "texas", "brazil", "austria", "mexico",
            "baku", "zandvoort", "imola", "jeddah", "miami", "las_vegas", "losail", "portimao", "madrid"]


def flat(schema, r, pre=""):
    out = {}
    for f in schema.get("fields", []):
        v = P.DB.text(P.field(r, f))
        if v is not None:
            out[pre + f] = v
    for name, sub in schema.get("tables", {}).items():
        n = P.DB.text(P.sub_count(r, name))
        if n in (None, ""):
            continue
        out[pre + f"_{name}_count"] = n
        for i in range(int(n)):
            out.update(flat(sub, P.row(P.sub_table(r, name), i), f"{pre}{name}_{i}."))
    return out


def main(dbp, manp, outp, donor="zandvoort"):
    P.DB = P.Db(GameDb.read(dbp)); reg = json.loads((REPO / "addons/kuwait-career/track_tables.json").read_text())
    man = json.loads(Path(manp).read_text()); act = man["activation"]
    set_track = {o["path"] for o in act["track_overrides"]}
    set_td = {re.sub(r"_\*", "_0", o["path"]) for o in act["overrides"]}
    groups = {}
    # the Track row
    t = P.Table(reg["track"]); groups["Track"] = {c: flat(reg["track"]["schema"], t.row_of(c, P.lbl(reg["track"]))) for c in PLAYABLE if t.row_of(c, P.lbl(reg["track"]))}
    # TrackData per dataset
    td = collections.defaultdict(dict)
    for p in P.DB.g.expand("track_data.game_setup.TrackDataSet_N.TrackData_N.track"):
        code = P.DB.g.get(p); ds = P.DB.g.get(p.split(".TrackData_")[0] + "._metadata_")
        if code in PLAYABLE:
            td[ds][code] = flat(reg["track_data"]["schema"], fnv1a64(p[:-len(".track")]))
    for ds, rows in td.items():
        groups[f"TrackData[{ds}]"] = rows
    for spec in reg["per_track"]:
        t = P.Table(spec)
        if not len(t): continue
        groups[spec["id"]] = {c: flat(spec["schema"], t.row_of(c, P.lbl(spec))) for c in PLAYABLE if t.row_of(c, P.lbl(spec)) is not None}
    rep = {}
    for g, rows in groups.items():
        if donor not in rows: continue
        b = rows[donor]; out = []
        for f, v in b.items():
            if f.endswith("_metadata_") or f.endswith(".track") or f == "track": continue
            vals = [r.get(f) for c, r in rows.items() if f in r]
            cnt = collections.Counter(vals); common, k = cnt.most_common(1)[0]
            kind = "global" if k >= len(vals) - 2 and v == common else "own"
            if g == "Track": done = f in set_track
            elif g.startswith("TrackData"): done = f in set_td
            else: done = False
            out.append({"field": f, "donor": v, "kind": kind, "tracks": len(vals), "distinct": len(cnt), "kmt_sets": done,
                        "majority": [common, k], "values": {c: r[f] for c, r in rows.items() if f in r}})
        rep[g] = out
    Path(outp).write_text(json.dumps(rep, indent=1) + "\n")
    for g, out in rep.items():
        own = [o for o in out if o["kind"] == "own"]; todo = [o for o in own if not o["kmt_sets"]]
        print(f"{g}: {len(out)} values, {len(own)} track-specific, {len(todo)} still the donor's")


if __name__ == "__main__":
    main(*sys.argv[1:])

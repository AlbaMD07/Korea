"""D2's last step: the race-built package (fixed2) -> markup (markupfix_korea) -> ERS (ers_korea) -> the manifest.

    python finish_d2.py <version>

The manifest (from D1's), each change with its rule:
- the difficulty slider (ai_track_difficulties.*) for every package with records: race_build's pkgpace table (EA's
  definition: the records' own laps at ERS 0, the heaviest efficiency; EA's median ballast tail). Packages without records
  (2023, 2024, pro, beta, classic, equal performance, F2 2022-2023, and Swofty's f1cg_* classics) keep their shape,
  scaled step by step by Korea's new F1 2026 time over the one they had (Dubai slider.py's rule). The f1cg_* rows are
  Zandvoort's in the user's database (own_values.py): written here from Zandvoort's.
- `lb_min_time` = 0.933 x the F1 2026 time at difficulty 100 (EA's 2026 median ratio, Aragón lesson 25). Correctness
  only: not a race-pace lever (Dubai 116-122, KMT tests 1-3).
- ERS from ers.json (race cap 1.42 MJ/km; qualifying and deploy by the net-zero rule); the overtake points from the
  markup step (the manifest's lap fractions match the markup's zones).
- dbcheck's misses dropped: an override naming a dataset whose row lacks the field (Pajko's f1_2025 fuel and laps)
  loses that dataset; it stays on the ones it reaches.
- every value a string (Dubai lesson 114).
Writes W/d2/package (manifest.json, korea.erp, mipmaps, ui) and W/finish.json."""
import json
import shutil
import subprocess
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import d2common as DC
from d2common import W
REPO = DC.REPO
PY = sys.executable
LB_RATIO = 0.933


def run(*a):
    print("+", " ".join(map(str, a)))
    subprocess.run([PY, *map(str, a)], check=True)


def main(version):
    out = W / "d2" / "package"
    # markup on the race-built package
    run(REPO / "tools/korea/markupfix_korea.py", W / "fixed2/package", REPO / "work/gamedata1m", W / "fixed3/package",
        W / "markupfix.json")
    run(REPO / "tools/korea/d2/ers_korea.py", W / "fixed3/package/korea.erp")
    man = json.loads((W / "fixed3/package/manifest.json").read_text())       # D1's, with the markup's overtake points
    act = man["activation"]
    ov = {o["path"]: o for o in act["track_overrides"]}
    rb = json.loads((W / "race_build.json").read_text())
    table = rb["package_pace"]["table"]
    rep = {"slider": {}, "scaled": {}}
    old26 = [float(x) for x in ov["ai_track_difficulties.f1_2026_vehicle_package.time"]["value"].split(",")]
    for pk, t in table.items():
        for f in ("difficulty_ratio", "time", "mass_ratio"):
            p = f"ai_track_difficulties.{pk}.{f}"
            if p in ov:
                ov[p]["value"] = t[f]
            else:
                act["track_overrides"].append({"path": p, "value": t[f]}); ov[p] = act["track_overrides"][-1]
        rep["slider"][pk] = t["time"]
    new26 = [float(x) for x in table["f1_2026_vehicle_package"]["time"].split(",")]
    scale = [n / o for n, o in zip(new26, old26)]
    stock = json.loads((W / "stockdb.json").read_text())
    zrow = stock["zandvoort"]["track"]
    pkgs = sorted({p.split(".")[1] for p in ov if p.startswith("ai_track_difficulties.")} |
                  {k.split(".")[1] for k in zrow if k.startswith("ai_track_difficulties.f1cg_")})
    for pk in pkgs:
        if pk in table or pk == "f1_safetycar_package":
            continue
        p = f"ai_track_difficulties.{pk}.time"
        src = ov[p]["value"] if p in ov else zrow.get(p)
        if src is None:
            continue
        old = [float(x) for x in str(src).split(",")]
        if len(old) == 1:                                   # a single value (pro, beta, classic): the top step's scale
            new = [old[0] * scale[6]]
        elif pk.startswith("f1cg_"):                        # Zandvoort's times: Korea's 2026 table's shape over Zandvoort's
            z26 = [float(x) for x in zrow["ai_track_difficulties.f1_2026_vehicle_package.time"].split(",")]
            new = [o * n / z for o, n, z in zip(old, new26, z26)]
        else:
            new = [o * s for o, s in zip(old, scale)]
        val = ",".join(f"{x:.4f}" for x in new)
        if p in ov:
            ov[p]["value"] = val
        else:
            for f in ("difficulty_ratio", "mass_ratio"):
                q = f"ai_track_difficulties.{pk}.{f}"
                if q not in ov and zrow.get(q) is not None:
                    act["track_overrides"].append({"path": q, "value": str(zrow[q])}); ov[q] = act["track_overrides"][-1]
            act["track_overrides"].append({"path": p, "value": val}); ov[p] = act["track_overrides"][-1]
        rep["scaled"][pk] = val
    lb = round(LB_RATIO * new26[6], 3)
    if "lb_min_time" in ov:
        ov["lb_min_time"]["value"] = f"{lb}"
    else:
        act["track_overrides"].append({"path": "lb_min_time", "value": f"{lb}"})
    rep["lb_min_time"] = lb
    ers = json.loads((W / "ers.json").read_text())["ers"]
    for k in ("OverrideDetectionLapProgress", "OverrideActivationLapProgress"):
        ers.pop(k, None)                                    # the markup step's, already in the manifest
    man["ers"].update(ers)
    rep["ers"] = man["ers"]
    # dbcheck's misses: drop the dataset an override doesn't reach
    from kuwaitpkg import dbcheck as D
    from egoformats.gamedb import GameDb
    db = GameDb.read(DC.DB)
    probs = D.check_manifest(man, db)
    dropped = []
    for pr in probs:
        if not pr.startswith("overrides ") or ": missing on " not in pr:
            continue
        path = pr.split(" ", 1)[1].split(":", 1)[0]
        ds = pr.split(": missing on ", 1)[1].split(" ", 1)[0]
        for o in act["overrides"]:
            if o["path"] == path and ds in o.get("datasets", []):
                o["datasets"] = [x for x in o["datasets"] if x != ds]; dropped.append((path, ds))
    act["overrides"] = [o for o in act["overrides"] if o.get("datasets", True)]
    rep["dbcheck_dropped"] = dropped
    for lst in ("overrides", "track_overrides"):
        for o in act[lst]:
            if not isinstance(o["value"], str):
                o["value"] = f"{o['value']:g}" if isinstance(o["value"], float) else str(o["value"])
    rep["dbcheck_after"] = D.check_manifest(man, db)
    man["version"] = version
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(W / "fixed3/package", out, ignore=shutil.ignore_patterns("manifest.json"))
    (out / "manifest.json").write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n")
    (W / "finish.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps({k: v for k, v in rep.items() if k not in ("scaled",)}, indent=1)[:4000])
    if rep["dbcheck_after"]:
        raise SystemExit(f"dbcheck: {len(rep['dbcheck_after'])} problems left")


if __name__ == "__main__":
    main(sys.argv[1])

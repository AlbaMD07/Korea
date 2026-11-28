"""Slider (ai_track_difficulties) against the track's own records, EA's definition (Dubai slider.py): time[i] = the
field-median record lap at that step (ERS 0, heaviest efficiency). EA: slider / records within -0.5..+0.8%.
    python slider_check.py <track.erp> <manifest.json>"""
import json, sys
from egoformats.erp import Erp
import slider as SL
res = Erp.read(sys.argv[1]).resources
ov = {o["path"]: o["value"] for o in json.load(open(sys.argv[2]))["activation"]["track_overrides"]}
for pk in sorted({p.split(".")[1] for p in ov if p.startswith("ai_track_difficulties.")}):
    try:
        ks, laps = SL.pkg_laps(res, pk)
    except ValueError:
        print(f"{pk:44s} no records (slider {ov[f'ai_track_difficulties.{pk}.time'][:40]})"); continue
    t = [float(x) for x in ov[f"ai_track_difficulties.{pk}.time"].split(",")]
    r = [float(x) for x in ov[f"ai_track_difficulties.{pk}.difficulty_ratio"].split(",")]
    if not ks:
        print(f"{pk:44s} no records"); continue
    q = [t[i] / laps[k] for i, k in enumerate(ks) if i < len(t)]
    print(f"{pk:44s} steps {'ok' if [round(k,3) for k in ks]==r[:len(ks)] else 'DIFFER'} slider/records {min(q):.4f}..{max(q):.4f}")

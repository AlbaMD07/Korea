"""Replace a package's resources by name with those of another archive (the safety car's brakelinesettings from KMT's
sc_brakes.py, run on the same package): every given resource must exist in the package, nothing else changes.
    python swap_resources.py <package dir> <resources .erp> <out package dir> <report json>"""
import json, shutil, sys
from pathlib import Path
from egoformats.erp import Erp
pkg, src, outp, repp = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), sys.argv[4]
e = Erp.read(pkg / "korea.erp"); res = list(e.resources); idx = {r.name: k for k, r in enumerate(res)}
new = Erp.read(src).resources; done = []
for r in new:
    assert r.name in idx, r.name
    r.update_hash(); res[idx[r.name]] = r; done.append(r.name.split("/ai/")[-1])
if outp.exists():
    shutil.rmtree(outp)
shutil.copytree(pkg, outp, ignore=shutil.ignore_patterns("*.erp"))
o = Erp(e.version); o.resources = res; o.write(outp / "korea.erp")
Path(repp).write_text(json.dumps({"replaced": done}, indent=1)); print(done)

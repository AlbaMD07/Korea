"""Korean flags in the crowd (publish audit, 4 Dec 2026): Pajko's flags layer (korea-stage28_flags) flies 203 national
flags round the track, Brazil 81, Spain 41 + 18, Mexico 36, England 27, and not one Korean. After: 110 Korean (74
waving, 36 large), Brazil 41, Spain 21 + 18, England 13.

KMT's standflags method (kuwaitpkg.standflags, shipped on KMT and seen in game), its helpers unedited: a flag is cloned
under same-length names with its own material and texture, so EA's core flags stay as they are:

  fan flag    flag_01_b (Brazil's waving flag) -> flag_kor1; flag_scrolling_fer_01_da -> flag_scrolling_kor_01_da with the
              Taegukgi in the cloth (the columns with alpha), alpha kept
  crowd flag  crowd_flag_lrg_b (Mexico's large crowd flag) -> crowd_flag_lrg_k; flag_mexico_01_a_d ->
              flag_korean_01_a_d; its normal and surface maps the Spanish crowd flag's plain cloth (Mexico's carry the
              eagle's relief)
  placements  every Mexican crowd flag becomes Korean; of the waving fan flags (Brazil, England, Spain) KOR_SHARE are
              dealt Korean (seeded, no two neighbours alike along the layer's order); Spain's crowd flags stay
  textures    BC7 sRGB at the source's size and mip count (KMT's)

The flag is painted by taegukgi.py (the official construction, checked against Pajko's own flag texture).

    python korea_flags.py <package dir> <out package dir> <report json>"""
import json, random, shutil, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, "/home/user/kuwait-f1-mod/tools/package")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from egoformats.erp import Erp, Resource
from egoformats.material import Material
from egoformats.texture import SurfaceHeader, texture_resources
from kuwaitpkg import standflags as SF
from kuwaitpkg.asphalt import bc7_chain
from kuwaitpkg.rebrand import decode
from kuwaitpkg.pkgfmt import Pkg, Val, get_path
from kuwaitpkg.assemble import pkg_bytes_fresh
import taegukgi

CORE = "eaid://environment_package/core_assets/objects/"
SHARED = "eaid://environment_package/core_assets/shared_textures/"
FAN = dict(model=(CORE + "idf/flags/flag_01_b", CORE + "idf/flags/flag_kor1"),
           mat=(CORE + "materials/flags/flag_01_b_01.material", CORE + "materials/flags/flag_kor1_01.material"),
           tex=(CORE + "textures/flags/flag_scrolling_fer_01_da.tif", CORE + "textures/flags/flag_scrolling_kor_01_da.tif"))
BIG = dict(model=(CORE + "idf/flags/crowd_flag_lrg_b", CORE + "idf/flags/crowd_flag_lrg_k"),
           mat=(CORE + "materials/flags/crowd_flag_lrg_b_01.material", CORE + "materials/flags/crowd_flag_lrg_k_01.material"),
           tex=(CORE + "textures/flags/flag_mexico_01_a_d.tif", CORE + "textures/flags/flag_korean_01_a_d.tif"),
           normal=SHARED + "sponsors/textures/crowd_flag_a_n.tif",
           surface=SHARED + "default/textures/blank_surface_01_fo_s.tif")
FAN_MODELS = {CORE + "idf/flags/flag_01_b", CORE + "idf/flags/flag_01_d", CORE + "idf/flags/flag_01_e"}
KOR_SHARE = 0.5
SEED = 20261204
LAYER = "korea-stage28_flags.layer"
FMT_BC7_SRGB = 70


def _decoded(by, tex):
    s = by[tex + ".image"]
    h = SurfaceHeader.unpack(s.fragments[0].data())
    return h, decode(h.format, h.width, h.height, s.fragments[1].data())


def fan_texture(rgba):
    """The Taegukgi in the cloth: the columns of the 1024-wide strip that carry alpha (Brazil's: the first ~350)."""
    out = rgba.copy()
    cols = np.where(rgba[..., 3].max(0) > 128)[0]
    fw = int(cols.max()) + 1
    out[:, :fw, :3] = taegukgi.paint(rgba.shape[0], fw)
    return out, fw


def big_texture(rgba):
    out = rgba.copy()
    out[..., :3] = taegukgi.paint(*rgba.shape[:2])
    out[..., 3] = 255
    return out


def main(pkg, outp, repp):
    pkg, outp = Path(pkg), Path(outp)
    e = Erp.read(pkg / "korea.erp"); res = list(e.resources); by = {r.name: r for r in res}
    rep = {}
    if FAN["mat"][1] in by:
        raise SystemExit("the Korean flags are there already")
    # fan flag
    h, im = _decoded(by, FAN["tex"][0]); paint, fw = fan_texture(im)
    new = SF._model(res, *FAN["model"], *FAN["mat"]) + [SF._material(by, *FAN["mat"], *FAN["tex"])]
    new += texture_resources(FAN["tex"][1], SurfaceHeader(FMT_BC7_SRGB, h.width, h.height, h.mips), bc7_chain(paint, h.mips))
    res = SF._insert_after(res, FAN["model"][0], new)
    rep["fan_flag"] = {"cloth_px": fw, "texture": [h.width, h.height, h.mips], "resources": len(new)}
    # large crowd flag
    by = {r.name: r for r in res}
    h2, im2 = _decoded(by, BIG["tex"][0])
    m = Material.parse(by[BIG["mat"][0]].fragments[0].data())
    m.set_texture("me_diffuseMap", BIG["tex"][1]); m.set_texture("me_normalMap", BIG["normal"]); m.set_texture("me_surfaceMap", BIG["surface"])
    for t in (BIG["normal"], BIG["surface"]):
        assert t in by or t + ".image" in by, t
    new2 = SF._model(res, *BIG["model"], *BIG["mat"]) + [Resource.like(BIG["mat"][1], by[BIG["mat"][0]], [m.to_bytes()])]
    new2 += texture_resources(BIG["tex"][1], SurfaceHeader(FMT_BC7_SRGB, h2.width, h2.height, h2.mips), bc7_chain(big_texture(im2), h2.mips))
    res = SF._insert_after(res, BIG["model"][0], new2)
    rep["crowd_flag"] = {"texture": [h2.width, h2.height, h2.mips], "resources": len(new2)}
    # placements
    i = next(k for k, r in enumerate(res) if r.name.endswith(LAYER))
    p = Pkg.parse(res[i].fragments[0].data())
    items = (get_path(p.root, "items") or get_path(p.root, "instances")).items
    base = lambda it: str(get_path(it, "overrides.Model.model").value).split(".idf?", 1)[0]   # noqa: E731
    def setm(it, b):
        mo = get_path(it, "overrides.Model")
        mo.set("model", Val.str(b + ".idf?context=render")); mo.set("mat binding", Val.str(b + ".emb?context=default"))
    fans = sorted([it for it in items if get_path(it, "overrides.Model.model") is not None and base(it) in FAN_MODELS],
                  key=lambda it: str(get_path(it, "name").value))
    rng = random.Random(SEED)
    n_k = round(len(fans) * KOR_SHARE)
    olds = [base(it) for it in fans]
    deck = [FAN["model"][1]] * n_k + rng.sample(olds, len(fans) - n_k)
    rng.shuffle(deck)
    for j in range(1, len(deck)):                         # no two neighbours the same (KMT's deal)
        if deck[j] == deck[j - 1]:
            q = next((q for q in range(j + 1, len(deck)) if deck[q] != deck[j - 1]), None)
            if q is not None:
                deck[j], deck[q] = deck[q], deck[j]
    for it, b in zip(fans, deck):
        setm(it, b)
    bigs = [it for it in items if get_path(it, "overrides.Model.model") is not None and base(it) == BIG["model"][0]]
    for it in bigs:
        setm(it, BIG["model"][1])
    res[i] = Resource.like(res[i].name, res[i], [pkg_bytes_fresh(p)])
    import collections
    rep["placements"] = {"fan_flags": len(fans), "fan_korean": deck.count(FAN["model"][1]),
                         "fan_after": dict(collections.Counter(b.rsplit("/", 1)[1] for b in deck)),
                         "crowd_flags_korean": len(bigs)}
    if outp.exists():
        shutil.rmtree(outp)
    shutil.copytree(pkg, outp, ignore=shutil.ignore_patterns("*.erp"))
    o = Erp(e.version); o.resources = res; o.write(outp / "korea.erp")
    Path(repp).write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4])

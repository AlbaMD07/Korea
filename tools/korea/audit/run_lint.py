"""KMT's lint on Pajko's Korea 1.0.2, names kept: its physics terrain, track info and track-space quadtree are
Losail's names (his donor); layers and worlds are under tracks/korea.

    python run_lint.py <package dir> <gamedata dir> <out json> [lint args]
"""
import sys
import terrain_compat  # noqa: F401  (Pajko's TerrainRes variant, read-only)
import kuwaitpkg.route6 as R6, kuwaitpkg.trackside as TS, kuwaitpkg.dressing as D
DONOR, CODE = "losail", "korea"
R6.N_TRN = f"eaid://environment_package/tracks/{DONOR}/terrain/idf/{DONOR}_terrain.idf?context=physics_terrain"
for m in (TS, D):
    m.CODE, m.T = CODE, f"eaid://environment_package/tracks/{CODE}/wep/"
import kuwaitpkg.lint as L
if __name__ == "__main__":
    pkg, gd, out = sys.argv[1:4]
    sys.exit(L.main(["--pkg", pkg, "--gamedata", gd, "--out", out] + sys.argv[4:]))

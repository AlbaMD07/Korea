"""Korea D2 (the AI rebuild, KMT's Portimão 1.1.0 method): the shared set-up, imported first by every D2 script.
- Korea's names for KMT's tools (tools/korea/audit/run_lint.py: the collision is Losail-named) and Pajko's terrain
  variant (terrain_compat);
- EA's files from the user's collection (third_party_private/game), not KMT's game_files (KMT's checkout is never
  changed: Article 12);
- the track-space splines also under the names race_build's helpers use (as Portimão's por_common).
W: the work folder (D2W, default work/d2)."""
import os
import sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]
W = Path(os.environ.get("D2W", REPO / "work" / "d2"))
GAME = REPO / "third_party_private" / "game" / "Dubai_game_files"
BAH_AI = sorted((GAME).glob("batch*/2025_asset_groups/environment_package/tracks/bahrain/ai/**/*.erp"))
sys.path.insert(0, str(REPO / "tools" / "korea" / "audit"))
import terrain_compat  # noqa: F401,E402
import run_lint  # noqa: F401,E402  (R6.N_TRN = Losail's name)
import kuwaitpkg.aicalib as AC  # noqa: E402
import kuwaitpkg.ersaudit as ERSA  # noqa: E402
AC.LIBRARY = GAME / "ai_library" / "KMT_ai_library"
ERSA.LIBRARY = AC.LIBRARY
TEAM_LAPS = GAME / "ai_library" / "KMT_team_laps.csv.gz"
DB = GAME / "batch1" / "game_package" / "gamedatabases" / "gamedatabases.2025.bin"
from kuwaitpkg import aigen as A  # noqa: E402
_tk = A.ts_knots


def _ts_knots(doc):
    k = _tk(doc)
    if "maintrack" in k:
        k.setdefault("main", k["maintrack"]); k.setdefault("main_1", k["maintrack"])
    if "pit_1" in k:
        k.setdefault("pit", k["pit_1"])
    return k


A.ts_knots = _ts_knots

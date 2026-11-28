"""Dubai's fom_align.py (lesson 73: the generic car brakes where the team cars do), unedited, with Korea's corners in
cue_shift's tables (Article 12: wrapped). Corners: the 2026 McLaren's slowest points, lap metres from the timing line
(D2's records); every one is pinned unless moved (cue_shift.PROTECT).
    python fom_align_korea.py <package dir> <out package dir>"""
import runpy, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import d2common  # noqa: F401
sys.path.insert(0, "/home/user/Dubai-Autodrome/tools/dubai")
import cue_shift as CS
CORNERS = {"T1": 500.0, "T3": 879.0, "T4": 2159.0, "T5": 2733.0, "T6": 2833.0, "T8": 3053.0, "T10": 3463.0,
           "T11": 3688.0, "T13": 4063.0, "T15": 4452.0, "T16": 4847.0}
CS.CORNERS = dict(CORNERS)
CS.PROTECT = dict(CORNERS)
import fom_align as FA
FA.CUE = tuple(CORNERS)
FA.main(*sys.argv[1:3])

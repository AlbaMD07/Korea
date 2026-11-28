"""KMT sepang/dbdump.py (unedited) on the user's database: stockdb.json, every stock Track and TrackData row.
    python dbdump_korea.py <out json>"""
import runpy, sys
sys.path.insert(0, __import__("os").path.dirname(__file__))
import d2common as DC
import kuwaitpkg.lint as L
L.STOCK_DB = DC.DB
sys.argv = ["dbdump.py", sys.argv[1]]
runpy.run_path("/home/user/kuwait-f1-mod/tools/audit/community/sepang/dbdump.py", run_name="__main__")

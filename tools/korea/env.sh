# . tools/korea/env.sh  (from the repo root): KMT's toolchain on the path (../kuwait-f1-mod, never edited), Dubai's tools
K="${KMT:-$PWD/../kuwait-f1-mod}/tools"
D="${DUBAI:-$PWD/../Dubai-Autodrome}/tools/dubai"
export PYTHONPATH="$K/egoformats:$K/package:$K/acformats:$K/terraingen:$K/audit/community:$K/audit/community/audit:$K/camtrack:$K/telemetry:$D:$PWD/tools/korea:$PWD/tools/korea/audit"
export SRC="$PWD/third_party_private/src"          # Pajko's Korea 1.0.0 as received (the addon's track package)
export ERP="$SRC/korea.erp"
PY="${PY:-/home/user/.venv-audit/bin/python}"
export TRACK_JSON="$PWD/tracks/korea/track.json"

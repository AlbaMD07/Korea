#!/bin/sh
# K2, the AI rebuild, end to end (Delhi D2's recipe, 28 Nov 2026), from K1's package (work/k1/package) and the user's
# game files (third_party_private/game/Dubai_game_files). Run from the repo root. Each step is a script in this folder;
# see builds/k2/NOTES.md. Needs work/gamedata (centerline_from_ai.py on the source) and work/gamedata1m
# (audit/dense_centerline.py).
set -e
. tools/korea/env.sh
export PYTHONPATH="$PYTHONPATH:$D" D2W="$PWD/work/d2"
W=work/d2; R=$PWD; V=${1:-1.2.0}
mkdir -p $W && rm -rf $W/package && cp -r work/k1/package $W/package && rm -rf $W/gamedata_wl && cp -r work/gamedata $W/gamedata_wl
cp tools/korea/d2/pkgratio.json $W/
$PY tools/korea/d2/dbdump_korea.py $W/stockdb.json
(cd $K/package && $PY $R/tools/korea/d2/asphalt_cl.py)
# round 1 line, margin3, apex_margin (round 2 edges), then r0 on the final line
rm -f $W/line_cache.npz $W/relined.erp $W/neighbours.json $W/brkcurve_r0.json
(cd $K/package && BRK_FILE=none $PY $R/tools/korea/d2/full_build.py) || true
(cd $K/package && $PY $R/tools/korea/d2/margin3_korea.py && $PY $R/tools/korea/d2/apex_margin.py)
rm -f $W/line_cache.npz $W/relined.erp $W/fixed/package/korea.erp
(cd $K/package && BRK_FILE=none $PY $R/tools/korea/d2/full_build.py)
(cd $K/package && $PY $R/tools/korea/d2/margin3_korea.py)
cp $W/fixed/package/korea.erp $W/r0_korea.erp
(cd $K/package && $PY $R/tools/korea/d2/brkcurve.py $R/$W/r0_korea.erp $R/$W/brkcurve_r0.json)
(cd $K/package && $PY $R/tools/korea/d2/similar.py $R/$W/r0_korea.erp $R/$W/similar.json > $R/$W/similar.txt)
python3 -c "import json;d=json.load(open('$W/similar.json'))['distance'];json.dump({k:round(v,2) for v,k in d[:2]},open('$W/neighbours.json','w'))"
(cd $K/package && $PY $R/tools/korea/d2/full_build.py)                      # round 2: EA braking, team gaps
for f in manifest.json ui mipmaps; do cp -r work/k1/package/$f $W/fixed/package/; done
rm -rf $W/fixed_unlevelled && mv $W/fixed $W/fixed_unlevelled
$PY $D/ai_level.py $W/fixed_unlevelled/package $W/fixed/package ${LEVEL:-1.0}   # K2: 1.0 (top step 1.125, inside EA's 1.101-1.130: ai_audit)
(cd $K/package && $PY $R/tools/korea/d2/fom_origin.py $R/$W/fixed/package)    # Aragon 48
(cd $K/package && $PY $R/tools/korea/d2/fom_shift_korea.py $R/$W/fixed/package $R/$W/fixed_fom/package)
rm -rf $W/fixed && mv $W/fixed_fom $W/fixed
(cd $K/package && $PY $R/tools/korea/d2/race_build.py)
(cd $K/package && $PY $R/tools/korea/d2/finish_d2.py $V)
$PY tools/korea/d2/brake_cap_korea.py $W/d2/package $W/d2cap/package
$PY tools/korea/d2/retable.py $W/d2cap/package
# lesson 8: fom_gate (Aragon's, EA's measure) found the 2025 fom_car 25 m late at T5 where fom_shift read 0: a forced pass
rm -rf $W/k2fom $W/k2cap
(cd $K/package && FOM_FORCE='{"f1_2025_vehicle_package": {"c2589": 25}}' $PY $R/tools/korea/d2/fom_shift_korea.py $R/$W/d2cap/package $R/$W/k2fom/package)
$PY tools/korea/d2/brake_cap_korea.py $W/k2fom/package $W/k2cap/package
$PY tools/korea/d2/retable.py $W/k2cap/package
$PY tools/korea/apply_values.py $W/k2cap/package                              # data/korea_values.json (Texas's downforce)
$PY ../MotorLand-Aragon/tools/aragon/fom_gate.py $W/k2cap/package/korea.erp
$PY $D/pace_gate.py $W/k2cap/package/korea.erp data/ai_pace_reference.json
$PY tools/korea/make_swofty_korea.py $W/k2cap/package work/k2/out $V addon/README.txt

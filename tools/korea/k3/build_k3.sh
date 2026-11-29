#!/bin/sh
# K3 (29 Nov 2026): from K2's unlevelled package (work/d2/fixed_unlevelled, build_k2.sh's), two changes measured on the
# user's K2 race (data/recordings/race_20261129_k2.txt, difficulty 60):
#   1 the AI levelled x1.0108: the 0.635 step (difficulty 60) from 1.160 to EA's median 1.173 (25 stock tracks)
#   2 the overtake point onto the main straight, as EA's Bahrain (markupfix_korea.py, lesson 11)
# Then K2's chain unchanged: fom_car from the timing line and shifted, race build, finish, caps, slider, values.
set -e
. tools/korea/env.sh
export PYTHONPATH="$PYTHONPATH:$D" D2W="$PWD/work/d2"
W=work/d2; R=$PWD; V=${1:-1.3.0}; LEVEL=${LEVEL:-1.0108}
rm -rf $W/fixed $W/fixed_fom $W/fixed2 $W/fixed3 $W/d2 $W/d2cap $W/k2fom $W/k2cap
$PY $D/ai_level.py $W/fixed_unlevelled/package $W/fixed/package $LEVEL
(cd $K/package && $PY $R/tools/korea/d2/fom_origin.py $R/$W/fixed/package)
(cd $K/package && $PY $R/tools/korea/d2/fom_shift_korea.py $R/$W/fixed/package $R/$W/fixed_fom/package)
rm -rf $W/fixed && mv $W/fixed_fom $W/fixed
(cd $K/package && $PY $R/tools/korea/d2/race_build.py) > $W/race_build_k3.log
(cd $K/package && $PY $R/tools/korea/d2/finish_d2.py $V) > $W/finish_k3.log
$PY tools/korea/d2/brake_cap_korea.py $W/d2/package $W/d2cap/package
$PY tools/korea/d2/retable.py $W/d2cap/package
export FOM_FORCE=${FOM_FORCE-'{"f1_2025_vehicle_package": {"c2589": 25}}'}   # lesson 8: fom_gate finds T5 25 m late again at K3
if [ -n "$FOM_FORCE" ]; then
  (cd $K/package && $PY $R/tools/korea/d2/fom_shift_korea.py $R/$W/d2cap/package $R/$W/k2fom/package)
  $PY tools/korea/d2/brake_cap_korea.py $W/k2fom/package $W/k2cap/package
  $PY tools/korea/d2/retable.py $W/k2cap/package
else
  cp -r $W/d2cap $W/k2cap
fi
$PY tools/korea/apply_values.py $W/k2cap/package
$PY ../MotorLand-Aragon/tools/aragon/fom_gate.py $W/k2cap/package/korea.erp

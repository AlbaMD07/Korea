#!/bin/sh
# K4 (4 Dec 2026), the publish audit's fixes (docs/reviews/KOREA_PUBLISH_AUDIT.md), from K3's package
# (work/d2/k2cap/package, build_k3.sh's). The AI and the line are K3's, unchanged (pace gate at K3's reference).
set -e
. tools/korea/env.sh
W=work/k4; V=${1:-1.4.0}; G=third_party_private/game/Dubai_game_files
mkdir -p $W
$PY tools/korea/k4/korea_flags.py work/d2/k2cap/package $W/flags/package $W/flags.json        # Korean flags (KMT standflags)
$PY tools/korea/k4/markup_k4.py $W/flags/package $W/markup/package $W/markup.json              # pit exit, lock-ups, celebration
$PY ../kuwait-f1-mod/tools/audit/community/kmt/sc_brakes.py work/d2/k2cap/package \
    $G/batch1/2025_asset_groups/environment_package/tracks/bahrain/ai/f1_safetycar_package/safety_car/safety_car.erp \
    $G/batch2/2025_asset_groups/environment_package/tracks/bahrain/wep/bahrain_common.erp $W/sc_res.erp $W/sc_brakes.json
$PY tools/korea/k4/swap_resources.py $W/markup/package $W/sc_res.erp $W/sc/package $W/sc_swap.json
$PY tools/korea/apply_values.py $W/sc/package                                                  # data/korea_values.json (K4's)
sed -i "s/\"version\": \"[0-9.]*\"/\"version\": \"$V\"/" $W/sc/package/manifest.json
$PY $D/pace_gate.py $W/sc/package/korea.erp data/ai_pace_reference.json
$PY ../MotorLand-Aragon/tools/aragon/fom_gate.py $W/sc/package/korea.erp
$PY tools/korea/make_swofty_korea.py $W/sc/package $W/out $V addon/README.txt

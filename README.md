# Korea (Korea International Circuit, Yeongam) for F1 25 (2026 season pack)

An audit and rebuild of Pajko's community track "Korea" (1.0.0) to EA's stock-track standard, by the method of
Dubai-Autodrome, MotorLand Aragón and Delhi (`docs/CONSTITUTION.md`) with the tools of Kuwait Motor Town. It is not
affiliated with EA, Codemasters, Formula 1 or the circuit. Builds containing Pajko's work are private.

| Path | Contents |
|---|---|
| `CLAUDE.md` | the standing rules |
| `docs/reviews/KOREA_AUDIT.md` | the audit of 1.0.0, check by check against EA, and the order of fixes |
| `docs/PLAN.md` | what is needed from the user, and the build order |
| `docs/LESSONS_KOREA.md`, `docs/LESSONS_CHECKLIST.md` | lessons, one per fix; every sibling lesson as a check |
| `data/source.json`, `data/korea_values.json`, `data/ai_pace_reference.json` | the received file's sha256; Korea's own database values with sources; the AI pace gate's reference |
| `data/audit_1.0.0/` | the audit's raw measurements |
| `builds/<tag>/NOTES.md` | each build: files, sha256, join commands, what changed, gates, what to test |
| `tools/korea/` | K1 (`build_k1.py`, `recell.py`, `make_swofty_korea.py`, `deliver.py`), the audit wrappers (`audit/`), and Delhi's D2 / D3 recipes copied for K2 / K3 (`d2/`, `d3/`: still Delhi's corners and figures, to adapt) |
| `third_party_private/` | git-ignored: Pajko's files and game files |

Build K1 (KMT, Dubai and Delhi checked out next to this repository; Pajko's zip unpacked in `third_party_private/src`):

    . tools/korea/env.sh
    $PY $K/audit/community/centerline_from_ai.py $ERP work/gamedata
    $PY tools/korea/build_k1.py $SRC work/k1 1.1.0
    $PY tools/korea/audit/run_lint.py work/k1/package work/gamedata work/k1/lint
    $PY $D/pace_gate.py work/k1/package/korea.erp data/ai_pace_reference.json
    $PY tools/korea/make_swofty_korea.py work/k1/package work/k1/out 1.1.0 addon/README.txt
    $PY tools/korea/deliver.py "work/k1/out/Korea International Circuit - 1.1.0_PRIVATE.swoftyaddon" builds/k1/out

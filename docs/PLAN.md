# Korea: plan

## 1. Where we are (28 Nov 2026)

- **Received:** Pajko's Korea 1.0.0 (`korea.zip`, sha256 in `data/source.json`): a Swofty addon around an EGO package
  on the new code `korea`, cloned from Zandvoort. The same make as his Delhi.
- **Audited** from its files: `docs/reviews/KOREA_AUDIT.md`.
- **K1 built (Swofty 1.1.0):** every mode's world, the collision under the cell limit, Korea's names, stats and
  database values. `builds/k1/NOTES.md`.
- **EA's game files received** (28 Nov, the same zip as Delhi's). **K2 built (Swofty 1.2.0):** the AI at EA's
  standard. `builds/k2/NOTES.md`.

## 2. Needed from the user

| # | What | Why |
|---|---|---|
| 1 | ~~EA's game files~~ **received 28 Nov**: the same `Dubai_game_files.zip` used for Delhi (sha256 `9a4cf336…`), as a Drive link. It holds Bahrain's archives, the AI library and `gamedatabases.2025.bin` | K2: the car-model byte check, EA's braking by difficulty, team gaps from similar tracks, ERS and fuel by rule, `dbcheck` / `opcheck`, Bahrain's markup |
| 2 | Confirm the ship code `korea` (Pajko's own; the Delhi precedent), or name a free stock code | KMT lesson 1 |
| 3 | K1 in game: does it load in every mode (Classic, F2 previous, a previous-season My Team or story event)? The menus show Korea's names? A Time Trial lap round the whole track (the re-celled collision) | the K1 question |
| 4 | After K2: a recorded race at difficulty 60, 5 laps or more | the cue (K3) and the AI's level in a race |
| 5 | Taste rules for Korea (kerb colours, anything seen in game) | scenery (K4) |

## 3. Build order

1. **K1 (built), "does it load in every mode, hold under the car, and carry its own names and values?"**
2. **K2 (built), "the AI at EA's standard"**: `tools/korea/d2/build_k2.sh`.
3. **K3 (built), from the K2 race:** overtake mode from lap 2 (EA's Bahrain), the AI at EA's median at difficulty 60
   (`builds/k3/NOTES.md`).
4. **K4 (built), the publish audit's fixes** (`docs/reviews/KOREA_PUBLISH_AUDIT.md`, `builds/k4/NOTES.md`).
5. **K5, "the cue where the user brakes"**: if the user braked at the red in K3's race (Delhi D3).
6. **Proposed:** the run-off seams; the back-straight start-light board; what the user sees in game.

Each build runs the gates (constitution §10) and works down `docs/LESSONS_CHECKLIST.md` before its zip.

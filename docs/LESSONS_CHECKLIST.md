# Every sibling lesson as a Korea check

Delhi's checklist (`../Buddh-F1/docs/LESSONS_CHECKLIST.md`, 27 Nov 2026), with Korea's status, extended with the
lessons the siblings added since (read 28 Nov 2026: Dubai 132–134, KMT H102–H103 / lessons 114–122, Aragón 47–48,
Delhi 1–20). Work down this list before every build and before calling an audit complete (Delhi lesson 6).

Status: **done** (checked; the result is in `reviews/KOREA_AUDIT.md`), **K1** (fixed in K1), **open**, **needs**
(waits on EA's files, the user's database, or the user).

## Identity, codes, database

| Mistake (source) | Check on Korea | Status |
|---|---|---|
| A new code crashed career weekends (KMT 1) | a free stock code, or the track's own code by the user's choice | `korea` kept, as Delhi (the user's choice there); confirm with the user; if a career weekend crashes, suspect the code first |
| The planned code was taken in the user's database (Aragón 1) | `db_codes.py` on the user's database | needs the database; `korea` clashes with Pajko's own Korea addon (the README says remove it) |
| A stock code brings its own rows (KMT 17 Nov; Aragón 25, 26) | `row_diff.py` | not needed (a new code: Zandvoort's clones) |
| The copy slot's values said wrong things: direction, pole side, tyres, date, weather, crowd colours (KMT H98; Dubai 104, 125, 132) | field by field against all stock rows (`data/korea_values.json`) | K1: direction ccw, pole right, position, weather, daylight, crowd colours, date, sprint → default, names, stats, length, corners |
| The slider and `lb_min_time` were the copy slot's (Dubai 66–67; Aragón 25) | `slider_check.py`: slider ÷ own records −0.5..+0.8% | done: FAIL (F1 2026 +5.5–6.0%); `lb_min_time` K1 from the slider; both again in K2 |
| Swofty refused number values (Dubai 114; KMT 16) | every op and override value a string | K1 |
| Swofty didn't apply `track_overrides` (Dubai 75, 104; Aragón 28) | every value also a `db.set`; op check | K2: `opcheck` on the user's database, ops re-pointed at Zandvoort's rows: 349, 0 problems (lesson 10); `dbcheck` 0 |
| Swofty addon shape (Dubai 70; Aragón 26) | x.y.z, `track.<name>`, minimal `swofty.json`, README inside | K1 |
| One install per code (community §2) | README: remove Pajko's own Korea addon first | K1 |
| Missing mode worlds crashed a career weekend (KMT H84) | a world for every mode | K1: 12 worlds (was 8) |
| Garage set per mode (Dubai 68; Aragón 25) | a set per mode world | done: PASS |
| An author's figures carried unchecked (Korea 3) | length, corners from the package and the official figures | K1 |
| Database fields left at the copy slot's that are not cosmetic: crowded rules, the broadcast map video (Dubai 132) | every field against all stock rows; crowded rules permanent-circuit | done: crowded rules Zandvoort's = 20/20/20 (fine); map video Zandvoort's (known issue) |
| Inherited figures never re-derived: fuel (Dubai 132) | KMT's fuel rule on the AI's lap | open: KMT's fuel rule not yet run (Pajko's figures kept; `dbcheck` clean) |

## Package contents

| Mistake (source) | Check on Korea | Status |
|---|---|---|
| Another track's identity shipped unseen: an intro flag, banners (Dubai 61) | `pkg_audit.py` | done: no leftovers; 8 Losail resources dead by name (WARN) |
| "Dead" or "foreign" was a tool's guess (Aragón 25) | confirm against EA's files before removing | needs EA's files |
| Placeholder menu art (Dubai 70; Aragón 41) | decode and look at every UI texture | done: all 17, Korea's own, flags right; 3 menu pictures the same shot |
| Duplicate crowd ids crashed the loading screen (Dubai 41) | unique ids, ≤ 120 a zone | done: 968 zones, 0 duplicates, ≤ 97 |
| Completeness against the donor (Dubai 69; Aragón 28) | `kuwaitpkg.completeness` | needs EA's files |
| Markup type by type against EA (KMT 26 Nov; Dubai 132, 134; Korea 15) | inventory against Bahrain; every element typed | K4: pit exit typed, lock-ups and celebration by Bahrain's rule |
| A markup reference that resolves to nothing (KMT 122) | every markup id resolves in the archive | open (K2 markup) |
| The resource MD5 left stale after a change (Korea 2) | lint `integrity` | K1: PASS |

## AI

| Mistake (source) | Check on Korea | Status |
|---|---|---|
| Records laid out from gate 0 (community 1; Aragón 48) | `origin_test` ±10 m, every package including `fom_car` (`fom_gate`) | K2: −2 m PASS; `fom_gate` PASS both packages (lesson 8) |
| A generated car model (community 3) | `grip.py`; byte compare with EA's | K2: every team's 7 table types replaced by Bahrain's (38 folders) |
| One braking factor for every speed and difficulty (community 12) | braking by difficulty × speed band | K2: 23.5 → 35.9 m/s² (EA 23.7 → 37.3) |
| A calibration lost in a rebuild (Dubai 47) | `pace_gate.py` reference | K1: reference = 1.0.0 (84.45 / 96.13 s), PASS |
| Level judged by lint only (Dubai 17, 65) | `ai_difficulty` against 28 EA tracks | K2: top step 1.125, 0.635 1.160, inside EA's band (factor 1.0, lesson 9) |
| Records over the car's braking (Dubai 56; Delhi 16) | `ai.pace`; `brake_cap` last | K2: at most 0.99×; lint `ai.pace` PASS |
| Spikes (Dubai 66) | no step > 40 km/h | done: PASS (18.1) |
| The generic car braking late (Dubai 73; Aragón 48; Delhi 14) | onset of every package within 7.5 m; `fom_gate` | K2: `fom_gate` PASS; onsets WARN (2025 McLaren +20 m in the T11–T12 complex, F2 +10 m) |
| Braking modifiers ≠ 1.0; curvature outside 0.81–1.50 (Dubai 66) | every brake-line setting | open: K2 |
| Safety car brake lines by order, not corner (KMT H102 / 115) | curvature per corner by radius (`sc_brakes.py`) | K4: Bahrain's by radius (were 1.0) |
| No brake line where a human brakes (Dubai 64) | every braking corner has a line | open: K2 |
| Slider and `lb_min_time` taken for pace levers (Dubai 116–122) | race pace only through records, confirmed by a race | rule |
| One race judged a lever (KMT 17, 21) | laps 2–5, the AI's own laps | rule |
| A new line left the pit route on the old one (community §2) | `pit_drift.py` after the solve | open: K2 |
| Kerb margins measured on paint (community 5; Delhi 10, 12) | `margin_line.py` / `margin3`, apex round 2 | K2: 0 points under 1.4 m (two rounds; lessons 6, 7) |
| Pit lines numbered among the track's (Delhi 11) | where each brake line's gate lies | open: K2 |
| A capped solve (Delhi 13) | accepted only when the gates pass | open: K2 |
| Two EA yardsticks of the level disagree (Delhi 15) | Dubai's records ÷ physics wins | rule |
| Pit limiter line and database limit apart (Delhi 17) | the line by its settings; 80 km/h both | open: K2 |
| Onset found by the last rise in speed (Delhi 5) | onset by deceleration | rule (`onset_by_package.py`) |

## The cue and line

| Mistake (source) | Check on Korea | Status |
|---|---|---|
| Five builds of theory before the game's rule was measured (Dubai 42–48) | the user's own braking (`cue_race.py`) | needs a race on K2 |
| A cue shift took in another corner (Dubai 50) | every unmoved apex at its unshifted speed | K3 |
| Exit restore broke the rule's slowest point (Delhi 18) | no exit restore where it moves the slowest point | K3 |
| Line display late (Dubai 18) | `drl` ahead of every braking zone | K2: markup gate PASS |
| Gear shown mid-corner (Dubai 53; Delhi 7) | gear zones ~150 m before braking, dense centreline | K2: 150 m before braking, markup gate PASS |
| DRS / straight-mode ends (community §2) | end inside the braking zone | open: K2 |
| Overtake points (community §2) | EA's rule | open: K2 |
| Measured in route metres after `vporigin.install` (Delhi 8) | timing-line metres first | rule |

## Pit lane (Aragón's `PITLANE_CHECKLIST.md`; Dubai 115–130)

| Mistake (source) | Check on Korea | Status |
|---|---|---|
| The car in pit and main lists at once (Aragón 42) | `pitvol.py` | open: K2 |
| Safety car parked at the exit (checklist §2) | inside the limiter | open: K2 |
| F1Garage facing (Aragón 40) | Bahrain's +11.5° | done: +10.9..+11.8° PASS |
| Walls across garage mouths and paths (Dubai 118, 123, 128) | every path | done: 25 paths clear |
| Pit gates off the ground (Dubai 119) | within 0.1 m | done: PASS |
| Track and pit told apart by the track-space zones (KMT H111) | `pit_zones.py`, Aragón `pitvol` against EA's | done: PASS (30.5 m garage side) |
| A tool copied from another track carries its assumptions (KMT H112) | run on a small case, draw it | rule |

## Collision, ground, scenery

| Mistake (source) | Check on Korea | Status |
|---|---|---|
| **Cells past ~1,024 dropped; a car falls through (KMT H41; Korea 1)** | lint `collision.cells` | K1: 1,115 → 829, same triangles |
| Add by inserting into cells, not repacking (KMT H103 / 119) | any later collision addition | rule for K4 |
| Invisible walls; barriers without collision (Dubai 58, 60; Korea 13) | both ways, walls drawn as lines | done: PASS (publish audit) |
| Holes and steps (KMT 3–4; Dubai 13, 59) | lint `collision.*` | done: 119 holes off the road (FAIL), 0 steps; K4 proposal |
| A lint check passed on nothing (KMT H102 / 114; Delhi 4) | count what each check measured | done: 7 not measured |
| A probe number believed without a look (Dubai 37, 54) | the user's look in game | rule (no renders) |
| A metric reads the track's shape as a defect (Dubai 133; Delhi 20) | test a metric on a known case | rule |
| Start lights at the donor's place (Dubai 113) | 25–35 m ahead of pole, hung | done: 27 m, 5.5 m up, on the gantry; a back-straight board proposed for removal |
| Podium, crowd on roofs, crowd facing (Dubai 117, 131; Aragón 33–34) | against where EA puts them | the user's look in game |
| Country flags dull or missing (Dubai 49, 79; Korea 14) | Korean flags trackside, full colours | K4: 110 of 203 Korean |
| Blocks along a line overlapping; a free-ground map incomplete (KMT H103 / 120–121) | for any placement | rule for K4 |
| Marshals: count the stock track's first (Aragón 47) | `MarshalPlacement` against Bahrain (32) | needs Bahrain's files |

## Process

| Mistake (source) | Rule on Korea |
|---|---|
| Sources gone after a container restart (Dubai 4) | sha256 recorded (`data/source.json`); ask for EA's files on day 1 |
| Disk filled mid-build (Dubai 39; Aragón 11, 23, 25, 38) | `df` first; delete stage copies |
| An edited running script (Dubai 94) | never edit a build script while it runs |
| A change that changed nothing (Dubai 36, 92, 99) | same numbers after a change is a bug until shown otherwise |
| A stale copy of another project's tool (community 16) | fetch the sibling's latest branch before reusing a tool |
| A drastic change unasked (Aragón 44) | propose with what it changes and costs; wait for a yes |
| A shortcut not proved (Aragón 20, 23) | prove byte-identical or same checks |
| `git add -A` staged a private build (Delhi 9) | exact ignore patterns; read `git status --short` before every commit |

## Added by the publish audit (4 Dec 2026)

| Mistake (source) | Check on Korea | Status |
|---|---|---|
| A paired field left at the copy slot's (Korea 16) | `MirrorSafetyCarOnGrid` with `PoleOnRight`; the pit limit with the limiter line and the pit sign | K4 |
| An invented enumeration value (Korea 17) | EA's own value for the case | K4: nationality `default` |
| Classic-car slider tables missed (Korea, finish_d2) | every `ai_track_difficulties` package the copy slot carries | K4: 24 scaled |
| The broadcast map video, trivia (Dubai 132; KMT) | listed | KNOWN |

# Korea 1.3.0: the publish audit (4 Dec 2026)

The user, after K3's race ("Amazing race"): audit the whole track "like you're about to publish it and it would be
embarrassing for the audience to find mistakes", in mechanics, visuals and texts. This is that audit: an inventory of
every part against EA's stock tracks (Dubai 132: by inventory, not by symptom), every sibling lesson up to 4 Dec
(`docs/LESSONS_CHECKLIST.md`; no sibling has added a lesson since 28 Nov), and K3's race. The fixes that follow EA's
own rule went into K4 (`builds/k4/NOTES.md`); the rest are proposals or known issues.

Verdicts: **PASS**; **FIXED (K4)**; **PROPOSAL** (a change to collision, scenery or layout: waits for the user's yes,
CLAUDE.md); **KNOWN** (no way to fix it here); **WARN** (differs from EA, within reason).

## 1. The race (K3, difficulty 60, `data/recordings/race_20261204_k3.txt`)

| Check | K3 | Stock / EA | Verdict |
|---|---|---|---|
| Fastest AI best ÷ your best | 1.027 | your stock ~1.026 | PASS |
| Winning margin | 12.1 s | your stock ~9.6 s; Delhi 12.2 | PASS |
| Retirements, stops away from the pits | none | none | PASS |
| AI under 60 km/h | T1 queueing (20 of 84 laps), T3 (6); the AI's median minimum at T1 77 km/h, yours 73–83 | — | WARN: traffic at the end of the overtake and DRS run, not slow AI |
| Overtake mode on lap 1 | detection at 0.877 of the lap (K3) | EA's Bahrain 0.910 | PASS by design (your verdict welcome) |
| Your braking against the red | T1 13, T3 19, T4 36 m before it; T10 18 m after it; T15 9 m before | Delhi D3's rule: your consistent braking is the target | **QUESTION**: were you braking at the red? If so, K5 moves the red to you (Delhi D3) |

## 2. Texts and database (every field Korea inherits from Zandvoort, `data/korea_values.json`)

| Item | K3 | Fix | Verdict |
|---|---|---|---|
| `nationality` | netherlands (Zandvoort's) | `default`: EA's own value for a track without one (Sochi); the database has no Korean nationality (25 in use) | FIXED (K4) |
| League event text | Zandvoort's (`…desc_nld`) | Korea's own (lang.set): "A 5.6 km anticlockwise circuit in Yeongam…" | FIXED (K4) |
| `MirrorSafetyCarOnGrid` | False | True: EA pairs it with pole on the right (6 of 7 tracks), Korea's pole is on the right | FIXED (K4) |
| Pit speed limit (f1) | 60 (Zandvoort's) | 80, as the AI's limiter line (K2) and the pit-lane sign texture (80) | FIXED (K4) |
| Pit-stop time dry / wet | 29 / 34 (Zandvoort's) | 26.5 / 31.5 (EA's fit, 0.40 × Korea's 18.4 s pit loss + 19.32); F2 39 / 44 | FIXED (K4) |
| Safety car (f1) | Aston Martin (Zandvoort's) | Mercedes (the neighbours'; the Korean GP's) | FIXED (K4) |
| Trophy | Zandvoort's | the neighbours' (Texas, Singapore, Shanghai: `trophy_open_b`) | FIXED (K4) |
| Swofty classic-car difficulty tables (`f1cg_*`, 24) | Zandvoort's lap times (~68–78 s) | scaled per step by Korea's F1 2026 table over Zandvoort's (Dubai `slider.py`) | FIXED (K4) |
| Names, stats, direction, pole, weather, crowd colours, date, lengths | K1–K3 | — | PASS |
| Trivia, practice programmes, specialist objectives, hero shots | none (a new code gets no career rows under activation; KMT) | — | KNOWN: nothing wrong shows, nothing Korean either |
| Broadcast track-map video | Zandvoort's (`track_map/zandvoort.bk2`) | none possible (Bink 2) | KNOWN |
| Tyre grip modifier, ERS factors | Zandvoort's | kept: calibration; K3's race matched your stock gap (KMT H99) | PASS (kept with reason) |
| Commentator override | Zandvoort's `commentator2_alt1` | = the neighbours' | PASS |
| Op check | — | 397 `db.set`s on your database, 0 problems; `dbcheck` 0 | PASS |

## 3. Mechanics

| Check | Measure | EA | Verdict |
|---|---|---|---|
| Track markup inventory | 171 elements vs Bahrain's 168, type by type | — | see below |
| `pitlane_exit_zone` | Pajko's has **no attribute** (the only one of 171): the game can't read it | Bahrain's has `pitlane_exit_zone` | FIXED (K4) |
| AI lock-up zones | Pajko's two sit **after** their corners (31–98 m past T1's slowest point; 214 m past T3's): carried by lap fraction | Bahrain: five, in the heaviest braking zones, ending 10–28 m before the slowest point | FIXED (K4): T1, T3, T4, T10, T15 |
| Pit lock-up zone | inside the limiter (0.389–0.419) | the pit entry (Dubai 134) | FIXED (K4) |
| AI celebration (winner's in-lap) | missing | Bahrain has it (0.9785 → 0.0599) | FIXED (K4) |
| `ai_override` (blocking / overtaking limits) | none | Bahrain 3 (its own esses and complexes) | WARN: track-specific choices, no rule to carry |
| Crowd excitement zone ids | 250 references; some are Bahrain's own ids; none can be traced in either archive (Bahrain's ids aren't in its crowd file either) | — | not measurable (KMT 122) |
| Safety car per-corner settings | curvature modifiers 1.0 at every corner | Bahrain 1.05–1.16 by corner (KMT H102) | FIXED (K4): Bahrain's by nearest radius (1.05–1.11) |
| Pit volumes (KMT H111, Aragón `pitvol`) | garage side 30.5–31 m from the lane; pit-wall side 3 m; no main volume over the lane | Bahrain 40 / 4.5; Kyalami 26 / 3 | PASS |
| Pit system | 24 / 12 / 12; 25 paths clear; gates on the ground; F1Garage +10.9..+11.8° | Bahrain +11.5° | PASS |
| Start lights | over the grid 27 m ahead of pole, 5.5 m up, on the gantry; a repeater 88 m back | Bahrain 30.3 m, 5.7 m | PASS |
| A third start-light board | on a gantry on the back straight (2,153 m) | none seen at EA | PROPOSAL: remove |
| Invisible walls / drawn walls without collision | every wall-collision triangle within 25 m of the track has a drawn barrier; the drawn barriers stand on wall collision (plan views, lesson 13) | — | PASS |
| Collision holes (lint) | 119 thin seams in the run-off grass, 0.5–1.1 m², 1.4–15 m past the edge | 0 | PROPOSAL: seam plugs inserted into cells (KMT 119) |
| Track-space overlap / reach | 3 points / 34 m², at the T1 complex and T4–T5 | 0 | WARN |
| AI in the wet and low grip | lap ratio by grip within 3% of Bahrain's at every step | — | PASS |
| AI pace, origin, `fom_gate`, `ai.pace`, cells, spikes | K3's | — | PASS |

## 4. Visuals (431 colour textures decoded and looked at; plan views; no renders, the rule)

| Check | Finding | Verdict |
|---|---|---|
| **Flags in the crowd** | **203 flags, not one Korean**: Brazil 81, Spain 59, Mexico 36, England 27 | FIXED (K4): 110 Korean (74 waving, 36 large), by KMT's `standflags` (clones under new names; EA's core flags untouched) and the official construction (`taegukgi.py`, checked against Pajko's own flag texture) |
| Another track's art on screen | Losail desert biome, satellite and grading textures (Qatar's coast, Losail's outline) are in the archive but bound only to unused materials: not drawn | PASS (dead weight) |
| Physics debug labels ("DUSTY DRY TARMAC", "SOCK CONC") | bound to the collision's debug view only, as EA's | PASS |
| Sponsor boards, team garages, pit sign | 2026 teams, F1 partners; the pit sign reads 80 (now the limit) | PASS |
| Terrain materials | Pajko's own (asphalt, grass, kerbs); Losail's water (4%, the marina) | PASS |
| Crowd | 968 zones, 0 duplicate ids, at most 97 a zone, 21,847 people (Bahrain 2,716 / 124 / 34,538) | PASS |
| UI art | Korea's own; flags right; 3 of 5 menu pictures the same shot | KNOWN (no renderer here) |

## 5. What's left, in order

1. **Your answer on the red:** were you braking at its start in K3's race? Then K5 moves T1, T3, T4 and T15's red
   to where you brake and T10's later (Delhi D3, lesson 18).
2. **PROPOSAL, collision:** plug the 119 run-off seams (every existing triangle kept; KMT 119). Changes the collision.
3. **PROPOSAL, scenery:** remove the back-straight start-light board.
4. **KNOWN:** the broadcast map video; no trivia; the repeated menu picture.

# Korea 1.0.0 (Pajko): the audit against EA (28 Nov 2026)

Constitution Part III, run on Pajko's Korea 1.0.0 as received (`data/source.json`), from its own files. EA's game
files are not on this container: checks that need them are marked **needs EA**, and the AI checks use EA's committed
figures (Dubai `data/ai_difficulty_ea.json`, the stock medians in the reviews), as Delhi's first audit did (Delhi
lesson 3). Raw results: `data/audit_1.0.0/`.

Pajko's Korea is the same make as his Delhi (`../Buddh-F1/docs/reviews/DELHI_AUDIT.md`): a new code (`korea`), copy
slot Zandvoort, donor names Losail's, 8 worlds, KMT-style AI folders. It differs in two ways: it ships as a Swofty addon
of its own (362 ops, 351 of them `db.set`s on the new code), and its collision is over the game's cell limit.

## 1. Identity and safety

| Check | Korea 1.0.0 | EA / rule | Verdict |
|---|---|---|---|
| Track code, copy slot | `korea` (new), `zandvoort` | a free stock code (KMT 1); Delhi kept its own code (the user, 27 Nov) | kept, as Delhi: confirm with the user |
| Pajko's ops resolve | 583 values (351 `db.set`s, the manifest's overrides): 0 miss Zandvoort's rows | every op resolves (`opcheck`) | PASS (`opcheck_zandvoort.py`; the user's database confirms later) |
| `pkg_audit` | 8 Losail resources unreferenced by name (5 terrain materials, the quadtree, 2 PVS) | none foreign | WARN, as Delhi: confirm against EA's files before removing (Aragón 25) |
| UI art (all 17 decoded and looked at) | Korea's own; the flags right (red over blue, geon top left); 3 of the 5 menu pictures are the same grass-level shot | no other track's art | PASS (the repeated shot: cosmetic) |
| Private art | Pajko's files git-ignored; builds `*_PRIVATE` | — | PASS |

## 2. Lint (`kuwaitpkg.lint`, Pajko's names: `tools/korea/audit/run_lint.py`)

| Check | 1.0.0 | Verdict |
|---|---|---|
| integrity | 8,519 resources | PASS |
| **collision.cells** | **1,115 cells**; the 91 past 1,024 lie on the track (0 m from the centreline) | **FAIL**: KMT H41, past ~1,024 the game drops cells and a car falls through |
| collision.holes | 119 holes, 0.5–1.1 m², all 1.4–14.8 m past the track edge (run-off ground), on both sides round the lap | FAIL (off the road) |
| collision.steps | 0 | PASS |
| trackspace.overlap | 3 points | FAIL, small (Delhi: the layout) |
| trackspace.road / reach | 0 m² / 34 m² reachable without a volume | PASS / WARN |
| ai.gates | 399 of 399 on the ground | PASS |
| **ai.pace** | 38,016 records; braking up to 7.22× the car's limit, acceleration +22 m/s² beyond it | **FAIL** |
| surface.drawn, visual.kerb_cover, scene.placement | raise errors on Pajko's names | not measured |
| scene.* (drivable, tall, stand_back, seating), board_fight, zfight | 0 objects measured | not measured (Delhi lesson 4) |
| db.integration | no database | not measured |

## 3. Collision and ground

- **Cells (FAIL):** 1,115. KMT's packer at its own settings gives 1,056–1,133 (Pajko's cells are vertex-bound: up to
  1,020 vertices). With leaves of up to 72 triangles (his own collision has 744 leaves over EA's 57, up to 82) it gives
  **829**, the same 173,117 triangles and surfaces (`tools/korea/recell.py`), as KMT re-celled Autopolis (1,065 → 894)
  and Mugello (1,118 → 858). **Fixed in K1.**
- **Holes:** 119 gaps in the run-off ground, off the road. Filling them changes the collision: a proposal (§11).
- `barrier_gaps` (drawn walls against collision walls): **needs** his barrier names mapped (as Delhi).

## 4. AI (`tools/korea/audit/ai_audit.py`, `origin_test`, `onset_by_package`, `margin_line`)

| Check | Korea 1.0.0 | EA | Verdict |
|---|---|---|---|
| AI route / lap | route 5,529 m; official 5,615 m | — | — |
| Top speeds, ERS modes 0 / 1 / 2 | 285.8 / 290.4 / 294.0 km/h | 297 / 312 / ~330 | FAIL |
| Overtake gain | **+3.5 km/h** | +9.5..+27 (median 19.1) | **FAIL** |
| Acceleration tables (McLaren 2026) | 294.4 / 289.2 / 339.3 | Bahrain's exactly | PASS by figures; byte compare **needs EA** |
| Pace, target ÷ model | 0.9841 / 0.9569 | 1.0025 / 1.0084 | FAIL (1.8–5.1% quick) |
| Braking by difficulty (hardest 50 m above 250 km/h) | 38.7–39.4 m/s² at every step | 23.7 at the bottom → 37.3–37.6 at the top | **FAIL** (flat, as Delhi) |
| Per-record braking ÷ the car | median 1.16, max 1.73 | 0.85–0.98 | **FAIL** |
| Acceleration beyond the car | median +10.6, max +20.6 m/s² | +1..+3 | FAIL |
| Spikes | 18.1 km/h | < 40 | PASS |
| Shape spread (McLaren dry) | 2.97% | ~4.5% | WARN |
| Line smoothness | TV 0.121 /km, step 0.0113 | 0.063–0.30; 0.004–0.019 | PASS |
| **Line margin to kerbs** (`margin_line`) | **1,083 m under 1.4 m**; 0.0 m at worst (on the kerb) | 0 m under 1.4 m (`SHRINK_M` 1.5) | **FAIL** |
| **Records origin** (`origin_test`) | **−30 m** (IQR 10) | ±10 m | **FAIL** |
| Packages ÷ F1 2026 | 2025 0.977–0.979 (EA 0.986–1.002); F2 1.125–1.143 (EA 1.095–1.113) | | FAIL |
| AI level (records ÷ physics, 28 EA tracks) | top step 1.088; difficulty 0 1.208 | top p10–p90 1.101–1.130 | FAIL (top step quicker than every EA track) |
| Onset by package (team vs McLaren) | 2025 cars and F2 brake 5–60 m earlier; Ferrari 2026 65 m late at one complex | within 7.5 m | FAIL |
| Team gaps | spread 1.25% | from similar stock tracks | needs EA (`similar.py`) |
| Slider ÷ records | F1 2026 1.055–1.060; 2025 1.039–1.056 | −0.5..+0.8% | FAIL |

## 5. Cue and line

The cue is set from the user's own braking (Delhi lesson 18) after the AI rebuild; nothing measured before then
counts, because the records move.

## 7. Markup carried over (`markup_dump.py`)

| Zone | 1.0.0 | Verdict |
|---|---|---|
| Line display (`drl`) lead before braking | 4–295 m; none before the braking at 1,510 and 2,321 m | FAIL (rebuild after the AI) |
| Suggested gear lead | 81–594 m; none at 3,621 m | FAIL (EA: ~150 m) |
| Marshal light zone 13 | crosses the timing line | WARN |

## 8. Packaging per mode

| Check | 1.0.0 | Verdict |
|---|---|---|
| Worlds | 8: no `classic`, `f1_previous_story`, `f1_previous_myteam`, `f2_previous` | FAIL (KMT H84). **Fixed in K1** |
| Grid, boxes, garages | 24 / 12 / 12; a garage set per mode | PASS |
| Pit paths, gates, F1Garage facing | 25 paths clear; gates within 0.1 m; +10.9..+11.8° | PASS (Bahrain +11.5°) |

## 9. Database (inherited from Zandvoort, `data/korea_values.json`)

| Value | 1.0.0 | Korea's own | Verdict |
|---|---|---|---|
| `length_metres`, `numberOfCorners` | 4,428 / 15 (match nothing here) | 5,615 / 18 | **Fixed in K1** |
| `direction` | Zandvoort's cw | ccw (measured) | **Fixed in K1** |
| `PoleOnRight` | Zandvoort's False | True (measured) | **Fixed in K1** |
| Names | all "lng_nationality_south_korean" | Korea International Circuit, Korean Grand Prix, Yeongam, KOR | **Fixed in K1** |
| Menu stats | Zandvoort's | 5.615 km, 18, 55 laps, 1:39.605 Vettel 2011 | **Fixed in K1** |
| Position, weather, daylight, crowd colours | Zandvoort's | Yeongam; Suzuka's (EA's nearest); Taegukgi red, white, blue | **Fixed in K1** |
| 2026 weekend | Zandvoort's sprint, 23 Aug | a normal weekend, 4 Oct | **Fixed in K1** |
| Downforce, performance type | Zandvoort's high | Shanghai's medium / Balanced | Fixed in K1 (to confirm with `similar.py` and the user) |
| `lb_min_time` | Zandvoort's 66.1 s | 90.719 s (0.933 × the slider at 100) | Fixed in K1; again in K2 |
| ERS race cap | 9.0 MJ | 7.97 MJ (1.42 MJ/km) | **Fixed in K1** |
| ERS qualifying, deploy | 8.5 MJ; 0.7 / 0.1 | net-zero rule | K2 (needs the AI's lap) |
| Fuel | Pajko's (2026 race margin 3.2 kg; EA ~6) | KMT's fuel rule | K2 |
| Pit limit, pit loss | Zandvoort's 60 km/h | EA's 80 with the limiter line (Delhi 17) | K2 |

## 10. Scenery

No renders (the rule). Lint's scene checks can't read Pajko's names (not measured). The user's look in game decides;
nothing is proposed until it is asked for.

## 11. The verdict and the order of fixes

1. **K1 (built, 1.1.0): loads and holds.** The worlds; the collision re-celled under the limit; Korea's own names,
   stats and database values; the ERS race cap; every value a string, every value a `db.set`. Needs nothing from the
   user.
2. **K2 (built, 1.2.0): the AI at EA's standard** (Delhi D2's recipe, `tools/korea/d2/build_k2.sh`; `builds/k2/NOTES.md`:
   every §4 FAIL above now passes EA's figures). The car model
   byte-checked; the line solved at 1.5 m (`margin3` 0 under 1.4 m); records re-timed from the timing line with EA's
   braking by difficulty; the level into EA's band; packages, team gaps, slider, `lb_min_time`, ERS (qualifying cap,
   deploy), fuel, the pit limiter and limit, overtake point, `drl` and gear zones, DRS / straight-mode ends, pit pace.
3. **K3: the cue,** from a recorded race on K2 (the user brakes where they brake; Delhi lesson 18).
4. **K4, proposed: the 119 run-off holes** (plugged by KMT's seam plugs on the drawn ground's height, every existing
   triangle kept; KMT 119: insert into cells, never repack after adding), and anything the user sees in game.

## 12. After the user's K2 race (29 Nov 2026)

| Finding | Measure | Fix |
|---|---|---|
| Overtake mode on lap 1 | K2's detection at 0.077 of the lap; EA's Bahrain at 0.910 (one point, onto the main straight) | K3: 0.877, onto the main straight (lesson 11) |
| AI too quick at difficulty 60 | fastest AI best ÷ user best 1.007 (stock ~1.026); won by 6.7 s (stock ~9.6); quicker all round; 0.635 step 1.160 against EA's median 1.173 | K3: ×1.0108, the 0.635 step at EA's median (lesson 12); confirm with a race |

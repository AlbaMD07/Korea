# K2 / Swofty 1.2.0: the AI at EA's standard (28 Nov 2026)

**The question:** does Korea's AI drive like EA's on EA's stock tracks: its line, pace, braking, difficulty levels,
packages, pit lane and markup?

Built from K1 with the user's game files (`Dubai_game_files.zip`, sha256 `9a4cf336…`, the same as Delhi's; md5 of all
77 files checked), by Delhi D2's recipe (KMT's Portimão method, Dubai's and Aragón's gates). The recipe is
`tools/korea/d2/build_k2.sh`.

## 1. The files

| File | Bytes | sha256 |
|---|---|---|
| `Korea International Circuit - 1.2.0_PRIVATE.swoftyaddon` (joined) | 1,019,295,837 | `5ca0ebd73841a96ec010d9a79d228c123553ac11338116f485a1bd2666e4727f` |
| `.part0` | 419,430,400 | `0f6ebc1f43e6685d413be2d29f30e463bb878235ff8ab619d18c4421945b4bc6` |
| `.part1` | 419,430,400 | `0434918493c19dfaf386c76cad623a9195b343ba55f56b9fdaa344b339c13893` |
| `.part2` | 180,435,037 | `11f4df17c37667ffe0debf9e0345ae6de42ae357854cdc5c05b8eb5dd8337a2e` |
| `korea.erp` inside | — | `5f7a6dc72140418c89a8b164562239c35fb7bf2b6c5847bad20ad7fe047390e4` |

## 2. Join and check (Windows)

    copy /b "Korea International Circuit - 1.2.0_PRIVATE.swoftyaddon.part0" + "Korea International Circuit - 1.2.0_PRIVATE.swoftyaddon.part1" + "Korea International Circuit - 1.2.0_PRIVATE.swoftyaddon.part2" "Korea International Circuit - 1.2.0_PRIVATE.swoftyaddon"
    certutil -hashfile "Korea International Circuit - 1.2.0_PRIVATE.swoftyaddon" SHA256

The hash must read `5ca0ebd7…727f`. Remove 1.1.0 (and Pajko's Korea) from Swofty first: they share the code `korea`.

## 3. The base

- K1 / 1.1.0: `korea.erp` `c9c78590…`.
- Pajko's 1.0.0: `korea.zip` `49f23be4…`.

## 4. What changed, and why

| Item | 1.0.0 / K1 | K2 | Rule (source) |
|---|---|---|---|
| AI car model | Pajko's (2026 McLaren's acceleration read as Bahrain's) | every team Bahrain's 7 table types (38 folders) | KMT community 3 |
| Racing line | within 1.4 m of a kerb for 1,083 m, 0.0 m at worst | solved on the asphalt between the white lines, 2 rounds: 0 points under 1.4 m | `SHRINK_M` 1.5, `margin3`; Delhi 10, 12; Korea 6, 7 |
| Records origin | −30 m | −2 m (IQR 12) | `origin_test` ±10 |
| Top speeds, overtake gain | 285.8 / 290.4 / 294.0; +3.5 km/h | 297.3 / 312.0 / 332.0; +20.0 km/h | EA 297 / 312 / ~330; +9.5..+27 |
| Pace, target ÷ model | 0.9841 / 0.9569 | 1.0020 / 1.0060 | stock 1.0025 / 1.0084 |
| Braking by difficulty (hardest 50 m) | 38.7–39.4 m/s² at every step | 23.5 → 35.9 | EA 23.7 → 37.3–37.6 |
| Braking ÷ the car, per record | up to 1.73× (lint: 7.22×) | at most 0.99×; acceleration ≤ +3.0 m/s² | lint `ai.pace` PASS (first time) |
| AI level (records ÷ physics, 28 EA tracks) | top step 1.088 (quicker than every EA track) | top 1.125 (EA p10–p90 1.101–1.130); 0.635: 1.160 (EA 1.153–1.198); no levelling needed (factor 1.0) | Dubai 65; Korea 9 |
| Car packages ÷ F1 2026 | 2025 0.977–0.979; F2 1.125–1.143 | 2025 0.986–1.002, world 1.000–1.016, F2 1.095–1.113: EA's medians | `pkgpace` |
| Team gaps | Pajko's | from Texas and Singapore, the stock tracks most like Korea (`similar.py`: 1.60, 2.11) | KMT `teambalance` |
| Generic car (`fom_car`) | from gate 0, 2025 and 2026 | from the timing line; braking within 10 m of McLaren's | Aragón 48 `fom_gate` PASS both; Korea 8 |
| Slider, `lb_min_time` | slider 5.5–6% slower than the records; K1 90.719 s | slider ÷ records 1.0000; 86.977 s | Dubai `slider.py`; Aragón 25 |
| ERS | race cap 7.97 MJ (K1); qualifying 8.5; deploy 0.7 / derate 0.1 | race 7.97 MJ; qualifying 8.0 MJ (net +0.02 MJ a lap); deploy 0.85, derate 0.3, torque 0.8 | KMT community 7 |
| Overtake point | Pajko's | onto the long run from T1 to T3 | EA's rule |
| Line display, suggested gear | none before two braking zones; gear 81–594 m | ahead of every braking zone; gear 150 m before braking | KMT `drlfix`; Dubai 53 (markup gate PASS) |
| DRS / straight mode | ended 29–48 m before braking | end in the braking zone; partial twins | KMT community §2 |
| Pit lane | Pajko's pit pace (306 km/h spikes at the entry); limiter line 18 at 60 km/h; database limit 60 | pit pace rebuilt (33.5 s through the lane); line 18 at the limiter's start, 80 km/h; database limit 80 (EA's majority); safety car inside the limiter | KMT `pitpace`; Delhi 17; Aragón PITLANE §2 |
| Sound zones | Pajko's | 14 pass-by zones; fence whooshes 1,080 m left, 769 m right | KMT |
| Downforce, performance type, tyre wear | K1: Shanghai's (a guess) | Texas's: high, HighDownforce, Medium (`similar.py`'s nearest) | Delhi 19 |

## 5. Gates

| Gate | Result |
|---|---|
| Lint | `ai.pace` PASS (was FAIL); `integrity`, `collision.cells` PASS. Unchanged from K1: 119 run-off holes, `trackspace.overlap` 3 points; 7 checks not measured |
| Pace gate (new reference, with its reason) | PASS; spikes PASS (13.4 km/h) |
| `origin_test` | −2 m PASS |
| `fom_gate` (Aragón) | PASS both packages |
| `margin3` | 0 points under 1.4 m PASS |
| Markup gate | PASS |
| Slider ÷ records | 1.0000 PASS |
| `dbcheck` (your database) | 0 PASS |
| `opcheck` (your database; ops re-pointed at Zandvoort's rows, lesson 10) | 349 `db.set`s, 0 problems PASS; `opcheck_zandvoort.py` 619 values, 0 misses |
| Pit system | 24 / 12 / 12; 25 paths clear; gates on the ground |
| `pkg_audit` | 8 Losail resources unnamed (WARN, as 1.0.0) |
| Onset by package (report) | the 2025 McLaren 20 m after the 2026 McLaren at the T11–T12 complex (onset not comparable in a complex, `cue_check`); F2 up to +10 m at T10: WARN |
| Cue (`cue_check`, report) | red 7–24 m after a lap-sim human's braking point at T1, T3, T4, T10, T14, T15; **T9 (3,555 m, 270 km/h) +36 m early**: K3 sets them from your braking |

## 6. What to test

1. Remove 1.1.0 (and Pajko's Korea) from Swofty, add 1.2.0. Does it load?
2. **A race at difficulty 60, 5 laps or more, recorded,** braking at the very start of red where you can.
   - Does every AI car finish? Is the gap to you as on your stock tracks (~1.027 your best ÷ the AI's best)?
   - Send the recording: K3 sets the red at each corner from where you brake (Delhi D3).
3. One lap with equal performance on (the generic car's cue).
4. A pit stop: entry, box, exit, and the drive out of the garage in practice.

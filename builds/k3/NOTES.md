# K3 / Swofty 1.3.0: overtake mode from lap 2, the AI at EA's median at difficulty 60 (29 Nov 2026)

**The question:** after the user's K2 race ("seemed to have overtake mode from the get go. AI too quick"), is overtake
mode out of reach on lap 1 as on EA's tracks, and is the AI's gap to you as on your stock tracks?

The recipe: `tools/korea/k3/build_k3.sh` (from K2's unlevelled package; K2's chain otherwise unchanged).

## 1. The files

| File | Bytes | sha256 |
|---|---|---|
| `Korea International Circuit - 1.3.0_PRIVATE.swoftyaddon` (joined) | 1,019,681,767 | `e95b025e5b7c6ab625fcd045498b667aab77539e97a4d32e0c583597d6e52da8` |
| `.part0` | 419,430,400 | `f4663b4feb41f158823c607faf5ee583b3642b9d8a1892d03d12d67b01f4d49c` |
| `.part1` | 419,430,400 | `be3be34b09b6c16ff03292a08c73a776329914565300d8348dfcbd60ec4ffce4` |
| `.part2` | 180,820,967 | `47fe262464b76f09454a254cd78abdd227427a4e471033919265ae22849ba793` |
| `korea.erp` inside | — | `e7cc1cfb53dac128c2280a7722e73f48cce88a8b7ea67635fd581d5680c04ead` |

## 2. Join and check (Windows)

    copy /b "Korea International Circuit - 1.3.0_PRIVATE.swoftyaddon.part0" + "Korea International Circuit - 1.3.0_PRIVATE.swoftyaddon.part1" + "Korea International Circuit - 1.3.0_PRIVATE.swoftyaddon.part2" "Korea International Circuit - 1.3.0_PRIVATE.swoftyaddon"
    certutil -hashfile "Korea International Circuit - 1.3.0_PRIVATE.swoftyaddon" SHA256

The hash must read `e95b025e…2da8`. Remove 1.2.0 from Swofty first (the same code, `korea`). Keep 1.2.0's zip: K3
against K2 is an A/B of the two changes.

## 3. The base

K2 / 1.2.0 (`korea.erp` `5f7a6dc7…`); Pajko's 1.0.0 (`korea.zip` `49f23be4…`).

## 4. Your K2 race (`data/recordings/race_20261129_k2.txt`)

| | |
|---|---|
| Race | difficulty 60, 5 laps, 21 AI, from P3, 4 flashbacks |
| Fastest AI best ÷ your best | **1.007** (`aibench`; 1.009 on clean full laps). Your stock benchmark ~1.026; Delhi D2 1.026 |
| Finish | you won by 6.7 s (stock ~9.6 s; Delhi D2 12.2 s) |
| Where the AI gained | nowhere in particular: you were quicker all round the lap, 250 m segment by segment (best 102.26 s against the top-5 AI median 103.72 s) |
| Overtake mode | K2's detection was 3 m before T1's slowest point (0.077 of the lap): from P3 you crossed it 430 m into the race |

## 5. What changed, and why

| Item | K2 | K3 | Rule (source) |
|---|---|---|---|
| Overtake detection / activation | 0.0765 / 0.0965 (onto T1 → T3) | **0.877 / 0.897** (onto the main straight, 1,164 m to T1's braking) | EA's Bahrain: one point at 0.910, onto the main straight (lesson 11) |
| AI level, difficulty 60 (records ÷ physics, 0.635 step) | 1.160 (EA band 1.153–1.198) | **1.173: EA's median** (25 stock tracks) | one factor ×1.0108, the curve kept (Dubai 65; lesson 12) |
| AI level, top step | 1.125 | 1.137 (EA p90 1.132, slowest EA track 1.141): WARN | the same factor |
| Top speeds, ERS modes 0 / 1 / 2 | 297.3 / 312.0 / 332.0 | 294.1 / 308.6 / 328.4 (EA 297 / 312 / ~330): WARN, the factor's cost; overtake gain +19.8 km/h | |
| ERS (net-zero rule on the new lap) | qualifying 8.0 MJ; deploy 0.85, derate 0.3 | qualifying 7.7 MJ; deploy 0.8, derate 0.2; race 7.97 MJ (your rule) | KMT community 7 |
| Slider, `lb_min_time` | 86.977 s | slider = records; 87.917 s | Dubai `slider.py`; Aragón 25 |

Nothing else changed: the line, collision, scenery and markup other than the overtake zones are K2's.

**What to expect:** the AI about 1.1% slower (about 1.1 s a lap). Your best ÷ the fastest AI's best should come out
near 1.018 (from 1.007), and the race gap nearer your stock ~9.6 s. Your two K2 measures disagreed: best laps said
1.9%, the race gap 0.6%. The change sits between them, on EA's median. One race is ±2 s (AI_BENCH), so a second race
will tell whether more is needed.

## 6. Gates

| Gate | Result |
|---|---|
| Lint | `ai.pace` PASS; `integrity`, `collision.cells` PASS; the rest as K1 / K2 (119 run-off holes, `trackspace.overlap`, 7 not measured) |
| Pace gate (new reference, with its reason) | PASS; spikes PASS 13.3 km/h |
| `origin_test` | −2 m PASS |
| `fom_gate` | PASS both packages (the forced T5 pass, lesson 8, as K2) |
| `margin3` | the line is K2's: 0 points under 1.4 m |
| Markup gate | PASS |
| Slider ÷ records | 1.0000 |
| `dbcheck` | 0 |
| `opcheck` (your database; ops re-pointed at Zandvoort's rows) | 349 `db.set`s, 0 problems; `opcheck_zandvoort.py` 619, 0 misses |
| Pit system | 24 / 12 / 12; paths clear; gates on the ground |
| Cue (`cue_check`, report) | as K2: red 8–25 m after a lap-sim human's braking point at the heavy stops; T9 (270 km/h) 35 m early |

## 7. What to test

1. Remove 1.2.0, add 1.3.0.
2. **A race at difficulty 60, 5 laps or more, recorded,** with the same setup. Overtake mode should not be available on
   lap 1. Is the gap now as on your stock tracks?
3. If you can, brake at the very start of red at the heavy stops (T1, T3, T4, T10): the recording then also sets the cue
   at each corner from where you brake (Delhi D3).

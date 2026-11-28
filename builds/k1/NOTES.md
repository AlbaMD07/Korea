# K1 / Swofty 1.1.0: every mode has its world, the collision under the limit, Korea's own names and values (28 Nov 2026)

**The question:** does Korea load in every game mode, hold under the car everywhere, and carry its own names and
database values? Built from Pajko's 1.0.0 alone: no EA files were needed. The recipe: `tools/korea/build_k1.py`, then
`tools/korea/make_swofty_korea.py`, then `tools/korea/deliver.py`.

## 1. The files

| File | Bytes | sha256 |
|---|---|---|
| `Korea International Circuit - 1.1.0_PRIVATE.swoftyaddon` (joined) | 972,495,371 | `04e3f49f76956fedf655cf4d94bb25eb0a1c72487de3dc2649f944e46de5a351` |
| `.part0` | 419,430,400 | `2c0d626f94645b92fcdd8c726341325ea69f99e385e16ffaa664141e07f8efa8` |
| `.part1` | 419,430,400 | `253da760fc77cd63225de2f1ec47cf6a9c7ee0cb74f4dbb3f62ec2b70551d451` |
| `.part2` | 133,634,571 | `f3b966eb48aa54b00fa4e4ee5eade125a109f3b1662825eaa5162c1fdf1343f4` |
| `korea.erp` inside | — | `c9c78590078f2bf0c5fbb2c56f28f6e01561eede8df2841cc46b98aa440b7a84` |

## 2. Join and check (Windows)

    copy /b "Korea International Circuit - 1.1.0_PRIVATE.swoftyaddon.part0" + "Korea International Circuit - 1.1.0_PRIVATE.swoftyaddon.part1" + "Korea International Circuit - 1.1.0_PRIVATE.swoftyaddon.part2" "Korea International Circuit - 1.1.0_PRIVATE.swoftyaddon"
    certutil -hashfile "Korea International Circuit - 1.1.0_PRIVATE.swoftyaddon" SHA256

The hash must read `04e3f49f…a351`. Remove Pajko's own Korea addon first: both add the code `korea`.

## 3. The base

Pajko's `korea.zip` 1.0.0 (sha256 `49f23be4…0ffb9`; its `korea.erp` in `data/source.json`). Keep your copy.

## 4. What changed, and why

- **Four mode worlds added:** `classic`, `f1_previous_story`, `f1_previous_myteam` and `f2_previous` (KMT H84: a mode
  asking for a missing world can't load). They are copies of the nearest world (KMT's `allworlds`, unedited), as Delhi
  D1: `classic` and `f1_previous_myteam` copy `f1_myteam`; `f1_previous_story` copies `f1_story`; `f2_previous`
  copies `f2`.
- **The collision re-celled: 1,115 → 829 cells** (KMT H41: past ~1,024 the game drops cells and a car falls through;
  the 91 past 1,024 were on the track). The same 173,117 triangles with the same surfaces, checked; only how they are
  filed changed (`recell.py`, Korea lessons 1–2), as KMT did for Autopolis and Mugello.
- **Korea's names and menu stats** (Swofty `lang.set`): Korea International Circuit, Korean Grand Prix, South Korea,
  Yeongam, KOR; 5.615 km, 18 corners, 55 laps, lap record 1:39.605 (Sebastian Vettel, 2011). Pajko's said
  "South Korean" everywhere, and the stats were Zandvoort's.
- **Korea's own database values** in place of Zandvoort's (`data/korea_values.json`, each with its source):
  - measured from the package: anticlockwise (Zandvoort's said clockwise), pole on the right;
  - the official length and corners, 5,615 m and 18 (Pajko's 4,428 m and 15 matched nothing on this track);
  - Yeongam's position; Suzuka's weather and daylight (EA's nearest track: 34.85° N against 34.73° N, the same
    coast); 13–23 °C;
  - crowd colours from the Korean flag (red #CD2E3A, white, blue #0047A0, full strength);
  - the 2026 weekend: a normal weekend (Zandvoort's is a sprint), on 4 October (the 2013 race's weekend);
  - medium downforce and a balanced performance type (Shanghai's: a long back straight into a hairpin and a slow last
    sector), to be confirmed;
  - `lb_min_time` 90.719 s (was Zandvoort's 66.1).
- **ERS race harvest cap:** 9.0 → 7.97 MJ (1.42 MJ/km × 5.615 km, your rule).
- **Every value a string and a `db.set`** (Dubai lessons 104, 114). Before the zip, all 619 values are checked
  against the fields Zandvoort's rows carry (`opcheck_zandvoort.py`), since a `db.set` that matches no row would
  fail Swofty's build: 0 misses.
- **Unchanged, byte for byte:** the other 8,518 resources (checked by the build): the AI, the racing line, scenery and
  markup.

## 5. Gates

| Gate | Result |
|---|---|
| Lint | `integrity` PASS; `collision.cells` PASS (829; was FAIL 1,115). The rest as 1.0.0: 119 run-off holes, `trackspace.overlap` 3 points, `ai.pace` (K2); 7 checks not measured (Pajko's names, 0 objects, no database) |
| Pace gate (reference: 1.0.0 as received, with the reason) | PASS +0.00%; spikes PASS 18.1 km/h |
| `origin_test` | −30 m, as 1.0.0 (K2 re-times from the timing line) |
| `pkg_audit` | 8 Losail resources unnamed, as 1.0.0 (WARN) |
| Op check (Zandvoort's rows) | 619 values, 0 misses |
| Zip | `testzip` clean; the parts join to the sha256 above |
| `dbcheck`, `opcheck` on your database | not run: no database here |

## 6. What to test

1. Remove Pajko's Korea from Swofty, then add this addon. Does the launcher accept it? If it errors, send the exact
   error text.
2. The menus: Korea International Circuit, Korean Grand Prix, Yeongam, and the stats (5.615 km, 18 corners)?
3. **A Time Trial lap round the whole track**, and a few metres off the road at a corner or two: the car must never
   drop through.
4. Load a session in a mode that uses one of the new worlds: a Classic event, a previous-season F2 weekend, a
   previous-season My Team or story event. It should load, with garages and grid.
5. One Career weekend, after a save backup (the new code's known risk).

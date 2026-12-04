# K4 / Swofty 1.4.0: the publish audit's fixes (4 Dec 2026)

**The question:** with the audit's fixes in (`docs/reviews/KOREA_PUBLISH_AUDIT.md`), is anything still wrong that a
player would notice? The AI and the line are K3's, unchanged. The recipe: `tools/korea/k4/build_k4.sh`.

## 1. The files

| File | Bytes | sha256 |
|---|---|---|
| `Korea International Circuit - 1.4.0_PRIVATE.swoftyaddon` (joined) | 1,019,743,575 | `e05eeecb4137b5d48284e5e0c264dc26020648f1c36d3a23a9ff07502ecf1d8e` |
| `.part0` | 419,430,400 | `d2bfa173bc2c907d75a465811ca81a81644ad57aa446f7aca1cc083fbf0df942` |
| `.part1` | 419,430,400 | `02d1d121c9e98ecc2676e3d45bbdec6876c5ca7df0a362be152524ba791ce52a` |
| `.part2` | 180,882,775 | `f967aa5a0b870714f04d6d6ad4dcf394cf662160c275380bb17d4401e49b5294` |
| `korea.erp` inside | — | `80e7d266e00c8b1ab2f0d1a24802e5ecd7fa80481c5d13dfa56a8c9e00252678` |

## 2. Join and check (Windows)

    copy /b "Korea International Circuit - 1.4.0_PRIVATE.swoftyaddon.part0" + "Korea International Circuit - 1.4.0_PRIVATE.swoftyaddon.part1" + "Korea International Circuit - 1.4.0_PRIVATE.swoftyaddon.part2" "Korea International Circuit - 1.4.0_PRIVATE.swoftyaddon"
    certutil -hashfile "Korea International Circuit - 1.4.0_PRIVATE.swoftyaddon" SHA256

The hash must read `e05eeecb…1d8e`. Remove 1.3.0 first (the same code). Keep 1.3.0's zip.

## 3. The base

K3 / 1.3.0 (`korea.erp` `e7cc1cfb…`); Pajko's 1.0.0 (`korea.zip` `49f23be4…`).

## 4. What changed, and why

| Item | K3 | K4 | Rule (source) |
|---|---|---|---|
| Flags in the crowd | 203, none Korean (Brazil 81, Spain 59, Mexico 36, England 27) | 110 Korean (74 waving, 36 large), Brazil 41, Spain 39, England 13 | KMT `standflags` (clones, EA's core flags untouched); the official construction (`taegukgi.py`); CLAUDE.md's flag rule |
| Pit-exit zone | no attribute: unreadable | Bahrain's element, Pajko's extent | Bahrain: every element typed |
| AI lock-up zones | two, after their corners | five, in the heavy braking zones (T1, T3, T4, T10, T15), 80 m ending 20 m before the slowest point | Bahrain's five |
| Pit lock-up zone | inside the limiter | the pit entry, race type Both | Bahrain; Dubai 134 |
| AI celebration | missing | 116 m before the line to 270 m after (37 m before T1's braking) | Bahrain's |
| Safety car per-corner settings | 1.0 at every corner | Bahrain's by nearest corner radius: 1.05–1.11 | KMT H102 `sc_brakes.py` |
| Safety car on the grid | Zandvoort's side | the pole side (`MirrorSafetyCarOnGrid` True) | EA: 6 of 7 tracks with pole on the right |
| Pit speed limit (f1) | 60 | 80 (the AI's limiter line, the pit sign) | Delhi 17 |
| Pit-stop times | 29 / 34 s | 26.5 / 31.5 s (F2 39 / 44) | EA's fit on Korea's 18.4 s pit loss |
| Nationality, league text | Zandvoort's (Dutch) | `default` (EA's, Sochi); Korea's own text | — |
| Safety car model, trophy | Zandvoort's | the neighbours' (Mercedes; `trophy_open_b`) | KMT `own_values_ops` |
| Swofty classic-car tables (24) | Zandvoort's times | scaled to Korea's lap | Dubai `slider.py` |

## 5. Gates

| Gate | Result |
|---|---|
| Lint | `integrity` PASS (8,557 resources); the rest as K3 (`ai.pace` PASS; 119 run-off seams, `trackspace.overlap`: proposals / WARN) |
| Pace gate | PASS, 88.45 / 100.07 s: the AI unchanged |
| `fom_gate`, `origin_test` | PASS both packages; −2 m |
| `dbcheck`, `opcheck` (your database) | 0; 397 `db.set`s, 0 problems |
| Markup | 176 elements, every one typed |

## 6. What to test

1. Remove 1.3.0, add 1.4.0.
2. Look at the crowd and grandstands: Korean flags waving, mixed with some Brazilian, Spanish and English ones.
3. A pit stop: entry, box, exit (the exit zone is new), the limiter at 80 km/h.
4. A race with a safety car if one comes: it should line up and corner like EA's.
5. Win a race and watch the in-lap (the AI's celebration).
6. Tell me whether you braked at the start of the red in K3's race (the audit's §5).

# Lint: korea 1.1.0

2026-11-28 14:58, work/k1/package. 12 pass, 1 warn, 6 fail.

| check | status | result | change vs previous |
|---|---|---|---|
| integrity | PASS | 8527 resources, version 1.1.0 |  |
| collision.cells | PASS | 829 cells (the game drops cells past ~1,024; limit used 1000) |  |
| collision.holes | **FAIL** | 119 holes (>= 0.25 m2 in 1 m2, or within 3 m of the edge) and 0 hairline cracks in the ground inside the track-space (every 2 m x 0.5 m, +-25 m) |  |
| collision.steps | PASS | 0 steps > 0.15 m between 0.5 m neighbours on road, kerb or run-off (0 over 0.25 m away from the pit lane) |  |
| surface.drawn | **FAIL** | check raised ValueError: need at least one array to concatenate |  |
| trackspace.overlap | **FAIL** | 3 points beside the track (+-6..30 m) also in a volume of a part of the lap > 80 m away |  |
| trackspace.road | PASS | 0 m2 of road / kerb collision outside every track-space volume; 2287 m2 more round the pit lane (garage apron, paddock: reported, not graded) |  |
| trackspace.reach | WARN | 34 m2 of ground within 25 m of the track edge that a car can reach (no wall or barrier in between) but no track-space volume holds (a car there is reset); 9 m2 more 25-60 m out |  |
| ai.gates | PASS | 399 of 399 AI gates within 0.6 m of the collision's ground |  |
| scene.drivable | PASS | 0 of 0 placed off-track objects inside the track-space with no wall or barrier between them and the track () |  |
| scene.tall | PASS | 0 placed buildings with an imported object over 2.5 m (lamp post, fence, building) inside them |  |
| scene.stand_back | PASS | 0 of 0 grandstands with part of the lap within 160 m behind them |  |
| scene.seating | PASS | of 0 grounded objects, 0 float more than 0.35 m (every corner) and 0 sit deeper than 1.2 m |  |
| visual.board_fight | PASS | no printed boards |  |
| visual.zfight | PASS | 0 m2 of imported ground paint within 2 cm of our top ground (flicker) |  |
| visual.kerb_cover | **FAIL** | check raised ValueError: need at least one array to concatenate |  |
| visual.line_jogs | skip | no kwt_decal_line_white_a_01 in the terrain |  |
| db.integration | PASS | no stock database at /home/user/kuwait-f1-mod/game_files/batch1/game_package/gamedatabases/gamedatabases.2025.bin: not checked |  |
| ai.pace | **FAIL** | 38016 pace records: braking at most 7.22 of the car's limit, acceleration at most +22.2 m/s2 beyond it (38016 / 37839 records past 1.3 / 4) |  |
| scene.placement | **FAIL** | check raised IndexError: too many indices for array: array is 1-dimensional, but 2 were indexed |  |

## collision.holes: where

- s 0 L: 0.67 m2 gap 4.9 m past the edge
- s 149 L: 0.66 m2 gap 4.9 m past the edge
- s 236 L: 0.65 m2 gap 4.9 m past the edge
- s 335 L: 1.00 m2 gap 5.2 m past the edge
- s 382 L: 0.68 m2 gap 5.0 m past the edge
- s 416 L: 0.55 m2 gap 5.0 m past the edge
- s 441 L: 0.55 m2 gap 5.4 m past the edge
- s 441 L: 0.59 m2 gap 5.9 m past the edge
- s 441 L: 0.60 m2 gap 6.4 m past the edge
- s 441 L: 0.60 m2 gap 6.9 m past the edge
- s 441 L: 0.60 m2 gap 7.4 m past the edge
- s 441 L: 0.60 m2 gap 7.9 m past the edge
- s 441 L: 0.60 m2 gap 8.4 m past the edge
- s 441 L: 0.60 m2 gap 8.9 m past the edge
- s 441 L: 0.69 m2 gap 9.4 m past the edge
- s 441 L: 0.88 m2 gap 9.9 m past the edge
- s 441 L: 1.07 m2 gap 10.4 m past the edge
- s 523 L: 0.73 m2 gap 13.8 m past the edge
- s 523 L: 1.10 m2 gap 14.3 m past the edge
- s 523 L: 1.10 m2 gap 14.8 m past the edge
- s 662 L: 0.84 m2 gap 1.4 m past the edge
- s 662 L: 1.10 m2 gap 1.9 m past the edge
- s 711 R: 0.72 m2 gap 2.5 m past the edge
- s 711 L: 0.88 m2 gap 1.5 m past the edge
- s 711 L: 1.10 m2 gap 2.0 m past the edge

## surface.drawn: where

- /kuwaitpkg/lint.py", line 979, in run
    r = CHECKS[n](cx)
  File "/home/user/kuwait-f1-mod/tools/package/kuwaitpkg/lint.py", line 479, in c_drawn
    d = from_mesh(cx.mesh)
  File "/home/user/kuwait-f1-mod/tools/package/kuwaitpkg/drawnsurface.py", line 70, in from_mesh
    allT = np.concatenate([np.concatenate(v) for v in groups.values() if v])
ValueError: need at least one array to concatenate


## trackspace.overlap: where

- s 500 L: 3 points

## trackspace.reach: where

- s 2700 L: 15 m2
- s 500 L: 11 m2
- s 2400 L: 5 m2

## visual.kerb_cover: where

- Traceback (most recent call last):
  File "/home/user/kuwait-f1-mod/tools/package/kuwaitpkg/lint.py", line 979, in run
    r = CHECKS[n](cx)
  File "/home/user/kuwait-f1-mod/tools/package/kuwaitpkg/lint.py", line 829, in c_kerb_cover
    G = Ground(np.concatenate(kerbs), min_ny=0.3, cell=1.0)
               ~~~~~~~~~~~~~~^^^^^^^
ValueError: need at least one array to concatenate


## ai.pace: where

- s 5506 : braking: f1_2025_vehicle_package/ferrari record 966, 7.22 of the limit
- s 1725 : acceleration: f1_2026_vehicle_package/myteam_mercedes record 678, 22.22 m/s2 beyond the limit

## scene.placement: where

- s/package/kuwaitpkg/lint.py", line 959, in c_scenes
    rows = SA.run(stock, cx.by)
  File "/home/user/kuwait-f1-mod/tools/package/kuwaitpkg/sceneaudit.py", line 200, in run
    HB, HO = occluders(stock, STOCK, pts(B)), occluders(ours, CODE, pts(O))         # sight lines
             ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^
IndexError: too many indices for array: array is 1-dimensional, but 2 were indexed


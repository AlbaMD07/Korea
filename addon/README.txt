Korea International Circuit (Korea) for F1 25, 2026 season pack: Swofty addon
==============================================================================

PRIVATE: for the owner's personal use only. Do not share or publish.

Credits
- Track: Pajko ("Korea" 1.0.0, converted from older F1 games).
- EA-standard edition: audited and rebuilt with the Kuwait Motor Town, Dubai Autodrome, MotorLand Aragon and Delhi
  toolchains, judged against EA's stock tracks.

Install
1. Remove Pajko's own Korea addon first. It and this addon are two installs of the same track code ("korea"), and
   Swofty's build fails ("track ... is added twice").
2. Add this .swoftyaddon in Swofty Launcher's Addons page and enable it.
3. The track code is "korea", a new code (Pajko's). Back up your saves before a Career weekend: a new track code once
   crashed career weekends on another track (Kuwait). Grand Prix and Time Trial are not affected by that.

Known issues (see docs/reviews/KOREA_PUBLISH_AUDIT.md)
- The broadcast intro's track-map video is Zandvoort's: no Korea video exists, and none can be made here.
- No trivia on loading screens (a new track code gets none of the career's per-track rows).
- 119 thin seams (0.5-1.1 m2) in the run-off grass, 1.4-15 m past the track edge: a proposal for a later build.
- Three of the five menu pictures are the same grass-level shot (Pajko's).
- A start-light board hangs from a gantry on the back straight, besides the two over the grid (Pajko's).

Changelog
- 1.4.0 (K4), the publish audit (docs/reviews/KOREA_PUBLISH_AUDIT.md):
  - Korean flags in the crowd: 110 of its 203 flags (74 waving fan flags, all 36 large crowd flags); there were none
    (Brazil 81, Spain 59, Mexico 36, England 27). Drawn by the flag's official construction, in full colour.
  - Pit lane: the speed limit 80 km/h, as the AI's limiter line and the pit-lane sign (it was Zandvoort's 60); pit-stop
    times from Korea's own pit lane (26.5 s dry); the pit-exit zone made readable (Pajko's had no type); the pit
    lock-up zone at the pit entry.
  - The safety car lines up on the pole side (pole is on the right), and corners like EA's (Bahrain's per-corner
    settings by corner radius; they were all 1.0); a Mercedes, as at the Korean GP.
  - No more Dutch identity in the database: the nationality and the league text were Zandvoort's.
  - AI lock-ups in the five heavy braking zones (Pajko's two sat after their corners); the winner's celebration lap.
  - Swofty's classic-car difficulty tables scaled to Korea's lap (they were Zandvoort's).
  - Trophy and other leftovers from Zandvoort set from the stock tracks most like Korea.
- 1.3.0 (K3), from your K2 race (difficulty 60: the AI too quick, overtake mode from lap 1):
  - Overtake mode: the detection point onto the main straight (0.877 of the lap), as EA's Bahrain, so nobody has it
    before the end of lap 1 (it was just after T1, 430 m into the race).
  - The AI 1.1% slower at every difficulty: difficulty 60 at EA's median track (it was at the quick end of EA's range;
    your best was only 0.7% quicker than the fastest AI's, against ~2.6% on stock tracks).
  - ERS re-set by the net-zero rule on the slower lap (qualifying cap 7.7 MJ, deploy 0.8, derate 0.2); the slider and
    lb_min_time (87.917 s) from the new records.
- 1.2.0 (K2): the AI at EA's standard.
  - EA's AI car model (Bahrain's, all seven table types) for every team.
  - A new racing line, at least 1.4 m of asphalt each side of the car everywhere (Pajko's ran within 1.4 m of a kerb
    for 1.1 km of the lap, on it at the worst).
  - Every AI pace record re-timed over it from the timing line (Pajko's were 30 m off), braking by difficulty as EA's
    AI brakes (Pajko's braked the same at every difficulty, up to 1.73x the car).
  - Overtake mode gains 20 km/h (was 3.5); top speeds 297 / 312 / 332 km/h; the 2025 cars and F2 at EA's ratios.
  - The AI's level inside EA's tracks' range at every difficulty (it was quicker than every EA track at the top).
  - Team gaps from the stock tracks Korea drives most like (Texas, Singapore).
  - The generic car (equal performance) laid out from the timing line, braking where the team cars do.
  - Korea's own difficulty slider and leaderboard minimum (lb_min_time 86.977 s).
  - ERS: race cap 7.97 MJ (1.42 MJ/km); qualifying cap 8.0 MJ, deploy 0.85, derate 0.3 by the net-zero rule.
  - Line display before every braking zone; suggested gear 150 m before braking; DRS and straight-mode zones end in
    their braking zones, with partial twins; the overtake point onto the long run from T1 to T3.
  - Pit lane: the AI's pit pace rebuilt (Pajko's spiked to 306 km/h at the entry), the limiter line at 80 km/h with
    the database limit, the safety car parked inside the limiter; pass-by and fence sounds by EA's rule.
  - Downforce high, performance type high-downforce, tyre wear medium (Texas's: the nearest stock track by pace).
- 1.1.0 (K1): every game mode has its own world (classic, F1 previous story, F1 previous My Team and F2 previous
  added); the collision re-celled to 829 cells (was 1,115, past the game's limit of about 1,024, beyond which it drops
  cells and a car falls through: the 91 past it were on the track), every triangle unchanged; Korea's own names
  (Korea International Circuit, Korean Grand Prix, Yeongam, KOR) and menu stats (5.615 km, 18 corners, 55 laps,
  1:39.605 Vettel 2011); Korea's own database values in place of Zandvoort's: anticlockwise, pole on the right,
  Yeongam's position and October weather (Suzuka's, EA's nearest track), crowd colours from the Korean flag,
  a normal (non-sprint) 2026 weekend on 4 October, medium downforce; ERS race harvest cap 7.97 MJ (1.42 MJ/km).
  Nothing else changed: the AI, scenery and markup are Pajko's 1.0.0, byte for byte.

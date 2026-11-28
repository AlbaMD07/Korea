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

Known issues (see docs/reviews/KOREA_AUDIT.md)
- The AI is still Pajko's: the overtake mode gains only 3.5 km/h, braking is the same at every difficulty, its line
  runs within 1.4 m of a kerb for about 1.1 km, and its records start 30 m off the timing line. The next build
  rebuilds it to EA's standard (it needs EA's game files).
- 119 small gaps (0.5-1.1 m2) in the run-off ground, 1.4-15 m past the track edge: a proposal for a later build.
- Fuel loads, pit-lane speed limit, qualifying ERS and the difficulty slider are Pajko's until the AI rebuild.
- The track map video in the broadcast intro is Zandvoort's (no Korea video exists).

Changelog
- 1.1.0 (K1): every game mode has its own world (classic, F1 previous story, F1 previous My Team and F2 previous
  added); the collision re-celled to 829 cells (was 1,115, past the game's limit of about 1,024, beyond which it drops
  cells and a car falls through: the 91 past it were on the track), every triangle unchanged; Korea's own names
  (Korea International Circuit, Korean Grand Prix, Yeongam, KOR) and menu stats (5.615 km, 18 corners, 55 laps,
  1:39.605 Vettel 2011); Korea's own database values in place of Zandvoort's: anticlockwise, pole on the right,
  Yeongam's position and October weather (Suzuka's, EA's nearest track), crowd colours from the Korean flag,
  a normal (non-sprint) 2026 weekend on 4 October, medium downforce; ERS race harvest cap 7.97 MJ (1.42 MJ/km).
  Nothing else changed: the AI, scenery and markup are Pajko's 1.0.0, byte for byte.

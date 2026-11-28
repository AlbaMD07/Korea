# Korea (Korea International Circuit, Yeongam) for F1 25 (2026 season pack): standing rules

This is an audit and rebuild of Pajko's community track "Korea" (1.0.0, a Swofty addon around an EGO package),
brought to EA's stock-track standard by the method of Dubai-Autodrome, MotorLand Aragón and Delhi (Buddh-F1). The
KMT, Dubai, Aragón and Delhi repositories are checked out next to this one (`../kuwait-f1-mod`, `../Dubai-Autodrome`,
`../MotorLand-Aragon`, `../Buddh-F1`).
- **Never change anything in those repositories.** Run their tools in place, or copy them into `tools/korea/`
  (Article 12). Delhi's tools were copied here with the code renamed; Pajko's format is the same (Losail donor names).

- **The method:** `docs/CONSTITUTION.md` (Dubai's: articles, phases with pass marks, gates, audit mode) and
  `docs/DUBAI_REPORT_LESSONS.md`.
  - The audit is `docs/reviews/KOREA_AUDIT.md`. Its gates pass before every zip.
  - Pajko's Delhi was rebuilt first (`../Buddh-F1`: D1–D3); read its lessons and notes before each step. His Sepang
    and Portimão were rebuilt by KMT (`../kuwait-f1-mod/docs/reviews/SEPANG.md`, `PORTIMAO.md`).
- **When Dubai's and Kuwait's findings differ, Dubai's win if they match EA.** A finding counts only if it agrees
  with EA's stock tracks and files, or rests on evidence (a measurement, an in-game drive).
- **Ship code: `korea`, Pajko's own code** (Delhi's precedent: the user chose a track's own code on 27 Nov 2026).
  This is an exception to KMT lesson 1, where a new code crashed career weekends.
  - The risk is known: if a career weekend crashes, the first suspect is the code; the fallback is a free stock
    code, checked against the user's database. Confirm the choice with the user at the next contact.
  - Being a new code, every database row is cloned from the copy slot (Zandvoort). So every inherited value is set
    from Korea's own data (`data/korea_values.json`), or kept with a reason.
  - Under Swofty the track is a `track.add` record with its own rows. Every op is checked against Zandvoort's rows
    (`tools/korea/audit/opcheck_zandvoort.py`) and, once it is here, `opcheck` on the user's database.
- **Deliverables:** the Swofty addon only (the user, 28 Nov: "Output as Swofty addon only"), with Korea's own names
  (Korea International Circuit, Korean Grand Prix, Yeongam, KOR). EGO only on request.
  - The user must remove Pajko's own Korea addon first: both add the code `korea`.
- **Third-party source.** Pajko's files and everything made from them stay out of git and out of public builds.
  - Builds are private (`*_PRIVATE.swoftyaddon`): for the user's own use only, never published.
  - Only scripts, measurements and docs are committed.
  - The source is in `third_party_private/` (git-ignored); its sha256 is in `data/source.json`.
- **Colours: never desaturate.** Keep the track's colours (kerbs, run-off paint, edge bands, logos, seats) as vivid
  as the source, or brighter.
- **Wear the hat of an OCD architect:** every off-track shape neat and deliberate.
- **No renders unless the user asks** (Delhi's rule, 27 Nov: no Blender). Judge visual changes by measurement (lint,
  seating, `barrier_gaps`, plan-view drawings with matplotlib); the user's own in-game look is the final word. Keep
  visual changes small and proposed first.
- Cars stay 1.5 m from the white lines (`SHRINK_M = 1.5`).
- **The Korean flag (Taegukgi):** a white field; the red-over-blue taegeuk in the centre (red on top); four black
  trigrams, three solid bars (geon) at the top left, three broken (gon) at the bottom right, gam at the top right, ri
  at the bottom left. Pajko's UI flags are right (checked 28 Nov).
- Split zips over 400 MiB, with the manifest at the zip root and a sha256 for every build. Always give the Windows
  `copy /b` join and `certutil` commands.
- No mesh simplification.
- **Never make a drastic change without confirming it first and explaining its implications.** This covers walls,
  collision geometry, layout, stands and removals. One build answers one question. (K1's collision re-cell changes
  storage only: every triangle and surface is the same, checked.)
- Judge everything against EA's stock tracks and EA's own data, not against what the author did.
- AI pace records are laid out from the **timing line** (`vporigin.py`). Gate: `origin_test.py` median within ±10 m.
- The AI car model is EA's (all seven table types), checked byte for byte before the line is solved.
- Don't ship a fix for a felt problem until a measurement differs from stock, predicts the symptom's direction and
  ranks the tracks as the user does. Otherwise ask for a recording or offer an A/B.
- The braking cue is set by `cue_auto.py` / the user's own braking (Delhi lesson 18). The user's in-game verdicts win
  over the sim.
- `pace_gate.py` passes before any zip (`data/ai_pace_reference.json`, changed only with a written reason).
- ERS: race harvest cap 1.42 MJ/km (7.97 MJ at 5.615 km); qualifying at the net-zero rule's cap.
- **Before an audit is called complete, and before every build, work down `docs/LESSONS_CHECKLIST.md`.**
  A lint check that measured 0 objects is "not measured", not a pass (KMT H102).
- **Race pace comes from the AI records and brake lines, not the slider or `lb_min_time`** (Dubai 116–122, KMT tests
  1–3). Set the slider and `lb_min_time` EA's way, for correctness. Leave `difficulty_ratio` alone. Confirm any pace
  change with a recorded race, on the AI's laps 2–5.
- Every Swofty op and override value is a string (Dubai 114). Every track value also goes in as a `db.set`.
- **Every lesson learned is documented** in `docs/LESSONS_KOREA.md`, in the same commit as its fix.
- Every shipped build: its sha256 recorded in the repo, and its base track file kept. Never delete the user's source
  files without asking.
- No model identifiers in commits.

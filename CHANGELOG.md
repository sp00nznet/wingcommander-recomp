# Changelog

All notable changes to this project. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
versions follow [SemVer](https://semver.org/).

## [Unreleased]

### Fixed
- AdLib music dropped notes: a note the driver ended and began again in one timer
  interrupt reached the emulated chip as one held note, which died away. From
  the intro to the first briefing, 68 of 734 were lost; now none are.
- Space flight ran about 40 times too fast (the range to Nav 1 grew 8,000 km a
  second at 200 kps). The game moves every ship one fixed step per frame and
  the lifted code drew 613 frames a second; the lifter now wraps the flight
  loop's per-frame call and `wc_frame` paces it to 10 frames a second, where
  the cockpit kps are true (`--fps N`, `--fps 0` unpaced). docs/lifting.md
  section 8.

### Added
- Mission 1 flown to the landing and the debriefing, headless:
  `tools/wc1_mission1.keys` (`--keys @FILE`). Three more `SUPERTM.DRV`
  entries in `tools/wc1_seeds.txt`.
- Sound: the AdLib. Without a `WINGCMDR.CFG` the game is served `A904` (what
  `INSTALL` writes for an AdLib at 388h) plus the command line; it then
  unpacks the music driver `STRAX.DRV` at 4320h, captured and lifted like the
  other two (`Setup.cmd` waits for all three). docs/lifting.md section 10.
- The conformance harness, `tests/conformance.py`: mission 1 flown headless
  against 13 milestones (intro to debriefing frames, no misses, an exit on
  time, AdLib music); 13/13 on testbox2, fails on regression.

- Wing Commander II boots: title, "Start New Game" and the intro cinematic,
  headless with no misses. Its two run-time drivers (3DF9h, 40DBh) are
  captured and lifted; `tools/wc2_seeds.txt`. The oversized translation unit
  does not recur with pcrecomp main (largest file 213 MB in MSVC `/O2`).

### Changed
- `tools/wc1_mission1.keys` retimed for the current runtime and run with
  `Origin -k` in a `WINGCMDR.CFG`: the Claw is reached by 630 s, the landing
  plays at 659 s, and the wingman comes home too.

### Fixed
- The PIT counter stood still between polls and inside interrupt handlers;
  the music driver's timer handler waits out each OPL write by reading it and
  hung. Each read now moves it on two ticks.
- Borland's scanf (`call $+3` ... `pop cx / add cx,3 / jmp cx`) jumped to
  `0110:0002` when the game read its config file; the lifter now lifts the
  idiom (`push_next_ip`, `skip_return`).

### Removed
- What the fork carried and Wing Commander never used: Blake Stone's hi-res
  renderer (`src/hires.c`, the lifter's renderer and widescreen finders, the
  pixel tags in `src/vga.c`, `--hires`, `--widescreen`, F10) and its
  `--route` autopilot, and Corridor 7's compiled-scaler interpreter
  (`run_generated`). The mouse model stays: the menus need it.

## [0.1.0] - 2026-11-20

### Added
- The first mission flies: the sign-in takes typed keys, the bar, barracks,
  briefing and launch, and the Hornet's cockpit at Enyo with keyboard control
  (one more `TM.DRV` entry, `36B4:401D`, in `tools/wc1_seeds.txt`). Scripted
  `MOVE@` hovers so menu clicks land.
- `CONTRIBUTING.md`, `CONTRIBUTORS.md`, `docs/building.md`, `docs/testing.md`.
- `setup.sh`, which says there is no Linux or macOS build yet and stops.

### Fixed
- `Setup.cmd` from a fresh clone stopped at the driver capture: the first run
  exits with code 3, captures junk segments (`08F2`, `2B00`) whose lift breaks
  the link, and sees only `TM.DRV`. It now ignores the exit code, keeps only
  the two drivers, runs up to three rounds until both are in, and configures
  again before each rebuild so the new lifted files are in the project.

### Changed
- Builds against pcrecomp main; the `pcrecomp-dos16-wc` branch is merged.
- README in the house order (Getting Started, Status, Screenshots,
  Documentation, Contributors, License); the step-by-step build and the
  command line moved to `docs/building.md` and `docs/testing.md`.
- `NOTICE` is now `NOTICE.md`, saying what the MIT license covers and what it
  does not.

## [0.1.0] - 2026-11-11

### Added
- Wing Commander (`WC1\WC.EXE` from the Wing Commander & Wing Commander II
  CD) lifted to C with pcrecomp's own 16-bit decoder and lifter, no IDA:
  40 Borland VROOMM overlays made resident (pcrecomp `tools/drm/vroomm.py`).
- Run-time code capture: the LZW-packed `TM.DRV` and `SUPERTM.DRV` drivers the
  game unpacks into its heap are captured on the first run and lifted on the
  next (pcrecomp `runtime/recomp16/codeblob.h`, `tools/lift/codeblob16.py`),
  with three ways to find a driver's entries (unbounded `cs:` tables,
  `mov cs:[x], offset` pointers, pointer runs after a return).
- Runs the intro, the *Claw Marks* copy question, the main menu and the
  new-pilot sign-in in the simulator cockpit; stops there (typing does not
  reach the sign-in). `tools/wc1_seeds.txt`: the 60 entry points the runs
  found. `--keys` knows every letter and digit.
- Wing Commander II (`WC2.EXE`) lifts too (124 overlays); its build (target
  `wingcommander2`) was stopped half-way and has not been run.
- `Setup.cmd`, a recomp-launcher manifest, the self-test (VGA, x87, OPL
  models; no game data), headless runs with scripted keys and screenshots.

### Changed
- Forked from [marioismissing-dos](https://github.com/sp00nznet/marioismissing-dos):
  its runtime (DOS, VGA, EMS, mouse, OPL) and lifter. The VROOMM placer and
  the 8087-emulator segment table moved from the lifter into pcrecomp.

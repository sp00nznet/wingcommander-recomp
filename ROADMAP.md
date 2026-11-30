# Roadmap

## Next
- Fly the next missions: the campaign branches from here, and the mission 1
  script shows the shape (autopilot, the kill key, comm, landing).
- Wire `tests/conformance.py` in as the netlab QA beside the self-test (the
  test VM needs the game folder; the recipe lives in recomp-netlab).
- The Sound Blaster's digitized speech and effects (`SB`/`As` options, not
  tried); the Roland MT-32 path (`R`) would need an MT-32 model.

## Then
- Hi-res ship sprites: the route is below.
- Wing Commander II boots to its intro (docs/lifting.md, section 11): play
  on (the sign-in, the first mission, its own flight pacing), give it its
  AdLib (`wc2.cfg`), and teach Setup its capture rounds.
- The Secret Missions (`SM1\`, `SM2\` on the CD) are data for WC1, and
  Special Operations (`SO1.EXE`, `SO2.EXE`) are separate WC2 executables.
- Build and publish the recomp-launcher installer.
- Linux and macOS: a `setup.sh` that really builds (the SDL2 host from Blake
  Stone is here, untested), or a tested Wine path.

## Toolkit (pcrecomp)
- Junk captures: a corrupted state far-calls garbage and that gets captured
  too. A capture could wait until the call is seen twice, or until the
  segment holds bytes the program read from a file.
- The blob-entry heuristics (unbounded `cs:` tables, `mov cs:[x], imm`,
  pointer runs) live in this lifter; move them beside `codeblob16.py` once a
  second game needs them.
- Borland's scanf `call $+3 / ... / pop cx / add cx,3 / jmp cx`
  (`skip_return`, `push_next_ip` in `tools/lift.py`): any Borland C title that
  calls scanf will hit it; `lift16` could lift `call $+3` as a push of the real
  IP for every game.

## Hi-res ship sprites
- Ships, missiles and debris are drawn by one `SUPERTM.DRV` entry
  (`3B93:0708`, lifted as `fn_110708`): a frame of an RLE sprite set, an
  angle (0-359, sine/cosine tables in the driver), an 8.8 scale (`0x100` is
  1:1) and flip flags, dispatched to rotated/scaled span routines. Since the
  game hands over the source bitmap, the angle and the scale, a hi-res path
  can redraw each call at the output resolution from the same bitmap: wrap
  that entry (as `wc_frame` wraps the flight loop), record the calls of a
  frame, tag the video memory each call writes, and composite the hi-res
  sprites over the scaled-up 320x200 picture where the tags show through (the
  cockpit is drawn after the ships, so it masks them for free). It gains
  detail only where the game shrinks a sprite (distant ships); a ship drawn
  larger than its source stays a blown-up bitmap. Not built yet.

# Lifting Wing Commander: what it took

What this game needed beyond the Mario Is Missing recomp this repository was
forked from, in the order it turned up. Everything generic went into pcrecomp
(now on `main`).

## 1. The disc

The Wing Commander & Wing Commander II CD (USA) is one Mode 1 data track. Its
`WC1\` folder is Wing Commander already installed (`WC.EXE`, the `.VGA`,
`.V0x` and `.DRV` files); `WING2\GAMEDAT\` holds Wing Commander II, with
`WC2.EXE` one level up. The batch files on the disc only `cd` and run
`INSTALL` or `SGFIND`/`CDWEDGE` (a CD check); none of that is needed here.
`tools/setup.ps1` copies `WC1\` into `original\wc1`.

To read the image without mounting it: pcrecomp's `tools/assets/bin2iso.js`,
then `tools/assets/iso_peek.py`.

## 2. Not packed; Borland C++ with VROOMM overlays

`WC.EXE` is a plain MZ (no LZEXE, no EXEPACK; TLINK 3.0 signature at 1Ch)
whose 134 KB load image is followed by an `FBOV` block: Borland's VROOMM
overlay manager. 40 overlaid segments, 162 KB, 867 entries. `WC2.EXE` is the
same toolchain with 124 overlays (185 KB, 796 entries).

pcrecomp's `tools/drm/vroomm.py` (moved there from this lifter, where Mario Is
Missing had it per game) makes every overlay resident once, at a fixed home in
C000-DFFF, F100-FFEF and B000-B7FF; the `INT 3Fh` stub entries become far
jumps, and the overlay fixups (FBOV table offsets, not segments) become
ordinary relocations. The overlay manager still opens `WC.EXE` at start-up
(argv[0] has to name it, `src/dos.c`), but never loads anything.

## 3. EMS

The game asks for EMS (`INT 67h`) and fills it: it prints *Expanded Memory
Detected* and *Expanded Memory fully used*, and caches its data files there.
The runtime's EMS 4.0 model (256 pages, frame at E000h, from Mario Is Missing)
was enough; no change.

## 4. Code that exists only at run time: the .DRV drivers

The new problem. `TM.DRV` and `SUPERTM.DRV` (and `STRAX.DRV`, unused with
these settings) are LZW-compressed like the `.VGA` files. The game unpacks
them into its heap (36B4h and 3B93h on this machine model) and far-calls into
them through a word table at the start of each (`call far 36B4:14A0`). None of
that code is in the executable, so the first lift skips the calls, and the
game later dies of garbage (*Sorry, an error has occured while allocating
memory*).

pcrecomp now has a general answer, `runtime/recomp16/codeblob.h` and
`tools/lift/codeblob16.py`:

1. **Capture.** A dispatch miss whose target bytes are not the load image's
   (outside it, or different from it) and above the PSP dumps 64 KB from
   `seg:0000` to `work/wc1/blobs/SSSS.bin`, before the first instruction there
   runs. The first capture is kept; later runs never overwrite it.
2. **Lift.** Each capture becomes a code segment of its own at a virtual
   paragraph above 1 MB (10000h, 11000h, ...), entered at the offsets the
   misses named. Its `SEG_xxxxx` constant becomes `g_blob_seg[k]`, so `cs:`
   reads and pushed return segments are the live segment.
3. **Bind.** At run time a miss inside a known blob's segment maps straight
   to the lifted copy; an unbound segment binds when the 24 bytes at the
   entry match a lifted entry's.

The drivers call themselves through tables, so three more ways to find their
entries were needed in this lifter (`tools/lift.py`, blob segments only):

- `jmp/call word cs:[reg+disp]` with no bound in front of it: take the words
  at `disp` while each names decodable code in the blob;
- `mov word cs:[x], offset`: a routine pointer stored for a later
  `call cs:[x]` (SUPERTM's state machine sets `cs:[06C2]` this way dozens of
  times);
- the existing scan for runs of near pointers after a `ret`/`jmp`, now over
  each capture too.

What is left to the miss loop: a corrupted state jumps to garbage, and
garbage captures happen. `work/iter.sh` (local, not committed) keeps only
misses in the image's code and in the two driver segments.

## 5. How far it gets

About fifteen capture-lift-build rounds (one new driver entry each, before the
table heuristics above) took it from a garbled start to:

- the intro (concert hall, Earth, the Kilrathi fighter, the credits) with no
  misses;
- the copy check, a question from the *Claw Marks* manual typed through DOS
  `AH=07h` (headless runs ask the same one every time: page 31, Maniac's age,
  23);
- the main menu ("Start Vega Campaign", "Start Secret Missions"; the CD has no
  Secret Missions data in `WC1\`, and the game says so);
- the new-pilot sign-in, drawn in the Tiger's Claw simulator cockpit, with the
  disc's `SAVEGAME.WLD` pilot filled in.

The miss list settles at 60 entries (4 in the image's start-up, 52 in the two
drivers), committed as `tools/wc1_seeds.txt`.

## 6. Into the first mission

Typed keys do reach the sign-in; the earlier runs pressed them before the
screen was up. The one fix the cockpit needed was a driver entry, `36B4:401D`,
hit on the first flight frame (now in `tools/wc1_seeds.txt`); without it the
ship died on launch.

The menus hover before they click: a click lands on whatever the cursor
highlighted on the previous frame, so a `CLICK@` with no `MOVE@` before it picks
"Start Secret Missions". This headless script reaches the cockpit at about
108 s (escape the intro, answer the copy question, which is then always
Claw Marks page 43, sign in, leave the simulator, barracks, Mission Hangar):

```
6000:ESC,8000:ESC,10000:ESC,11000:2,11400:5,11800:0,12200:ENTER,
13800:MOVE@167;57,14500:MOVE@168;57,15200:CLICK@168;57,16500:SPACE,
21000:B,21500:L,22000:A,22500:I,23000:R,23500:ENTER,25000:R,25500:E,26000:D,26500:ENTER,
30000:ESC,36000:MOVE@590;100,36800:MOVE@591;100,37500:CLICK@591;100,
40000:MOVE@610;70,40800:CLICK@610;70
```

Then `BKSP` stops the ship and the arrows turn it.

Open: flown untouched, the range to Nav 1 grows by about 6,000 km a second
at 200 kps, so either the heading or the game's frame time is off.

## 7. Menus need the mouse; keys arrive late

"Start Vega Campaign" is chosen with a click (`--keys 14000:CLICK@167;57`);
Enter picks the highlighted Secret Missions. After the click the menu waits
for a key, and the first one only starts the fade.

## 8. The speed: one fixed step per frame

Flown untouched, the range to Nav 1 grew about 8,000 km a second at 200 kps.
The timer was not the cause: the game programs the PIT to 60 Hz for its music
(`TM.DRV`), and the model delivers that correctly. Space flight simply has no
clock. Each pass of the flight loop (`03BE:20E3`: `call 1567h`, then the
render) moves every ship one step, `speed / 10` km (5,120 units of 1/256 km
at 200 kps, read off two memory dumps one frame apart). The start-up benchmark
(`08C9:00C6`, a busy loop sampled by INT 8) only picks the detail level.
So the game's kps are true at 10 frames a second, and the lifted code drew
613 a second (counted with `WC_PROF`: every per-frame function was entered 613
times, or a multiple).

The fix is what a 386 did by being slow. The lifter finds the loop's
per-frame call by its bytes (`find_frame`: `call / cmp ax,0FFFFh / jne /
mov word [00AEh],5`) and wraps it with `wc_frame` (`src/machine.c`), which
polls (timer, music, keys, window) until 1/`--fps` has passed since the last
frame. The default is 10 (`FLIGHT_FPS`, `src/machine.h`); `--fps 0` turns the
pacing off. At 10 fps the range at 299 kps falls 601-602 km every 2 s.

Debug-build helpers that found it (`-DBSTONE_TRACE=ON`): `WC_PROF=from-to`
(entries per lifted function in a window of emulated ms), `WC_BT=ms` (the host
stack, i.e. the guest call chain, at that time) and `WC_FRAMEDUMP=n` (memory
at flight frames n..n+2, into `work/wc1/`). Section 10 added `WC_PULSE=1` (every 5 s
of host time, the emulated time and the guest call chain) and two
watchdogs that print a backtrace once: a loop polling inside an interrupt
handler, and 5M dispatches with no poll.

## 9. Mission 1 to the landing

`tools/wc1_mission1.keys` flies the first mission headless in about 11
minutes of game time: the section 6 script, autopilot (`A`) through Nav 1-3,
back to the Tiger's Claw (there by 630 s), then `C`, `2` (the Claw), `1`
(request landing), `A`, and a touch of throttle. The landing plays at 659 s
("You got away pretty clean, sir!") and the debriefing at 668 s ("Welcome
back, Red. Looks like you survived your first trip out."; "That's high
praise coming from Spirit."), then the bar.

The fights use the game's own `Origin -k` (Alt+Del destroys the locked
target): the script presses `L`, then Alt+Del, every 3 s until 560 s, and
stops before the trip home, since with the Claw locked it would destroy that
and end the war. Three more `SUPERTM.DRV` entries turned up on the way
(`3B93:2CD1`, `2D41`, `74C6`, explosions) and are in `tools/wc1_seeds.txt`.

The script is timed with no sound card and with `Origin -k` in a
`WINGCMDR.CFG` (when the file exists the game reads its options from it,
not from the command line): run it with a save folder whose `WINGCMDR.CFG`
is just `Origin -k`, as `tests/conformance.py` does. With the AdLib the
briefing runs to the music and every later time moves.

## 10. Sound: the AdLib

The game learns its sound card from `WINGCMDR.CFG`, which `INSTALL` writes:
command-line words, `A904` for an AdLib at 388h (the port in decimal; `R`
Roland, `P` the speaker). With the file the real command line is not read at
all; without it, the game has no sound. When neither the save nor the data
folder has one, `src/dos.c` now serves `A904` followed by the command line
after `--`. A `WINGCMDR.CFG` of your own still wins (an empty one: silence).

Three things stood between that and music:

- **Borland's scanf.** Reading the file goes through `_scanner`, which calls
  its skip-whitespace helper with `call $+3 / jmp helper` and comes back with
  `pop cx / add cx,3 / jmp cx`. Lifted, the call pushed the dummy return
  address and the jump went to `0110:0002`. `tools/lift.py` now lifts
  `call $+3` as a push of the real IP and turns that `jmp cx` into a switch
  over the IPs after each such pair (`push_next_ip`, `skip_return`). One more
  RTL entry, `0110:2B55`, is in the seeds.
- **A third run-time driver.** With an AdLib the game unpacks `STRAX.DRV`
  (the music driver, with `WINGLDR.TIM`) at 4320h. It is captured like the
  other two, and its entries, including its INT 8 handler `4320:0D49`, are in
  `tools/wc1_seeds.txt`; `Setup.cmd` waits for all three.
- **A counter that never moved.** The driver's timer handler waits out each
  OPL register write by reading PIT counter 0 until N ticks have passed. Time
  in the model moves only at polls, and not inside a handler, so the first
  write hung the game. A counter read now moves the counter on two ticks
  (1.7 us) and never goes back (`pit_count`, `src/machine.c`).

Evidence (125 s headless, the section 6 script, `--wav`): RMS 1,951
(-24.5 dBFS) overall, peak 19,904; 300-1,200 through the menus and briefing,
4,800 in flight. Before: RMS 0.

## 11. Wing Commander II boots

`py tools/lift.py wc2` on pcrecomp main: 124 overlays, 2,240 functions with
the drivers. The translation unit that once took `cl` over 2.5 GB did not
come back: lifted with the current toolkit, the largest WC2 files compile
with MSVC 2022 `/O2` in at most 213 MB (`image.c`; `recomp_009.c`, 1.9 MB of
C, 86 MB, 8 s, measured on a test VM), and the whole game builds with
clang-cl on the farm in 18 s. So the 150-functions-a-file chunking stays.

The miss loop went as WC1's did: two image entries (`1022:08DD`,
`10E1:0370`), then the drivers WC2 unpacks at run time, at 3DF9h (`TM`) and
40DBh (`SUPERTM`), captured on the first run each and lifted on the next;
`tools/wc2_seeds.txt` holds the 17 entries. Four rounds in, a 90 s headless
run shows the title, "Start New Game" (click it at `MOVE@321;149` first) and
the intro cinematic with no misses. Not yet: the sign-in and flight, sound
(`wc2.cfg`, absent), and Setup's capture rounds for WC2.

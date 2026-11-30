# Testing: the self-test, headless runs and scripted input

```
build\Release\wingcommander.exe                                   # play, in a window
build\Release\wingcommander.exe --headless --seconds 40 --shot-at "20000:C:\tmp\wc.bmp"
build\Release\wingcommander.exe --headless --keys "8000:ENTER,9000:SPACE" --record run.mp4
build\Release\selftest.exe                                         # the hardware models, no game data
```

| Flag | |
|---|---|
| `--data DIR`, `--save DIR` | the game's files (default `original\wc1`), saves (default `saves\wc1`) |
| `--headless` | no window, no audio device; time is deterministic |
| `--realtime` | headless, but on the wall clock |
| `--record OUT.mp4` | video and audio through ffmpeg |
| `--fps N` | space-flight frames per second (default 10, where the cockpit kps are true; 0 = unpaced) |
| `--seconds N` | quit after N seconds of emulated time |
| `--keys LIST` | scripted input, `ms:KEY[+holdms],...`; `CLICK@x;y` clicks and `MOVE@x;y` hovers at mouse coordinates (0-639, 0-199); `@FILE` reads it from a file (`@tools/wc1_mission1.keys` flies mission 1 to the landing) |
| `--shot FILE.bmp`, `--shot-at "ms:file.bmp,..."` | the last frame at exit, or frames at emulated times |
| `--wav OUT.wav` | write the audio |
| `--mute`, `--scale N`, `--fullscreen`, `--display sharp\|pixel\|crt` | sound off, window size, fullscreen (Alt+Enter toggles), display mode |
| `--trace` | log DOS and EMS calls to stderr |

The full list is at the top of [`src/main.c`](src/main.c).


## The self-test

`build\Release\selftest.exe` checks the hardware models (VGA, x87, Sound
Blaster/AdLib) with no game data, so it runs anywhere, netlab included.
Expected: `selftest: all passed`.

## The conformance harness

```
py tests/conformance.py --exe build\Release\wingcommander.exe --data original\wc1
```

It flies mission 1 headless with `tools/wc1_mission1.keys` and checks 13
milestones: frames at the intro, the main menu, the sign-in, the briefing,
the launch, the cockpit, Nav 1, the comm to the Tiger's Claw, the landing and
the debriefing (each a 16x10 grid of mean colors against
`tests/conformance.json`, within 6 levels a channel), no dispatch misses, an
exit on time, and the AdLib music in 20 s of the intro (RMS over 200). It
prints `conformance: N/M` and exits 1 when N falls below the best recorded
count, which is the regression gate. `--record` rewrites the references; look
at the frames in `work/conformance/` first. Without the game it prints SKIP
and exits 0: the corpus is your own copy of the CD's `WC1` folder, never in
this repository. About 6 minutes of host time; run it on netlab, not the
workstation.

| Date | Build | Count |
|---|---|---|
| 2026-11-30 | this commit's lift, testbox2 | 13/13 |

## Checking a change by hand

Headless time is deterministic, so a `--keys` script replays exactly: Esc through the
intro, the *Claw Marks* copy question (page 31; Maniac's age is 23),
`CLICK@167;57` for "Start Vega Campaign", then the sign-in. A change is
checked by running such a script with `--shot-at` and looking at the frames.
Runs are headless, so nothing takes over a screen.

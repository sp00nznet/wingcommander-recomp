# Wing Commander — Static Recompilation

Static recompilation of **Wing Commander** (Origin Systems, 1990), the DOS
version on the *Wing Commander & Wing Commander II* CD, from its shipping
executable to C, built as a native Windows program. `WC.EXE` is a real-mode
Borland C++ program with 40 Borland VROOMM overlays, EMS, VGA mode 13h and
Origin's own compressed `.DRV` drivers, which it unpacks into its heap and
calls at run time; its 2,100-odd functions are lifted to C (the overlays made
resident first, the drivers captured on the first run and lifted on the next),
and `src/` is a small model of a 1990 PC (DOS, VGA, EMS, the timer, the
keyboard, an OPL2) for it to run on. No DOSBox, no emulator.

Built on the [pcrecomp](https://github.com/sp00nznet/pcrecomp) toolchain, on
its `main` branch, whose 16-bit
decoder and lifter do the work, no IDA. The runtime and lifter came from the
[Mario Is Missing DOS recomp](https://github.com/sp00nznet/marioismissing-dos).

<img src="docs/screenshots/cockpit.png" width="480" alt="The Hornet cockpit on the first mission, Enyo system, running as recompiled native code">

## Getting Started

You need **your own copy**: the *Wing Commander & Wing Commander II* CD (or a
mounted image of it, or a copy of its `WC1` folder). Nothing from the game is
in this repository or downloaded for you; everything is built on your machine
from your copy.

### The setup scripts

1. Download this repository (the green **Code** button, then **Download ZIP**)
   and unzip it somewhere with 1 GB free.
2. Windows: put the disc in (or mount its image) and double-click
   **`Setup.cmd`**. Linux and macOS: not yet (`setup.sh` says so and stops).
3. Play with the **`Wing Commander`** shortcut in that folder.

The script checks for Python 3, CMake, Git and the Visual Studio 2022 C++
build tools, and asks before installing any of them with winget. It finds
`WC1\WC.EXE` on any drive or asks where it is (`Setup.cmd -GameDir E:\`
skips the question, `-Yes` answers yes to every install), copies the `WC1`
folder into `original\wc1`, clones pcrecomp
beside this folder (as `pcrecomp`), lifts `WC.EXE`, builds, runs the
self-test, then runs headless capture rounds (two, usually) until both of the
game's drivers are captured, lifting and building again after each, and leaves
the shortcut. A rerun skips finished steps (`-Force` redoes
the lift); if it stops, it says why in one sentence and the details are in
`setup.log`. Building by hand and the command line are in
**[docs/building.md](docs/building.md)**.

Esc skips the intro. The copy check asks a question from the *Claw Marks*
manual. "Start Vega Campaign" is clicked with the mouse.

## Status

**v0.1.0, early alpha: the first mission flies to the landing.** From the sign-in through the
bar, the barracks and the briefing to the Hornet's cockpit at Enyo, Nav 1,
with keyboard control.

| Area | State |
|---|---|
| Version recompiled | `WC1\WC.EXE` from *Wing Commander & Wing Commander II* (USA) CD, 304,976 bytes |
| Lift (`tools/lift.py wc1`) | 2,163 functions (40 overlays resident, 2 run-time drivers), 116,093 instructions, 0 unresolved; pcrecomp's own decoder, no IDA |
| Borland VROOMM overlays | ✅ 40 made resident (pcrecomp `tools/drm/vroomm.py`) |
| EMS | ✅ detected and filled ("Expanded Memory fully used") |
| The `.DRV` drivers it unpacks at run time | ✅ `TM.DRV` and `SUPERTM.DRV` captured at 36B4h and 3B93h on the first run and lifted on the next (pcrecomp `codeblob16`); 52 driver entries, no misses on the paths below |
| Title, intro, main menu | ✅ the concert-hall intro, the Earth flyby and the credits; the *Claw Marks* copy question (answer it); "Start Vega Campaign" |
| Pilot sign-in (the simulator screen) | ✅ name and callsign typed in; the simulator high scores |
| Bar, barracks, briefing, launch | ✅ hover labels and clicks; Halcyon's briefing plays through; the launch cut-scene |
| The first mission | ✅ flown to the end headless: Nav 1-3, the Kilrathi, back to the Tiger's Claw, landing clearance, the landing and the debriefing (`tools/wc1_mission1.keys`, using the game's own `Origin -k` kill key for the fights). Flight runs at 10 frames a second, where the cockpit kps are true ([docs/lifting.md](docs/lifting.md), section 8) |
| Sound and music | ✅ AdLib: the music driver (`STRAX.DRV`, a third run-time capture) plays through the OPL2 (ymfm); the game is given the AdLib `INSTALL` would have configured. RMS -24.5 dBFS over the first two minutes ([docs/lifting.md](docs/lifting.md), section 10) |
| Wing Commander II (`wingcommander2`) | ✅ boots: the title, "Start New Game" and the intro cinematic (Thrakhath, Tolwyn's court-martial), headless, no misses; its two run-time drivers (at 3DF9h and 40DBh) captured and lifted, 17 entries in `tools/wc2_seeds.txt`. Not played past the intro; no sound configured yet ([docs/lifting.md](docs/lifting.md), section 11) |
| Headless mode | `--headless` with `--seconds`, `--keys`, `--shot-at`; `--record out.mp4` pipes to ffmpeg |
| Self-test (`selftest.exe`, no game data) | ✅ passes: the VGA, x87 and Sound Blaster/AdLib models |
| Conformance harness against the game | ✅ **13/13** ([`tests/conformance.py`](tests/conformance.py): mission 1 milestones from the intro to the debriefing, no misses, AdLib music; [docs/testing.md](docs/testing.md)) |
| `Setup.cmd` | tested from a fresh clone against a copy of the CD's `WC1`: two capture rounds, the shortcut, and a headless run with no misses |
| Toolkit | pcrecomp `main` |
| Linux, macOS | not yet |

[docs/lifting.md](docs/lifting.md) is the log of each wall and its fix, and
[ROADMAP.md](ROADMAP.md) what comes next.

## Screenshots

Real output of the recompiled game:

| | |
|---|---|
| ![The concert hall](docs/screenshots/intro-concert.png) | ![Earth](docs/screenshots/intro-earth.png) |
| The intro | The Earth flyby |
| ![A fighter](docs/screenshots/intro-fighter.png) | ![Credits](docs/screenshots/intro-credits.png) |
| A Kilrathi fighter in the intro | The credits |
| ![Main menu](docs/screenshots/menu.png) | ![Sign-in](docs/screenshots/signin.png) |
| The main menu | The new pilot sign-in, in the simulator |
| ![Cockpit](docs/screenshots/cockpit.png) | ![Nav 1](docs/screenshots/nav1-fight.png) |
| The first mission, in the Hornet's cockpit | Kilrathi fighters breaking up at Nav 1 |
| ![Landing](docs/screenshots/landing.png) | ![Debriefing](docs/screenshots/debriefing.png) |
| Back on the Tiger's Claw | The debriefing |
| ![WC2 menu](docs/screenshots/wc2-menu.png) | ![WC2 intro](docs/screenshots/wc2-intro.png) |
| Wing Commander II: the title and "Start New Game" | Wing Commander II: Thrakhath in the intro |

## Documentation

- [docs/building.md](docs/building.md): building by hand, the command line, netlab
- [docs/testing.md](docs/testing.md): the self-test, headless runs, scripted keys and clicks
- [docs/architecture.md](docs/architecture.md): the pipeline and the machine model
- [docs/lifting.md](docs/lifting.md): the disc, VROOMM, EMS, the drivers unpacked at run time, every wall so far
- [ROADMAP.md](ROADMAP.md), [CHANGELOG.md](CHANGELOG.md), [CONTRIBUTING.md](CONTRIBUTING.md)

## Contributors

See **[CONTRIBUTORS.md](CONTRIBUTORS.md)** for who did what.

## License

MIT for this repository's own code ([LICENSE](LICENSE));
[ymfm](https://github.com/aaronsgiles/ymfm) is BSD-3-Clause. Wing Commander is
© 1990 Origin Systems (now Electronic Arts); none of its files, and nothing
generated from them, is in this repository ([NOTICE.md](NOTICE.md)).

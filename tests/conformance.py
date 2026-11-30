#!/usr/bin/env python3
"""
conformance.py - Wing Commander's conformance harness (REPO_RULES section 9).

    py tests/conformance.py [--exe build/Release/wingcommander.exe] [--data original/wc1]
                            [--out work/conformance] [--record]

One deterministic headless run flies mission 1 with tools/wc1_mission1.keys
(about 11 minutes of game time; a few minutes of host time) and grabs a frame
at each milestone: the intro, the main menu, the sign-in, the briefing, the
launch, the cockpit, Nav 1, the comm to the Tiger's Claw, the landing and the
debriefing (with sound off, as the script was timed). Each frame is reduced to a 16x10
grid of mean colors and compared
with the grid recorded in tests/conformance.json from a known-good run. Two
more read the run's log: no dispatch misses, and an exit on time; a last one
records 20 s of the intro with the default AdLib and wants the music in it.

Prints PASS/FAIL per milestone and "conformance: N/M"; exits 1 when N is below
the best count recorded in tests/conformance.json (a regression), 0 otherwise.
--record writes the grids and the count from this run instead (do that only
after looking at the frames). Without game data it prints SKIP and exits 0:
the game is never in this repository (README, Getting Started).

The grids are 480 numbers per frame, a fingerprint, not a picture: nothing of
the game's art is stored.
"""
import argparse
import json
import os
import struct
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(ROOT, 'tests', 'conformance.json')

# (name, emulated ms) -- times on the mission 1 script's own timeline
MILESTONES = [
    ('intro', 5000), ('menu', 14000), ('signin', 20000), ('briefing', 100000),
    ('launch', 104000), ('cockpit', 108000), ('nav1', 165000),
    ('comm', 644000), ('landing', 661000), ('debriefing', 668000),
]
END_MS = 670000
GRID_W, GRID_H = 16, 10
TOLERANCE = 6.0          # mean absolute difference per channel, 0-255


def grid(path):
    """16x10 mean RGB of a 32-bit top-down BMP from --shot-at."""
    b = open(path, 'rb').read()
    off, w, h, bpp = struct.unpack_from('<I', b, 10)[0], *struct.unpack_from('<iiH', b, 18)[:2], struct.unpack_from('<H', b, 28)[0]
    h = abs(h)
    if bpp != 32:
        raise ValueError(f'{path}: {bpp} bpp')
    out = []
    for gy in range(GRID_H):
        for gx in range(GRID_W):
            x0, x1 = gx * w // GRID_W, (gx + 1) * w // GRID_W
            y0, y1 = gy * h // GRID_H, (gy + 1) * h // GRID_H
            s = [0, 0, 0]
            for y in range(y0, y1, 2):
                row = off + y * w * 4
                for x in range(x0, x1, 2):
                    p = row + x * 4
                    s[0] += b[p + 2]; s[1] += b[p + 1]; s[2] += b[p]
            n = ((y1 - y0 + 1) // 2) * ((x1 - x0 + 1) // 2)
            out += [round(v / n) for v in s]
    return out


def sound(a):
    """The AdLib (the default WINGCMDR.CFG): 20 s of the intro to a WAV; the
    concert-hall music must be there (RMS 1,201 when recorded; silence was 0)."""
    wav = os.path.join(a.out, 'intro.wav')
    save = os.path.join(a.out, time.strftime('saves-sound-%Y%m%d-%H%M%S'))
    os.makedirs(save)
    subprocess.run([a.exe, '--headless', '--data', a.data, '--save', save, '--seconds', '20',
                    '--wav', wav], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300, cwd=ROOT)
    try:
        b = open(wav, 'rb').read()[44:]
        s = struct.unpack('<%dh' % (len(b) // 2), b[:len(b) // 2 * 2])[::2]
        rms = (sum(x * x for x in s) / max(1, len(s))) ** 0.5
    except OSError:
        rms = 0
    return ('adlib-music', rms > 200, f'intro RMS {rms:.0f}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--exe', default=os.path.join(ROOT, 'build', 'Release', 'wingcommander.exe'))
    ap.add_argument('--data', default=os.path.join(ROOT, 'original', 'wc1'))
    ap.add_argument('--out', default=os.path.join(ROOT, 'work', 'conformance'))
    ap.add_argument('--record', action='store_true')
    a = ap.parse_args()

    if not os.path.isfile(os.path.join(a.data, 'WC.EXE')):
        print(f'SKIP: no game data in {a.data} (copy your own WC1 folder there; README, Getting Started)')
        return 0
    if not os.path.isfile(a.exe):
        print(f'SKIP: no build at {a.exe}')
        return 0
    os.makedirs(a.out, exist_ok=True)
    save = os.path.join(a.out, time.strftime('saves-%Y%m%d-%H%M%S'))   # a fresh pilot roster
    os.makedirs(save)
    # The mission script was timed with no sound card (the music stretches the
    # briefing), and the fights use the game's own kill key: a WINGCMDR.CFG of
    # just "Origin -k" gives both (docs/lifting.md, sections 9 and 10).
    with open(os.path.join(save, 'WINGCMDR.CFG'), 'w') as cf:
        cf.write('Origin -k\n')
    shots = ','.join(f'{ms}:{os.path.join(a.out, n + ".bmp")}' for n, ms in MILESTONES)
    keys = os.path.join(ROOT, 'tools', 'wc1_mission1.keys')
    cmd = [a.exe, '--headless', '--mute', '--data', a.data, '--save', save,
           '--seconds', str(END_MS / 1000), '--keys', '@' + keys, '--shot-at', shots,
           ]
    log = os.path.join(a.out, 'run.log')
    with open(log, 'wb') as lf:
        try:
            rc = subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT, timeout=900, cwd=ROOT).returncode
        except subprocess.TimeoutExpired:
            rc = 'timeout'

    ref = json.load(open(REF)) if os.path.isfile(REF) else {'best': 0, 'grids': {}}
    results, grids = [], {}
    for name, ms in MILESTONES:
        p = os.path.join(a.out, name + '.bmp')
        if not os.path.isfile(p):
            results.append((name, False, 'no frame'))
            continue
        g = grids[name] = grid(p)
        want = ref['grids'].get(name)
        if want is None:
            results.append((name, a.record, 'no reference'))
            continue
        d = sum(abs(x - y) for x, y in zip(g, want)) / len(g)
        results.append((name, d <= TOLERANCE, f'diff {d:.2f}'))
    misses = sum(1 for l in open(log, 'rb') if l.startswith(b'[miss] call') or l.startswith(b'[miss] jmp'))
    results.append(('no-misses', misses == 0, f'{misses} dispatch misses'))
    results.append(('exit', rc == 0, f'exit {rc}'))
    results.append(sound(a))

    for name, ok, why in results:
        print(f'{"PASS" if ok else "FAIL"}  {name:12s} {why}')
    n, m = sum(ok for _, ok, _ in results), len(results)
    print(f'conformance: {n}/{m} (best recorded {ref["best"]})')
    if a.record:
        with open(REF, 'w') as f:                 # one grid per line
            f.write('{"best": %d, "tolerance": %s, "grids": {\n' % (n, TOLERANCE)
                    + ',\n'.join(f'"{k}": {json.dumps(v)}' for k, v in grids.items()) + '}}\n')
        print(f'recorded {REF}')
        return 0
    return 1 if n < ref['best'] else 0


if __name__ == '__main__':
    sys.exit(main())

# Simple Chiptune Engine for Python (SCEP)

**Version 1.1**

A small four-channel chiptune synthesiser written entirely in Python, using only the standard library.

SCEP lets you create retro-style `chip tune` songs as plain Python code, render them to WAV, or play them directly from other Python scripts.

This project was made for fun and because I dig old-school computer art. =)

## Licence

SCEP is released under the MIT Licence. See `LICENSE` for details.

## Features

- Four monophonic channels per pattern
- Ten built-in instruments: `sine`, `bass`, `keys`, `kick`, `snare`, `hihat`, `clap`, `saw`, `organ`, `cymbals`
- `silence()` for explicit rests
- 16-step pattern grid
- Song definitions in ordinary Python files
- Offline rendering to 22,050 Hz, 16-bit mono WAV
- Direct playback (on Windows only in v.1.1)

### Platform support

SCEP currently only supports audio playback on Windows because it relies on `winsound` and the Windows MCI API.
Python's standard library does not provide a cross-platform audio playback interface, and one of the goals of this project is to avoid third-party dependencies.

**The synthesiser itself is platform-independent, and generating and exporting songs as WAV files also works on Linux and macOS.**

Support for direct playback on MacOS and Linux is planned in future versions. I just have to figure the best way first. =)

## Included files

```text
chiptune.py                     # The SCEP engine itself
player.py                       # Simple console song player (which can also export songs to .wav)
README.md                       # This file! :)
LICENSE                         # MIT Licence
demos/
    demo1.py                    # Small demoscene-inspired, retro-style graphical demo playing low_light_song
    demo2.py                    # Small demoscene-inspired retro-style, graphical demo playing neon_circuit_song
    demo3.py                    # Small demoscene-inspired retro-style graphical demo playing dance_tunnel_song
    demo4.py                    # Small demoscene-inspired retro-style graphical demo playing moons_bytes_song
songs/
    after_midnight_song.py      # Example song
    cassette_castle_song.py     # Example song
    cryptic_highway_song.py     # Example song
    dance_tunnel_song.py        # Example song
    low_light_song.py           # Example song
    moonshine_bytes_song.py     # Example song
    neon_circuit_song.py        # Example song
    puddle_song.py              # Example song
    starlight_racer_song.py     # Example song
    sunshine_pixels_song.py     # Example song
```

## Quick start

Run the player from the main project directory:

```sh
python player.py name_of_song.py
```

With no song name parameters set, and when ran from the projects root, (e.g. just running `python player.py`), the player defaults to try to load and play `songs/neon_circuit_song.py`.

To play other songs, loop songs, or export songs to WAV:

```sh
python player.py songs/cassette_castle_song.py
python player.py songs/low_light_song.py --loop
python player.py songs/cryptic_highway_song.py --wav cryptic_highway.wav
```

### Player controls

| Key            | Action         |
| -------------- | -------------- |
| Space or P     | Pause / resume |
| S, Q or Escape | Stop and exit  |

## Writing a song

A song file defines `BPM` and `SONG`, and optionally `TITLE`. `SONG` is a list of patterns, and each pattern contains exactly four channel sequences. Each sequence can use up to 16 steps.

```python
from chiptune import (
    Sequence, kick, clap, hihat, bass, keys, silence,
    A1, E2, A4, C5, E5,
)

TITLE = 'Example Chiptune'
BPM = 138

kick_channel = Sequence([kick(4)] * 4)
percussion = Sequence([
    silence(2), hihat(2), clap(2), hihat(2)
] * 2)
bassline = Sequence([
    silence(2), bass(A1, 2),
    silence(2), bass(E2, 2)
] * 2)
melody = Sequence([
    keys(A4, 2), keys(C5, 2), keys(E5, 4),
    silence(4), keys(C5, 4)
])

pattern = [kick_channel, percussion, bassline, melody]
SONG = [pattern] * 8
```

Save this as a `.py` file (preferably with `*_song.py` naming, to differenciate from other python files) and play it with:

```sh
python player.py my_song.py
```

### Arranging longer songs with patterns

There is no size limit for songs in SCEP. The engine uses the concept of a
_pattern_ for a single bar containing four channel sequences. For longer
arrangements, you can also group bars into reusable sections (larger patterns)
using normal Python lists.

For example, if `phrase_a` through `phrase_d` each contain four bars:

```python
PATTERN_A = phrase_a * 16  # 64 bars
PATTERN_B = phrase_b * 16
PATTERN_C = phrase_c * 16
PATTERN_D = phrase_d * 16

PATTERNS = [PATTERN_A, PATTERN_B, PATTERN_C, PATTERN_D]
SONG = [bar for pattern in PATTERNS for bar in pattern]
```

The last line flattens the sections into the list of 256 bars expected by
`render()`. Equivalently, use `SONG = PATTERN_A + PATTERN_B + PATTERN_C + PATTERN_D`.
Each bar still contains exactly four parallel channel sequences, each with up
to 16 steps. You can reorder or repeat sections to change the arrangement
without changing the engine. The 64-bar section length is a composition choice,
not an engine constraint. Since the entire song is rendered in memory, longer
songs require more time and RAM before playback starts.

```sh
python player.py songs/after_midnight_song.py
```

## Instruments as of version 1.1

| Function       | Sound                                        |
| -------------- | -------------------------------------------- |
| `sine(C4, 4)`  | Pure sine wave                               |
| `bass(C2, 2)`  | Square-like bass with odd harmonics           |
| `keys(E5, 2)`  | Bright, decaying synth keys                   |
| `saw(C4, 4)`   | Bright sawtooth-like wave with harmonics      |
| `organ(C4, 8)` | Sustained organ-like tone with gentle tremolo |
| `kick(4)`      | Pitch-swept electronic bass drum              |
| `snare(2)`     | Noise mixed with a short tone                 |
| `hihat(1)`     | Short, bright filtered noise                  |
| `clap(2)`      | Three noise bursts and a decaying tail        |
| `cymbals(8)`   | Metallic crash cymbals with a longer decay    |
| `silence(4)`   | A rest of the specified duration              |

Pitched instruments accept either a frequency in Hz or one of the exported note constants (`C0` through `B8`, including sharps such as `Cs4` and `Fs4`).

The new instruments in v.1.1 follow the same conventions as the original instruments: `saw()` and `organ()` take a pitch and duration, while `cymbals()` takes only a duration. Existing songs work without changes.

## How it works

1. Instrument functions create immutable note objects.
2. `Sequence` validates the 16-step limit.
3. `render()` converts BPM and note lengths into absolute sample positions.
4. Waveforms are generated from sine waves, harmonics, filtered noise and simple envelopes.
5. The four channels are mixed and encoded as a mono WAV file.
6. Windows playback happens after rendering, so there is no real-time synthesis during playback.

## Timing model

Every pattern is one 4/4 bar divided into 16 steps.

| Duration | Note value     |
| -------- | -------------- |
| 1        | Sixteenth note |
| 2        | Eighth note    |
| 4        | Quarter note   |
| 8        | Half note      |
| 16       | Whole bar      |

A `Sequence` shorter than 16 steps is padded with silence automatically. A `Sequence` longer than 16 steps raises `ValueError`.

```python
from chiptune import Sequence, bass, silence, C2, E2, G2

line = Sequence([
    bass(C2, 1), bass(E2, 2), silence(1),
    bass(G2, 4), silence(8)
])
assert line.steps == 16
```

## Using SCEP in your own programs

```python
from chiptune import render, play, stop
from songs.neon_circuit_song import SONG, BPM

audio = render(SONG, BPM)
play(audio, loop=True)
try:
    input('Press Enter to stop...')
finally:
    stop()
```

`render()` returns WAV bytes, so exporting manually is easy:

```python
with open('music.wav', 'wb') as file:
    file.write(audio)
```

For pausable playback, use `Playback`:

```python
from chiptune import Playback

with Playback(audio) as device:
    device.start()
    input('Press Enter to pause...')
    device.pause()
    input('Press Enter to resume...')
    if device.mode() == 'paused':
        device.resume()
```

## Retro Style Demos with vintage Demoscene graphical effects.

See demos 1-4 in `demos/` for some very retro demoscene-inspired examples of integrating SCEP with other programs. =)

### Demo 1, featuring plasma effects

<img width="640" height="480" alt="demo1" src="https://github.com/user-attachments/assets/ca37c541-d4ec-4543-abc4-dd005c025b9c" />

### Demo 2, featuring rotaing particle cube and sine scroller

<img width="640" height="480" alt="demo2" src="https://github.com/user-attachments/assets/ad83d761-cd06-4c42-8e78-678754ba873c" />

### Demo 3, featuring particle tunnel and scroll text.

<img width="640" height="480" alt="demo3" src="https://github.com/user-attachments/assets/e9959af2-704b-417d-b1ba-d140af6a31fb" />

### Demo 4, featuring starfield and sine scroller

<img width="640" height="480" alt="demo4" src="https://github.com/user-attachments/assets/a5966401-917d-4999-b748-754c2aaa438d" />

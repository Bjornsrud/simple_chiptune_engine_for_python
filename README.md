# Simple Chiptune Engine for Python (SCEP)

**Version 1.1**

A small four-channel chiptune synthesiser written entirely in Python, using only the standard library.
SCEP lets you define retro songs as plain Python code, render them to WAV, or play them directly.
SCEP lets you define retro songs as plain Python code, render them to WAV, or play them directly.

This project was made for fun and because I dig old-school computer art. =)

## Licence

SCEP is released under the MIT Licence. See `LICENSE` for details.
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

The synthesiser itself is platform-independent, and generating and exporting songs as WAV files also works on Linux and macOS.

## Quick start

Run the player from the main project directory:

```sh
python player.py
```

This loads and plays `neon_circuit_song.py`, an original early-1990s dance-inspired tune. The updated version features a more varied 64-bar arrangement and uses all three new instruments.

Play another song, loop it, or export it to WAV:

```sh
python player.py neon_circuit_song.py --loop
python player.py demos/cryptic_highway_song.py
python player.py demos/cryptic_highway_song.py --wav cryptic_highway.wav
```

Version 1.1 also includes two new original 1980s-inspired chiptunes, each approximately two minutes long, showcasing the new instruments:

- `starlight_racer_song.py`: upbeat arcade-style music with fast arpeggios and octave bass (144 BPM, 72 bars).
- `cassette_castle_song.py`: melodic home-computer adventure music with contrasting major and minor themes (128 BPM, 64 bars).

```sh
python player.py demos/starlight_racer_song.py
python player.py demos/cassette_castle_song.py
```

### Player controls

| Key            | Action         |
| -------------- | -------------- |
| Space or P     | Pause / resume |
| S, Q or Escape | Stop and exit  |
| Ctrl+C         | Stop and exit  |

On startup the player writes the version banner, the song title, BPM and total bar count.

## Writing a song

A song file defines `BPM` and `SONG`, and optionally `TITLE`. `SONG` is a list of patterns, and each pattern contains exactly four channel sequences. Each sequence can use up to 16 steps.

```python
from chiptune import (
    Sequence, kick, clap, hihat, bass, keys, silence,
    A1, E2, A4, C5, E5,
)

TITLE = 'My First Chiptune'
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

Save this as a `.py` file and play it with:

```sh
python player.py my_song.py
```

### Arranging longer songs with patterns

There is no song size limit in SCEP. The engine uses the word _pattern_ for a
single bar containing four channel sequences. For longer arrangements, you
can also group bars into reusable sections (larger patterns) using normal
Python lists.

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

See `demos/after_midnight_song.py` for a complete original 512-bar example (which will take a few seconds to load)

```sh
python player.py demos/after_midnight_song.py
```

## Instruments

| Function        | Sound                                      |
| --------------- | ------------------------------------------ |
| `sine(C4, 4)`   | Pure sine wave                             |
| `bass(C2, 2)`   | Square-like bass with odd harmonics        |
| `keys(E5, 2)`   | Bright, decaying synth keys                |
| `saw(C4, 4)`    | Bright sawtooth-like wave with harmonics   |
| `organ(C4, 8)`  | Sustained organ-like tone with gentle tremolo |
| `kick(4)`       | Pitch-swept electronic bass drum           |
| `snare(2)`      | Noise mixed with a short tone              |
| `hihat(1)`      | Short, bright filtered noise               |
| `clap(2)`       | Three noise bursts and a decaying tail     |
| `cymbals(8)`    | Metallic crash cymbals with a longer decay |
| `silence(4)`    | A rest of the specified duration           |

Pitched instruments accept either a frequency in Hz or one of the exported note constants (`C0` through `B8`, including sharps such as `Cs4` and `Fs4`).

The new instruments in v.1.1 follow the same conventions as the original instruments: `saw()` and `organ()` take a pitch and duration, while `cymbals()` takes only a duration. Existing songs work without changes.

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

## Using SCEP in your own program

```python
from chiptune import render, play, stop
from neon_circuit_song import SONG, BPM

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

See demos 1-4 in `demos/` for examples of integrating SCEP into graphical programs.

## How it works

1. Instrument functions create immutable note objects.
2. `Sequence` validates the 16-step limit.
3. `render()` converts BPM and note lengths into absolute sample positions.
4. Waveforms are generated from sine waves, harmonics, filtered noise and simple envelopes.
5. The four channels are mixed and encoded as a mono WAV file.
6. Windows playback happens after rendering, so there is no real-time synthesis during playback.

## Included files

```text
chiptune.py                     # The SCEP engine
player.py                       # Console player and WAV exporter
neon_circuit_song.py            # Example song
README.md                       # This file! :)
LICENSE
demos/
    demo1.py                    # Small demoscene-inspired graphical demo playing low_light_song
    demo2.py                    # Small demoscene-inspired graphical demo playing neon_circuit_song
    demo3.py                    # Small demoscene-inspired graphical demo playing dance_tunnel_song
    demo4.py                    # Small demoscene-inspired graphical demo playing moonshine_bytes_song
    after_midnight_song.py      # Example song
    cassette_castle_song.py     # Example song
    cryptic_highway_song.py     # Example song
    dance_tunnel_song.py        # Example song
    low_light_song.py           # Example song
    moonshine_bytes_song.py     # Example song
    puddle_song.py              # Example song
    starlight_racer_song.py     # Example song
    sunshine_pixels_song.py     # Example song



```

## Demos

The demos are examples showing how SCEP can be used in your own Python programs:

```sh
python demos/demo1.py
python demos/demo2.py
python demos/demo3.py
python demos/demo4.py
```


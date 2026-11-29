# Simple Chiptune Engine for Python (SCEP)

**Version 1.2**

A small four-channel chiptune synthesiser written entirely in Python, using only the standard library.

SCEP lets you create retro-style `chip tune` songs as plain Python code, render them to WAV, or play them directly from other Python scripts.

This project was made for fun and because I dig old-school computer art. =)

Version 1.2 adds direct playback on MacOS, two new instruments, and improvements to the synth engine.

## Licence

SCEP is released under the MIT Licence. See `LICENSE` for details.

## Features

- Four monophonic channels per pattern
- Twelve built-in instruments: `sine`, `bass`, `keys`, `saw`, `organ`, `pulse`, `bell`, `kick`, `snare`, `hihat`, `clap` and `cymbals`.
- `silence()` for explicit rests
- 16-step pattern grid
- Song definitions in ordinary Python files
- Offline rendering to 22,050 Hz, 16-bit mono WAV
- Direct playback on Windows and MacOS
- Optional smooth articulation for `pulse()` and `saw()`
- Block-based audio mixing for reduced memory usage and faster rendering

### Platform support

SCEP now supports direct audio playback on both Windows and MacOS. On Windows it uses `winsound` and the Windows MCI API, while on macOS it uses Apple's AVAudioPlayer via `ctypes`. 
Python's standard library does not provide a cross-platform audio playback interface, and one of the goals of this project is to avoid third-party dependencies.

**The synthesiser itself is platform-independent, and generating and exporting songs as WAV files also works on Linux.**

Support for direct playback on Linux is planned for a future version. I just have to figure out the best way first. =)

For the best listening experience, use headphones or decent external speakers. Small laptop speakers may struggle to reproduce the lower frequencies, and some of the bass and even the bass drum may more or less disappear.

## Included files

```text
chiptune_engine.py              # The SCEP engine itself
player.py                       # Simple console song player (which can also export songs to .wav)
chiptune.py                     # Compatibility with older SCEP songs and scripts
README.md                       # This file! :)
LICENSE                         # MIT Licence
demos/
    demo0.py                    # Music-synchronised demoscene-style demo playing copper_dreams_song
    demo1.py                    # Small demoscene-inspired, retro-style graphical demo playing low_light_song
    demo2.py                    # Small demoscene-inspired retro-style graphical demo playing neon_circuit_song
    demo3.py                    # Small demoscene-inspired retro-style graphical demo playing dance_tunnel_song
    demo4.py                    # Small demoscene-inspired retro-style graphical demo playing moon_bytes_song
songs/
    after_midnight_song.py      # Example song
    cassette_castle_song.py     # Example song
    copper_dreams_song.py       # Example song
    cryptic_highway_song.py     # Example song
    dance_tunnel_song.py        # Example song
    low_light_song.py           # Example song
    moon_bytes_song.py          # Example song
    neon_circuit_song.py        # Example song
    puddle_song.py              # Example song
    starlight_racer_song.py     # Example song
    sunshine_pixels_song.py     # Example song
```

> [!NOTE]
> The graphical effects in the demos are all based directly on the work of some rather ingenious demosceners from the 90s and onwards. There are far too many to mention individually, and it would take some rather serious digital archaeology to determine who originally came up with each effect. Rather than risk leaving anyone out, I'd like to give credit to them all. None mentioned, none forgotten. :)
>
> So, just to be 100% clear: NONE of these effects are my own inventions. I have merely built upon the work of a lot of legendary demosceners. All credit for the original effects goes to them.

## Quick start

Run the player from the main project directory:

```sh
python player.py name_of_song.py
```

With no song name specified, and when run from the project's root (e.g. just running `python player.py`), the player tries to load and play `songs/neon_circuit_song.py`.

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
| Q or Escape    | Stop and exit  |

## Writing a song

A song file defines `BPM` and `SONG`, and optionally `TITLE`. `SONG` is a list of patterns, and each pattern contains exactly four channel sequences. Each sequence can use up to 16 steps.

```python
from chiptune_engine import (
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

Save this as a `.py` file (preferably with `*_song.py` naming, to differentiate from other Python files) and play it with:

```sh
python player.py my_song.py
```

### Arranging longer songs with patterns

There is no fixed size limit for songs in SCEP. The engine uses the concept of a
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
songs require more time and RAM before playback starts. In v.1.2 the engine mixes the audio in smaller blocks instead of using one large mixing buffer for the entire song. This makes rendering faster and uses considerably less RAM, especially for longer songs, without changing the sound.

```sh
python player.py songs/after_midnight_song.py
```

## Instruments as of version 1.2

| Function       | Sound                                        |
| -------------- | -------------------------------------------- |
| `sine(C4, 4)`  | Pure sine wave                               |
| `bass(C2, 2)`  | Square-like bass with odd harmonics           |
| `keys(E5, 2)`  | Bright, decaying synth keys                   |
| `saw(C4, 4)`   | Bright sawtooth-like wave with harmonics      |
| `organ(C4, 8)` | Sustained organ-like tone with gentle tremolo |
| `pulse(C4, 4)` | Full, SID-inspired pulse wave with PWM         |
| `bell(E4, 4)`  | Metallic bell with decaying overtones          |
| `kick(4)`      | Pitch-swept electronic bass drum              |
| `snare(2)`     | Noise mixed with a short tone                 |
| `hihat(1)`     | Short, bright filtered noise                  |
| `clap(2)`      | Three noise bursts and a decaying tail        |
| `cymbals(8)`   | Metallic crash cymbals with a longer decay    |
| `silence(4)`   | A rest of the specified duration              |

Pitched instruments accept either a frequency in Hz or one of the exported note constants (`C0` through `B8`, including sharps such as `Cs4` and `Fs4`).

The new instruments in v.1.2, `pulse()` and `bell()`, follow the same conventions as the other pitched instruments. The pulse instrument has a longer release for less abrupt note endings. Both `pulse()` and `saw()` also accept an optional `smooth=True` parameter (e.g. `pulse(C4, 8, smooth=True)`) for softer note transitions and a subtle vibrato.

The engine has been renamed to `chiptune_engine.py` in v.1.2, but `chiptune.py` is still included for compatibility. Existing songs work without changes.

## How it works

1. Instrument functions create immutable note objects.
2. `Sequence` validates the 16-step limit.
3. `render()` converts BPM and note lengths into absolute sample positions.
4. Waveforms are generated from sine waves, harmonics, filtered noise and simple envelopes.
5. The four channels are mixed in smaller blocks and encoded as a mono WAV file.
6. Playback happens after rendering, so there is no real-time synthesis during playback.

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
from chiptune_engine import Sequence, bass, silence, C2, E2, G2

line = Sequence([
    bass(C2, 1), bass(E2, 2), silence(1),
    bass(G2, 4), silence(8)
])
assert line.steps == 16
```

## Using SCEP in your own programs

```python
from chiptune_engine import render, play, stop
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
from chiptune_engine import Playback

with Playback(audio) as device:
    device.start()
    input('Press Enter to pause...')
    device.pause()
    input('Press Enter to resume...')
    if device.mode() == 'paused':
        device.resume()
```

## Retro Style Demos with vintage Demoscene graphical effects.

See demos 0-4 in `demos/` for some very retro demoscene-inspired examples of integrating SCEP with other programs. =)

New in v.1.2 is demo 0, playing Copper Dreams, a song inspired by early 90s rave music and made especially for this demo. I think this demo really shows what you can do with the synth engine. It features several different graphical effects that change along with the music, and some of the effects even react to the actual drum beats in the song. Feel free to use the code as a reference for how to time your own demo effects with SCEP-generated music.

> [!NOTE]
> As mentioned above, yhe various effects used in the demos in `/demos` are all based directly on the work of a lot of rather ingenious demosceners from the 90s and onward.
> NONE of the effects are my own inventions. I have merely built upon the work of a lot of different legendary demosceners to make this, so **all credit for the original effects** goes to them.

### Demo 0, featuring various effects, and timing with music

<img width="640" height="480" alt="demo0" src="https://github.com/user-attachments/assets/92dec921-29e1-410e-a0bf-5799cd04262b" />

### Demo 1, featuring plasma effects

<img width="640" height="480" alt="demo1" src="https://github.com/user-attachments/assets/ca37c541-d4ec-4543-abc4-dd005c025b9c" />

### Demo 2, featuring rotating particle cube and sine scroller

<img width="640" height="480" alt="demo2" src="https://github.com/user-attachments/assets/ad83d761-cd06-4c42-8e78-678754ba873c" />

### Demo 3, featuring particle tunnel and scroll text.

<img width="640" height="480" alt="demo3" src="https://github.com/user-attachments/assets/e9959af2-704b-417d-b1ba-d140af6a31fb" />

### Demo 4, featuring starfield and sine scroller

<img width="640" height="480" alt="demo4" src="https://github.com/user-attachments/assets/a5966401-917d-4999-b748-754c2aaa438d" />

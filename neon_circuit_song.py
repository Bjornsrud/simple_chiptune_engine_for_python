# Neon Circuit - an original chip tune loop for SCEP 1.1.
"""
176 BPM, 44 bars, exactly 60 seconds. Four monophonic channels.
All ten instruments are used. No changes to the engine are required.
"""
from chiptune import (
    Sequence, silence, kick, snare, hihat, clap, cymbals,
    bass, sine, keys, saw, organ,
    F1, Fs1, Gs1, C2, Cs2, Ds2, F2, Fs2, Gs2, C3, Cs3, Ds3,
    C4, Cs4, Ds4, E4, F4, Fs4, G4, Gs4, As4, C5, Cs5, Ds5, E5, F5,
)

TITLE = 'Neon Circuit'
BPM = 176
EMPTY = Sequence([silence(16)])


def line(*events):
    """Convert (zero-based step, note) pairs into a 16-step channel."""
    notes = []
    cursor = 0
    for step, note in events:
        if not cursor <= step < 16 or step + note.length > 16:
            raise ValueError('Overlapping notes or event outside the bar')
        if step > cursor:
            notes.append(silence(step - cursor))
        notes.append(note)
        cursor = step + note.length
    if cursor < 16:
        notes.append(silence(16 - cursor))
    return Sequence(notes)


def riff(instrument, *events):
    """A pitched riff uses (step, frequency, duration) triples."""
    return line(*((step, instrument(note, length))
                  for step, note, length in events))


# Channel 1: relentless quarter-note kicks, with double kicks and fills.
KICK = Sequence([kick(4)] * 4)
DOUBLE = line((0, kick(4)), (4, kick(4)), (8, kick(2)),
              (10, kick(2)), (12, kick(4)))
ROLL = line((0, kick(4)), (4, kick(4)), (8, kick(4)),
            (12, kick(1)), (13, kick(1)), (14, kick(1)), (15, kick(1)))
BREAK_KICK = line((0, kick(4)), (8, kick(4)))
BUILD_KICK = line((8, kick(4)), (12, kick(2)), (14, kick(2)))

# Channel 2: hats on the offbeat, claps and snares on the backbeat.
HATS = line(*((s, hihat(2)) for s in (2, 6, 10, 14)))
DRUMS = line((2, hihat(2)), (4, clap(2)), (6, hihat(2)),
             (10, hihat(2)), (12, snare(2)), (14, hihat(2)))
BUSY = line((2, hihat(1)), (3, hihat(1)), (4, clap(2)),
            (6, hihat(1)), (7, hihat(1)), (10, hihat(1)),
            (11, hihat(1)), (12, snare(2)), (14, hihat(1)), (15, hihat(1)))
CRASH = line((0, cymbals(8)), (10, hihat(2)), (12, clap(2)), (14, hihat(2)))
FILL = line((2, hihat(2)), (4, clap(2)), (6, hihat(2)),
            (8, snare(2)), (10, snare(2)), *((s, snare(1)) for s in range(12, 16)))
BUILD = line(*((s, snare(2)) for s in range(0, 8, 2)),
             *((s, snare(1)) for s in range(8, 16)))
WASH = line((0, cymbals(12)), (14, hihat(2)))

# Channel 3: short low notes reinforce the kick, then offbeat notes answer it.
# Alternating saw and square-like bass gives a harder timbre without adding
# actual distortion to the engine. The fifth and octave add movement.
def drive(root, mode=0):
    fifth = root * 2 ** (7 / 12)
    if mode == 0:
        return line(*((s, bass(root if s < 8 else root * 2, 2))
                      for s in (2, 6, 10, 14)))
    if mode == 1:
        return line(*((s + off, note) for s in (0, 4, 8, 12)
                      for off, note in ((0, saw(root, 1)), (2, bass(root, 2)))))
    if mode == 2:
        return riff(bass, (0, root, 2), (2, root * 2, 1),
                    (4, root, 2), (6, fifth, 2), (8, root, 2),
                    (10, root * 2, 1), (12, root, 2), (14, fifth, 1), (15, root, 1))
    if mode == 3:
        return riff(saw, (2, root, 1), (3, root * 2, 1), (6, root, 2),
                    (8, root, 1), (10, fifth, 1), (11, root * 2, 1),
                    (14, root, 1), (15, root, 1))
    return riff(sine, (0, root, 6), (8, root * 2, 4), (14, root, 2))


# Channel 4: original F-minor rave hooks, with chromatic tension (F sharp)
# and a C-major dominant turnaround. Motifs deliberately leave rhythmic gaps.
HOOK_A = (
    ((0, F4, 2), (3, F4, 1), (6, Gs4, 2), (8, C5, 2), (11, Fs4, 1), (12, F4, 2)),
    ((0, F4, 2), (3, F4, 1), (6, Gs4, 2), (8, Cs5, 2), (11, C5, 1), (14, Gs4, 2)),
    ((0, Ds4, 2), (3, G4, 1), (6, As4, 2), (8, G4, 2), (11, Ds5, 1), (14, As4, 2)),
    ((0, C4, 2), (3, E4, 1), (6, G4, 2), (8, C5, 2), (12, E5, 1), (14, C5, 2)),
)
HOOK_B = (
    ((0, F5, 1), (2, C5, 1), (3, Gs4, 1), (6, F5, 2), (10, Fs4, 1), (11, F4, 1), (14, C5, 2)),
    ((0, Cs5, 2), (3, Gs4, 1), (6, F4, 2), (9, Cs5, 1), (10, C5, 1), (12, Gs4, 2)),
    ((0, Ds5, 1), (2, As4, 1), (3, G4, 1), (6, Ds5, 2), (10, As4, 2), (14, G4, 2)),
    ((0, E5, 2), (3, G4, 1), (6, C5, 2), (8, E5, 1), (9, G4, 1), (12, C5, 2), (15, E4, 1)),
)
STABS = (
    ((0, F4, 3), (6, Gs4, 2), (10, C5, 2), (14, F5, 2)),
    ((0, Cs4, 3), (6, F4, 2), (10, Gs4, 2), (14, C5, 2)),
    ((0, Ds4, 3), (6, G4, 2), (10, As4, 2), (14, Ds5, 2)),
    ((0, C4, 3), (6, E4, 2), (10, G4, 2), (14, C5, 2)),
)
ROOTS = (F1, Cs2, Ds2, C2)


def phrase(hook, instrument, mode, drums, kicks=None):
    """A reusable four-bar phrase. Every bar still has four channels."""
    if kicks is None:
        kicks = (KICK,) * 4
    return [[kicks[i], drums[i], drive(root, mode), riff(instrument, *hook[i])]
            for i, root in enumerate(ROOTS)]


# 44 bars in seven sections. Energy changes through orchestration rather
# than random notes. The last bar resolves back into the first F-minor bar.
INTRO = [
    [KICK, HATS, drive(F1, 1), EMPTY],
    [KICK, DRUMS, drive(F1, 1), riff(saw, (10, F4, 2), (14, Fs4, 2))],
    [DOUBLE, BUSY, drive(F1, 2), riff(keys, *HOOK_A[0])],
    [ROLL, FILL, drive(C2, 3), riff(saw, (0, C5, 4), (8, E4, 2), (14, E5, 2))],
]
MAIN = (phrase(HOOK_A, saw, 1, (CRASH, DRUMS, DRUMS, FILL))
        + phrase(HOOK_A, keys, 2, (DRUMS, BUSY, DRUMS, FILL),
                 (KICK, DOUBLE, KICK, ROLL)))
SECOND = (phrase(HOOK_B, saw, 3, (CRASH, BUSY, BUSY, FILL))
          + phrase(HOOK_B, organ, 2, (DRUMS, BUSY, DRUMS, FILL),
                   (DOUBLE, KICK, DOUBLE, ROLL)))
BREAK = [
    [EMPTY, WASH, drive(F1, 4), riff(organ, (0, F4, 8), (8, C5, 8))],
    [BREAK_KICK, HATS, drive(Cs2, 4), riff(sine, *STABS[1])],
    [BREAK_KICK, DRUMS, drive(Ds2, 0), riff(keys, *STABS[2])],
    [BUILD_KICK, BUILD, drive(C2, 3), riff(saw, *HOOK_B[3])],
]
PEAK = (phrase(STABS, saw, 2, (CRASH, BUSY, DRUMS, FILL),
               (KICK, DOUBLE, KICK, ROLL))
        + phrase(HOOK_B, saw, 1, (CRASH, DRUMS, BUSY, FILL),
                 (DOUBLE, KICK, DOUBLE, ROLL)))
REPRISE = (phrase(HOOK_A, organ, 3, (CRASH, BUSY, DRUMS, FILL))
           + phrase(HOOK_A, saw, 2, (DRUMS, BUSY, DRUMS, FILL),
                    (KICK, DOUBLE, DOUBLE, ROLL)))
TURNAROUND = [
    [KICK, CRASH, drive(F1, 2), riff(saw, *HOOK_B[0])],
    [DOUBLE, BUSY, drive(Fs1, 3), riff(saw, (0, Fs4, 2), (6, C5, 2), (10, Fs4, 2))],
    [KICK, DRUMS, drive(F1, 1), riff(keys, (2, F4, 2), (6, Gs4, 2), (10, C5, 2))],
    [ROLL, FILL, drive(C2, 3), riff(saw, (0, C5, 2), (4, E4, 2), (8, C5, 2), (12, E4, 2))],
]

SONG = INTRO + MAIN + SECOND + BREAK + PEAK + REPRISE + TURNAROUND
assert len(SONG) == 44

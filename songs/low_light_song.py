# Low Light - an original late-night chiptune for SCEP 1.1.
"""
88 BPM, 44 bars, exactly two minutes. All ten instruments are used.
Four monophonic channels, with no external samples or engine modifications.
"""
from chiptune import (
    Sequence, silence, kick, snare, hihat, clap, cymbals,
    bass, sine, keys, saw, organ,
    G1, A1, As1, C2, Cs2, D2, E2, F2, G2, A2, As2, C3, D3, E3, F3, G3, A3,
    C4, Cs4, D4, E4, F4, G4, A4, As4, C5, Cs5, D5, E5, F5, G5, A5,
)

TITLE = 'Low Light'
BPM = 88
EMPTY = Sequence([silence(16)])

# Each bar has four channels and each channel has 16 sixteenth-note steps.
# In this song we place notes at explicit, zero-based step positions. This
# makes offbeat rhythms and syncopated melodies especially easy to read.
# The helper converts those positions to ordinary SCEP notes and rests.
def line(*events):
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


def melody(instrument, *events):
    # (start step, pitch, duration); change the instrument to change timbre.
    return line(*((step, instrument(pitch, length))
                  for step, pitch, length in events))


# CHANNEL 1: broken-beat drum patterns. Snare on steps 4 and 12 (beats 2
# and 4), with displaced kicks and occasional ghost hits. Unlike a techno
# kick on every beat, the gaps leave space for the bass and melody.
DRUM_1 = line((0, kick(3)), (4, snare(2)), (7, kick(2)),
          (10, kick(2)), (12, snare(3)))
DRUM_2 = line((0, kick(3)), (4, snare(2)), (8, kick(2)),
          (11, kick(1)), (12, snare(2)), (15, snare(1)))
DRUM_3 = line((0, kick(2)), (3, kick(1)), (4, snare(3)),
          (9, kick(3)), (12, snare(2)))
DRUM_4 = line((0, kick(3)), (4, snare(2)), (6, kick(2)),
          (12, snare(2)), (14, kick(2)))
DRUM_5 = line((0, kick(4)), (6, kick(2)), (12, snare(4)))
FILL = line((0, kick(3)), (4, snare(2)), (7, kick(2)),
            (11, snare(1)), (12, snare(2)), (14, snare(1)), (15, kick(1)))
SPARSE = line((0, kick(4)), (12, snare(3)))

# CHANNEL 2: hats, claps, cymbals, or a second melodic voice. Short hats on
# alternating odd steps create a loping rhythm without changing BPM.
H1 = line((2, hihat(1)), (5, hihat(1)), (8, hihat(1)),
          (10, hihat(1)), (13, hihat(1)), (15, hihat(1)))
H2 = line((1, hihat(1)), (4, clap(2)), (7, hihat(1)),
          (10, hihat(1)), (12, clap(2)), (15, hihat(1)))
H3 = line((2, hihat(1)), (6, hihat(2)), (9, hihat(1)),
          (12, clap(2)), (14, hihat(1)))
H4 = line((3, hihat(1)), (7, hihat(1)), (11, hihat(1)), (15, hihat(1)))
CRASH = line((0, cymbals(8)), (10, hihat(1)), (12, clap(2)), (15, hihat(1)))
WASH = line((0, cymbals(12)), (15, hihat(1)))
H_FILL = line((2, hihat(1)), (6, hihat(1)), (10, clap(2)),
              (12, hihat(1)), (13, hihat(1)), (14, hihat(1)), (15, hihat(1)))

# CHANNEL 3: sub-bass lines. The sine version is a softer, rounder sub;
# the bass and saw versions add harmonics when the arrangement builds.
# The fifth, octave and occasional approach note vary the root rhythm.
def sub(root, fifth, next_root):
    return melody(sine, (0, root, 6), (8, root, 3),
                  (12, fifth, 2), (15, next_root, 1))


def deep(root, fifth, next_root):
    return melody(bass, (0, root, 4), (6, root, 3),
                  (10, fifth, 2), (13, root * 2, 2), (15, next_root, 1))


def displaced(root, fifth, next_root):
    return melody(bass, (1, root, 5), (8, fifth, 2),
                  (11, root, 3), (15, next_root, 1))


def growl(root, fifth, next_root):
    return melody(saw, (0, root, 5), (7, root, 2),
                  (10, fifth, 2), (14, next_root, 2))


# CHANNEL 4: two main themes, organ interludes and variations of the hook.
# D minor is the tonal centre. Chord colours are implied by the individual
# notes (e.g. D-F-A-C-E for Dm9), not played as polyphonic chords.
# SCEP channels are monophonic; a second voice borrows channel 2 below.
A1_LEAD = melody(keys, (1, A4, 2), (5, F4, 3), (10, E4, 2), (13, D4, 3))
A2_LEAD = melody(keys, (0, F4, 4), (6, C5, 2), (10, A4, 3), (15, G4, 1))
A3_LEAD = melody(keys, (2, As4, 3), (7, G4, 2), (11, F4, 3))
A4_LEAD = melody(keys, (0, E4, 3), (5, G4, 2), (9, Cs4, 3), (14, E4, 2))
A1_VAR = melody(keys, (1, A4, 2), (4, C5, 2), (8, A4, 2), (11, F4, 2), (14, E4, 2))
A2_VAR = melody(keys, (2, C5, 3), (7, A4, 2), (11, F4, 2), (14, C4, 2))
A3_VAR = melody(keys, (0, G4, 3), (5, As4, 2), (9, D5, 3), (14, A4, 2))
A4_VAR = melody(sine, (2, E4, 3), (7, Cs4, 2), (10, G4, 2), (13, A4, 3))

# A higher-register answer theme over F major, C/E, G minor and A7.
B1 = melody(sine, (0, C5, 5), (7, A4, 3), (12, G4, 3))
B2 = melody(sine, (2, E5, 4), (8, D5, 2), (12, C5, 3))
B3 = melody(keys, (0, As4, 3), (5, D5, 4), (11, A4, 2), (14, G4, 2))
B4 = melody(keys, (1, E5, 2), (5, Cs5, 4), (11, A4, 3))
B5 = melody(sine, (0, F5, 4), (6, E5, 2), (9, C5, 3), (14, A4, 2))
B6 = melody(keys, (0, G4, 3), (4, C5, 3), (9, E5, 2), (12, D5, 4))
B7 = melody(organ, (0, D5, 6), (8, C5, 3), (13, As4, 3))
B8 = melody(sine, (0, A4, 4), (6, G4, 3), (11, Cs4, 4))

# A more urgent hook, using the saw sparingly to keep its brighter edge
# from dominating the whole track.
C1 = melody(saw, (2, D5, 2), (6, C5, 2), (9, A4, 3), (14, F4, 2))
C2_LEAD = melody(keys, (0, F5, 3), (5, D5, 2), (10, C5, 4))
C3_LEAD = melody(saw, (1, D5, 3), (6, As4, 2), (10, G4, 2), (13, A4, 3))
C4_LEAD = melody(keys, (0, Cs5, 3), (5, E5, 2), (9, G4, 2), (12, A4, 4))
C5_LEAD = melody(saw, (0, A4, 2), (3, D5, 3), (8, F5, 2), (12, E5, 3))
C6_LEAD = melody(organ, (1, C5, 5), (8, As4, 3), (13, A4, 3))
C7_LEAD = melody(keys, (2, G4, 3), (6, As4, 3), (10, D5, 2), (14, F5, 2))
C8_LEAD = melody(saw, (0, E5, 3), (5, Cs5, 2), (9, A4, 3), (14, G4, 2))


def bar(drums, percussion, low, lead):
    return [drums, percussion, low, lead]


# ARRANGEMENT: 4 + 8 + 8 + 4 + 8 + 8 + 4 = 44 bars.
# Each section is a list of complete bars. Concatenate them into SONG.
# The engine never needs to know about the higher-level section structure.
# Start with a round sine sub and a little breathing room. Introduce the
# organ, hats and broken beat gradually; save the first cymbal for Theme A.
INTRO = [
    bar(EMPTY, EMPTY, melody(sine, (1, D2, 10)),
        melody(sine, (9, F4, 3))),
    bar(EMPTY, EMPTY, melody(sine, (0, As1, 8), (10, F2, 4)),
        melody(organ, (3, F4, 6), (11, A4, 4))),
    bar(line((8, kick(3))), line((6, hihat(1)), (14, hihat(1))),
        sub(G1, D2, G1), melody(organ, (0, As4, 7), (10, A4, 5))),
    bar(SPARSE, H4, sub(A1, E2, Cs2),
        melody(keys, (3, E4, 3), (9, Cs4, 5))),
]

THEME_A = [
    bar(DRUM_1, CRASH, deep(D2, A2, C2), A1_LEAD),
    bar(DRUM_2, H1, displaced(As1, F2, A1), A2_LEAD),
    bar(DRUM_3, H2, deep(G1, D2, G1), A3_LEAD),
    bar(DRUM_4, H3, displaced(A1, E2, Cs2), A4_LEAD),
    bar(DRUM_2, H1, deep(D2, A2, C2), A1_VAR),
    bar(DRUM_1, H2, sub(As1, F2, A1), A2_VAR),
    bar(DRUM_4, H3, displaced(G1, D2, G1), A3_VAR),
    bar(FILL, H_FILL, deep(A1, E2, E2), A4_VAR),
]

THEME_B = [
    bar(DRUM_3, CRASH, deep(F2, C3, F2), B1),
    bar(DRUM_1, H1, sub(E2, G2, A1), B2),
    bar(DRUM_4, H3, displaced(G1, D2, G1), B3),
    bar(DRUM_2, H2, deep(A1, E2, E2), B4),
    bar(DRUM_1, H4, displaced(F2, C3, F2), B5),
    bar(DRUM_3, H1, deep(E2, G2, A1), B6),
    bar(DRUM_5, melody(organ, (0, G3, 8), (10, F3, 5)), sub(G1, D2, G1), B7),
    bar(FILL, WASH, displaced(A1, E2, A1), B8),
]

# Remove hats and use their channel for sustained keyboard counterpoint.
# This gives the impression of pads without requiring extra voices.
BREAKDOWN = [
    bar(EMPTY, melody(organ, (0, D3, 16)), melody(sine, (0, D2, 16)),
        melody(keys, (2, F4, 3), (7, A4, 3), (12, E5, 3))),
    bar(SPARSE, melody(organ, (0, F3, 8), (8, A3, 8)), melody(sine, (0, As1, 12)),
        melody(sine, (0, C5, 5), (8, As4, 5))),
    bar(DRUM_5, melody(organ, (0, D3, 8), (8, F3, 8)), sub(G1, D2, G1),
        melody(keys, (3, As4, 3), (9, A4, 3), (14, G4, 2))),
    bar(FILL, WASH, melody(bass, (0, A1, 7), (8, E2, 3), (12, A2, 4)),
        melody(organ, (0, Cs4, 6), (8, E4, 4), (12, G4, 4))),
]

SECOND_DROP = [
    bar(DRUM_1, CRASH, deep(D2, A2, C2), C1),
    bar(DRUM_3, H2, growl(As1, F2, A1), C2_LEAD),
    bar(DRUM_2, H1, deep(G1, D2, G1), C3_LEAD),
    bar(DRUM_4, H3, displaced(A1, E2, E2), C4_LEAD),
    bar(DRUM_3, H2, deep(D2, A2, C2), C5_LEAD),
    bar(DRUM_2, H4, growl(As1, F2, A1), C6_LEAD),
    bar(DRUM_4, H3, deep(G1, D2, G1), C7_LEAD),
    bar(FILL, H_FILL, displaced(A1, E2, Cs2), C8_LEAD),
]

# Return to the original hook with altered rhythm, register and timbre.
REPRISE = [
    bar(DRUM_2, CRASH, displaced(D2, A2, C2), A1_VAR),
    bar(DRUM_4, H3, deep(As1, F2, A1), melody(organ, (0, F4, 6), (8, C5, 4), (13, A4, 3))),
    bar(DRUM_1, H2, sub(G1, D2, G1), A3_LEAD),
    bar(DRUM_3, H1, deep(A1, E2, E2), A4_LEAD),
    bar(DRUM_4, H2, displaced(D2, A2, C2), melody(sine, (1, A4, 4), (7, F4, 3), (12, E4, 3))),
    bar(DRUM_2, H4, deep(As1, F2, A1), B5),
    bar(DRUM_5, melody(organ, (0, G3, 8), (8, D3, 8)), sub(G1, D2, G1), A3_VAR),
    bar(FILL, WASH, deep(A1, E2, E2), melody(keys, (0, Cs5, 3), (5, G4, 3), (10, E4, 4))),
]

# Strip the beat away, resolve to D minor and leave a short quiet gap.
OUTRO = [
    bar(DRUM_5, H4, sub(D2, A2, C2), A1_LEAD),
    bar(SPARSE, H1, sub(As1, F2, A1), melody(organ, (0, F4, 7), (9, C5, 5))),
    bar(EMPTY, melody(organ, (0, A3, 12)), melody(sine, (0, A1, 12)),
        melody(keys, (3, E4, 3), (8, Cs4, 3))),
    bar(EMPTY, EMPTY, melody(sine, (0, D2, 12)), melody(keys, (0, F4, 4), (6, A4, 3), (10, D4, 3))),
]

SECTIONS = [THEME_A, THEME_B, BREAKDOWN, SECOND_DROP, REPRISE, OUTRO]
SONG = [pattern for section in SECTIONS for pattern in section]


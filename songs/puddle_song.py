"""Neon Circuit: an original early-90s dance-inspired tune for SCEP."""
from chiptune import (Sequence, kick, clap, hihat, bass, keys, silence, saw, organ, cymbals, snare, sine,
                      A1, A2, G1, G2, F1, F2, E1, E2,
                      A4, C5, D5, E5, F5, G5, B4, Gs4)

TITLE = 'Neon Circuit'
BPM = 138

# A steady four-on-the-floor kick and alternating hats and claps.
KICK = Sequence([kick(4)] * 4)
DRUMS = Sequence([silence(2), hihat(2), clap(2), hihat(2)] * 2)


def bassline(low, high):
    # Offbeat octave jumps leave space for the kick.
    return Sequence([silence(2), bass(low, 2), silence(2), bass(high, 2)] * 2)


# A short, original syncopated hook in A minor, with a dominant turnaround.
# Each of the four channels is monophonic and occupies 16 steps per bar.
LEADS = [
    Sequence([keys(E5, 2), silence(1), keys(E5, 1), keys(C5, 2),
              keys(A4, 2), silence(2), keys(C5, 2), keys(E5, 2), silence(2)]),
    Sequence([keys(D5, 2), silence(1), keys(D5, 1), keys(B4, 2),
              keys(G5, 2), silence(2), keys(D5, 2), keys(B4, 2), silence(2)]),
    Sequence([keys(C5, 2), silence(1), keys(C5, 1), keys(A4, 2),
              keys(F5, 2), silence(2), keys(C5, 2), keys(A4, 2), silence(2)]),
    Sequence([keys(B4, 2), silence(1), keys(B4, 1), keys(Gs4, 2),
              keys(E5, 2), silence(2), keys(D5, 2), keys(E5, 2), silence(2)]),
]
ROOTS = [(A1, A2), (G1, G2), (F1, F2), (E1, E2)]
PATTERNS = [[KICK, DRUMS, bassline(low, high), lead]
            for (low, high), lead in zip(ROOTS, LEADS)]

# Preserve the original hook, but give it a full club-style arrangement.
EMPTY = Sequence([silence(16)])
HATS = Sequence([silence(2), hihat(2)] * 4)
CRASH = Sequence([cymbals(8), clap(2), hihat(2), hihat(4)])
FILL = Sequence([hihat(2), clap(2), hihat(4), snare(2), snare(2), snare(1), snare(1), snare(2)])


def alternate_bass(low, high):
    return Sequence([silence(2), bass(low, 2), bass(high, 1), silence(1),
                     bass(low, 2), silence(2), bass(high, 2), bass(low, 2), silence(2)])


def recolour(line, instrument):
    # Keep the rhythm and pitches, but change the timbre.
    return Sequence([silence(n.length) if n.instrument == 'silence'
                     else instrument(n.frequency, n.length) for n in line])


# A second hook with longer notes and a different rhythmic contour.
ANSWER = [
    Sequence([organ(A4, 4), organ(C5, 2), organ(E5, 2), silence(2), organ(G5, 2), organ(E5, 4)]),
    Sequence([organ(B4, 4), organ(D5, 2), organ(G5, 2), silence(2), organ(D5, 2), organ(B4, 4)]),
    Sequence([organ(A4, 4), organ(C5, 2), organ(F5, 2), silence(2), organ(E5, 2), organ(C5, 4)]),
    Sequence([organ(Gs4, 4), organ(B4, 2), organ(E5, 2), silence(2), organ(D5, 2), organ(E5, 4)]),
]


def section(leads, instrument, bass_fn=bassline):
    return [[KICK, CRASH if i == 0 else FILL if i == 3 else DRUMS,
             bass_fn(low, high), recolour(lead, instrument)]
            for i, ((low, high), lead) in enumerate(zip(ROOTS, leads))]


INTRO = [[EMPTY, EMPTY, alternate_bass(low, high), EMPTY] for low, high in ROOTS]
BUILD = [[KICK, HATS, bassline(low, high), EMPTY] for low, high in ROOTS]
MAIN = section(LEADS, saw)
RESPONSE = section(ANSWER, organ, alternate_bass)
BREAK = [[EMPTY, CRASH if i == 0 else HATS, EMPTY, recolour(lead, sine)]
         for i, lead in enumerate(ANSWER)]
DROP = section(LEADS, saw, alternate_bass)
OUTRO = [[KICK, HATS, bassline(low, high), EMPTY] for low, high in ROOTS]

# Sixteen four-bar phrases: 64 bars, about 1 minute 51 seconds.
SONG = (INTRO + BUILD + PATTERNS + MAIN * 2 + RESPONSE * 2 + BREAK
        + BUILD + DROP * 2 + RESPONSE + MAIN + DROP + PATTERNS + OUTRO)
assert len(SONG) == 64

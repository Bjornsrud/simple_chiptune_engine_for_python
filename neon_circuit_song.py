"""Neon Circuit: an original early-90s dance-inspired loop for SCEP."""
from chiptune import (Sequence, kick, clap, hihat, bass, keys, silence,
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

# Four-bar musical phrase, repeated four times (16 bars in total).
SONG = PATTERNS * 4

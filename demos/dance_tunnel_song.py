# Dance Tunnel - An original SCEP tune!
import chiptune as ct
from chiptune import Sequence, silence, kick, hihat, clap, bass, keys

# SCEP creates its note constants dynamically. Explicit local names allow
# static code analysis (e.g. Pylance) to recognise the notes in this file.
A1, F2, C2, G2 = (float(getattr(ct, n)) for n in ('A1', 'F2', 'C2', 'G2'))
A4, B4, C5, D5, E5, F5, G5, G4 = (
    float(getattr(ct, n)) for n in ('A4', 'B4', 'C5', 'D5', 'E5', 'F5', 'G5', 'G4')
)

TITLE = 'Dance Tunnel'
BPM = 132
EMPTY = Sequence([silence(16)])
KICK = Sequence([kick(4)] * 4)
HATS = Sequence([silence(2), hihat(2)] * 4)
DRUMS = Sequence([silence(2), hihat(2), clap(2), hihat(2)] * 2)

# A minor, F major, C major, G major: one root per bar.
ROOTS = [A1, F2, C2, G2]


def bassline(root: float) -> Sequence:
    """Offbeat bass, leaving room for the kick."""
    return Sequence([silence(2), bass(root, 2)] * 4)


def intro_bassline(root: float) -> Sequence:
    """Start on the downbeat so the bass leads each new loop."""
    return Sequence([bass(root, 2), silence(2)] * 4)


# Original syncopated hook. Each sequence occupies exactly 16 steps.
LEADS = [
    Sequence([keys(E5, 3), keys(C5, 1), silence(2), keys(A4, 2), keys(C5, 4), silence(4)]),
    Sequence([keys(F5, 3), keys(E5, 1), silence(2), keys(C5, 2), keys(A4, 4), silence(4)]),
    Sequence([keys(G5, 3), keys(E5, 1), silence(2), keys(C5, 2), keys(E5, 4), silence(4)]),
    Sequence([keys(D5, 3), keys(B4, 1), silence(2), keys(G4, 2), keys(B4, 2), keys(D5, 2), silence(4)]),
]

# The first four bars contain only bass. Drums enter during the next four.
# When the song loops, the same bass-only opening returns.
BASS_INTRO = [[EMPTY, EMPTY, intro_bassline(n), EMPTY] for n in ROOTS]
INTRO = [[KICK, HATS, bassline(n), EMPTY] for n in ROOTS]
assert len(ROOTS) == len(LEADS)
MAIN = [[KICK, DRUMS, bassline(n), lead] for n, lead in zip(ROOTS, LEADS)]
BREAK = [[EMPTY, HATS, EMPTY, lead] for lead in LEADS]

# 4 + 4 + 24 + 8 + 24 = 64 bars.
SONG = BASS_INTRO + INTRO + MAIN * 6 + BREAK * 2 + MAIN * 6
assert len(SONG) == 64

# Moonshine Bytes - An original SCEP tune

from chiptune import (Sequence, kick, snare, hihat, bass, sine, silence,
                      C2, Gs1, Ds2, As1, C4, Ds4, G4, As4, Gs4, F4, D4)

TITLE = 'Moonshine Bytes'
BPM = 140
# Each channel occupies one bar: 16 sixteenth-note steps.
KICK = Sequence([kick(4)] * 4)
HATS = Sequence([silence(2), hihat(2)] * 4)
DRUMS = Sequence([silence(2), hihat(2), snare(2), hihat(2)] * 2)
EMPTY = Sequence([silence(16)])


def bassline(root):
    # Offbeat bass leaves space for the kick.
    return Sequence([silence(2), bass(root, 2)] * 4)


LEADS = [
    Sequence([sine(C4, 2), silence(2), sine(Ds4, 2), sine(G4, 2),
              silence(2), sine(G4, 2), sine(Ds4, 2), silence(2)]),
    Sequence([sine(C4, 2), silence(2), sine(Ds4, 2), sine(Gs4, 2),
              silence(2), sine(G4, 2), sine(Ds4, 2), silence(2)]),
    Sequence([sine(Ds4, 2), silence(2), sine(G4, 2), sine(As4, 2),
              silence(2), sine(G4, 2), sine(F4, 2), silence(2)]),
    Sequence([sine(D4, 2), silence(2), sine(F4, 2), sine(G4, 2),
              silence(2), sine(F4, 2), sine(D4, 2), silence(2)]),
]
ROOTS = [C2, Gs1, Ds2, As1]
INTRO = [[KICK, HATS, bassline(n), EMPTY] for n in ROOTS]
MAIN = [[KICK, DRUMS, bassline(n), lead] for n, lead in zip(ROOTS, LEADS)]
BREAK = [[EMPTY, HATS, bassline(n), lead] for n, lead in zip(ROOTS, LEADS)]
# 8 + 24 + 8 + 24 = 64 bars. Hi-hat and snare share channel two.
SONG = INTRO * 2 + MAIN * 6 + BREAK * 2 + MAIN * 6
assert len(SONG) == 64

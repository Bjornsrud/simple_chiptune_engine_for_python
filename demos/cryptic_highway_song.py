# Cryptic Highway - An original SCEP tune!
from chiptune import (Sequence, kick, hihat, snare, clap, bass, keys, sine,
                      silence, C2, A1, F2, G2, C4, E4, G4, A4, B4, F4,
                      C5, D5, E5, G5, A5)

TITLE = 'Cryptic Highway'
BPM = 150
EMPTY = Sequence([silence(16)])
KICK = Sequence([kick(4)] * 4)
HATS = Sequence([hihat(2)] * 8)
DRUMS = Sequence([hihat(2), hihat(2), snare(2), hihat(2),
                  hihat(2), hihat(2), clap(2), hihat(2)])


def bassline(root):
    # Alternate the root and its octave (twice the frequency).
    return Sequence([bass(root, 2), bass(root * 2, 1), silence(1)] * 4)


ROOTS = [C2, A1, F2, G2]
# Four bars of bright arpeggios. Every note lasts one sixteenth.
ARPEGGIOS = [
    Sequence([keys(n, 1) for n in [C4, E4, G4, C5, E5, C5, G4, E4] * 2]),
    Sequence([keys(n, 1) for n in [A4, C5, E5, A5, E5, C5, E5, C5] * 2]),
    Sequence([keys(n, 1) for n in [F4, A4, C5, F4, A4, C5, E5, C5] * 2]),
    Sequence([keys(n, 1) for n in [G4, B4, D5, G5, D5, B4, G4, D5] * 2]),
]
HOOKS = [
    Sequence([sine(E5, 2), sine(G5, 2), silence(2), sine(C5, 2),
              sine(E5, 4), silence(4)]),
    Sequence([sine(E5, 2), sine(A5, 2), silence(2), sine(C5, 2),
              sine(E5, 4), silence(4)]),
    Sequence([sine(C5, 2), sine(A4, 2), silence(2), sine(F4, 2),
              sine(C5, 4), silence(4)]),
    Sequence([sine(D5, 2), sine(G5, 2), silence(2), sine(B4, 2),
              sine(G4, 4), silence(4)]),
]
INTRO = [[KICK, HATS, bassline(root), arp]
         for root, arp in zip(ROOTS, ARPEGGIOS)]
MAIN = [[KICK, DRUMS, bassline(root), hook]
        for root, hook in zip(ROOTS, HOOKS)]
BREAK = [[EMPTY, HATS, bassline(root), arp]
         for root, arp in zip(ROOTS, ARPEGGIOS)]
# 4 + 12 + 4 + 12 = 32 bars.
SONG = INTRO + MAIN * 3 + BREAK + MAIN * 3

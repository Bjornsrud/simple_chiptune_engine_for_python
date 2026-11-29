# Cassette Castle - An original SCEP chiptune."""
from chiptune import (Sequence, kick, snare, hihat, clap, cymbals, bass, keys,
                      saw, organ, sine, silence, D2, G2, A1, F2, C2, As1,
                      D4, E4, F4, G4, A4, As4, C5, Cs5, D5, E5, F5, G5, A5)

TITLE = 'Cassette Castle'
BPM = 128
EMPTY = Sequence([silence(16)])
# A syncopated game-music rhythm rather than a constant dance beat.
KICK = Sequence([kick(6), kick(2), silence(4), kick(4)])
KICK_ALT = Sequence([kick(4), silence(2), kick(2), kick(6), silence(2)])
BEAT = Sequence([hihat(4), snare(4), hihat(4), snare(4)])
CLAPS = Sequence([hihat(2), hihat(2), clap(2), hihat(2)] * 2)
CRASH = Sequence([cymbals(12), snare(4)])
FILL = Sequence([hihat(4), snare(4), snare(2), snare(2), snare(1), snare(1), snare(2)])


def tune(instrument, motif):
    return Sequence([instrument(n, d) if n is not None else silence(d) for n, d in motif])


# Two contrasting eight-bar themes: D minor and its relative major, F.
MINOR_ROOTS = [D2, As1, G2, A1, D2, F2, G2, A1]
MAJOR_ROOTS = [F2, C2, D2, As1, F2, G2, As1, A1]
QUEST = [
    [(D5,3),(A4,1),(F4,2),(A4,2),(D5,4),(C5,2),(A4,2)],
    [(As4,2),(D5,2),(F5,4),(D5,2),(C5,2),(As4,4)],
    [(G4,2),(As4,2),(D5,2),(G5,2),(F5,4),(D5,4)],
    [(E5,2),(Cs5,2),(A4,4),(E5,2),(Cs5,2),(A4,4)],
    [(D5,2),(F5,2),(A5,4),(G5,2),(F5,2),(D5,4)],
    [(C5,3),(A4,1),(F4,4),(A4,2),(C5,2),(F5,4)],
    [(G5,4),(F5,2),(D5,2),(As4,4),(G4,4)],
    [(A4,2),(Cs5,2),(E5,4),(Cs5,2),(A4,2),(D5,4)],
]
SUNRISE = [
    [(F5,4),(E5,2),(C5,2),(A4,4),(C5,4)],
    [(G5,2),(E5,2),(D5,2),(C5,2),(G4,4),(E4,4)],
    [(A4,2),(D5,2),(F5,4),(E5,2),(D5,2),(A4,4)],
    [(As4,4),(D5,4),(F5,4),(D5,4)],
    [(F5,2),(A5,2),(G5,2),(F5,2),(C5,4),(A4,4)],
    [(G4,2),(As4,2),(D5,4),(G5,2),(F5,2),(D5,4)],
    [(F5,3),(D5,1),(As4,4),(C5,2),(D5,2),(F5,4)],
    [(E5,4),(Cs5,4),(A4,4),(None,4)],
]
# Chord tones spelled out so the arpeggios follow the harmony.
CHORDS = [(D4,F4,A4,D5), (As4,D5,F5,As4), (G4,As4,D5,G5), (A4,Cs5,E5,A5),
          (D4,F4,A4,D5), (F4,A4,C5,F5), (G4,As4,D5,G5), (A4,Cs5,E5,A5)]
ARP = [[(n,1) for n in (list(c) + [c[2],c[1],c[3],c[0]]) * 2] for c in CHORDS]


def lowline(root, style):
    fifth = root * 2 ** (7 / 12)
    if style == 'march':
        return Sequence([bass(root,3), silence(1), bass(root,2), bass(fifth,2),
                         bass(root*2,4), bass(fifth,2), silence(2)])
    if style == 'pedal':
        return Sequence([bass(root,2), bass(root,1), silence(1)] * 4)
    return Sequence([organ(root,8), organ(fifth,4), organ(root*2,4)])


def section(roots, motifs, instrument, style, percussion=BEAT):
    """Compose eight four-channel bars, adding a crash and closing fill."""
    return [[KICK if i % 2 == 0 else KICK_ALT,
             CRASH if i == 0 else FILL if i == 7 else percussion,
             lowline(root, style), tune(instrument, motif)]
            for i, (root, motif) in enumerate(zip(roots, motifs))]


# Eight eight-bar sections: two minutes at 128 BPM.
# The same themes return with different instruments and bass figures.
INTRO = [[EMPTY if i < 4 else KICK_ALT, CRASH if i == 0 else EMPTY if i < 4 else BEAT,
          lowline(root, 'held'), tune(keys, motif)]
         for i, (root, motif) in enumerate(zip(MINOR_ROOTS, ARP))]
A = section(MINOR_ROOTS, QUEST, saw, 'march')
B = section(MAJOR_ROOTS, SUNRISE, organ, 'pedal', CLAPS)
C = section(MINOR_ROOTS, ARP, saw, 'pedal', CLAPS)
BRIDGE = [[EMPTY if i < 4 else KICK_ALT, CRASH if i == 0 else FILL if i == 7 else EMPTY,
           lowline(root, 'held'), tune(sine, motif)]
          for i, (root, motif) in enumerate(zip(MAJOR_ROOTS, SUNRISE))]
A2 = section(MINOR_ROOTS, QUEST, keys, 'pedal', CLAPS)
B2 = section(MAJOR_ROOTS, SUNRISE, saw, 'march')
# Resolve the final phrase to D minor instead of leaving a dominant hanging.
FINALE = section(MINOR_ROOTS[:-1] + [D2], QUEST[:-1] + [[(A4,2),(F4,2),(D4,4),(D5,8)]], organ, 'march')
SONG = INTRO + A + B + C + BRIDGE + A2 + B2 + FINALE


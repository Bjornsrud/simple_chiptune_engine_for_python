# Starlight Racer - an original SCEP chiptune
from chiptune import (Sequence, kick, snare, hihat, cymbals, bass, saw, organ,
                      silence, C2, A1, F2, G2, E2, D2,
                      C4, D4, E4, F4, G4, A4, B4, C5, D5, E5, F5, G5, A5)

TITLE = 'Starlight Racer'
BPM = 144
EMPTY = Sequence([silence(16)])
KICK = Sequence([kick(4)] * 4)
BROKEN_KICK = Sequence([kick(4), silence(2), kick(2), kick(4), silence(4)])
BEAT = Sequence([hihat(4), snare(4), hihat(4), snare(4)])
FAST_BEAT = Sequence([hihat(2), hihat(2), snare(2), hihat(2)] * 2)
FILL = Sequence([hihat(4), snare(4), snare(2), snare(2), snare(1), snare(1), snare(2)])
CRASH = Sequence([cymbals(8), hihat(4), snare(4)])

# A phrase is eight bars. Each motif contains (pitch, duration) pairs;
# None reserves silent steps. The instrument can be changed independently.
def melody(instrument, motif):
    return Sequence([instrument(pitch, length) if pitch is not None else silence(length)
                     for pitch, length in motif])

# A major-key arcade theme, followed by a contrasting, lower-register answer.
THEME = [
    [(E5,2),(G5,2),(C5,4),(E5,2),(D5,2),(C5,4)],
    [(C5,2),(E5,2),(A4,4),(C5,2),(E5,2),(G5,4)],
    [(A4,2),(C5,2),(F5,4),(E5,2),(C5,2),(A4,4)],
    [(B4,2),(D5,2),(G5,4),(F5,2),(D5,2),(G4,4)],
    [(E5,1),(G5,1),(E5,2),(C5,4),(D5,2),(E5,2),(G5,4)],
    [(A5,4),(G5,2),(E5,2),(C5,4),(E5,2),(C5,2)],
    [(F5,2),(A5,2),(G5,2),(F5,2),(E5,2),(C5,2),(A4,4)],
    [(D5,2),(B4,2),(G4,4),(B4,2),(D5,2),(C5,4)],
]
ANSWER = [
    [(A4,4),(E5,4),(D5,2),(C5,2),(A4,4)],
    [(G4,2),(B4,2),(E5,4),(D5,4),(B4,4)],
    [(F4,2),(A4,2),(C5,4),(E5,2),(F5,2),(A4,4)],
    [(D5,4),(A4,4),(F4,2),(A4,2),(C5,4)],
    [(C5,3),(E5,1),(A5,4),(G5,2),(E5,2),(C5,4)],
    [(B4,2),(E5,2),(G5,4),(E5,2),(D5,2),(B4,4)],
    [(A4,2),(C5,2),(F5,2),(A5,2),(G5,4),(F5,4)],
    [(D5,4),(B4,4),(G4,2),(B4,2),(D5,4)],
]
MAIN_ROOTS = [C2, A1, F2, G2] * 2
ALT_ROOTS = [A1, E2, F2, D2, A1, E2, F2, G2]
# Chord tones for rapid tracker-style arpeggios (one note at a time).
CHORDS = [(C4,E4,G4,C5), (A4,C5,E5,A5), (F4,A4,C5,F5), (G4,B4,D5,G5)]


def bassline(root, style):
    fifth = root * 2 ** (7 / 12)
    if style == 'running':
        return Sequence([bass(root,2), bass(root*2,2), bass(fifth,2), bass(root*2,2)] * 2)
    if style == 'syncopated':
        return Sequence([bass(root,3), silence(1), bass(root*2,2), bass(fifth,2),
                         bass(root,2), silence(2), bass(root*2,2), bass(fifth,2)])
    return Sequence([bass(root,6), silence(2), bass(fifth,4), bass(root*2,4)])


def phrase(roots, motifs, instrument, rhythm='fast', low='running'):
    """Build eight bars, changing drums at phrase boundaries."""
    bars = []
    for i, (root, motif) in enumerate(zip(roots, motifs)):
        drums = CRASH if i == 0 else FILL if i == 7 else FAST_BEAT if rhythm == 'fast' else BEAT
        bars.append([KICK if rhythm == 'fast' else BROKEN_KICK, drums,
                     bassline(root, low), melody(instrument, motif)])
    return bars


# Vary the arpeggio direction, octave and rhythm on successive bars.
ARPS = [
    [(n,1) for n in (list(chord) + list(chord[::-1])) * 2]
    if i < 4 else [(n,2) for n in (chord[0],chord[2],chord[1],chord[3],chord[2],chord[1],chord[3],chord[0])]
    for i, chord in enumerate(CHORDS * 2)
]
# Nine eight-bar sections. The returning hook changes timbre and backing.
INTRO = [[EMPTY if i < 2 else BROKEN_KICK, CRASH if i == 0 else BEAT if i >= 2 else EMPTY,
          EMPTY if i < 4 else bassline(root, 'long'), melody(organ, motif)]
         for i, (root, motif) in enumerate(zip(MAIN_ROOTS, ARPS))]
A = phrase(MAIN_ROOTS, THEME, saw)
B = phrase(ALT_ROOTS, ANSWER, organ, low='syncopated')
C = phrase(MAIN_ROOTS, ARPS, saw, low='syncopated')
BREAK = [[EMPTY if i < 4 else BROKEN_KICK, CRASH if i == 0 else FILL if i == 7 else EMPTY,
          bassline(root, 'long'), melody(organ, motif)]
         for i, (root, motif) in enumerate(zip(ALT_ROOTS, ANSWER))]
A2 = phrase(MAIN_ROOTS, THEME, organ, low='syncopated')
B2 = phrase(ALT_ROOTS, ANSWER, saw)
FINALE = phrase(MAIN_ROOTS, THEME[:4] + ARPS[4:], saw)
OUTRO = phrase(MAIN_ROOTS, ARPS[:4] + THEME[4:], organ, rhythm='slow', low='long')
SONG = INTRO + A + B + C + BREAK + A2 + B2 + FINALE + OUTRO

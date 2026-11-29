# Copper Dreams - An original SCEP tune!
# Early 90s rave / techno, written for Demo 0.
from chiptune import (Sequence, silence, kick, clap, hihat, snare, cymbals,
                      bass, pulse, saw, keys,
                      F1, F2, Gs2, As1, As2, C2, C3, Ds2, Ds3,
                      F3, G3, Gs3, As3, C4, Cs4, Ds4, F4, G4, Gs4)

TITLE = 'Copper Dreams'
BPM = 148
EMPTY = Sequence([silence(16)])
KICK = Sequence([kick(4)] * 4)
HATS = Sequence([silence(2), hihat(2)] * 4)
DRUMS = Sequence([silence(2), hihat(2), clap(2), hihat(2)] * 2)
FILL = Sequence([silence(2), hihat(2), clap(2), hihat(2),
                 silence(2), hihat(2), snare(1), snare(1), snare(1), snare(1)])
CRASH = Sequence([cymbals(4), clap(2), hihat(2), silence(2), hihat(2), clap(2), hihat(2)])
BUILD = Sequence([snare(2)] * 8)
ROLL = Sequence([snare(1)] * 16)

# Bass stays low, leaving the downbeats to the kick.
def offbeat(root):
    return Sequence([silence(2), bass(root, 2)] * 4)


def rolling(root, fifth, octave):
    return Sequence([silence(1), bass(root, 2), bass(root, 1),
                     silence(1), bass(root, 2), bass(fifth, 1),
                     silence(1), bass(root, 2), bass(root, 1),
                     silence(1), bass(octave, 2), bass(root, 1)])


# Original syncopated rave hook in the F minor register.
# Every tuple reserves 16 steps; zero denotes a rest.
HOOK = [
    [(F4, 2), (0, 1), (F4, 2), (0, 1), (Ds4, 2),
     (C4, 3), (0, 1), (Gs3, 2), (C4, 2)],
    [(F4, 2), (0, 1), (F4, 2), (0, 1), (Gs4, 2),
     (G4, 2), (F4, 2), (Ds4, 3), (0, 1)],
    [(Cs4, 2), (0, 1), (Cs4, 2), (0, 1), (Ds4, 2),
     (F4, 3), (0, 1), (Ds4, 2), (C4, 2)],
    [(As3, 2), (0, 1), (C4, 2), (0, 1), (Ds4, 2),
     (C4, 2), (Gs3, 2), (F3, 3), (0, 1)],
]

# A more sustained response to the staccato hook.
RESPONSE = [
    [(C4, 4), (Ds4, 2), (F4, 4), (0, 2), (Ds4, 2), (C4, 2)],
    [(Gs3, 3), (0, 1), (C4, 4), (F4, 6), (0, 2)],
    [(F4, 4), (Ds4, 2), (Cs4, 4), (0, 2), (Gs3, 2), (Cs4, 2)],
    [(Ds4, 3), (0, 1), (C4, 4), (As3, 4), (C4, 2), (0, 2)],
]

# Short, rhythmic synth stabs for the stripped-down groove.
STABS = [
    [(0, 2), (F3, 2), (0, 2), (C4, 2), (0, 2), (F3, 2), (0, 2), (Gs3, 2)],
    [(0, 2), (F3, 2), (0, 2), (Ds4, 2), (0, 2), (C4, 2), (0, 2), (Gs3, 2)],
    [(0, 2), (As3, 2), (0, 2), (Cs4, 2), (0, 2), (F3, 2), (0, 2), (As3, 2)],
    [(0, 2), (Ds3, 2), (0, 2), (As3, 2), (0, 2), (C4, 2), (0, 2), (Ds4, 2)],
]


def phrase(instrument, notes):
    return Sequence([instrument(n, length) if n else silence(length)
                     for n, length in notes])


# F minor pedal, then B-flat minor and E-flat for the turnaround.
ROOTS = [F2, F2, As1, Ds2]
BASS = [(F2, C3, F2), (F2, C3, F2), (As1, F2, As2), (Ds2, As2, Ds3)]


def section(bars, lead, *, drums=DRUMS, busy=False):
    result = []
    for i in range(bars):
        j = i % 4
        percussion = FILL if i % 8 == 7 else (CRASH if i == 0 and drums == DRUMS else drums)
        low = rolling(*BASS[j]) if busy else offbeat(ROOTS[j])
        result.append([KICK, percussion, low, lead[j]])
    return result


PULSE_HOOK = [phrase(pulse, notes) for notes in HOOK]
SAW_HOOK = [phrase(saw, notes) for notes in HOOK]
PULSE_RESPONSE = [phrase(pulse, notes) for notes in RESPONSE]
SAW_STABS = [phrase(saw, notes) for notes in STABS]
KEY_STABS = [phrase(keys, notes) for notes in STABS]

# 8-bar DJ-style opening, with the rhythmic riff revealed in stages.
INTRO = [[KICK, HATS if i >= 4 else EMPTY, offbeat(F2),
          SAW_STABS[i % 4] if i >= 4 else EMPTY] for i in range(8)]
GROOVE = section(8, SAW_STABS, busy=True)
MAIN = section(16, PULSE_HOOK, busy=True)
ANSWER = section(8, PULSE_RESPONSE)

# A beatless breakdown: use the freed kick channel for a low synth response.
BREAK = [[phrase(keys, STABS[i % 4]) if i >= 4 else EMPTY,
          HATS if i >= 4 else EMPTY,
          Sequence([bass(ROOTS[i % 4], 8), silence(8)]),
          PULSE_RESPONSE[i % 4]] for i in range(8)]

# Eight bars of tension, from filtered-feeling stabs to a snare roll.
RISE = [[KICK if i >= 4 else EMPTY,
         HATS if i < 4 else (BUILD if i < 7 else ROLL),
         offbeat(F2) if i < 7 else EMPTY,
         SAW_STABS[i % 4] if i < 4 else PULSE_HOOK[i % 4]] for i in range(8)]

# Final rave section, with a contrasting brighter saw hook before the reprise.
FINALE = (section(8, SAW_HOOK, busy=True) +
          section(8, PULSE_RESPONSE, busy=True) +
          section(8, PULSE_HOOK, busy=True))

# Strip back the lead and hats to make the loop return naturally to the intro.
OUTRO = [[KICK, DRUMS if i < 4 else (HATS if i < 6 else EMPTY),
          offbeat(ROOTS[i % 4] if i < 4 else F2),
          KEY_STABS[i % 4] if i < 4 else EMPTY] for i in range(8)]

# 88 bars, approximately 2:23.
SONG = INTRO + GROOVE + MAIN + ANSWER + BREAK + RISE + FINALE + OUTRO

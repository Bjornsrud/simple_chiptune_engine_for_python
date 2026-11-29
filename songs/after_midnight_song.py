# After Midnight - an original SCEP Tune!

"""
Eight 64-bar sections, 512 bars in total. Four monophonic channels:
    1. Kick
    2. Hi-hat, clap and snare
    3. Bass
    4. Keys or sine lead

"""
from chiptune import (
    Sequence, kick, clap, snare, hihat, bass, keys, sine, silence,
    A1, C2, D2, E2, F1, G1,
    A4, C5, E5, C4, E4, G4, D4, F4, Gs4, B4, D5,
)

TITLE = 'After Midnight'
BPM = 136

# One bar has 16 steps (sixteenth notes). A section is 64 bars, made
# from eight 8-bar phrases. The engine still receives a flat list of bars.
EMPTY = Sequence([silence(16)])

# Chord data: bass root and three notes for the monophonic lead.
# These notes are played one at a time, not as simultaneous chords.
CHORDS = {
    'Am': (A1, (A4, C5, E5)),
    'C':  (C2, (C4, E4, G4)),
    'Dm': (D2, (D4, F4, A4)),
    'E':  (E2, (E4, Gs4, B4)),
    'F':  (F1, (F4, A4, C5)),
    'G':  (G1, (G4, B4, D5)),
}

# Four harmonic routes, each eight bars long. The major E chord adds
# a characteristic minor-key turnaround before returning to Am.
PROGRESSIONS = {
    'night':  'Am Am F G Am Am F E'.split(),
    'lift':   'F G Am Am F G C E'.split(),
    'break':  'Dm Dm F F C G Am E'.split(),
    'rave':   'Am C G F Dm F G E'.split(),
}

# A drum sequence reserves time even when the percussion sound is short.
KICKS = {
    'off': EMPTY,
    'half': Sequence([kick(8)] * 2),
    'four': Sequence([kick(4)] * 4),
    'skip': Sequence([kick(4), kick(4), silence(4), kick(4)]),
    'fill': Sequence([kick(4), kick(4), kick(4), kick(2), kick(2)]),
}
PERCUSSION = {
    'off': EMPTY,
    'hats': Sequence([silence(2), hihat(2)] * 4),
    'claps': Sequence([silence(2), hihat(2), clap(2), hihat(2)] * 2),
    'busy': Sequence([hihat(1), silence(1), hihat(2), clap(2), hihat(1), hihat(1)] * 2),
    'snare': Sequence([silence(4), snare(4)] * 2),
    'fill': Sequence([silence(2), hihat(2), clap(2), hihat(2),
                      snare(2), snare(2), snare(1), snare(1), snare(1), snare(1)]),
    'roll': Sequence([snare(2)] * 4 + [snare(1)] * 8),
}

# Bass rhythms. The first number is a multiplier of the chord root
# (1 = root, 2 = octave, 1.5 = approximate perfect fifth).
# None means silence; the second number is always the duration in steps.
BASS_RHYTHMS = {
    'off': [(None, 16)],
    'pedal': [(1, 6), (None, 2)] * 2,
    'offbeat': [(None, 2), (1, 2)] * 4,
    'octave': [(None, 2), (1, 2), (None, 2), (2, 2)] * 2,
    'gallop': [(1, 2), (None, 1), (2, 1)] * 4,
    'sync': [(1, 2), (None, 1), (1, 1), (None, 2), (2, 2),
             (1, 2), (None, 2), (1.5, 2), (2, 2)],
    'drive': [(1, 1), (None, 1), (1, 1), (2, 1)] * 4,
    'turn': [(1, 2), (None, 2), (1, 2), (2, 2),
             (1, 2), (1.5, 2), (2, 2), (None, 2)],
}


def bassline(chord, rhythm):
    root, _ = CHORDS[chord]
    return Sequence([silence(n) if ratio is None else bass(root * ratio, n)
                     for ratio, n in BASS_RHYTHMS[rhythm]])


# Melodic motifs use indices into the chord, rather than fixed frequencies.
# 0, 1, 2 are root, third and fifth; 3, 4, 5 are those notes an octave up.
# Transposing the motif through the chord progression creates a coherent
# melody while allowing the rhythm and contour to change independently.
# Each motif has a distinct question/answer or turnaround variation.
MOTIFS = {
    'off': [(None, 16)],
    'signal': [(None, 4), (2, 4), (None, 4), (1, 2), (0, 2)],
    'stab': [(0, 2), (None, 2), (2, 1), (None, 1), (2, 2),
             (None, 2), (1, 2), (0, 2), (None, 2)],
    'stab_answer': [(2, 2), (None, 1), (2, 1), (1, 2), (0, 2),
                    (None, 2), (2, 2), (3, 2), (None, 2)],
    'hook': [(2, 3), (1, 1), (0, 2), (None, 2), (0, 2), (1, 2), (2, 4)],
    'hook_answer': [(3, 2), (2, 2), (1, 3), (0, 1), (None, 2), (1, 2), (0, 4)],
    'lift': [(0, 2), (1, 2), (2, 2), (3, 2), (2, 4), (None, 2), (1, 2)],
    'lift_answer': [(2, 2), (3, 2), (4, 2), (3, 2), (2, 2), (1, 2), (0, 4)],
    'arp': [(n, 1) for n in (0, 1, 2, 3, 2, 1, 2, 1, 0, 2, 3, 4, 3, 2, 1, 2)],
    'arp_answer': [(n, 1) for n in (3, 2, 1, 0, 1, 2, 3, 2, 4, 3, 2, 1, 2, 1, 0, 2)],
    'wide': [(0, 6), (None, 2), (2, 4), (1, 4)],
    'wide_answer': [(3, 4), (2, 4), (1, 2), (None, 2), (0, 4)],
    'rave': [(0, 1), (0, 1), (2, 2), (None, 1), (1, 1), (2, 2),
             (3, 1), (2, 1), (1, 2), (0, 2), (None, 2)],
    'rave_answer': [(3, 2), (None, 1), (2, 1), (3, 2), (4, 2),
                    (3, 1), (2, 1), (1, 2), (0, 2), (None, 2)],
    'peak': [(2, 2), (3, 2), (4, 1), (3, 1), (2, 2),
             (5, 2), (4, 2), (3, 2), (2, 2)],
    'peak_answer': [(5, 2), (4, 2), (3, 2), (2, 2), (1, 2), (2, 2), (0, 4)],
    'end': [(2, 4), (1, 4), (0, 6), (None, 2)],
}


def melody(chord, motif, instrument):
    _, notes = CHORDS[chord]
    return Sequence([silence(n) if degree is None else
                     instrument(notes[degree % 3] * (2 ** (degree // 3)), n)
                     for degree, n in MOTIFS[motif]])


def phrase(progression, beat, drums, low, lead, instrument=keys, fills=True):
    """Build eight bars, with a melodic answer and occasional drum fills."""
    bars = []
    for i, chord in enumerate(PROGRESSIONS[progression]):
        # Each four-bar sentence ends with a different melodic contour.
        motif = lead
        if i % 4 == 3 and lead + '_answer' in MOTIFS:
            motif = lead + '_answer'
        kick_style, drum_style, bass_style = beat, drums, low
        if fills and i == 7:
            if beat == 'four':
                kick_style = 'fill'
            if drums in ('claps', 'busy', 'snare'):
                drum_style = 'fill'
            if low in ('octave', 'gallop', 'sync', 'drive'):
                bass_style = 'turn'
        bars.append([KICKS[kick_style], PERCUSSION[drum_style],
                     bassline(chord, bass_style), melody(chord, motif, instrument)])
    return bars


# Each row below describes one eight-bar phrase, not a single bar.
# Arguments: harmony, kick, percussion, bass, lead motif, lead instrument.
# The eight sections form a long DJ-style arrangement rather than a
# single loop. Change their order, repeat a section, or insert your own.
# Short rhythmic patterns recur intentionally, while the arrangement,
# harmony, melodic contour and instrumentation evolve.

def section(*phrases):
    result = [bar for spec in phrases for bar in phrase(*spec)]
    assert len(result) == 64
    return result


PATTERN_A = section(  # 01 - After-hours intro: drums, then bass and signals
    ('night', 'four', 'hats', 'off', 'off'),
    ('night', 'four', 'claps', 'offbeat', 'off'),
    ('night', 'four', 'claps', 'octave', 'off'),
    ('night', 'four', 'claps', 'octave', 'signal', sine),
    ('lift', 'four', 'claps', 'gallop', 'signal'),
    ('night', 'four', 'busy', 'octave', 'stab'),
    ('rave', 'four', 'claps', 'sync', 'stab'),
    ('night', 'skip', 'snare', 'octave', 'lift'),
)
PATTERN_B = section(  # 02 - First main theme
    ('night', 'four', 'claps', 'octave', 'hook'),
    ('lift', 'four', 'busy', 'octave', 'hook'),
    ('rave', 'four', 'claps', 'sync', 'stab'),
    ('night', 'four', 'busy', 'gallop', 'hook'),
    ('lift', 'four', 'claps', 'octave', 'lift'),
    ('rave', 'four', 'busy', 'drive', 'rave'),
    ('night', 'four', 'claps', 'sync', 'hook', sine),
    ('break', 'skip', 'snare', 'pedal', 'wide', sine),
)
PATTERN_C = section(  # 03 - Acid-like rhythmic bass and changing arpeggios
    ('rave', 'four', 'claps', 'drive', 'off'),
    ('night', 'four', 'busy', 'sync', 'stab'),
    ('rave', 'four', 'claps', 'drive', 'arp'),
    ('lift', 'four', 'busy', 'gallop', 'arp', sine),
    ('break', 'four', 'claps', 'sync', 'rave'),
    ('night', 'four', 'busy', 'drive', 'rave'),
    ('lift', 'four', 'claps', 'octave', 'peak'),
    ('night', 'skip', 'snare', 'pedal', 'signal', sine),
)
PATTERN_D = section(  # 04 - Breakdown and rising tension
    ('break', 'off', 'off', 'pedal', 'wide', sine),
    ('lift', 'off', 'hats', 'off', 'wide'),
    ('break', 'half', 'off', 'pedal', 'signal', sine),
    ('night', 'half', 'hats', 'offbeat', 'lift', sine),
    ('lift', 'four', 'hats', 'offbeat', 'wide'),
    ('rave', 'four', 'snare', 'octave', 'lift'),
    ('night', 'four', 'busy', 'gallop', 'arp'),
    ('night', 'off', 'roll', 'off', 'peak'),
)
PATTERN_E = section(  # 05 - Second drop, brighter upper-register lead
    ('lift', 'four', 'claps', 'octave', 'peak'),
    ('rave', 'four', 'busy', 'drive', 'rave'),
    ('night', 'four', 'claps', 'sync', 'hook'),
    ('lift', 'four', 'busy', 'gallop', 'lift'),
    ('break', 'four', 'claps', 'octave', 'peak'),
    ('rave', 'four', 'busy', 'drive', 'arp'),
    ('night', 'four', 'claps', 'octave', 'hook', sine),
    ('lift', 'skip', 'snare', 'sync', 'rave'),
)
PATTERN_F = section(  # 06 - Percussive interlude and contrasting lead
    ('rave', 'four', 'busy', 'drive', 'off'),
    ('break', 'four', 'snare', 'sync', 'stab'),
    ('night', 'four', 'claps', 'gallop', 'arp', sine),
    ('lift', 'four', 'busy', 'octave', 'rave'),
    ('break', 'half', 'hats', 'pedal', 'wide', sine),
    ('rave', 'four', 'claps', 'sync', 'lift'),
    ('night', 'four', 'busy', 'drive', 'peak'),
    ('night', 'off', 'roll', 'off', 'lift', sine),
)
PATTERN_G = section(  # 07 - Final peak, themes return in new combinations
    ('night', 'four', 'claps', 'octave', 'hook'),
    ('rave', 'four', 'busy', 'drive', 'peak'),
    ('lift', 'four', 'claps', 'gallop', 'rave'),
    ('break', 'four', 'busy', 'sync', 'lift'),
    ('night', 'four', 'claps', 'drive', 'arp'),
    ('lift', 'four', 'busy', 'octave', 'hook'),
    ('rave', 'four', 'claps', 'gallop', 'peak'),
    ('night', 'four', 'busy', 'sync', 'rave'),
)
PATTERN_H = section(  # 08 - DJ outro, gradually remove the melodic layers
    ('lift', 'four', 'claps', 'octave', 'hook'),
    ('night', 'four', 'busy', 'sync', 'stab'),
    ('rave', 'four', 'claps', 'gallop', 'signal'),
    ('night', 'four', 'claps', 'octave', 'end', sine),
    ('night', 'four', 'claps', 'offbeat', 'off'),
    ('night', 'four', 'hats', 'octave', 'off'),
    ('night', 'four', 'hats', 'offbeat', 'off'),
    ('night', 'four', 'hats', 'off', 'off'),
)

PATTERNS = [PATTERN_A, PATTERN_B, PATTERN_C, PATTERN_D,
            PATTERN_E, PATTERN_F, PATTERN_G, PATTERN_H]
SONG = [bar for pattern in PATTERNS for bar in pattern]
assert len(SONG) == 512

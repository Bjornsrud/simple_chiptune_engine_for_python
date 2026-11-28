# Sunshine Pixels - An original SCEP tune!

from chiptune import (
    Sequence, kick, hihat, clap, snare, bass, keys, sine, silence,
    C2, G2, A1, F2, E2,
    C5, D5, E5, F5, G5, A5, B5, C6,
)

TITLE = 'Sunshine Pixels'
BPM = 156

# A Sequence describes ONE channel in ONE bar (16 sixteenth-note steps).
# Four sequences played together make a bar, called a pattern by SCEP.
# Here we also introduce larger, tracker-style song sections: PATTERN_A,
# PATTERN_B, PATTERN_C and PATTERN_D, each containing exactly 64 bars.
# These are ordinary Python lists; no new engine feature is required.
#
# Song -> 4 sections -> 64 bars per section -> 4 channels per bar
#      -> up to 16 steps per channel. Total: 256 bars.

KICK = Sequence([kick(4)] * 4)
DRUMS = Sequence([silence(2), hihat(2), clap(2), hihat(2)] * 2)
BUSY_DRUMS = Sequence([hihat(1), hihat(1), hihat(2), snare(2), hihat(2)] * 2)


def bassline(root, octave=False):
    """A bouncy bassline, optionally alternating between two octaves."""
    high = root * 2 if octave else root
    return Sequence([bass(root, 2), silence(1), bass(high, 1),
                     silence(2), bass(root, 2)] * 2)


def melody(notes, instrument=keys):
    """Turn eight eighth notes into a complete 16-step channel."""
    return Sequence([instrument(note, 2) if note is not None else silence(2)
                     for note in notes])


# A bright C-major progression: C, G, Am, F. Each row is one bar.
ROOTS = [C2, G2, A1, F2]
THEME = [
    [C5, E5, G5, E5, G5, A5, G5, None],
    [D5, G5, B5, G5, A5, G5, D5, None],
    [E5, A5, C6, A5, G5, E5, G5, None],
    [F5, A5, G5, F5, E5, D5, C5, None],
]
ARPEGGIOS = [
    [C5, E5, G5, C6, G5, E5, G5, E5],
    [D5, G5, B5, G5, D5, G5, B5, G5],
    [E5, A5, C6, A5, E5, A5, G5, E5],
    [F5, A5, C6, A5, F5, A5, G5, F5],
]
# A contrasting progression still in C major: F, G, Em, Am.
BRIDGE_ROOTS = [F2, G2, E2, A1]
BRIDGE = [
    [A5, None, F5, E5, F5, G5, A5, None],
    [B5, A5, G5, None, D5, G5, A5, B5],
    [G5, E5, G5, B5, G5, E5, D5, None],
    [A5, G5, E5, C5, E5, G5, A5, None],
]
FINALE = [
    [G5, G5, E5, C5, E5, G5, C6, None],
    [B5, G5, D5, G5, B5, A5, G5, None],
    [C6, A5, E5, A5, G5, E5, C5, None],
    [A5, F5, G5, E5, F5, D5, C5, None],
]


def phrase(roots, notes, instrument=keys, drums=DRUMS, octave=False):
    """Build a four-bar phrase with four independent monophonic channels."""
    return [[KICK, drums, bassline(root, octave), melody(line, instrument)]
            for root, line in zip(roots, notes)]


# Channel 1 = kick; channel 2 = hats/clap/snare; channel 3 = bass;
# channel 4 = melodic keys or sine. Percussion shares a channel, so the
# total never exceeds four simultaneous voices.
main = phrase(ROOTS, THEME)
arp = phrase(ROOTS, ARPEGGIOS, keys, BUSY_DRUMS, True)
bridge = phrase(BRIDGE_ROOTS, BRIDGE, sine)
finale = phrase(ROOTS, FINALE, keys, BUSY_DRUMS, True)

# List multiplication repeats bars; addition joins them in playback order.
# Each pair below combines two four-bar phrases into an eight-bar phrase.
# Repeating that eight-bar phrase eight times gives 64 bars per section.
PATTERN_A = (main + main) * 8
PATTERN_B = (arp + main) * 8
PATTERN_C = (bridge + bridge) * 8
PATTERN_D = (finale + arp) * 8

PATTERNS = [PATTERN_A, PATTERN_B, PATTERN_C, PATTERN_D]
assert all(len(pattern) == 64 for pattern in PATTERNS)

# Flatten the four sections into the list of bars expected by render().
# Reorder or repeat entries in PATTERNS to arrange a different song.
SONG = [bar for pattern in PATTERNS for bar in pattern]
assert len(SONG) == 256

# Simple Chiptune Engine for Python (SCEP) 1.0 by Bjornsrud

import math
import random
import wave
import io
import tempfile
import os
import atexit
from array import array
from dataclasses import dataclass
from functools import lru_cache

__version__ = "1.0"
SAMPLE_RATE = 22050
STEPS = 16
# Equal temperament: A4 = 440 Hz. Export note names such as C2, Fs3, A4.
for octave in range(9):
    for semitone, name in enumerate(('C', 'Cs', 'D', 'Ds', 'E', 'F', 'Fs', 'G', 'Gs', 'A', 'As', 'B')):
        globals()[f'{name}{octave}'] = 440 * 2 ** (((octave + 1) * 12 + semitone - 69) / 12)

@dataclass(frozen=True)
class Note:
    instrument: str
    frequency: float
    length: int

    def __post_init__(self):
        if type(self.length) is not int or not 1 <= self.length <= STEPS:
            raise ValueError('Note length must be an integer from 1 to 16')
        if not math.isfinite(self.frequency) or self.frequency < 0:
            raise ValueError('Invalid frequency')


def sine(frequency, length=1): return Note('sine', frequency, length)
def bass(frequency, length=1): return Note('bass', frequency, length)
def keys(frequency, length=1): return Note('keys', frequency, length)
def clap(length=1): return Note('clap', 0, length)
def kick(length=1): return Note('kick', 0, length)
def snare(length=1): return Note('snare', 0, length)
def hihat(length=1): return Note('hihat', 0, length)
def silence(length):
    """Reserve 1–16 steps without producing sound."""
    return Note('silence', 0, length)

# Compatibility with earlier songs.
rest = silence

class Sequence(tuple):
    """An immutable channel pattern; unused steps are silent."""
    def __new__(cls, notes=()):
        notes = tuple(notes)
        if not all(isinstance(n, Note) for n in notes):
            raise TypeError('A sequence must contain Note objects')
        total = sum(n.length for n in notes)
        if total > STEPS:
            raise ValueError(f'Sequence has {total} steps; maximum is {STEPS}')
        return super().__new__(cls, notes)

    @property
    def steps(self): return sum(n.length for n in self)


@lru_cache(maxsize=256)
def _samples(instrument, frequency, count):
    """Generate a mono sound with short attack/release to avoid clicks."""
    rng = random.Random(42)
    result = []
    previous_noise = 0.0
    phase = 0.0
    for i in range(count):
        t = i / SAMPLE_RATE
        # A short fade at both ends avoids discontinuities between notes.
        envelope = min(1.0, i / 44, (count - 1 - i) / 110)
        if instrument == 'sine':
            value = .65 * math.sin(math.tau * frequency * t)
        elif instrument == 'bass':
            # A few odd harmonics give a square-like sound with less aliasing.
            value = .65 * sum(math.sin(math.tau * frequency * h * t) / h
                              for h in (1, 3, 5, 7) if frequency * h < SAMPLE_RATE / 2)
            value *= .65 + .35 * math.exp(-5 * t)
        elif instrument == 'keys':
            # Bright, plucked synth: upper harmonics decay faster than the fundamental.
            angle = math.tau * frequency * t
            value = sum(a * math.sin(h * angle) * math.exp(-d * t)
                        for h, a, d in ((1, .55, 3), (2, .22, 9), (3, .13, 14), (4, .08, 20))
                        if h * frequency < SAMPLE_RATE / 2)
        elif instrument == 'clap':
            # Three short noise bursts followed by a softer noise tail.
            noise = rng.uniform(-1, 1)
            bright = noise - .65 * previous_noise
            previous_noise = noise
            bursts = sum(math.exp(-150 * (t - delay))
                         for delay in (0, .012, .024) if t >= delay)
            tail = .35 * math.exp(-18 * (t - .024)) if t >= .024 else 0
            value = .45 * bright * (bursts + tail)
        elif instrument == 'kick':
            phase += math.tau * (45 + 110 * math.exp(-35 * t)) / SAMPLE_RATE
            value = math.sin(phase) * math.exp(-12 * t)
        elif instrument == 'snare':
            value = (.75 * rng.uniform(-1, 1) + .25 * math.sin(math.tau * 180 * t)) * math.exp(-20 * t)
        elif instrument == 'hihat':
            noise = rng.uniform(-1, 1)
            value = .45 * (noise - previous_noise) * math.exp(-55 * t)
            previous_noise = noise
        else:
            value = 0.0
        result.append(value * envelope)
    return tuple(result)


def render(song, bpm=120):
    """Return WAV bytes. Each pattern contains exactly four channel sequences."""
    if not math.isfinite(bpm) or bpm <= 0:
        raise ValueError('BPM must be positive and finite')
    patterns = [tuple(Sequence(channel) for channel in pattern) for pattern in song]
    if not patterns or any(len(p) != 4 for p in patterns):
        raise ValueError('Song must contain patterns with exactly four channels')
    samples_per_step = SAMPLE_RATE * 15 / bpm
    # Round absolute positions, not individual durations, to prevent drift.
    boundary = lambda step: round(step * samples_per_step)
    mix = array('f', [0]) * boundary(len(patterns) * STEPS)
    for bar, pattern in enumerate(patterns):
        for channel in pattern:
            step = bar * STEPS
            for note in channel:
                start = boundary(step)
                step += note.length
                count = boundary(step) - start
                if note.instrument == 'silence':
                    continue
                # Percussion decays naturally; duration still reserves grid steps.
                limit = {'kick': .35, 'snare': .25, 'hihat': .10, 'clap': .22}.get(note.instrument)
                if limit is not None:
                    count = min(count, round(limit * SAMPLE_RATE))
                for i, sample in enumerate(_samples(note.instrument, note.frequency, count)):
                    mix[start + i] += sample
    # Fixed headroom prevents clipping even with four simultaneous channels.
    pcm = array('h', (round(max(-1, min(1, v / 4)) * 32767) for v in mix))
    import sys
    if sys.byteorder != 'little':
        pcm.byteswap()
    buffer = io.BytesIO()
    with wave.open(buffer, 'wb') as wav:
        wav.setparams((1, 2, SAMPLE_RATE, 0, 'NONE', 'not compressed'))
        wav.writeframes(pcm.tobytes())
    return buffer.getvalue()

_playback_path = None

def stop():
    """Stop asynchronous Windows playback and remove the temporary WAV."""
    global _playback_path
    if _playback_path is not None:
        import winsound
        winsound.PlaySound(None, 0)
        os.unlink(_playback_path)
        _playback_path = None


def play(wav_data, loop=False, *, blocking=False):
    """Play a rendered WAV on Windows.

    By default playback is asynchronous, suitable for graphical demos.
    With blocking=True, return only after the entire WAV has played.
    Looping requires asynchronous playback.
    """
    if blocking and loop:
        raise ValueError('Blocking playback cannot loop')
    import winsound
    global _playback_path
    stop()
    if blocking:
        # Synchronous memory playback needs no temporary file or timer.
        winsound.PlaySound(wav_data, winsound.SND_MEMORY | winsound.SND_NODEFAULT)
        return
    # winsound cannot play memory WAV data asynchronously. Use a temporary file.
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as file:
        _playback_path = file.name
        file.write(wav_data)
    flags = winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT
    if loop:
        flags |= winsound.SND_LOOP
    try:
        winsound.PlaySound(_playback_path, flags)
    except Exception:
        stop()
        raise

atexit.register(stop)

class Playback:
    """Pausable Windows WAV playback, using MCI through ctypes.

    Use as a context manager so the device and temporary WAV are released.
    For simple asynchronous, looping demo music, use play() instead.
    """
    def __init__(self, wav_data):
        self.wav_data = wav_data
        self._path = None
        self._opened = False

    def __enter__(self):
        import ctypes
        import sys
        import uuid
        if sys.platform != 'win32':
            raise RuntimeError('Playback requires Windows')
        self._ctypes = ctypes
        self._winmm = ctypes.WinDLL('winmm')
        self._send = self._winmm.mciSendStringW
        self._send.argtypes = (ctypes.c_wchar_p, ctypes.c_wchar_p,
                               ctypes.c_uint, ctypes.c_void_p)
        self._send.restype = ctypes.c_uint
        self._error = self._winmm.mciGetErrorStringW
        self._error.argtypes = (ctypes.c_uint, ctypes.c_wchar_p, ctypes.c_uint)
        self._error.restype = ctypes.c_int
        self._alias = 'scep' + uuid.uuid4().hex
        try:
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as file:
                self._path = file.name
                file.write(self.wav_data)
            self._command(f'open "{self._path}" type waveaudio alias {self._alias}')
            self._opened = True
            return self
        except BaseException:
            self.close()
            raise

    def _command(self, command):
        result = self._ctypes.create_unicode_buffer(256)
        code = self._send(command, result, len(result), None)
        if code:
            message = self._ctypes.create_unicode_buffer(256)
            self._error(code, message, len(message))
            raise RuntimeError(f'Windows audio error {code}: {message.value}')
        return result.value

    def start(self):
        """Start (or restart) from the beginning, without blocking."""
        self._command(f'play {self._alias} from 0')

    def pause(self):
        self._command(f'pause {self._alias}')

    def resume(self):
        self._command(f'resume {self._alias}')

    def mode(self):
        return self._command(f'status {self._alias} mode').lower()

    def close(self):
        try:
            if self._opened:
                self._command(f'close {self._alias}')
        finally:
            self._opened = False
            if self._path is not None:
                try:
                    os.unlink(self._path)
                except FileNotFoundError:
                    pass
                finally:
                    self._path = None

    def __exit__(self, exc_type, exc, tb):
        self.close()

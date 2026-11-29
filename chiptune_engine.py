# Simple Chiptune Engine for Python (SCEP) 1.2 by Bjornsrud

import math
import random
import wave
import io
import tempfile
import os
import atexit
import sys
import time
from contextlib import contextmanager
from array import array
from dataclasses import dataclass
from functools import lru_cache

__version__ = "1.2"
SAMPLE_RATE = 22050
STEPS = 16
# Equal temperament: A4 = 440 Hz. Explicit names also help static analysers.
def _octave(octave):
    return tuple(440 * 2 ** (((octave + 1) * 12 + semitone - 69) / 12)
                 for semitone in range(12))

C0, Cs0, D0, Ds0, E0, F0, Fs0, G0, Gs0, A0, As0, B0 = _octave(0)
C1, Cs1, D1, Ds1, E1, F1, Fs1, G1, Gs1, A1, As1, B1 = _octave(1)
C2, Cs2, D2, Ds2, E2, F2, Fs2, G2, Gs2, A2, As2, B2 = _octave(2)
C3, Cs3, D3, Ds3, E3, F3, Fs3, G3, Gs3, A3, As3, B3 = _octave(3)
C4, Cs4, D4, Ds4, E4, F4, Fs4, G4, Gs4, A4, As4, B4 = _octave(4)
C5, Cs5, D5, Ds5, E5, F5, Fs5, G5, Gs5, A5, As5, B5 = _octave(5)
C6, Cs6, D6, Ds6, E6, F6, Fs6, G6, Gs6, A6, As6, B6 = _octave(6)
C7, Cs7, D7, Ds7, E7, F7, Fs7, G7, Gs7, A7, As7, B7 = _octave(7)
C8, Cs8, D8, Ds8, E8, F8, Fs8, G8, Gs8, A8, As8, B8 = _octave(8)


@dataclass(frozen=True)
class Note:
    instrument: str
    frequency: float
    length: int
    smooth: bool = False

    def __post_init__(self):
        if type(self.length) is not int or not 1 <= self.length <= STEPS:
            raise ValueError('Note length must be an integer from 1 to 16')
        if not math.isfinite(self.frequency) or self.frequency < 0:
            raise ValueError('Invalid frequency')


def sine(frequency, length=1): return Note('sine', frequency, length)
def bass(frequency, length=1): return Note('bass', frequency, length)
def keys(frequency, length=1): return Note('keys', frequency, length)
def saw(frequency, length=1, *, smooth=False): return Note('saw', frequency, length, smooth)
def organ(frequency, length=1): return Note('organ', frequency, length)
def pulse(frequency, length=1, *, smooth=False): return Note('pulse', frequency, length, smooth)
def bell(frequency, length=1): return Note('bell', frequency, length)
def cymbals(length=1): return Note('cymbals', 0, length)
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
def _samples(instrument, frequency, count, release=0, smooth=False):
    """Generate a mono sound with short attack/release to avoid clicks."""
    rng = random.Random(42)
    result = []
    previous_noise = 0.0
    phase = 0.0
    # Precompute partials for the new pitched instruments. Exclude frequencies
    # above Nyquist rather than generating a discontinuous digital sawtooth.
    if instrument == 'saw':
        partials = [(math.tau * frequency * h, .55 * (-1) ** (h + 1) / h)
                    for h in range(1, 13) if h * frequency < SAMPLE_RATE / 2]
    elif instrument == 'organ':
        partials = [(math.tau * frequency * h, a)
                    for h, a in ((1, .42), (2, .25), (3, .12), (4, .10), (6, .05))
                    if h * frequency < SAMPLE_RATE / 2]
    elif instrument == 'pulse':
        # A rounded SID-style pulse with gently moving pulse width.
        # Preserve the fundamental while softening the upper harmonics.
        cutoff = 1800
        partials = [(math.tau * frequency * h,
                     .55 / h * (1 + (frequency / cutoff) ** 2)
                     / (1 + (h * frequency / cutoff) ** 2), math.pi * h)
                    for h in range(1, 13) if 0 < h * frequency < SAMPLE_RATE / 2]
    elif instrument == 'bell':
        # Inharmonic overtones with progressively shorter decay times.
        partials = [(math.tau * frequency * h, a, d)
                    for h, a, d in ((1, .48, 2.5), (2.01, .21, 7), (2.76, .16, 9),
                                    (4.07, .10, 14), (5.43, .05, 20))
                    if h * frequency < SAMPLE_RATE / 2]
    # A handful of inharmonic partials give the cymbal a metallic shimmer.
    metal = tuple(math.tau * f for f in (2137, 3079, 4177, 5639, 7013, 8599))
    for i in range(count + release):
        t = i / SAMPLE_RATE
        # Gentle vibrato fades in on longer lead notes.
        pitch_time = t
        if smooth:
            depth = .0035 * min(1.0, max(0.0, (t - .08) / .14))
            pitch_time += depth * math.sin(math.tau * 5 * t) / (math.tau * 5)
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
        elif instrument == 'saw':
            # Band-limited additive saw wave, with a mildly decaying envelope.
            value = sum(a * math.sin(w * pitch_time) for w, a in partials)
            value *= (.80 + .20 * math.exp(-6 * t) if smooth
                      else .65 + .35 * math.exp(-6 * t))
        elif instrument == 'organ':
            # Sustained drawbar-like keys, with an octave and gentle tremolo.
            # Unlike keys(), the harmonics do not rapidly decay after the attack.
            value = sum(a * math.sin(w * t) for w, a in partials)
            value *= .88 + .12 * math.sin(math.tau * 5 * t)
        elif instrument == 'pulse':
            # Subtle pulse-width modulation gives sustained notes movement.
            width = .30 + .055 * math.sin(math.tau * 3.2 * t)
            value = sum(a * math.sin(p * width) * math.cos(w * pitch_time)
                        for w, a, p in partials) / math.sin(math.pi * width)
            value *= .88 + .12 * math.exp(-5 * t)
            if release:
                # Continue the oscillator through a short exponential release.
                fade = max(0, i - count) / max(1, release - 1)
                envelope = min(1.0, i / (SAMPLE_RATE * .010))
                envelope *= (math.exp(-4 * fade) - math.exp(-4)) / (1 - math.exp(-4))
            else:
                envelope = min(1.0, i / (SAMPLE_RATE * .010),
                               (count - 1 - i) / (SAMPLE_RATE * .018))
        elif instrument == 'bell':
            # The upper partials fade first, leaving a pitched ringing tail.
            value = sum(a * math.sin(w * t) * math.exp(-d * t)
                        for w, a, d in partials)
        elif instrument == 'cymbals':
            # High-pass-like noise plus inharmonic tones, with a long decay.
            noise = rng.uniform(-1, 1)
            bright = noise - .85 * previous_noise
            previous_noise = noise
            shimmer = sum(math.sin(w * t) for w in metal) / len(metal)
            value = (.36 * bright + .22 * shimmer) * math.exp(-3.6 * t)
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
        if smooth:
            # Soft attack and rounded release without changing the step grid.
            attack = min(1.0, i / (SAMPLE_RATE * .022))
            if release:
                tail = max(0, i - count + 1) / release
            else:
                tail = 1 - min(1.0, (count - 1 - i) / (SAMPLE_RATE * .030))
            envelope = attack * (.5 + .5 * math.cos(math.pi * tail))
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
    total_samples = boundary(len(patterns) * STEPS)
    channels = []
    limits = {'kick': .35, 'snare': .25, 'hihat': .10, 'clap': .22,
              'cymbals': 1.4}
    # Schedule each channel across bar boundaries so releases can ring
    # through rests and briefly overlap the next note's attack.
    for channel in range(4):
        events = []
        for bar, pattern in enumerate(patterns):
            step = bar * STEPS
            for note in pattern[channel]:
                start = boundary(step)
                step += note.length
                if note.instrument != 'silence':
                    events.append((start, boundary(step), note))
        scheduled = []
        for index, (start, end, note) in enumerate(events):
            count = end - start
            if count <= 0:
                continue
            # Percussion decays naturally; duration still reserves grid steps.
            limit = limits.get(note.instrument)
            if limit is not None:
                count = min(count, round(limit * SAMPLE_RATE))
            release = 0
            smooth = note.smooth and note.instrument in ('pulse', 'saw')
            if note.instrument == 'pulse' or smooth:
                release = min(round((.160 if smooth else .100) * SAMPLE_RATE), total_samples - end)
                if index + 1 < len(events):
                    next_start, next_end, next_note = events[index + 1]
                    # Longer overlap only between smooth lead notes.
                    overlap_ms = .045 if smooth and next_note.smooth else .020
                    overlap = min(round(overlap_ms * SAMPLE_RATE), (next_end - next_start) // 2)
                    release = min(release, max(0, next_start + overlap - end))
            scheduled.append((start, start + count + release,
                              (note.instrument, note.frequency, count, release, smooth)))
        channels.append(scheduled)

    # Mix short blocks instead of allocating a floating-point buffer for the
    # whole song. Keep channel and event order for identical sample rounding.
    buffer = io.BytesIO()
    cursors = [0] * 4
    block_size = SAMPLE_RATE * 8
    with wave.open(buffer, 'wb') as wav:
        wav.setparams((1, 2, SAMPLE_RATE, total_samples, 'NONE', 'not compressed'))
        for first in range(0, total_samples, block_size):
            last = min(first + block_size, total_samples)
            mix = array('f', [0]) * (last - first)
            for channel, events in enumerate(channels):
                index = cursors[channel]
                while index < len(events) and events[index][1] <= first:
                    index += 1
                cursors[channel] = index
                while index < len(events):
                    start, end, args = events[index]
                    if start >= last:
                        break
                    if end > first:
                        samples = _samples(*args)
                        for i in range(max(first, start), min(last, end)):
                            mix[i - first] += samples[i - start]
                    index += 1
            # Fixed headroom and clipping protection, as in earlier versions.
            pcm = array('h', (32767 if v >= 4 else -32767 if v <= -4
                              else round(v * (32767 / 4)) for v in mix))
            if sys.byteorder != 'little':
                pcm.byteswap()
            wav.writeframesraw(pcm.tobytes())
    return buffer.getvalue()

_playback_path = None
_mac_playback = None


def stop():
    """Stop asynchronous playback and release its resources."""
    global _playback_path, _mac_playback
    if _mac_playback is not None:
        device, _mac_playback = _mac_playback, None
        device.close()
    if _playback_path is not None:
        import winsound
        winsound.PlaySound(None, 0)
        os.unlink(_playback_path)
        _playback_path = None


def play(wav_data, loop=False, *, blocking=False):
    """Play a rendered WAV on Windows or macOS.

    By default playback is asynchronous, suitable for graphical demos.
    With blocking=True, return only after the entire WAV has played.
    Looping requires asynchronous playback.
    """
    if blocking and loop:
        raise ValueError('Blocking playback cannot loop')
    global _playback_path, _mac_playback
    if sys.platform not in ('win32', 'darwin'):
        raise RuntimeError('Playback requires Windows or macOS. Export WAV on other platforms.')
    stop()
    if sys.platform == 'darwin':
        device = _MacPlayback(wav_data, loop=loop)
        try:
            device.__enter__()
            device.start()
            if blocking:
                while device.mode() == 'playing':
                    time.sleep(.02)
            else:
                _mac_playback = device
        finally:
            if _mac_playback is not device:
                device.close()
        return
    import winsound
    if blocking:
        # Synchronous memory playback needs no temporary file or timer.
        winsound.PlaySound(wav_data, winsound.SND_MEMORY | winsound.SND_NODEFAULT)
        return
    # winsound cannot play memory WAV data asynchronously. Use a temporary file.
    try:
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as file:
            _playback_path = file.name
            file.write(wav_data)
        flags = winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT
        if loop:
            flags |= winsound.SND_LOOP
        winsound.PlaySound(_playback_path, flags)
    except BaseException:
        stop()
        raise

atexit.register(stop)

class Playback:
    """Pausable WAV playback on Windows and macOS.

    Use as a context manager to release the audio device. For simple
    asynchronous, looping demo music, use play() instead.
    """
    def __init__(self, wav_data):
        self.wav_data = wav_data
        self._device = None

    def __enter__(self):
        if self._device is not None:
            raise RuntimeError('Playback is already open')
        if sys.platform == 'win32':
            device = _WindowsPlayback(self.wav_data)
        elif sys.platform == 'darwin':
            device = _MacPlayback(self.wav_data)
        else:
            raise RuntimeError('Playback requires Windows or macOS. Export WAV on other platforms.')
        device.__enter__()
        self._device = device
        return self

    def _active(self):
        if self._device is None:
            raise RuntimeError('Playback is not open')
        return self._device

    def start(self):
        """Start (or restart) from the beginning, without blocking."""
        self._active().start()

    def pause(self): self._active().pause()
    def resume(self): self._active().resume()
    def mode(self): return self._active().mode()

    def close(self):
        if self._device is not None:
            device, self._device = self._device, None
            device.close()

    def __exit__(self, exc_type, exc, tb):
        self.close()


class _WindowsPlayback:
    """Pausable Windows WAV playback using MCI through ctypes."""
    def __init__(self, wav_data):
        self.wav_data = wav_data
        self._path = None
        self._opened = False

    def __enter__(self):
        import ctypes
        import uuid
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


class _MacPlayback:
    """Native AVAudioPlayer playback using the Objective-C runtime via ctypes."""
    def __init__(self, wav_data, loop=False):
        self.wav_data = wav_data
        self.loop = loop
        self._player = None
        self._paused = False

    def __enter__(self):
        import ctypes
        self._ctypes = ctypes
        # Load the system frameworks, not a third-party Python bridge.
        self._foundation = ctypes.CDLL('/System/Library/Frameworks/Foundation.framework/Foundation')
        self._avfoundation = ctypes.CDLL('/System/Library/Frameworks/AVFoundation.framework/AVFoundation')
        self._objc = ctypes.CDLL('/usr/lib/libobjc.A.dylib')
        self._objc.objc_getClass.argtypes = (ctypes.c_char_p,)
        self._objc.objc_getClass.restype = ctypes.c_void_p
        self._objc.sel_registerName.argtypes = (ctypes.c_char_p,)
        self._objc.sel_registerName.restype = ctypes.c_void_p
        self._msg_address = ctypes.cast(self._objc.objc_msgSend, ctypes.c_void_p).value
        ptr = ctypes.c_void_p
        with self._pool():
            data = self._send(self._class('NSData'), 'alloc', ptr)
            # NSData copies the WAV bytes; no temporary WAV file is needed.
            data = self._send(data, 'initWithBytes:length:', ptr,
                              (ctypes.c_char_p, ctypes.c_size_t),
                              self.wav_data, len(self.wav_data))
            if not data:
                raise RuntimeError('Could not allocate macOS audio data')
            try:
                player = self._send(self._class('AVAudioPlayer'), 'alloc', ptr)
                error = ptr()
                self._player = self._send(player, 'initWithData:error:', ptr,
                                          (ptr, ctypes.POINTER(ptr)), data, ctypes.byref(error))
                if not self._player:
                    raise RuntimeError('macOS could not open the rendered WAV')
                self._send(self._player, 'setNumberOfLoops:', None,
                           (ctypes.c_long,), -1 if self.loop else 0)
                if not self._send(self._player, 'prepareToPlay', ctypes.c_bool):
                    raise RuntimeError('macOS could not prepare audio playback')
            except BaseException:
                self.close()
                raise
            finally:
                self._send(data, 'release')
        return self

    def _class(self, name):
        cls = self._objc.objc_getClass(name.encode('ascii'))
        if not cls:
            raise RuntimeError(f'macOS audio class unavailable: {name}')
        return cls

    def _send(self, receiver, selector, result=None, types=(), *args):
        # Use the exact signature for each Objective-C message. In particular,
        # fixed argument types are necessary on Apple Silicon (ARM64).
        c = self._ctypes
        send = c.CFUNCTYPE(result, c.c_void_p, c.c_void_p, *types)(self._msg_address)
        return send(receiver, self._objc.sel_registerName(selector.encode('ascii')), *args)

    @contextmanager
    def _pool(self):
        # Python's console player does not provide a Cocoa autorelease pool.
        ptr = self._ctypes.c_void_p
        pool = self._send(self._class('NSAutoreleasePool'), 'alloc', ptr)
        pool = self._send(pool, 'init', ptr)
        try:
            yield
        finally:
            self._send(pool, 'drain')

    def start(self):
        with self._pool():
            self._send(self._player, 'stop')
            self._send(self._player, 'setCurrentTime:', None, (self._ctypes.c_double,), 0.0)
            self._play()

    def _play(self):
        if not self._send(self._player, 'play', self._ctypes.c_bool):
            raise RuntimeError('macOS could not start audio playback')
        self._paused = False

    def pause(self):
        with self._pool():
            if self._send(self._player, 'isPlaying', self._ctypes.c_bool):
                self._send(self._player, 'pause')
                self._paused = True

    def resume(self):
        with self._pool():
            if self._paused:
                self._play()

    def mode(self):
        with self._pool():
            if self._send(self._player, 'isPlaying', self._ctypes.c_bool):
                return 'playing'
        return 'paused' if self._paused else 'stopped'

    def close(self):
        if self._player is not None:
            player, self._player = self._player, None
            self._paused = False
            with self._pool():
                try:
                    self._send(player, 'stop')
                finally:
                    self._send(player, 'release')

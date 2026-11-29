# SCEP 1.2 command-line player

import argparse
from contextlib import contextmanager
import io
from pathlib import Path
import runpy
import sys
import time
import wave

import chiptune_engine as ct


@contextmanager
def console_keys():
    """Provide a non-blocking key reader and restore the terminal on exit."""
    if sys.platform == 'win32':
        import msvcrt

        def read_key():
            if msvcrt.kbhit():
                key = msvcrt.getwch()
                if key in ('\x00', '\xe0'):
                    msvcrt.getwch()  # Ignore extended keys.
                    return None
                return key.lower()
        yield read_key
    else:
        import os
        import select
        import termios
        import tty
        fd = sys.stdin.fileno()
        settings = termios.tcgetattr(fd)

        def read_key():
            if select.select([fd], [], [], 0)[0]:
                key = os.read(fd, 1)
                if key == b'\x1b' and select.select([fd], [], [], .01)[0]:
                    os.read(fd, 32)  # Ignore terminal escape sequences (arrow keys).
                    return None
                return key.decode('ascii', errors='ignore').lower()
        try:
            tty.setcbreak(fd)
            yield read_key
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, settings)


def play_interactive(audio, loop):
    """Poll console keys and the playback device without busy-waiting."""
    print('Space/P: pause/resume | S/Q/Esc: stop and exit', flush=True)
    if loop:
        print('Looping enabled.', flush=True)
    with console_keys() as read_key, ct.Playback(audio) as device:
        device.start()
        while True:
            key = read_key()
            if key in ('s', 'q', '\x1b', '\x03'):
                print('Stopped.')
                return
            if key in (' ', 'p'):
                mode = device.mode()
                if mode == 'playing':
                    device.pause()
                    print('Paused.', flush=True)
                elif mode == 'paused':
                    device.resume()
                    print('Resumed.', flush=True)
            if device.mode() == 'stopped':
                if not loop:
                    print('Finished.')
                    return
                device.start()
            time.sleep(0.02)


def main(argv=None):
    parser = argparse.ArgumentParser(description=f'SCEP Player {ct.__version__}')
    parser.add_argument('song', nargs='?', type=Path,
                        default=Path(__file__).parent / 'songs' / 'neon_circuit_song.py',
                        help='Python song file defining BPM and SONG (default: songs/neon_circuit_song.py)')
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--loop', action='store_true', help='Repeat until stopped')
    modes.add_argument('--wav', type=Path, metavar='OUTPUT', help='Export WAV instead of playing')
    args = parser.parse_args(argv)
    print(f'SCEP Player {ct.__version__}', flush=True)
    try:
        if not args.song.is_file() or args.song.suffix.lower() != '.py':
            raise ValueError(f'Expected an existing .py song file: {args.song}')
        data = runpy.run_path(str(args.song.resolve()), run_name='__scep_song__')
        if 'BPM' not in data or 'SONG' not in data:
            raise ValueError('Song file must define BPM and SONG')
        bpm, song = data['BPM'], list(data['SONG'])
        print(f"{data.get('TITLE', args.song.stem)} | {bpm} BPM | {len(song)} bars", flush=True)
        print('Loading...', end='', flush=True)
        try:
            audio = ct.render(song, bpm)
            with wave.open(io.BytesIO(audio), 'rb') as wav:
                seconds = wav.getnframes() / wav.getframerate()
        except BaseException:
            print()  # Keep error messages on a new line.
            raise
        print('....Done!', flush=True)
        print(f'Duration: {seconds:.2f} seconds', flush=True)
        if args.wav:
            if args.wav.resolve() == args.song.resolve():
                raise ValueError('WAV output must not overwrite the song file')
            args.wav.write_bytes(audio)
            print(f'Saved {args.wav}')
        elif sys.platform not in ('win32', 'darwin'):
            raise RuntimeError('Playback requires Windows or macOS. Use --wav on other platforms.')
        elif not sys.stdin.isatty():
            raise RuntimeError('Interactive playback requires a terminal')
        else:
            play_interactive(audio, args.loop)
        return 0
    except KeyboardInterrupt:
        print('\nStopped.')
        return 0
    except Exception as exc:
        print(f'Error: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())

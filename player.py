# SCEP command-line player V.1.0

import argparse
import io
from pathlib import Path
import runpy
import sys
import time
import wave

import chiptune as ct
from songs.dance_tunnel_song import BPM, SONG


def play_interactive(audio, loop):
    """Poll console keys and the Windows playback device without busy-waiting."""
    import msvcrt
    print('Space/P: pause/resume | Q/Esc: stop and exit', flush=True)
    if loop:
        print('Looping enabled.', flush=True)
    with ct.Playback(audio) as device:
        device.start()
        while True:
            if msvcrt.kbhit():
                key = msvcrt.getwch().lower()
                if key in ('\x00', '\xe0'):
                    msvcrt.getwch()
                elif key in ('s', 'q', '\x1b', '\x03'):
                    print('Stopped.')
                    return
                elif key in (' ', 'p'):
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
    parser = argparse.ArgumentParser(description='SCEP Player 1.0')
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
        elif sys.platform != 'win32':
            raise RuntimeError('Playback requires Windows. Use --wav to export on other platforms.')
        elif not sys.stdin.isatty():
            raise RuntimeError('Interactive playback requires a Windows console')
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

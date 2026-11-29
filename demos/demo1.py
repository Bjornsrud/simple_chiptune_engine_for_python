# SCEP Demo 1
import math
import time
import tkinter as tk
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import chiptune_engine as ct
from songs.low_light_song import BPM, SONG

W, H = 800, 600
FPS = 30
SCALE = 4                       # Render at 200 x 150, enlarge in Tk.
PALETTE_BARS = 8                 # Time between palette changes, in bars.
MORPH_BARS = 4                   # Time between wave configurations, in bars.

# The wave amplitudes change over time, rather than repeating a single plasma.
# Each tuple weights the horizontal, vertical, diagonal and two radial waves.
WAVE_MODES = (
    (1.0, 0.8, 0.15, 1.0, 0.15),
    (0.2, 0.35, 0.8, 0.9, 1.0),
    (0.95, 0.95, 1.0, 0.2, 0.2),
    (0.25, 0.15, 0.4, 1.0, 1.0),
)
# Cyclic colour gradients: classic rainbow, copper, ice and neon.
# The last colour wraps smoothly back to the first.
COLOUR_RAMPS = (
    ((255, 25, 60), (255, 235, 50), (35, 255, 100),
     (20, 190, 255), (70, 40, 255), (255, 35, 190)),
    ((12, 0, 18), (125, 16, 25), (255, 105, 12), (255, 244, 160)),
    ((4, 6, 35), (20, 45, 170), (25, 200, 255), (225, 255, 255)),
    ((8, 0, 24), (190, 15, 255), (255, 40, 130), (40, 255, 210)),
)


def interpolate(a, b, fraction):
    return a + (b - a) * fraction


def smoothstep(x):
    # Zero slope at each end means the effect does not jerk at transitions.
    return x * x * (3 - 2 * x)


def cycle_position(position, count):
    index = int(position) % count
    return index, (index + 1) % count, smoothstep(position % 1)


def make_palette(ramp):
    colours = []
    for i in range(256):
        position = i * len(ramp) / 256
        index = int(position)
        a, b = ramp[index], ramp[(index + 1) % len(ramp)]
        colours.append(tuple(round(interpolate(x, y, position % 1))
                             for x, y in zip(a, b)))
    return colours


class Plasma:
    """Generate a small RGB framebuffer using cached spatial wave phases."""
    def __init__(self):
        self.width, self.height = W // SCALE, H // SCALE
        # Store angles as indices into a power-of-two sine table. A phase
        # shift can then animate each radial wave without per-pixel trig.
        self.phase_count = 2048
        self.mask = self.phase_count - 1
        factor = self.phase_count / math.tau
        self.radial_rows = [
            tuple((int(math.hypot(x - self.width * .32, y - self.height * .43)
                       * .095 * factor) & self.mask,
                   int(math.hypot(x - self.width * .74, y - self.height * .66)
                       * .12 * factor) & self.mask)
                  for x in range(self.width))
            for y in range(self.height)
        ]
        self.palettes = [make_palette(ramp) for ramp in COLOUR_RAMPS]
        self.header = f'P6\n{self.width} {self.height}\n255\n'.encode()

    def frame(self, t):
        # Slowly crossfade between wave modes and between colour palettes.
        bar = t * BPM / 240
        a, b, mix = cycle_position(bar / MORPH_BARS, len(WAVE_MODES))
        wx, wy, wd, wr1, wr2 = (interpolate(x, y, mix)
                               for x, y in zip(WAVE_MODES[a], WAVE_MODES[b]))
        a, b, mix = cycle_position(bar / PALETTE_BARS, len(self.palettes))
        # Rotate the palette independently of the changing wave geometry.
        shift = int(t * 18) & 255
        palette = [bytes(round(interpolate(x, y, mix)) for x, y in zip(c1, c2))
                   for c1, c2 in zip(self.palettes[a], self.palettes[b])]
        palette = palette[shift:] + palette[:shift]

        sin = math.sin
        # Horizontal, vertical and diagonal phases are shared by many pixels.
        sx = [wx * sin(x * (.07 + .018 * sin(t * .23)) + t * 1.2)
              for x in range(self.width)]
        sy = [wy * sin(y * (.09 + .025 * sin(t * .17)) - t * .95)
              for y in range(self.height)]
        diagonal = [wd * sin(i * .065 + t * .8)
                    for i in range(self.width + self.height - 1)]
        step = math.tau / self.phase_count
        r1 = [wr1 * sin(i * step - t * 1.65) for i in range(self.phase_count)]
        r2 = [wr2 * sin(i * step + t * 1.35) for i in range(self.phase_count)]
        # Normalise by the sum of amplitudes so changing modes does not
        # abruptly alter the contrast. Only additions, lookups and one
        # multiplication are needed per pixel; no new Tk objects are made.
        gain = 127.0 / (wx + wy + wd + wr1 + wr2)
        pixels = b''.join(
            palette[int(128 + gain * (sx[x] + sy[y] + diagonal[x + y]
                                       + r1[p] + r2[q])) & 255]
            for y, row in enumerate(self.radial_rows)
            for x, (p, q) in enumerate(row)
        )
        return self.header + pixels


def main():
    # Render the song once, before starting the graphics or the clock.
    audio = ct.render(SONG, BPM)
    plasma = Plasma()
    root = tk.Tk()
    root.title(f'SCEP {ct.__version__} Demo 1 - Playing "Low Light"')
    root.resizable(False, False)
    x = max(0, (root.winfo_screenwidth() - W) // 2)
    y = max(0, (root.winfo_screenheight() - H) // 2)
    root.geometry(f'{W}x{H}+{x}+{y}')
    # Use the existing SCEP icon, if present (including ASCII PPM logos).
    logo = ROOT / 'scep_logo.ppm'
    if logo.is_file():
        try:
            raw = logo.read_bytes()
            if raw.startswith(b'P3'):
                _, width, height, maximum, *pixels = raw.split()
                if maximum == b'255':
                    raw = b'P6\n' + width + b' ' + height + b'\n255\n' + bytes(map(int, pixels))
            icon = tk.PhotoImage(data=raw, format='PPM')
            root.iconphoto(True, icon)
        except (OSError, ValueError, tk.TclError):
            pass

    # Keep both images alive and reuse them for every frame. Tk performs
    # nearest-neighbour enlargement in native code, not in Python.
    image = tk.PhotoImage(width=plasma.width, height=plasma.height)
    display = tk.PhotoImage(width=W, height=H)
    tk.Label(root, image=display, borderwidth=0, highlightthickness=0,
             padx=0, pady=0, bg='black').pack()


    frame_job = None

    def animate():
        nonlocal frame_job
        now = time.perf_counter()
        t = now - start
        image.configure(data=plasma.frame(t), format='PPM')
        display.tk.call(str(display), 'copy', str(image), '-zoom', SCALE, SCALE)
        # Subtract drawing time from the frame budget; never busy-wait.
        remaining = 1 / FPS - (time.perf_counter() - now)
        frame_job = root.after(max(1, round(remaining * 1000)), animate)

    def close():
        if frame_job is not None:
            root.after_cancel(frame_job)
        root.destroy()

    root.bind('<Escape>', lambda _: close())
    root.protocol('WM_DELETE_WINDOW', close)
    try:
        root.update_idletasks()
        ct.play(audio, loop=True)
        start = time.perf_counter()
        animate()
        root.mainloop()
    finally:
        ct.stop()


if __name__ == '__main__':
    main()

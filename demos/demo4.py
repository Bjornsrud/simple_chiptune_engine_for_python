# SCEP Demo 4
import math
import random
import time
import tkinter as tk
import tkinter.font as tkfont
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import chiptune_engine as ct
from songs.moon_bytes_song import BPM, SONG

W, H = 800, 600
CX, CY = W / 2, H / 2
FPS = 30
NUM_STARS = 220
STAR_DEPTH = 600
STAR_SPEED = 300
STAR_FOCAL = 250
MESSAGE = (
    '        *** SCEP DEMO 4 * SIMPLE CHIPTUNE ENGINE FOR PYTHON * '
    '   QUICK! LOOK OUTSIDE! IS IT 1985??? ***     '
)
FONT_SIZE = 32
SCROLL_SPEED = 120
AMPLITUDE = 42
FREQUENCY = 0.0135
GLOW_PERIOD = 60 / BPM


def main():
    # Render the song once before starting the animation clock.
    audio = ct.render(SONG, BPM)
    root = tk.Tk()
    root.title(f'SCEP {ct.__version__} Demo 4 - Playing "Moon Bytes"')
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
    canvas = tk.Canvas(root, width=W, height=H, bg='black', highlightthickness=0)
    canvas.pack()

    GREYS = [f'#{v:02x}{v:02x}{v:02x}' for v in range(0, 256, 17)]
    GLOW = ['#%02x%02x%02x' % (int(100 + 155 * i / 63),
                               int(65 + 190 * i / 63),
                               int(5 + 155 * i / 63)) for i in range(64)]

    def new_star(z):
        return random.uniform(-W, W), random.uniform(-H, H), z

    stars = [[*new_star(random.uniform(1, STAR_DEPTH)),
              canvas.create_oval(-10, -10, -10, -10, outline='', tags='stars'), -1]
             for _ in range(NUM_STARS)]
    font = tkfont.Font(family='Courier', size=FONT_SIZE, weight='bold')
    char_width = max(1, font.measure('M'))
    letters = [canvas.create_text(0, 0, font=font, tags='scroller')
               for _ in range(W // char_width + 3)]
    last_first = None
    last_glow = None
    coords = canvas.coords
    configure = canvas.itemconfigure
    sin, cos = math.sin, math.cos


    def update_stars(dt):
        travel = STAR_SPEED * dt
        for star in stars:
            x, y, z, sprite, old_colour = star
            z -= travel
            if z <= 1:
                x, y, z = new_star(STAR_DEPTH)
            scale = STAR_FOCAL / z
            px, py = CX + x * scale, CY + y * scale
            if not (0 <= px < W and 0 <= py < H):
                star[:3] = new_star(STAR_DEPTH)
                coords(sprite, -10, -10, -10, -10)
                continue
            star[:3] = x, y, z
            size = max(1, min(4, scale * 1.5))
            coords(sprite, px-size, py-size, px+size, py+size)
            colour = max(2, min(15, int(15 * (1 - z / STAR_DEPTH))))
            if colour != old_colour:
                configure(sprite, fill=GREYS[colour])
                star[4] = colour


    def update_scroller(t):
        nonlocal last_first, last_glow
        offset = t * SCROLL_SPEED
        first = int(offset // char_width)
        fraction = offset % char_width
        glow = int(31.5 + 31.5 * cos(t * math.tau / GLOW_PERIOD))
        if glow != last_glow:
            configure('scroller', fill=GLOW[glow])
            last_glow = glow
        for i, sprite in enumerate(letters):
            x = i * char_width - fraction
            y = CY + sin(x * FREQUENCY + t * 2.5) * AMPLITUDE
            coords(sprite, x, y)
            if first != last_first:
                configure(sprite, text=MESSAGE[(first + i) % len(MESSAGE)])
        last_first = first

    start = last_time = 0.0
    interval = 1 / FPS

    frame_job = None

    def animate():
        nonlocal frame_job
        nonlocal last_time
        now = time.perf_counter()
        t = now - start
        dt = min(now - last_time, 0.1)
        last_time = now
        update_stars(dt)
        update_scroller(t)
        remaining = interval - (time.perf_counter() - now)
        frame_job = root.after(max(1, round(remaining * 1000)), animate)


    def begin():
        nonlocal start, last_time
        ct.play(audio, loop=True)
        start = last_time = time.perf_counter()
        animate()

    def close():
        if frame_job is not None:
            root.after_cancel(frame_job)
        root.destroy()

    root.bind('<Escape>', lambda _: close())
    root.protocol('WM_DELETE_WINDOW', close)
    try:
        root.update_idletasks()
        begin()
        root.mainloop()
    finally:
        ct.stop()


if __name__ == '__main__':
    main()

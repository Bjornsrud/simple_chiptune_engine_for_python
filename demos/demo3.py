# SCEP Demo 3
import math
import time
import tkinter as tk
import tkinter.font as tkfont
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import chiptune_engine as ct
from songs.dance_tunnel_song import BPM, SONG

W, H = 800, 600
CX, CY = W / 2, 260
FPS = 30
NUM_RINGS, DOTS_PER_RING = 28, 24
RING_SPACING = 40
DEPTH = NUM_RINGS * RING_SPACING
TUNNEL_RADIUS, FOCAL_LENGTH = 140, 300
TUNNEL_SPEED, ROTATION_SPEED = 220, .8
TWIST, BEND = .008, 65
SCROLL_SPEED = 145
MESSAGE = (
    '        *** SCEP DEMO 3 *** SIMPLE CHIPTUNE ENGINE FOR PYTHON *** '
    ' WHAT DOES THIS SONG REMIND YOU OF? *** '
)


def main():
    # Render the song once before starting the animation clock.
    audio = ct.render(SONG, BPM)
    root = tk.Tk()
    root.title(f'SCEP {ct.__version__} Demo 3 - Playing "Dance Tunnel"')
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
    coords, configure = canvas.coords, canvas.itemconfigure
    sin, cos = math.sin, math.cos
    RAINBOW = [tuple(int(127.5 + 127.5 * math.sin(i * math.tau / 64 + phase))
                     for phase in (0, math.tau / 3, 2 * math.tau / 3))
               for i in range(64)]
    RING_COLOURS = [['#%02x%02x%02x' % tuple(int(channel * level / 15) for channel in rgb)
                     for rgb in RAINBOW] for level in range(16)]
    unit_circle = [(math.cos(i * math.tau / DOTS_PER_RING),
                    math.sin(i * math.tau / DOTS_PER_RING))
                   for i in range(DOTS_PER_RING)]
    rings = []
    for i in range(NUM_RINGS):
        tag = f'ring{i}'
        sprites = [canvas.create_oval(-10, -10, -10, -10, outline='', tags=tag)
                   for _ in unit_circle]
        rings.append([tag, sprites, None])


    def update_tunnel(t):
        offset = (-t * TUNNEL_SPEED) % RING_SPACING
        rotation = t * ROTATION_SPEED
        bx0, by0 = sin(t), cos(t * 0.7)
        for i, ring in enumerate(rings):
            tag, sprites, old_colour = ring
            z = (NUM_RINGS - 1 - i) * RING_SPACING + offset
            scale = FOCAL_LENGTH / (z + 30)
            bx = CX + BEND * (sin(z * 0.006 + t) - bx0) * scale
            by = CY + BEND * (cos(z * 0.005 + t * 0.7) - by0) * scale
            radius = (TUNNEL_RADIUS + 25 * sin(z * 0.015 + t * 2)) * scale
            angle = rotation + z * TWIST
            ca, sa = cos(angle) * radius, sin(angle) * radius
            size = max(0.8, min(7, scale * 2.5))
            level = max(1, min(15, int(15 * (1 - z / DEPTH))))
            hue = int(z * 0.075 + t * 7.5) & 63
            colour = (level, hue)
            if colour != old_colour:
                configure(tag, fill=RING_COLOURS[level][hue])
                ring[2] = colour
            for (ux, uy), sprite in zip(unit_circle, sprites):
                px = bx + ux * ca - uy * sa
                py = by + ux * sa + uy * ca
                coords(sprite, px-size, py-size, px+size, py+size)

    canvas.create_rectangle(0, 530, W, H, fill='black', outline='')
    font = tkfont.Font(family='Courier', size=26, weight='bold')
    CHAR_WIDTH = max(1, font.measure('M'))
    SCROLL_Y = 565
    GLOW_PERIOD = 2.2
    SCROLLER_PALETTE = [tuple(int(127.5 + 127.5 * math.sin(i * math.tau / 256 + p))
                              for p in (0, math.tau / 3, 2 * math.tau / 3))
                        for i in range(256)]
    visible_chars = W // CHAR_WIDTH + 4
    shadows = [canvas.create_text(0, 0, text='', font=font, anchor='w', fill='#201000')
               for _ in range(visible_chars)]
    letters = [canvas.create_text(0, 0, text='', font=font, anchor='w', fill='#ffdf70')
               for _ in range(visible_chars)]
    start = 0.0

    def update_scroller(t):
        offset = t * SCROLL_SPEED
        first_char = int(offset // CHAR_WIDTH)
        pixel_offset = offset % CHAR_WIDTH
        pulse = 0.55 + 0.45 * (0.5 + 0.5 * cos(t * math.tau / GLOW_PERIOD))
        for i, (shadow, sprite) in enumerate(zip(shadows, letters)):
            char_index = (first_char + i) % len(MESSAGE)
            char = MESSAGE[char_index]
            x = i * CHAR_WIDTH - pixel_offset
            coords(shadow, x + 2, SCROLL_Y + 2)
            coords(sprite, x, SCROLL_Y)
            hue = int(first_char * 7 + i * 11 + t * 80) & 255
            r, g, b = SCROLLER_PALETTE[hue]
            brightness = 0.25 + 0.75 * pulse
            colour = '#%02x%02x%02x' % (int(r * brightness), int(g * brightness), int(b * brightness))
            configure(shadow, text=char)
            configure(sprite, text=char, fill=colour)


    frame_job = None

    def animate():
        nonlocal frame_job
        now = time.perf_counter()
        t = now - start
        update_tunnel(t)
        update_scroller(t)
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

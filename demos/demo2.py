# SCEP Demo 2
import math
import time
import tkinter as tk
import tkinter.font as tkfont
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import chiptune_engine as ct
from songs.neon_circuit_song import BPM, SONG

W, H = 800, 600
FPS = 30
MESSAGE = (
    '   *** SCEP DEMO 2 *** SIMPLE CHIPTUNE ENGINE FOR PYTHON *** '
    'GREETINGS TO ALL OLD SCHOOL CODERS!! *** '
)
FONT_SIZE = 32
SCROLL_SPEED = 120
SCROLL_Y = 105
AMPLITUDE = 27
FREQUENCY = 0.0135
WAVE_SPEED = 2.0

GRID_SIZE = 8
CUBE_SIZE = 230
CUBE_X, CUBE_Y = W / 2, 365
CAMERA_DISTANCE = 560
FOCAL_LENGTH = 460
ROTATE_X, ROTATE_Y, ROTATE_Z = .65, .9, .3
# Independent brightness cycles: one beat for the text, three for the cube.
BEAT = 60 / BPM
TEXT_GLOW_PERIOD = BEAT
CUBE_GLOW_PERIOD = BEAT * 3


def main():
    # Pre-render the whole song before starting the animation clock.
    audio = ct.render(SONG, BPM)
    root = tk.Tk()
    root.title(f'SCEP {ct.__version__} Demo 2 - Playing "Neon Circuit"')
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

    # Precompute all colours. The cube palette combines 32 pulse levels
    # with 16 depth levels so nearby dots are brighter than distant dots.
    text_colours = [f'#{v:02x}{v:02x}{v:02x}'
                    for v in (round(55 + 200 * i / 63) for i in range(64))]
    cube_colours = []
    for pulse in range(32):
        row = []
        for depth in range(16):
            intensity = (.32 + .68 * pulse / 31) * (.4 + .6 * depth / 15)
            row.append('#%02x%02x%02x' % (round(34 * intensity),
                       round(255 * intensity), round(75 * intensity)))
        cube_colours.append(row)

    # Create a hollow cube of particles; only surface points are necessary.
    # Keep their original coordinates so rotations never accumulate errors.
    points = []
    spacing = CUBE_SIZE / (GRID_SIZE - 1)
    for ix in range(GRID_SIZE):
        for iy in range(GRID_SIZE):
            for iz in range(GRID_SIZE):
                if not any(i in (0, GRID_SIZE - 1) for i in (ix, iy, iz)):
                    continue
                position = tuple(i * spacing - CUBE_SIZE / 2 for i in (ix, iy, iz))
                sprite = canvas.create_oval(0, 0, 0, 0, fill='#22ff4b', outline='')
                points.append((*position, sprite))
    previous_colours = {}

    # Only create enough text sprites to cover the visible window.
    font = tkfont.Font(family='Courier', size=FONT_SIZE, weight='bold')
    char_width = max(1, font.measure('M'))
    letters = [canvas.create_text(0, 0, font=font, tags='scroller')
               for _ in range(W // char_width + 3)]
    last_first = last_glow = None

    def update_cube(t):
        # Rotation about X, Y and Z. Six trigonometric calls per frame,
        # rather than six calls for every particle.
        sx, cx = sin(t * ROTATE_X), cos(t * ROTATE_X)
        sy, cy = sin(t * ROTATE_Y), cos(t * ROTATE_Y)
        sz, cz = sin(t * ROTATE_Z), cos(t * ROTATE_Z)
        pulse = round(15.5 + 15.5 * cos(t * math.tau / CUBE_GLOW_PERIOD + math.pi / 2))
        projected = []
        for x, y, z, sprite in points:
            y, z = y * cx - z * sx, y * sx + z * cx
            x, z = x * cy + z * sy, -x * sy + z * cy
            x, y = x * cz - y * sz, x * sz + y * cz
            # Perspective: nearby points appear larger and farther apart.
            scale = FOCAL_LENGTH / (CAMERA_DISTANCE + z)
            px, py = CUBE_X + x * scale, CUBE_Y + y * scale
            size = max(1.4, 3.0 * scale)
            coords(sprite, px - size, py - size, px + size, py + size)
            depth = max(0, min(15, round(7.5 - z / 26)))
            colour = cube_colours[pulse][depth]
            if previous_colours.get(sprite) != colour:
                configure(sprite, fill=colour)
                previous_colours[sprite] = colour
            projected.append((z, sprite))
        # Draw distant points first, then near points. The scroller remains
        # above the entire cube, regardless of particle stacking order.
        for _, sprite in sorted(projected, reverse=True):
            canvas.tag_raise(sprite)
        canvas.tag_raise('scroller')

    def update_scroller(t):
        nonlocal last_first, last_glow
        offset = t * SCROLL_SPEED
        first = int(offset // char_width)
        fraction = offset % char_width
        glow = round(31.5 + 31.5 * cos(t * math.tau / TEXT_GLOW_PERIOD))
        if glow != last_glow:
            configure('scroller', fill=text_colours[glow])
            last_glow = glow
        for i, sprite in enumerate(letters):
            x = i * char_width - fraction
            y = SCROLL_Y + AMPLITUDE * sin(x * FREQUENCY + t * WAVE_SPEED)
            coords(sprite, x, y)
            if first != last_first:
                configure(sprite, text=MESSAGE[(first + i) % len(MESSAGE)])
        last_first = first

    start = 0.0

    frame_job = None

    def animate():
        nonlocal frame_job
        now = time.perf_counter()
        t = now - start
        update_cube(t)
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

# SCEP Demo 0 - Copper Dreams
import argparse
import bisect
import io
import math
import random
import sys
import time
import tkinter as tk
import tkinter.font as tkfont
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import chiptune_engine as ct
from songs.copper_dreams_song import BPM, SONG

W, H = 800, 600
FPS = 30
BEAT = 60 / BPM
BAR = 4 * BEAT
# Match the musical arrangement, using zero-based bar numbers.
SCENES = (
    (0, 'COPPER BARS / CHECKERBOARD / STARS', 'copper', (255, 118, 38)),
    (8, 'ROTATING 3D SPIDER WEB TUNNEL', 'tunnel', (255, 65, 88)),
    (24, 'PULSING WIREFRAME LANDSCAPE / STARS', 'wave', (83, 240, 144)),
    (32, 'SHADED TORUS / CHECKERBOARD', 'torus', (245, 111, 255)),
    (48, 'STARS / 3D RING TUNNEL', 'night', (100, 153, 255)),
    (56, 'COPPER BARS / FLOOR / TORUS', 'rise', (255, 168, 59)),
    (64, '3D WEB-TUNNEL / ROTATING TORUS', 'final', (255, 81, 65)),
    (80, 'WIREFRAME LANDSCAPE / ICOSAHEDRON / STARS', 'wave_ico', (75, 225, 255)),
    (88, 'COPPER BARS / CHECKERBOARD FLOOR', 'copper', (255, 118, 38)),
)
STARTS = [s[0] for s in SCENES]
MESSAGE = (
    "            *** Welcome to SCEP version 1.2!! ***    "
    "Version 1.2 adds direct MacOS playback, two new instruments and several engine optimizations.    ***    "
    "The engine now mixes audio in small blocks instead of one huge buffer. "
    "Less memory used, faster rendering, same sound!    ***    "
    "Meet the new pulse and bell instruments! "
    "Still no external Python packages.    ***    "
    "A new version deserves a new demo, don't you think? :)    ***    "
    "I have packed this demo with old school demo effects for your enjoyment. "
    "The tune Copper Dreams was made for this demo. Use the demo as a reference for how to "
    "time your code with SCEP-generated music. Even the drums drive the effects!    ***    "
    "No textures or external graphics engines, just maths and Python. Hope you like it!    ***    "
    "Greetings to all fans of old school computer art!    ***    "
    "Bjornsrud / 2026    ***            "
)

sin, cos, tau = math.sin, math.cos, math.tau


def colour(rgb, level=1):
    return '#%02x%02x%02x' % tuple(max(0, min(255, round(c * level))) for c in rgb)


def scene_at(t):
    bar = min(len(SONG) - 1, int(t / BAR))
    index = bisect.bisect_right(STARTS, bar) - 1
    return index, SCENES[index], t - STARTS[index] * BAR


def drum_onsets():
    events = {'kick': set(), 'snare': set()}
    for bar, pattern in enumerate(SONG):
        for channel in pattern:
            step = bar * ct.STEPS
            for note in channel:
                if note.instrument in events:
                    sample = round(step * (ct.SAMPLE_RATE * 15 / BPM))
                    events[note.instrument].add(sample / ct.SAMPLE_RATE)
                step += note.length
    return {name: sorted(times) for name, times in events.items()}


def envelope(t, times, decay):
    i = bisect.bisect_right(times, t) - 1
    return math.exp(-(t - times[i]) / decay) if i >= 0 else 0.0


class Demo:
    def __init__(self, canvas):
        self.c = canvas
        self.events = drum_onsets()
        rng = random.Random(12)
        self.stars = [(rng.uniform(-1, 1), rng.uniform(-1, 1), rng.random())
                      for _ in range(110)]
        self.font = ('Courier', 12, 'bold')
        self.scroll_font = tkfont.Font(root=canvas, family='Courier', size=22, weight='bold')
        self.scroll_spacing = max(19, self.scroll_font.measure('M'))
        self.title_fonts = {}
        for _, title, _, _ in SCENES:
            if title in self.title_fonts:
                continue
            font = tkfont.Font(root=canvas, family='Courier', size=27, weight='bold')
            while font.measure(title) > W-44 and font['size'] > 10:
                font.configure(size=font['size']-1)
            self.title_fonts[title] = font

        # Shared torus vertices are rotated and projected only once per frame.
        self.mesh_vertices = []
        for i in range(25):
            for j in range(11):
                u, v = tau*i/24, tau*j/10
                r = 1.2 + .43*cos(v)
                self.mesh_vertices.append((r*cos(u), r*sin(u), .43*sin(v)))
        self.mesh = [(i*11+j, (i+1)*11+j, (i+1)*11+j+1, i*11+j+1)
                     for i in range(24) for j in range(10)]

        phi = (1 + math.sqrt(5))/2
        self.ico_vertices = []
        for a in (-1,1):
            for b in (-phi,phi):
                self.ico_vertices.extend(((0,a,b), (a,b,0), (b,0,a)))
        self.ico_edges = [(i,j) for i,p in enumerate(self.ico_vertices)
                          for j,q in enumerate(self.ico_vertices) if j>i
                          and abs(sum((x-y)**2 for x,y in zip(p,q))-4)<1e-9]

    def rect(self, x1, y1, x2, y2, fill):
        self.c.create_rectangle(x1, y1, x2, y2, fill=fill, outline='', tags='frame')

    def poly(self, points, fill='', outline='', width=1):
        self.c.create_polygon(*points, fill=fill, outline=outline, width=width, tags='frame')

    def line(self, points, fill, width=1):
        self.c.create_line(*points, fill=fill, width=width, tags='frame')

    def text(self, x, y, text, fill, font, **kwargs):
        self.c.create_text(x, y, text=text, fill=fill, font=font, tags='frame', **kwargs)

    def starfield(self, t, rgb, speed=.15):
        for x, y, z0 in self.stars:
            z = .12 + (z0 - t*speed) % 1.0
            px, py = W/2 + x*W*.32/z, 265 + y*H*.27/z
            if 0 < px < W and 0 < py < H:
                r = 1 + int(2*(1-z))
                self.rect(px-r, py-r, px+r, py+r, colour(rgb, .15 + .55*(1-z)))

    def floor(self, t, rgb, kick, horizon=340):
        phase = t/BEAT*.6
        row = math.floor(phase)
        offset = phase-row
        for j in range(11, -1, -1):
            za, zb = 1.15+j-offset, 2.15+j-offset
            ya, yb = horizon+175/za, horizon+175/zb
            scale_a, scale_b = 160/za, 160/zb
            shades = [colour(rgb, level * (1+.28*kick) / (1+j*.07))
                      for level in (.075, .29)]
            for k in range(-10, 10):
                xa, xb = W/2+k*scale_a, W/2+(k+1)*scale_a
                xc, xd = W/2+(k+1)*scale_b, W/2+k*scale_b
                if max(xa, xb, xc, xd) < 0 or min(xa, xb, xc, xd) > W:
                    continue
                self.poly((xa,ya,xb,ya,xc,yb,xd,yb), shades[(k+j+row)%2])
        self.line((0,horizon,W,horizon), colour(rgb,.6), 2)

    def copper(self, t, rgb, kick, count=6):
        bars = []
        for i in range(count):
            y = 235+105*sin(t*1.8+i*.72)
            bars.append((y, i))
        for y, i in sorted(bars):
            tint = (min(255, rgb[0]+30),
                    min(255, int(rgb[1]*(.65+.65*sin(i*.8+1)**2))),
                    min(255, int(rgb[2]*(.7+1.4*sin(i*.72)**2))))
            half = 9 + 3*kick
            margin = 28+25*(1+sin(t*.8+i))
            for k in range(-5,6):
                highlight = .13+.87*max(0, 1-abs(k+1)/6)**1.4
                y1 = y+half*k/5
                self.rect(margin,y1,W-margin,y1+half/5+1,colour(tint,highlight))

    def tunnel(self, t, rgb, kick, snare):
        cx = W/2 + 70*sin(t*.9)
        cy = 270 + 42*cos(t*.7)
        travel = (t/BEAT*.45)%1
        rings = []
        for j in range(15, -1, -1):
            depth = j-travel
            r = 410*.77**depth
            a = t*.45+depth*.16+.2*sin(t)
            points = [(cx+r*cos(a+k*tau/8), cy+r*.75*sin(a+k*tau/8)) for k in range(8)]
            rings.append(points)
            flat = [v for p in points for v in p]
            level = (.13+.77*.86**max(0,depth))*(.78+.22*kick)
            self.poly(flat, '', colour(rgb,level), 2 if j<8 else 1)
            if len(rings)>1:
                shade = colour(rgb,level*.68)
                for k in range(8):
                    self.line((*rings[-2][k],*points[k]), shade)
        r = 18+15*snare
        self.c.create_oval(cx-r,cy-r,cx+r,cy+r,outline=colour(rgb,.8),width=2,tags='frame')

    def wave(self, t, rgb, kick, snare):
        for j in range(17,-1,-1):
            points = []
            z = j+3
            scale = 440/z
            for i in range(-14,15):
                y = sin(i*.51+t*3+j*.4)*.38 + cos(j*.59-t*2)*.31
                points.extend((W/2+i*scale*.42, 245+scale*(1.45+y*(1+.45*kick))))
            self.line(points, colour(rgb, .2+.65*(1-j/18)), 2 if j<6 else 1)
        for i in range(-12,13,2):
            points=[]
            for j in range(17,-1,-1):
                scale=440/(j+3)
                y=sin(i*.51+t*3+j*.4)*.38+cos(j*.59-t*2)*.31
                points.extend((W/2+i*scale*.42,245+scale*(1.45+y*(1+.45*kick))))
            self.line(points, colour(rgb,.25))
        for j in range(3):
            points=[]
            for i in range(81):
                x=i*10
                y=185+36*sin(i*.16+t*2+j*.8)+14*cos(i*.33-t*3)
                points.extend((x,y+j*12))
            self.line(points,colour(rgb,.5+.18*j+.12*snare),2)

    def icosahedron(self, t, rgb, kick, snare):
        a, b = t*.85, t*1.13
        ca, sa, cb, sb = cos(a), sin(a), cos(b), sin(b)
        vertices = []
        for x,y,z in self.ico_vertices:
            y,z = y*ca-z*sa,y*sa+z*ca
            x,z = x*cb+z*sb,-x*sb+z*cb
            f = 150*(1+.14*kick)/(4.8+z)
            vertices.append((W/2+120*sin(t*.65)+x*f,
                             165+12*cos(t*.8)+y*f,z))
        edges = sorted(self.ico_edges,
                       key=lambda e: vertices[e[0]][2]+vertices[e[1]][2],
                       reverse=True)
        tint = tuple(round(.45*c+.55*255) for c in rgb)
        for i,j in edges:
            x1,y1,z1 = vertices[i]
            x2,y2,z2 = vertices[j]
            level = .62-.16*(z1+z2)/2+.13*snare
            self.line((x1,y1,x2,y2),colour(tint,level),2)

    def torus(self, t, rgb, kick, scale=1.0, cy=257):
        a, b = t*.75, t*.43
        ca, sa, cb, sb = cos(a), sin(a), cos(b), sin(b)
        vertices, projected = [], []
        for x,y,z in self.mesh_vertices:
            y,z=y*ca-z*sa,y*sa+z*ca
            x,z=x*cb+z*sb,-x*sb+z*cb
            vertices.append((x,y,z))
            f=420*scale*(1+.05*kick)/(4.7+z)
            projected.append((W/2+x*f,cy+y*f))
        faces = []
        for quad in self.mesh:
            rotated = [vertices[i] for i in quad]
            p,q,r=rotated[:3]
            u=[q[i]-p[i] for i in range(3)]
            v=[r[i]-p[i] for i in range(3)]
            nx,ny,nz=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
            norm=math.sqrt(nx*nx+ny*ny+nz*nz) or 1
            # Camera at negative Z; a fixed light above and to the left.
            light=max(0,(-.4*nx-.6*ny-.7*nz)/norm)
            points = [v for i in quad for v in projected[i]]
            faces.append((sum(p[2] for p in rotated)/4,points,.14+.82*light))
        for _,points,light in sorted(faces, key=lambda face:face[0],reverse=True):
            self.poly(points,colour(rgb,light),colour(rgb,light*.8))

    def night(self,t,rgb):
        self.starfield(t,rgb,.035)
        for i in range(7):
            r=35+i*17+8*sin(t*.7+i*.5)
            cx=W/2+30*sin(t*.4+i*.2)
            cy=260+20*cos(t*.5+i*.3)
            self.c.create_oval(cx-r,cy-r*.7,cx+r,cy+r*.7,outline=colour(rgb,.18+i*.09),width=2,tags='frame')

    def scroller(self,t,rgb):
        spacing=self.scroll_spacing
        position=t*105/spacing
        first=int(position)
        fraction=(position-first)*spacing
        shade=colour(rgb,.88)
        for i in range(W//spacing+3):
            x=i*spacing-fraction
            y=510+15*sin(x*.014-t*2.6)
            self.text(x,y,MESSAGE[(first+i)%len(MESSAGE)],shade,self.scroll_font)

    def draw(self,t,scroll_time=None):
        index,(_,title,effect,rgb),local=scene_at(t)
        kick=envelope(t,self.events['kick'],.12)
        snare=envelope(t,self.events['snare'],.095)
        self.c.delete('frame')
        self.rect(0,0,W,H,'#070810')
        if effect=='copper':
            self.starfield(t,rgb)
            self.floor(t,rgb,kick)
            self.copper(t,rgb,kick)
        elif effect=='tunnel':
            self.tunnel(t,rgb,kick,snare)
        elif effect=='wave':
            self.starfield(t,rgb,.1)
            self.wave(t,rgb,kick,snare)
        elif effect=='wave_ico':
            self.starfield(t,rgb,.1)
            self.wave(t,rgb,kick,snare)
            self.icosahedron(local,rgb,kick,snare)
        elif effect=='torus':
            self.floor(t,rgb,kick,350)
            self.torus(t,rgb,kick,1.25)
        elif effect=='night':
            self.night(t,rgb)
        elif effect=='rise':
            self.floor(t,rgb,kick,350)
            self.copper(t*1.25,rgb,kick,7)
            self.torus(t*1.4,rgb,kick,.75)
        elif effect=='final':
            self.tunnel(t*1.2,rgb,kick,snare)
            self.torus(t*1.5,rgb,kick,1.03)
        self.rect(0,0,W,76,'#070810')
        self.text(24,20,'S C E P   /   D E M O  0',colour(rgb,.8),self.font,anchor='w')
        self.text(W-24,20,f'{ct.__version__}  /  {BPM} BPM', '#a0a6ba',self.font,anchor='e')
        self.text(W/2,51,title,colour(rgb,.8+.2*max(0,1-local/.6)),self.title_fonts[title])
        self.line((22,76,W-22,76),colour(rgb,.44),2)
        self.rect(0,477,W,H,'#070810')
        self.scroller(t if scroll_time is None else scroll_time,rgb)
        self.line((22,544,W-22,544),colour(rgb,.35))
        self.text(24,563,f'{index+1:02d} / {len(SCENES):02d}   BAR {min(len(SONG),int(t/BAR)+1):02d} / {len(SONG)}', '#a0a6ba',self.font,anchor='w')
        self.text(W-24,563,'ESC: EXIT', '#a0a6ba',self.font,anchor='e')
        for i,start in enumerate(STARTS):
            end=STARTS[i+1] if i+1<len(STARTS) else len(SONG)
            x1=24+752*start/len(SONG)
            x2=24+752*end/len(SONG)
            self.rect(x1,581,x2-2,587,colour(SCENES[i][3],.9 if i==index else .22))
        x=24+752*t/(len(SONG)*BAR)
        self.rect(x-1,578,x+1,590,'#ffffff')


def main():
    parser=argparse.ArgumentParser(description='SCEP Demo 0 - Copper Dreams')
    parser.add_argument('--silent',action='store_true',help='Preview graphics without audio')
    parser.add_argument('--bar',type=int,default=0,help='Start at a zero-based bar (silent preview only)')
    args=parser.parse_args()
    if not 0<=args.bar<len(SONG) or (args.bar and not args.silent):
        parser.error('--bar must be within the song and requires --silent')
    if not args.silent and sys.platform not in ('win32','darwin'):
        parser.error('Audio requires Windows or macOS; use --silent to preview graphics')
    if args.silent:
        duration=round(len(SONG)*ct.STEPS*ct.SAMPLE_RATE*15/BPM)/ct.SAMPLE_RATE
        audio=None
    else:
        print('Rendering Copper Dreams...')
        audio=ct.render(SONG,BPM)
        with wave.open(io.BytesIO(audio),'rb') as wav:
            duration=wav.getnframes()/wav.getframerate()
    root=tk.Tk()
    root.title(f'SCEP {ct.__version__} Demo 0 - Copper Dreams')
    root.resizable(False,False)
    x=max(0,(root.winfo_screenwidth()-W)//2)
    y=max(0,(root.winfo_screenheight()-H)//2)
    root.geometry(f'{W}x{H}+{x}+{y}')
    canvas=tk.Canvas(root,width=W,height=H,bg='#070810',highlightthickness=0)
    canvas.pack()
    demo=Demo(canvas)
    callback = None

    def close(event=None):
        if callback is not None:
            root.after_cancel(callback)
        root.destroy()

    root.bind('<Escape>',close)
    root.protocol('WM_DELETE_WINDOW',close)
    root.update_idletasks()
    # Anchor every frame to the same clock. slow frames are skipped, not
    # accumulated. Use the actual WAV duration for the visual loop.
    try:
        if audio is not None:
            ct.play(audio,loop=True)
        start=time.perf_counter()-args.bar*BAR
        def animate():
            nonlocal callback
            now=time.perf_counter()
            elapsed=now-start
            # Keep the longer scroller moving across music loops.
            demo.draw(elapsed%duration,elapsed)
            callback=root.after(max(1,round((1/FPS-(time.perf_counter()-now))*1000)),animate)
        animate()
        root.mainloop()
    finally:
        if audio is not None:
            ct.stop()


if __name__=='__main__':
    main()

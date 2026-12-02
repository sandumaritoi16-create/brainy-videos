"""Generic episode engine. Set EP_DIR (with voice.wav + words.tsv) before import."""
import os, sys, math, random, subprocess, io
from multiprocessing import Pool
import numpy as np
from PIL import Image
from scipy.io import wavfile
sys.path.insert(0, "/home/claude/toon"); sys.path.insert(0, "/home/claude/sleep"); sys.path.insert(0, "/home/claude/rechte60")
from toon import *
import make3
from make2 import sfx, music, SR

EP = os.environ["EP_DIR"]
T, FPS = make3.T, 30
sr_, vo = wavfile.read(f"{EP}/voice.wav"); vo = vo.astype(float) / 32768
if vo.ndim > 1: vo = vo.mean(1)
VO_LEN = len(vo) / sr_
END = max(make3.END, VO_LEN + 0.4) + 1.6          # tail for the FOLLOW card
hop = sr_ // FPS
ENV = np.array([np.sqrt((vo[i * hop:(i + 1) * hop] ** 2).mean() + 1e-12) for i in range(int(len(vo) / hop) + 2)])
ENV = np.nan_to_num(ENV); ENV = np.clip(ENV / np.percentile(ENV, 95) * 1.25 - 0.12, 0, 1)
ENV = np.convolve(ENV, [0.25, 0.5, 0.25], "same")
def talk(t): i = int(t * FPS); return float(ENV[i]) if 0 <= i < len(ENV) else 0.0

def bgr(top, bot, key):
    return (f'<linearGradient id="bg{key}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bot}"/></linearGradient>'
            f'<rect width="1080" height="1920" fill="url(#bg{key})"/>')
def cam(body, z, cx=540, cy=760):
    return f'<g transform="translate({f(cx)},{f(cy)}) scale({z:.4f}) translate({f(-cx)},{f(-cy)})">{body}</g>'
def pop(t, t0, d=0.35): return back(k(t, t0, d)) if t >= t0 else 0.0
def fade(t, t0, d=0.15): return ease(k(t, t0, d))
def slam(t, t0): return 2.2 - 1.2 * ease(k(t, t0, 0.18)) if t >= t0 else 0.0
def P(s, x, y, t, t0, size=40, bg_=YEL, fg=OL): return pill(s, x, y, size, bg_, fg, op=fade(t, t0, 0.1), s_=pop(t, t0)) if t >= t0 else ""
def TXT(s, x, y, t, t0, size, color="#fff"): return G(text(s, 0, 0, size, color), x, y, slam(t, t0), op=fade(t, t0, 0.06)) if t >= t0 else ""
def NUM(s, x, y, t, t0, size, color=YEL): return TXT(s, x, y, t, t0, size, color)

CFG = dict(BEATS=[], HITS=[], FX=[], OUT=EP, NAME="episode.mp4")
def setup(beats, hits, fx, name, key_words=""):
    beats.sort(key=lambda b: b[0])
    CFG.update(BEATS=beats, HITS=hits, FX=fx, NAME=name)
    make3.KEY = set(key_words.lower().split()) | {"follow"}

TT_RED = "#fe2c55"
def hand(rot=-20):
    return G(f'<path d="M-14,-70 Q-14,-90 0,-90 Q14,-90 14,-70 L14,-10 L40,-4 Q62,0 60,24 L52,80 L-30,80 L-56,24 Q-64,6 -48,0 L-14,16Z" fill="#ffd9b8" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>', 0, 0, 1, rot=rot)

def follow_btn(t, t0, x=830, y=120, s=1.0, dur=3.2, loop=False):
    """TikTok-style avatar + red FOLLOW button that gets tapped."""
    if t < t0 or (not loop and t > t0 + dur): return ""
    u = t - t0
    if loop: u = 0.4 + (u % 2.4)
    op = 1.0 if loop else (1 - ease(k(t, t0 + dur - 0.3, 0.3)))
    tap = 0.9
    done = u >= tap + 0.1
    press = 1 - 0.12 * math.exp(-((u - tap) / 0.08) ** 2)
    av = (f'<circle cx="-150" cy="0" r="58" fill="#fff" stroke="{OL}" stroke-width="7"/>'
          + G(brainy(0, 0, 0.22, t, eyes="happy", mouth_="grin", legs=False), -150, 20))
    w = 250
    btn = (f'<rect x="{-w/2}" y="-46" width="{w}" height="92" rx="20" fill="{"#3a3a4a" if done else TT_RED}" stroke="{OL}" stroke-width="7"/>'
           + text("FOLLOWING" if done else "+ FOLLOW", 0, 15, 40 if done else 44, "#fff", stroke=None))
    o = av + G(btn, 60, 0, press)
    p_ = ease(k(u, 0.3, tap - 0.3)); hx = 60 + 60 * (1 - p_); hy = 70 + 90 * (1 - p_)
    if 0.3 < u < tap + 0.7: o += G(hand(), hx + 30, hy + 30, 0.8)
    if done:
        for i in range(6):
            a = math.radians(i * 60 - 90); d = 140 * ease(k(u, tap + 0.1, 0.5))
            o += G(f'<path d="M0,10 C-24,-6 -20,-26 -8,-26 C-2,-26 0,-20 0,-18 C0,-20 2,-26 8,-26 C20,-26 24,-6 0,10Z" fill="{TT_RED}"/>',
                   60 + d * math.cos(a), d * math.sin(a), 1.4, op=1 - k(u, tap + 0.4, 0.4))
    return G(o, x, y, s * pop(t, t0, 0.3), op=op)

MID_FOLLOW = 0.42 * VO_LEN
def follow_card(t):
    t0 = VO_LEN + 0.2
    o = follow_btn(t, MID_FOLLOW, 790, 130, 1.15)
    if t < t0: return o
    return (o + f'<rect width="1080" height="1920" fill="#0b0a24" opacity="{0.88*fade(t, t0, 0.3):.2f}"/>'
            + brainy(540, 760, 0.9 * pop(t, t0), t, eyes="happy", mouth_="grin", arms=((150, -30), (-150, 30)), brows="up")
            + G(text("FOLLOW FOR MORE", 0, 0, 72, YEL), 540, 1060, pop(t, t0 + 0.15))
            + follow_btn(t, t0 + 0.2, 560, 1220, 1.5, loop=True))

def beat_at(t): return max(j for j, b in enumerate(CFG["BEATS"]) if b[0] <= t)

def frame_svg(t):
    B = CFG["BEATS"]; i = beat_at(t); t0, fn = B[i]
    body = fn(t); u = t - t0
    if i > 0 and u < 0.2:
        p = ease(u / 0.2)
        body = G(B[i - 1][1](t), op=1 - p) + G(cam(body, 1.08 - 0.08 * p), op=p)
    else:
        body = cam(body, 1 + 0.025 * u / 6)
    dx = dy = 0; flash = ""
    for h, amp, col in CFG["HITS"]:
        d = t - h
        if 0 <= d < 0.35:
            a = amp * math.exp(-d * 10); dx += a * math.sin(d * 90); dy += a * math.cos(d * 77)
            if h < 0.1: continue  # first frame must stay clean and readable in the feed
            flash = f'<rect width="1080" height="1920" fill="{col}" opacity="{0.28*(1-d/0.35):.3f}"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">{DEFS}'
            f'<rect width="1080" height="1920" fill="#000"/>{G(body, dx, dy)}{follow_card(t)}{flash}<rect width="1080" height="1920" fill="url(#vig)"/></svg>')

YEL_RGB = (255, 200, 61)
def caption(img, t, y0=1390):
    for s, e, ws in make3.CHUNKS:
        if s <= t < e: break
    else: return
    tiles = []
    for ws_, we, w in ws:
        hot = any(ch.isdigit() for ch in w) or w.lower().strip(".,?!") in make3.KEY
        tiles.append((make3.stext(w.rstrip(".,").upper(), "Black", 80, YEL_RGB if hot else (255, 255, 255), 10), ws_ <= t < we + 0.05))
    gap, lines, cur, cw = 18, [], [], 0
    for tl in tiles:
        if cur and cw + tl[0].width > 960: lines.append(cur); cur, cw = [], 0
        cur.append(tl); cw += tl[0].width + gap
    lines.append(cur)
    popv = 0.86 + 0.14 * ease(k(t, s, 0.1))
    for li, ln in enumerate(lines):
        x = 540 - (sum(tl.width for tl, _ in ln) + gap * (len(ln) - 1)) / 2
        y = y0 + (li - (len(lines) - 1) / 2) * 96
        for tl, active in ln:
            make3.put(img, tl, x + tl.width / 2, y, popv * (1.12 if active else 1.0)); x += tl.width + gap

def _img(t):
    png = subprocess.run(["rsvg-convert", "-"], input=frame_svg(t).encode(), capture_output=True, check=True).stdout
    img = Image.open(io.BytesIO(png)).convert("RGBA"); caption(img, t); return img.convert("RGB")
def render_frame(n): return _img(n / FPS).tobytes()

def ff(args): subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + args, check=True)

def render(workers=2):
    B, OUT = CFG["BEATS"], CFG["OUT"]
    nfr = round(END * FPS); cuts = [round(b[0] * FPS) for b in B] + [nfr]
    parts = []
    with Pool(workers) as pool:
        for i in range(len(B)):
            a, b = cuts[i], cuts[i + 1]
            if b <= a: continue
            name, tmp = f"{OUT}/b{i:02d}.mp4", f"{OUT}/b{i:02d}.tmp.mp4"
            p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-",
                                  "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
            for fr in pool.imap(render_frame, range(a, b), chunksize=4): p.stdin.write(fr)
            p.stdin.close()
            if p.wait() == 0: os.replace(tmp, name)
            parts.append(name)
    with open(f"{OUT}/list.txt", "w") as fh: fh.writelines(f"file '{n}'\n" for n in parts)
    n = int(END * SR); fxs = np.zeros(n)
    fx = CFG["FX"] + [("whoosh", b[0] - 0.12) for b in B[1:]] + [("impact", VO_LEN + 0.2), ("pop", VO_LEN + 0.4), ("pop", MID_FOLLOW), ("ding", MID_FOLLOW + 1.0), ("ding", VO_LEN + 1.5)]
    for nm, tt in fx:
        sig = sfx(nm); i0 = int(max(0, tt) * SR); j = min(n, i0 + len(sig)); fxs[i0:j] += sig[: j - i0]
    bed = np.clip(music(END, [], start=0.0) * 0.16 + fxs * 0.28, -0.99, 0.99)
    wavfile.write(f"{OUT}/bed.wav", SR, (np.stack([bed, bed], 1) * 32767).astype(np.int16))
    ff(["-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-i", f"{EP}/voice.wav", "-i", f"{OUT}/bed.wav",
        "-filter_complex", "[1:a]aresample=44100,aformat=channel_layouts=stereo[v];[v][2:a]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{END:.2f}", "-movflags", "+faststart", f"{OUT}/{CFG['NAME']}"])

def preview(times, out="sheet.jpg", cols=5, s=0.3):
    shots = [_img(t) for t in times]
    w, h = int(1080 * s), int(1920 * s)
    sheet = Image.new("RGB", (cols * (w + 8), ((len(shots) + cols - 1) // cols) * (h + 8)), "white")
    for i, im in enumerate(shots): sheet.paste(im.resize((w, h)), ((i % cols) * (w + 8), (i // cols) * (h + 8)))
    sheet.save(f"{CFG['OUT']}/{out}", quality=88)

def main(argv):
    if argv[1] == "render": render()
    else: preview([float(x) for x in argv[2:]])

# ---------- shock-open helpers ----------
def rays(t, c1, c2, cx=540, cy=760, n=14, spin=18):
    o = f'<rect width="1080" height="1920" fill="{c1}"/>'
    for i in range(n):
        a0 = math.radians(i * 360 / n + t * spin); a1 = a0 + math.radians(360 / n / 2)
        R = 2400
        o += f'<path d="M{cx},{cy} L{f(cx+R*math.cos(a0))},{f(cy+R*math.sin(a0))} L{f(cx+R*math.cos(a1))},{f(cy+R*math.sin(a1))}Z" fill="{c2}"/>'
    return o + f'<circle cx="{cx}" cy="{cy}" r="520" fill="url(#glowY)" opacity="0.55"/>'

def speedlines(t, n=22, col="#fff"):
    o = ""; r = random.Random(int(t * 12))
    for i in range(n):
        a = r.uniform(0, 6.283); d0 = r.uniform(560, 700); d1 = d0 + r.uniform(160, 420)
        o += f'<line x1="{f(540+d0*math.cos(a))}" y1="{f(760+d0*math.sin(a))}" x2="{f(540+d1*math.cos(a))}" y2="{f(760+d1*math.sin(a))}" stroke="{col}" stroke-width="{r.uniform(5,12):.0f}" stroke-linecap="round" opacity="0.7"/>'
    return o

def shock_open(t, art, t1, t2, line1, line2, c1, c2, col1=YEL, col2=RED, sub=None):
    """Hook scene: rays, punch-in camera, text on screen from frame 0, second punch at t2."""
    z = 1.32 - 0.32 * ease(k(t, 0, 0.3)) + 0.025 * math.sin(t * 9)
    if t >= t2: z += 0.14 * (1 - ease(k(t, t2, 0.25)))
    o = rays(t, c1, c2) + speedlines(t)
    o += cam(art, z, 540, 800)
    fit = lambda s_, mx: min(mx, 940 / (0.72 * len(s_)))
    s1 = 1.2 - 0.2 * ease(k(t, 0, 0.16))
    if t < t2:
        o += G(text(line1, 0, 0, fit(line1, 150), col1, sw=16), 540, 260, s1, rot=-3)
    else:
        o += G(text(line1, 0, 0, fit(line1, 96), "#fff", sw=14), 540, 210, 1.0, rot=-3, op=0.9)
        o += G(text(line2, 0, 0, fit(line2, 120), col2, sw=16), 540, 345, slam(t, t2) * 0.85 + 0.15 * (t >= t2), rot=2)
    if sub: o += sub
    return o

def rehook_T(off):
    def T_(word, n=1):
        hits = [s for s, e, w in make3.WORDS if s >= off - 0.01 and w.lower().strip(".,?!") == word.lower()]
        return hits[n - 1]
    return T_

# ---------- thumbnail-first hook (frame 0 = thumbnail) ----------
def fit_size(s, maxw=860, mx=170, cw=0.7):
    return min(mx, maxw / (cw * max(1, len(s))))

def burst(s, size=56, fill=YEL, fg=OL, n=12, r=None):
    """Comic explosion star with a word inside (e.g. CRACK!, POP!)."""
    r = r or len(s) * size * 0.42 + 50
    pts = " ".join(f"{f((r if i % 2 == 0 else r*0.7)*math.cos(math.pi*i/n))},{f((r if i % 2 == 0 else r*0.7)*0.62*math.sin(math.pi*i/n))}" for i in range(2 * n))
    return f'<polygon points="{pts}" fill="{fill}" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>' + text(s, 0, 4, size, fg, stroke=None)

def banner(s, size, fill=YEL, fg=OL, rot=-3):
    w = len(s) * size * 0.68 + size * 1.0; h = size * 1.45
    return G(f'<rect x="{f(-w/2)}" y="{f(-h/2)}" width="{f(w)}" height="{f(h)}" rx="{f(h*0.22)}" fill="{fill}" stroke="{OL}" stroke-width="10"/>'
             + text(s, 0, size * 0.05, size, fg, stroke=None), 0, 0, 1, rot=rot)

def thumb_open(t, art, lines, ban, c1, c2, col1="#fff", fill2=YEL, fg2=OL, y0=190, extra=""):
    """Hook scene that is already a thumbnail at t=0: huge stacked claim (lines + banner) on top, close-up art, punch-in camera."""
    z = 1.28 - 0.28 * ease(k(t, 0, 0.35)) + 0.02 * math.sin(t * 9)
    o = rays(t, c1, c2, cy=900) + speedlines(t)
    o += cam(art, z, 540, 900)
    s1 = 1.15 - 0.15 * ease(k(t, 0, 0.18))
    y = y0
    for ln in lines:
        sz = fit_size(ln, 780, 150)
        o += G(text(ln, 0, 0, sz, col1, sw=18), 540, y + sz * 0.5, s1, rot=-2); y += sz * 1.02
    sz2 = fit_size(ban, 740, 120)
    o += G(banner(ban, sz2, fill2, fg2), 540, y + sz2 * 0.85, s1 * (1 + 0.03 * math.sin(t * 7)))
    return o + extra

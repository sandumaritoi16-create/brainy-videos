import os, sys, math, subprocess
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.io import wavfile
from scipy.signal import butter, lfilter

W, H, FPS, SR = 1080, 1920, 30, 44100
OUT = os.path.dirname(os.path.abspath(__file__))
FD = "/usr/share/fonts/opentype/inter/InterDisplay-%s.otf"
EMO = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
NAVY, INK, MUTED = (13, 27, 42), (247, 244, 236), (158, 176, 200)
YEL, RED, GRN = (255, 200, 61), (255, 77, 79), (46, 212, 122)

@lru_cache(None)
def font(w, s): return ImageFont.truetype(FD % w, s)

def k(t, t0, d): return max(0.0, min(1.0, (t - t0) / d))
def ease(x): return 1 - (1 - x) ** 3
def back(x): c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ---------- Bausteine ----------
def text(s, weight, size, color=INK):
    f = font(weight, size)
    l, t, r, b = f.getbbox(s)
    im = Image.new("RGBA", (r + 6, b + 6), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), s, font=f, fill=color)
    return im

def parse(s):
    out, hl = [], False
    for part in s.split("*"):
        out += [(w, hl) for w in part.split()]
        hl = not hl
    return out

def words(s, weight, size, maxw, color=INK, lh=1.25, center=False):
    f, lines, x = font(weight, size), [[]], 0
    for w, h in parse(s):
        wl = f.getlength(w)
        if lines[-1] and x + wl > maxw: lines.append([]); x = 0
        lines[-1].append((w, h, x, wl)); x += wl + f.getlength(" ")
    out, step = [], int(size * lh)
    for i, ln in enumerate(lines):
        off = (maxw - ln[-1][2] - ln[-1][3]) / 2 if center else 0
        out += [(text(w, weight, size, YEL if h else color), int(off + x), i * step) for w, h, x, _ in ln]
    return out, step * len(lines)

def emoji(ch, size):
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=ImageFont.truetype(EMO, 109), embedded_color=True)
    im = im.crop(im.getbbox())
    f = size / max(im.size)
    return im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS)

def pill(s, size, bg=YEL, fg=NAVY):
    t = text(s, "Black", size, fg)
    im = Image.new("RGBA", (t.width + 2 * size, int(size * 2.1)), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([0, 0, im.width - 1, im.height - 1], im.height // 2, fill=bg)
    im.alpha_composite(t, (size, int(size * 0.45)))
    return im

def card(stmt, w=900, pad=50):
    ws, h = words(stmt, "Bold", 62, w - 2 * pad, color=NAVY, lh=1.22)
    sh = 40
    im = Image.new("RGBA", (w + 2 * sh, h + 2 * pad + 2 * sh), (0, 0, 0, 0))
    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle([sh, sh + 16, sh + w, sh + 16 + h + 2 * pad], 36, fill=(0, 0, 0, 150))
    im.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(22)))
    ImageDraw.Draw(im).rounded_rectangle([sh, sh, sh + w, sh + h + 2 * pad], 36, fill=INK)
    for tile, x, y in ws: im.alpha_composite(tile, (sh + pad + x, sh + pad + y - 6))
    return im, sh

def stamp(s, color):
    t = text(s, "Black", 116, color)
    p, bw = 34, 12
    im = Image.new("RGBA", (t.width + 2 * p, t.height + 2 * p - 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], 26, fill=(13, 27, 42, 235), outline=color, width=bw)
    im.alpha_composite(t, (p, p - 16))
    return im.rotate(-9, resample=Image.BICUBIC, expand=True)

def blob(color, r, amax):
    yy, xx = np.mgrid[-r:r, -r:r]
    a = (np.clip(1 - np.hypot(xx, yy) / r, 0, 1) ** 2 * amax).astype(np.uint8)
    arr = np.zeros((2 * r, 2 * r, 4), np.uint8); arr[..., :3] = color; arr[..., 3] = a
    return Image.fromarray(arr, "RGBA")

def comp(base, tile, x, y):
    x, y = int(x), int(y)
    l, t, r, b = max(0, -x), max(0, -y), min(tile.width, base.width - x), min(tile.height, base.height - y)
    if r > l and b > t: base.alpha_composite(tile.crop((l, t, r, b)), (x + l, y + t))

def put(fg, tile, cx, cy, s=1.0, a=1.0, rot=0):
    """Kachel mittig bei (cx, cy) zeichnen, mit Skalierung, Deckkraft, Drehung."""
    if a <= 0.01 or s <= 0.01: return
    if rot: tile = tile.rotate(rot, resample=Image.BICUBIC, expand=True)
    if abs(s - 1) > 0.005: tile = tile.resize((max(1, int(tile.width * s)), max(1, int(tile.height * s))), Image.BILINEAR)
    if a < 1: tile = tile.copy(); tile.putalpha(tile.getchannel("A").point(lambda v: int(v * a)))
    comp(fg, tile, cx - tile.width / 2, cy - tile.height / 2)

def put_words(fg, ws, x0, y0, t, t0, stagger=0.09):
    for j, (tile, x, y) in enumerate(ws):
        p = k(t, t0 + j * stagger, 0.2)
        put(fg, tile, x0 + x + tile.width / 2, y0 + y + tile.height / 2, 0.6 + 0.4 * back(p), ease(p))
    return t0 + len(ws) * stagger

# ---------- Szenen ----------
class Hook:
    dur = 3.0
    def __init__(s):
        s.a, s.b = text("DU ZAHLST", "Black", 150), text("ZU VIEL.", "Black", 210, YEL)
        s.emo = emoji("💸", 290)
        s.sub, _ = words("…wenn du diese *4 Regeln* nicht kennst.", "Bold", 60, 900, center=True)
        s.chip = pill("RICHTIG ODER FALSCH?", 34)
        s.hits = [(0.42, 22, YEL)]
        s.sfx = [("impact", 0.2), ("pop", 0.6), ("whoosh", 1.0), ("pop", 1.75), ("whoosh", 2.75)]
    def draw(s, fg, t):
        put(fg, s.chip, 540, 330, back(k(t, 1.75, 0.35)), ease(k(t, 1.75, 0.15)))
        put(fg, s.a, 540, 560, 1 + 0.03 * t)
        put(fg, s.b, 540, 760, 2.6 - 1.6 * ease(k(t, 0.2, 0.22)), ease(k(t, 0.2, 0.06)))
        put(fg, s.emo, 540, 1060, back(k(t, 0.6, 0.45)), ease(k(t, 0.6, 0.1)), rot=8 * math.sin(t * 7))
        put_words(fg, s.sub, 90, 1270, t, 1.0)

class Round:
    dur = 13.5
    def __init__(s, i, emo, stmt, verdict, expl, src):
        s.chip, s.emo = pill(f"RUNDE {i}/4", 34), emoji(emo, 200)
        s.card, s.sh = card(stmt)
        s.card_y = 620
        cb = s.card_y + s.card.height - 2 * s.sh
        s.q = text("Richtig oder falsch?", "Bold", 54)
        s.ring = (540, cb + 220)
        s.digits = {d: text(str(d), "Black", 96) for d in (1, 2, 3)}
        s.color = GRN if verdict.startswith("RICHTIG") else RED
        s.stamp, s.stamp_c = stamp(verdict, s.color), (580, cb + 85)
        s.ex, h = words(expl, "Bold", 56, 880, lh=1.22)
        s.ex_y = cb + 225
        s.src, s.src_y = text(src, "Medium", 36, MUTED), s.ex_y + h + 20
        assert s.src_y + 60 < 1460, (i, s.src_y)
        s.hits = [(4.5, 18, s.color)]
        s.sfx = [("pop", 0.05), ("whoosh", 0.2), ("tick", 1.5), ("tick", 2.5), ("tick", 3.5), ("impact", 4.5),
                 ("ding" if s.color == GRN else "buzzer", 4.5), ("whoosh", 5.1), ("whoosh", 13.2)]
        s.duck = (1.5, 4.5)
    def draw(s, fg, t):
        put(fg, s.chip, 90 + s.chip.width / 2, 335, 1, ease(k(t, 0, 0.3)))
        put(fg, s.emo, 540, 488, back(k(t, 0.05, 0.4)), ease(k(t, 0.05, 0.1)), rot=6 * math.sin(t * 2.2))
        c = k(t, 0.25, 0.5)
        put(fg, s.card, 540, s.card_y - s.sh + s.card.height / 2 + 160 * (1 - back(c)), 1, ease(k(t, 0.25, 0.2)))
        qa = ease(k(t, 1.2, 0.3)) * (1 - ease(k(t, 4.5, 0.25)))
        cb = s.card_y + s.card.height - 2 * s.sh
        put(fg, s.q, 540, cb + 70, 1, qa)
        if 1.5 <= t < 4.75 and qa > 0.01:
            cx, cy = s.ring; r = 78; d = ImageDraw.Draw(fg)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255, int(60 * qa)), width=14)
            frac = 1 - k(t, 1.5, 3.0)
            if frac > 0: d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * frac, fill=YEL + (int(255 * qa),), width=14)
            if t < 4.5:
                n = 3 - int(t - 1.5)
                put(fg, s.digits[n], cx, cy, 1 + 0.4 * (1 - ease(k((t - 1.5) % 1, 0, 0.25))), qa)
        if t >= 4.5:
            put(fg, s.stamp, *s.stamp_c, 2.4 - 1.4 * ease(k(t, 4.5, 0.2)), ease(k(t, 4.5, 0.07)))
        end = put_words(fg, s.ex, 90, s.ex_y, t, 5.2)
        put(fg, s.src, 90 + s.src.width / 2, s.src_y + s.src.height / 2, 1, ease(k(t, end + 0.4, 0.4)))

class Outro:
    dur = 6.0
    def __init__(s):
        s.head, s.hh = words("Wie viele hattest du *richtig?*", "Black", 104, 900, lh=1.1, center=True)
        s.score = text("?/4", "Black", 260, YEL)
        s.say = text("Schreib’s in die Kommentare", "Bold", 60)
        s.emo, s.btn = emoji("👇", 150), pill("FOLGE FÜR TEIL 2", 50)
        s.disc = text("Allgemeine Infos, keine Rechtsberatung.", "Medium", 34, MUTED)
        s.hits = [(0.9 + 0.2, 14, YEL)]
        s.sfx = [("pop", 0.1), ("impact", 0.9), ("pop", 1.6), ("ding", 2.4)]
    def draw(s, fg, t):
        put_words(fg, s.head, 90, 400, t, 0.1, 0.12)
        put(fg, s.score, 540, 820, 2.2 - 1.2 * ease(k(t, 0.9, 0.2)), ease(k(t, 0.9, 0.06)))
        put(fg, s.say, 540, 1040, back(k(t, 1.6, 0.35)), ease(k(t, 1.6, 0.15)))
        put(fg, s.emo, 540, 1170 + 14 * math.sin(t * 9), back(k(t, 1.8, 0.35)), ease(k(t, 1.8, 0.1)))
        put(fg, s.btn, 540, 1320, back(k(t, 2.4, 0.35)) * (1 + 0.04 * math.sin(t * 7.5)), ease(k(t, 2.4, 0.1)))
        put(fg, s.disc, 540, 1420, 1, ease(k(t, 3.0, 0.4)))

ROUNDS = [
    ("📱", "„Mein Handyvertrag verlängert sich automatisch um ein ganzes Jahr.“", "FALSCH",
     "Nach der Mindestlaufzeit: *jeden Monat kündbar.* Seit Dezember 2021 – auch für alte Verträge.",
     "Telekommunikationsgesetz (TKG)"),
    ("💪", "„Mein Fitnessstudio darf 3 Monate Kündigungsfrist verlangen.“", "FALSCH*",
     "Bei Verträgen ab 1. März 2022: *höchstens 1 Monat.* Bei älteren gelten noch die alten Regeln.",
     "§ 309 Nr. 9 BGB"),
    ("💻", "„Online abgeschlossen? Dann muss ich auch online kündigen können.“", "RICHTIG",
     "Pflicht: ein Button *„Verträge hier kündigen“.* Fehlt er, darfst du *fristlos* kündigen.",
     "§ 312k BGB · gilt auch für alte Verträge"),
    ("🏠", "„Meine Wohnung kann ich einfach per E-Mail kündigen.“", "FALSCH",
     "Nur *auf Papier mit Unterschrift.* E-Mail und WhatsApp zählen nicht. Frist: *3 Monate.*",
     "§ 568 und § 573c BGB"),
]

def scenes(): return [Hook()] + [Round(i + 1, *r) for i, r in enumerate(ROUNDS)] + [Outro()]

# ---------- Bild ----------
class Stage:
    def __init__(s, total):
        g = np.linspace(0, 1, H)[:, None, None]
        arr = (np.array((10, 20, 34)) * (1 - g) + np.array((18, 36, 60)) * g).repeat(W, 1)
        s.base = Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")
        s.b1, s.b2 = blob(YEL, 520, 46), blob((70, 120, 255), 620, 70)
        s.brand, s.total = text("RECHTE IN 60 SEK.", "Bold", 34, MUTED), total
    def frame(s, sc, t, g):
        img = s.base.copy()
        comp(img, s.b1, 260 + 180 * math.sin(g * 0.5) - 520, 560 + 220 * math.cos(g * 0.37) - 520)
        comp(img, s.b2, 820 + 200 * math.cos(g * 0.41) - 620, 1420 + 180 * math.sin(g * 0.29) - 620)
        img.alpha_composite(s.brand, (90, 136))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([90, 196, W - 90, 204], 4, fill=(34, 53, 77, 255))
        d.rounded_rectangle([90, 196, 90 + int((W - 180) * min(1, g / s.total)), 204], 4, fill=YEL)
        fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sc.draw(fg, t)
        if not isinstance(sc, Outro) and t > sc.dur - 0.25:
            a = 1 - ease(k(t, sc.dur - 0.25, 0.25)); fg.putalpha(fg.getchannel("A").point(lambda v: int(v * a)))
        dx = dy = 0; flash = None
        for h, amp, col in sc.hits:
            dt = t - h
            if 0 <= dt < 0.35:
                a = amp * math.exp(-dt * 10); dx += a * math.sin(dt * 90); dy += a * math.cos(dt * 77)
            if 0 <= dt < 0.4: flash = col + (int(80 * (1 - dt / 0.4)),)
        comp(img, fg, dx, dy)
        if flash: img.alpha_composite(Image.new("RGBA", (W, H), flash))
        return img.convert("RGB")

# ---------- Ton ----------
def bp(x, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], "band"); return lfilter(b, a, x)
def lp(x, f): b, a = butter(2, f / (SR / 2)); return lfilter(b, a, x)
def hp(x, f): b, a = butter(2, f / (SR / 2), "high"); return lfilter(b, a, x)
def tt(d): return np.arange(int(d * SR)) / SR
def sweep(f): return np.sin(2 * np.pi * np.cumsum(f) / SR)
rng = np.random.default_rng(7)

def sfx(name):
    if name == "pop":
        t = tt(0.12); return sweep(500 + 5000 * t) * np.exp(-t * 35) * 0.45
    if name == "tick":
        t = tt(0.06); return (np.sin(2 * np.pi * 1800 * t) + 0.5 * np.sin(2 * np.pi * 3600 * t)) * np.exp(-t * 80) * 0.5
    if name == "whoosh":
        t = tt(0.42); return bp(rng.standard_normal(len(t)), 500, 5000) * np.sin(np.pi * t / 0.42) ** 2 * 0.5
    if name == "impact":
        t = tt(0.7)
        return sweep(38 + 90 * np.exp(-t * 16)) * np.exp(-t * 5) * 0.95 + lp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 28) * 0.45
    if name == "buzzer":
        t = tt(0.5); sq = np.sign(np.sin(2 * np.pi * 150 * t)) + np.sign(np.sin(2 * np.pi * 158 * t))
        return lp(sq, 1600) * np.minimum(1, t / 0.01) * np.exp(-t * 3) * 0.22
    if name == "ding":
        t = tt(1.0); return sum(g * np.sin(2 * np.pi * f * t) for f, g in ((1318.5, 1), (1975.5, .6), (2637, .35))) * np.exp(-t * 4.5) * 0.22

def music(T, ducks, start=0.2):
    n = int(T * SR); drums, bass, pad = np.zeros(n), np.zeros(n), np.zeros(n)
    def add(buf, sig, at, g=1.0):
        i = int(at * SR)
        if i < n: j = min(n, i + len(sig)); buf[i:j] += sig[: j - i] * g
    beat = 60 / 112
    t = tt(0.4); kick = sweep(45 + 80 * np.exp(-t * 30)) * np.exp(-t * 8)
    t = tt(0.2); clap = bp(rng.standard_normal(len(t)), 900, 3500) * np.exp(-t * 22)
    t = tt(0.05); hat = hp(rng.standard_normal(len(t)), 7000) * np.exp(-t * 90)
    prog = [(110.0, (220, 261.63, 329.63)), (87.31, (174.61, 220, 261.63)),
            (130.81, (261.63, 329.63, 392)), (98.0, (196, 246.94, 293.66))]
    bar, b = start, 0
    while bar < T:
        root, chord = prog[b % 4]
        for q in range(4):
            at = bar + q * beat
            add(drums, kick, at, 0.9 if q in (0, 2) else 0)
            if q == 2 and b % 2: add(drums, kick, at + beat / 2, 0.6)
            if q in (1, 3): add(drums, clap, at, 0.35)
            for e in (0, 0.5): add(drums, hat, at + e * beat, 0.18 if e else 0.12)
            for e in (0, 0.5):
                t = tt(beat / 2); add(bass, (np.sin(2 * np.pi * root * t) + 0.3 * np.sin(4 * np.pi * root * t)) * np.exp(-t * 5) * np.minimum(1, t / 0.005), at + e * beat, 0.5)
        t = tt(4 * beat); env = np.minimum(1, t / 0.4) * np.minimum(1, (4 * beat - t) / 0.3)
        add(pad, sum(np.sin(2 * np.pi * f * t) + np.sin(2 * np.pi * f * 1.004 * t) for f in chord) * env, bar, 0.03)
        bar += 4 * beat; b += 1
    g = np.ones(n); x = np.arange(n) / SR
    for a, z in ducks: g = np.minimum(g, np.clip(np.maximum(a - x, x - z) / 0.08, 0.15, 1))
    out = drums * g + bass * (0.4 + 0.6 * g) + lp(pad, 2500)
    fade = np.clip((T - x) / 1.0, 0, 1)
    return out * fade * 0.42

def audio(scs, path):
    T = sum(s.dur for s in scs); n = int(T * SR); fx = np.zeros(n); ducks = []; st = 0
    for s in scs:
        for name, at in s.sfx:
            sig = sfx(name); i = int((st + at) * SR); j = min(n, i + len(sig)); fx[i:j] += sig[: j - i]
        if hasattr(s, "duck"): ducks.append((st + s.duck[0], st + s.duck[1]))
        st += s.dur
    mix = np.tanh((music(T, ducks) + fx) * 1.1) / np.tanh(1.1)
    mix = mix / np.abs(mix).max() * 0.92
    wavfile.write(path, SR, (np.stack([mix, mix], 1) * 32767).astype(np.int16))

# ---------- Ausgabe ----------
def ff(args): subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + args, check=True)

def render():
    scs = scenes(); total = sum(s.dur for s in scs); stage = Stage(total); st = 0; parts = []
    for i, sc in enumerate(scs):
        name, tmp = f"{OUT}/v2_s{i}.mp4", f"{OUT}/v2_s{i}.tmp.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                              "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for f in range(round(sc.dur * FPS)):
            p.stdin.write(stage.frame(sc, f / FPS, st + f / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(tmp, name)
        parts.append(name); st += sc.dur
    with open(f"{OUT}/v2_list.txt", "w") as fh: fh.writelines(f"file '{n}'\n" for n in parts)
    audio(scs, f"{OUT}/v2_audio.wav")
    ff(["-f", "concat", "-safe", "0", "-i", f"{OUT}/v2_list.txt", "-i", f"{OUT}/v2_audio.wav", "-map", "0:v", "-map", "1:a",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", f"{OUT}/video1_quiz.mp4"])

def preview(times):
    scs = scenes(); total = sum(s.dur for s in scs); stage = Stage(total)
    shots = []
    for g in times:
        st = 0
        for sc in scs:
            if g < st + sc.dur: shots.append(stage.frame(sc, g - st, g)); break
            st += sc.dur
    s = 0.36; w, h = int(W * s), int(H * s); cols = 4
    sheet = Image.new("RGB", (cols * (w + 10), ((len(shots) + cols - 1) // cols) * (h + 10)), "white")
    for i, im in enumerate(shots): sheet.paste(im.resize((w, h)), ((i % cols) * (w + 10), (i // cols) * (h + 10)))
    sheet.save(f"{OUT}/v2_sheet.jpg", quality=88)
    shots[-1].save(f"{OUT}/v2_full.jpg", quality=92)

if __name__ == "__main__":
    if sys.argv[1] == "render": render()
    else: preview([float(x) for x in sys.argv[2:]])

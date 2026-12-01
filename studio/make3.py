import os, sys, math, random, subprocess
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile
sys.path.insert(0, "/home/claude/rechte60")
from make2 import W, H, FPS, SR, font, k, ease, back, emoji, pill, blob, comp, put, sfx, music, INK, YEL, RED, GRN

OUT = os.environ.get("EP_DIR", "/home/claude/sleep")
WORDS = [(int(s) / 1000, int(e) / 1000, w) for s, e, w in (l.rstrip("\n").split("\t") for l in open(f"{OUT}/words.tsv"))]
END = WORDS[-1][1] + 0.75
PURPLE, ORANGE, MINT = (176, 128, 255), (255, 128, 72), (61, 220, 151)

def T(word, n=1):
    hits = [s for s, e, w in WORDS if w.lower().strip(".,?!") == word.lower()]
    return hits[n - 1]

@lru_cache(None)
def emo(ch, size): return emoji(ch, size)

@lru_cache(None)
def stext(s, weight, size, color=INK, stroke=0):
    f = font(weight, size)
    l, t, r, b = f.getbbox(s, stroke_width=stroke)
    im = Image.new("RGBA", (r + 2 * stroke + 8, b + 2 * stroke + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((stroke + 2, stroke + 2), s, font=f, fill=color, stroke_width=stroke, stroke_fill=(10, 10, 14))
    return im

# ---------- Elemente ----------
class S:
    """Sprite mit Auftritt (pop/slam/none), Leerlauf-Bewegung und Abgang."""
    def __init__(s, img, x, y, t0, t1=None, enter="pop", idle=None, shake=None):
        s.img, s.x, s.y, s.t0, s.t1, s.enter, s.idle, s.shake = img, x, y, t0, t1, enter, idle, shake
    def draw(s, fg, t):
        if t < s.t0: return
        u = t - s.t0; a, sc, x, y, rot = 1.0, 1.0, s.x, s.y, 0
        if s.enter == "pop": sc, a = back(k(u, 0, 0.35)), ease(k(u, 0, 0.1))
        elif s.enter == "slam": sc, a = 2.3 - 1.3 * ease(k(u, 0, 0.18)), ease(k(u, 0, 0.06))
        if s.t1 is not None and t > s.t1:
            o = k(t, s.t1, 0.18); a *= 1 - o; sc *= 1 - 0.4 * o
        if s.idle == "bob": y += 14 * math.sin(u * 4.4)
        elif s.idle == "wobble": rot = 7 * math.sin(u * 3.1)
        elif s.idle == "pulse": sc *= 1 + 0.05 * math.sin(u * 9)
        elif s.idle == "sweep": rot = 22 * math.sin(u * 7); x += 34 * math.sin(u * 7)
        if s.shake and s.shake[0] <= t < s.shake[1]: x += 16 * math.sin(t * 61); y += 10 * math.cos(t * 47); rot += 6 * math.sin(t * 39)
        put(fg, s.img, x, y, sc, a, rot)

class Counter:
    def __init__(s, fmt, v1, x, y, t0, size=170, color=YEL):
        s.fmt, s.v1, s.x, s.y, s.t0, s.size, s.color = fmt, v1, x, y, t0, size, color
    def draw(s, fg, t):
        if t < s.t0: return
        v = round(s.v1 * ease(k(t, s.t0, 0.6)))
        put(fg, stext(s.fmt.format(v), "Black", s.size, s.color, 10), s.x, s.y, 2.0 - 1.0 * ease(k(t, s.t0, 0.18)), ease(k(t, s.t0, 0.06)))

class Meter:
    x0, x1, vmax = 120, 900, 0.12
    def __init__(s, y, t_show, v0, keys, limit_t=None, enter=True):
        s.y, s.t_show, s.v0, s.keys, s.limit_t, s.enter = y, t_show, v0, keys, limit_t, enter
    def draw(s, fg, t):
        if t < s.t_show: return
        a = ease(k(t, s.t_show, 0.25)) if s.enter else 1.0
        v = s.v0
        for tk, vk in s.keys:
            if t > tk: v += (vk - v) * ease(k(t, tk, 0.8))
        over = s.limit_t is not None and t >= s.limit_t and v > 0.08
        col = RED if over else YEL
        d, y, x0, x1 = ImageDraw.Draw(fg), s.y, s.x0, s.x1
        put(fg, stext("BLOOD ALCOHOL", "Black", 40, INK, 6), x0 + 190, y - 50, 1, a)
        d.rounded_rectangle([x0, y, x1, y + 60], 30, fill=(255, 255, 255, int(55 * a)))
        w = int((x1 - x0) * min(1, v / s.vmax))
        if w > 30: d.rounded_rectangle([x0, y, x0 + w, y + 60], 30, fill=col + (int(255 * a),))
        if s.limit_t is not None and t >= s.limit_t:
            la = ease(k(t, s.limit_t, 0.2)); lx = x0 + int((x1 - x0) * 0.08 / s.vmax)
            d.rectangle([lx - 4, y - 22, lx + 4, y + 82], fill=(255, 255, 255, int(255 * la)))
            put(fg, stext("US LIMIT 0.08", "Black", 36, INK, 6), lx, y + 120, back(k(t, s.limit_t, 0.3)), la)
        put(fg, stext(f"{v:.2f}%", "Black", 120, col, 10), 540, y + 230 if s.limit_t else y + 160, 1, a)

class Bars:
    x0, x1 = 120, 900
    def __init__(s, rows): s.rows = rows  # (y, label, color, t_show, t_change, factor, tag)
    def draw(s, fg, t):
        d = ImageDraw.Draw(fg)
        for y, label, col, ts, tc, f, tag in s.rows:
            if t < ts: continue
            a = ease(k(t, ts, 0.25)); frac = 0.5 * (1 + (f - 1) * ease(k(t, tc, 0.7)))
            put(fg, stext(label, "Black", 40, INK, 6), s.x0 + stext(label, "Black", 40, INK, 6).width / 2, y - 48, 1, a)
            d.rounded_rectangle([s.x0, y, s.x1, y + 64], 32, fill=(255, 255, 255, int(50 * a)))
            d.rounded_rectangle([s.x0, y, s.x0 + int((s.x1 - s.x0) * frac), y + 64], 32, fill=col + (int(255 * a),))
            if t >= tc:
                tg = stext(tag, "Black", 76, col, 8)
                put(fg, tg, s.x0 + int((s.x1 - s.x0) * frac) + tg.width / 2 + 16, y + 32, back(k(t, tc, 0.35)), 1)

class Clock:
    def __init__(s, cx, cy, r, t0, t1): s.cx, s.cy, s.r, s.t0, s.t1 = cx, cy, r, t0, t1
    def draw(s, fg, t):
        if not s.t0 <= t < s.t1: return
        d, cx, cy, r = ImageDraw.Draw(fg), s.cx, s.cy, s.r
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(246, 241, 230, 255), outline=(20, 20, 30, 255), width=14)
        for i in range(12):
            an = math.radians(i * 30); ro, ri = r - 26, r - (56 if i % 3 == 0 else 40)
            d.line([cx + ri * math.sin(an), cy - ri * math.cos(an), cx + ro * math.sin(an), cy - ro * math.cos(an)], fill=(20, 20, 30, 255), width=8)
        for ang, ln, wd, col in ((t * 720, r * 0.78, 10, (20, 20, 30)), (t * 60, r * 0.5, 16, (20, 20, 30)), (t * 2160, r * 0.82, 4, RED)):
            an = math.radians(ang); d.line([cx, cy, cx + ln * math.sin(an), cy - ln * math.cos(an)], fill=col + (255,), width=wd)
        d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=RED + (255,))

class Particles:
    def __init__(s, cx, cy, t0, t_more, n=22, more=14):
        rnd = random.Random(3); s.cx, s.cy, s.t0, s.t_more = cx, cy, t0, t_more
        s.p = [(rnd.uniform(0, 6.28), rnd.uniform(170, 300), rnd.uniform(8, 15), rnd.uniform(0.2, 0.6), i >= n) for i in range(n + more)]
    def draw(s, fg, t):
        d = ImageDraw.Draw(fg)
        for i, (ph, rad, sz, sp, extra) in enumerate(s.p):
            t0 = (s.t_more + 0.04 * (i - 22)) if extra else s.t0 + 0.05 * i
            if t < t0: continue
            g = back(k(t, t0, 0.3)); r = sz * g; an = ph + sp * t
            x, y = s.cx + rad * math.cos(an), s.cy + 0.8 * rad * math.sin(an)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(PURPLE if not extra else (255, 96, 140)) + (230,))

class Rain:
    def __init__(s, t0, t1, chars="🍟🍪🍩🍫🍕"):
        rnd = random.Random(5); s.t0, s.t1 = t0, t1
        s.d = [(chars[i % len(chars)], rnd.uniform(80, 900), t0 + i * 0.07, rnd.uniform(900, 1400), rnd.uniform(-200, 200), rnd.choice((120, 140, 160))) for i in range(22)]
    def draw(s, fg, t):
        if t >= s.t1: return
        for ch, x, ts, v, spin, size in s.d:
            if t < ts: continue
            u = t - ts; put(fg, emo(ch, size), x, -120 + v * u, 1, 1, rot=spin * u)

class Syringe:
    def __init__(s, t_in, t_hit): s.t_in, s.t_hit, s.img = t_in, t_hit, emo("💉", 190)
    def draw(s, fg, t):
        if t < s.t_in: return
        if t < s.t_hit:
            p = ease(k(t, s.t_in, s.t_hit - s.t_in)); x, y, rot = -100 + 480 * p, 900 - 180 * p, -35
        else:
            p = ease(k(t, s.t_hit, 0.5)); x, y, rot = 380 - 230 * p, 720 + 240 * p, -35 + 400 * p
        put(fg, s.img, x, y, 1, 1, rot)

class Glow:
    def __init__(s, cx, cy, t0, t1, color=(255, 50, 70)): s.img, s.cx, s.cy, s.t0, s.t1 = blob(color, 380, 150), cx, cy, t0, t1
    def draw(s, fg, t):
        if s.t0 <= t < s.t1: put(fg, s.img, s.cx, s.cy, 1 + 0.12 * math.sin(t * 9), 0.6 + 0.4 * abs(math.sin(t * 4.5)))

def P(s, t0, t1=None, y=330, size=40, bg=YEL, fg=(13, 27, 42)):
    return S(pill(s, size, bg, fg), 540, y, t0, t1)

# ---------- Szenen ----------
class Scene:
    def __init__(s, t0, t1, top, bot, accent, items, hits=(), fx=(), stars=False):
        s.t0, s.t1, s.items, s.hits, s.fx, s.stars = t0, t1, items, list(hits), list(fx), stars
        g = np.linspace(0, 1, H)[:, None, None]
        s.bg = Image.fromarray((np.array(top) * (1 - g) + np.array(bot) * g).repeat(W, 1).astype(np.uint8), "RGB")
        s.blob = blob(accent, 560, 70)

def scenes():
    t = T; sl5 = t("sleep", 5)
    return [
        Scene(0, 4.0, (16, 14, 44), (52, 32, 96), (120, 90, 255), [
            S(stext("1 NIGHT", "Black", 140, INK, 9), 540, 330, 0, enter="none"),
            S(stext("NO SLEEP", "Black", 160, YEL, 10), 540, 490, 0.25, enter="slam"),
            Clock(540, 790, 200, 0, 9), S(emo("🥱", 230), 730, 930, 0.6, idle="bob")],
            hits=[(0.43, 16, YEL)], fx=[("impact", 0.25), ("pop", 0.6)], stars=True),
        Scene(4.0, 12.2, (44, 22, 8), (110, 58, 14), (255, 170, 40), [
            S(emo("⏰", 130), 170, 330, 4.0, idle="wobble"),
            S(stext("HOUR 17", "Black", 150, YEL, 10), 610, 330, 4.0, enter="slam"),
            S(emo("🍺", 290), 540, 610, t("blood"), t1=t("tipsy"), idle="wobble"),
            S(emo("🥴", 310), 540, 610, t("tipsy"), idle="wobble"),
            Meter(870, t("blood"), 0, [(t("0.05"), 0.05)])],
            hits=[(4.18, 10, YEL)], fx=[("whoosh", 3.85), ("impact", 4.0), ("pop", t("blood")), ("impact", t("0.05")), ("pop", t("tipsy"))]),
        Scene(12.2, 20.7, (60, 18, 10), (130, 40, 20), (255, 90, 40), [
            S(emo("⏰", 130), 170, 330, 12.2, idle="wobble"),
            S(stext("HOUR 24", "Black", 150, YEL, 10), 610, 330, 12.2, enter="slam"),
            S(emo("🥴", 310), 540, 600, 12.2, t1=t("that's", 2), enter="none", idle="wobble"),
            S(emo("🚗", 300), 540, 600, t("that's", 2), t1=t("completely"), idle="bob"),
            S(emo("❌", 170), 660, 680, t("legal"), t1=t("completely")),
            S(emo("😴", 310), 540, 600, t("completely"), idle="bob"),
            Meter(850, 12.2, 0.05, [(t("0.10"), 0.10)], limit_t=t("that's", 2), enter=False)],
            hits=[(12.38, 10, YEL), (t("0.10") + 0.5, 18, RED)],
            fx=[("whoosh", 12.05), ("impact", 12.2), ("impact", t("0.10") + 0.5), ("buzzer", t("legal")), ("pop", t("completely"))]),
        Scene(20.7, 33.5, (52, 6, 18), (128, 18, 40), (255, 40, 80), [
            Glow(540, 640, 20.7, t("no")),
            S(emo("🧠", 360), 540, 640, 20.7, t1=t("no"), idle="pulse", shake=(t("going"), t("going") + 1.2)),
            S(emo("🚨", 150), 260, 450, t("alarm"), t1=t("no"), idle="wobble"),
            P("UC BERKELEY STUDY", t("berkeley")),
            Counter("+{}%", 60, 540, 980, t("60%")),
            S(emo("🤯", 380), 540, 640, t("no"), idle="wobble")],
            hits=[(t("wild"), 16, RED), (t("60%") + 0.18, 14, YEL)],
            fx=[("whoosh", 20.55), ("pop", 20.75), ("buzzer", t("alarm")), ("impact", t("wild")), ("pop", t("berkeley")), ("impact", t("60%")), ("pop", t("no"))]),
        Scene(33.5, 45.4, (6, 30, 38), (14, 74, 78), (40, 220, 200), [
            P("NIGHT SHIFT", 33.5, t1=t("nih")),
            Particles(540, 640, t("protein"), t("5%")),
            S(emo("🧠", 300), 540, 640, 33.6, idle="bob"),
            S(emo("🌙", 130), 790, 460, 33.8, idle="wobble"),
            S(emo("🧹", 210), 830, 800, t("cleans"), idle="sweep"),
            S(pill("β-AMYLOID", 38, PURPLE, (13, 27, 42)), 300, 900, t("beta")),
            P("NIH STUDY", t("nih")),
            Counter("+{}%", 5, 540, 1030, t("5%"), size=150, color=(255, 96, 140))],
            hits=[(t("5%") + 0.15, 10, (255, 96, 140))],
            fx=[("whoosh", 33.35), ("pop", 33.8), ("pop", t("cleans")), ("pop", t("beta")), ("pop", t("nih")), ("impact", t("5%"))], stars=True),
        Scene(45.4, 57.9, (70, 20, 40), (150, 64, 40), (255, 150, 60), [
            S(emo("🍔", 260), 540, 560, 45.5, t1=t("hello"), idle="wobble"),
            P("4H SLEEP × 2 NIGHTS", t("cut"), t1=t("hello")),
            Bars([(820, "GHRELIN · HUNGER", ORANGE, t("ghrelin"), t("28%"), 1.28, "+28%"),
                  (980, "LEPTIN · I'M FULL", MINT, t("leptin"), t("18%"), 0.82, "−18%")]),
            S(emo("🤤", 330), 540, 560, t("hello"), idle="bob"),
            Rain(t("hello"), 57.9)],
            hits=[(t("28%"), 8, ORANGE), (t("18%"), 8, MINT)],
            fx=[("whoosh", 45.25), ("pop", 45.5), ("pop", t("cut")), ("pop", t("ghrelin")), ("impact", t("28%")), ("pop", t("leptin")),
                ("impact", t("18%")), ("pop", t("hello")), ("pop", t("hello") + 0.3), ("pop", t("hello") + 0.6)]),
        Scene(57.9, 63.9, (40, 8, 40), (100, 20, 64), (255, 60, 140), [
            P("BLOOD SUGAR", 57.9, t1=t("just", 2)),
            P("1 NIGHT · 4H SLEEP", t("just", 2)),
            S(emo("🩸", 290), 540, 620, 58.0, idle="bob"),
            S(emo("🍬", 140), 770, 470, 58.4, idle="wobble"),
            Syringe(t("healthy"), t("resist")),
            S(emo("🚫", 150), 150, 960, t("insulin")),
            S(stext("INSULIN RESISTANCE", "Black", 78, RED, 9), 540, 1060, t("resist"), enter="slam")],
            hits=[(t("resist") + 0.18, 14, RED)],
            fx=[("whoosh", 57.75), ("pop", 58.0), ("pop", t("just", 2)), ("whoosh", t("healthy")), ("impact", t("resist")), ("buzzer", t("insulin"))]),
        Scene(63.9, END, (10, 18, 50), (30, 50, 110), (90, 140, 255), [
            S(stext("THE FIX:", "Black", 120, INK, 9), 540, 330, 63.9, enter="slam"),
            S(emo("😑", 320), 540, 620, 64.0, t1=sl5, idle="wobble"),
            S(emo("😴", 340), 540, 620, sl5, idle="bob"),
            S(stext("SLEEP.", "Black", 220, YEL, 12), 540, 900, sl5, enter="slam"),
            S(pill("FOLLOW FOR MORE", 46), 540, 1090, t("follow"), idle="pulse")],
            hits=[(64.08, 8, INK), (sl5 + 0.18, 16, YEL)],
            fx=[("whoosh", 63.75), ("impact", 63.9), ("impact", sl5), ("ding", sl5), ("pop", t("follow"))], stars=True),
    ]

# ---------- Untertitel ----------
KEY = set("sleep sleepless brain alcohol tipsy nothing legal limit sober tired amygdala wild berkeley disturbing shift waste "
          "protein beta amyloid alzheimer's nih hunger ghrelin leptin full chips cookies blood sugar insulin fix follow".split())
def chunks():
    out, cur = [], []
    for wd in WORDS:
        cur.append(wd)
        if len(cur) >= 3 or wd[2][-1] in ".,?!" or sum(len(x[2]) for x in cur) >= 14:
            out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for i, c in enumerate(out):
        nxt = out[i + 1][0][0] if i + 1 < len(out) else END
        res.append((c[0][0], min(nxt, c[-1][1] + 0.45), c))
    return res
CHUNKS = chunks()

def caption(img, t):
    for s, e, ws in CHUNKS:
        if s <= t < e: break
    else: return
    tiles = []
    for ws_, we, w in ws:
        clean = w.rstrip(".,").upper()
        hot = any(ch.isdigit() for ch in w) or w.lower().strip(".,?!") in KEY
        tiles.append((stext(clean, "Black", 80, YEL if hot else INK, 9), ws_ <= t < we + 0.05))
    gap, maxw = -6, 940
    lines, cur, cw = [], [], 0
    for tl in tiles:
        if cur and cw + tl[0].width > maxw: lines.append(cur); cur, cw = [], 0
        cur.append(tl); cw += tl[0].width + gap
    lines.append(cur)
    pop = 0.86 + 0.14 * ease(k(t, s, 0.1))
    for li, ln in enumerate(lines):
        x = 540 - (sum(tl.width for tl, _ in ln) + gap * (len(ln) - 1)) / 2
        y = 1250 + (li - (len(lines) - 1) / 2) * 96
        for tl, active in ln:
            put(img, tl, x + tl.width / 2, y, pop * (1.12 if active else 1.0)); x += tl.width + gap

# ---------- Bild ----------
rs = random.Random(9)
STARS = [(rs.uniform(0, W), rs.uniform(0, H * 0.75), rs.uniform(1.5, 4), rs.uniform(0, 6.28)) for _ in range(70)]
VIG = None
def vignette():
    yy, xx = np.mgrid[0:H, 0:W]; d = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2))
    a = (np.clip(d - 0.65, 0, 1) * 230).clip(0, 160).astype(np.uint8)
    arr = np.zeros((H, W, 4), np.uint8); arr[..., 3] = a
    return Image.fromarray(arr, "RGBA")

def frame(sc, prev, t):
    global VIG
    if VIG is None: VIG = vignette()
    bg = sc.bg if prev is None or t - sc.t0 >= 0.3 else Image.blend(prev.bg, sc.bg, ease(k(t, sc.t0, 0.3)))
    img = bg.convert("RGBA")
    comp(img, sc.blob, 300 + 200 * math.sin(t * 0.6) - 560, 600 + 220 * math.cos(t * 0.45) - 560)
    comp(img, sc.blob, 800 + 180 * math.cos(t * 0.5) - 560, 1350 + 200 * math.sin(t * 0.35) - 560)
    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if sc.stars:
        d = ImageDraw.Draw(fg)
        for x, y, r, ph in STARS:
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, int(110 + 100 * math.sin(ph + t * 3))))
    for it in sc.items: it.draw(fg, t)
    if t > sc.t1 - 0.12 and sc.t1 < END:
        a = 1 - k(t, sc.t1 - 0.12, 0.12); fg.putalpha(fg.getchannel("A").point(lambda v: int(v * a)))
    dx = dy = 0; flash = None
    for h, amp, col in sc.hits:
        dt = t - h
        if 0 <= dt < 0.35: a = amp * math.exp(-dt * 10); dx += a * math.sin(dt * 90); dy += a * math.cos(dt * 77)
        if 0 <= dt < 0.35: flash = col + (int(70 * (1 - dt / 0.35)),)
    comp(img, fg, dx, dy)
    caption(img, t)
    if flash: img.alpha_composite(Image.new("RGBA", (W, H), flash))
    img.alpha_composite(VIG)
    return img.convert("RGB")

def at(scs, t):
    for i, sc in enumerate(scs):
        if t < sc.t1 or i == len(scs) - 1: return sc, (scs[i - 1] if i else None)

# ---------- Ausgabe ----------
def ff(args): subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + args, check=True)

def render_audio(scs):
    n = int(END * SR); fx = np.zeros(n)
    for sc in scs:
        for name, tt in sc.fx:
            sig = sfx(name); i = int(tt * SR); j = min(n, i + len(sig)); fx[i:j] += sig[: j - i]
    bed = music(END, [], start=0.0) * 0.16 + fx * 0.28
    bed = np.clip(bed, -0.99, 0.99)
    wavfile.write(f"{OUT}/bed.wav", SR, (np.stack([bed, bed], 1) * 32767).astype(np.int16))

def render():
    scs = scenes(); parts = []; nframes = round(END * FPS); f = 0
    for i, sc in enumerate(scs):
        f1 = round(sc.t1 * FPS) if i < len(scs) - 1 else nframes
        name, tmp = f"{OUT}/p{i}.mp4", f"{OUT}/p{i}.tmp.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                              "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        prev = scs[i - 1] if i else None
        while f < f1:
            p.stdin.write(frame(sc, prev, f / FPS).tobytes()); f += 1
        p.stdin.close()
        if p.wait() == 0: os.replace(tmp, name)
        parts.append(name)
    with open(f"{OUT}/list.txt", "w") as fh: fh.writelines(f"file '{n}'\n" for n in parts)
    mux(scs)

def mux(scs):
    render_audio(scs)
    ff(["-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-i", f"{OUT}/voice.wav", "-i", f"{OUT}/bed.wav",
        "-filter_complex", "[1:a]aresample=44100,aformat=channel_layouts=stereo,volume=1.0[v];[v][2:a]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{END:.2f}", "-movflags", "+faststart",
        f"{OUT}/sleep_facts.mp4"])

def preview(times):
    scs = scenes(); shots = []
    for t in times:
        sc, prev = at(scs, t); shots.append(frame(sc, prev, t))
    s = 0.3; w, h = int(W * s), int(H * s); cols = 5
    sheet = Image.new("RGB", (cols * (w + 8), ((len(shots) + cols - 1) // cols) * (h + 8)), "white")
    for i, im in enumerate(shots): sheet.paste(im.resize((w, h)), ((i % cols) * (w + 8), (i // cols) * (h + 8)))
    sheet.save(f"{OUT}/sheet.jpg", quality=88)

if __name__ == "__main__":
    if sys.argv[1] == "render": render()
    elif sys.argv[1] == "audio": mux(scenes())
    else: preview([float(x) for x in sys.argv[2:]])

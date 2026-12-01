import os, sys, math, random, subprocess
from multiprocessing import Pool
import numpy as np
from PIL import Image
from scipy.io import wavfile
sys.path.insert(0, "/home/claude/toon"); sys.path.insert(0, "/home/claude/sleep"); sys.path.insert(0, "/home/claude/rechte60")
from toon import *
import make3
from make2 import sfx, music, SR

OUT = "/home/claude/toon"
T, END, FPS = make3.T, make3.END, 30
sr_, vo = wavfile.read("/home/claude/sleep/voice.wav"); vo = vo.astype(float) / 32768
hop = sr_ // FPS
ENV = np.array([np.sqrt((vo[i * hop:(i + 1) * hop] ** 2).mean() + 1e-12) for i in range(int(len(vo) / hop) + 2)])
ENV = np.nan_to_num(ENV); ENV = np.clip(ENV / np.percentile(ENV, 95) * 1.25 - 0.12, 0, 1)
ENV = np.convolve(ENV, [0.25, 0.5, 0.25], "same")
def talk(t): i = int(t * FPS); return float(ENV[i]) if i < len(ENV) else 0.0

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

# ---------- Szenen ----------
def s_bed(t, t0, sleeping=False):
    u = t - t0
    o = bgr("#151036", "#2c2066", "bed") + stars(t, 26, ymax=700, op=0.6)
    o += window_night(t, 640, 430, 300, 300) + G(clock(100, t, 0.3 if sleeping else 1.6, 3), 230, 560)
    o += bed_back() + '<circle cx="540" cy="860" r="360" fill="url(#glowB)" opacity="0.8"/>' * (not sleeping)
    if sleeping:
        o += brainy(540, 850, 0.86, t, eyes="closed", mouth_="smile", arms=((10, 0), (-10, 0)), rot=4 * math.sin(t * 1.5), legs=False, squash=0.02 * math.sin(t * 2.4))
        o += G(nightcap(), 540, 850, 0.86) + zzz(t, 700, 700, 1.2)
    else:
        o += brainy(540, 850, 0.86, t, eyes="tired", red=True, bags=True, mouth_="flat", talk=talk(t), look=(0.6, 0.5),
                    arms=((25, 20), (-58, -26)), props={"R": phone()}, legs=False)
        o += '<ellipse cx="560" cy="800" rx="190" ry="150" fill="#9fe6ff" opacity="0.13"/>'
    o += bed_front(t)
    if not sleeping:
        return cam(o, 1 + 0.22 * ease(k(t, 1.7, 1.8)), 540, 820) + TXT("1 NIGHT", 540, 200, t, -1, 120) + TXT("NO SLEEP", 540, 330, t, 0.25, 140, YEL)
    o += TXT("SLEEP.", 540, 300, t, T("sleep", 5), 200, YEL)
    if t >= T("follow"): o += pill("FOLLOW FOR MORE", 540, 1110, 46, s_=pop(t, T("follow")) * (1 + 0.04 * math.sin(t * 7)))
    return o

def s_hour17(t, t0):
    o = bgr("#3b1d08", "#9a5212", "h17") + '<circle cx="540" cy="700" r="460" fill="url(#glowY)" opacity="0.45"/>'
    o += G(clock(46, t, 2, 5), 300, 250, pop(t, t0)) + P("17 HOURS AWAKE", 590, 250, t, t0, 46)
    tb = T("blood")
    xL = 540 + (-240) * ease(k(t, tb - 0.3, 0.4))
    o += brainy(xL, 640, 0.75 if t >= tb - 0.3 else 0.9, t, eyes="tired", bags=True, mouth_="flat", talk=talk(t), rot=5 * math.sin(t * 2.2), arms=((25, 10), (-25, 0)))
    if t >= tb:
        o += G(text("=", 0, 0, 170, "#fff"), 540, 700, pop(t, tb))
        o += brainy(790, 640, 0.75 * pop(t, tb + 0.1), t, eyes="spiral", mouth_="grin", rot=8 * math.sin(t * 3), arms=((30, 0), (-85, -40)), props={"R": beer(0.8)}, blink_off=1)
        v = 0.05 * ease(k(t, T("0.05"), 0.8))
        o += G(meter(120, 1000, 840, v), 0, 0, op=fade(t, tb))
        o += G(text(f"{v:.2f}%", 0, 0, 110, YEL), 540, 1160, 1 + 0.25 * (1 - ease(k(t, T("0.05"), 0.3))) * (t >= T("0.05")), op=fade(t, tb))
    return o

def s_tipsy(t, t0):
    o = bgr("#46200a", "#a85a18", "tip") + '<circle cx="540" cy="700" r="460" fill="url(#glowY)" opacity="0.4"/>'
    o += brainy(540, 640, 1.0, t, eyes="spiral", mouth_="wavy", talk=talk(t) * 0.6, rot=9 * math.sin(t * 2.6), arms=((40, 20), (-60, -30)),
                props={"R": beer(0.0) if t >= T("nothing") - 0.6 else None})
    for i in range(4):
        p = ((t - t0) * 0.7 + i / 4) % 1
        o += f'<circle cx="{f(640 + 60*p + 20*math.sin(p*9))}" cy="{f(620 - 380*p)}" r="{f(16 + 22*p)}" fill="#fff" fill-opacity="0.25" stroke="#fff" stroke-width="4" opacity="{math.sin(p*math.pi):.2f}"/>'
    o += P("HIC!", 330, 380, t, t0 + 0.4, 50, "#fff")
    o += P("0 DRINKS", 540, 1110, t, T("on") + 0.1, 52, MINT)
    return o

def s_hour24(t, t0):
    o = bgr("#4a1208", "#b2381a", "h24") + '<circle cx="540" cy="650" r="460" fill="url(#glowR)" opacity="0.35"/>'
    o += G(clock(46, t, 3, 0), 300, 250, pop(t, t0)) + P("24 HOURS AWAKE", 590, 250, t, t0, 46)
    o += brainy(540, 600, 0.85, t, eyes="spiral", mouth_="wavy", rot=7 * math.sin(t * 2), arms=((50, 30), (-50, -30)))
    o += sparks(t, 540, 450, 170, 4)
    v = 0.05 + 0.05 * ease(k(t, T("0.10"), 0.8))
    o += meter(120, 1000, 840, v, limit=0.08)
    o += G(text(f"{v:.2f}%", 0, 0, 110, RED if v > 0.08 else YEL), 540, 1235, 1 + 0.3 * (1 - ease(k(t, T("0.10"), 0.3))) * (t >= T("0.10")))
    return o

def s_drive(t, t0):
    u = t - t0
    o = bgr("#26315e", "#e27a5a", "drv") + '<circle cx="800" cy="620" r="120" fill="#ffd38a" opacity="0.9"/>'
    o += '<path d="M0,760 Q270,690 540,740 Q810,790 1080,720 L1080,960 L0,960Z" fill="#3a2f6a"/>'
    o += '<rect x="0" y="940" width="1080" height="320" fill="#3b3b52"/><rect x="0" y="940" width="1080" height="14" fill="#2a2a3a"/>'
    for i in range(6):
        x = (i * 240 - (u * 700) % 240)
        o += f'<rect x="{f(x)}" y="1090" width="140" height="18" rx="9" fill="{YEL}"/>'
    o += G(f'<rect x="-10" y="0" width="20" height="300" fill="#9aa7c2" stroke="{OL}" stroke-width="6"/>'
           + sign_text("LIMIT 0.08", 0, -10, 300, 130, "#fff", OL, 50), 880, 640, pop(t, t0 + 0.1))
    sw = 50 * math.sin(u * 3.2)
    head = brainy(0, 0, 0.36, t, eyes="spiral", mouth_="wavy", legs=False, arms=((30, 0), (-30, 0)))
    o += G(G(head, 30, -92) + car(t), 430 + sw, 960, 1.0, rot=3 * math.sin(u * 3.2))
    o += P("YOU: 0.10", 430 + sw, 700, t, T("over"), 56, RED, "#fff")
    if t >= T("legal"): o += G(stamp("OVER THE LIMIT", RED, 62), 540, 330, slam(t, T("legal")), rot=-5)
    return o

def s_sober(t, t0):
    o = bgr("#1f2a55", "#4a5fa8", "sob")
    yawn = t >= T("tired") - 0.3
    o += brainy(540, 640, 1.0, t, eyes="sleepy" if yawn else "tired", bags=True, mouth_="yawn" if yawn else "flat",
                talk=0 if yawn else talk(t), arms=((20, 10), (-70, -30)), props={"R": coffee()})
    if t >= T("sober"): o += G(G(stamp("SOBER", MINT, 70), 0, 0) + G(check(), 180, 0), 270, 1110, slam(t, T("sober")), rot=-8)
    if t >= T("just", 1): o += G(stamp("JUST TIRED", BLUE, 56), 780, 1110, pop(t, T("just", 1)), rot=6)
    if yawn: o += zzz(t, 720, 440)
    return o

def brain_inside(key, top, bot, glow=None):
    o = bgr(top, bot, key)
    o += f'<path d="{blobpath(470, 380)}" transform="translate(540,720)" fill="#ffb7cc" stroke="{OL}" stroke-width="14"/>'
    for d in FOLDS[:6]: o += f'<path d="{d}" transform="translate(540,720) scale(2.4)" fill="none" stroke="#f08db0" stroke-width="5" stroke-linecap="round"/>'
    o += f'<path d="{blobpath(300, 200, 6, 0.06)}" transform="translate(540,820)" fill="#c94a7a" stroke="{OL}" stroke-width="10"/>'
    if glow: o += f'<circle cx="540" cy="820" r="320" fill="url(#{glow})"/>'
    return o

def s_amyg(t, t0):
    wild = ease(k(t, T("going"), 0.3))
    o = brain_inside("amy", "#3a0614", "#8a1530", "glowR" if wild and int(t * 8) % 2 else None)
    o += P("EMOTIONAL ALARM", 540, 230, t, T("emotional"), 46, RED, "#fff")
    if t >= T("emotional"): o += G(amygdala(t, wild), 540, 820, pop(t, T("emotional")) * 1.3)
    o += P("AMYGDALA", 540, 1170, t, T("amygdala"), 52)
    return o

def s_study(t, t0):
    o = bgr("#2a0a30", "#6a1a5e", "std")
    o += P("UC BERKELEY STUDY", 540, 220, t, T("berkeley"), 44)
    o += G(monitor(G(spider(t), 0, -10, 1.2)), 540, 500, pop(t, T("after")) * 0.85)
    base = 1180; a = ease(k(t, T("reacted"), 1.0))
    for x, h, col, lab, wild in ((330, 230, BLUE, "SLEPT", 0), (750, 230 * (1 + 0.6 * a), RED, "NO SLEEP", a)):
        if t >= T("after"):
            o += f'<rect x="{x-90}" y="{f(base-h)}" width="180" height="{f(h)}" rx="22" fill="{col}" stroke="{OL}" stroke-width="9"/>'
            o += text(lab, x, base + 48, 40, "#fff")
            o += G(amygdala(t, wild), x, base - h - 70, 0.55)
    if t >= T("60%"): o += G(text("+60%", 0, 0, 96, YEL), 560, 840, slam(t, T("60%")), op=fade(t, T("60%"), 0.06))
    return o

def s_bigdeal(t, t0):
    o = bgr("#5a0a12", "#c0262e", "big")
    for i in range(5):
        p = ((t - t0) * 0.9 + i / 5) % 1
        o += f'<circle cx="{f(420 + i*60 + 20*math.sin(p*6))}" cy="{f(480 - 260*p)}" r="{f(30 + 40*p)}" fill="#fff" opacity="{0.55*math.sin(p*math.pi):.2f}"/>'
    o += brainy(540, 660, 1.0, t, eyes="wide", brows="angry", mouth_="scream", arms=((140, 20), (-140, -20)), rot=3 * math.sin(t * 30), blink_off=1)
    o += '<ellipse cx="840" cy="1060" rx="46" ry="14" fill="#6b3b1e" stroke="#1d1340" stroke-width="5"/>'
    o += P("TINY SPILL", 820, 1140, t, t0 + 0.3, 34, "#fff")
    o += TXT("BIG DEAL?!", 540, 250, t, T("big"), 130, YEL)
    return o

GUNK = [(260, 1060, 0.0), (420, 1100, 1.3), (640, 1080, 2.1), (820, 1110, 3.3), (360, 980, 4.1), (720, 990, 5.2), (540, 1040, 0.7)]
def s_shift(t, t0):
    o = brain_inside("sh", "#06222b", "#0f4f56")
    o += stars(t, 20, ymax=320, op=0.7) + G('<circle r="44" fill="#fff5c4" stroke="#1d1340" stroke-width="6"/><circle cx="18" cy="-12" r="38" fill="#0b2f38"/>', 330, 230, pop(t, t0))
    o += P("NIGHT SHIFT", 600, 230, t, t0, 46)
    tc = T("cleans"); n_left = len(GUNK) - int(clamp((t - tc) / 1.2) * 4)
    for i, (x, y, ph) in enumerate(GUNK[:max(3, n_left)]): o += G(gunk(t, ph, eyes=False), x, y, 0.8)
    o += G(bin_(), 900, 1000, pop(t, tc))
    o += G(janitor(t, True), 350 + 40 * math.sin(t * 1.5), 980, 1.25) + G(janitor(t, True, ph=1.5), 700 + 30 * math.sin(t * 1.3 + 1), 960, 1.25)
    return o

def s_amyloid(t, t0):
    o = brain_inside("am", "#140a2e", "#3a1a6a")
    o += G(gunk(t, 0.4), 540, 760, 2.6 * pop(t, t0 + 0.05))
    for i, (x, y) in enumerate(((260, 620), (820, 640), (300, 950), (800, 960))): o += G(gunk(t, i, eyes=False), x, y, 0.9 * pop(t, t0 + 0.2 + 0.1 * i))
    o += P("β-AMYLOID", 540, 300, t, T("beta"), 60, PURPLE, OL)
    o += P("LINKED TO ALZHEIMER'S", 540, 1170, t, T("linked"), 40, "#fff")
    return o

def s_nih(t, t0):
    o = brain_inside("nih", "#06222b", "#0f4f56")
    o += P("NIH STUDY", 540, 230, t, T("nih"), 46)
    more = ease(k(t, T("sleepless", 2), 2.2))
    r = random.Random(4)
    for i in range(7 + int(9 * more)):
        x, y = r.uniform(200, 880), r.uniform(950, 1120)
        o += G(gunk(t, i * 0.7, eyes=i < 3), x, y, 0.75 * (pop(t, T("sleepless", 2) + (i - 7) * 0.2) if i >= 7 else 1))
    o += G(janitor(t, False, asleep=True), 330, 900, 1.25) + zzz(t, 380, 760, 0.8)
    o += G(janitor(t, False, asleep=True, ph=1), 760, 880, 1.25) + zzz(t + 0.5, 810, 740, 0.8)
    if t >= T("5%"): o += G(text("+5%", 0, 0, 150, "#ff7aa8"), 540, 560, slam(t, T("5%")), op=fade(t, T("5%"), 0.06))
    return o

def s_hunger(t, t0):
    o = bgr("#4a1430", "#b8502a", "hun")
    o += brainy(320, 700, 0.85, t, eyes="wide", mouth_="open" if talk(t) < 0.1 else "smile", talk=talk(t), look=(1, 0), arms=((30, 10), (-30, 0)))
    for i, y in enumerate((520, 800)):
        tt = T("cut") + 0.4 * i
        if t >= tt:
            card = (f'<rect x="-170" y="-110" width="340" height="220" rx="28" fill="#2c2066" stroke="{OL}" stroke-width="9"/>'
                    + G('<circle r="34" fill="#fff5c4" stroke="#1d1340" stroke-width="6"/><circle cx="14" cy="-10" r="30" fill="#2c2066"/>', -100, -40)
                    + text(f"NIGHT {i+1}", 40, -44, 40, "#fff", stroke=None) + text("4H", 0, 46, 90, YEL, stroke=None))
            o += G(card, 790, y, pop(t, tt))
    return o

def s_hormones(t, t0):
    o = bgr("#3a1430", "#a8402a", "hor")
    g = 1 + 0.28 * ease(k(t, T("28%"), 0.6))
    if t >= T("hunger", 2) - 0.2:
        o += G(hormone(t, ORANGE, "angry", "scream" if int(t * 3) % 2 else "open"), 300, 760, g * 0.95 * pop(t, T("hunger", 2) - 0.2))
        o += G(megaphone(), 300 + 150 * g, 720, g * pop(t, T("hunger", 2)))
        o += G(text("EAT!", 0, 0, 90, YEL), 420 + 150 * g, 560, 1 + 0.12 * math.sin(t * 16), op=fade(t, T("ghrelin")))
        o += P("GHRELIN · HUNGER", 300, 1140, t, T("ghrelin"), 38, ORANGE, OL)
        if t >= T("28%"): o += G(text("+28%", 0, 0, 110, ORANGE), 300, 400, slam(t, T("28%")), op=fade(t, T("28%"), 0.06))
    if t >= T("leptin"):
        l = 1 - 0.18 * ease(k(t, T("18%"), 0.6))
        o += G(hormone(t, MINT, "open", "frown"), 790, 820, l * 0.85 * pop(t, T("leptin")))
        o += G(board("I'M FULL", 40), 790 + 140 * l, 790, l * 1.15 * pop(t, T("full")))
        o += P("LEPTIN · I'M FULL", 790, 1140, t, T("leptin"), 38, MINT, OL)
        if t >= T("18%"): o += G(text("−18%", 0, 0, 110, MINT), 790, 400, slam(t, T("18%")), op=fade(t, T("18%"), 0.06))
    return o

def s_snacks(t, t0):
    o = bgr("#5a1a3a", "#d0603a", "snk")
    r = random.Random(8)
    for i in range(16):
        x, sp, ph = r.uniform(80, 1000), r.uniform(700, 1100), r.uniform(0, 1)
        y = -100 + ((t - t0) * sp + ph * 1600) % 1900
        o += G(cookie(40) if i % 2 else chips(), x, y, 0.55 if i % 2 == 0 else 1, rot=(t * 120 + i * 40) % 360)
    o += brainy(540, 680, 1.05, t, eyes="happy", mouth_="grin", talk=0, arms=((60, 20), (-60, -20)), props={"L": G(chips(), 0, -30, 0.9), "R": cookie(46)})
    return o

def s_blood(t, t0):
    u = t - t0
    o = bgr("#4a0818", "#9a1838", "bld")
    o += '<path d="M0,420 Q540,360 1080,420 L1080,1240 Q540,1300 0,1240Z" fill="#c8243f" opacity="0.5"/>'
    r = random.Random(2)
    for i in range(9):
        x = (r.uniform(0, 1400) + u * r.uniform(90, 160)) % 1400 - 160; y = r.uniform(460, 1200)
        o += G(rbc(r.uniform(40, 60)), x, y, 1, rot=r.uniform(-30, 30) + u * 20)
    ti, tr = T("healthy"), T("resist")
    o += G(cell_house(flash=1.0 if t >= tr and int(t * 6) % 2 else 0), 720, 760, 0.95 * pop(t, T("just", 2) - 0.2))
    nc = 3 + int(5 * ease(k(t, tr, 1.0)))
    for i in range(nc):
        x, y = 160 + (i % 4) * 90, 980 - (i // 4) * 90 + 10 * math.sin(t * 3 + i)
        o += G(cube(t, i), x if t >= tr else 160 + 300 * ((u * 0.15 + i * 0.21) % 1), y if t >= tr else 600 + 280 * math.sin(i + u), 0.8 * pop(t, t0 + 0.1 * i))
    if t >= ti:
        if t < tr: p = ease(k(t, ti, tr - ti)); kx, ky, rot = 120 + 290 * p, 560 + 160 * p, 0
        else: p = ease(k(t, tr, 0.5)); kx, ky, rot = 410 - 200 * p, 720 - 240 * p, -60 * p
        o += G(key_char(t), kx, ky, 0.9, rot=rot)
    o += P("BLOOD SUGAR", 540, 230, t, t0, 46) if t < T("just", 2) else P("1 NIGHT · 4H SLEEP", 540, 230, t, T("just", 2), 46)
    if t >= tr: o += G(f'<path d="M-50,-50 L50,50 M50,-50 L-50,50" stroke="{RED}" stroke-width="22" stroke-linecap="round"/>', 545, 830, pop(t, tr))
    o += TXT("INSULIN RESISTANCE", 540, 1180, t, tr, 76, RED)
    return o

def s_fix(t, t0):
    o = bgr("#10204a", "#2f4f9a", "fix")
    o += brainy(540, 680, 1.05, t, eyes="open", mouth_="smile", talk=talk(t), brows="up", arms=((150, -30), (-150, 30)), look=(0, -0.3))
    o += TXT("THE FIX:", 540, 260, t, t0, 120, "#fff")
    return o

BEATS = [
    (0.0, lambda t: s_bed(t, 0.0)),
    (4.0, lambda t: s_hour17(t, 4.0)),
    (T("you're"), lambda t: s_tipsy(t, T("you're"))),
    (T("hour", 2), lambda t: s_hour24(t, T("hour", 2))),
    (T("that's", 2), lambda t: s_drive(t, T("that's", 2))),
    (T("completely"), lambda t: s_sober(t, T("completely"))),
    (T("meanwhile"), lambda t: s_amyg(t, T("meanwhile"))),
    (T("in", 2), lambda t: s_study(t, T("in", 2))),
    (T("no"), lambda t: s_bigdeal(t, T("no"))),
    (33.5, lambda t: s_shift(t, 33.5)),
    (T("including"), lambda t: s_amyloid(t, T("including"))),
    (41.0, lambda t: s_nih(t, 41.0)),
    (T("and", 1), lambda t: s_hunger(t, T("and", 1))),
    (T("and", 2), lambda t: s_hormones(t, T("and", 2))),
    (T("hello"), lambda t: s_snacks(t, T("hello"))),
    (T("even"), lambda t: s_blood(t, T("even"))),
    (63.9, lambda t: s_fix(t, 63.9)),
    (T("sleep", 5), lambda t: s_bed(t, T("sleep", 5), sleeping=True)),
]
BEATS.sort(key=lambda b: b[0])

HITS = [(0.43, 14, YEL), (T("0.05"), 6, YEL), (T("0.10") + 0.3, 18, RED), (T("legal"), 12, RED), (T("sober"), 10, MINT), (T("going"), 18, RED),
        (T("60%"), 14, YEL), (T("big"), 18, RED), (T("5%"), 12, "#ff7aa8"), (T("28%"), 12, ORANGE), (T("18%"), 8, MINT),
        (T("resist"), 16, RED), (T("sleep", 5), 14, YEL)]

def beat_at(t):
    i = max(j for j, b in enumerate(BEATS) if b[0] <= t)
    return i

def frame_svg(t):
    i = beat_at(t); t0, fn = BEATS[i]
    body = fn(t)
    u = t - t0
    if i > 0 and u < 0.2:
        p = ease(u / 0.2)
        body = G(BEATS[i - 1][1](t), op=1 - p) + G(cam(body, 1.08 - 0.08 * p), op=p)
    else:
        body = cam(body, 1 + 0.025 * u / 6)
    dx = dy = 0; flash = ""
    for h, amp, col in HITS:
        d = t - h
        if 0 <= d < 0.35:
            a = amp * math.exp(-d * 10); dx += a * math.sin(d * 90); dy += a * math.cos(d * 77)
            flash = f'<rect width="1080" height="1920" fill="{col}" opacity="{0.28*(1-d/0.35):.3f}"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">{DEFS}'
            f'<rect width="1080" height="1920" fill="#000"/>{G(body, dx, dy)}{flash}<rect width="1080" height="1920" fill="url(#vig)"/></svg>')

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
YEL_RGB = (255, 200, 61)

def render_frame(n):
    t = n / FPS
    png = subprocess.run(["rsvg-convert", "-"], input=frame_svg(t).encode(), capture_output=True, check=True).stdout
    import io
    img = Image.open(io.BytesIO(png)).convert("RGBA")
    caption(img, t)
    return img.convert("RGB").tobytes()

def ff(args): subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + args, check=True)

FX = ([("pop", 0.25), ("impact", 0.25)] + [("whoosh", b[0] - 0.12) for b in BEATS[1:]] +
      [("pop", T("blood")), ("impact", T("0.05")), ("pop", T("on")), ("impact", T("0.10")), ("buzzer", T("legal")), ("impact", T("sober")),
       ("pop", T("emotional")), ("buzzer", T("going")), ("pop", T("amygdala")), ("pop", T("berkeley")), ("impact", T("60%")), ("impact", T("big")),
       ("pop", T("cleans")), ("pop", T("beta")), ("pop", T("linked")), ("pop", T("nih")), ("impact", T("5%")), ("pop", T("cut")), ("pop", T("cut") + 0.4),
       ("pop", T("ghrelin")), ("impact", T("28%")), ("pop", T("leptin")), ("impact", T("18%")), ("pop", T("hello")), ("whoosh", T("healthy")),
       ("impact", T("resist")), ("buzzer", T("insulin")), ("impact", T("sleep", 5)), ("ding", T("sleep", 5)), ("pop", T("follow"))])

def render(workers=2):
    nfr = round(END * FPS)
    cuts = [round(b[0] * FPS) for b in BEATS] + [nfr]
    parts = []
    with Pool(workers) as pool:
        for i in range(len(BEATS)):
            a, b = cuts[i], cuts[i + 1]
            name, tmp = f"{OUT}/b{i:02d}.mp4", f"{OUT}/b{i:02d}.tmp.mp4"
            p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-",
                                  "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
            for fr in pool.imap(render_frame, range(a, b), chunksize=4): p.stdin.write(fr)
            p.stdin.close()
            if p.wait() == 0: os.replace(tmp, name)
            parts.append(name)
    with open(f"{OUT}/list.txt", "w") as fh: fh.writelines(f"file '{n}'\n" for n in parts)
    n = int(END * SR); fx = np.zeros(n)
    for name, tt in FX:
        sig = sfx(name); i0 = int(max(0, tt) * SR); j = min(n, i0 + len(sig)); fx[i0:j] += sig[: j - i0]
    bed = np.clip(music(END, [], start=0.0) * 0.16 + fx * 0.28, -0.99, 0.99)
    wavfile.write(f"{OUT}/bed.wav", SR, (np.stack([bed, bed], 1) * 32767).astype(np.int16))
    ff(["-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-i", "/home/claude/sleep/voice.wav", "-i", f"{OUT}/bed.wav",
        "-filter_complex", "[1:a]aresample=44100,aformat=channel_layouts=stereo[v];[v][2:a]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{END:.2f}", "-movflags", "+faststart", f"{OUT}/sleep_cartoon.mp4"])

def preview(times, out="sheet.jpg", cols=5, s=0.3):
    import io
    shots = [Image.open(io.BytesIO(render_frame_png(t))) for t in times]
    w, h = int(1080 * s), int(1920 * s)
    sheet = Image.new("RGB", (cols * (w + 8), ((len(shots) + cols - 1) // cols) * (h + 8)), "white")
    for i, im in enumerate(shots): sheet.paste(im.resize((w, h)), ((i % cols) * (w + 8), (i // cols) * (h + 8)))
    sheet.save(f"{OUT}/{out}", quality=88)

def render_frame_png(t):
    import io
    png = subprocess.run(["rsvg-convert", "-"], input=frame_svg(t).encode(), capture_output=True, check=True).stdout
    img = Image.open(io.BytesIO(png)).convert("RGBA"); caption(img, t)
    b = io.BytesIO(); img.convert("RGB").save(b, "JPEG", quality=90); return b.getvalue()

if __name__ == "__main__":
    if sys.argv[1] == "render": render()
    else: preview([float(x) for x in sys.argv[2:]])

import os, sys, math, random
os.environ["EP_DIR"] = "/home/claude/ep002"
sys.path.insert(0, "/home/claude/toon")
from engine import *

BROWN = "#8a5a3a"
def caff(t, ph=0.0, shades=True):
    """Caffeine molecule character: brown hexagon with sunglasses."""
    pts = " ".join(f"{f(62*math.cos(math.radians(60*i+30)))},{f(62*math.sin(math.radians(60*i+30)))}" for i in range(6))
    o = f'<polygon points="{pts}" fill="{BROWN}" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
    o += '<ellipse cx="-18" cy="-26" rx="16" ry="8" fill="#fff" opacity="0.3"/>'
    if shades:
        o += f'<path d="M-44,-12 h36 v12 q0,14 -18,14 q-18,0 -18,-14Z M8,-12 h36 v12 q0,14 -18,14 q-18,0 -18,-14Z" fill="{OL}"/><rect x="-10" y="-12" width="20" height="5" fill="{OL}"/>'
        o += f'<path d="M-14,22 q14,12 28,0" fill="none" stroke="{OL}" stroke-width="6" stroke-linecap="round"/>'
    else:
        o += face("open", "smile", 0.9, t=t + ph)
    return G(o, 0, 4 * math.sin(t * 5 + ph))

def adeno(t, ph=0.0, mood="closed", mouth_="flat"):
    """Adenosine: sleepy purple blob in a nightcap."""
    o = f'<path d="{blobpath(58, 52, 5, 0.05, t*0.7+ph)}" fill="{PURPLE}" stroke="{OL}" stroke-width="7"/>'
    o += '<ellipse cx="-20" cy="-22" rx="16" ry="8" fill="#fff" opacity="0.3"/>'
    o += G(face(mood, mouth_, 0.95, t=t + ph), 0, 4)
    o += G(nightcap(), 0, 40, 0.42)
    return G(o, 0, 3 * math.sin(t * 2 + ph), rot=6 * math.sin(t * 1.3 + ph))

def receptor(x, col=MINT):
    return (f'<path d="M{x-70},0 L{x-70},-80 Q{x-70},-100 {x-50},-100 L{x-36},-100 L{x-36},-46 L{x+36},-46 L{x+36},-100 L{x+50},-100 Q{x+70},-100 {x+70},-80 L{x+70},0Z" '
            f'fill="{col}" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>')

def membrane(y, xs=(200, 420, 660, 880), col=MINT):
    o = f'<rect x="-20" y="{y}" width="1120" height="70" fill="#f3b6c8" stroke="{OL}" stroke-width="7"/>'
    for i in range(24): o += f'<circle cx="{i*48}" cy="{y+18}" r="11" fill="#ffd6e2" stroke="{OL}" stroke-width="3"/>'
    return o + G("".join(receptor(x, col) for x in xs), 0, y)

def bubble(s, x, y, sc=1.0, size=44):
    w = len(s) * size * 0.6 + 60
    return G(f'<rect x="{f(-w/2)}" y="-46" width="{f(w)}" height="92" rx="46" fill="#fff" stroke="{OL}" stroke-width="7"/>'
             f'<path d="M-20,42 L-36,84 L14,44" fill="#fff" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/><rect x="-28" y="34" width="44" height="14" fill="#fff"/>'
             + text(s, 0, 16, size, OL, stroke=None), x, y, sc)

def cup(s=1.0): return G(coffee(), 0, 0, s)

def sun(x, y, r=90):
    o = ""
    for i in range(10):
        a = math.radians(i * 36)
        o += f'<line x1="{f(x+(r+18)*math.cos(a))}" y1="{f(y+(r+18)*math.sin(a))}" x2="{f(x+(r+52)*math.cos(a))}" y2="{f(y+(r+52)*math.sin(a))}" stroke="#ffd35a" stroke-width="14" stroke-linecap="round"/>'
    return o + f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffd35a" stroke="{OL}" stroke-width="8"/>'

# ---------- scenes ----------
def s_hook(t, t0):
    o = bgr("#3a1d0e", "#8a4a22", "hook") + '<circle cx="540" cy="760" r="470" fill="url(#glowY)" opacity="0.5"/>'
    sip = 0.5 + 0.5 * math.sin(t * 3)
    o += brainy(540, 760, 1.0, t, eyes="happy" if t < 1.5 else "wide", mouth_="smile", talk=talk(t), arms=((25, 10), (-70 - 20 * sip, -40)),
                props={"R": coffee()}, brows="up" if t > 1.5 else None)
    o += TXT("1 CUP OF", 540, 210, t, 0.0, 110) + TXT("COFFEE", 540, 340, t, 0.3, 150, YEL)
    o += P("STEP BY STEP ↓", 540, 1180, t, T("step"), 46, "#fff")
    return o

def vessel(t, u):
    o = '<path d="M0,820 Q540,760 1080,820 L1080,1180 Q540,1240 0,1180Z" fill="#c8243f" stroke="#7a0f25" stroke-width="10"/>'
    r = random.Random(5)
    for i in range(8):
        x = (r.uniform(0, 1400) + u * r.uniform(120, 200)) % 1400 - 160; y = r.uniform(880, 1130)
        o += G(rbc(r.uniform(36, 50)), x, y, 1, rot=r.uniform(-30, 30) + u * 25)
    return o

def s_absorb(t, t0):
    u = t - t0
    o = bgr("#2a0a1a", "#6a1a2e", "abs") + vessel(t, u)
    o += G(cup(1.5), 200, 420, pop(t, t0), rot=-35)
    tb = T("flowing")
    for i in range(7):
        st = t0 + 0.35 * i
        if t < st: continue
        p = clamp((t - st) / 1.6)
        x = 260 + 640 * p if p >= 1 else 260 + 120 * p + 520 * p * p
        y = 470 + 520 * min(1, p * 1.4)
        if p >= 1: x = (260 + 640 + (t - st - 1.6) * 160 + i * 90) % 1080; y = 1000 + 40 * math.sin(t * 2 + i)
        o += G(caff(t, i, shades=False), x, y, 0.55)
    o += P("MINUTES IN", 540, 230, t, t0, 48)
    if t >= T("45"):
        o += G(clock(60, t, 1.5, 0), 300, 380, pop(t, T("45"))) + NUM("45 MIN", 640, 390, t, T("45"), 110)
    if t >= T("almost"):
        v = ease(k(t, T("almost"), 1.2)) * 0.99
        o += f'<rect x="140" y="580" width="800" height="70" rx="35" fill="#2a0a1a" stroke="{OL}" stroke-width="8"/>'
        o += f'<rect x="150" y="590" width="{f(780*v)}" height="50" rx="25" fill="{MINT}"/>'
        o += text(f"ABSORBED {int(v*100)}%", 540, 640, 40, "#fff")
    return o

def brain_bg(key, top, bot):
    o = bgr(top, bot, key)
    o += f'<path d="{blobpath(500, 420)}" transform="translate(540,800)" fill="#ffb7cc" stroke="{OL}" stroke-width="14" opacity="0.55"/>'
    for d in FOLDS[:6]: o += f'<path d="{d}" transform="translate(540,800) scale(2.6)" fill="none" stroke="#f08db0" stroke-width="5" stroke-linecap="round" opacity="0.6"/>'
    return o

ADS = [(300, 700), (760, 660), (470, 920), (650, 1000), (240, 1010), (860, 940), (540, 560), (380, 820), (720, 830)]
def s_build(t, t0):
    o = brain_bg("bld", "#1a1240", "#3b2a7a")
    day = clamp((t - t0) / (T("adenosine") - t0 + 0.5))
    sx = 140 + 800 * day; sy = 330 - 140 * math.sin(day * math.pi)
    o += G(sun(0, 0, 54), sx, sy, 0.9)
    o += TXT("THE TRICK", 540, 200, t, t0, 100, YEL)
    n = int(1 + 8 * ease(k(t, T("all", 2), T("adenosine") - T("all", 2))))
    for i, (x, y) in enumerate(ADS[:n]): o += G(adeno(t, i), x, y, 0.95 * pop(t, T("all", 2) + i * 0.4))
    o += P("ADENOSINE = SLEEPY SIGNAL", 540, 1180, t, T("adenosine"), 42, PURPLE, OL)
    return o

SLOTS = (200, 420, 660, 880)
def s_plug(t, t0):
    o = bgr("#10204a", "#2f3f8a", "plg") + membrane(1080)
    o += P("RECEIVERS", 540, 220, t, T("receivers"), 46, MINT, OL)
    for i, x in enumerate(SLOTS):
        st = t0 + 0.3 + 0.35 * i
        p = ease(k(t, st, 0.6))
        o += G(adeno(t, i), x, 400 + (980 - 400) * p, 0.95)
    if t >= T("whispers"):
        o += bubble("slooow down…", 540, 560, pop(t, T("whispers")), 50)
        o += zzz(t, 840, 760)
    return o

def s_steal(t, t0):
    o = bgr("#10204a", "#2f3f8a", "stl") + membrane(1080, col="#7fe3b5")
    o += P("CAFFEINE", 540, 220, t, t0, 52, BROWN, "#fff")
    ts = T("steals"); tc = T("can't")
    for i, x in enumerate(SLOTS):
        st = ts - 0.4 + 0.25 * i
        p = ease(k(t, st, 0.5))
        o += G(caff(t, i), x, 380 + (990 - 380) * p, 1.0 * (pop(t, t0 + 0.15 * i)))
    if t >= tc - 0.4:
        for i, x in enumerate(SLOTS):
            p = k(t, tc - 0.4 + 0.1 * i, 0.9)
            y = 640 + 300 * (1 - (2 * p - 1) ** 2) * 0.6 - 260 * p
            o += G(adeno(t, i, "open", "frown"), x + 40 * p * (1 if i % 2 else -1), 700 - 300 * math.sin(p * math.pi) * 0.4 - 100 * p, 0.8, rot=60 * p)
        o += G(stamp("BLOCKED", RED, 70), 540, 560, slam(t, tc), rot=-6)
    return o

def s_awake(t, t0):
    o = bgr("#3a1d0e", "#b0602a", "awk") + '<circle cx="380" cy="700" r="380" fill="url(#glowY)" opacity="0.45"/>'
    o += brainy(380, 700, 0.9, t, eyes="wide", mouth_="grin", talk=talk(t) * 0.6, arms=((60, 20), (-80, -30)), props={"R": coffee()}, brows="up", blink_off=1)
    o += sparks(t, 380, 520, 200, 4)
    o += TXT("AWAKE!", 380, 230, t, T("awake") - 0.2, 120, YEL)
    if t >= T("but"):
        o += f'<line x1="700" y1="930" x2="1080" y2="930" stroke="{RED}" stroke-width="14"/><circle cx="700" cy="930" r="18" fill="{YEL}" stroke="{OL}" stroke-width="5"/>'
        for i in range(5):
            o += G(adeno(t, i, "closed", "frown"), 780 + i * 70, 1030 - (i % 2) * 20, 0.7 * pop(t, T("but") + 0.12 * i))
        o += P("STILL WAITING…", 860, 1170, t, T("waiting"), 40, PURPLE, OL)
    return o

def curve(h): return (1 - math.exp(-4.2 * h)) * 0.5 ** (h / 5)
CMAX = max(curve(i / 100) for i in range(1000))
GX0, GX1, GY0, GY1 = 140, 960, 1150, 560
def gx(h): return GX0 + (GX1 - GX0) * h / 10
def gy(v): return GY0 - (GY0 - GY1) * v / CMAX

def s_graph(t, t0, phase):
    o = bgr("#0e2a2a", "#1d5a5a", "grf")
    o += f'<rect x="90" y="470" width="920" height="760" rx="40" fill="#0b1f22" stroke="{OL}" stroke-width="9"/>'
    o += f'<path d="M{GX0},{GY1-40} L{GX0},{GY0} L{GX1+20},{GY0}" fill="none" stroke="#9fd" stroke-width="8" stroke-linecap="round"/>'
    for hh in (0, 2, 4, 6, 8, 10): o += text(f"{hh}h", gx(hh), GY0 + 56, 34, "#9fd", stroke=None)
    o += text("CAFFEINE IN BLOOD", 540, 530, 36, "#9fd", stroke=None)
    if phase == 0: hmax = 1.0 * ease(k(t, t0, T("peaks") - t0 + 0.2))
    else: hmax = 1.0 + 9.0 * ease(k(t, T("then"), T("half") - T("then") + 0.3))
    pts = [(gx(i / 100 * hmax), gy(curve(i / 100 * hmax))) for i in range(101)]
    d = "M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts)
    o += f'<path d="{d}" fill="none" stroke="{YEL}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>'
    hx, hy = pts[-1]
    o += G(caff(t, 0, shades=phase == 0), hx, hy - 10, 0.55)
    hp = 0.6
    if phase == 0 and t >= T("peaks"):
        o += P("PEAK ≈ 1 HOUR", 560, 720, t, T("peaks"), 46)
    if phase == 1:
        o += P("PEAK", gx(hp) + 40, gy(curve(hp)) - 70, t, -1, 34)
        o += P("THE SLOW PART", 540, 260, t, t0, 48, "#fff")
        if t >= T("5"):
            vh = curve(5.6)
            o += f'<line x1="{f(gx(5.6))}" y1="{f(gy(vh))}" x2="{f(gx(5.6))}" y2="{GY0}" stroke="#fff" stroke-width="6" stroke-dasharray="16 12" opacity="{fade(t, T("5")):.2f}"/>'
            o += NUM("5 HOURS", 540, 390, t, T("5"), 120)
        if t >= T("half"): o += P("ONLY HALF GONE", gx(5.6) + 30, gy(curve(5.6)) - 90, t, T("half"), 40, RED, "#fff")
    return o

def s_range(t, t0):
    o = bgr("#1d1a4a", "#3a2f8a", "rng")
    o += P("EVERYONE IS DIFFERENT", 540, 220, t, t0, 44)
    tl, tr = T("under"), T("closer")
    if t >= t0 + 0.2:
        o += brainy(300, 760, 0.62 * pop(t, t0 + 0.2), t, eyes="happy", mouth_="grin", arms=((60, 0), (-60, 0)), rot=6 * math.sin(t * 6))
        o += G(clock(70, t, 4, 0), 300, 1040, pop(t, tl)) + NUM("UNDER 2H", 300, 1180, t, tl, 90, MINT)
    if t >= T("others"):
        o += brainy(780, 760, 0.62 * pop(t, T("others")), t, eyes="tired", bags=True, mouth_="flat", arms=((10, 0), (-10, 0)))
        o += G(clock(70, t, 0.4, 0), 780, 1040, pop(t, tr)) + NUM("~10H", 780, 1180, t, tr, 90, RED)
    return o

def s_afternoon(t, t0):
    o = bgr("#5a2a10", "#e07a3a", "aft") + sun(820, 360, 80)
    o += '<path d="M0,1000 Q270,940 540,980 Q810,1020 1080,960 L1080,1920 L0,1920Z" fill="#6a2f1a" opacity="0.6"/>'
    o += brainy(460, 720, 0.9, t, eyes="open", mouth_="smile", talk=talk(t), arms=((20, 10), (-70, -30)), props={"R": coffee()})
    o += G(clock(70, t, 0.2, 4), 830, 640, pop(t, t0 + 0.2)) + P("4 PM", 830, 760, t, t0 + 0.3, 40, "#fff")
    o += TXT("AFTERNOON COFFEE?", 540, 230, t, T("afternoon"), 80, YEL)
    return o

def s_study(t, t0):
    o = bgr("#151036", "#2c2066", "sty") + stars(t, 20, ymax=500, op=0.5)
    o += P("SMALL STUDY", 540, 220, t, t0, 46)
    # timeline: coffee -> 6h -> bed
    o += f'<line x1="200" y1="560" x2="880" y2="560" stroke="#fff" stroke-width="8" stroke-dasharray="18 14" opacity="{fade(t, T("taken")):.2f}"/>'
    o += G(cup(1.0), 200, 560, pop(t, T("dose")))
    o += G(f'<rect x="-80" y="-40" width="160" height="80" rx="20" fill="#5a6bd8" stroke="{OL}" stroke-width="7"/><rect x="-80" y="-60" width="40" height="40" rx="10" fill="#fff" stroke="{OL}" stroke-width="6"/>', 880, 560, pop(t, T("bed")))
    o += NUM("6 HOURS BEFORE BED", 540, 440, t, T("6"), 62)
    # sleep bars
    if t >= T("still", 2):
        base = 1180; a = ease(k(t, T("cut"), 1.0))
        for x, h, col, lab in ((330, 420, BLUE, "NO CAFFEINE"), (750, 420 * (1 - 0.22 * a), RED, "CAFFEINE")):
            o += f'<rect x="{x-100}" y="{f(base-h)}" width="200" height="{f(h)}" rx="24" fill="{col}" stroke="{OL}" stroke-width="9"/>'
            o += text(lab, x, base + 50, 36, "#fff")
        o += text("SLEEP", 330, base - 430 + 0, 36, "#fff", stroke=None) if False else ""
        if t >= T("hour", 2): o += NUM("−1 HOUR+", 750, 700, t, T("hour", 2), 90, RED)
    return o

def s_notice(t, t0):
    o = bgr("#151036", "#2c2066", "ntc") + stars(t, 26, ymax=700, op=0.6) + window_night(t, 640, 430, 300, 300)
    o += bed_back() + brainy(540, 850, 0.86, t, eyes="open", mouth_="smile", talk=talk(t) * 0.5, arms=((120, -40), (-120, 40)), legs=False, brows="up")
    o += bed_front(t)
    o += TXT("?", 330, 600, t, t0 + 0.2, 180, YEL)
    o += P("DIDN'T EVEN NOTICE", 540, 230, t, T("notice") - 0.2, 46, "#fff")
    return o

def s_fda(t, t0):
    o = bgr("#0e3a2a", "#1f7a55", "fda")
    o += P("FDA", 540, 220, t, T("fda"), 60, "#fff")
    o += NUM("400 MG", 540, 420, t, T("400"), 170)
    o += P("PER DAY · HEALTHY ADULTS", 540, 560, t, T("day", 2), 40, MINT, OL)
    for i in range(4):
        x = 210 + i * 220
        o += G(cup(1.35), x, 900, pop(t, T("4") + 0.15 * i))
    if t >= T("brewed"): o += TXT("= 4 CUPS", 540, 1130, t, T("brewed"), 100, YEL)
    return o

def s_end(t, t0):
    o = bgr("#ffcf8a", "#ff8a5a", "end") + sun(820, 330, 80)
    o += brainy(420, 760, 0.95, t, eyes="happy", mouth_="grin", talk=talk(t), arms=((25, 10), (-70, -30)), props={"R": coffee()})
    o += TXT("MORNING ✓", 420, 240, t, T("morning") - 0.2, 100, "#fff")
    if t >= T("curfew") - 0.3:
        o += G(clock(80, t, 0.1, 2), 840, 700, pop(t, T("curfew") - 0.3))
        o += G(stamp("CAFFEINE CURFEW", RED, 56), 540, 1130, slam(t, T("curfew")), rot=-5)
    return o

BEATS = [
    (0.0, lambda t: s_hook(t, 0.0)),
    (T("minutes"), lambda t: s_absorb(t, T("minutes"))),
    (T("and", 1), lambda t: s_build(t, T("and", 1))),
    (T("plugs") - 0.1, lambda t: s_plug(t, T("plugs") - 0.1)),
    (T("caffeine", 2), lambda t: s_steal(t, T("caffeine", 2))),
    (T("feel") - 0.1, lambda t: s_awake(t, T("feel") - 0.1)),
    (T("somewhere"), lambda t: s_graph(t, T("somewhere"), 0)),
    (T("then"), lambda t: s_graph(t, T("then"), 1)),
    (T("for", 1), lambda t: s_range(t, T("for", 1))),
    (T("that's", 1), lambda t: s_afternoon(t, T("that's", 1))),
    (T("small"), lambda t: s_study(t, T("small"))),
    (T("people", 2) - 0.2, lambda t: s_notice(t, T("people", 2) - 0.2)),
    (T("fda") - 0.2, lambda t: s_fda(t, T("fda") - 0.2)),
    (T("so", 2) - 0.1, lambda t: s_end(t, T("so", 2) - 0.1)),
]
HITS = [(0.33, 12, YEL), (T("45"), 8, YEL), (T("adenosine"), 8, PURPLE), (T("can't"), 16, RED), (T("awake") - 0.2, 12, YEL),
        (T("5"), 10, YEL), (T("closer"), 8, RED), (T("hour", 2), 14, RED), (T("400"), 14, YEL), (T("curfew"), 14, RED)]
FX = [("pop", 0.0), ("impact", 0.33), ("pop", T("step")), ("pop", T("flowing")), ("impact", T("45")), ("ding", T("absorbed")),
      ("pop", T("all", 2)), ("pop", T("adenosine")), ("pop", T("whispers")), ("pop", T("steals")), ("buzzer", T("can't")),
      ("impact", T("awake") - 0.2), ("pop", T("but")), ("ding", T("peaks")), ("impact", T("5")), ("pop", T("half")), ("pop", T("under")),
      ("pop", T("closer")), ("pop", T("afternoon")), ("pop", T("small")), ("pop", T("6")), ("buzzer", T("cut")), ("impact", T("hour", 2)),
      ("pop", T("notice")), ("pop", T("fda")), ("impact", T("400")), ("pop", T("4")), ("pop", T("4") + 0.15), ("pop", T("4") + 0.3),
      ("pop", T("4") + 0.45), ("ding", T("morning")), ("impact", T("curfew"))]
setup(BEATS, HITS, FX, "ep002-caffeine.mp4",
      "coffee caffeine blood absorbed adenosine sleepy slow receivers steals awake tiredness line peaks half hour hours fda milligrams cups curfew notice bed brain trick")

if __name__ == "__main__": main(sys.argv)

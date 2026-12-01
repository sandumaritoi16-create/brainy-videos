import os, sys, math, random
os.environ["EP_DIR"] = "/home/claude/ep004"
sys.path.insert(0, "/home/claude/toon")
from engine import *
OFF = float(open(EP + '/hook_off').read())
T = rehook_T(OFF)
T0 = lambda w, n=1: make3.T(w, n)  # includes hook words

def counter(s, w=520, col=MINT):
    return (f'<rect x="{-w/2}" y="-90" width="{w}" height="180" rx="40" fill="#1a1a2e" stroke="{OL}" stroke-width="10"/>'
            f'<rect x="{-w/2+20}" y="-70" width="{w-40}" height="140" rx="26" fill="#0c2a22"/>'
            + text(s, 0, 36, 104, col, stroke=None))

def shoe(x, y, s=1.0, rot=0):
    return G(f'<path d="M-50,0 Q-50,-40 -20,-40 L10,-40 Q20,-20 50,-14 Q70,-8 70,10 L-50,10Z" fill="{RED}" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
             f'<rect x="-54" y="6" width="128" height="16" rx="8" fill="#fff" stroke="{OL}" stroke-width="6"/>', x, y, s, rot)

def walker(x, y, s, t, **kw):
    b = abs(math.sin(t * 6)) * 18
    return brainy(x, y - b, s, t, rot=4 * math.sin(t * 6), arms=((40 * math.sin(t * 6), 10), (-40 * math.sin(t * 6), -10)), **kw)

def person(x, y, s, col):
    return G(f'<circle cx="0" cy="-34" r="16" fill="{col}" stroke="{OL}" stroke-width="4"/><path d="M-20,10 Q-20,-14 0,-14 Q20,-14 20,10Z" fill="{col}" stroke="{OL}" stroke-width="4"/>', x, y, s)

def s_hook(t, t0):
    o = bgr("#0e3a2a", "#1f7a55", "hk")
    n = int(10000 * ease(k(t, 0.2, 1.6)))
    o += G(counter(f"{n:,}"), 540, 420, pop(t, 0.0))
    o += P("STEPS / DAY", 540, 560, t, 0.4, 44)
    o += walker(540, 920, 0.8, t, eyes="open", mouth_="smile", talk=talk(t))
    if t >= T("science"):
        o += TXT("REALLY?", 540, 210, t, T("science") - 0.2, 120, YEL)
    return o

def s_study(t, t0):
    o = bgr("#10204a", "#2f4f9a", "sty")
    o += P("THE LANCET PUBLIC HEALTH", 540, 220, t, T("lancet"), 42, "#fff")
    o += NUM("57 STUDIES", 540, 380, t, T("57"), 120)
    if t < T("160,000") - 0.3:
        o += G(f'<rect x="-170" y="-220" width="340" height="440" rx="20" fill="#fff" stroke="{OL}" stroke-width="9"/><rect x="-170" y="-220" width="340" height="110" rx="20" fill="{RED}" stroke="{OL}" stroke-width="9"/>'
               + text("THE LANCET", 0, -150, 40, "#fff", stroke=None) + "".join(f'<rect x="-120" y="{-60+i*50}" width="240" height="16" rx="8" fill="#ccd"/>' for i in range(5)), 540, 820, pop(t, T("lancet")), rot=-4)
    if t >= T("160,000") - 0.3:
        a = ease(k(t, T("160,000") - 0.3, 1.4)); r = random.Random(7)
        cols = (YEL, MINT, "#ff7aa8", BLUE, ORANGE, PURPLE)
        for i in range(84):
            if i / 84 > a: break
            o += person(150 + (i % 12) * 71, 620 + (i // 12) * 78, 0.95, cols[r.randrange(6)])
        o += NUM("160,000+ ADULTS", 540, 1230, t, T("adults"), 80, MINT)
    return o

def couch():
    return (f'<rect x="-230" y="-60" width="460" height="150" rx="40" fill="#7a5ad8" stroke="{OL}" stroke-width="9"/>'
            f'<rect x="-260" y="-120" width="80" height="210" rx="30" fill="#6a4ac8" stroke="{OL}" stroke-width="9"/>'
            f'<rect x="180" y="-120" width="80" height="210" rx="30" fill="#6a4ac8" stroke="{OL}" stroke-width="9"/>')

def s_compare(t, t0):
    u = t - t0
    o = bgr("#1d1a4a", "#3a2f8a", "cmp")
    o += G(couch(), 290, 900, 0.62)
    o += brainy(290, 800, 0.5, t, eyes="sleepy", mouth_="flat", legs=False, arms=((70, 0), (-70, 0)))
    o += NUM("2,000", 290, 470, t, T("2,000"), 110, "#9fd3ff")
    if t >= T("7,000") - 0.3:
        for i in range(5):
            x = 620 + ((i * 110 - u * 260) % 460)
            o += f'<rect x="{f(x)}" y="1010" width="60" height="12" rx="6" fill="#fff" opacity="0.35"/>'
        o += walker(800, 880, 0.55 * pop(t, T("7,000") - 0.3), t, eyes="open", mouth_="grin")
        o += NUM("7,000", 800, 470, t, T("7,000"), 110, MINT)
    o += TXT("VS", 545, 700, t, T("with", 2), 90, "#fff")
    return o

STATS = (("47%", "EARLY DEATH RISK", RED), ("38%", "DEMENTIA RISK", PURPLE), ("22%", "DEPRESSION SYMPTOMS", BLUE))
def s_stats(t, t0):
    o = bgr("#0e3a2a", "#1f7a55", "sts")
    o += P("AT 7,000 STEPS vs 2,000", 540, 220, t, t0, 44)
    for i, (n, lab, col) in enumerate(STATS):
        tt = T(n); y = 440 + i * 300
        if t < tt - 0.6: continue
        v = float(n[:-1]) / 100; a = ease(k(t, tt, 0.8))
        o += text(lab, 540, y - 40, 44, "#fff")
        o += f'<rect x="140" y="{y}" width="800" height="70" rx="35" fill="#0b2a20" stroke="{OL}" stroke-width="8"/>'
        o += f'<rect x="150" y="{y+10}" width="{f(780*(1-v*a))}" height="50" rx="25" fill="{col}"/>'
        o += G(text(f"−{n}", 0, 0, 96, YEL), 540, y + 170, slam(t, tt), op=fade(t, tt, 0.06)) if t >= tt else ""
    return o

def s_plateau(t, t0):
    o = bgr("#2a1a4a", "#6a3a8a", "plt")
    o += TXT("THE SURPRISE", 540, 220, t, t0 + 0.1, 100, YEL)
    X0, X1, Y0, Y1 = 150, 950, 1150, 520
    o += f'<path d="M{X0},{Y1-30} L{X0},{Y0} L{X1+20},{Y0}" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round"/>'
    for s_ in (0, 4, 8, 12): o += text(f"{s_}k", X0 + (X1 - X0) * s_ / 12, Y0 + 56, 36, "#fff", stroke=None)
    o += text("HEALTH BENEFIT", X0 + 20, Y1 - 50, 34, "#fff", stroke=None, anchor="start")
    def c(sk): return 1 - math.exp(-sk / 2.4)
    hm = 12 * ease(k(t, T("outcomes"), 2.4))
    pts = [(X0 + (X1 - X0) * (i / 80 * hm) / 12, Y0 - (Y0 - Y1) * c(i / 80 * hm)) for i in range(81)]
    o += f'<path d="M{" L".join(f"{f(x)},{f(y)}" for x, y in pts)}" fill="none" stroke="{MINT}" stroke-width="14" stroke-linecap="round"/>'
    if t >= T("level"):
        x7 = X0 + (X1 - X0) * 7 / 12
        o += f'<line x1="{f(x7)}" y1="{Y1-20}" x2="{f(x7)}" y2="{Y0}" stroke="{YEL}" stroke-width="6" stroke-dasharray="16 12"/>'
        o += P("LEVELS OFF ~7,000", f_(x7), 390, t, T("level"), 42)
    if t >= T("heart"):
        o += G(f'<path d="M0,30 C-60,-10 -50,-60 -20,-60 C-5,-60 0,-45 0,-40 C0,-45 5,-60 20,-60 C50,-60 60,-10 0,30Z" fill="{RED}" stroke="{OL}" stroke-width="7"/>', 860, 760, 1.4 * pop(t, T("heart")))
        o += P("STILL HELPS", 860, 880, t, T("heart") + 0.2, 34, RED, "#fff")
    return o
def f_(x): return float(f"{x:.1f}")

def s_early(t, t0):
    o = bgr("#0e3a2a", "#1f7a55", "erl")
    base = 1150
    for x, h, lab, col, tt in ((330, 260, "2,000", "#9fd3ff", T("2,000", 2)), (750, 470, "4,000", MINT, T("4,000"))):
        if t < tt - 0.2: continue
        hh = h * ease(k(t, tt - 0.2, 0.6))
        o += f'<rect x="{x-110}" y="{f(base-hh)}" width="220" height="{f(hh)}" rx="26" fill="{col}" stroke="{OL}" stroke-width="9"/>'
        o += text(lab, x, base + 60, 56, "#fff")
    if t >= T("4,000"):
        o += f'<path d="M420,820 Q540,700 640,700" fill="none" stroke="{YEL}" stroke-width="14" stroke-linecap="round" opacity="{fade(t, T("4,000")):.2f}"/>'
        o += f'<path d="M620,670 L670,700 L620,735Z" fill="{YEL}" opacity="{fade(t, T("4,000")):.2f}"/>'
    o += TXT("REAL GAINS", 540, 300, t, T("gains") - 0.2, 110, YEL)
    o += P("EVEN SMALL STEPS COUNT", 540, 440, t, t0 + 0.2, 42, "#fff")
    return o

def s_caveat(t, t0):
    o = bgr("#2a2a3a", "#4a4a6a", "cav")
    o += brainy(540, 720, 0.85, t, eyes="open", mouth_="flat", talk=talk(t), brows="up", arms=((150, -40), (-30, 0)))
    o += G(stamp("LINKS, NOT MAGIC", YEL, 64), 540, 300, slam(t, T("links")), rot=-4) if t >= T("links") else ""
    return o

def s_end(t, t0):
    u = t - t0
    o = bgr("#ffcf8a", "#ff8a5a", "end")
    for i in range(6):
        o += f'<rect x="{80 + i*150}" y="{f(1180 - i*80)}" width="160" height="{f(80 + i*80)}" fill="#ffb070" stroke="{OL}" stroke-width="7"/>'
    p = ease(k(t, t0, 3.0))
    sx = 160 + 600 * p; sy = 1120 - 400 * p
    o += walker(sx, sy - 120, 0.45, t, eyes="happy", mouth_="grin")
    o += TXT("DON'T NEED PERFECT", 540, 220, t, T("perfect") - 0.2, 74, "#fff")
    o += P("JUST MORE THAN YESTERDAY", 540, 340, t, T("yesterday") - 0.3, 42, MINT, OL)
    if t >= T("so"):
        o += G(counter("???", 380, YEL), 330, 620, pop(t, T("so")))
        o += P("HOW MANY TODAY?", 330, 760, t, T("today"), 40)
    return o

def s_open(t, t0):
    x = ease(k(t, T0("chasing"), 0.3))
    art = G(counter("10,000", 620, RED if x > 0.5 else MINT), 540, 700, 1.25)
    if t >= T0("chasing"):
        art += G(f'<path d="M-280,-140 L280,140 M280,-140 L-280,140" stroke="{RED}" stroke-width="40" stroke-linecap="round"/>', 540, 700, slam(t, T0("chasing")))
    if t >= T0("much"):
        art += G(f'<path d="M0,-120 L0,90 M-80,20 L0,110 L80,20" fill="none" stroke="{MINT}" stroke-width="34" stroke-linecap="round" stroke-linejoin="round"/>', 540, 1060, pop(t, T0("much")))
    return shock_open(t, art, 0, T0("science") - 0.1, "STOP!", "THE REAL NUMBER IS LOWER", "#0a2a1a", "#14422a", RED, MINT)

BEATS = [
    (0.0, lambda t: s_open(t, 0.0)),
    (OFF, lambda t: s_hook(t, OFF)),
    (T("scientists"), lambda t: s_study(t, T("scientists"))),
    (T("they") - 0.1, lambda t: s_compare(t, T("they") - 0.1)),
    (T("at") - 0.1, lambda t: s_stats(t, T("at") - 0.1)),
    (T("and") - 0.1, lambda t: s_plateau(t, T("and") - 0.1)),
    (T("even") - 0.1, lambda t: s_early(t, T("even") - 0.1)),
    (T("remember") - 0.1, lambda t: s_caveat(t, T("remember") - 0.1)),
    (T("don't") - 0.3, lambda t: s_end(t, T("don't") - 0.3)),
]
HITS = [(0.0, 22, "#fff"), (T0("chasing"), 18, RED), (T0("science") - 0.1, 14, MINT), (1.8 + OFF, 12, MINT), (T("science") - 0.2, 12, YEL), (T("57"), 10, YEL), (T("7,000"), 10, MINT), (T("47%"), 14, RED), (T("38%"), 10, PURPLE),
        (T("22%"), 10, BLUE), (T("level"), 10, YEL), (T("gains") - 0.2, 10, YEL), (T("links"), 12, YEL)]
FX = [("impact", 0.0), ("whoosh", 0.05), ("impact", T0("science") - 0.1), ("pop", 0.0 + OFF), ("ding", 1.8 + OFF), ("impact", T("science") - 0.2), ("pop", T("lancet")), ("impact", T("57")), ("whoosh", T("160,000") - 0.3),
      ("pop", T("adults")), ("pop", T("2,000")), ("impact", T("7,000")), ("pop", T("with", 2)), ("impact", T("47%")), ("impact", T("38%")), ("impact", T("22%")),
      ("impact", T("and") + 0.1), ("pop", T("level")), ("pop", T("heart")), ("pop", T("2,000", 2)), ("pop", T("4,000")), ("ding", T("gains")),
      ("buzzer", T("links")), ("pop", T("perfect")), ("ding", T("yesterday")), ("pop", T("so")), ("pop", T("today"))]
setup(BEATS, HITS, FX, "ep004-steps.mp4",
      "steps science lancet studies adults counters walking dying early lower dementia depression surprise level heart win gains links magic perfect yesterday today")

if __name__ == "__main__": main(sys.argv)

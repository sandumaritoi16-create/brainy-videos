import os, sys, math, random
os.environ["EP_DIR"] = "/home/claude/ep008"
sys.path.insert(0, "/home/claude/toon")
from engine import *
OFF = float(open(EP + '/hook_off').read())
T = rehook_T(OFF)
T0 = lambda w, n=1: make3.T(w, n)  # includes hook words
def TT(s, x, y, t, t0, mx=110, color="#fff"): return TXT(s, x, y, t, t0, fit_size(s, 940, mx, 0.68), color)
CHOC = "#6b3a1e"

def candybar(label="CANDY"):
    o = f'<rect x="-196" y="-44" width="70" height="88" rx="10" fill="{CHOC}" stroke="{OL}" stroke-width="7"/>'
    o += f'<path d="M-200,-30 l-12,0 M-200,0 l-14,0 M-200,30 l-12,0" stroke="{OL}" stroke-width="5"/>'
    o += f'<rect x="-140" y="-56" width="290" height="112" rx="14" fill="{RED}" stroke="{OL}" stroke-width="8"/>'
    o += f'<path d="M150,-56 L176,-40 L160,-20 L178,0 L160,20 L176,40 L150,56Z" fill="{RED}" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
    return o + text(label, 6, 4, 48, "#fff", sw=6)

def donut(r=70):
    o = (f'<path d="M{-r},0 a{r},{r} 0 1,0 {2*r},0 a{r},{r} 0 1,0 {-2*r},0Z M{-r*0.32},0 a{r*0.32},{r*0.32} 0 1,1 {r*0.64},0 a{r*0.32},{r*0.32} 0 1,1 {-r*0.64},0Z" fill="#e8b070" fill-rule="evenodd" stroke="{OL}" stroke-width="7"/>')
    o += (f'<path d="M{-r*0.86},0 a{r*0.86},{r*0.86} 0 1,0 {2*r*0.86},0 a{r*0.86},{r*0.86} 0 1,0 {-2*r*0.86},0Z M{-r*0.4},0 a{r*0.4},{r*0.4} 0 1,1 {r*0.8},0 a{r*0.4},{r*0.4} 0 1,1 {-r*0.8},0Z" fill="#ff7aa8" fill-rule="evenodd"/>')
    for i in range(9):
        a = i * 0.7; d = r * (0.55 + 0.2 * (i % 2))
        o += G(f'<rect x="-9" y="-3" width="18" height="6" rx="3" fill="{(YEL, MINT, BLUE)[i % 3]}"/>', d * math.cos(a), d * math.sin(a), 1, rot=i * 47)
    return o

def battery(level):
    col = MINT if level > 0.5 else (YEL if level > 0.25 else RED)
    return (f'<rect x="-80" y="-44" width="160" height="88" rx="14" fill="#1a1530" stroke="{OL}" stroke-width="8"/>'
            f'<rect x="80" y="-18" width="16" height="36" rx="5" fill="{OL}"/>'
            f'<rect x="-68" y="-32" width="{f(max(8, 136*level))}" height="64" rx="8" fill="{col}"/>')

def bolt(col=YEL):
    return f'<path d="M10,-70 L-40,10 L-4,10 L-18,70 L40,-14 L4,-14Z" fill="{col}" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'

def cake(t):
    o = (f'<rect x="-150" y="-20" width="300" height="140" rx="18" fill="#f7d6a8" stroke="{OL}" stroke-width="8"/>'
         f'<path d="M-150,10 Q-150,-30 -110,-30 L110,-30 Q150,-30 150,10 Q130,40 110,10 Q90,50 60,10 Q30,46 0,10 Q-30,46 -60,10 Q-90,50 -110,10 Q-130,40 -150,10Z" fill="#ff9ac0" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>')
    for i, x in enumerate((-80, 0, 80)):
        o += f'<rect x="{x-10}" y="-100" width="20" height="72" rx="6" fill="{(BLUE, MINT, YEL)[i]}" stroke="{OL}" stroke-width="5"/>'
        fl = 1 + 0.15 * math.sin(t * 18 + i)
        o += G(f'<path d="M0,-26 Q16,-6 0,6 Q-16,-6 0,-26Z" fill="{ORANGE}" stroke="{OL}" stroke-width="4"/>', x, -108, fl)
    return o

def cup(label="PLACEBO"):
    return (f'<path d="M20,-150 L60,-230 L84,-226" fill="none" stroke="{OL}" stroke-width="16" stroke-linecap="round"/><path d="M20,-150 L60,-230 L84,-226" fill="none" stroke="{BLUE}" stroke-width="7" stroke-linecap="round"/>'
            f'<path d="M-110,-150 L110,-150 L86,150 Q84,170 64,170 L-64,170 Q-84,170 -86,150Z" fill="#e9f6ff" stroke="{OL}" stroke-width="9" stroke-linejoin="round"/>'
            f'<path d="M-100,-90 L100,-90 L88,140 Q86,156 68,156 L-68,156 Q-86,156 -88,140Z" fill="#ffb347" opacity="0.9"/>'
            f'<rect x="-96" y="-10" width="192" height="64" rx="10" fill="#fff" stroke="{OL}" stroke-width="6"/>' + text(label, 0, 24, 36, OL, stroke=None))

def bow():
    return (f'<path d="M0,0 L-70,-44 Q-86,0 -70,44Z M0,0 L70,-44 Q86,0 70,44Z" fill="{PURPLE}" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
            f'<circle r="20" fill="{PURPLE}" stroke="{OL}" stroke-width="7"/>')
def mom(x, y, s, t, **kw):
    return brainy(x, y, s, t, **kw) + G(bow(), x + 120 * s, y - 150 * s, s, rot=20)
def cap():
    return (f'<path d="M-150,-90 Q-140,-230 0,-232 Q140,-230 150,-90Z" fill="{BLUE}" stroke="{OL}" stroke-width="9" stroke-linejoin="round"/>'
            f'<path d="M100,-96 Q230,-110 250,-74 Q180,-60 100,-70Z" fill="{BLUE}" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/><circle cx="0" cy="-232" r="16" fill="{RED}" stroke="{OL}" stroke-width="5"/>')
def kid(x, y, s, t, **kw):
    return brainy(x, y, s, t, **kw) + G(cap(), x, y, s)
def coat(x, y, s):
    return G(f'<path d="M-120,150 L-150,330 L150,330 L120,150Z" fill="#fff" stroke="{OL}" stroke-width="9" stroke-linejoin="round"/>'
             f'<path d="M-40,150 L0,240 L40,150" fill="none" stroke="{OL}" stroke-width="7"/>', x, y, s)
def paper():
    return (f'<rect x="-34" y="-44" width="68" height="88" rx="8" fill="#fff" stroke="{OL}" stroke-width="5"/>'
            f'<path d="M-20,-24 L20,-24 M-20,-6 L20,-6 M-20,12 L10,12" stroke="#b8c0d8" stroke-width="5" stroke-linecap="round"/>')
def flask(t):
    o = (f'<path d="M-30,-130 L30,-130 L30,-40 L110,110 Q120,140 90,140 L-90,140 Q-120,140 -110,110 L-30,-40Z" fill="#e9f6ff" stroke="{OL}" stroke-width="9" stroke-linejoin="round"/>'
         f'<path d="M-62,40 L62,40 L104,116 Q110,128 92,128 L-92,128 Q-110,128 -104,116Z" fill="{MINT}"/>')
    for i in range(4):
        p = (t * 0.8 + i / 4) % 1
        o += f'<circle cx="{f(-30 + 20*i)}" cy="{f(110 - 230*p)}" r="{f(8 + 4*i % 3)}" fill="#fff" stroke="{OL}" stroke-width="4" opacity="{math.sin(p*math.pi):.2f}"/>'
    return o
def meter_bar(v, label, col):
    o = text(label, 0, -60, 40, "#fff")
    o += f'<rect x="-300" y="-24" width="600" height="48" rx="24" fill="#000" fill-opacity="0.3" stroke="{OL}" stroke-width="7"/>'
    return o + f'<rect x="-300" y="-24" width="{f(max(48, 600*v))}" height="48" rx="24" fill="{col}" stroke="{OL}" stroke-width="7"/>'
def comment_ic():
    return (f'<path d="M-70,-50 Q-70,-80 -40,-80 L40,-80 Q70,-80 70,-50 L70,10 Q70,40 40,40 L-10,40 L-44,72 L-36,40 L-40,40 Q-70,40 -70,10Z" fill="#fff" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>'
            f'<circle cx="-30" cy="-20" r="9" fill="{OL}"/><circle cx="0" cy="-20" r="9" fill="{OL}"/><circle cx="30" cy="-20" r="9" fill="{OL}"/>')

def cubes_fly(t, cx, cy, n=8, R=420, seed=5):
    o = ""; r = random.Random(seed)
    for i in range(n):
        a = r.uniform(0, 6.28) + t * 0.6; d = R * (0.7 + 0.3 * math.sin(t * 2 + i))
        o += G(cube(t, i * 0.7), cx + d * math.cos(a), cy + d * 0.75 * math.sin(a), 0.8, rot=(t * 90 + i * 40) % 360)
    return o

# ---------------- scenes ----------------
def s_open(t, t0):
    tired = t >= T0("tired") - 0.15
    art = cubes_fly(t, 540, 1000, 7, 430)
    art += brainy(540, 1010, 1.55, t, eyes="sleepy" if tired else "wide", mouth_="wavy" if tired else "scream", brows="tired" if tired else "worried",
                  rot=(-6 if tired else 3 * math.sin(t * 14)), blink_off=1, arms=((150, -30), (-150, 30)) if not tired else ((10, 0), (-10, 0)), legs=False)
    art += G(candybar(), 850, 1180, 0.75, rot=-24 + 5 * math.sin(t * 10))
    sub = ""
    if tired:
        sub = G(battery(0.12), 220, 1180, pop(t, T0("tired") - 0.15) * 1.1) + zzz(t, 860, 820, 1.3)
        sub += G(stamp("TIRED!", RED, 76), 540, 1215, slam(t, T0("tired") - 0.15), rot=-4)
    elif t >= T0("myth") - 0.1:
        sub = G(stamp("MYTH!", RED, 84), 540, 1215, slam(t, T0("myth") - 0.1), rot=-4)
    return thumb_open(t, art, ["SUGAR", "RUSH ="], "FAKE?!", "#3a0a2a", "#5e1a46", extra=sub)

def s_grab(t, t0):
    o = bgr("#2a1a4a", "#5a2a6a", "grb")
    o += brainy(540, 860, 0.95, t, eyes="happy", mouth_="grin", arms=((150, -30), (60, 10)), rot=4 * math.sin(t * 6))
    o += G(candybar(), 780, 700, 0.8 * pop(t, T("candy") - 0.1), rot=-18)
    if t >= T("energy") - 0.1:
        for i, (x, y) in enumerate(((230, 520), (860, 440), (200, 900))):
            o += G(bolt(), x, y, pop(t, T("energy") - 0.1 + 0.1 * i) * (1 + 0.08 * math.sin(t * 12 + i)), rot=-10 + 10 * i)
        o += P("QUICK ENERGY BOOST?", 540, 300, t, T("energy") - 0.1, 50)
    o += P("SOUND FAMILIAR?", 540, 1200, t, T("sound"), 48, "#fff")
    return o

def s_test(t, t0):
    o = rays(t, "#0a2a2a", "#123d3d", cy=820)
    o += G(flask(t), 540, 820, 1.5 * pop(t, t0 + 0.05), rot=4 * math.sin(t * 5))
    o += TT("SCIENTISTS TESTED IT!", 540, 300, t, T("scientists") - 0.1, 96, YEL)
    return o

def s_meta(t, t0):
    o = bgr("#0a1a2a", "#1a3a5a", "mta")
    o += NUM("2019", 540, 230, t, T("2019") - 0.05, 130, YEL)
    if t >= T("31") - 0.3:
        for i in range(31):
            tt = T("31") - 0.3 + 0.025 * i
            if t < tt: continue
            c, r = i % 8, i // 8
            o += G(paper(), 190 + c * 100, 480 + r * 110, pop(t, tt, 0.2), rot=-8 + (i * 7) % 16)
        o += TXT("31 STUDIES", 540, 960, t, T("31") - 0.05, 100, "#fff")
    if t >= T("1,300") - 0.1:
        o += NUM("1,300 ADULTS", 540, 1150, t, T("1,300") - 0.1, 96, YEL)
    return o

def s_measure(t, t0):
    o = bgr("#1a2a4a", "#2f4f8a", "msr")
    o += brainy(540, 760, 0.8, t, eyes="open", mouth_="smile", talk=talk(t) * 0.5, arms=((40, 10), (-40, -10)))
    o += cubes_fly(t, 540, 760, 5, 300, 8) if t >= T("sugar") - 0.1 else ""
    o += P("GIVE SUGAR…", 540, 260, t, T("gave"), 50)
    if t >= T("mood") - 0.1: o += G(meter_bar(0.5, "MOOD?", YEL), 540, 1110, pop(t, T("mood") - 0.1, 0.3))
    if t >= T("energy", 2) - 0.1: o += G(battery(0.5), 860, 470, pop(t, T("energy", 2) - 0.1)) + P("ENERGY?", 860, 580, t, T("energy", 2), 40, MINT, OL)
    return o

def s_found(t, t0):
    o = bgr("#2a0a30", "#5a1a5e", "fnd")
    no = t >= T("sugar", 2) - 0.1
    o += brainy(540, 820, 0.85, t, eyes="open" if not no else "tired", mouth_="flat", brows="tired" if no else None, arms=((20, 0), (-20, 0)))
    o += TT("GUESS WHAT THEY FOUND?", 540, 230, t, t0 + 0.05, 80, "#fff")
    if no:
        o += G(meter_bar(0.5 + 0.01 * math.sin(t * 8), "MOOD", YEL), 540, 470, 1.0)
        o += G(stamp("NOT HAPPIER!", RED, 76), 540, 1170, slam(t, T("happier") - 0.1), rot=-4) if t >= T("happier") - 0.1 else ""
    if t >= T("little") - 0.3: o += P("NOT EVEN A LITTLE!", 540, 600, t, T("little") - 0.3, 46)
    return o

def s_worse(t, t0):
    o = bgr("#30102a", "#6a1a3a", "wrs")
    lvl = 0.85 - 0.75 * ease(k(t, T("tired") - 0.3, 1.6))
    sleepy = t >= T("tired") - 0.2
    o += brainy(380, 860, 0.75, t, eyes="sleepy" if sleepy else "open", mouth_="wavy" if sleepy else "flat", brows="tired" if sleepy else None, rot=-5 * sleepy)
    if sleepy: o += zzz(t, 520, 640, 1.2)
    o += TXT("WORSE…", 540, 320, t, t0 + 0.05, 110, RED)
    if t >= T("1") - 0.2:
        o += G(clock(110, t, 0.6, 1), 820, 520, pop(t, T("1") - 0.2))
        o += NUM("1 HOUR", 820, 700, t, T("1") - 0.05, 80, YEL)
    if t >= T("tired") - 0.4: o += G(battery(lvl), 820, 880, pop(t, T("tired") - 0.4))
    o += P("MORE TIRED", 540, 1080, t, T("tired") - 0.1, 50, RED, "#fff")
    o += P("LESS ALERT", 540, 1200, t, T("alert") - 0.1, 50, RED, "#fff")
    return o

def s_crash(t, t0):
    o = rays(t, "#4a0a14", "#701426", cy=880) + speedlines(t)
    fall = ease(k(t, t0, 0.35))
    o += brainy(540, 880, 1.1, t, eyes="spiral", mouth_="wavy", rot=-70 * fall, squash=0.08 * fall, arms=((150, -40), (-150, 40)))
    o += G(burst("CRASH!", 70, YEL), 540, 360, slam(t, T("crash") - 0.1) * 0.9, rot=-6) if t >= T("crash") - 0.1 else ""
    o += TXT("THE SUGAR CRASH", 540, 200, t, t0 + 0.05, 86, "#fff")
    o += P("CRAZY, RIGHT?", 540, 1180, t, T("crazy"), 50)
    return o

def s_wild(t, t0):
    o = rays(t, "#5a0a1a", "#8a1a2a", cy=860) + speedlines(t)
    o += brainy(540, 900, 1.15, t, eyes="wide", mouth_="open", brows="up", arms=((150, -40), (-150, 40)), rot=4 * math.sin(t * 20), blink_off=1)
    o += TXT("BUT HERE'S", 540, 260, t, t0 + 0.05, 110, "#fff")
    o += TXT("THE WILD PART!", 540, 400, t, T("wild") - 0.1, 112, YEL)
    return o

def s_kids(t, t0):
    o = bgr("#10304a", "#2f6a9a", "kid")
    o += f'<rect x="0" y="420" width="40" height="900" fill="#c9a0ff" stroke="{OL}" stroke-width="6"/><rect x="1040" y="420" width="40" height="900" fill="#c9a0ff" stroke="{OL}" stroke-width="6"/>'
    u = (t - t0) * 1.6; ph = u % 2; xx = 140 + 800 * (ph if ph < 1 else 2 - ph)
    yy = 860 - 260 * abs(math.sin(u * math.pi * 1.5))
    o += kid(xx, yy, 0.55, t, eyes="wide", mouth_="grin", arms=((150, -40), (-150, 40)), rot=20 * math.sin(u * 6))
    o += TT("BOUNCING OFF THE WALLS?", 540, 250, t, T("kids") - 0.1, 76, "#fff")
    if t >= T("cake") - 0.2: o += G(cake(t), 540, 1170, pop(t, T("cake") - 0.2))
    return o

def s_exp(t, t0):
    o = bgr("#1a1040", "#3a2a7a", "exp")
    o += P("A FAMOUS EXPERIMENT", 540, 220, t, t0 + 0.1, 48, "#fff")
    o += coat(260, 900, 0.62) + brainy(260, 900, 0.62, t, eyes="open", mouth_="smile", talk=talk(t), legs=False)
    if t >= T("moms") - 0.15:
        o += mom(800, 880, 0.62 * pop(t, T("moms") - 0.15), t, eyes="wide" if t >= T("sugar", 5) - 0.1 else "open", mouth_="open" if t >= T("sugar", 5) - 0.1 else "smile")
        o += P("MOM", 800, 1150, t, T("moms"), 44, PURPLE, "#fff")
    if t >= T("told") - 0.1:
        b = (f'<path d="M-380,-120 Q-380,-170 -330,-170 L330,-170 Q380,-170 380,-120 L380,40 Q380,90 330,90 L-160,90 L-220,160 L-210,90 L-330,90 Q-380,90 -380,40Z" fill="#fff" stroke="{OL}" stroke-width="9" stroke-linejoin="round"/>'
             + text("YOUR SON JUST HAD", 0, -95, 56, OL, stroke=None) + text("A BIG DOSE OF SUGAR!", 0, 10, 60, RED, stroke=None))
        o += G(b, 540, 500, pop(t, T("told") - 0.1))
    return o

def s_zero(t, t0):
    o = bgr("#0e2a3a", "#1d4a6a", "zro")
    o += TXT("BUT THE TRUTH…", 540, 220, t, t0 + 0.05, 90, "#fff")
    o += G(cup("PLACEBO" if t >= T("placebo") - 0.1 else "DRINK"), 540, 800, pop(t, t0 + 0.1))
    if t >= T("zero") - 0.1:
        o += NUM("0", 220, 760, t, T("zero") - 0.1, 260, YEL) + TXT("SUGAR", 220, 930, t, T("zero"), 64, "#fff")
        o += G(cube(t, 0), 870, 720, 1.4) + G(f'<path d="M-80,-80 L80,80 M80,-80 L-80,80" stroke="{RED}" stroke-width="22" stroke-linecap="round"/>', 870, 720, pop(t, T("zero")))
    o += P("SUGAR-FREE PLACEBO!", 540, 1170, t, T("sugar-free") - 0.1, 50)
    return o

def s_rated(t, t0):
    o = bgr("#3a1a10", "#8a3a1a", "rtd")
    o += mom(300, 880, 0.6, t, eyes="wide", mouth_="open", brows="worried", talk=talk(t))
    o += kid(780, 920, 0.5, t, eyes="happy", mouth_="smile", rot=3 * math.sin(t * 2))
    o += P("CALM KID", 780, 1140, t, t0 + 0.4, 40, MINT, OL)
    if t >= T("rated") - 0.1:
        v = 0.25 + 0.72 * ease(k(t, T("rated"), 1.2))
        o += G(meter_bar(v, "HYPERACTIVE?", RED), 540, 480, pop(t, T("rated") - 0.1, 0.3))
    if t >= T("hyperactive") - 0.1:
        o += G(stamp("WAY MORE HYPER!", RED, 64), 540, 300, slam(t, T("hyperactive") - 0.1), rot=-4)
    return o

def s_why(t, t0):
    o = rays(t, "#2a0a40", "#40145e", cy=860)
    exp = t >= T("expected") - 0.2
    o += mom(540, 900, 0.85, t, eyes="happy" if not exp else "open", mouth_="smile", brows="up")
    o += TXT("WHY?!", 540, 260, t, t0 + 0.05, 150, YEL)
    if exp:
        th = (f'<ellipse cx="0" cy="0" rx="220" ry="140" fill="#fff" stroke="{OL}" stroke-width="8"/>'
              f'<circle cx="-150" cy="150" r="26" fill="#fff" stroke="{OL}" stroke-width="7"/><circle cx="-190" cy="200" r="14" fill="#fff" stroke="{OL}" stroke-width="6"/>')
        o += G(th + G(kid(0, 0, 0.32, t, eyes="wide", mouth_="grin", arms=((150, -40), (-150, 40)), rot=15 * math.sin(t * 10), legs=False), 0, 20), 720, 520, pop(t, T("expected") - 0.2))
        o += P("THEY EXPECTED IT!", 540, 1180, t, T("expected"), 50)
    if t >= T("heads") - 0.2:
        o += G(stamp("ALL IN THEIR HEADS!", MINT, 56), 540, 1180, slam(t, T("heads") - 0.2), rot=-3)
    return o

def s_end(t, t0):
    o = bgr("#3a1430", "#a8402a", "end")
    q = t >= T("comments") - 0.2
    if not q:
        o += G(candybar(), 540, 760, 1.3, rot=-8)
        o += G(f'<path d="M-200,-200 L200,200 M200,-200 L-200,200" stroke="{RED}" stroke-width="34" stroke-linecap="round"/>', 540, 760, pop(t, T("friend") - 0.3))
        o += TT("NEED REAL ENERGY?", 540, 260, t, T("next") - 0.1, 92, "#fff")
        o += P("NOT YOUR FRIEND!", 540, 1150, t, T("friend") - 0.3, 56, RED, "#fff")
    else:
        o += brainy(540, 900, 0.75, t, eyes="happy", mouth_="grin", arms=((150, -40), (-150, 40)), rot=5 * math.sin(t * 5), brows="up")
        o += G(comment_ic(), 540, 280, 1.3 * pop(t, T("comments") - 0.2))
        o += P("YOUR FAVORITE SUGARY SNACK?", 540, 480, t, T("comments"), 42)
        for i, (x, ic) in enumerate(((200, donut(70)), (880, cookie(64)), (200, candybar("")), )):
            tt = T("favorite") + 0.15 * i
            if t >= tt: o += G(ic, x, 720 if i < 2 else 1080, pop(t, tt) * (0.5 if i == 2 else 1), rot=10 * math.sin(t * 3 + i))
    return o

BEATS = [
    (0.0, lambda t: s_open(t, 0.0)),
    (OFF, lambda t: s_grab(t, OFF)),
    (T("well") - 0.1, lambda t: s_test(t, T("well") - 0.1)),
    (T("in") - 0.1, lambda t: s_meta(t, T("in") - 0.1)),
    (T("they") - 0.1, lambda t: s_measure(t, T("they") - 0.1)),
    (T("guess") - 0.25, lambda t: s_found(t, T("guess") - 0.25)),
    (T("worse") - 0.1, lambda t: s_worse(t, T("worse") - 0.1)),
    (T("that's") - 0.1, lambda t: s_crash(t, T("that's") - 0.1)),
    (T("but") - 0.1, lambda t: s_wild(t, T("but") - 0.1)),
    (T("kids") - 0.4, lambda t: s_kids(t, T("kids") - 0.4)),
    (T("famous") - 0.4, lambda t: s_exp(t, T("famous") - 0.4)),
    (T("but", 2) - 0.1, lambda t: s_zero(t, T("but", 2) - 0.1)),
    (T("yet") - 0.3, lambda t: s_rated(t, T("yet") - 0.3)),
    (T("why") - 0.1, lambda t: s_why(t, T("why") - 0.1)),
    (T("so") - 0.1, lambda t: s_end(t, T("so") - 0.1)),
]
HITS = [(0.0, 22, "#fff"), (T0("myth") - 0.1, 16, RED), (T0("tired") - 0.15, 14, RED), (T("energy") - 0.1, 8, YEL), (T("2019") - 0.05, 12, YEL),
        (T("31") - 0.05, 10, YEL), (T("1,300") - 0.1, 12, YEL), (T("happier") - 0.1, 14, RED), (T("1") - 0.05, 10, YEL), (T("crash") - 0.1, 20, RED),
        (T("wild") - 0.1, 14, YEL), (T("zero") - 0.1, 16, YEL), (T("hyperactive") - 0.1, 14, RED), (T("why") - 0.1, 10, YEL), (T("heads") - 0.2, 12, MINT)]
FX = [("impact", 0.0), ("whoosh", 0.05), ("impact", T0("myth") - 0.1), ("buzzer", T0("tired") - 0.15),
      ("pop", T("candy") - 0.1), ("ding", T("energy") - 0.1), ("pop", T("energy")), ("pop", T("sound")), ("pop", T("scientists") - 0.1),
      ("impact", T("2019") - 0.05), ("whoosh", T("31") - 0.3), ("impact", T("31") - 0.05), ("impact", T("1,300") - 0.1), ("pop", T("gave")), ("pop", T("mood") - 0.1),
      ("pop", T("energy", 2) - 0.1), ("pop", T("guess")), ("buzzer", T("happier") - 0.1), ("pop", T("little") - 0.3), ("impact", T("worse")), ("tick", T("1") - 0.2),
      ("impact", T("1") - 0.05), ("buzzer", T("tired") - 0.1), ("buzzer", T("alert") - 0.1), ("whoosh", T("that's")), ("impact", T("crash") - 0.1), ("pop", T("crazy")),
      ("impact", T("wild") - 0.1), ("pop", T("kids")), ("pop", T("cake") - 0.2), ("pop", T("famous") - 0.3), ("pop", T("moms") - 0.15), ("pop", T("told") - 0.1),
      ("impact", T("zero") - 0.1), ("ding", T("sugar-free") - 0.1), ("whoosh", T("rated")), ("impact", T("hyperactive") - 0.1), ("impact", T("why") - 0.1),
      ("ding", T("expected") - 0.2), ("impact", T("heads") - 0.2), ("buzzer", T("friend") - 0.3), ("pop", T("comments") - 0.2), ("pop", T("favorite")),
      ("pop", T("favorite") + 0.15), ("pop", T("favorite") + 0.3)]
setup(BEATS, HITS, FX, "ep008-sugar-rush-myth.mp4",
      "sugar rush myth tired candy energy boost scientists test studies adults mood happier worse hour alert crash wild kids walls cake "
      "famous experiment moms boys zero sugar-free placebo hyperactive expected heads friend comments snack")

if __name__ == "__main__": main(sys.argv)

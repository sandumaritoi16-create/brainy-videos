import os, sys, math, random
os.environ["EP_DIR"] = "/home/claude/ep007"
sys.path.insert(0, "/home/claude/toon")
from engine import *
OFF = float(open(EP + '/hook_off').read())
T = rehook_T(OFF)
T0 = lambda w, n=1: make3.T(w, n)  # includes hook words
SKIN, SKIN_D = "#ffd9b8", "#e9b48c"

def bighand(t=0.0, wiggle=0.0):
    """Cartoon hand, fingers up, palm centre at 0,0."""
    o = G(f'<rect x="-26" y="-130" width="52" height="150" rx="26" fill="{SKIN}" stroke="{OL}" stroke-width="8"/>', -118, 60, 1, rot=-48)
    for i, (fx, fl) in enumerate(((-84, 150), (-28, 182), (28, 170), (84, 132))):
        w = wiggle * 8 * math.sin(t * 14 + i)
        o += G(f'<rect x="-25" y="{-50-fl}" width="50" height="{fl+60}" rx="25" fill="{SKIN}" stroke="{OL}" stroke-width="8"/>'
               f'<path d="M-12,{f(-50-fl*0.38)} q12,7 24,0 M-12,{f(-50-fl*0.72)} q12,7 24,0" fill="none" stroke="{SKIN_D}" stroke-width="6" stroke-linecap="round"/>', fx, 0, 1, rot=w)
    o += f'<rect x="-114" y="-62" width="228" height="210" rx="70" fill="{SKIN}" stroke="{OL}" stroke-width="8"/>'
    for fx in (-84, -28, 28, 84):
        o += f'<path d="M{fx-14},-40 q14,-10 28,0" fill="none" stroke="{SKIN_D}" stroke-width="6" stroke-linecap="round"/>'
    return o

def pops(t, t0, pts, words=("CRACK!", "POP!", "POP!", "CRACK!")):
    o = ""
    for i, (x, y) in enumerate(pts):
        tt = t0 + 0.12 * i
        if t < tt: continue
        o += G(burst(words[i % len(words)], 34, YEL), x, y, pop(t, tt, 0.25) * (1 + 0.05 * math.sin(t * 20 + i)), rot=-12 + 9 * i)
    return o

def head_mirror():
    return (f'<path d="M-188,-64 Q0,-150 188,-64" fill="none" stroke="{OL}" stroke-width="26" stroke-linecap="round"/>'
            f'<path d="M-188,-64 Q0,-150 188,-64" fill="none" stroke="#e8eef8" stroke-width="12" stroke-linecap="round"/>'
            f'<circle cx="0" cy="-104" r="50" fill="#cfd8e6" stroke="{OL}" stroke-width="8"/><circle cx="0" cy="-104" r="16" fill="#fff" stroke="{OL}" stroke-width="5"/>')

def doctor(x, y, s, t, **kw):
    coat = (f'<path d="M-120,150 L-150,330 L150,330 L120,150Z" fill="#fff" stroke="{OL}" stroke-width="9" stroke-linejoin="round"/>'
            f'<path d="M-40,150 L0,240 L40,150" fill="none" stroke="{OL}" stroke-width="7"/>')
    return G(coat, x, y, s) + brainy(x, y, s, t, legs=False, **kw) + G(head_mirror(), x, y, s)

def trophy():
    return (f'<rect x="-90" y="150" width="180" height="40" rx="10" fill="#8a5a2b" stroke="{OL}" stroke-width="8"/>'
            f'<rect x="-26" y="70" width="52" height="84" fill="{YEL}" stroke="{OL}" stroke-width="8"/>'
            f'<path d="M-120,-60 q-70,0 -60,60 q10,50 80,50 M120,-60 q70,0 60,60 q-10,50 -80,50" fill="none" stroke="{OL}" stroke-width="26"/>'
            f'<path d="M-120,-60 q-70,0 -60,60 q10,50 80,50 M120,-60 q70,0 60,60 q-10,50 -80,50" fill="none" stroke="{YEL}" stroke-width="12"/>'
            f'<path d="M-130,-110 L130,-110 Q130,80 0,80 Q-130,80 -130,-110Z" fill="{YEL}" stroke="{OL}" stroke-width="9" stroke-linejoin="round"/>'
            f'<path d="M-90,-80 Q-86,20 -30,50" fill="none" stroke="#fff3b0" stroke-width="14" stroke-linecap="round"/>')

def confetti(t, t0, n=26, seed=3):
    if t < t0: return ""
    o = ""; r = random.Random(seed); u = t - t0
    for i in range(n):
        x = r.uniform(60, 1020); y = -40 + (u * r.uniform(260, 520) + r.uniform(0, 300)) % 1400
        col = (YEL, MINT, RED, BLUE, "#ff7aa8")[i % 5]
        o += G(f'<rect x="-12" y="-7" width="24" height="14" rx="3" fill="{col}"/>', x, y, 1, rot=(u * 300 + i * 40) % 360)
    return o

def comment_ic():
    return (f'<path d="M-70,-50 Q-70,-80 -40,-80 L40,-80 Q70,-80 70,-50 L70,10 Q70,40 40,40 L-10,40 L-44,72 L-36,40 L-40,40 Q-70,40 -70,10Z" fill="#fff" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>'
            f'<circle cx="-30" cy="-20" r="9" fill="{OL}"/><circle cx="0" cy="-20" r="9" fill="{OL}"/><circle cx="30" cy="-20" r="9" fill="{OL}"/>')

# ---------------- scenes ----------------
def s_open(t, t0):
    sc = 1.55
    art = brainy(540, 1010, sc, t, eyes="wide", mouth_="scream", brows="worried", rot=3 * math.sin(t * 14), blink_off=1,
                 arms=((150, -30), (-150, 30)), legs=False)
    art += G(bighand(t, 1.0), 870, 880, 0.8, rot=14 + 4 * math.sin(t * 16))
    art += pops(t, 0.0, ((770, 700), (975, 760), (880, 610)))
    sub = ""
    if t >= T0("50") - 0.15:
        sub = G(stamp("50 YEARS!", RED, 76), 540, 1215, slam(t, T0("50") - 0.15), rot=-4)
    elif t >= T0("one") - 0.1:
        sub = G(stamp("ONLY 1 HAND!", RED, 64), 540, 1215, slam(t, T0("one") - 0.1), rot=-4)
    return thumb_open(t, art, ["CRACKING", "KNUCKLES ="], "ARTHRITIS?!", "#2a0f3a", "#4a1f66", extra=sub)

def s_told(t, t0):
    o = bgr("#2a1a4a", "#5a2a6a", "tld")
    worried = t >= T("wreck") - 0.1
    o += brainy(540, 860, 0.95, t, eyes="wide" if worried else "open", mouth_="frown" if worried else "flat", brows="worried",
                arms=((40, 10), (-40, -10)), rot=2 * math.sin(t * 20) * worried)
    if t >= T("told") - 0.1:
        b = (f'<path d="M-330,-110 Q-330,-170 -270,-170 L270,-170 Q330,-170 330,-110 L330,40 Q330,100 270,100 L-60,100 L-120,170 L-110,100 L-270,100 Q-330,100 -330,40Z" fill="#fff" stroke="{OL}" stroke-width="9" stroke-linejoin="round"/>'
             + text("STOP CRACKING!", 0, -95, 64, RED, stroke=None) + text("YOU'LL GET ARTHRITIS!", 0, 10, 50, OL, stroke=None))
        o += G(b, 540, 360, pop(t, T("told") - 0.1))
    if worried:
        o += G(bighand(t, 0.6), 220, 960, 0.6, rot=-10 + 6 * math.sin(t * 25))
        o += G(f'<path d="M-70,-70 L70,70 M70,-70 L-70,70" stroke="{RED}" stroke-width="22" stroke-linecap="round"/>', 220, 880, pop(t, T("wreck")))
    o += P("SOUND FAMILIAR?", 540, 1200, t, T("sound"), 48)
    return o

def s_pop(t, t0):
    o = rays(t, "#3a1060", "#4e1a7e", cy=820)
    o += G(bighand(t, 1.0), 540, 900, 1.35, rot=4 * math.sin(t * 18))
    o += pops(t, T("pop") - 0.05, ((360, 520), (720, 470), (540, 360)), ("POP!", "POP?", "POP!"))
    o += TXT("WHAT IS THAT POP?!", 540, 230, t, T("what") - 0.05, 86, YEL)
    return o

def s_mri(t, t0):
    o = bgr("#0a1a2a", "#1a3a5a", "mri")
    o += NUM("2015", 300, 250, t, T("2015") - 0.05, 130, YEL)
    o += P("CANADA", 760, 250, t, T("canada"), 54, RED, "#fff")
    if t >= T("mri") - 0.3:
        u = ease(k(t, T("mri") - 0.3, 0.4))
        o += G(f'<rect x="-400" y="-260" width="800" height="520" rx="240" fill="#dfe8f5" stroke="{OL}" stroke-width="12"/>'
               f'<ellipse cx="0" cy="0" rx="250" ry="200" fill="#0a1a2a" stroke="{OL}" stroke-width="10"/>'
               , 540, 760, 0.6 + 0.4 * u)
        o += P("MRI SCANNER", 540, 470, t, T("mri"), 40, MINT, OL)
    pull = ease(k(t, T("pulled"), 0.7)) * (1 - 0.7 * k(t, T("cracked"), 0.1))
    fx = 540 - 40 * pull
    fing = (f'<rect x="-320" y="-34" width="300" height="68" rx="34" fill="{SKIN}" stroke="{OL}" stroke-width="8"/>'
            f'<path d="M-140,-18 q-8,18 0,36 M-240,-18 q-8,18 0,36" fill="none" stroke="{SKIN_D}" stroke-width="6" stroke-linecap="round"/>')
    o += G(fing, fx + 160, 760)
    if t >= T("pulled") - 0.2:
        o += f'<path d="M{f(fx-150)},760 L40,760" stroke="#c9c9d9" stroke-width="12"/><path d="M{f(fx-150)},760 L40,760" stroke="{OL}" stroke-width="3" stroke-dasharray="14 10"/>'
        o += P("PULL…", 200, 1000, t, T("pulled"), 44, "#fff")
    if t >= T("cracked"):
        o += G(burst("CRACK!", 64, YEL), 620, 600, slam(t, T("cracked")) * 0.8, rot=-8)
    return o

def joint(t, gap, bub):
    o = f'<ellipse cx="540" cy="780" rx="{f(170+gap*0.6)}" ry="230" fill="#7fd0ff" fill-opacity="0.55" stroke="{BLUE}" stroke-width="8"/>'
    for sx in (-1, 1):
        x0 = 540 + sx * (gap / 2 + 20)
        o += (f'<path d="M{f(x0)},640 Q{f(x0 + sx*-60)},780 {f(x0)},920 L{f(x0 + sx*330)},880 L{f(x0 + sx*330)},680Z" fill="#fbf1dc" stroke="{OL}" stroke-width="9" stroke-linejoin="round"/>')
    if bub > 0:
        o += G(f'<circle r="70" fill="#fff" fill-opacity="0.85" stroke="{OL}" stroke-width="7"/><circle cx="-24" cy="-26" r="16" fill="#fff"/>', 540, 780, bub * (1 + 0.04 * math.sin(t * 12)))
    return o

def s_bubble(t, t0):
    o = bgr("#0e2a3a", "#1d4a6a", "bub")
    o += TXT("GUESS WHAT THEY SAW?", 540, 230, t, t0 + 0.05, 74, "#fff")
    bub = back(k(t, T("gas"), 0.45)) if t >= T("gas") else 0
    o += joint(t, 30 + 80 * ease(k(t, T("gas") - 0.3, 0.4)), bub)
    o += P("JOINT FLUID", 540, 470, t, T("joint"), 42, BLUE, "#fff")
    if t >= T("gas"): o += P("GAS BUBBLE!", 540, 1090, t, T("gas"), 48)
    if t >= T("third") - 0.1:
        o += G(stamp("UNDER 1/3 SECOND", RED, 58), 540, 1220, slam(t, T("third") - 0.1), rot=-3)
    if t >= T("bubble", 2) - 0.1:
        o += G(burst("= POP!", 50, YEL), 830, 620, pop(t, T("bubble", 2) - 0.1), rot=10)
    return o

def s_wait(t, t0):
    o = bgr("#1a3a2a", "#2f6a4a", "wai")
    if t < T("once") - 0.1:
        o += brainy(540, 820, 1.0, t, eyes="happy", mouth_="grin", arms=((150, -40), (-150, 40)), rot=6 * math.sin(t * 8))
        o += TXT("CRAZY, RIGHT?!", 540, 320, t, t0 + 0.05, 104, YEL)
        return o
    o += G(bighand(t, 0.0), 300, 900, 0.75, rot=-8)
    o += G(clock(170, t, 2.0, 9), 730, 760, pop(t, T("once") - 0.1))
    if t >= T("15") - 0.05:
        o += NUM("15", 730, 1040, t, T("15") - 0.05, 170, YEL)
        o += TXT("MINUTES", 730, 1170, t, T("minutes"), 64, "#fff")
    o += P("RECHARGE TIME", 540, 330, t, T("wait"), 50, MINT, OL)
    if t >= T("again") - 0.2: o += G(stamp("THEN AGAIN!", MINT, 46), 300, 600, pop(t, T("again") - 0.2), rot=-6)
    return o

def s_wild(t, t0):
    o = rays(t, "#5a0a1a", "#8a1a2a", cy=860) + speedlines(t)
    o += brainy(540, 900, 1.15, t, eyes="wide", mouth_="open", brows="up", arms=((150, -40), (-150, 40)), rot=4 * math.sin(t * 20), blink_off=1)
    o += TXT("BUT HERE'S", 540, 260, t, t0 + 0.05, 110, "#fff")
    o += TXT("THE WILD PART!", 540, 400, t, T("wild") - 0.1, 112, YEL)
    return o

def s_unger(t, t0):
    o = bgr("#10204a", "#2f4f9a", "ung")
    o += doctor(540, 800, 0.82, t, eyes="open", mouth_="smile", talk=talk(t) * 0.6, arms=((150, -20), (20, 0)))
    o += P("DR. DONALD UNGER", 540, 250, t, T("dr"), 52, "#fff")
    if t >= T("left") - 0.1:
        o += G(bighand(t, 1.0), 860, 640, 0.55, rot=18)
        o += P("LEFT HAND", 860, 400, t, T("left") - 0.1, 40, YEL)
        o += pops(t, T("left"), ((800, 470), (960, 520)))
    if t >= T("twice") - 0.1: o += P("2X A DAY", 220, 600, t, T("twice") - 0.1, 46, MINT, OL)
    if t >= T("50") - 0.1:
        o += NUM("50 YEARS", 540, 1180, t, T("50") - 0.1, 130, YEL)
    return o

def s_hands(t, t0):
    o = bgr("#1a1040", "#3a2a7a", "hnd")
    o += G(bighand(t, 0.0), 300, 820, 0.85)
    o += text("RIGHT", 300, 1080, 54, "#fff")
    if t >= T("never") - 0.1:
        o += G(stamp("NEVER!", RED, 64), 300, 840, slam(t, T("never") - 0.1), rot=-6)
    o += G(bighand(t, 1.0 if t >= T("36,000") - 0.2 else 0.0), 780, 820, 0.85)
    o += text("LEFT", 780, 1080, 54, YEL)
    if t >= T("36,000") - 0.2:
        r = random.Random(2)
        for i in range(9):
            tt = T("36,000") - 0.2 + 0.09 * i
            o += G(burst(("CRACK!", "POP!")[i % 2], 28, YEL), 780 + r.uniform(-180, 180), 600 + r.uniform(-140, 140), pop(t, tt, 0.2), rot=r.uniform(-20, 20)) if t >= tt else ""
        o += NUM("36,000", 540, 250, t, T("36,000") - 0.1, 160, YEL)
        o += TXT("CRACKS!", 540, 400, t, T("cracks"), 80, "#fff")
    return o

def s_verdict(t, t0):
    o = bgr("#2a0a30", "#5a1a5e", "vrd")
    o += TXT("50 YEARS LATER…", 540, 220, t, t0 + 0.05, 80, "#fff")
    for x in (300, 780):
        o += G(bighand(t, 0.0), x, 920, 0.75)
    nei = t >= T("neither") - 0.1
    if not nei and t >= T("which") - 0.1:
        o += TXT("WHICH ONE GOT", 540, 350, t, T("which") - 0.1, 70, "#fff")
        o += TXT("ARTHRITIS?", 540, 450, t, T("arthritis") - 0.1, 82, RED)
        for x in (300, 780): o += G(text("?", 0, 0, 150, YEL), x, 620, pop(t, T("which")), rot=10 * math.sin(t * 6))
    if nei:
        for x in (300, 780): o += G(f'<circle r="76" fill="#fff" stroke="{OL}" stroke-width="8"/>' + check(), x, 620, pop(t, T("neither") - 0.1))
        o += G(stamp("NEITHER!", MINT, 96), 540, 1180, slam(t, T("neither") - 0.1), rot=-4)
    if t >= T("same") - 0.1: o += P("BOTH THE SAME", 540, 380, t, T("same") - 0.1, 50, YEL)
    return o

def s_ig(t, t0):
    o = rays(t, "#3a2a08", "#5a4210", cy=760)
    o += G(trophy(), 540, 760, 1.4 * pop(t, t0 + 0.05), rot=3 * math.sin(t * 4))
    o += TXT("IG NOBEL PRIZE!", 540, 300, t, T("ig") - 0.1, 104, YEL)
    o += P("A REAL AWARD FOR FUNNY SCIENCE", 540, 1150, t, T("prize"), 36, "#fff")
    return o + confetti(t, T("ig"))

def s_study(t, t0):
    o = bgr("#0e2a2a", "#1d5a5a", "std")
    o += P("ANOTHER STUDY", 540, 210, t, t0 + 0.1, 44, "#fff")
    o += NUM("215", 360, 380, t, T("215") - 0.05, 150, YEL)
    o += TXT("PEOPLE", 700, 390, t, T("people"), 84, "#fff")
    if t >= T("crackers") - 0.1:
        a = ease(k(t, T("crackers") - 0.1, 0.8))
        base = 1170
        for x, v, lab, col in ((330, 18.1, "CRACKERS", YEL), (750, 21.5, "NON-CRACKERS", MINT)):
            h = 17 * v * a
            o += f'<rect x="{x-110}" y="{f(base-h)}" width="220" height="{f(h)}" rx="18" fill="{col}" stroke="{OL}" stroke-width="8"/>'
            o += text(f"{v}%", x, base - h - 50, 64, "#fff") + text(lab, x, base + 50, 40, "#fff")
        if t < T("arthritis", 2) - 0.1: o += P("HAD ARTHRITIS", 540, 590, t, T("crackers"), 44, RED, "#fff")
    if t >= T("arthritis", 2) - 0.1:
        o += G(stamp("NO LINK!", RED, 80), 540, 590, slam(t, T("arthritis", 2) - 0.1), rot=-5)
    return o

def s_end(t, t0):
    o = bgr("#3a1430", "#a8402a", "end")
    q = t >= T("comments") - 0.2
    o += brainy(540, 860, 0.85, t, eyes="happy", mouth_="grin", arms=((150, -40), (-150, 40)), rot=5 * math.sin(t * 5), brows="up")
    o += G(bighand(t, 0.4), 200, 1060, 0.5, rot=-14) + G(bighand(t, 0.4), 880, 1060, 0.5, rot=14)
    if not q:
        o += TXT("YOUR HANDS", 540, 230, t, T("no") - 0.1, 100, "#fff")
        o += TXT("ARE NOT DOOMED!", 540, 360, t, T("doomed") - 0.2, 96, YEL)
        if t >= T("hurts") - 0.2:
            o += P("PAIN OR SWELLING? SEE A DOCTOR", 540, 520, t, T("hurts") - 0.2, 38, "#fff")
    else:
        o += G(comment_ic(), 540, 300, 1.3 * pop(t, T("comments") - 0.2))
        o += P("ARE YOU A KNUCKLE CRACKER?", 540, 500, t, T("comments"), 44)
    return o

BEATS = [
    (0.0, lambda t: s_open(t, 0.0)),
    (OFF, lambda t: s_told(t, OFF)),
    (T("so") - 0.1, lambda t: s_pop(t, T("so") - 0.1)),
    (T("in") - 0.1, lambda t: s_mri(t, T("in") - 0.1)),
    (T("guess") - 0.3, lambda t: s_bubble(t, T("guess") - 0.3)),
    (T("crazy") - 0.1, lambda t: s_wait(t, T("crazy") - 0.1)),
    (T("but") - 0.1, lambda t: s_wild(t, T("but") - 0.1)),
    (T("dr") - 0.1, lambda t: s_unger(t, T("dr") - 0.1)),
    (T("right", 2) - 0.1, lambda t: s_hands(t, T("right", 2) - 0.1)),
    (T("after") - 0.2, lambda t: s_verdict(t, T("after") - 0.2)),
    (T("he") - 0.1, lambda t: s_ig(t, T("he") - 0.1)),
    (T("study") - 0.3, lambda t: s_study(t, T("study") - 0.3)),
    (T("no") - 0.2, lambda t: s_end(t, T("no") - 0.2)),
]
HITS = [(0.0, 22, "#fff"), (T0("one") - 0.1, 12, RED), (T0("50") - 0.15, 16, RED), (T("wreck"), 10, RED), (T("pop"), 14, YEL), (T("cracked"), 16, YEL),
        (T("gas"), 10, BLUE), (T("third") - 0.1, 12, RED), (T("15") - 0.05, 12, YEL), (T("wild") - 0.1, 14, YEL), (T("50") - 0.1, 14, YEL),
        (T("never") - 0.1, 10, RED), (T("36,000") - 0.1, 18, YEL), (T("neither") - 0.1, 16, MINT), (T("ig") - 0.1, 12, YEL), (T("arthritis", 2) - 0.1, 14, RED)]
FX = [("impact", 0.0), ("whoosh", 0.05), ("pop", 0.12), ("pop", 0.24), ("impact", T0("one") - 0.1), ("impact", T0("50") - 0.15),
      ("pop", T("told") - 0.1), ("buzzer", T("wreck")), ("pop", T("sound")), ("pop", T("pop") - 0.05), ("pop", T("pop") + 0.07), ("pop", T("pop") + 0.19),
      ("impact", T("2015") - 0.05), ("pop", T("canada")), ("whoosh", T("mri") - 0.3), ("whoosh", T("pulled")), ("impact", T("cracked")),
      ("pop", T("gas")), ("pop", T("joint")), ("impact", T("third") - 0.1), ("ding", T("bubble", 2) - 0.1), ("pop", T("crazy")),
      ("tick", T("once")), ("tick", T("once") + 0.5), ("impact", T("15") - 0.05), ("pop", T("wait")), ("ding", T("again") - 0.2),
      ("impact", T("wild") - 0.1), ("pop", T("dr")), ("pop", T("left") - 0.1), ("pop", T("left")), ("pop", T("left") + 0.12), ("pop", T("twice") - 0.1), ("impact", T("50") - 0.1),
      ("buzzer", T("never") - 0.1), ("impact", T("36,000") - 0.1), ("pop", T("cracks")), ("pop", T("which")), ("impact", T("neither") - 0.1), ("ding", T("same") - 0.1),
      ("ding", T("ig") - 0.1), ("impact", T("215") - 0.05), ("pop", T("crackers")), ("impact", T("arthritis", 2) - 0.1), ("pop", T("doomed") - 0.2),
      ("pop", T("hurts") - 0.2), ("pop", T("comments") - 0.2)]
setup(BEATS, HITS, FX, "ep007-knuckle-cracking.mp4",
      "knuckle knuckles cracking cracked crack pop arthritis mri scanner canada gas bubble third second wait minutes wild unger left twice "
      "never cracks neither same nobel prize study people crackers doomed doctor comments")

if __name__ == "__main__": main(sys.argv)

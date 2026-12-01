import os, sys, math, random
os.environ["EP_DIR"] = "/home/claude/ep003"
sys.path.insert(0, "/home/claude/toon")
from engine import *
OFF = float(open(EP + '/hook_off').read())
T = rehook_T(OFF)
T0 = lambda w, n=1: make3.T(w, n)  # includes hook words

GUT, GUT_D = "#ff9a8a", "#e0675a"
COIL = "M-150,-90 H150 Q200,-90 200,-45 Q200,0 150,0 H-150 Q-200,0 -200,45 Q-200,90 -150,90 H150"
NEUR = [(-110, -90), (0, -90), (110, -90), (190, -40), (90, 0), (-40, 0), (-160, 10), (-190, 60), (-90, 90), (30, 90), (140, 90)]

def gut(t, mood="open", mouth_="smile", talk_=0.0, glow=0.0, hat=None):
    o = f'<ellipse cx="0" cy="170" rx="210" ry="22" fill="#000" opacity="0.25"/>'
    o += f'<path d="{COIL}" fill="none" stroke="{OL}" stroke-width="74" stroke-linecap="round" stroke-linejoin="round"/>'
    o += f'<path d="{COIL}" fill="none" stroke="{GUT}" stroke-width="58" stroke-linecap="round" stroke-linejoin="round"/>'
    o += f'<path d="{COIL}" fill="none" stroke="#ffc4b8" stroke-width="12" stroke-linecap="round" stroke-dasharray="30 60" opacity="0.7"/>'
    if glow > 0:
        for i, (x, y) in enumerate(NEUR):
            a = glow * (0.6 + 0.4 * math.sin(t * 6 + i))
            o += f'<circle cx="{x}" cy="{y}" r="13" fill="{YEL}" stroke="{OL}" stroke-width="4" opacity="{a:.2f}"/>'
            if i: px, py = NEUR[i - 1]; o += f'<line x1="{px}" y1="{py}" x2="{x}" y2="{y}" stroke="{YEL}" stroke-width="5" opacity="{0.6*a:.2f}"/>'
    o += G(face(mood, mouth_, 1.5, t=t, talk=talk_), 0, -92)
    if hat == "brain":
        o += G(f'<path d="{blobpath(70, 52, 8, 0.07)}" fill="{PINK}" stroke="{OL}" stroke-width="7"/>'
               + "".join(f'<path d="{d}" transform="scale(0.35)" fill="none" stroke="{PINK_D}" stroke-width="10" stroke-linecap="round"/>' for d in FOLDS[:4]), 0, -190)
    if hat == "crown":
        o += f'<path d="M-60,-150 L-60,-210 L-30,-180 L0,-220 L30,-180 L60,-210 L60,-150Z" fill="{YEL}" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
    if hat == "glasses":
        o += f'<g transform="translate(0,-88)"><circle cx="-39" cy="6" r="30" fill="none" stroke="{OL}" stroke-width="8"/><circle cx="39" cy="6" r="30" fill="none" stroke="{OL}" stroke-width="8"/><line x1="-9" y1="6" x2="9" y2="6" stroke="{OL}" stroke-width="8"/></g>'
    return o

def butterfly(t, ph, col):
    fl = 0.35 + 0.65 * abs(math.sin(t * 12 + ph))
    w = (f'<ellipse cx="-30" cy="-14" rx="30" ry="24" fill="{col}" stroke="{OL}" stroke-width="5"/><ellipse cx="-24" cy="20" rx="20" ry="16" fill="{col}" stroke="{OL}" stroke-width="5"/>')
    return (f'<g transform="scale({fl:.2f},1)">{w}</g><g transform="scale({-fl:.2f},1)">{w}</g>'
            f'<rect x="-6" y="-30" width="12" height="60" rx="6" fill="{OL}"/>')

def arrow(x, y, up=True, col=YEL, s=1.0):
    d = "M0,-60 L40,-10 L16,-10 L16,60 L-16,60 L-16,-10 L-40,-10Z"
    return G(f'<path d="{d}" fill="{col}" stroke="{OL}" stroke-width="6" stroke-linejoin="round"/>', x, y, s, rot=0 if up else 180)

def bubble(s, x, y, sc=1.0, size=40, flip=False):
    w = len(s) * size * 0.62 + 56
    tail = "M-10,40 L-40,80 L20,42" if not flip else "M10,40 L40,80 L-20,42"
    return G(f'<rect x="{f(-w/2)}" y="-44" width="{f(w)}" height="88" rx="44" fill="#fff" stroke="{OL}" stroke-width="7"/>'
             f'<path d="{tail}" fill="#fff" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/><rect x="-32" y="32" width="64" height="14" fill="#fff"/>'
             + text(s, 0, 14, size, OL, stroke=None), x, y, sc)

# ---------- scenes ----------
def s_hook(t, t0):
    o = bgr("#3a0a22", "#9a2a4a", "hk") + '<circle cx="540" cy="820" r="460" fill="url(#glowR)" opacity="0.35"/>'
    o += G(gut(t, "open", "grin", talk(t) * 0.4, hat="brain"), 540, 860, 1.25 * pop(t, 0.1))
    o += TXT("YOUR GUT HAS", 540, 220, t, 0.0, 96) + TXT("ITS OWN BRAIN", 540, 350, t, T("own"), 110, YEL)
    if t >= T("seriously"): o += G(stamp("SERIOUSLY.", RED, 62), 540, 1180, slam(t, T("seriously")), rot=-5)
    return o

def s_tube(t, t0):
    o = bgr("#2a0a1a", "#7a2a3a", "tb")
    unroll = ease(k(t, t0, 2.2))
    L = 3000
    path = "M120,520 H960 Q1010,520 1010,580 Q1010,640 960,640 H120 Q70,640 70,700 Q70,760 120,760 H960 Q1010,760 1010,820 Q1010,880 960,880 H120 Q70,880 70,940 Q70,1000 120,1000 H960"
    o += f'<path d="{path}" fill="none" stroke="{OL}" stroke-width="60" stroke-linecap="round" stroke-dasharray="{L*unroll:.0f} {L}"/>'
    o += f'<path d="{path}" fill="none" stroke="{GUT}" stroke-width="46" stroke-linecap="round" stroke-dasharray="{L*unroll:.0f} {L}"/>'
    o += P("DIGESTIVE TRACT", 540, 230, t, t0 + 0.2, 46)
    o += NUM("9 METERS", 540, 380, t, T("9"), 130)
    if t >= T("hidden"):
        r = random.Random(3)
        nodes = [(r.uniform(120, 960), r.choice((520, 640, 760, 880, 1000))) for _ in range(26)]
        a = ease(k(t, T("hidden"), 1.0))
        for i, (x, y) in enumerate(nodes):
            if i / len(nodes) > a: break
            if i: o += f'<line x1="{f(nodes[i-1][0])}" y1="{nodes[i-1][1]}" x2="{f(x)}" y2="{y}" stroke="{YEL}" stroke-width="5" opacity="0.55"/>'
            o += f'<circle cx="{f(x)}" cy="{y}" r="{f(12+4*math.sin(t*6+i))}" fill="{YEL}" stroke="{OL}" stroke-width="4"/>'
        o += P("NERVE CELLS", 540, 1150, t, T("nerve"), 44, YEL)
    return o

def s_ens(t, t0):
    o = bgr("#1a1040", "#4a2a8a", "ens") + '<circle cx="540" cy="820" r="420" fill="url(#glowY)" opacity="0.3"/>'
    o += G(gut(t, "happy" if t > T("second") else "open", "grin", glow=fade(t, t0, 0.5), hat="brain" if t >= T("second") else None), 540, 860, 1.25)
    o += P("ENTERIC NERVOUS SYSTEM", 540, 230, t, T("enteric"), 42, "#fff")
    o += TXT("2ND BRAIN", 540, 380, t, T("second"), 140, YEL)
    return o

def s_count(t, t0):
    o = bgr("#0e2a3a", "#1d5a7a", "cnt")
    o += NUM("100s OF MILLIONS", 540, 260, t, T("hundreds"), 92)
    o += P("OF NEURONS", 540, 380, t, T("neurons"), 46)
    base = 1180; a = ease(k(t, T("more"), 0.9))
    if t >= T("more") - 0.1:
        for x, h, col, lab in ((310, 380 * a, "#9fd3ff", "SPINAL CORD"), (770, 520 * a, GUT, "GUT")):
            o += f'<rect x="{x-110}" y="{f(base-h)}" width="220" height="{f(h)}" rx="26" fill="{col}" stroke="{OL}" stroke-width="9"/>'
            o += text(lab, x, base + 52, 40, "#fff")
        if t >= T("cord"): o += TXT("MORE!", 770, 590, t, T("cord"), 90, YEL)
    return o

def s_boss(t, t0):
    u = t - t0
    o = bgr("#3a1430", "#a8402a", "bos")
    path = "M80,760 H1000"
    o += f'<path d="{path}" stroke="{OL}" stroke-width="150" stroke-linecap="round"/><path d="{path}" stroke="{GUT}" stroke-width="130" stroke-linecap="round"/>'
    sq = T("squeezes")
    for i in range(4):
        x = (u * 180 + i * 260) % 1100 - 20 if t >= sq else 200 + i * 220
        wob = 1 + 0.15 * math.sin(t * 8 + i) if t >= T("mixes") else 1
        o += G(f'<path d="{blobpath(46, 34, 6, 0.1, t+i)}" fill="#c98a3a" stroke="{OL}" stroke-width="6"/>', x, 760, wob)
    for i in range(6):  # squeeze rings
        x = (u * 180 + i * 180) % 1100 - 20
        o += f'<ellipse cx="{f(x)}" cy="760" rx="16" ry="{f(70 - 14*math.sin(u*6+i))}" fill="{GUT_D}" opacity="0.55"/>'
    o += G(gut(t, "open", "grin", talk(t) * 0.5, hat="crown"), 540, 420, 0.7 * pop(t, t0))
    o += P("RUNS THE SHOW", 540, 230, t, t0 + 0.2, 46)
    o += P("SQUEEZE", 220, 940, t, sq, 38, "#fff") + P("MIX", 540, 940, t, T("mixes"), 38, "#fff") + P("SPEED", 860, 940, t, T("fast"), 38, "#fff")
    if t >= T("without"):
        o += brainy(540, 1170, 0.4 * pop(t, T("without")), t, eyes="wide", mouth_="open", legs=False) + TXT("?", 660, 1080, t, T("asking"), 90, YEL)
    return o

def s_vagus(t, t0):
    o = bgr("#0a1a3a", "#1a3a7a", "vag")
    o += TXT("THE WILD PART", 540, 210, t, t0, 100, YEL)
    tb = T("gut", 2)
    o += brainy(540, 470, 0.55 * pop(t, T("brain", 3) - 0.2), t, eyes="open", mouth_="smile", legs=False)
    o += G(gut(t, "open", "smile"), 540, 1120, 0.6 * pop(t, tb))
    if t >= T("connected"):
        L = 520; a = ease(k(t, T("connected"), 1.0))
        d = "M540,600 C460,700 620,780 540,860 C460,940 620,980 540,1040"
        o += f'<path d="{d}" fill="none" stroke="{OL}" stroke-width="30" stroke-linecap="round" stroke-dasharray="{L*a:.0f} {L}"/>'
        o += f'<path d="{d}" fill="none" stroke="{YEL}" stroke-width="18" stroke-linecap="round" stroke-dasharray="{L*a:.0f} {L}"/>'
    o += P("VAGUS NERVE", 790, 820, t, T("vagus"), 46, YEL)
    return o

def s_dir(t, t0):
    o = bgr("#0a1a3a", "#1a3a7a", "dir")
    o += brainy(540, 400, 0.5, t, eyes="open", mouth_="flat", legs=False, talk=0)
    o += G(gut(t, "open", "grin", talk(t) * 0.6), 540, 1080, 0.55)
    flip = ease(k(t, T("90%"), 0.5))
    for i in range(10):
        x = 190 + i * 78
        up = flip > 0 and i < 9
        y = 760 + 30 * math.sin(t * 4 + i)
        col = MINT if up else "#9fd3ff"
        o += arrow(x, y, up, col, 0.85 * (pop(t, t0 + 0.05 * i)))
    if t < T("90%"): o += P("BRAIN → ORDERS?", 540, 230, t, t0 + 0.1, 44, "#fff")
    else:
        o += NUM("90%", 540, 230, t, T("90%"), 150, MINT)
        o += P("GUT → BRAIN", 540, 600, t, T("way"), 46, MINT, OL)
    return o

def s_butter(t, t0):
    o = bgr("#2a1a4a", "#6a3a8a", "btf")
    o += brainy(540, 640, 0.85, t, eyes="wide", mouth_="wavy", arms=((30, 10), (-40, -20)), rot=2 * math.sin(t * 20), blink_off=1)
    o += G(f'<rect x="-120" y="-150" width="240" height="300" rx="14" fill="#fff" stroke="{OL}" stroke-width="8"/>'
           + text("EXAM", 0, -80, 48, OL, stroke=None) + "".join(f'<rect x="-80" y="{-30+i*44}" width="160" height="12" rx="6" fill="#ccd"/>' for i in range(4)),
           860, 600, pop(t, T("exam")), rot=8)
    cols = (YEL, MINT, "#ff7aa8", BLUE, ORANGE)
    for i in range(6):
        x = 540 + 260 * math.sin(t * 1.3 + i * 1.1); y = 1000 + 120 * math.sin(t * 1.9 + i * 2)
        o += G(butterfly(t, i, cols[i % 5]), x, y, 0.9 * pop(t, T("butterflies") + 0.1 * i))
    return o

def s_knot(t, t0):
    o = bgr("#3a0a1a", "#7a1a2a", "knt")
    o += G(f'<rect x="-90" y="-160" width="180" height="320" rx="30" fill="#2a2a3a" stroke="{OL}" stroke-width="8"/><rect x="-74" y="-130" width="148" height="250" rx="12" fill="#e9f0ff"/>'
           + text("BAD", 0, -30, 46, RED, stroke=None) + text("NEWS", 0, 30, 46, RED, stroke=None), 300, 560, pop(t, T("bad") - 0.3), rot=-8)
    o += G(gut(t, "angry", "frown"), 680, 900, 0.9, rot=4 * math.sin(t * 9))
    o += G(f'<path d="M-60,0 C-60,-60 60,-60 60,0 C60,60 -60,60 -60,0 M-90,-30 C-20,40 20,-40 90,30" fill="none" stroke="{RED}" stroke-width="18" stroke-linecap="round"/>', 680, 920, pop(t, T("knot")))
    o += P("KNOT IN YOUR STOMACH", 540, 230, t, T("knot"), 42, RED, "#fff")
    return o

def s_talk(t, t0):
    o = bgr("#10204a", "#2f4f9a", "tlk")
    o += brainy(300, 560, 0.6, t, eyes="open", mouth_="smile", talk=talk(t), legs=False, look=(1, 0.5))
    o += G(gut(t, "open", "grin", talk(t + 0.3)), 760, 1000, 0.6)
    o += bubble("hey!", 470, 330, pop(t, t0 + 0.2), 44) + bubble("we need to talk", 680, 760, pop(t, t0 + 0.6), 40, flip=True)
    o += TXT("2 BRAINS TALKING", 540, 1220, t, T("brains"), 76, YEL)
    return o

def s_bossvs(t, t0):
    o = bgr("#3a2a0a", "#9a6a1a", "bvs")
    o += brainy(320, 640, 0.75, t, eyes="open", mouth_="smile", legs=True, arms=((20, 0), (-20, 0)))
    o += f'<path d="M260,430 L260,370 L290,400 L320,360 L350,400 L380,370 L380,430Z" fill="{YEL}" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
    o += P("BOSS", 320, 920, t, T("boss"), 46)
    if t >= T("belly") - 0.2:
        o += G(gut(t, "open", "scream" if int(t * 3) % 2 else "open", 0), 780, 780, 0.6 * pop(t, T("belly") - 0.2))
        o += G(megaphone(), 900, 680, pop(t, T("belly")))
        o += P("A LOT TO SAY", 780, 1060, t, T("lot"), 44, GUT, OL)
    return o

def s_end(t, t0):
    o = bgr("#1a1040", "#4a2a8a", "end") + '<circle cx="540" cy="860" r="420" fill="url(#glowY)" opacity="0.35"/>'
    o += TXT("TRUST YOUR GUT", 540, 260, t, T("trust"), 100, YEL)
    o += G(gut(t, "happy", "grin", talk(t) * 0.4, glow=fade(t, T("technically")), hat="glasses" if t >= T("technically") else None), 540, 860, 1.2)
    o += P("IT HAS NEURONS", 540, 1180, t, T("neurons", 2), 50, MINT, OL)
    return o

def s_open(t, t0):
    art = (G(gut(t, "wide" if False else "open", "grin", talk(t) * 0.5, glow=1.0, hat="brain"), 540, 980, 1.35 * (0.6 + 0.4 * ease(k(t, 0, 0.25))))
           + (brainy(540, 470, 0.5 * pop(t, T0("talking") - 0.2), t, eyes="wide", mouth_="open", legs=False, blink_off=1) if t >= T0("talking") - 0.2 else ""))
    if t >= T0("talking") - 0.2:
        a = ease(k(t, T0("talking") - 0.2, 0.4))
        art += f'<path d="M540,860 L500,760 L580,700 L520,600" fill="none" stroke="{YEL}" stroke-width="18" stroke-linecap="round" stroke-linejoin="round" opacity="{a*(0.6+0.4*math.sin(t*20)):.2f}"/>'
    return shock_open(t, art, 0, T0("and", 1) if False else T0("talking") - 0.4, "2ND BRAIN?!", "IT'S TALKING TO YOU", "#5a0a2a", "#7a1a3a", YEL, MINT)

BEATS = [
    (0.0, lambda t: s_open(t, 0.0)),
    (OFF, lambda t: s_hook(t, OFF)),
    (T("wrapped"), lambda t: s_tube(t, T("wrapped"))),
    (T("scientists"), lambda t: s_ens(t, T("scientists"))),
    (T("hundreds") - 0.3, lambda t: s_count(t, T("hundreds") - 0.3)),
    (T("and", 1) - 0.1, lambda t: s_boss(t, T("and", 1) - 0.1)),
    (T("here's"), lambda t: s_vagus(t, T("here's"))),
    (T("you'd"), lambda t: s_dir(t, T("you'd"))),
    (T("so"), lambda t: s_butter(t, T("so"))),
    (T("that") - 0.1, lambda t: s_knot(t, T("that") - 0.1)),
    (T("that's", 2) - 0.1, lambda t: s_talk(t, T("that's", 2) - 0.1)),
    (T("head", 2) - 0.25, lambda t: s_bossvs(t, T("head", 2) - 0.25)),
    (T("next"), lambda t: s_end(t, T("next"))),
]
HITS = [(0.0, 22, "#fff"), (T0("talking") - 0.1, 18, YEL), (0.1 + OFF, 12, YEL), (T("seriously"), 14, RED), (T("9"), 10, YEL), (T("second"), 12, YEL), (T("cord"), 10, YEL),
        (T("vagus"), 10, YEL), (T("90%"), 16, MINT), (T("knot"), 12, RED), (T("belly"), 10, ORANGE), (T("technically"), 10, MINT)]
FX = [("impact", 0.0), ("whoosh", 0.05), ("impact", T0("talking") - 0.1), ("impact", 0.1 + OFF), ("pop", T("own")), ("buzzer", T("seriously")), ("whoosh", T("tube")), ("impact", T("9")), ("pop", T("hidden")), ("pop", T("nerve")),
      ("pop", T("enteric")), ("impact", T("second")), ("pop", T("hundreds")), ("pop", T("more")), ("ding", T("cord")),
      ("pop", T("squeezes")), ("pop", T("mixes")), ("pop", T("fast")), ("pop", T("without")), ("impact", T("here's")), ("whoosh", T("connected")),
      ("pop", T("vagus")), ("impact", T("90%")), ("pop", T("way")), ("pop", T("butterflies")), ("pop", T("exam")), ("buzzer", T("knot")),
      ("pop", T("talking") - 0.6), ("pop", T("boss")), ("impact", T("belly")), ("pop", T("trust")), ("ding", T("technically"))]
setup(BEATS, HITS, FX, "ep003-gut-second-brain.mp4",
      "gut brain seriously digestive meters hidden nerve cells enteric second neurons spinal cord itself squeezes permission wild vagus "
      "fibers butterflies exam knot stomach brains boss belly trust technically")

if __name__ == "__main__": main(sys.argv)

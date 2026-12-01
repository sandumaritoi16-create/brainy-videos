import os, sys, math, random
os.environ["EP_DIR"] = "/home/claude/ep006"
sys.path.insert(0, "/home/claude/toon")
from engine import *
OFF = float(open(EP + '/hook_off').read())
T = rehook_T(OFF)
T0 = lambda w, n=1: make3.T(w, n)  # includes hook words

def note(col=YEL, s=1.0):
    return G(f'<ellipse cx="-14" cy="34" rx="24" ry="18" fill="{col}" stroke="{OL}" stroke-width="6" transform="rotate(-20 -14 34)"/>'
             f'<rect x="4" y="-50" width="10" height="86" fill="{OL}"/><path d="M8,-50 q34,10 34,44 q-10,-20 -34,-22Z" fill="{col}" stroke="{OL}" stroke-width="5"/>', 0, 0, s)

def notes(t, x, y, n=5, spread=260):
    o = ""; cols = (YEL, MINT, "#ff7aa8", BLUE, ORANGE)
    for i in range(n):
        p = ((t * 0.45 + i / n) % 1)
        o += G(note(cols[i % 5], 0.8), x + spread * math.sin(i * 2.1 + p * 2), y - 380 * p, 1, rot=20 * math.sin(t * 3 + i), op=math.sin(p * math.pi))
    return o

def headphones(s=1.0):
    return G(f'<path d="M-180,-20 Q-180,-230 0,-230 Q180,-230 180,-20" fill="none" stroke="{OL}" stroke-width="30"/>'
             f'<path d="M-180,-20 Q-180,-230 0,-230 Q180,-230 180,-20" fill="none" stroke="#5a5a7a" stroke-width="16"/>'
             f'<rect x="-230" y="-70" width="70" height="120" rx="30" fill="{RED}" stroke="{OL}" stroke-width="8"/>'
             f'<rect x="160" y="-70" width="70" height="120" rx="30" fill="{RED}" stroke="{OL}" stroke-width="8"/>', 0, 0, s)

def listener(x, y, s, t, **kw):
    return brainy(x, y, s, t, **kw) + G(headphones(), x, y - 10 * s, s)

def bumps(t, x, y, n=14, r=180, amp=1.0):
    o = ""; rr = random.Random(9)
    for i in range(n):
        a = rr.uniform(0, 6.28); d = rr.uniform(r * 0.7, r * 1.1)
        o += f'<circle cx="{f(x+d*math.cos(a))}" cy="{f(y+d*math.sin(a))}" r="{f(6+5*abs(math.sin(t*9+i))*amp)}" fill="#fff" opacity="{0.8*amp:.2f}"/>'
    return o

def dopa(t, ph):
    pts = " ".join(f"{f((34 if i % 2 == 0 else 16)*math.cos(math.radians(i*36-90)))},{f((34 if i % 2 == 0 else 16)*math.sin(math.radians(i*36-90)))}" for i in range(10))
    return G(f'<polygon points="{pts}" fill="{YEL}" stroke="{OL}" stroke-width="5" stroke-linejoin="round"/>', 0, 0, 1, rot=(t * 90 + ph * 40) % 360)

def s_hook(t, t0):
    o = bgr("#1a1040", "#4a2a8a", "hk") + '<circle cx="540" cy="760" r="460" fill="url(#glowB)" opacity="0.6"/>'
    gb = t >= T("goosebumps") - 0.2
    o += listener(540, 760, 0.95, t, eyes="wide" if gb else "happy", mouth_="open" if gb else "smile", rot=(3 * math.sin(t * 30) if gb else 6 * math.sin(t * 3)), blink_off=1)
    o += notes(t, 540, 520)
    if gb:
        o += bumps(t, 540, 760, 22, 230)
        o += TXT("GOOSEBUMPS!", 540, 240, t, T("goosebumps") - 0.2, 120, YEL)
    else:
        o += P("THAT MOMENT IN A SONG…", 540, 240, t, 0.1, 44, "#fff")
    if t >= T("scientists"): o += P("WHAT IS YOUR BRAIN DOING?", 540, 1180, t, T("scientists"), 40)
    return o

def s_mcgill(t, t0):
    o = bgr("#3a0a12", "#8a1a2a", "mcg")
    o += P("McGILL UNIVERSITY · MONTREAL", 540, 220, t, T("mcgill"), 40, "#fff")
    cols = (YEL, MINT, "#ff7aa8", BLUE)
    for i, x in enumerate((180, 400, 680, 900)):
        tt = T("bring") + 0.2 * i
        if t < tt: continue
        o += brainy(x, 820, 0.42 * pop(t, tt), t + i, eyes="happy", mouth_="smile", legs=True)
        o += G(f'<rect x="-80" y="-60" width="160" height="120" rx="20" fill="#fff" stroke="{OL}" stroke-width="7"/>' + G(note(cols[i], 0.7), 0, 0), x, 560, pop(t, tt + 0.1), rot=-6 + 4 * i)
    o += TXT("CHILLS", 540, 1150, t, T("chills"), 110, BLUE)
    return o

def s_scan(t, t0):
    u = t - t0
    o = bgr("#0a1a2a", "#1a3a5a", "scn")
    o += f'<rect x="140" y="560" width="800" height="440" rx="220" fill="#dfe8f5" stroke="{OL}" stroke-width="12"/>'
    o += f'<ellipse cx="540" cy="780" rx="250" ry="200" fill="#0a1a2a" stroke="{OL}" stroke-width="10"/>'
    o += listener(540, 820, 0.55, t, eyes="closed", mouth_="smile", legs=False)
    y = 600 + 360 * (0.5 + 0.5 * math.sin(u * 3))
    o += f'<rect x="290" y="{f(y)}" width="500" height="10" fill="{MINT}" opacity="0.8"/>'
    o += P("BRAIN SCAN", 540, 400, t, T("scanned"), 50, MINT, OL)
    return o

def brain_inside(key, top, bot):
    o = bgr(top, bot, key)
    o += f'<path d="{blobpath(470, 380)}" transform="translate(540,760)" fill="#ffb7cc" stroke="{OL}" stroke-width="14"/>'
    for d in FOLDS[:6]: o += f'<path d="{d}" transform="translate(540,760) scale(2.4)" fill="none" stroke="#f08db0" stroke-width="5" stroke-linecap="round"/>'
    return o

def s_dopa(t, t0):
    o = brain_inside("dpa", "#2a0a30", "#6a1a5e")
    td = T("dopamine")
    if t >= td:
        r = random.Random(11)
        for i in range(18):
            a = r.uniform(0, 6.28); sp = r.uniform(120, 330)
            d = sp * ease(k(t, td + 0.03 * i, 0.8))
            o += G(dopa(t, i), 540 + d * math.cos(a), 760 + d * 0.8 * math.sin(a), 0.9 + 0.2 * math.sin(t * 5 + i))
        o += G(f'<circle r="90" fill="url(#glowY)"/>', 540, 760, 2 + 0.3 * math.sin(t * 6))
    o += TXT("DOPAMINE", 540, 230, t, td, 130, YEL)
    o += P("REWARD CHEMICAL", 540, 1180, t, T("reward"), 46)
    if t >= T("food"): o += G(cookie(50), 860, 1180, pop(t, T("food")))
    return o

def thermo():
    return (f'<rect x="-22" y="-110" width="44" height="170" rx="22" fill="#fff" stroke="{OL}" stroke-width="7"/><circle cx="0" cy="80" r="40" fill="{RED}" stroke="{OL}" stroke-width="7"/>'
            f'<rect x="-10" y="-60" width="20" height="130" fill="{RED}"/>')
def heart_ic(t):
    b = 1 + 0.12 * abs(math.sin(t * 7))
    return G(f'<path d="M0,40 C-80,-14 -66,-80 -26,-80 C-6,-80 0,-60 0,-54 C0,-60 6,-80 26,-80 C66,-80 80,-14 0,40Z" fill="{RED}" stroke="{OL}" stroke-width="7"/>', 0, 0, b)
def lungs(t):
    b = 1 + 0.08 * math.sin(t * 3)
    return G(f'<path d="M-14,-80 L-14,-20 Q-80,-60 -90,20 Q-96,80 -30,80 Q-14,80 -14,40Z M14,-80 L14,-20 Q80,-60 90,20 Q96,80 30,80 Q14,80 14,40Z" fill="#ff9ab0" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>', 0, 0, b)

def s_body(t, t0):
    o = bgr("#10204a", "#2f4f9a", "bdy")
    o += listener(540, 720, 0.7, t, eyes="happy", mouth_="grin", rot=5 * math.sin(t * 3))
    o += TXT("WHOLE BODY JOINS IN", 540, 230, t, T("whole") - 0.1, 70, YEL)
    for (x, y), w_, fn, lab in (((200, 520), "heart", heart_ic, "HEART RATE"), ((880, 520), "breathing", lungs, "BREATHING"),
                                ((200, 1040), "skin", lambda tt: bumps(tt, 0, 0, 10, 60), "SKIN"), ((880, 1040), "temperature", lambda tt: thermo(), "TEMPERATURE")):
        tt = T(w_)
        if t >= tt:
            o += G(fn(t) if w_ != "skin" else f'<circle r="80" fill="#ffb7cc" stroke="{OL}" stroke-width="7"/>' + fn(t), x, y, pop(t, tt))
            o += P(lab, x, y + 140, t, tt + 0.05, 32, "#fff")
    return o

def s_intense(t, t0):
    o = bgr("#2a0a30", "#6a1a5e", "int")
    o += P("MORE INTENSE = MORE DOPAMINE", 540, 220, t, t0 + 0.1, 40)
    a = ease(k(t, T("intense"), 2.0))
    for i in range(10):
        h = 60 + 46 * i * a
        o += f'<rect x="{150 + i*80}" y="{f(1000-h)}" width="56" height="{f(h)}" rx="14" fill="{YEL if i > 6 else MINT}" stroke="{OL}" stroke-width="6"/>'
    o += G(dopa(t, 0), 540, 360, 1.8 + 0.6 * a)
    if t >= T("neutral"):
        o += f'<rect x="120" y="1070" width="840" height="150" rx="40" fill="#1a0a20" stroke="{OL}" stroke-width="8" opacity="{fade(t, T("neutral")):.2f}"/>'
        o += text("NEUTRAL MUSIC", 380, 1162, 44, "#9fd3ff") + text("MUCH LESS", 770, 1162, 44, RED) if t >= T("less") else text("NEUTRAL MUSIC", 540, 1162, 44, "#9fd3ff")
    return o

def s_anticip(t, t0):
    o = bgr("#0e2a2a", "#1d5a5a", "ant")
    o += TXT("THE COOLEST PART", 540, 210, t, t0 + 0.1, 86, YEL)
    X0, X1, Y0 = 130, 950, 1120
    o += f'<path d="M{X0},560 L{X0},{Y0} L{X1+20},{Y0}" fill="none" stroke="#9fd" stroke-width="8" stroke-linecap="round"/>'
    o += text("SONG TIME →", 540, Y0 + 60, 36, "#9fd", stroke=None)
    def song(x): return 0.15 + 0.85 * math.exp(-((x - 0.72) / 0.09) ** 2) + 0.25 * x
    hm = ease(k(t, t0 + 0.3, 2.5))
    pts = [(X0 + (X1 - X0) * i / 80 * hm, Y0 - 460 * min(1, song(i / 80 * hm))) for i in range(81)]
    o += f'<path d="M{" L".join(f"{f(x)},{f(y)}" for x, y in pts)}" fill="none" stroke="#ff7aa8" stroke-width="12" stroke-linecap="round"/>'
    xp = X0 + (X1 - X0) * 0.72
    if t >= T("peak"):
        o += G(dopa(t, 0), xp, Y0 - 520, 1.3 * pop(t, T("peak")))
        o += P("PEAK", xp, Y0 - 620, t, T("peak"), 40)
    if t >= T("before"):
        xb = X0 + (X1 - X0) * 0.45
        o += f'<rect x="{f(xb-110)}" y="600" width="220" height="{Y0-600}" fill="{YEL}" opacity="0.15"/>'
        o += G(dopa(t, 1), xb, Y0 - 380, 1.1 * pop(t, T("before")))
        o += P("WAITING…", xb, 660, t, T("waiting"), 38, YEL)
    if t >= T("different"): o += P("DIFFERENT BRAIN AREA", 540, 420, t, T("different"), 42, MINT, OL)
    return o

def s_drop(t, t0):
    o = bgr("#1a1040", "#4a2a8a", "drp") + '<circle cx="540" cy="760" r="460" fill="url(#glowY)" opacity="0.35"/>'
    hit = t >= T("rewards") - 0.1
    o += listener(540, 760, 0.9, t, eyes="happy" if hit else "wide", mouth_="grin" if hit else "open", rot=8 * math.sin(t * 6) * hit,
                  arms=((150, -40), (-150, 40)) if hit else ((40, 10), (-40, -10)), blink_off=1)
    o += TXT("ANTICIPATING", 540, 230, t, T("anticipating"), 100, "#fff")
    o += P("EXCITED IN ADVANCE", 540, 360, t, T("excited"), 44)
    if hit:
        r = random.Random(4)
        for i in range(24):
            a = r.uniform(0, 6.28); d = 520 * ease(k(t, T("rewards") - 0.1, 0.9)) * r.uniform(0.5, 1)
            o += G(dopa(t, i), 540 + d * math.cos(a), 760 + d * math.sin(a), 0.8)
        o += G(stamp("REWARD!", YEL, 80), 540, 1180, slam(t, T("rewards")), rot=-5)
    return o

def s_end(t, t0):
    o = bgr("#3a1430", "#a8402a", "end")
    xs = ((250, "food", cookie(60), True), (540, "money", f'<rect x="-90" y="-50" width="180" height="100" rx="12" fill="{MINT}" stroke="{OL}" stroke-width="7"/>' + text("$", 0, 22, 70, OL, stroke=None), True),
          (830, "yet", note(YEL, 1.8), False))
    for x, w_, ic, cross in xs:
        tt = T(w_) if w_ != "food" else T("food", 2)
        if t < tt: continue
        o += G(f'<circle r="120" fill="#fff" stroke="{OL}" stroke-width="9"/>' + ic, x, 560, pop(t, tt))
        if cross: o += G(f'<path d="M-60,-60 L60,60 M60,-60 L-60,60" stroke="{RED}" stroke-width="18" stroke-linecap="round"/>', x + 80, 470, pop(t, tt + 0.15), op=0.95)
        else: o += G(check(), x + 90, 470, pop(t, T("reward", 3) if len([1 for w in make3.WORDS if w[2].lower().strip('.,?!') == 'reward']) >= 3 else tt))
    o += TXT("A REAL REWARD", 540, 250, t, T("real") - 0.1, 96, YEL)
    if t >= T("now"):
        o += listener(540, 980, 0.55, t, eyes="happy", mouth_="grin", rot=6 * math.sin(t * 4)) + notes(t, 540, 860, 4, 200)
        o += P("WHICH SONG GIVES YOU CHILLS?", 540, 1230, t, T("comments"), 38, "#fff")
    return o

def s_open(t, t0):
    art = listener(540, 820, 1.0 * (0.7 + 0.3 * ease(k(t, 0, 0.2))), t, eyes="wide", mouth_="open", rot=4 * math.sin(t * 12), blink_off=1) + bumps(t, 540, 820, 24, 250)
    if t >= T0("release") - 0.1:
        r = random.Random(5)
        for i in range(22):
            a = r.uniform(0, 6.28); d = 560 * ease(k(t, T0("release") - 0.1, 0.7)) * r.uniform(0.45, 1)
            art += G(dopa(t, i), 540 + d * math.cos(a), 820 + d * math.sin(a), 1.0)
    if t >= T0("food") - 0.2: art += G(f'<circle r="110" fill="#fff" stroke="{OL}" stroke-width="9"/>' + cookie(60), 860, 1120, pop(t, T0("food") - 0.2))
    return shock_open(t, art, 0, T0("same") - 0.2, "MUSIC = FOOD?!", "SAME REWARD CHEMICAL", "#1a0a40", "#2e1466", YEL, MINT)

BEATS = [
    (0.0, lambda t: s_open(t, 0.0)),
    (OFF, lambda t: s_hook(t, OFF)),
    (T("at") - 0.1, lambda t: s_mcgill(t, T("at") - 0.1)),
    (T("then", 2) - 0.1, lambda t: s_scan(t, T("then", 2) - 0.1)),
    (T("during") - 0.1, lambda t: s_dopa(t, T("during") - 0.1)),
    (T("whole") - 0.4, lambda t: s_body(t, T("whole") - 0.4)),
    (T("intense") - 0.4, lambda t: s_intense(t, T("intense") - 0.4)),
    (T("but") - 0.1, lambda t: s_anticip(t, T("but") - 0.1)),
    (T("so") - 0.1, lambda t: s_drop(t, T("so") - 0.1)),
    (T("music", 3) - 0.1, lambda t: s_end(t, T("music", 3) - 0.1)),
]
HITS = [(0.0, 22, "#fff"), (T0("release") - 0.1, 14, YEL), (T0("same") - 0.2, 16, MINT), (T("goosebumps") - 0.2, 14, YEL), (T("chills"), 10, BLUE), (T("dopamine"), 16, YEL), (T("neutral"), 6, BLUE), (T("peak"), 10, YEL),
        (T("before"), 10, YEL), (T("rewards"), 16, YEL), (T("real") - 0.1, 10, YEL)]
FX = [("impact", 0.0), ("whoosh", 0.05), ("impact", T0("same") - 0.1), ("pop", 0.1 + OFF), ("impact", T("goosebumps") - 0.2), ("pop", T("scientists")), ("pop", T("mcgill")), ("pop", T("bring")), ("pop", T("bring") + 0.2),
      ("pop", T("bring") + 0.4), ("pop", T("bring") + 0.6), ("impact", T("chills")), ("pop", T("scanned")), ("impact", T("dopamine")), ("pop", T("reward")),
      ("pop", T("food")), ("pop", T("heart")), ("pop", T("breathing")), ("pop", T("skin")), ("pop", T("temperature")), ("whoosh", T("intense")),
      ("buzzer", T("less")), ("ding", T("peak")), ("ding", T("before")), ("pop", T("different")), ("pop", T("anticipating")), ("impact", T("rewards")),
      ("pop", T("food", 2)), ("pop", T("money")), ("ding", T("yet")), ("impact", T("real") - 0.1), ("pop", T("comments"))]
setup(BEATS, HITS, FX, "ep006-music-chills.mp4",
      "goosebumps brain mcgill montreal music chills scanned dopamine reward food pleasures body heart breathing skin temperature intense "
      "neutral less coolest peak waiting different drop anticipating excited advance rewards money real song")

if __name__ == "__main__": main(sys.argv)

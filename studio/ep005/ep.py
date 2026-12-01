import os, sys, math, random
os.environ["EP_DIR"] = "/home/claude/ep005"
sys.path.insert(0, "/home/claude/toon")
from engine import *
OFF = float(open(EP + '/hook_off').read())
T = rehook_T(OFF)
T0 = lambda w, n=1: make3.T(w, n)  # includes hook words

def plate(empty=True):
    return (f'<ellipse cx="0" cy="0" rx="130" ry="40" fill="#fff" stroke="{OL}" stroke-width="8"/><ellipse cx="0" cy="-4" rx="86" ry="24" fill="#eef" stroke="{OL}" stroke-width="4"/>'
            + ("" if empty else f'<path d="{blobpath(50, 22, 6, 0.1)}" transform="translate(0,-14)" fill="#c98a3a" stroke="{OL}" stroke-width="5"/>'))

def phone_ui(q, v, t, col=YEL):
    return (f'<rect x="-170" y="-300" width="340" height="600" rx="50" fill="#2a2a3a" stroke="{OL}" stroke-width="10"/>'
            f'<rect x="-145" y="-260" width="290" height="520" rx="26" fill="#f4f6ff"/>'
            + text(q, 0, -150, 28, OL, stroke=None)
            + f'<rect x="-110" y="-40" width="220" height="26" rx="13" fill="#ccd" stroke="{OL}" stroke-width="4"/>'
            + f'<rect x="-110" y="-40" width="{f(220*v)}" height="26" rx="13" fill="{col}"/>'
            + f'<circle cx="{f(-110+220*v)}" cy="-27" r="24" fill="#fff" stroke="{OL}" stroke-width="6"/>')

def meter_bar(x, y, w, v, col, lab):
    return (text(lab, x, y - 30, 40, "#fff") + f'<rect x="{x-w/2}" y="{y}" width="{w}" height="60" rx="30" fill="#2a0a1a" stroke="{OL}" stroke-width="7"/>'
            + f'<rect x="{x-w/2+8}" y="{y+8}" width="{f((w-16)*v)}" height="44" rx="22" fill="{col}"/>')

def donut(x, y, v, col, r=130):
    c = 2 * math.pi * r
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#2a0a1a" stroke-width="56"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{col}" stroke-width="44" stroke-dasharray="{f(c*v)} {f(c)}" transform="rotate(-90 {x} {y})" stroke-linecap="round"/>')

def snack():
    return (f'<path d="M-60,-40 L60,-40 L50,50 L-50,50Z" fill="{ORANGE}" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
            + text("SNACK", 0, 18, 30, "#fff", stroke=None) + G(cookie(30), 0, -50))

def s_hook(t, t0):
    o = bgr("#5a0a12", "#c0262e", "hk") + '<circle cx="540" cy="760" r="460" fill="url(#glowR)" opacity="0.35"/>'
    mad = t >= 0.8
    o += brainy(380, 700, 0.8, t, eyes="open", brows="angry" if mad else None, mouth_="scream" if mad and talk(t) > 0.2 else "frown",
                arms=((140, 20), (-60, -20)), rot=3 * math.sin(t * 25) * mad)
    o += G(f'<circle r="80" fill="{BLUE}" stroke="{OL}" stroke-width="8"/>' + face("open", "open", 1.4, look=(-1, 0), t=t), 820, 660, pop(t, 0.3))
    o += G(plate(), 380, 1040, pop(t, T("skipped")))
    o += TXT("HANGRY", 540, 240, t, T("hangry"), 170, YEL)
    if t >= T("real"): o += G(stamp("IT'S REAL", MINT, 66), 540, 1190, slam(t, T("real")), rot=-5)
    return o

def s_study(t, t0):
    o = bgr("#10204a", "#2f4f9a", "sty")
    o += P("UK + AUSTRIA", 540, 220, t, T("uk"), 50, "#fff")
    if t >= T("64") - 0.2:
        a = ease(k(t, T("64") - 0.2, 1.2)); cols = (YEL, MINT, "#ff7aa8", BLUE, ORANGE, PURPLE)
        for i in range(64):
            if i / 64 > a: break
            o += G(f'<circle cx="0" cy="-30" r="15" fill="{cols[i%6]}" stroke="{OL}" stroke-width="4"/><path d="M-19,10 Q-19,-12 0,-12 Q19,-12 19,10Z" fill="{cols[i%6]}" stroke="{OL}" stroke-width="4"/>',
                   190 + (i % 8) * 100, 520 + (i // 8) * 70, 0.95)
        o += NUM("64 ADULTS", 540, 380, t, T("64"), 110)
    if t >= T("3"):
        o += G(f'<rect x="-150" y="-110" width="300" height="220" rx="24" fill="#fff" stroke="{OL}" stroke-width="8"/><rect x="-150" y="-110" width="300" height="60" rx="24" fill="{RED}" stroke="{OL}" stroke-width="8"/>'
               + text("3 WEEKS", 0, 50, 64, OL, stroke=None), 540, 1180, pop(t, T("3")))
    return o

def s_app(t, t0):
    o = bgr("#1d1a4a", "#3a2f8a", "app")
    q2 = t >= T("feel") - 0.3
    v = 0.25 + 0.6 * (0.5 + 0.5 * math.sin(t * 2.2))
    o += G(phone_ui("HOW DO YOU FEEL?" if q2 else "HOW HUNGRY?", v, t, "#ff7aa8" if q2 else ORANGE), 540, 800, pop(t, t0 + 0.1))
    o += NUM("5× A DAY", 540, 280, t, t0 + 0.1, 120)
    o += G(f'<circle r="38" fill="{RED}" stroke="{OL}" stroke-width="6"/>' + text("5", 0, 16, 44, "#fff", stroke=None), 690, 520, pop(t, T("app")))
    return o

def s_result(t, t0):
    o = bgr("#3a0a1a", "#8a1a2a", "res")
    h = ease(k(t, T("hungrier"), 1.0)); a = ease(k(t, T("angrier"), 1.0)); p = ease(k(t, T("less"), 0.8))
    o += brainy(540, 560, 0.7, t, eyes="open", brows="angry" if a > 0.5 else None, mouth_="scream" if a > 0.8 else "frown", rot=3 * math.sin(t * 25) * a, blink_off=1)
    o += G(f'<rect width="1080" height="1920" fill="{RED}" opacity="{0.18*a:.2f}"/>', 0, 0)
    o += meter_bar(540, 900, 760, h * 0.9, ORANGE, "HUNGER")
    if t >= T("angrier") - 0.2: o += meter_bar(540, 1060, 760, a * 0.85, RED, "ANGER + IRRITABILITY")
    if t >= T("less") - 0.2: o += meter_bar(540, 1220, 760, 0.8 - 0.55 * p, MINT, "PLEASURE")
    o += P("THE RESULT", 540, 220, t, t0 + 0.1, 46)
    return o

def s_numbers(t, t0):
    o = bgr("#2a0a1a", "#6a1a2e", "num")
    o += P("HUNGER EXPLAINED…", 540, 220, t, t0 + 0.1, 46)
    for x, n, lab, col in ((300, "37%", "IRRITABILITY", ORANGE), (780, "34%", "ANGER", RED)):
        tt = T(n)
        if t < tt - 0.4: continue
        o += donut(x, 660, float(n[:-1]) / 100 * ease(k(t, tt - 0.4, 0.8)), col)
        o += G(text(n, 0, 0, 80, "#fff"), x, 690, slam(t, tt), op=fade(t, tt, 0.06)) if t >= tt else ""
        o += P(lab, x, 870, t, tt, 40, col, OL)
    o += P("OF THE UPS AND DOWNS", 540, 1010, t, T("ups"), 40, "#fff")
    return o

def s_controls(t, t0):
    o = bgr("#0e2a3a", "#1d5a7a", "ctl")
    o += TXT("STILL TRUE", 540, 260, t, T("accounting"), 120, MINT)
    for i, (w_, x) in enumerate((("age", 250), ("sex", 540), ("diet", 830))):
        tt = T(w_)
        if t >= tt:
            o += G(f'<circle r="110" fill="#fff" stroke="{OL}" stroke-width="9"/>' + text(w_.upper(), 0, 18, 54, OL, stroke=None), x, 720, pop(t, tt))
            o += G(check(), x + 80, 640, pop(t, tt + 0.15))
    o += P("CHECKED FOR", 540, 960, t, t0 + 0.2, 44)
    return o

def icon_lab():
    return f'<path d="M-30,-90 L30,-90 M-18,-90 L-18,-20 L-70,70 Q-76,90 -56,90 L56,90 Q76,90 70,70 L18,-20 L18,-90" fill="#bdf" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>'
def icon_work():
    return f'<rect x="-90" y="-50" width="180" height="130" rx="18" fill="#a0683a" stroke="{OL}" stroke-width="8"/><rect x="-36" y="-80" width="72" height="36" rx="10" fill="none" stroke="{OL}" stroke-width="8"/>'
def icon_home():
    return f'<path d="M-90,0 L0,-90 L90,0 L70,0 L70,90 L-70,90 L-70,0Z" fill="{YEL}" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/><rect x="-22" y="30" width="44" height="60" fill="{RED}" stroke="{OL}" stroke-width="6"/>'
def icon_globe():
    return f'<circle r="90" fill="{BLUE}" stroke="{OL}" stroke-width="8"/><path d="{blobpath(40, 30, 5, 0.2)}" transform="translate(-20,-20)" fill="{MINT}" stroke="{OL}" stroke-width="5"/><path d="{blobpath(30, 24, 5, 0.2, 1)}" transform="translate(36,36)" fill="{MINT}" stroke="{OL}" stroke-width="5"/>'

def s_real(t, t0):
    o = bgr("#1a2a1a", "#3a6a3a", "rl")
    o += G(icon_lab(), 540, 500, pop(t, t0 + 0.05))
    if t >= T("lab"): o += G(f'<path d="M-80,-80 L80,80 M80,-80 L-80,80" stroke="{RED}" stroke-width="22" stroke-linecap="round"/>', 540, 500, pop(t, T("lab")))
    o += P("REAL LIFE", 540, 250, t, T("real", 2), 50, "#fff")
    for x, fn, w_ in ((230, icon_work, "work"), (540, icon_home, "home"), (850, icon_globe, "everywhere")):
        if t >= T(w_): o += G(fn(), x, 900, pop(t, T(w_)))
    return o

def s_good(t, t0):
    o = bgr("#10204a", "#2f4f9a", "gd") + '<circle cx="540" cy="700" r="420" fill="url(#glowY)" opacity="0.4"/>'
    o += brainy(540, 720, 0.85, t, eyes="happy", mouth_="smile", talk=talk(t), arms=((150, -40), (-30, 0)), brows="up")
    bulb = (f'<path d="M-50,10 Q-80,-30 -60,-70 Q-30,-110 0,-110 Q30,-110 60,-70 Q80,-30 50,10 L40,40 L-40,40Z" fill="{YEL}" stroke="{OL}" stroke-width="8"/>'
            f'<rect x="-34" y="40" width="68" height="34" rx="8" fill="#ccd" stroke="{OL}" stroke-width="6"/>')
    o += G(bulb, 760, 380, pop(t, T("knowing")))
    o += TXT("GOOD NEWS", 540, 210, t, t0 + 0.1, 100, MINT)
    o += P("AWARENESS HELPS", 540, 1120, t, T("aware"), 46, MINT, OL)
    if t >= T("fight"): o += G(stamp("FEWER FIGHTS", BLUE, 52), 540, 1230, slam(t, T("fight")), rot=-4)
    return o

def s_end(t, t0):
    o = bgr("#3a1430", "#a8402a", "end")
    o += TXT("BEFORE YOU ARGUE…", 540, 220, t, t0 + 0.1, 76, "#fff")
    if t >= T("angry") - 0.2:
        o += G(f'<rect x="-210" y="-90" width="420" height="180" rx="40" fill="{RED}" stroke="{OL}" stroke-width="9"/>' + text("ANGRY?", 0, 30, 84, "#fff"), 540, 470, pop(t, T("angry") - 0.2), rot=-3)
    hung = t >= (T("angry") + 0.8) - 0.2
    if hung:
        o += G(f'<rect x="-230" y="-90" width="460" height="180" rx="40" fill="{ORANGE}" stroke="{OL}" stroke-width="9"/>' + text("HUNGRY?", 0, 30, 84, "#fff"), 540, 690, pop(t, (T("angry") + 0.8) - 0.2), rot=3)
    o += brainy(420, 1060, 0.6, t, eyes="happy" if hung else "open", mouth_="grin" if hung else "flat", talk=talk(t), arms=((20, 0), (-70, -30)),
                props={"R": snack()} if hung else {})
    return o

def s_open(t, t0):
    sh = 6 * math.sin(t * 40)
    art = brainy(540 + sh, 820, 1.15 * (0.7 + 0.3 * ease(k(t, 0, 0.2))), t, eyes="open", brows="angry", mouth_="scream", rot=4 * math.sin(t * 30), blink_off=1, arms=((150, 30), (-150, -30)))
    for i in range(3):
        p = ((t * 1.4 + i / 3) % 1)
        art += f'<circle cx="{f(380 + i*160)}" cy="{f(470 - 260*p)}" r="{f(40 + 50*p)}" fill="#fff" opacity="{0.7*math.sin(p*math.pi):.2f}"/>'
    art += G(plate(), 540, 1150, 1.0)
    return shock_open(t, art, 0, T0("scientists") - 0.1, "HUNGER = ANGER", "SCIENCE MEASURED IT", "#4a0008", "#7a0a14", YEL, "#fff")

BEATS = [
    (0.0, lambda t: s_open(t, 0.0)),
    (OFF, lambda t: s_hook(t, OFF)),
    (T("researchers") - 0.1, lambda t: s_study(t, T("researchers") - 0.1)),
    (T("5") - 0.2, lambda t: s_app(t, T("5") - 0.2)),
    (T("result") - 0.1, lambda t: s_result(t, T("result") - 0.1)),
    (T("hunger") - 0.1, lambda t: s_numbers(t, T("hunger") - 0.1)),
    (T("even") - 0.1, lambda t: s_controls(t, T("even") - 0.1)),
    (T("wasn't") - 0.3, lambda t: s_real(t, T("wasn't") - 0.3)),
    (T("good") - 0.2, lambda t: s_good(t, T("good") - 0.2)),
    (T("so") - 0.1, lambda t: s_end(t, T("so") - 0.1)),
]
HITS = [(0.0, 22, "#fff"), (T0("scientists") - 0.1, 16, YEL), (T("hangry"), 16, YEL), (T("real"), 10, MINT), (T("64"), 10, YEL), (T("angrier"), 14, RED), (T("37%"), 12, ORANGE), (T("34%"), 12, RED),
        (T("lab"), 12, RED), (T("fight"), 8, BLUE), ((T("angry") + 0.8), 12, ORANGE)]
FX = [("impact", 0.0), ("whoosh", 0.05), ("impact", T0("scientists") - 0.1), ("pop", 0.3 + OFF), ("buzzer", 0.8 + OFF), ("pop", T("skipped")), ("impact", T("hangry")), ("ding", T("real")), ("pop", T("uk")), ("whoosh", T("64") - 0.2),
      ("impact", T("64")), ("pop", T("3")), ("pop", T("5")), ("pop", T("app")), ("tick", T("hungry")), ("tick", T("feel")),
      ("pop", T("hungrier")), ("buzzer", T("angrier")), ("pop", T("less")), ("impact", T("37%")), ("impact", T("34%")), ("pop", T("ups")),
      ("pop", T("age")), ("pop", T("sex")), ("pop", T("diet")), ("impact", T("accounting")), ("buzzer", T("lab")), ("pop", T("work")), ("pop", T("home")),
      ("pop", T("everywhere")), ("ding", T("knowing")), ("pop", T("aware")), ("impact", T("fight")), ("impact", T("angry") - 0.2), ("ding", (T("angry") + 0.8) - 0.2)]
setup(BEATS, HITS, FX, "ep005-hangry.mp4",
      "hangry snapped lunch science real uk austria adults weeks hungry feel hungrier angrier irritable pleasure hunger irritability anger "
      "age sex diet lab life work home everywhere good aware mood fight argument angry")

if __name__ == "__main__": main(sys.argv)

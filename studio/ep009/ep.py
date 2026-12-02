import os, sys, math, random
os.environ["EP_DIR"] = "/home/claude/ep009"
sys.path.insert(0, "/home/claude/toon")
from engine import *
OFF = float(open(EP + '/hook_off').read())
T = rehook_T(OFF)
T0 = lambda w, n=1: make3.T(w, n)  # includes hook words
def TT(s, x, y, t, t0, mx=110, color="#fff"): return TXT(s, x, y, t, t0, fit_size(s, 940, mx, 0.68), color)
ICE, WATER = "#c9f0ff", "#5ab4ff"

def dopa(t, ph):
    pts = " ".join(f"{f((34 if i % 2 == 0 else 16)*math.cos(math.radians(i*36-90)))},{f((34 if i % 2 == 0 else 16)*math.sin(math.radians(i*36-90)))}" for i in range(10))
    return G(f'<polygon points="{pts}" fill="{YEL}" stroke="{OL}" stroke-width="5" stroke-linejoin="round"/>', 0, 0, 1, rot=(t * 90 + ph * 40) % 360)
def star_burst(t, t0, cx, cy, n=22, R=560, seed=5):
    if t < t0: return ""
    o = ""; r = random.Random(seed)
    for i in range(n):
        a = r.uniform(0, 6.28); d = R * ease(k(t, t0, 0.7)) * r.uniform(0.45, 1)
        o += G(dopa(t, i), cx + d * math.cos(a), cy + d * math.sin(a), 1.0 + 0.15 * math.sin(t * 6 + i))
    return o
def ice(s=1.0, rot=0):
    return G(f'<rect x="-42" y="-42" width="84" height="84" rx="16" fill="{ICE}" stroke="{OL}" stroke-width="6"/><path d="M-24,-22 L-4,-22 M-24,-8 L-24,8" stroke="#fff" stroke-width="7" stroke-linecap="round"/>', 0, 0, s, rot=rot)
def flakes(t, n=16, seed=4, ymax=1300):
    o = ""; r = random.Random(seed)
    for i in range(n):
        x = r.uniform(40, 1040); y = (r.uniform(0, ymax) + t * r.uniform(40, 90)) % ymax + 120
        arm = "".join(f'<line x1="0" y1="0" x2="{f(16*math.cos(a))}" y2="{f(16*math.sin(a))}" stroke="#fff" stroke-width="5" stroke-linecap="round"/>' for a in (0, 1.047, 2.094, 3.14, 4.19, 5.24))
        o += G(arm, x, y, r.uniform(0.7, 1.4), rot=t * 40 + i * 20, op=0.75)
    return o
def water_front(y, t, x0=0, x1=1080, col=WATER, op=0.8, ybot=1500):
    pts = " ".join(f"L{f(x)},{f(y + 12*math.sin(x/60 + t*4))}" for x in range(int(x0), int(x1) + 1, 30))
    return f'<path d="M{x0},{y} {pts} L{x1},{ybot} L{x0},{ybot}Z" fill="{col}" fill-opacity="{op}" stroke="{OL}" stroke-width="7"/>'
def tub_back(x, y, w):
    return f'<rect x="{x-w/2}" y="{y}" width="{w}" height="300" rx="60" fill="#e9f0fa" stroke="{OL}" stroke-width="10"/>'
def tub_front(x, y, w, t):
    o = f'<path d="M{x-w/2},{y+40} L{x+w/2},{y+40} L{x+w/2-30},{y+300} Q{x+w/2-40},{y+330} {x+w/2-90},{y+330} L{x-w/2+90},{y+330} Q{x-w/2+40},{y+330} {x-w/2+30},{y+300}Z" fill="#e9f6ff" fill-opacity="0.35" stroke="{OL}" stroke-width="10" stroke-linejoin="round"/>'
    for sx in (-1, 1): o += f'<rect x="{x+sx*(w/2-120)-20}" y="{y+320}" width="40" height="60" rx="14" fill="#cfd8e6" stroke="{OL}" stroke-width="7"/>'
    return o
def heart_ic(t, sp=7):
    b = 1 + 0.14 * abs(math.sin(t * sp))
    return G(f'<path d="M0,40 C-80,-14 -66,-80 -26,-80 C-6,-80 0,-60 0,-54 C0,-60 6,-80 26,-80 C66,-80 80,-14 0,40Z" fill="{RED}" stroke="{OL}" stroke-width="7"/>', 0, 0, b)
def lungs(t, sp=3):
    b = 1 + 0.1 * math.sin(t * sp)
    return G(f'<path d="M-14,-80 L-14,-20 Q-80,-60 -90,20 Q-96,80 -30,80 Q-14,80 -14,40Z M14,-80 L14,-20 Q80,-60 90,20 Q96,80 30,80 Q14,80 14,40Z" fill="#ff9ab0" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>', 0, 0, b)
def thermo_c(col=BLUE):
    return (f'<rect x="-26" y="-150" width="52" height="210" rx="26" fill="#fff" stroke="{OL}" stroke-width="8"/><circle cx="0" cy="80" r="46" fill="{col}" stroke="{OL}" stroke-width="8"/>'
            f'<rect x="-12" y="-40" width="24" height="110" fill="{col}"/>')
def shower_head(t, cold):
    col = BLUE if cold else ORANGE
    o = (f'<path d="M-260,-200 L-60,-200 Q0,-200 0,-140 L0,-90" fill="none" stroke="{OL}" stroke-width="30" stroke-linecap="round"/>'
         f'<path d="M-260,-200 L-60,-200 Q0,-200 0,-140 L0,-90" fill="none" stroke="#cfd8e6" stroke-width="16" stroke-linecap="round"/>'
         f'<path d="M-90,-100 L90,-100 L60,-50 L-60,-50Z" fill="#cfd8e6" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>')
    r = random.Random(1)
    for i in range(16):
        x = r.uniform(-70, 70); sp = r.uniform(500, 800); ph = r.uniform(0, 1)
        y = -40 + ((t * sp / 600 + ph) % 1) * 520
        o += f'<path d="M{f(x*(1+y/400))},{f(y)} l0,30" stroke="{col}" stroke-width="9" stroke-linecap="round"/>'
    if not cold:
        for i in range(3):
            p = (t * 0.5 + i / 3) % 1
            o += f'<path d="M{-60+60*i},{f(380-200*p)} q-16,-30 0,-60 q16,-30 0,-60" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" opacity="{0.6*math.sin(p*math.pi):.2f}"/>'
    return o
def flag_nl():
    return (f'<rect x="-120" y="-80" width="240" height="54" fill="#ae1c28"/><rect x="-120" y="-26" width="240" height="54" fill="#fff"/><rect x="-120" y="28" width="240" height="54" fill="#21468b"/>'
            f'<rect x="-120" y="-80" width="240" height="162" rx="10" fill="none" stroke="{OL}" stroke-width="8"/>')
def flag_cz():
    return (f'<rect x="-120" y="-80" width="240" height="80" fill="#fff"/><rect x="-120" y="0" width="240" height="82" fill="#d7141a"/><path d="M-120,-80 L0,1 L-120,82Z" fill="#11457e"/>'
            f'<rect x="-120" y="-80" width="240" height="162" rx="10" fill="none" stroke="{OL}" stroke-width="8"/>')
def warn():
    return (f'<path d="M0,-150 L150,110 L-150,110Z" fill="{YEL}" stroke="{OL}" stroke-width="12" stroke-linejoin="round"/>'
            f'<rect x="-14" y="-70" width="28" height="110" rx="12" fill="{OL}"/><circle cx="0" cy="76" r="17" fill="{OL}"/>')
def comment_ic():
    return (f'<path d="M-70,-50 Q-70,-80 -40,-80 L40,-80 Q70,-80 70,-50 L70,10 Q70,40 40,40 L-10,40 L-44,72 L-36,40 L-40,40 Q-70,40 -70,10Z" fill="#fff" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>'
            f'<circle cx="-30" cy="-20" r="9" fill="{OL}"/><circle cx="0" cy="-20" r="9" fill="{OL}"/><circle cx="30" cy="-20" r="9" fill="{OL}"/>')
def brr(t, x, y):
    return G(text("BRRR!", 0, 0, 54, ICE), x + 4 * math.sin(t * 50), y, 1, rot=-8)

# ---------------- scenes ----------------
def s_open(t, t0):
    art = f'<rect x="-100" y="1240" width="1280" height="500" fill="#0b3a6a"/>'
    art += brainy(540, 1010, 1.55, t, eyes="wide", mouth_="scream", brows="worried", rot=4 * math.sin(t * 40), blink_off=1,
                  arms=((150, -30), (-150, 30)), legs=False)
    art += water_front(1240, t, -100, 1180, WATER, 0.85)
    for i, (x, y, r_) in enumerate(((150, 1250, -12), (930, 1260, 18), (320, 1300, 30), (780, 1310, -25))):
        art += G(ice(1.3, r_ + 8 * math.sin(t * 3 + i)), x, y + 8 * math.sin(t * 4 + i))
    art += star_burst(t, T0("dopamine") - 0.15, 540, 900, 20, 520)
    sub = flakes(t, 10, 2, 900)
    if t >= T0("dopamine") - 0.15:
        sub += G(stamp("DOPAMINE!", RED, 76), 540, 1240, slam(t, T0("dopamine") - 0.15), rot=-4)
    return thumb_open(t, art, ["COLD WATER", "= DOPAMINE"], "+250%?!", "#062a4a", "#0d3f6e", extra=sub)

def s_gasp(t, t0):
    o = bgr("#0a2a4a", "#1a5a8a", "gsp")
    fall = ease(k(t, t0, 0.8))
    o += brainy(540, 300 + 620 * fall, 0.9, t, eyes="wide", mouth_="scream" if t >= T("gasped") - 0.2 else "open", brows="worried", arms=((150, -40), (-150, 40)), rot=6 * math.sin(t * 30))
    o += water_front(1080, t, 0, 1080, WATER, 0.85)
    if t >= t0 + 0.7:
        r = random.Random(3)
        for i in range(10):
            a = math.radians(200 + i * 14); d = 300 * ease(k(t, t0 + 0.7, 0.5))
            o += f'<circle cx="{f(540 + d*math.cos(a))}" cy="{f(1080 + d*math.sin(a))}" r="{f(18 + r.uniform(0, 14))}" fill="{ICE}" stroke="{OL}" stroke-width="5" opacity="{1-k(t, t0+1.0, 0.8):.2f}"/>'
    o += P("FREEZING WATER", 540, 250, t, T("freezing"), 50, ICE, OL)
    if t >= T("gasped") - 0.2: o += G(burst("GASP!", 76, YEL), 760, 560, slam(t, T("gasped") - 0.2) * 0.9, rot=8)
    o += P("SOUND FAMILIAR?", 540, 1230, t, T("sound"), 48, "#fff")
    return o + flakes(t, 10, 7, 900)

def s_shock(t, t0):
    o = bgr("#2a0a2a", "#5a1a3a", "shk")
    o += brainy(540, 860, 0.8, t, eyes="wide", mouth_="open", brows="worried", rot=3 * math.sin(t * 40))
    if t >= T("breathing") - 0.1:
        o += G(lungs(t, 14), 220, 500, 1.4 * pop(t, T("breathing") - 0.1)) + P("FAST BREATHING", 220, 660, t, T("breathing"), 40, "#fff")
    if t >= T("heart") - 0.1:
        o += G(heart_ic(t, 16), 860, 500, pop(t, T("heart") - 0.1) * 1.5) + P("HEART RACING", 860, 660, t, T("heart"), 40, "#fff")
    if t >= T("cold") - 0.2:
        o += G(stamp("COLD SHOCK!", RED, 80), 540, 260, slam(t, T("cold") - 0.2), rot=-4)
        o += P("AUTOMATIC REFLEX", 540, 1180, t, T("response"), 48)
    return o

def s_inside(t, t0):
    o = rays(t, "#062a4a", "#0d3f6e", cy=860)
    o += brainy(540, 880, 1.0, t, eyes="open", mouth_="open", brows="up", look=(0.6, -0.4), arms=((40, 10), (150, -60)))
    for i, x in enumerate((240, 840, 760)):
        if t >= t0 + 0.3 * i: o += G(text("?", 0, 0, 150, YEL), x, 520 + 60 * (i == 2), pop(t, t0 + 0.3 * i), rot=12 * math.sin(t * 5 + i))
    o += TT("WHAT'S HAPPENING INSIDE?", 540, 260, t, t0 + 0.05, 86, "#fff")
    return o

def s_czech(t, t0):
    o = bgr("#0a2a3a", "#16506a", "cze")
    o += G(flag_cz(), 210, 250, 0.7 * pop(t, T("czech") - 0.1)) if t >= T("czech") - 0.1 else ""
    o += P("CZECH SCIENTISTS", 640, 250, t, T("czech"), 44, "#fff")
    o += tub_back(540, 820, 900)
    for i, x in enumerate((300, 540, 780)):
        tt = T("young") + 0.12 * i
        if t >= tt: o += brainy(x, 820, 0.42 * pop(t, tt), t + i, eyes="wide", mouth_="wavy", rot=4 * math.sin(t * 40 + i), legs=False)
    o += water_front(870, t, 120, 960, WATER, 0.85, 1140) + tub_front(540, 820, 900, t)
    if t >= T("14°") - 0.15:
        o += G(thermo_c(), 900, 520, 0.8 * pop(t, T("14°") - 0.15))
        o += NUM("14°C", 300, 480, t, T("14°") - 0.1, 120, ICE) + TXT("(57°F)", 300, 590, t, T("14°"), 50, "#fff")
    if t >= T("necks") - 0.2: o += P("UP TO THE NECK", 540, 1250, t, T("necks") - 0.2, 44, ICE, OL)
    if t >= T("hour") - 0.4:
        o += G(clock(90, t, 1.5, 2), 780, 640, pop(t, T("hour") - 0.4))
        if t >= T("hour") - 0.1: o += G(stamp("1 HOUR!", RED, 60), 540, 1250, slam(t, T("hour") - 0.1), rot=-4)
    return o + flakes(t, 8, 9, 600)

def s_dopa(t, t0):
    o = rays(t, "#2a0a40", "#4a1466", cy=820)
    hit = t >= T("dopamine") - 0.15
    o += brainy(540, 860, 1.0, t, eyes="happy" if hit else "open", mouth_="grin" if hit else "open", brows="up", arms=((150, -40), (-150, 40)) if hit else ((40, 10), (-40, -10)), rot=6 * math.sin(t * 8) * hit)
    o += star_burst(t, T("dopamine") - 0.15, 540, 860, 24, 560, 11)
    o += TT("GUESS WHAT HAPPENED?", 540, 230, t, t0 + 0.05, 84, "#fff")
    if hit: o += TXT("DOPAMINE", 540, 400, t, T("dopamine") - 0.15, 120, YEL)
    if t >= T("250%") - 0.1:
        o += G(stamp("+250%", RED, 130), 540, 1190, slam(t, T("250%") - 0.1), rot=-5)
    return o

def s_chart(t, t0):
    o = bgr("#0a1a2a", "#1a3a5a", "cht")
    o += P("AFTER 1 HOUR IN 14°C WATER", 540, 280, t, t0 + 0.1, 40, "#fff")
    base = 1180
    bars = ((220, "DOPAMINE", 250, YEL, t0 - 1), (540, "NORADRENALINE", 530, RED, T("noradrenaline") - 0.1), (860, "METABOLISM", 350, ORANGE, T("metabolic") - 0.1))
    nums = {250: t0 - 1, 530: T("530%") - 0.1, 350: T("350%") - 0.1}
    for x, lab, v, col, tt in bars:
        if t < tt: continue
        h = 1.1 * v * ease(k(t, tt, 0.6))
        o += f'<rect x="{x-115}" y="{f(base-h)}" width="230" height="{f(h)}" rx="20" fill="{col}" stroke="{OL}" stroke-width="8"/>'
        o += text(lab, x, base + 50, fit_size(lab, 320, 42, 0.66), "#fff")
        if t >= nums[v]: o += G(text(f"+{v}%", 0, 0, 76, "#fff", sw=14), x, base - h - 60, slam(t, nums[v]) if v != 250 else 1.0)
    if t >= T("alert") - 0.1: o += P("THE ALERT CHEMICAL", 540, 400, t, T("alert") - 0.1, 44, RED, "#fff")
    return o

def s_crazy(t, t0):
    o = rays(t, "#1a3a2a", "#2f6a4a", cy=860)
    o += brainy(540, 880, 1.05, t, eyes="happy", mouth_="grin", arms=((150, -40), (-150, 40)), rot=6 * math.sin(t * 9))
    o += TXT("CRAZY, RIGHT?!", 540, 300, t, t0 + 0.05, 108, YEL)
    return o

def s_nobath(t, t0):
    o = bgr("#0a2a4a", "#1a4a7a", "nob")
    o += tub_back(540, 640, 700) + water_front(690, t, 220, 860, WATER, 0.85, 960) + tub_front(540, 640, 700, t)
    for i, x in enumerate((360, 540, 720)): o += G(ice(1.1, 10 * i), x, 700 + 6 * math.sin(t * 3 + i))
    if t >= T("ice") - 0.2:
        o += G(f'<path d="M-330,-260 L330,260 M330,-260 L-330,260" stroke="{RED}" stroke-width="36" stroke-linecap="round"/>', 540, 800, pop(t, T("ice") - 0.2))
    o += TT("NO ICE BATH NEEDED!", 540, 300, t, T("don't") - 0.1, 96, "#fff")
    return o

def s_dutch(t, t0):
    o = bgr("#10204a", "#2f4f9a", "dut")
    o += G(flag_nl(), 540, 300, 0.9 * pop(t, T("netherlands") - 0.2)) if t >= T("netherlands") - 0.2 else ""
    o += TXT("NETHERLANDS", 540, 470, t, T("netherlands"), 80, "#fff")
    if t >= T("3,018") - 0.1:
        r = random.Random(6)
        for i in range(24):
            tt = T("3,018") + 0.03 * i
            if t >= tt: o += brainy(130 + (i % 8) * 117, 720 + (i // 8) * 150, 0.22 * pop(t, tt, 0.2), t + i * 0.3, eyes="open", mouth_="smile", legs=False)
        o += NUM("3,018 PEOPLE", 540, 1180, t, T("3,018") - 0.1, 100, YEL)
    return o

def s_shower(t, t0):
    cold = t >= T("cold", 2) - 0.1
    o = bgr("#06304a" if cold else "#4a1a10", "#0d5a7e" if cold else "#8a3a1a", "shw" + str(int(cold)))
    o += G(shower_head(t, cold), 600, 420)
    o += brainy(600, 920, 0.75, t, eyes="wide" if cold else "happy", mouth_="scream" if cold else "smile", brows="worried" if cold else None,
                rot=(4 * math.sin(t * 40)) if cold else 2 * math.sin(t * 2), arms=((150, -40), (-150, 40)) if cold else ((20, 0), (-20, 0)))
    o += P("HOT SHOWER…" if not cold else "…THEN COLD!", 540, 220, t, t0 + 0.1 if not cold else T("cold", 2) - 0.1, 54, ORANGE if not cold else ICE, OL)
    if cold: o += brr(t, 300, 640) + flakes(t, 10, 3, 1000)
    for i, (w, lab) in enumerate((("30", "30 SEC"), ("60", "60 SEC"), ("90", "90 SEC"))):
        tt = T(w) - 0.1
        if t >= tt: o += P(lab, 200 + 340 * i, 1200, t, tt, 54, YEL if i == 0 else "#fff")
    if t >= T("month") - 0.3: o += G(stamp("EVERY DAY, 30 DAYS", RED, 50), 540, 340, slam(t, T("month") - 0.3), rot=-3)
    return o

def s_wild(t, t0):
    o = rays(t, "#5a0a1a", "#8a1a2a", cy=860) + speedlines(t)
    o += brainy(540, 900, 1.15, t, eyes="wide", mouth_="open", brows="up", arms=((150, -40), (-150, 40)), rot=4 * math.sin(t * 20), blink_off=1)
    o += TXT("BUT HERE'S", 540, 260, t, t0 + 0.05, 110, "#fff")
    o += TXT("THE WILD PART!", 540, 400, t, T("wild") - 0.1, 112, YEL)
    return o

def s_sick(t, t0):
    o = bgr("#2a1a3a", "#4a2a6a", "sck")
    work = t >= T("called") - 0.2
    if not work:
        o += brainy(540, 860, 0.85, t, eyes="tired", mouth_="wavy", brows="tired")
        o += G(f'<rect x="-8" y="-60" width="16" height="70" rx="8" fill="#fff" stroke="{OL}" stroke-width="5"/><circle r="14" cy="10" fill="{RED}" stroke="{OL}" stroke-width="5"/>', 600, 960, 1, rot=60)
        o += TT("SICK JUST AS OFTEN", 540, 300, t, T("sick") - 0.2, 90, "#fff")
        o += P("SAME NUMBER OF ILLNESS DAYS", 540, 1200, t, T("often") - 0.2, 40)
        return o
    o += TT("BUT SICK DAYS OFF WORK…", 540, 220, t, T("called") - 0.2, 84, "#fff")
    base = 1100
    for x, lab, v, col, tt in ((330, "NORMAL", 1.0, "#9fb0d0", T("called") - 0.1), (750, "COLD SHOWER", 0.71, ICE, T("29%") - 0.4)):
        if t < tt: continue
        h = 520 * v * ease(k(t, tt, 0.5))
        o += f'<rect x="{x-120}" y="{f(base-h)}" width="240" height="{f(h)}" rx="20" fill="{col}" stroke="{OL}" stroke-width="8"/>'
        o += text(lab, x, base + 50, 42, "#fff")
    if t >= T("29%") - 0.1:
        o += G(stamp("-29%", MINT, 130), 750, 470, slam(t, T("29%") - 0.1), rot=-5)
    return o

def s_why(t, t0):
    o = rays(t, "#2a0a40", "#40145e", cy=860)
    o += brainy(540, 880, 1.0, t, eyes="open", mouth_="flat", brows="worried", arms=((60, -60), (-60, 60)), look=(0, -0.6))
    o += TXT("WHY?!", 540, 260, t, t0 + 0.05, 150, YEL)
    o += P("SCIENTISTS AREN'T SURE YET", 540, 1180, t, T("scientists", 2), 46, "#fff")
    for i, x in enumerate((220, 860)): o += G(text("?", 0, 0, 140, "#fff"), x, 620, pop(t, T("scientists", 2) + 0.2 * i), rot=15 * math.sin(t * 4 + i)) if t >= T("scientists", 2) + 0.2 * i else ""
    return o

def s_30(t, t0):
    o = bgr("#06304a", "#0d5a7e", "s30")
    a = ease(k(t, t0, 1.8))
    o += f'<circle cx="540" cy="760" r="300" fill="#0a2238" stroke="{OL}" stroke-width="12"/>'
    o += f'<circle cx="540" cy="760" r="270" fill="none" stroke="{ICE}" stroke-width="30" stroke-dasharray="{f(1696*a)} 2000" transform="rotate(-90 540 760)" stroke-linecap="round"/>'
    o += NUM("30", 540, 730, t, T("30", 2) - 0.1, 240, YEL) + TXT("SECONDS", 540, 880, t, T("seconds", 2), 64, "#fff")
    o += TXT("ONLY…", 540, 260, t, t0 + 0.05, 110, "#fff")
    o += P("A DAY!", 540, 1190, t, T("day", 2) - 0.1, 60)
    return o

def s_warn(t, t0):
    o = bgr("#3a2a08", "#6a4a10", "wrn")
    o += G(warn(), 540, 620, pop(t, t0 + 0.05) * (1 + 0.04 * math.sin(t * 8)))
    o += TXT("ONE WARNING!", 540, 250, t, t0 + 0.05, 104, YEL)
    o += P("COLD SHOCK IS REAL", 540, 900, t, T("cold", 3) - 0.1, 52, RED, "#fff")
    if t >= T("heart", 2) - 0.2:
        o += G(heart_ic(t, 6), 200, 1080, pop(t, T("heart", 2) - 0.2) * 0.9)
        o += P("HEART PROBLEMS?", 600, 1040, t, T("heart", 2) - 0.2, 46, "#fff")
        o += P("ASK YOUR DOCTOR FIRST", 600, 1160, t, T("ask") - 0.1, 46)
    return o

def s_end(t, t0):
    o = bgr("#06304a", "#0d5a7e", "end")
    o += G(shower_head(t, True), 600, 620, 0.8)
    o += brainy(600, 960, 0.6, t, eyes="happy", mouth_="grin", arms=((150, -40), (-150, 40)), rot=5 * math.sin(t * 5), brows="up")
    o += G(comment_ic(), 200, 600, 1.1 * pop(t, T("comments") - 0.2)) if t >= T("comments") - 0.2 else ""
    o += TT("WOULD YOU TRY IT?", 540, 300, t, T("tell") - 0.1, 76, YEL)
    o += P("COLD SHOWER TOMORROW?", 540, 1230, t, T("tomorrow") - 0.3, 48, "#fff")
    return o + flakes(t, 8, 5, 900)

BEATS = [
    (0.0, lambda t: s_open(t, 0.0)),
    (OFF, lambda t: s_gasp(t, OFF)),
    (T("your") - 0.1, lambda t: s_shock(t, T("your") - 0.1)),
    (T("so") - 0.1, lambda t: s_inside(t, T("so") - 0.1)),
    (T("czech") - 0.2, lambda t: s_czech(t, T("czech") - 0.2)),
    (T("guess") - 0.2, lambda t: s_dopa(t, T("guess") - 0.2)),
    (T("noradrenaline") - 0.3, lambda t: s_chart(t, T("noradrenaline") - 0.3)),
    (T("crazy") - 0.1, lambda t: s_crazy(t, T("crazy") - 0.1)),
    (T("but") - 0.1, lambda t: s_nobath(t, T("but") - 0.1)),
    (T("netherlands") - 0.35, lambda t: s_dutch(t, T("netherlands") - 0.35)),
    (T("end") - 0.2, lambda t: s_shower(t, T("end") - 0.2)),
    (T("but", 2) - 0.1, lambda t: s_wild(t, T("but", 2) - 0.1)),
    (T("they") - 0.1, lambda t: s_sick(t, T("they") - 0.1)),
    (T("why") - 0.1, lambda t: s_why(t, T("why") - 0.1)),
    (T("only") - 0.1, lambda t: s_30(t, T("only") - 0.1)),
    (T("one", 2) - 0.1, lambda t: s_warn(t, T("one", 2) - 0.1)),
    (T("so", 3) - 0.1, lambda t: s_end(t, T("so", 3) - 0.1)),
]
HITS = [(0.0, 22, "#fff"), (T0("dopamine") - 0.15, 16, YEL), (T("gasped") - 0.2, 16, ICE), (T("cold") - 0.2, 14, RED), (T("14°") - 0.1, 10, ICE),
        (T("hour") - 0.1, 10, RED), (T("dopamine") - 0.15, 14, YEL), (T("250%") - 0.1, 18, RED), (T("530%") - 0.1, 18, RED), (T("350%") - 0.1, 14, ORANGE),
        (T("ice") - 0.2, 10, RED), (T("3,018") - 0.1, 12, YEL), (T("cold", 2) - 0.1, 16, ICE), (T("wild") - 0.1, 14, YEL), (T("29%") - 0.1, 18, MINT),
        (T("why") - 0.1, 10, YEL), (T("30", 2) - 0.1, 12, YEL), (T("one", 2) - 0.1, 10, YEL)]
FX = [("impact", 0.0), ("whoosh", 0.05), ("impact", T0("dopamine") - 0.15), ("ding", T0("250%")), ("whoosh", OFF), ("impact", OFF + 0.7), ("pop", T("freezing")),
      ("impact", T("gasped") - 0.2), ("pop", T("sound")), ("pop", T("breathing") - 0.1), ("pop", T("heart") - 0.1), ("impact", T("cold") - 0.2), ("pop", T("response")),
      ("pop", T("so")), ("pop", T("so") + 0.3), ("pop", T("so") + 0.6), ("pop", T("czech")), ("pop", T("young")), ("pop", T("young") + 0.12), ("pop", T("young") + 0.24),
      ("impact", T("14°") - 0.1), ("tick", T("hour") - 0.4), ("impact", T("hour") - 0.1), ("pop", T("guess")), ("impact", T("dopamine") - 0.15), ("impact", T("250%") - 0.1),
      ("whoosh", T("noradrenaline") - 0.1), ("impact", T("530%") - 0.1), ("whoosh", T("metabolic") - 0.1), ("impact", T("350%") - 0.1), ("pop", T("crazy")),
      ("buzzer", T("ice") - 0.2), ("pop", T("netherlands") - 0.2), ("impact", T("3,018") - 0.1), ("whoosh", T("end")), ("impact", T("cold", 2) - 0.1),
      ("pop", T("30") - 0.1), ("pop", T("60") - 0.1), ("pop", T("90") - 0.1), ("impact", T("month") - 0.3), ("impact", T("wild") - 0.1), ("buzzer", T("often") - 0.2),
      ("pop", T("called") - 0.1), ("impact", T("29%") - 0.1), ("impact", T("why") - 0.1), ("impact", T("30", 2) - 0.1), ("ding", T("day", 2) - 0.1),
      ("impact", T("one", 2) - 0.1), ("buzzer", T("cold", 3) - 0.1), ("pop", T("heart", 2) - 0.2), ("pop", T("ask") - 0.1), ("pop", T("comments") - 0.2), ("pop", T("tomorrow") - 0.3)]
setup(BEATS, HITS, FX, "ep009-cold-water-dopamine.mp4",
      "cold water dopamine freezing gasped heart racing shock czech scientists 14° hour noradrenaline alert metabolic ice bath netherlands "
      "people shower seconds month wild sick work less sure warning doctor comments tomorrow")

if __name__ == "__main__": main(sys.argv)

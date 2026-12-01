"""Vektor-Cartoon-Bausteine (SVG) für erklärende Kurzvideos. Maskottchen: Brainy."""
import math

OL = "#1d1340"                       # Konturfarbe
PINK, PINK_D, LID = "#ff94b8", "#e2628f", "#f27aa6"
YEL, RED, MINT, ORANGE, BLUE, PURPLE = "#ffc83d", "#ff4d5e", "#3ddc97", "#ff8048", "#5ab4ff", "#b080ff"
FONT = "Inter Display"

def f(v): return f"{v:.1f}"
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def k(t, t0, d): return clamp((t - t0) / d)
def ease(x): return 1 - (1 - x) ** 3
def back(x): c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def smooth(pts, closed=True):
    n = len(pts); P = pts if closed else [pts[0]] + pts + [pts[-1]]
    rng = range(n) if closed else range(1, len(P) - 2)
    d = f"M{f(pts[0][0])},{f(pts[0][1])}"
    for i in rng:
        p0, p1, p2, p3 = P[i - 1], P[i], P[(i + 1) % len(P)], P[(i + 2) % len(P)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{f(c1[0])},{f(c1[1])} {f(c2[0])},{f(c2[1])} {f(p2[0])},{f(p2[1])}"
    return d + ("Z" if closed else "")

def blobpath(rx, ry, bumps=9, amp=0.045, ph=0.0, flat=0.9, n=54):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1 + amp * math.sin(bumps * a + ph) + amp * 0.5 * math.sin((bumps + 5) * a + 2 * ph)
        y = ry * math.sin(a) * r * (flat if math.sin(a) > 0 else 1)
        pts.append((rx * math.cos(a) * r, y))
    return smooth(pts)

def G(body, x=0, y=0, s=1.0, rot=0.0, op=1.0, extra=""):
    tr = f"translate({f(x)},{f(y)})" + (f" rotate({f(rot)})" if rot else "") + (f" scale({s:.4f})" if s != 1 else "")
    o = f' opacity="{op:.3f}"' if op < 0.999 else ""
    return f'<g transform="{tr}"{o}{extra}>{body}</g>'

def text(s, x, y, size, fill="#fff", weight=900, stroke=OL, sw=None, anchor="middle", op=1.0, ls=0):
    sw = size * 0.14 if sw is None else sw
    st = f' stroke="{stroke}" stroke-width="{f(sw)}" stroke-linejoin="round" paint-order="stroke"' if stroke else ""
    l = f' letter-spacing="{ls}"' if ls else ""
    return (f'<text x="{f(x)}" y="{f(y)}" font-family="{FONT}" font-weight="{weight}" font-size="{size}" fill="{fill}"'
            f' text-anchor="{anchor}" dominant-baseline="middle"{st}{l} opacity="{op:.3f}">{s}</text>')

def pill(s, x, y, size=40, bg=YEL, fg=OL, op=1.0, s_=1.0):
    w = len(s) * size * 0.62 + size * 1.6; h = size * 1.9
    return G(f'<rect x="{f(-w/2)}" y="{f(-h/2)}" width="{f(w)}" height="{f(h)}" rx="{f(h/2)}" fill="{bg}" stroke="{OL}" stroke-width="7"/>'
             + text(s, 0, size * 0.04, size, fg, stroke=None), x, y, s_, op=op)

DEFS = f'''<defs>
<radialGradient id="brainG" cx="0.38" cy="0.3" r="0.8"><stop offset="0" stop-color="#ffc4d8"/><stop offset="0.55" stop-color="{PINK}"/><stop offset="1" stop-color="#f06b9b"/></radialGradient>
<radialGradient id="glowY"><stop offset="0" stop-color="#fff3b0" stop-opacity="0.9"/><stop offset="1" stop-color="#fff3b0" stop-opacity="0"/></radialGradient>
<radialGradient id="glowB"><stop offset="0" stop-color="#a8e6ff" stop-opacity="0.75"/><stop offset="1" stop-color="#a8e6ff" stop-opacity="0"/></radialGradient>
<radialGradient id="glowR"><stop offset="0" stop-color="#ff3b55" stop-opacity="0.85"/><stop offset="1" stop-color="#ff3b55" stop-opacity="0"/></radialGradient>
<radialGradient id="vig" cx="0.5" cy="0.5" r="0.75"><stop offset="0.6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.55"/></radialGradient>
<linearGradient id="beerG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd25a"/><stop offset="1" stop-color="#f29a1a"/></linearGradient>
<linearGradient id="screenG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c9f3ff"/><stop offset="1" stop-color="#6cc9ff"/></linearGradient>
<clipPath id="eyeL"><ellipse cx="-68" cy="12" rx="40" ry="46"/></clipPath>
<clipPath id="eyeR"><ellipse cx="68" cy="12" rx="40" ry="46"/></clipPath>
</defs>'''

def bg(top, bot, extra=""):
    return (f'<linearGradient id="bgG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bot}"/></linearGradient>'
            f'<rect width="1080" height="1920" fill="url(#bgG)"/>{extra}')

def stars(t, n=40, seed=3, ymax=1100, op=1.0):
    import random
    r = random.Random(seed); out = ""
    for i in range(n):
        x, y, s, ph = r.uniform(30, 1050), r.uniform(60, ymax), r.uniform(2, 5), r.uniform(0, 6.3)
        out += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(s)}" fill="#fff" opacity="{op * (0.45 + 0.4 * math.sin(ph + t * 3)):.2f}"/>'
    return out

# ---------- Brainy ----------
FOLDS = ["M-150,-62 q28,-30 58,-6 q22,18 46,-8", "M-118,-118 q34,-24 66,2", "M-178,6 q24,-22 50,2",
         "M150,-62 q-28,-30 -58,-6 q-22,18 -46,-8", "M118,-118 q-34,-24 -66,2", "M178,6 q-24,-22 -50,2",
         "M0,-150 q-16,26 0,52 q16,24 0,46"]

def limb(x0, y0, x1, y1, bend=0, w=30, color=PINK):
    mx, my = (x0 + x1) / 2 + bend, (y0 + y1) / 2 - abs(bend) * 0.3
    d = f"M{f(x0)},{f(y0)} Q{f(mx)},{f(my)} {f(x1)},{f(y1)}"
    return (f'<path d="{d}" fill="none" stroke="{OL}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w - 14}" stroke-linecap="round"/>')

def eye(side, kind, look, red, blink):
    cx = -68 if side == "L" else 68; cy = 12
    if blink or kind == "closed":
        return f'<path d="M{cx-34},{cy+4} q34,26 68,0" fill="none" stroke="{OL}" stroke-width="8" stroke-linecap="round"/>'
    if kind == "happy":
        return f'<path d="M{cx-32},{cy+14} q32,-34 64,0" fill="none" stroke="{OL}" stroke-width="9" stroke-linecap="round"/>'
    rx, ry = (46, 52) if kind == "wide" else (40, 46)
    sc = "#ffe8ea" if red else "#fff"
    o = f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{sc}" stroke="{OL}" stroke-width="7"/>'
    if red:
        for a in (-0.5, 0.2, 2.6, 3.4):
            o += f'<path d="M{f(cx + rx * 0.95 * math.cos(a))},{f(cy + ry * 0.9 * math.sin(a))} q{f(-12 * math.cos(a))},{f(-6)} {f(-22 * math.cos(a))},{f(-10 * math.sin(a))}" stroke="#ff5a6a" stroke-width="3" fill="none"/>'
    px, py = cx + look[0] * 12, cy + look[1] * 10 + 4
    if kind == "spiral":
        pts = [(px + (2 + 2.2 * a) * math.cos(a), py + (2 + 2.2 * a) * math.sin(a)) for a in [i * 0.35 for i in range(40)]]
        o += f'<path d="M' + " L".join(f"{f(x)},{f(y)}" for x, y in pts) + f'" fill="none" stroke="{OL}" stroke-width="5"/>'
    else:
        pr = 12 if kind == "wide" else 19
        o += f'<circle cx="{f(px)}" cy="{f(py)}" r="{pr}" fill="{OL}"/><circle cx="{f(px + 6)}" cy="{f(py - 7)}" r="6" fill="#fff"/>'
    if kind in ("tired", "sleepy"):
        lid = cy - ry + (ry * 2) * (0.48 if kind == "tired" else 0.66)
        clip = "eyeL" if side == "L" else "eyeR"
        o += (f'<rect x="{cx-rx-2}" y="{cy-ry-4}" width="{2*rx+4}" height="{f(lid-(cy-ry-4))}" fill="{LID}" clip-path="url(#{clip})"/>'
              f'<path d="M{cx-rx+4},{f(lid)} L{cx+rx-4},{f(lid)}" stroke="{OL}" stroke-width="7" stroke-linecap="round"/>')
    return o

def mouth(kind, talk):
    if talk > 0.1 or kind in ("scream", "yawn", "open"):
        a = {"scream": 1.0, "yawn": 1.0, "open": 0.6}.get(kind, talk)
        w = 70 if kind == "scream" else (44 if kind == "yawn" else 50 + 10 * a)
        h = 76 if kind == "yawn" else 10 + 46 * a
        return (f'<path d="M{f(-w/2)},0 Q0,{f(-h*0.25)} {f(w/2)},0 Q{f(w/2)},{f(h)} 0,{f(h)} Q{f(-w/2)},{f(h)} {f(-w/2)},0Z" fill="#5a1530" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
                f'<ellipse cx="0" cy="{f(h*0.78)}" rx="{f(w*0.28)}" ry="{f(h*0.18)}" fill="#ff6f8f"/>')
    d = {"smile": "M-34,0 q34,34 68,0", "flat": "M-28,8 L28,8", "frown": "M-30,16 q30,-24 60,0",
         "wavy": "M-38,8 q10,-12 19,0 q10,12 19,0 q10,-12 19,0 q10,12 19,0", "grin": "M-40,-2 q40,46 80,0 Z"}[kind]
    fill = "#5a1530" if kind == "grin" else "none"
    return f'<path d="{d}" fill="{fill}" stroke="{OL}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'

def brainy(x, y, s=1.0, t=0.0, eyes="open", mouth_="smile", talk=0.0, look=(0, 0), arms=((20, 0), (-20, 0)),
           props=None, red=False, bags=False, brows=None, rot=0.0, legs=True, blink_off=0.0, op=1.0, squash=0.0):
    blink = (eyes in ("open", "wide", "tired") and ((t + blink_off) % 3.3) < 0.12)
    b = ""
    if legs:
        b += f'<ellipse cx="0" cy="268" rx="150" ry="22" fill="#000" opacity="0.22"/>'
        for sx in (-1, 1):
            b += limb(sx * 58, 110, sx * 70, 222, bend=0, w=32)
            b += f'<ellipse cx="{sx*84}" cy="236" rx="46" ry="25" fill="#fff" stroke="{OL}" stroke-width="7"/>'
            b += f'<path d="M{sx*50},246 L{sx*124},246" stroke="{RED}" stroke-width="7" stroke-linecap="round"/>'
    b += f'<path d="{blobpath(195, 158)}" fill="url(#brainG)" stroke="{OL}" stroke-width="10" stroke-linejoin="round"/>'
    for d in FOLDS:
        b += f'<path d="{d}" fill="none" stroke="{PINK_D}" stroke-width="8" stroke-linecap="round"/>'
    b += f'<ellipse cx="-122" cy="58" rx="26" ry="15" fill="#ff5f92" opacity="0.45"/><ellipse cx="122" cy="58" rx="26" ry="15" fill="#ff5f92" opacity="0.45"/>'
    if bags:
        for cx in (-68, 68):
            b += f'<path d="M{cx-30},64 q30,18 60,0" fill="none" stroke="#a6488a" stroke-width="6" stroke-linecap="round" opacity="0.8"/>'
    b += eye("L", eyes, look, red, blink) + eye("R", eyes, look, red, blink)
    if brows:
        a = {"tired": (10, -6), "angry": (-14, 14), "worried": (16, -10), "up": (-4, -4)}[brows]
        for sx in (-1, 1):
            b += f'<path d="M{sx*40},{-46 + a[0]*0.5} L{sx*100},{-46 + a[1]*0.5 + (a[0]-a[1])*0.0}" stroke="{OL}" stroke-width="10" stroke-linecap="round" transform="rotate({sx*a[0]*0.8} {sx*70} -46)"/>'
    b += G(mouth(mouth_, talk), 0, 82)
    for i, (ang, bend) in enumerate(arms):
        sx = -1 if i == 0 else 1
        x0, y0 = sx * 172, 52
        a = math.radians(ang)
        hx, hy = x0 + sx * 120 * math.sin(a), y0 + 120 * math.cos(a)
        b += limb(x0, y0, hx, hy, bend=sx * bend, w=30)
        b += f'<circle cx="{f(hx)}" cy="{f(hy)}" r="24" fill="{PINK}" stroke="{OL}" stroke-width="7"/>'
        if props and props.get("LR"[i]): b += G(props["LR"[i]], hx, hy)
    sy, sxx = 1 - squash, 1 + squash * 0.6
    return G(f'<g transform="translate(0,262) scale({sxx:.3f},{sy:.3f}) translate(0,-262)">{b}</g>', x, y, s, rot, op)

# ---------- Requisiten ----------
def phone(glow=True):
    o = '<g transform="rotate(-12)">'
    o += f'<rect x="-30" y="-56" width="60" height="104" rx="12" fill="#2a2540" stroke="{OL}" stroke-width="6"/>'
    o += f'<rect x="-22" y="-46" width="44" height="80" rx="6" fill="url(#screenG)"/>'
    return o + "</g>"

def beer(full=1.0):
    h = 110 * full
    return (f'<g transform="translate(0,-40)"><path d="M54,-30 q46,0 46,40 q0,40 -46,40" fill="none" stroke="{OL}" stroke-width="22"/>'
            f'<path d="M54,-30 q46,0 46,40 q0,40 -46,40" fill="none" stroke="#e9f6ff" stroke-width="10"/>'
            f'<rect x="-56" y="-70" width="112" height="140" rx="16" fill="#e9f6ff" stroke="{OL}" stroke-width="7"/>'
            + (f'<rect x="-46" y="{f(62 - h)}" width="92" height="{f(h)}" rx="8" fill="url(#beerG)"/>' if full > 0 else "")
            + (f'<path d="M-60,{f(62-h)} q15,-30 40,-14 q20,-26 44,-4 q24,-14 36,14 q4,16 -10,16 l-100,0 q-14,0 -10,-12Z" fill="#fff" stroke="{OL}" stroke-width="6"/>' if full > 0.3 else "")
            + "</g>")

def coffee():
    return (f'<g transform="translate(0,-30)"><path d="M44,-10 q34,0 34,26 q0,26 -34,26" fill="none" stroke="{OL}" stroke-width="20"/>'
            f'<path d="M44,-10 q34,0 34,26 q0,26 -34,26" fill="none" stroke="#fff" stroke-width="8"/>'
            f'<path d="M-50,-36 L50,-36 L42,52 q-2,14 -16,14 L-26,66 q-14,0 -16,-14Z" fill="#fff" stroke="{OL}" stroke-width="7"/>'
            f'<rect x="-48" y="-6" width="96" height="26" fill="{RED}" opacity="0.9"/>'
            f'<path d="M-14,-56 q-12,-20 0,-36 M14,-56 q-12,-20 0,-36" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round" opacity="0.8"/></g>')

def clock(r, t, speed=1.0, hour=3.0):
    o = f'<circle r="{r}" fill="#fbf6ec" stroke="{OL}" stroke-width="{f(r*0.09)}"/>'
    for i in range(12):
        a = math.radians(i * 30); r1, r2 = r * 0.72, r * (0.82 if i % 3 else 0.62)
        o += f'<line x1="{f(r1*math.sin(a))}" y1="{f(-r1*math.cos(a))}" x2="{f(r*0.86*math.sin(a))}" y2="{f(-r*0.86*math.cos(a))}" stroke="{OL}" stroke-width="{f(r*0.05)}" stroke-linecap="round"/>' if i % 3 == 0 else \
             f'<circle cx="{f(r*0.8*math.sin(a))}" cy="{f(-r*0.8*math.cos(a))}" r="{f(r*0.03)}" fill="{OL}"/>'
    m = (t * speed * 360) % 360; h = hour * 30 + m / 12
    for ang, ln, w, c in ((h, 0.48, 0.08, OL), (m, 0.7, 0.05, OL), (m * 12, 0.76, 0.025, RED)):
        a = math.radians(ang)
        o += f'<line x1="0" y1="0" x2="{f(r*ln*math.sin(a))}" y2="{f(-r*ln*math.cos(a))}" stroke="{c}" stroke-width="{f(r*w)}" stroke-linecap="round"/>'
    return o + f'<circle r="{f(r*0.07)}" fill="{RED}" stroke="{OL}" stroke-width="3"/>'

def zzz(t, x, y, s=1.0):
    o = ""
    for i in range(3):
        p = ((t * 0.6 + i / 3) % 1)
        o += text("Z", x + 60 * p + i * 8, y - 160 * p, int((40 + 26 * i) * s), "#fff", op=math.sin(p * math.pi))
    return o

def sparks(t, x, y, r=60, n=3, color=YEL):
    o = ""
    for i in range(n):
        a = t * 4 + i * 2 * math.pi / n
        px, py = x + r * math.cos(a), y + r * 0.35 * math.sin(a)
        o += G(f'<path d="M0,-18 L5,-5 L18,0 L5,5 L0,18 L-5,5 L-18,0 L-5,-5Z" fill="{color}" stroke="{OL}" stroke-width="4"/>', px, py, 1.2)
    return o

def meter(x, y, w, v, vmax=0.12, limit=None, label="BLOOD ALCOHOL", over_red=True):
    col = RED if (limit is not None and v > limit and over_red) else YEL
    o = text(label, x, y - 46, 38, "#fff", anchor="start")
    o += f'<rect x="{x}" y="{y}" width="{w}" height="58" rx="29" fill="#000" opacity="0.28"/>'
    o += f'<rect x="{x}" y="{y}" width="{w}" height="58" rx="29" fill="none" stroke="{OL}" stroke-width="7"/>'
    fw = max(58, w * clamp(v / vmax))
    o += f'<rect x="{x}" y="{y}" width="{f(fw)}" height="58" rx="29" fill="{col}" stroke="{OL}" stroke-width="7"/>'
    if limit is not None:
        lx = x + w * limit / vmax
        o += f'<rect x="{f(lx-5)}" y="{y-20}" width="10" height="98" rx="5" fill="#fff" stroke="{OL}" stroke-width="4"/>'
        o += text("US LIMIT 0.08", lx, y + 110, 36, "#fff")
    return o

def sign_text(s, x, y, w, h, fill="#fff", fg=OL, size=44, rot=0):
    return G(f'<rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="16" fill="{fill}" stroke="{OL}" stroke-width="7"/>' + text(s, 0, 2, size, fg, stroke=None), x, y, rot=rot)

# ---------- weitere Figuren ----------
def face(eyes="open", mouth_="smile", s=1.0, look=(0, 0), talk=0.0, t=0.0):
    """Kleines Gesicht für Nebenfiguren (Mittelpunkt 0,0)."""
    o = ""
    blink = eyes == "open" and (t % 2.9) < 0.12
    for sx in (-1, 1):
        cx = sx * 26
        if blink or eyes == "closed":
            o += f'<path d="M{cx-14},2 q14,12 28,0" fill="none" stroke="{OL}" stroke-width="6" stroke-linecap="round"/>'
        elif eyes == "angry":
            o += f'<circle cx="{cx}" cy="4" r="13" fill="#fff" stroke="{OL}" stroke-width="5"/><circle cx="{cx+look[0]*4}" cy="6" r="7" fill="{OL}"/>'
            o += f'<path d="M{cx-18},{-14 if sx<0 else -24} L{cx+18},{-24 if sx<0 else -14}" stroke="{OL}" stroke-width="7" stroke-linecap="round"/>'
        else:
            o += f'<circle cx="{cx}" cy="4" r="14" fill="#fff" stroke="{OL}" stroke-width="5"/><circle cx="{cx+look[0]*5}" cy="{6+look[1]*4}" r="7" fill="{OL}"/>'
    o += G(mouth(mouth_, talk), 0, 34, 0.55)
    return G(o, 0, 0, s)

def amygdala(t, wild=0.0):
    j = wild * abs(math.sin(t * 14)) * 40
    o = f'<ellipse cx="0" cy="96" rx="80" ry="16" fill="#000" opacity="0.25"/>'
    body = f'<path d="M0,-80 C60,-80 84,-10 70,40 C58,86 -58,86 -70,40 C-84,-10 -60,-80 0,-80Z" fill="#ff4d6a" stroke="{OL}" stroke-width="8"/>'
    body += f'<rect x="-26" y="-118" width="52" height="40" rx="14" fill="{RED if int(t*8)%2 and wild else "#ff9aa8"}" stroke="{OL}" stroke-width="6"/>'
    body += f'<rect x="-34" y="-84" width="68" height="12" rx="5" fill="#3a2a5a"/>'
    body += G(face("angry" if wild else "open", "scream" if wild > 0.5 else "smile", 1.1, t=t), 0, -6)
    for sx in (-1, 1):
        a = (60 + 50 * math.sin(t * 18 * wild + sx)) if wild else 20
        x1, y1 = sx * (70 + 50 * math.sin(math.radians(a))), 10 - 50 * math.cos(math.radians(a)) + 40
        body += limb(sx * 62, 10, x1, y1 - 40, 0, 22, "#ff4d6a") + f'<circle cx="{f(x1)}" cy="{f(y1-40)}" r="14" fill="#ff4d6a" stroke="{OL}" stroke-width="5"/>'
    if wild:
        for i in range(3):
            r = 120 + 34 * i + 20 * math.sin(t * 10)
            body += f'<path d="M{f(-r*0.7)},{f(-r*0.7)} A{f(r)},{f(r)} 0 0 1 {f(r*0.7)},{f(-r*0.7)}" fill="none" stroke="{YEL}" stroke-width="8" stroke-linecap="round" opacity="{0.8 - 0.2*i:.2f}"/>'
    return o + G(body, 0, -j)

def broom(rot=0):
    return G(f'<line x1="0" y1="-120" x2="0" y2="60" stroke="#8a5a2b" stroke-width="12" stroke-linecap="round"/>'
             f'<path d="M-34,60 L34,60 L46,120 L-46,120Z" fill="{YEL}" stroke="{OL}" stroke-width="6"/>'
             f'<path d="M-20,66 L-26,116 M0,66 L0,116 M20,66 L26,116" stroke="#c9892a" stroke-width="4"/>', 0, 0, rot=rot)

def janitor(t, sweep=True, asleep=False, ph=0.0):
    a = 22 * math.sin(t * 6 + ph) if sweep and not asleep else (14 if asleep else 0)
    o = f'<ellipse cx="0" cy="92" rx="70" ry="14" fill="#000" opacity="0.25"/>'
    o += G(broom(a), 62, 10)
    o += f'<path d="{blobpath(66, 76, 5, 0.03)}" fill="{BLUE}" stroke="{OL}" stroke-width="7" transform="translate(0,10)"/>'
    o += f'<path d="M-52,-46 Q0,-100 52,-46Z" fill="#2c4a9a" stroke="{OL}" stroke-width="6"/><rect x="-6" y="-56" width="70" height="14" rx="7" fill="#2c4a9a" stroke="{OL}" stroke-width="5"/>'
    o += G(face("closed" if asleep else "open", "flat" if asleep else "smile", 0.9, t=t + ph), 0, 6)
    o += limb(40, 20, 60, 0, 0, 20, BLUE) + f'<circle cx="60" cy="0" r="12" fill="{BLUE}" stroke="{OL}" stroke-width="5"/>'
    return o

def gunk(t, ph=0.0, eyes=True):
    w = 1 + 0.04 * math.sin(t * 3 + ph)
    o = f'<path d="{blobpath(58*w, 40/w, 6, 0.08, ph)}" fill="{PURPLE}" stroke="{OL}" stroke-width="6"/>'
    o += f'<path d="M-30,30 q4,26 10,0 M14,32 q5,34 12,0" fill="{PURPLE}" stroke="{OL}" stroke-width="5"/>'
    if eyes: o += G(face("open", "frown", 0.6, t=t + ph), 0, -6)
    return o

def bin_():
    return (f'<path d="M-60,-70 L60,-70 L50,80 L-50,80Z" fill="#7d8aa6" stroke="{OL}" stroke-width="7"/>'
            f'<rect x="-72" y="-92" width="144" height="26" rx="10" fill="#9aa7c2" stroke="{OL}" stroke-width="7"/>'
            f'<path d="M-24,-50 L-20,60 M0,-50 L0,60 M24,-50 L20,60" stroke="{OL}" stroke-width="5" opacity="0.4"/>')

def hormone(t, color, mood="open", mouth_="smile", talk=0.0):
    o = f'<ellipse cx="0" cy="150" rx="110" ry="18" fill="#000" opacity="0.25"/>'
    o += f'<path d="{blobpath(120, 130, 4, 0.04, t*0.5)}" fill="{color}" stroke="{OL}" stroke-width="9"/>'
    o += f'<ellipse cx="-40" cy="-60" rx="30" ry="16" fill="#fff" opacity="0.35"/>'
    o += G(face(mood, mouth_, 1.6, t=t, talk=talk), 0, -10)
    for sx in (-1, 1):
        o += limb(sx * 50, 120, sx * 60, 168, 0, 26, color) + f'<ellipse cx="{sx*70}" cy="174" rx="30" ry="15" fill="{color}" stroke="{OL}" stroke-width="6"/>'
    return o

def megaphone():
    return G(f'<path d="M0,-22 L90,-58 L90,58 L0,22Z" fill="{YEL}" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
             f'<rect x="-30" y="-24" width="36" height="48" rx="8" fill="#fff" stroke="{OL}" stroke-width="7"/>', 0, 0, rot=-15)

def board(s, size=38):
    w = len(s) * size * 0.64 + 50
    return (f'<line x1="0" y1="0" x2="0" y2="-120" stroke="#8a5a2b" stroke-width="12"/>'
            f'<rect x="{-w/2}" y="-200" width="{w}" height="96" rx="12" fill="#fff" stroke="{OL}" stroke-width="7"/>' + text(s, 0, -150, size, OL, stroke=None))

def chips():
    return (f'<path d="M-60,-80 L60,-80 L72,80 L-72,80Z" fill="{RED}" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
            f'<path d="M-60,-80 l12,-14 l12,14 l12,-14 l12,14 l12,-14 l12,14 l12,-14 l12,14 l12,-14 l12,14" fill="{RED}" stroke="{OL}" stroke-width="6"/>'
            f'<ellipse cx="0" cy="4" rx="40" ry="30" fill="{YEL}" stroke="{OL}" stroke-width="5"/>' + text("CHIPS", 0, 6, 26, OL, stroke=None))

def cookie(r=46):
    o = f'<circle r="{r}" fill="#d89a52" stroke="{OL}" stroke-width="6"/>'
    for a, d in ((0.3, 0.5), (2.1, 0.45), (3.6, 0.55), (5.0, 0.3), (1.2, 0.1)):
        o += f'<circle cx="{f(r*d*math.cos(a))}" cy="{f(r*d*math.sin(a))}" r="{f(r*0.13)}" fill="#5a3418"/>'
    return o

def rbc(r=50):
    return f'<ellipse rx="{r}" ry="{r*0.82}" fill="#e8344f" stroke="{OL}" stroke-width="6"/><ellipse rx="{r*0.5}" ry="{r*0.38}" fill="#b81f3a"/>'

def cube(t, ph=0.0, eyes=True):
    o = f'<rect x="-40" y="-40" width="80" height="80" rx="16" fill="#fff" stroke="{OL}" stroke-width="6"/><path d="M-26,-24 l8,0 M10,-28 l6,4 M-10,18 l6,-4" stroke="#cfd8ff" stroke-width="5" stroke-linecap="round"/>'
    if eyes: o += G(face("open", "smile", 0.6, t=t + ph), 0, 2)
    return o

def cell_house(locked=1.0, flash=0.0):
    o = f'<circle r="240" fill="#ffd9a8" stroke="{OL}" stroke-width="10"/><circle cx="60" cy="-60" r="80" fill="#c98a5a" stroke="{OL}" stroke-width="7" opacity="0.8"/>'
    o += f'<rect x="-230" y="-10" width="120" height="180" rx="30" fill="#a8683a" stroke="{OL}" stroke-width="8"/>'
    lc = RED if flash > 0.5 else "#ffcf4d"
    o += f'<path d="M-188,30 a22,22 0 0 1 44,0 l0,16" fill="none" stroke="{OL}" stroke-width="9"/><rect x="-200" y="44" width="68" height="56" rx="10" fill="{lc}" stroke="{OL}" stroke-width="7"/>'
    o += f'<circle cx="-166" cy="66" r="7" fill="{OL}"/><rect x="-169" y="66" width="6" height="18" fill="{OL}"/>'
    return o

def key_char(t):
    o = f'<circle cx="-70" cy="0" r="48" fill="{YEL}" stroke="{OL}" stroke-width="8"/><circle cx="-70" cy="0" r="16" fill="#9a3a1e" opacity="0.0"/>'
    o += f'<rect x="-26" y="-16" width="140" height="32" rx="10" fill="{YEL}" stroke="{OL}" stroke-width="8"/>'
    o += f'<path d="M80,16 l0,28 l18,0 l0,-28 M50,16 l0,20 l16,0 l0,-20" fill="{YEL}" stroke="{OL}" stroke-width="7"/>'
    o += G(face("open", "smile", 0.75, t=t), -70, -4)
    return o + text("INSULIN", 10, -60, 30, YEL)

def car(t, swerve=0.0):
    o = f'<ellipse cx="0" cy="96" rx="210" ry="18" fill="#000" opacity="0.3"/>'
    o += f'<path d="M-200,40 Q-196,-6 -140,-10 L-90,-70 Q-60,-100 20,-100 L90,-100 Q130,-96 150,-50 L190,-12 Q220,0 216,46 L216,70 L-200,70Z" fill="{BLUE}" stroke="{OL}" stroke-width="9" stroke-linejoin="round"/>'
    o += f'<path d="M-70,-62 Q-50,-86 0,-86 L0,-18 L-112,-18Z" fill="#cfefff" stroke="{OL}" stroke-width="6"/><path d="M20,-86 L80,-86 Q110,-84 128,-40 L136,-18 L20,-18Z" fill="#cfefff" stroke="{OL}" stroke-width="6"/>'
    for wx in (-120, 130):
        o += f'<circle cx="{wx}" cy="72" r="44" fill="#2a2540" stroke="{OL}" stroke-width="7"/><circle cx="{wx}" cy="72" r="18" fill="#cfd3e0"/>'
        a = t * 900; o += f'<line x1="{wx}" y1="72" x2="{f(wx+16*math.cos(math.radians(a)))}" y2="{f(72+16*math.sin(math.radians(a)))}" stroke="{OL}" stroke-width="5"/>'
    return o

def monitor(content=""):
    return (f'<rect x="-230" y="-160" width="460" height="300" rx="26" fill="#2a2540" stroke="{OL}" stroke-width="9"/>'
            f'<rect x="-206" y="-136" width="412" height="252" rx="14" fill="#f4f0ff"/>{content}'
            f'<rect x="-30" y="140" width="60" height="50" fill="#2a2540" stroke="{OL}" stroke-width="7"/><rect x="-110" y="186" width="220" height="24" rx="10" fill="#2a2540" stroke="{OL}" stroke-width="7"/>')

def spider(t):
    o = ""
    for sx in (-1, 1):
        for i in range(4):
            a = -40 + i * 26 + 6 * math.sin(t * 8 + i)
            x1 = sx * 70; y1 = -20 + i * 14
            o += f'<path d="M{sx*20},{-6+i*8} Q{sx*60},{f(-60+i*20)} {f(x1+sx*30)},{f(y1+40+a*0.3)}" fill="none" stroke="{OL}" stroke-width="7" stroke-linecap="round"/>'
    o += f'<ellipse cx="0" cy="10" rx="42" ry="34" fill="#3a2a5a" stroke="{OL}" stroke-width="6"/><circle cx="0" cy="-30" r="26" fill="#3a2a5a" stroke="{OL}" stroke-width="6"/>'
    o += f'<circle cx="-9" cy="-34" r="7" fill="{RED}"/><circle cx="9" cy="-34" r="7" fill="{RED}"/>'
    return o

def check(color=MINT):
    return f'<path d="M-30,0 L-8,22 L34,-26" fill="none" stroke="{color}" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>'

def stamp(s, color, size=70):
    w = len(s) * size * 0.66 + 60
    return (f'<rect x="{-w/2}" y="{-size*0.85}" width="{w}" height="{size*1.7}" rx="18" fill="#fff" fill-opacity="0.9" stroke="{color}" stroke-width="12"/>'
            + text(s, 0, 4, size, color, stroke=None))

def nightcap():
    return (f'<path d="M-150,-80 Q-60,-190 40,-170 Q150,-150 210,-40 Q120,-120 30,-110 Q-60,-100 -150,-80Z" fill="{BLUE}" stroke="{OL}" stroke-width="8"/>'
            f'<path d="M-160,-74 Q-40,-128 120,-104" fill="none" stroke="#fff" stroke-width="22" stroke-linecap="round"/><circle cx="214" cy="-34" r="30" fill="#fff" stroke="{OL}" stroke-width="7"/>')

def window_night(t, x, y, w=300, h=330):
    o = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="#0e0b33" stroke="#3b2d7a" stroke-width="22"/>'
    o += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="none" stroke="{OL}" stroke-width="6"/>'
    import random
    r = random.Random(1)
    for i in range(10):
        sx, sy = x + r.uniform(20, w - 20), y + r.uniform(20, h - 20)
        o += f'<circle cx="{f(sx)}" cy="{f(sy)}" r="{f(r.uniform(2,4))}" fill="#fff" opacity="{0.5+0.4*math.sin(t*3+i):.2f}"/>'
    o += G('<circle r="52" fill="#fff5c4" stroke="#1d1340" stroke-width="6"/><circle cx="22" cy="-14" r="44" fill="#0e0b33"/>', x + w * 0.62, y + h * 0.35)
    o += f'<line x1="{x+w/2}" y1="{y}" x2="{x+w/2}" y2="{y+h}" stroke="#3b2d7a" stroke-width="14"/><line x1="{x}" y1="{y+h/2}" x2="{x+w}" y2="{y+h/2}" stroke="#3b2d7a" stroke-width="14"/>'
    return o

def bed_back():
    return (f'<rect x="110" y="720" width="860" height="330" rx="60" fill="#4a2f8f" stroke="{OL}" stroke-width="10"/>'
            f'<rect x="150" y="760" width="780" height="40" rx="20" fill="#5b3aa8" opacity="0.7"/>'
            f'<path d="M260,900 Q540,800 820,900 Q860,960 820,990 L260,990 Q220,960 260,900Z" fill="#f3f0ff" stroke="{OL}" stroke-width="8"/>')

def bed_front(t=0):
    return (f'<path d="M50,1000 Q300,950 540,975 Q780,950 1030,1000 L1030,1250 L50,1250Z" fill="#8e6be0" stroke="{OL}" stroke-width="10" stroke-linejoin="round"/>'
            f'<path d="M120,1060 q90,30 180,0 M420,1090 q110,30 220,0 M760,1060 q90,30 180,0" fill="none" stroke="#6c4ac0" stroke-width="8" stroke-linecap="round"/>'
            f'<path d="M50,1180 L1030,1180" stroke="#6c4ac0" stroke-width="10"/>')

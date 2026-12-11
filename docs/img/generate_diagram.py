"""Generates the FIWARE Made Simple architecture diagram.

Usage: python3 docs/img/generate_diagram.py docs/img/architecture.svg
"""
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

LOGO = Path(__file__).parent / "logo" / "fiware-made-simple-horizontal.svg"
DY = 34                           # extra header height for the logo; the rest of the diagram moves down
W, H = 1600, 1056 + DY
FONT = "'Helvetica Neue', Helvetica, Arial, sans-serif"

C = dict(
    text="#1f2937", muted="#6b7280", line="#d1d5db",
    app_bg="#f5f3ff", app_bd="#ddd6fe", app_tx="#6d28d9",
    be_bg="#eff6ff", be_bd="#bfdbfe", be_tx="#1d4ed8",
    iot_bg="#ecfdf5", iot_bd="#a7f3d0", iot_tx="#047857",
    ge="#2563eb", comp="#94a3b8",
    tel="#0d9488", cmd="#ea580c", gray="#64748b",
)

out = []
add = out.append


def t(x, y, s, size=14, weight=400, fill=None, anchor="start", italic=False, ls=None):
    style = f' font-style="italic"' if italic else ""
    spacing = f' letter-spacing="{ls}"' if ls else ""
    add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill or C["text"]}" '
        f'text-anchor="{anchor}"{style}{spacing}>{escape(s)}</text>')


def rect(x, y, w, h, fill, stroke, r=14, sw=1.2, dash=None, extra=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d} {extra}/>')


HEADERS = []


def band(y, h, bg, bd, tx, title, subtitle=""):
    rect(40, y, W - 80, h, bg, bd, r=18)
    HEADERS.append((y, bg, tx, title, subtitle))


def band_headers():
    """Drawn last, with a background, so the arrows pass behind the text."""
    for y, bg, tx, title, subtitle in HEADERS:
        sx = L + len(title) * 12 + 14
        w = sx - L + len(subtitle) * 6.9 + 18
        rect(L - 8, y + 13, w, 28, bg, bg, r=8, sw=0)
        t(L, y + 32, title, 15, 700, tx, ls="1.5")
        if subtitle:
            t(sx, y + 32, subtitle, 13.5, 400, C["muted"])


def chip_w(label, published=True):
    return 9 + len(label) * 7.4 + (14 if published else 0)


def chip(x, y, label, published=True, color=None):
    """Port badge with its right edge at x."""
    color = color or C["be_tx"]
    w = chip_w(label, published)
    if published:
        rect(x - w, y, w, 22, color, color, r=11, sw=1)
        add(f'<circle cx="{x - w + 11}" cy="{y + 11}" r="3.2" fill="#ffffff"/>')
        t(x - w + 19, y + 15.5, label, 12, 600, "#ffffff")
    else:
        rect(x - w, y, w, 22, "#ffffff", C["comp"], r=11, sw=1.2, dash="3 2")
        t(x - w / 2, y + 15.5, label, 12, 600, C["muted"], anchor="middle")


def card(x, y, w, h, title, lines, kind=None, chips=()):
    """kind: 'ge' (FIWARE Generic Enabler), 'comp' (complementary), or None."""
    rect(x, y, w, h, "#ffffff", C["line"], r=12, extra='filter="url(#shadow)"')
    ty = y + 32
    if kind:
        accent = C["ge"] if kind == "ge" else C["comp"]
        add(f'<rect x="{x}" y="{y}" width="6" height="{h}" rx="3" fill="{accent}"/>')
        tag = "FIWARE GE" if kind == "ge" else "COMPLEMENTARY"
        t(x + 22, y + 24, tag, 10.5, 700, accent, ls="1.2")
        ty = y + 48
    t(x + 22, ty, title, 18, 700)
    for i, ln in enumerate(lines):
        t(x + 22, ty + 24 + i * 21, ln, 13.5, 400, C["muted"])
    cx = x + w - 14
    for label, pub in chips:
        chip(cx, y + 12, label, pub)
        cx -= chip_w(label, pub) + 6


def arrow(points, color, style="solid", width=2.2, marker=None):
    dash = {"solid": "", "mqtt": ' stroke-dasharray="9 6"', "mongo": ' stroke-dasharray="2 5"'}[style]
    cap = ' stroke-linecap="round"' if style == "mongo" else ""
    d = "M" + " L".join(f"{x} {y}" for x, y in points)
    m = marker or {C["tel"]: "tel", C["cmd"]: "cmd", C["gray"]: "gray"}[color]
    add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{dash}{cap} marker-end="url(#a-{m})"/>')


def badge(x, y, label, color):
    add(f'<circle cx="{x}" cy="{y}" r="12" fill="{color}" stroke="#ffffff" stroke-width="2.5"/>')
    t(x, y + 4.5, label, 12.5, 700, "#ffffff", anchor="middle")


def label(x, y, s, color=None, anchor="start", size=12.5, weight=600):
    t(x, y, s, size, weight, color or C["muted"], anchor=anchor)


# ---------------------------------------------------------------- header
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
    f'font-family="{FONT}" role="img" aria-labelledby="title desc">')
add('<title id="title">FIWARE Made Simple: architecture</title>')
add('<desc id="desc">Application, back-end, and IoT layers of FIWARE Made Simple, with the telemetry and command flows.</desc>')
add('<defs>')
add('<filter id="shadow" x="-5%" y="-5%" width="110%" height="120%"><feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#0f172a" flood-opacity="0.08"/></filter>')
for name, color in (("tel", C["tel"]), ("cmd", C["cmd"]), ("gray", C["gray"])):
    add(f'<marker id="a-{name}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M0 0 L10 5 L0 10 z" fill="{color}"/></marker>')
add('</defs>')
add(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')


def logo(x, y, height):
    """Embeds the horizontal logo (cube + wordmark as paths) from docs/img/logo."""
    src = LOGO.read_text(encoding="utf-8")
    src = re.sub(r"<metadata>.*?</metadata>", "", src, flags=re.S)
    vb = re.search(r'viewBox="([^"]+)"', src).group(1)
    inner = src[src.index(">") + 1:src.rindex("</svg>")]
    vw, vh = map(float, vb.split()[2:])
    add(f'<svg x="{x}" y="{y}" width="{height * vw / vh:.1f}" height="{height}" viewBox="{vb}">{inner}</svg>')
    return height * vw / vh


lw = logo(28, 6, 124)
dx = 28 + lw + 26
add(f'<line x1="{dx}" y1="34" x2="{dx}" y2="106" stroke="{C["line"]}" stroke-width="1.5"/>')
t(dx + 28, 79, "Platform architecture", 26, 700)     # vertically centered on the divider (34-106)
add(f'<g transform="translate(0,{DY})">')

LEG = (275, 480, 735)            # legend columns, from the legend's left edge
# columns: four 300 px columns, 80 px apart, centered in the bands (40 px of margin on each side);
# L is the left edge of the content, shared by the cards and the band titles
L, CW = 80, 300
X = [L + i * 380 for i in range(4)]
MID = [x + CW / 2 for x in X]

# ---------------------------------------------------------------- APPLICATION
AY, AH = 104, 196
band(AY, AH, C["app_bg"], C["app_bd"], C["app_tx"], "APPLICATION")
cy, ch = AY + 56, 116
AW = 272                           # five application cards, 20 px apart, over the four back-end columns
AX = [L + i * (AW + 20) for i in range(5)]
card(AX[0], cy, AW, ch, "Provisioning", ["Postman · scripts", "registers service groups and devices"])
card(AX[1], cy, AW, ch, "Context applications", ["Postman · web · mobile", "query entities, send commands"])
card(AX[2], cy, AW, ch, "AI agents", ["LLM agents · tools / MCP", "read data, send commands"])
card(AX[3], cy, AW, ch, "Dashboards", ["dashboard.py (Dash) · chart.py", "query the history"])
card(AX[4], cy, AW, ch, "Data analysis", ["Compass · Python · BI", "reader user (read-only)"])
APP_BOTTOM = cy + ch

# ---------------------------------------------------------------- BACK-END
BY, BH = 330, 480
band(BY, BH, C["be_bg"], C["be_bd"], C["be_tx"], "BACK-END")
R1, R2, RH = BY + 66, BY + 290, 140
card(X[0], R1, CW, RH, "IoT Agent UltraLight", ["translates MQTT/HTTP ↔ NGSI-v2", "and forwards the commands"], "ge",
     chips=((":7896", True), (":4041", True)))
card(X[1], R1, CW, RH, "Orion Context Broker", ["CURRENT state of the entities", "NGSI-v2 API · subscriptions"], "ge",
     chips=((":1026", True),))
card(X[2], R1, CW, RH, "STH-Comet", ["short-term history", "lastN queries and aggregations"], "ge",
     chips=((":8666", True),))
card(X[3], R1, CW, RH, "MongoDB · history", ["sth_<service> databases", "authentication enabled"], "comp",
     chips=((":27017", True),))
MW = 230
card(X[0], R2, MW, RH, "Mosquitto", ["MQTT broker", "+ :9001 (WebSocket)"], "comp", chips=((":1883", True),))
card(X[1], R2, CW, RH, "MongoDB · context", ["orion-<service> · iotagentul", "no password"], "comp",
     chips=(("internal", False),))

# internal network note
nx, ny, nw, nh = X[2], R2, X[3] + CW - X[2], RH
rect(nx, ny, nw, nh, "#ffffff", C["be_bd"], r=12, dash="5 4", sw=1.4)
t(nx + 22, ny + 38, "Internal Docker network", 15, 700, C["be_tx"])
t(nx + 22, ny + 63, "Containers reach each other by service name:", 13.5, 400, C["muted"])
t(nx + 22, ny + 88, "orion:1026 · iot-agent:4041 · sth-comet:8666", 13.5, 600, C["text"])
t(nx + 22, ny + 110, "mosquitto:1883 · mongo-db:27017 · mongo-db-sth:27017", 13.5, 600, C["text"])

# ---------------------------------------------------------------- IoT
IY, IH = 840, 186
band(IY, IH, C["iot_bg"], C["iot_bd"], C["iot_tx"], "IoT")
iy, ih = IY + 50, 116
card(X[0], iy, MW, ih, "MQTT device", ["UltraLight over MQTT", "e.g., ESP32, Python simulator"])
HX = X[0] + 245
card(HX, iy, 270, ih, "HTTP device", ["UltraLight over HTTP", "e.g., Postman (folder 3)"])
ox = X[0] + 560
# legend: every key of the diagram, one column per kind of mark;
# the step-by-step of the flows (1-6, A-E) is in docs/02-architecture.md
rect(ox, iy, X[3] + CW - ox, ih, "#ffffff", "#e2e8f0", r=12, sw=1.2)
t(ox + 22, iy + 30, "How to read", 15, 700)
t(ox + 122, iy + 30, "·  arrows start at whoever initiates the connection", 13.5, 400, C["muted"])
ROWS = [iy + 56 + i * 23 for i in range(3)]
for yy, (style, name) in zip(ROWS, (("solid", "HTTP / NGSI-v2 (REST)"), ("mqtt", "MQTT"), ("mongo", "MongoDB"))):
    arrow([(ox + 22, yy), (ox + 70, yy)], C["gray"], style, width=2)
    t(ox + 84, yy + 4.5, name, 13.5)
lx = ox + LEG[0]
for yy, (color, name) in zip(ROWS, ((C["ge"], "FIWARE Generic Enabler"), (C["comp"], "complementary"))):
    add(f'<rect x="{lx}" y="{yy - 9}" width="6" height="18" rx="3" fill="{color}"/>')
    t(lx + 16, yy + 4.5, name, 13.5)
lx = ox + LEG[1]
badges = ((":port", True, "published on the host"), ("internal", False, "no outside access"))
tx = lx + max(chip_w(b[0], b[1]) for b in badges) + 10
for yy, (lbl, pub, name) in zip(ROWS, badges):
    chip(lx + chip_w(lbl, pub), yy - 11, lbl, pub)
    t(tx, yy + 4.5, name, 13.5)
lx = ox + LEG[2]
for yy, (n, color, name) in zip(ROWS, (("1–6", C["tel"], "telemetry"), ("A–E", C["cmd"], "command"))):
    add(f'<rect x="{lx}" y="{yy - 10}" width="38" height="20" rx="10" fill="{color}"/>')
    t(lx + 19, yy + 4.5, n, 12, 700, "#ffffff", anchor="middle")
    t(lx + 48, yy + 4.5, name, 13.5, 600, color)

# ---------------------------------------------------------------- arrows
IOTA_B, IOTA_T = R1 + RH, R1
MOS_T, MOS_B = R2, R2 + RH
ESP_T = iy
# Application -> back-end; labels centered in the gap between the two bands, only the port
GY = (AY + AH + BY) / 2
arrow([(MID[0], APP_BOTTOM), (MID[0], R1 - 4)], C["gray"])
label(MID[0] + 10, GY + 4.5, ":4041")
arrow([(MID[1], APP_BOTTOM), (MID[1], R1 - 4)], C["cmd"])
badge(MID[1], GY, "A", C["cmd"])
label(MID[1] + 20, GY + 4.5, ":1026", C["cmd"])
arrow([(MID[2], APP_BOTTOM), (MID[2], R1 - 4)], C["tel"])
badge(MID[2], GY, "6", C["tel"])
label(MID[2] + 20, GY + 4.5, ":8666", C["tel"])
arrow([(MID[3], APP_BOTTOM), (MID[3], R1 - 4)], C["gray"], "mongo")
label(MID[3] + 10, GY + 4.5, ":27017")
# AI agents -> Orion (context, commands) and STH-Comet (history)
ai1, ai2 = X[1] + CW - 15, X[2] + 15
arrow([(ai1, APP_BOTTOM), (ai1, R1 - 4)], C["gray"])
label(ai1 + 10, GY + 4.5, ":1026")
arrow([(ai2, APP_BOTTOM), (ai2, R1 - 4)], C["gray"])
label(ai2 + 10, GY + 4.5, ":8666")

# IoT Agent <-> Orion
arrow([(X[0] + CW, R1 + 58), (X[1] - 4, R1 + 58)], C["tel"])
badge(X[0] + CW + 40, R1 + 58, "3", C["tel"])
arrow([(X[1], R1 + 102), (X[0] + CW + 4, R1 + 102)], C["cmd"])
badge(X[0] + CW + 40, R1 + 102, "B", C["cmd"])
# Orion -> STH-Comet (subscription)
arrow([(X[1] + CW, R1 + 70), (X[2] - 4, R1 + 70)], C["tel"])
badge(X[1] + CW + 40, R1 + 70, "4", C["tel"])
label(X[1] + CW + 40, R1 + 100, "notification", C["tel"], anchor="middle")
# STH-Comet -> history mongo
arrow([(X[2] + CW, R1 + 70), (X[3] - 4, R1 + 70)], C["tel"], "mongo")
badge(X[2] + CW + 40, R1 + 70, "5", C["tel"])
# Orion -> context mongo ; IoT Agent -> context mongo
arrow([(MID[1], IOTA_B), (MID[1], R2 - 4)], C["gray"], "mongo")
# right angles only: out of the IoT Agent's right side, down the gap between the columns, into MongoDB
gx = (X[0] + CW + X[1]) / 2
arrow([(X[0] + CW, IOTA_B - 18), (gx, IOTA_B - 18), (gx, R2 + RH / 2), (X[1] - 4, R2 + RH / 2)], C["gray"], "mongo")
# Mosquitto <-> IoT Agent (MQTT)
mx1, mx2 = X[0] + 80, X[0] + 150
arrow([(mx1, MOS_T), (mx1, IOTA_B + 4)], C["tel"], "mqtt")
badge(mx1, (MOS_T + IOTA_B) / 2, "2", C["tel"])
arrow([(mx2, IOTA_B), (mx2, MOS_T - 4)], C["cmd"], "mqtt")
badge(mx2, (MOS_T + IOTA_B) / 2, "C", C["cmd"])
# IoT device <-> Mosquitto (MQTT)
arrow([(mx1, ESP_T), (mx1, MOS_B + 4)], C["tel"], "mqtt")
badge(mx1, (ESP_T + MOS_B) / 2 - 2, "1", C["tel"])
arrow([(mx2, MOS_B), (mx2, ESP_T - 4)], C["cmd"], "mqtt")
badge(mx2, (ESP_T + MOS_B) / 2 - 2, "C", C["cmd"])
label(mx2 + 20, (ESP_T + MOS_B) / 2 + 3, "MQTT :1883")   # gray: carries both flows
# HTTP device -> IoT Agent :7896
hx = X[0] + 275
arrow([(hx, ESP_T), (hx, IOTA_B + 4)], C["tel"])
badge(hx, (ESP_T + MOS_B) / 2 - 2, "1", C["tel"])
label(hx + 18, (ESP_T + MOS_B) / 2 + 3, "HTTP :7896", C["tel"])

band_headers()

add("</g>")

add("</svg>")

with open(sys.argv[1], "w", encoding="utf-8") as f:
    f.write("\n".join(out) + "\n")

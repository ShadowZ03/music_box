"""Generates docs/wiring.svg."""

import os

W, H = 1500, 1150
RED, BLK, BLUE, GRN, YEL, PUR = "#d62828", "#222", "#1f6fd1", "#2a9d4b", "#e0a800", "#8e44ad"
TEAL = "#12a4a4"
AUD_L, AUD_R, AUD_G, SPK, CABLE = "#ffffff", "#e63946", "#555", "#f08c00", "#888"
out = []
a = out.append


def box(x, y, w, h, title, sub="", fill="#2b5d34", dashed=False):
    dash = ' stroke-dasharray="8 6"' if dashed else ""
    a(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="#111" stroke-width="2"{dash}/>'
    )
    a(f'<text x="{x + w / 2}" y="{y + 30}" class="t" text-anchor="middle">{title}</text>')
    if sub:
        a(f'<text x="{x + w / 2}" y="{y + 52}" class="s" text-anchor="middle">{sub}</text>')


def pin(x, y, label, side):
    a(f'<circle cx="{x}" cy="{y}" r="6" fill="#ffd166" stroke="#111" stroke-width="1.5"/>')
    if side == "L":  # label to the left of pin (pin on right edge)
        a(f'<text x="{x - 12}" y="{y + 5}" class="p" text-anchor="end">{label}</text>')
    elif side == "R":
        a(f'<text x="{x + 12}" y="{y + 5}" class="p">{label}</text>')
    elif side == "U":  # pin on bottom edge, label above
        a(f'<text x="{x}" y="{y - 12}" class="p" text-anchor="middle">{label}</text>')
    elif side == "D":  # pin on top edge, label below
        a(f'<text x="{x}" y="{y + 24}" class="p" text-anchor="middle">{label}</text>')


def wire(d, color, w=5):
    if color == AUD_L:
        a(
            f'<path d="{d}" fill="none" stroke="#000" stroke-width="{w + 2.5}" stroke-linejoin="round"/>'
        )
    a(
        f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'
    )


a(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica, Arial, sans-serif">'
)
a("""<style>
.t{font-size:22px;font-weight:bold;fill:#fff}
.s{font-size:15px;fill:#e8e8e8}
.p{font-size:16px;fill:#fff;font-weight:bold}
.n{font-size:15px;fill:#222}
.h{font-size:30px;font-weight:bold;fill:#222}
.w{font-size:14px;fill:#222;font-style:italic}
</style>""")
a(f'<rect width="{W}" height="{H}" fill="#f6f1e7"/>')
a('<text x="40" y="55" class="h">Music Box — Wiring Diagram</text>')
a(
    '<text x="40" y="82" class="n">Pin numbers are the Pi\'s physical header pins. Pin 1 has the square solder pad; odd pins are on the inner row, even pins on the board edge.</text>'
)

# ---- Raspberry Pi Zero 2 W
box(60, 120, 360, 560, "Raspberry Pi Zero 2 W", "40-pin header (pins used)")
pi_pins = [
    (210, "Pin 4 · 5V"),
    (250, "Pin 6 · GND"),
    (290, "Pin 12 · GPIO18"),
    (330, "Pin 35 · GPIO19"),
    (370, "Pin 40 · GPIO21"),
    (450, "Pin 2 · 5V"),
    (490, "Pin 9 · GND"),
    (530, "Pin 11 · GPIO17"),
    (570, "Pin 14 · GND"),
    (610, "Pin 13 · GPIO27"),
]
for y, lab in pi_pins:
    pin(420, y, lab, "L")
a(
    '<rect x="80" y="400" width="175" height="160" rx="10" fill="#3d3d3d" stroke="#ffd166" stroke-width="2" stroke-dasharray="8 6"/>'
)
for i, t in enumerate(
    [
        "PiSugar 3 Plus",
        "screwed underneath,",
        "spring pins = no wires",
        "USB-C: charge",
        "button: on / off",
        "(+ left knob)",
    ]
):
    bold = ' font-weight="bold"' if i == 0 else ""
    a(f'<text x="167" y="{424 + i * 22}" class="s" text-anchor="middle"{bold}>{t}</text>')
for x, lab in [(150, "mini-HDMI"), (270, "USB (data)"), (370, "PWR IN")]:
    a(f'<rect x="{x - 30}" y="672" width="60" height="16" rx="4" fill="#aaa" stroke="#111"/>')
    a(f'<text x="{x}" y="664" class="s" text-anchor="middle">{lab}</text>')
a('<text x="370" y="708" class="w" text-anchor="middle">(not used)</text>')

# ---- Screen
box(60, 770, 360, 190, '5" 800×480 Touch Screen', "HDMI picture + USB touch", fill="#264653")
for x in (150, 270):
    a(f'<rect x="{x - 30}" y="762" width="60" height="16" rx="4" fill="#aaa" stroke="#111"/>')
wire("M150,688 V762", CABLE, 12)
wire("M270,688 V762", CABLE, 12)
a('<text x="162" y="725" class="n" font-weight="bold">mini-HDMI→HDMI</text>')
a('<text x="282" y="748" class="n" font-weight="bold">micro-USB</text>')
a(
    '<text x="240" y="985" class="w" text-anchor="middle">The USB cable carries touch and powers the screen.</text>'
)

# ---- DAC
box(620, 140, 220, 330, "PCM5102A DAC", "purple I2S board", fill="#5a2d82")
for y, lab in [(210, "VIN"), (250, "GND"), (290, "BCK"), (330, "LCK"), (370, "DIN"), (410, "SCK")]:
    pin(620, y, lab, "R")
for y, lab in [(240, "LOUT"), (300, "AGND"), (360, "ROUT")]:
    pin(840, y, lab, "L")
for y, color in [(210, RED), (250, BLK), (290, BLUE), (330, GRN), (370, YEL)]:
    wire(f"M426,{y} H614", color)
wire("M614,410 H598 V428", BLK, 4)
a('<path d="M584,430 H612 M589,437 H607 M594,444 H602" stroke="#111" stroke-width="3"/>')
a('<text x="730" y="445" class="s" text-anchor="middle">SCK → GND (or bridge pads)</text>')
a('<rect x="620" y="490" width="220" height="70" rx="8" fill="#fff3cd" stroke="#e0a800"/>')
a(
    '<text x="730" y="512" class="n" text-anchor="middle" font-weight="bold">Back of DAC solder bridges:</text>'
)
a('<text x="730" y="532" class="n" text-anchor="middle">H1L=L  H2L=L  H3L=H  H4L=L</text>')
a('<text x="730" y="551" class="n" text-anchor="middle">(H3L / XSMT = H or no sound!)</text>')

# ---- Headphone jack
box(960, 190, 260, 230, "3.5 mm Jack", "5-pin, with switch", fill="#444")
for y, lab in [(240, "L (tip)"), (300, "GND (sleeve)"), (360, "R (ring)")]:
    pin(960, y, lab, "R")
for x, lab in [(1020, "L sw"), (1100, "GND"), (1180, "R sw")]:
    pin(x, 420, lab, "U")
wire("M846,240 H954", AUD_L)
wire("M846,300 H954", AUD_G)
wire("M846,360 H954", AUD_R)
a('<text x="900" y="230" class="n" text-anchor="middle">L</text>')
a('<text x="900" y="350" class="n" text-anchor="middle">R</text>')
a('<text x="1240" y="470" class="w">Headphones in →</text>')
a('<text x="1240" y="488" class="w">switch opens →</text>')
a('<text x="1240" y="506" class="w">speakers go quiet</text>')

# ---- Amp
a(
    '<rect x="960" y="580" width="260" height="280" rx="12" fill="#1d3557" stroke="#111" stroke-width="2"/>'
)
a('<text x="1090" y="660" class="t" text-anchor="middle">PAM8403 Amp</text>')
a('<text x="1090" y="682" class="s" text-anchor="middle">2 × 3 W</text>')
for x, lab in [(1020, "L in"), (1100, "⊥ in"), (1180, "R in")]:
    pin(x, 580, lab, "D")
for y, lab in [(720, "L+"), (760, "L−"), (800, "R+"), (840, "R−")]:
    pin(1220, y, lab, "L")
for x, lab in [(1020, "5V"), (1100, "GND")]:
    pin(x, 860, lab, "U")
wire("M1020,426 V574", AUD_L)
wire("M1100,426 V574", AUD_G)
wire("M1180,426 V574", AUD_R)

wire("M426,450 H560 V900 H1020 V866", RED)
wire("M426,490 H540 V940 H1100 V866", BLK)
wire("M900,900 V912", RED, 3)
wire("M900,928 V940", BLK, 3)
a('<path d="M885,912 H915 M885,928 H915" stroke="#111" stroke-width="4"/>')
a('<text x="920" y="912" class="n" font-weight="bold">+</text>')
a('<text x="820" y="968" class="n">470–1000 µF capacitor (+ to 5V), close to the amp</text>')


# ---- Knobs (EC11 encoders)
box(640, 600, 240, 170, "Right knob: volume", "EC11 encoder", fill="#6a4c93")
for y, lab in [(650, "A"), (690, "C (middle)"), (730, "B")]:
    pin(640, y, lab, "R")
a('<text x="760" y="758" class="s" text-anchor="middle">push switch: not connected</text>')


def hop_path(y, end_x, drop_x, to_y):
    # hops over the amp power wires running down at x = 540 and 560
    return f"M426,{y} H530 a10,10 0 0 1 20,0 a10,10 0 0 1 20,0 H{drop_x} V{to_y} H634"


wire(hop_path(530, 640, 604, 650), PUR)
wire(hop_path(570, 640, 592, 690), BLK)
wire(hop_path(610, 640, 580, 730), TEAL)

box(600, 785, 300, 100, "Left knob: power", fill="#6a4c93")
for i, t in enumerate(
    [
        "2 push-switch pins → the 2 contacts",
        "of the PiSugar power button",
        "push = on · hold = off · turn = nothing",
    ]
):
    a(f'<text x="750" y="{836 + i * 18}" class="s" text-anchor="middle">{t}</text>')


# ---- Speakers
def speaker(x, y, label):
    a(f'<rect x="{x}" y="{y}" width="22" height="40" fill="#333" stroke="#111"/>')
    a(
        f'<path d="M{x + 22},{y} L{x + 52},{y - 15} V{y + 55} L{x + 22},{y + 40} Z" fill="#555" stroke="#111"/>'
    )
    a(f'<text x="{x + 62}" y="{y + 26}" class="n" font-weight="bold">{label}</text>')


speaker(1320, 720, "Left 4Ω")
speaker(1320, 800, "Right 4Ω")
for y, c in [(720, SPK), (760, "#7a4a00"), (800, SPK), (840, "#7a4a00")]:
    wire(f"M1226,{y} H1320", c, 4)
a('<text x="1250" y="905" class="w">⚠ Never connect a speaker wire</text>')
a('<text x="1250" y="923" class="w">to GND or to the other speaker.</text>')

# ---- Legend
lx, ly = 40, 1065
items = [
    (RED, "5V"),
    (BLK, "Ground"),
    (BLUE, "BCK (bit clock)"),
    (GRN, "LCK (L/R clock)"),
    (YEL, "DIN (data)"),
    (AUD_L, "Left audio"),
    (AUD_R, "Right audio"),
    (AUD_G, "Audio ground"),
    (SPK, "Speaker"),
    (PUR, "Knob A"),
    (TEAL, "Knob B"),
]
a(f'<text x="{lx}" y="{ly - 10}" class="n" font-weight="bold">Wire colours (suggested)</text>')
for i, (c, lab) in enumerate(items):
    x = lx + (i % 5) * 150
    y = ly + 10 + (i // 5) * 28
    if c == AUD_L:
        a(f'<line x1="{x}" y1="{y}" x2="{x + 30}" y2="{y}" stroke="#000" stroke-width="7"/>')
    a(f'<line x1="{x}" y1="{y}" x2="{x + 30}" y2="{y}" stroke="{c}" stroke-width="5"/>')
    a(f'<text x="{x + 38}" y="{y + 5}" class="n">{lab}</text>')
a("</svg>")
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wiring.svg"), "w").write(
    "\n".join(out)
)

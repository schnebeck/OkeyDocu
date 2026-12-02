# OkeyDocu - tools/bm877-svg.py
# Draws the front panel of the Brymen BM877 as SVG: holster, display, keys, dial and jacks.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Run from the checkout: `python3 tools/bm877-svg.py`. Writes `front.svg` and `knob.svg` next
to the driver. Drawn after measures taken off a photo, in shapes and colours of its own: no
part of a maker's picture and no logo. Every part a guide points at carries an id: `lcd`,
`key-select`, `key-test`, `pos-4` for a detent, `jack-com` and so on. The display is left
blank; the program draws what it shows."""

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from okeydocu.devices.brymen.panel import (  # noqa: E402
    DIAL, HEIGHT, KNOB_RADIUS, OFF_DEGREES, STEP_DEGREES, WIDTH)

OUT = ROOT / "okeydocu/devices/brymen/panel"
WHITE, YELLOW, RED, FACE = "#eef0f1", "#e8b923", "#e2473b", "#33373b"
SANS = "font-family=\"DejaVu Sans, Arial, sans-serif\""


def text(x, y, words, size=12, color=WHITE, anchor="middle", weight="bold", element=""):
    ident = f' id="{element}"' if element else ""
    return (f'<text{ident} x="{x:.1f}" y="{y + size * 0.36:.1f}" {SANS} font-size="{size}"'
            f' fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{words}</text>')


def defs() -> str:
    return """<defs>
<linearGradient id="holster" x1="0" y1="0" x2="1" y2="0">
 <stop offset="0" stop-color="#9e1c14"/><stop offset="0.08" stop-color="#d8342a"/>
 <stop offset="0.5" stop-color="#e2443a"/><stop offset="0.92" stop-color="#d8342a"/>
 <stop offset="1" stop-color="#9e1c14"/></linearGradient>
<linearGradient id="face" x1="0" y1="0" x2="0" y2="1">
 <stop offset="0" stop-color="#3b3f44"/><stop offset="1" stop-color="#2b2e32"/></linearGradient>
<linearGradient id="glass" x1="0" y1="0" x2="0.3" y2="1">
 <stop offset="0" stop-color="#d6ddd3"/><stop offset="1" stop-color="#b8c2b5"/></linearGradient>
<linearGradient id="key" x1="0" y1="0" x2="0" y2="1">
 <stop offset="0" stop-color="#d9d4c8"/><stop offset="1" stop-color="#b3ad9f"/></linearGradient>
<linearGradient id="test" x1="0" y1="0" x2="0" y2="1">
 <stop offset="0" stop-color="#4f86d6"/><stop offset="1" stop-color="#2a58a6"/></linearGradient>
<radialGradient id="socket" cx="0.5" cy="0.45" r="0.6">
 <stop offset="0" stop-color="#0c0d0e"/><stop offset="1" stop-color="#2a2c2f"/></radialGradient>
</defs>"""


def body() -> list[str]:
    return [
        f'<rect x="4" y="4" width="{WIDTH - 8}" height="{HEIGHT - 8}" rx="70"'
        ' fill="url(#holster)" stroke="#7a140e" stroke-width="3"/>',
        f'<rect x="20" y="24" width="{WIDTH - 40}" height="{HEIGHT - 48}" rx="58"'
        ' fill="none" stroke="#f06a5f" stroke-opacity="0.35" stroke-width="3"/>',
        '<path d="M58,70 Q58,52 80,50 H482 Q504,52 504,70 V1035 Q504,1058 480,1060'
        ' H82 Q58,1058 58,1035 Z" fill="url(#face)" stroke="#1d1f22" stroke-width="3"/>',
    ]


def lcd() -> list[str]:
    return [
        '<rect x="80" y="78" width="402" height="290" rx="16" fill="#1d2023"'
        ' stroke="#4a4f55" stroke-width="2"/>',
        '<rect id="lcd" x="98" y="94" width="366" height="258" rx="6" fill="url(#glass)"'
        ' stroke="#8b9488" stroke-width="1.5"/>',
    ]


def key(element, x, y, words, width=82, height=30, color="#2a2c2f", fill="url(#key)"):
    return [f'<rect id="{element}" x="{x - width / 2:.1f}" y="{y - height / 2:.1f}"'
            f' width="{width}" height="{height}" rx="{height / 2:.1f}" fill="{fill}"'
            ' stroke="#15171a" stroke-width="2"/>',
            text(x, y - 1, words, 12.5, color)]


def keys() -> list[str]:
    parts = ['<rect id="keys" x="80" y="394" width="402" height="132" rx="10" fill="#26292d"'
             ' stroke="#4a4f55" stroke-width="1.5"/>']
    row1, row2 = 437, 497
    parts += key("key-select", 133, row1, "SELECT", color="#7a5c00")
    parts += key("key-range", 228, row1, "RANGE")
    parts += key("key-compare", 325, row1, "COMPARE", width=92, color="#8a1d14")
    parts += key("key-hold", 424, row1, "HOLD", color="#2a2c2f")
    parts += [text(115, row1 - 26, "\u223f", 13, YELLOW),
              text(143, row1 - 26, "\u2600", 12, YELLOW),
              text(325, row1 - 26, "ZERO", 11, RED), text(424, row1 - 26, "LOCK", 11, WHITE)]
    parts += key("key-pidar", 133, row2, "PI/DAR", color="#7a5c00")
    parts += key("key-rec", 424, row2, "REC")
    parts += [f'<rect id="key-test" x="214" y="{row2 - 19}" width="126" height="38" rx="7"'
              ' fill="url(#test)" stroke="#15171a" stroke-width="2"/>',
              text(248, row2, "INSULATION", 8.5, WHITE),
              '<rect x="286" y="{0}" width="46" height="18" rx="3" fill="#eef0f1"/>'
              .format(row2 - 9), text(309, row2 - 0.5, "TEST", 11, "#2a58a6")]
    return parts


def earth_icon(x: float, y: float, size: float = 1.0) -> str:
    """The symbol of the earth continuity test: a ground sign, arrows pointing at it."""
    def scaled(dx, dy):
        return f"{x + dx * size:.1f},{y + dy * size:.1f}"
    ground = (f'M{scaled(-6, -4)} L{scaled(6, -4)} M{scaled(-4, -1)} L{scaled(4, -1)}'
              f' M{scaled(-2, 2)} L{scaled(2, 2)} M{scaled(0, -4)} L{scaled(0, -9)}')
    arrows = (f'M{scaled(-18, -2)} L{scaled(-9, -2)} M{scaled(-12, -5)} L{scaled(-9, -2)}'
              f' L{scaled(-12, 1)} M{scaled(18, -2)} L{scaled(9, -2)} M{scaled(12, -5)}'
              f' L{scaled(9, -2)} L{scaled(12, 1)}')
    return (f'<path d="{ground} {arrows}" stroke="{RED}" stroke-width="{1.8 * size:.1f}"'
            ' fill="none" stroke-linecap="round"/>')


def polar(radius: float, degrees: float) -> tuple[float, float]:
    angle = math.radians(degrees)
    return DIAL[0] + radius * math.sin(angle), DIAL[1] - radius * math.cos(angle)


# Detents from OFF on: their text, its colour, its size, and the radius it stands at.
LABELS = [("OFF", WHITE, 17), ("Hz V\u223c", WHITE, 14), ("V \u2393", WHITE, 16),
          ("\u03a9 \u00b7)))", YELLOW, 15),
          ("200mA", RED, 12), ("50V", WHITE, 12), ("100V", WHITE, 12), ("250V", WHITE, 12),
          ("500V", WHITE, 12), ("1kV", WHITE, 12)]


def dial() -> list[str]:
    parts = []
    for value, (words, color, size) in enumerate(LABELS):
        degrees = OFF_DEGREES + value * STEP_DEGREES
        tick = [polar(KNOB_RADIUS + 5, degrees), polar(KNOB_RADIUS + 13, degrees)]
        parts.append(f'<path d="M{tick[0][0]:.1f},{tick[0][1]:.1f} L{tick[1][0]:.1f},'
                     f'{tick[1][1]:.1f}" stroke="{WHITE}" stroke-width="2.5"/>')
        x, y = polar(KNOB_RADIUS + (44 if value < 5 else 28), degrees)
        if value == 1:  # the VFD box stands below the voltage
            parts.append(f'<rect x="{x - 21:.1f}" y="{y + 9:.1f}" width="42" height="17" rx="3"'
                         f' fill="{YELLOW}"/>' + text(x, y + 17, "VFD", 12, "#2a2c2f"))
        parts.append(text(x, y, words, size, color, element=f"pos-{value}"))
        if value == 3:  # resistance shares its detent with the diode test
            parts.append(text(x + 6, y - 17, "\u2192|", 13, YELLOW))
        if value == 4:  # the earth continuity test carries its symbol above its current
            parts.append(earth_icon(x, y - 14, 0.9))
    radius = KNOB_RADIUS + 46
    start, end = polar(radius, OFF_DEGREES + 5 * STEP_DEGREES - 7), \
        polar(radius, OFF_DEGREES + 9 * STEP_DEGREES + 7)
    parts.append(f'<path d="M{start[0]:.1f},{start[1] + 14:.1f} V{start[1]:.1f}'
                 f' A{radius},{radius} 0 0 1 {end[0]:.1f},{end[1]:.1f} V{end[1] + 14:.1f}"'
                 f' fill="none" stroke="{YELLOW}" stroke-width="2"/>')
    top = polar(radius, OFF_DEGREES + 7 * STEP_DEGREES)
    parts.append(f'<rect x="{top[0] - 50:.1f}" y="{top[1] - 9:.1f}" width="100" height="18"'
                 f' fill="#383c41"/>' + text(top[0], top[1], "INSULATION", 12, WHITE))
    return parts


JACK_X, JACK_Y = (120, 220, 320, 420), 917


def jacks() -> list[str]:
    ids = ("jack-earth", "jack-ins", "jack-com", "jack-v")
    parts = []
    for element, x in zip(ids, JACK_X):
        parts += [f'<g id="{element}"><circle cx="{x}" cy="{JACK_Y}" r="31" fill="#161719"'
                  ' stroke="#0a0b0c" stroke-width="2"/>',
                  f'<circle cx="{x}" cy="{JACK_Y}" r="25" fill="#232528"/>',
                  f'<circle cx="{x}" cy="{JACK_Y}" r="17" fill="#a3271e"/>',
                  f'<circle cx="{x}" cy="{JACK_Y}" r="13.5" fill="url(#socket)"/>',
                  f'<circle cx="{x}" cy="{JACK_Y}" r="5" fill="#050505"/></g>']
    for x, element in ((JACK_X[0], "contacts-earth"), (JACK_X[3], "contacts-v")):
        # the contacts of the remote probe's TEST button, above the jack it plugs into
        parts.append(f'<g id="{element}"><rect x="{x - 26}" y="{JACK_Y - 64}" width="52"'
                     ' height="24" rx="6" fill="#151618" stroke="#4a4f55" stroke-width="1.5"/>')
        parts += [f'<circle cx="{x + dx}" cy="{JACK_Y - 52}" r="5" fill="#050505"/>'
                  for dx in (-11, 11)]
        parts.append('</g>')
    parts += [earth_icon(JACK_X[0], JACK_Y - 96),
              text(JACK_X[0], JACK_Y - 82, "200mA", 11.5, RED),
              text(JACK_X[1] - 12, JACK_Y - 64, "\u2296 INS.", 13, WHITE),
              f'<rect x="{JACK_X[1] - 26}" y="{JACK_Y - 101}" width="40" height="17" rx="2"'
              f' fill="none" stroke="{WHITE}" stroke-width="1.2"/>',
              text(JACK_X[1] - 6, JACK_Y - 92, "JACK", 9.5, WHITE),
              text(JACK_X[2], JACK_Y - 64, "COM", 16, WHITE),
              text(JACK_X[2], JACK_Y - 86, "\u22a5", 16, WHITE),
              text(JACK_X[3], JACK_Y - 96, "\u2295 INS.", 12, WHITE),
              text(JACK_X[3], JACK_Y - 80, "\u03a9 V \u2192|", 12, WHITE)]
    for x in (JACK_X[1] + 34, JACK_X[2] + 38, JACK_X[3] - 40):
        parts.append(text(x, JACK_Y - 64, "\u26a0", 13, WHITE, weight="normal"))
    foot = JACK_Y + 44
    parts += [text(JACK_X[0], foot, "(0.25A)", 10.5, WHITE),
              text(JACK_X[0], foot + 13, "HBC FUSED", 10.5, WHITE),
              text(JACK_X[1], foot, "(0.4A)", 10.5, WHITE),
              text(JACK_X[1], foot + 13, "HBC FUSED", 10.5, WHITE),
              text(JACK_X[3] - 30, foot - 4, "MAX", 10, WHITE),
              text(JACK_X[3] - 30, foot + 8, "1000V CAT III", 10, WHITE),
              text(JACK_X[3] - 30, foot + 20, "600V CAT IV", 10, WHITE),
              f'<path d="M{JACK_X[0] - 44},{foot + 24} H{JACK_X[0] + 44} M{JACK_X[1] - 44},'
              f'{foot + 24} H{JACK_X[1] + 44}" stroke="{WHITE}" stroke-width="1.2"/>',
              f'<path d="M{JACK_X[1]},{foot + 34} H{JACK_X[3]} M{JACK_X[1]},{foot + 28}'
              f' V{foot + 34} M{JACK_X[3]},{foot + 28} V{foot + 34}" stroke="{WHITE}"'
              ' stroke-width="1.2" fill="none"/>',
              f'<rect x="{(JACK_X[1] + JACK_X[3]) / 2 - 62}" y="{foot + 27}" width="124"'
              f' height="15" fill="#2e3135"/>',
              text((JACK_X[1] + JACK_X[3]) / 2, foot + 34, "\u2296 INSULATION \u2295", 10.5,
                   WHITE)]
    return parts


def plate() -> list[str]:
    return ['<rect x="96" y="1018" width="370" height="30" rx="4" fill="#202326"/>',
            text(170, 1033, "BM877", 17, WHITE),
            text(330, 1033, "True RMS Insulation DMM", 12, WHITE, weight="normal")]


def front() -> str:
    parts = [defs(), *body(), *lcd(), *keys(), *dial(), *jacks(), *plate()]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}">\n'
            '<!-- SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck'
            ' <thorsten.schnebeck@gmx.net> -->\n'
            '<!-- SPDX-License-Identifier: GPL-3.0-or-later -->\n'
            '<!-- Written by tools/bm877-svg.py. -->\n' + "\n".join(parts) + "\n</svg>\n")


def knob() -> str:
    """Black, with a grip bar across; the bar's upper end is the pointer."""
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-100 -100 200 200">\n'
            '<!-- SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck'
            ' <thorsten.schnebeck@gmx.net> -->\n'
            '<!-- SPDX-License-Identifier: GPL-3.0-or-later -->\n'
            '<!-- Written by tools/bm877-svg.py; it points up and turns about 0,0. -->\n'
            '<defs><radialGradient id="k" cx="0.4" cy="0.35" r="0.7">'
            '<stop offset="0" stop-color="#3a3d41"/><stop offset="1" stop-color="#111214"/>'
            '</radialGradient></defs>\n'
            '<circle r="96" fill="url(#k)" stroke="#060607" stroke-width="3"/>\n'
            '<circle r="80" fill="none" stroke="#2c2f33" stroke-width="2"/>\n'
            '<path d="M-17,-94 Q0,-100 17,-94 L22,88 Q0,96 -22,88 Z" fill="#1b1d20"'
            ' stroke="#4c5056" stroke-width="2.5"/>\n'
            '<path d="M-6,-88 L6,-88 L4,-52 L-4,-52 Z" fill="#d9dcde"/>\n'
            '</svg>\n')


OUT.mkdir(parents=True, exist_ok=True)
(OUT / "front.svg").write_text(front(), encoding="utf-8")
(OUT / "knob.svg").write_text(knob(), encoding="utf-8")
print("written", OUT / "front.svg", OUT / "knob.svg")

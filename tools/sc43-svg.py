# OkeyDocu - tools/sc43-svg.py
# Draws the sound calibrator PCE-SC 43 seen from the front as SVG: opening, level lights, keys.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Run from the checkout: `python3 tools/sc43-svg.py`. Writes `calibrator.svg` next to the
meter's drawing. The case is 130 by 60 mm (maker's data sheet), drawn at 4 units to the
millimetre; the opening takes a 1/2 inch microphone. Shapes and colours are the program's own,
after the maker's photo, without its logo. Every part a guide points at carries an id:
`opening`, `led-94`, `led-104`, `led-114`, `led-battery`, `key-level`, `key-power`."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from okeydocu.devices.pce.panel import CALIBRATOR_HEIGHT, CALIBRATOR_WIDTH, OPENING  # noqa: E402

OUT = ROOT / "okeydocu/devices/pce/panel"
WHITE, GREEN, ORANGE, FACE = "#f2f4f6", "#3cc24a", "#f08a24", "#121417"
SANS = "font-family=\"DejaVu Sans, Arial, sans-serif\""
W, H = CALIBRATOR_WIDTH, CALIBRATOR_HEIGHT


def text(x, y, words, size=16, color=WHITE, anchor="middle", weight="normal"):
    return (f'<text x="{x:.1f}" y="{y + size * 0.36:.1f}" {SANS} font-size="{size}"'
            f' fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{words}</text>')


def defs() -> str:
    return """<defs>
<linearGradient id="shell" x1="0" y1="0" x2="0" y2="1">
 <stop offset="0" stop-color="#a7abae"/><stop offset="0.5" stop-color="#93979b"/>
 <stop offset="1" stop-color="#7b7f83"/></linearGradient>
<radialGradient id="ring" cx="0.45" cy="0.4" r="0.65">
 <stop offset="0" stop-color="#b4b8bb"/><stop offset="1" stop-color="#868a8e"/></radialGradient>
<radialGradient id="bore" cx="0.5" cy="0.45" r="0.6">
 <stop offset="0" stop-color="#020203"/><stop offset="1" stop-color="#1f2124"/></radialGradient>
</defs>"""


def case() -> list[str]:
    return [f'<rect x="3" y="3" width="{W - 6}" height="{H - 6}" rx="38" fill="url(#shell)"'
            ' stroke="#5d6165" stroke-width="3"/>',
            f'<path d="M41,4 H{W - 41} Q{W - 8},4 {W - 5},22 H5 Q8,4 41,4 Z" fill="{ORANGE}"/>',
            f'<line x1="8" y1="22" x2="{W - 8}" y2="22" stroke="#b9661a" stroke-width="2"/>']


def opening() -> list[str]:
    cx, cy, radius = OPENING
    return ['<g id="opening">',
            f'<circle cx="{cx}" cy="{cy}" r="{radius + 40}" fill="url(#ring)"'
            ' stroke="#6c7074" stroke-width="2"/>',
            f'<circle cx="{cx}" cy="{cy}" r="{radius + 20}" fill="#2b2d30"'
            ' stroke="#17181a" stroke-width="2"/>',
            f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="url(#bore)"/>',
            '</g>']


def panel() -> list[str]:
    left, top, right, bottom = 262, 46, 498, 212
    parts = [f'<path d="M{left + 40},{top} H{right - 14} Q{right},{top} {right},{top + 14}'
             f' V{bottom - 14} Q{right},{bottom} {right - 14},{bottom} H{left + 40}'
             f' Q{left - 6},{bottom} {left - 6},{(top + bottom) / 2}'
             f' Q{left - 6},{top} {left + 40},{top} Z" fill="{FACE}"/>',
             text(390, 74, "SOUND CALIBRATOR", 15),
             text(390, 93, "PCE-SC 43", 15)]
    for number, level in enumerate((94, 104, 114)):
        y = 122 + number * 26
        lit = level == 94
        parts.append(f'<rect id="led-{level}" x="285" y="{y - 5}" width="16" height="10"'
                     f' rx="2" fill="{GREEN if lit else WHITE}"/>')
        parts.append(text(309, y, str(level), 16, anchor="start"))
    parts.append(text(296, 196, "dB", 14, weight="bold"))
    parts += [f'<rect id="key-level" x="370" y="146" width="44" height="44" rx="6"'
              f' fill="{WHITE}" stroke="#c9ccd0" stroke-width="2"/>',
              # Two arrows meeting in the middle: the level steps on.
              '<path d="M380,156 L389,165 M389,165 V158 M389,165 H382'
              ' M404,180 L395,171 M395,171 V178 M395,171 H402" stroke="#17181a"'
              ' stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
              f'<rect id="key-power" x="436" y="146" width="44" height="44" rx="6"'
              f' fill="{FACE}" stroke="{WHITE}" stroke-width="2.5"/>',
              f'<path d="M451,162 A11,11 0 1 0 465,162" fill="none" stroke="{WHITE}"'
              ' stroke-width="3" stroke-linecap="round"/>',
              f'<line x1="458" y1="155" x2="458" y2="168" stroke="{WHITE}" stroke-width="3"'
              ' stroke-linecap="round"/>',
              f'<rect id="led-battery" x="450" y="124" width="16" height="9" rx="2"'
              f' fill="{GREEN}"/>',
              f'<rect x="451" y="113" width="14" height="7" rx="1" fill="none"'
              f' stroke="{WHITE}" stroke-width="1.5"/>']
    return parts


def calibrator() -> str:
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"'
             f' width="{W}" height="{H}">', defs()]
    parts += case() + opening() + panel()
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "calibrator.svg").write_text(calibrator(), encoding="utf-8")
    print("written", OUT / "calibrator.svg")

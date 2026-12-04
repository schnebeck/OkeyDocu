# OkeyDocu - tools/sc43-svg.py
# Draws the sound calibrator PCE-SC 43 seen from the front as SVG: opening, level lights, keys.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Run from the checkout: `python3 tools/sc43-svg.py`. Writes `calibrator.svg` next to the
meter's drawing. The case is 130 by 60 mm (maker's data sheet), drawn at 4 units to the
millimetre; the opening takes a 1/2 inch microphone. Ring, field, lights and keys are placed
after a photo of the calibrator beside a folding rule. Shapes and colours are the program's
own, without the maker's logo. Every part a guide points at carries an id:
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
            # The band round its back shows only at the long edges in a view from the front.
            f'<path d="M41,4 H{W - 41} Q{W - 12},4 {W - 7},12 H7 Q12,4 41,4 Z" fill="{ORANGE}"/>',
            f'<path d="M41,{H - 4} H{W - 41} Q{W - 12},{H - 4} {W - 7},{H - 12} H7'
            f' Q12,{H - 4} 41,{H - 4} Z" fill="{ORANGE}"/>']


def opening() -> list[str]:
    """The grey ring, 49 mm across, nearly the height of the case; in it a black ring of
    27.5 mm round the bore of 12 mm."""
    cx, cy, radius = OPENING
    return ['<g id="opening">',
            f'<circle cx="{cx}" cy="{cy}" r="98" fill="url(#ring)" stroke="#6c7074"'
            ' stroke-width="2"/>',
            f'<circle cx="{cx}" cy="{cy}" r="80" fill="none" stroke="#a3a7aa"'
            ' stroke-width="2"/>',
            f'<circle cx="{cx}" cy="{cy}" r="55" fill="#2b2d30" stroke="#17181a"'
            ' stroke-width="2"/>',
            f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="url(#bore)"/>',
            '</g>']


def panel() -> list[str]:
    """The black field beside the ring, its edge towards the ring curved round it; lights,
    words and keys where the photo has them."""
    left, top, right, bottom = 220, 32, 488, 222
    parts = [f'<path d="M{left},{top} H{right - 18} Q{right},{top} {right},{top + 18}'
             f' V{bottom - 18} Q{right},{bottom} {right - 18},{bottom} H{left}'
             f' Q{left + 16},{(top + bottom) / 2} {left},{top} Z" fill="{FACE}"/>',
             text(371, 82, "SOUND CALIBRATOR", 14),
             text(371, 99, "PCE-SC 43", 14)]
    for number, level in enumerate((94, 104, 114)):
        y = 125 + number * 25
        lit = level == 94
        parts.append(f'<rect id="led-{level}" x="286" y="{y - 6}" width="14" height="12"'
                     f' rx="2" fill="{GREEN if lit else "#3a3d41"}"/>')
        parts.append(text(310, y, str(level), 15, anchor="start"))
    parts.append(text(293, 200, "dB", 13, weight="bold"))
    parts += [f'<rect id="key-level" x="356" y="158" width="40" height="40" rx="7"'
              f' fill="{WHITE}" stroke="#c9ccd0" stroke-width="2"/>',
              # Two arrows meeting in the middle: the level steps on.
              '<path d="M366,168 L374,176 M374,176 V170 M374,176 H368'
              ' M386,188 L378,180 M378,180 V186 M378,180 H384" stroke="#17181a"'
              ' stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
              f'<rect id="key-power" x="421" y="157" width="42" height="42" rx="7"'
              f' fill="{FACE}" stroke="{WHITE}" stroke-width="2.5"/>',
              f'<path d="M435,172 A10,10 0 1 0 449,172" fill="none" stroke="{WHITE}"'
              ' stroke-width="2.8" stroke-linecap="round"/>',
              f'<line x1="442" y1="165" x2="442" y2="177" stroke="{WHITE}" stroke-width="2.8"'
              ' stroke-linecap="round"/>',
              f'<rect id="led-battery" x="446" y="137" width="13" height="10" rx="2"'
              f' fill="{GREEN}"/>',
              f'<rect x="447" y="124" width="11" height="7" rx="1" fill="none"'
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

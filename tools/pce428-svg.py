# OkeyDocu - tools/pce428-svg.py
# Draws the front of the sound level meter PCE-428 as SVG: microphone, case, display and keys.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Run from the checkout: `python3 tools/pce428-svg.py`. Writes `front.svg` next to the
driver. Drawn after measures taken off the maker's front view, the case outline row by row and
the keys by their edges, in shapes and colours of its own: no part of a maker's picture and no
logo; keys, lights and the microphone after photos of the meter itself. One unit is one pixel of the front panel as the manual shows it, 411 by 1049. Every part
a guide points at carries an id: `lcd`, `key-menu`, `key-start`, `microphone` and so on. The
display is left blank; the program draws what it shows."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from okeydocu.devices.pce.panel import HEIGHT, KEYS, LCD, OFFSET, WIDTH  # noqa: E402

OUT = ROOT / "okeydocu/devices/pce/panel"
WHITE, ORANGE, FACE = "#f2f4f6", "#f39c12", "#0d0f12"
KEY, KEY_EDGE, INK = "#eceff1", "#9aa0a6", "#15171a"
SANS = "font-family=\"DejaVu Sans, Arial, sans-serif\""
DX, DY = OFFSET
CENTRE = 205.5 + DX
CASE_TOP = -233  # where the microphone's nut sits on the case, in panel units

# The case, half its width by height, measured off the front view (panel units).
CASE = ((-233, 66), (-185, 81), (-148, 92), (-112, 109), (-75, 125), (-39, 142), (0, 166),
        (37, 175), (73, 190), (110, 204), (147, 216), (184, 225), (220, 233), (257, 241),
        (294, 248), (330, 254), (367, 258), (404, 261), (440, 264), (550, 264), (660, 264),
        (697, 261), (770, 261), (845, 247), (920, 250), (1000, 237), (1036, 234),
        (1073, 228), (1110, 205))
# The black face, half its width by height; its top dips between two shoulders.
FACE_SIDES = ((40, 105), (80, 122), (120, 138), (160, 151), (200, 163), (240, 173),
              (280, 181), (320, 188), (360, 193), (400, 197), (440, 200), (480, 203),
              (560, 205), (640, 203), (720, 199), (800, 194), (880, 188), (960, 181),
              (1000, 178))
BUMPER = (690, 1050)  # the grey grip at the lower sides, top and foot


def text(x, y, words, size=20, color=WHITE, weight="bold", element=""):
    ident = f' id="{element}"' if element else ""
    return (f'<text{ident} x="{x + DX:.1f}" y="{y + DY + size * 0.36:.1f}" {SANS}'
            f' font-size="{size}" fill="{color}" text-anchor="middle"'
            f' font-weight="{weight}">{words}</text>')


def outline(halves, close_bottom: str) -> str:
    right = " ".join(f"L{CENTRE + w:.1f},{y + DY:.1f}" for y, w in halves)
    left = " ".join(f"L{CENTRE - w:.1f},{y + DY:.1f}" for y, w in reversed(halves))
    first_y, first_w = halves[0]
    return f"M{CENTRE - first_w:.1f},{first_y + DY:.1f} {right} {close_bottom} {left} Z"


def half_width(y: float) -> float:
    """The case's half width at a height, between the points measured."""
    for (y0, w0), (y1, w1) in zip(CASE, CASE[1:]):
        if y0 <= y <= y1:
            return w0 + (w1 - w0) * (y - y0) / (y1 - y0)
    return CASE[-1][1]


def defs() -> str:
    return """<defs>
<linearGradient id="case" x1="0" y1="0" x2="1" y2="0">
 <stop offset="0" stop-color="#16346e"/><stop offset="0.12" stop-color="#2553a6"/>
 <stop offset="0.5" stop-color="#2d62bd"/><stop offset="0.88" stop-color="#2553a6"/>
 <stop offset="1" stop-color="#16346e"/></linearGradient>
<linearGradient id="grip" x1="0" y1="0" x2="1" y2="0">
 <stop offset="0" stop-color="#6f757c"/><stop offset="0.5" stop-color="#b9bec4"/>
 <stop offset="1" stop-color="#7c8289"/></linearGradient>
<linearGradient id="metal" x1="0" y1="0" x2="1" y2="0">
 <stop offset="0" stop-color="#7d838a"/><stop offset="0.35" stop-color="#e3e6e9"/>
 <stop offset="0.6" stop-color="#c3c8cd"/><stop offset="1" stop-color="#6c7279"/></linearGradient>
<linearGradient id="glass" x1="0" y1="0" x2="0.3" y2="1">
 <stop offset="0" stop-color="#c9d0bd"/><stop offset="1" stop-color="#aeb79f"/></linearGradient>
<radialGradient id="grille" cx="0.5" cy="0.4" r="0.6">
 <stop offset="0" stop-color="#9aa0a6"/><stop offset="1" stop-color="#4c5157"/></radialGradient>
</defs>"""


def microphone() -> list[str]:
    """From the case up, as on the photo: a black ring, the knurled nut, a neck, the sleeve of
    the preamplifier and the rod to the capsule, 0.26 of the case's length all told."""
    parts = ['<g id="microphone">']
    top = CASE_TOP
    for name, height, half, fill in (("ring", 14, 46, "#1b1d20"), ("nut", 54, 49, "url(#metal)"),
                                      ("neck", 32, 39, "url(#metal)"),
                                      ("sleeve", 57, 45, "url(#metal)"),
                                      ("rod", 197, 38.5, "url(#metal)")):
        top -= height
        ident = ' id="preamp"' if name == "sleeve" else ""
        parts.append(f'<rect{ident} x="{CENTRE - half:.1f}" y="{top + DY:.1f}"'
                     f' width="{2 * half:.1f}" height="{height}" rx="3" fill="{fill}"'
                     ' stroke="#5b6066" stroke-width="2"/>')
        if name == "nut":  # the knurl
            parts += [f'<line x1="{CENTRE + offset:.1f}" y1="{top + 6 + DY:.1f}"'
                      f' x2="{CENTRE + offset:.1f}" y2="{top + height - 6 + DY:.1f}"'
                      ' stroke="#7d838a" stroke-width="2"/>' for offset in range(-40, 44, 8)]
    parts.append(f'<rect x="{CENTRE - 38.5:.1f}" y="{top + DY:.1f}" width="77" height="14"'
                 ' rx="6" fill="url(#grille)" stroke="#3d4146" stroke-width="2"/>')
    parts.append('</g>')
    return parts


def case() -> list[str]:
    bottom = (f"Q{CENTRE + 200:.1f},{1126 + DY:.1f} {CENTRE + 150:.1f},{1128 + DY:.1f}"
              f" L{CENTRE - 150:.1f},{1128 + DY:.1f} Q{CENTRE - 200:.1f},{1126 + DY:.1f}"
              f" {CENTRE - 205:.1f},{1110 + DY:.1f}")
    parts = [f'<rect x="{CENTRE - 150:.1f}" y="{1104 + DY:.1f}" width="300" height="40"'
             ' rx="10" fill="#1b1d20"/>',
             f'<path id="case" d="{outline(CASE, bottom)}" fill="url(#case)"'
             ' stroke="#0f2552" stroke-width="3"/>']
    top, foot = BUMPER
    for side in (-1, 1):
        # The outer edge follows the case, two units inside; the inner edge runs straight
        # down and bends out to the case at top and foot.
        heights = [top + (foot - top) * step / 12 for step in range(13)]
        edge = [CENTRE + side * (half_width(y) - 2) for y in heights]
        inner = CENTRE + side * 212
        down = " ".join(f"L{x:.1f},{y + DY:.1f}" for x, y in zip(edge, heights))
        parts.append(
            f'<path d="M{edge[0]:.1f},{top + DY:.1f} {down}'
            f' Q{inner:.1f},{foot + DY:.1f} {inner:.1f},{foot - 70 + DY:.1f}'
            f' L{inner:.1f},{top + 70 + DY:.1f} Q{inner:.1f},{top + DY:.1f}'
            f' {edge[0]:.1f},{top + DY:.1f} Z"'
            ' fill="url(#grip)" stroke="#565b61" stroke-width="2"/>')
    return parts


def face() -> list[str]:
    left_shoulder, right_shoulder = CENTRE - 96, CENTRE + 96
    top = (f"M{CENTRE - 105:.1f},{40 + DY:.1f} Q{left_shoulder:.1f},{4 + DY:.1f}"
           f" {CENTRE - 60:.1f},{10 + DY:.1f} Q{CENTRE:.1f},{30 + DY:.1f}"
           f" {CENTRE + 60:.1f},{10 + DY:.1f} Q{right_shoulder:.1f},{4 + DY:.1f}"
           f" {CENTRE + 105:.1f},{40 + DY:.1f}")
    right = " ".join(f"L{CENTRE + w:.1f},{y + DY:.1f}" for y, w in FACE_SIDES)
    left = " ".join(f"L{CENTRE - w:.1f},{y + DY:.1f}" for y, w in reversed(FACE_SIDES))
    foot = (f"Q{CENTRE + 160:.1f},{1046 + DY:.1f} {CENTRE + 100:.1f},{1048 + DY:.1f}"
            f" L{CENTRE - 100:.1f},{1048 + DY:.1f} Q{CENTRE - 160:.1f},{1046 + DY:.1f}"
            f" {CENTRE - 178:.1f},{1000 + DY:.1f}")
    return [f'<path id="face" d="{top} {right} {foot} {left} Z" fill="{FACE}"/>',
            f'<circle cx="{CENTRE:.1f}" cy="{72 + DY:.1f}" r="16" fill="#2ee86a"'
            ' fill-opacity="0.25"/>',
            f'<circle id="led" cx="{CENTRE:.1f}" cy="{72 + DY:.1f}" r="8" fill="#5df58f"/>']


def key(element: str, box, label: str = "", size: int = 15) -> list[str]:
    x0, y0, x1, y1 = box
    fill, edge = (ORANGE, "#c27606") if element == "key-power" else (KEY, KEY_EDGE)
    parts = [f'<rect id="{element}" x="{x0 + DX}" y="{y0 + DY}" width="{x1 - x0}"'
             f' height="{y1 - y0}" rx="12" fill="{fill}" stroke="{edge}"'
             ' stroke-width="2.5"/>']
    lines = label.split("|") if label else []
    for number, line in enumerate(lines):
        offset = (number - (len(lines) - 1) / 2) * (size + 3)
        parts.append(text((x0 + x1) / 2, (y0 + y1) / 2 + offset, line, size, INK))
    return parts


def arrow(box, direction: str) -> str:
    x0, y0, x1, y1 = box
    cx, cy, r = (x0 + x1) / 2 + DX, (y0 + y1) / 2 + DY, 15
    points = {"up": ((cx, cy - r), (cx + r, cy + r * 0.8), (cx - r, cy + r * 0.8)),
              "down": ((cx, cy + r), (cx + r, cy - r * 0.8), (cx - r, cy - r * 0.8)),
              "left": ((cx - r, cy), (cx + r * 0.8, cy - r), (cx + r * 0.8, cy + r)),
              "right": ((cx + r, cy), (cx - r * 0.8, cy - r), (cx - r * 0.8, cy + r))}
    path = " ".join(f"{x:.1f},{y:.1f}" for x, y in points[direction])
    return f'<polygon points="{path}" fill="{INK}"/>'


def symbols() -> list[str]:
    """Power, backlight, enter and start are drawn as symbols, the rest as words or arrows."""
    def centre(element, down=0.0):
        x0, y0, x1, y1 = KEYS[element]
        return (x0 + x1) / 2 + DX, (y0 + y1) / 2 + DY + down

    cx, cy = centre("key-power", 2)
    parts = [f'<path d="M{cx - 9:.1f},{cy - 9:.1f} A13,13 0 1 0 {cx + 9:.1f},{cy - 9:.1f}"'
             f' fill="none" stroke="{WHITE}" stroke-width="3.5" stroke-linecap="round"/>',
             f'<line x1="{cx:.1f}" y1="{cy - 17:.1f}" x2="{cx:.1f}" y2="{cy - 2:.1f}"'
             f' stroke="{WHITE}" stroke-width="3.5" stroke-linecap="round"/>']
    cx, cy = centre("key-light", 3)  # a light bulb with rays
    parts += [f'<path d="M{cx - 6:.1f},{cy + 4:.1f} Q{cx - 11:.1f},{cy - 4:.1f}'
              f' {cx:.1f},{cy - 11:.1f} Q{cx + 11:.1f},{cy - 4:.1f} {cx + 6:.1f},{cy + 4:.1f} Z"'
              f' fill="none" stroke="{INK}" stroke-width="2.2"/>',
              f'<line x1="{cx - 5:.1f}" y1="{cy + 8:.1f}" x2="{cx + 5:.1f}" y2="{cy + 8:.1f}"'
              f' stroke="{INK}" stroke-width="2.2"/>']
    for dx, dy in ((0, -1), (0.8, -0.6), (-0.8, -0.6), (1, 0), (-1, 0)):
        parts.append(f'<line x1="{cx + dx * 15:.1f}" y1="{cy - 4 + dy * 15:.1f}"'
                     f' x2="{cx + dx * 20:.1f}" y2="{cy - 4 + dy * 20:.1f}" stroke="{INK}"'
                     ' stroke-width="2" stroke-linecap="round"/>')
    cx, cy = centre("key-enter")
    parts.append(f'<path d="M{cx + 16:.1f},{cy - 8:.1f} V{cy:.1f} H{cx - 14:.1f}'
                 f' M{cx - 7:.1f},{cy - 6:.1f} L{cx - 15:.1f},{cy:.1f} L{cx - 7:.1f},{cy + 6:.1f}"'
                 f' fill="none" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
    cx, cy = centre("key-start")  # a bar and a triangle: start and stop
    parts += [f'<rect x="{cx - 13:.1f}" y="{cy - 11:.1f}" width="4" height="22" fill="{INK}"/>',
              f'<polygon points="{cx - 5:.1f},{cy - 11:.1f} {cx + 13:.1f},{cy:.1f}'
              f' {cx - 5:.1f},{cy + 11:.1f}" fill="none" stroke="{INK}" stroke-width="2.5"'
              ' stroke-linejoin="round"/>']
    return parts


def front() -> str:
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}"'
             f' width="{WIDTH}" height="{HEIGHT}">', defs()]
    parts += microphone() + case() + face()
    x0, y0, x1, y1 = LCD
    parts.append(f'<rect id="lcd" x="{x0 + DX}" y="{y0 + DY}" width="{x1 - x0}"'
                 f' height="{y1 - y0}" rx="4" fill="url(#glass)" stroke="#3a3f36"'
                 ' stroke-width="3"/>')
    parts += [text(205.5, 296, "SOUND LEVEL METER", 24, weight="normal"),
              text(205.5, 330, "PCE-428", 24, weight="normal"),
              text(101, 733, "CLASS II", 22, WHITE, "normal")]
    parts += key("key-power", KEYS["key-power"])
    parts += key("key-esc", KEYS["key-esc"], "ESC")
    parts += key("key-enter", KEYS["key-enter"])
    for element, direction in (("key-up", "up"), ("key-down", "down"), ("key-left", "left"),
                               ("key-right", "right")):
        parts += key(element, KEYS[element])
        parts.append(arrow(KEYS[element], direction))
    parts += key("key-light", KEYS["key-light"])
    parts += key("key-menu", KEYS["key-menu"], "MENU")
    parts += key("key-start", KEYS["key-start"])
    parts += symbols()
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "front.svg").write_text(front(), encoding="utf-8")
    print("written", OUT / "front.svg")

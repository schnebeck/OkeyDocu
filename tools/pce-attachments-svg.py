# OkeyDocu - tools/pce-attachments-svg.py
# Draws what is put on the PCE-428's microphone: the windscreen and the calibrator, end on.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Run from the checkout: `python3 tools/pce-attachments-svg.py`. Writes `windscreen.svg` and
`mounted.svg` next to the meter's drawing, each filling the box the driver puts it into. The
windscreen is a foam ball; the calibrator sits on the microphone with its opening down and is
seen end on, its band running round it near the top, the microphone vanishing into its foot."""

import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from okeydocu.devices.pce.panel import MOUNTED, WINDSCREEN  # noqa: E402

OUT = ROOT / "okeydocu/devices/pce/panel"


def windscreen() -> str:
    size = WINDSCREEN.box[2]
    middle, radius = size / 2, size / 2 - 3
    pores = random.Random(428)  # the same pores every time the drawing is made
    dots = []
    for _ in range(260):
        x, y = pores.uniform(8, size - 8), pores.uniform(8, size - 8)
        if (x - middle) ** 2 + (y - middle) ** 2 < (radius - 10) ** 2:
            dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{pores.uniform(1.5, 3.5):.1f}"'
                        ' fill="#2a2d31" fill-opacity="0.55"/>')
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size:.0f} {size:.0f}">',
        '<defs><radialGradient id="foam" cx="0.4" cy="0.35" r="0.7">'
        '<stop offset="0" stop-color="#6d7279"/><stop offset="0.7" stop-color="#454a50"/>'
        '<stop offset="1" stop-color="#2f3337"/></radialGradient></defs>',
        f'<circle id="windscreen" cx="{middle}" cy="{middle}" r="{radius}" fill="url(#foam)"'
        ' stroke="#25282c" stroke-width="3"/>',
        *dots, "</svg>"]) + "\n"


def mounted() -> str:
    width, height = MOUNTED.box[2], MOUNTED.box[3]
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.0f} {height:.0f}">',
        '<defs><linearGradient id="end" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#7b7f83"/><stop offset="0.45" stop-color="#a9adb0"/>'
        '<stop offset="1" stop-color="#83878b"/></linearGradient></defs>',
        f'<rect id="calibrator" x="3" y="3" width="{width - 6:.0f}" height="{height - 6:.0f}"'
        ' rx="34" fill="url(#end)" stroke="#5d6165" stroke-width="3"/>',
        f'<rect x="4" y="34" width="{width - 8:.0f}" height="26" fill="#f08a24"/>',
        f'<line x1="6" y1="60" x2="{width - 6:.0f}" y2="60" stroke="#b9661a" stroke-width="2"/>',
        # The ring round the opening stands out a little at the foot.
        f'<rect x="{width / 2 - 92:.0f}" y="{height - 20:.0f}" width="184" height="17" rx="6"'
        ' fill="#8f9397" stroke="#5d6165" stroke-width="2"/>',
        "</svg>"]) + "\n"


if __name__ == "__main__":
    (OUT / "windscreen.svg").write_text(windscreen(), encoding="utf-8")
    (OUT / "mounted.svg").write_text(mounted(), encoding="utf-8")
    print("written", OUT / "windscreen.svg", OUT / "mounted.svg")

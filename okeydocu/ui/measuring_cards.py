# OkeyDocu - okeydocu/ui/measuring_cards.py
# The measuring card of a function: what to look up about it on one page.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A card is written from what the program knows already: the basis of the function, the guides
of the instruments for it and what they read off. Nothing is kept twice, so a card follows its
guides. Rows without content are left out; the card stays short enough for one page."""

from __future__ import annotations

import re
from dataclasses import dataclass
from html import escape

from ..devices import available_drivers
from ..devices.guide import LOWER
from ..l10n import N_, tr
from ..vocabulary import function_label, function_markup
from ..vocabulary.basis import basis_of, bases

STANDARDS, PURPOSE, LIMIT = N_("Standards"), N_("Purpose"), N_("Limit")
PAIRS, BEFOREHAND, CAUTION = N_("Pairs"), N_("Beforehand"), N_("Caution")
NEXT, PROCEDURE = N_("Next"), N_("Procedure")
EVERY_PAIR = N_("every pair, measured by AUTO")


@dataclass(frozen=True)
class Card:
    function: str
    rows: tuple[tuple[str, str], ...]  # label and text, translated

    @property
    def title(self) -> str:
        return function_label(self.function)


def _guides(function: str) -> list[tuple[object, object]]:
    """Each instrument with a guide for the function, with that guide; simulators left out."""
    found = []
    for info in available_drivers():
        if info.guide is None or info.simulated or function not in info.guided:
            continue
        found.append((info, info.guide(function)))
    return found


def _unique(texts) -> list[str]:
    seen = []
    for text in texts:
        if text and text not in seen:
            seen.append(text)
    return seen


def first_sentence(text: str) -> str:
    """Up to the first full stop that ends a sentence: one followed by a capital, after a
    word longer than an abbreviation such as "z. B." or "e.g."."""
    for found in re.finditer(r"\.\s+(?=[A-Z\u00c4\u00d6\u00dc])", text):
        word = text[:found.start()].rsplit(" ", 1)[-1]
        if len(word.strip(".")) > 2:
            return text[:found.start() + 1]
    return text


def _limit(guides) -> str:
    for _info, guide in guides:
        for readout in guide.readout:
            if readout.limit and readout.proposed:
                sign = "\u2265" if readout.limit == LOWER else "\u2264"
                return f"{sign} {readout.proposed}"
    return ""


def card(function: str) -> Card:
    basis, guides = basis_of(function), _guides(function)
    paths = _unique(path for _info, guide in guides for path in guide.paths)
    every = any(guide.every_path for _info, guide in guides)
    rows = [
        (tr(STANDARDS), " \u00b7 ".join(basis.standards) if basis else ""),
        (tr(PURPOSE), first_sentence(tr(basis.why)) if basis and basis.why else ""),
        (tr(LIMIT), _limit(guides)),
        (tr(PAIRS), " \u00b7 ".join(paths) if paths else (tr(EVERY_PAIR) if every else "")),
    ]
    for info, guide in guides:
        rows.append((tr(info.label), tr("Rotary switch {position}",
                                        position=tr(guide.selector_label))
                     if guide.selector_label else
                     tr(guide.selector_note) if guide.selector_note else tr(guide.title)))
        if any(station.title for station in guide.flow):
            rows.append((tr(PROCEDURE), " \u2192 ".join(tr(station.heading())
                                                         for station in guide.flow)))
    cautions = _unique(tr(guide.caution) for _info, guide in guides)
    rows += [
        (tr(BEFOREHAND), " \u00b7 ".join(_unique(tr(heading) for _info, guide in guides
                                                 for heading, _text in guide.preparation))),
        (tr(CAUTION), cautions[0] if cautions else ""),  # the instruments' say the same
        (tr(NEXT), tr(basis.further) if basis and basis.further else ""),
    ]
    return Card(function, tuple((label, text) for label, text in rows if text))


def card_functions() -> list[str]:
    """Every function with a basis or a guide, in the order of their names."""
    keys = set(bases())
    for info in available_drivers():
        if not info.simulated:
            keys |= set(info.guided)
    return sorted(keys, key=lambda key: function_label(key).casefold())


def card_html(shown: Card, new_page: bool = False) -> str:
    """`new_page` starts the card on a page of its own when printed."""
    rows = "".join(f"<tr><td style='padding:3px 12px 3px 0; color:#5f666d' valign='top'>"
                   f"{escape(label)}</td><td style='padding:3px 0'>{escape(text)}</td></tr>"
                   for label, text in shown.rows)
    breaks = " page-break-before: always;" if new_page else ""
    return (f"<h2 style='margin:0 0 8px 0;{breaks}'>{function_markup(shown.function)}</h2>"
            f"<table cellspacing='0'>{rows}</table>")

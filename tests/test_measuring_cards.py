# OkeyDocu - tests/test_measuring_cards.py
# Measuring cards: written from basis, guides and instruments, listed, narrowed, printed.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from okeydocu.devices import register_driver
from okeydocu.devices.profitest_prime.info import DRIVER
from okeydocu.ui.measuring_cards import card, card_functions
from okeydocu.ui.measuring_cards_overlay import MeasuringCardsOverlay, write_cards


def test_a_card_is_written_from_basis_guides_and_instruments(qapp):
    register_driver(DRIVER)
    rows = dict(card("riso").rows)
    assert "IEC 61557-2" in rows["Normen"]
    assert rows["Leiterpaare"] == "L1-PE \u00b7 L2-PE \u00b7 L3-PE \u00b7 N-PE"
    assert rows["Grenzwert"].startswith("\u2265 1M")
    assert "500V" in rows["Brymen BM877"] and "RISO" in rows["PROFITEST PRIME"]
    assert all(text for _label, text in card("pi").rows)  # empty rows are left out


def test_every_guided_function_has_a_card_and_the_list_narrows(window, tmp_path):
    register_driver(DRIVER)
    assert {"riso", "pi", "dar", "rlo", "u"} <= set(card_functions())
    overlay = MeasuringCardsOverlay(window, "pi")
    assert "Polarisation" in overlay.shown.toPlainText()
    overlay.search.setText("isolations")
    shown = [overlay.functions.item(row).text() for row in range(overlay.functions.count())
             if not overlay.functions.item(row).isHidden()]
    assert shown and all("isolations" in text.casefold() for text in shown)
    overlay.reject()
    write_cards(tmp_path / "cards.pdf", ["riso", "pi"])
    assert (tmp_path / "cards.pdf").read_bytes().startswith(b"%PDF")

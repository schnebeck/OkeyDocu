# OkeyDocu - tests/test_photo_paging.py
# l10n: de
# The large photo view leads to the photo taken before and after it, and closes by its cross.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

import pytest
from PySide6.QtCore import Qt, QTimer
from PySide6.QtTest import QTest

from okeydocu.ui import photo_browse
from okeydocu.ui.photo_browse import browse, in_order
from okeydocu.ui.photo_preview import PhotoPreview

from .photo_ui_helpers import make_campaign, write_photo


@pytest.fixture
def case(app, asset, tmp_path):
    """Three photos taken at minute 1, 11 and 21, and one without a time."""
    campaign, _ = make_campaign(app, asset, tmp_path, photos=(11, 1, 21))
    app.service.import_photos(campaign, [write_photo(tmp_path / "ohne.jpg")])
    return campaign, [row["id"] for row in in_order(app, app.service.photos(campaign)[0]["id"])]


@pytest.fixture
def cards(monkeypatch):
    """Every card `browse` opens does the next of these steps instead of waiting."""
    seen, steps = [], []

    def act(card):
        seen.append(card)
        steps.pop(0)(card)
        return 0

    monkeypatch.setattr(photo_browse.PhotoPreview, "exec", act)
    return seen, steps


def test_the_photos_stand_as_they_were_taken_and_one_without_a_time_last(app, case):
    campaign, ids = case
    names = {row["id"]: row["original_name"] for row in app.service.photos(campaign)}
    assert [names[photo] for photo in ids] == ["p1.jpg", "p11.jpg", "p21.jpg", "ohne.jpg"]


def test_a_photo_whose_file_is_gone_is_passed_over(app, case):
    campaign, ids = case
    row = next(row for row in app.service.photos(campaign) if row["id"] == ids[1])
    app.service.photo_path(campaign, row["file_name"]).unlink()
    assert [row["id"] for row in in_order(app, ids[0])] == [ids[0], ids[2], ids[3]]
    assert [row["id"] for row in in_order(app, ids[1])] == ids  # the one asked for stays


def test_the_arrows_lead_on_and_end_where_no_photo_follows(app, window, case, cards):
    _, ids = case
    seen, steps = cards
    steps += [lambda card: card.after_button.click()] * 3 + [lambda card: card.close_button.click()]
    browse(window, app, ids[0])
    assert [card.photo_id for card in seen] == ids
    first, last = seen[0], seen[-1]
    assert not first.before_button.isEnabled() and first.after_button.isEnabled()
    assert last.before_button.isEnabled() and not last.after_button.isEnabled()
    assert first.hint.text().startswith("Foto 1 von 4  ·  Aufgenommen 01.03.2026 10:01:00")
    assert last.hint.text().startswith("Foto 4 von 4  ·  Aufgenommen ohne Aufnahmezeit")
    assert first.before_button.toolTip() == "Früheres Foto (Bild ↑)"
    assert first.close_button.toolTip() == "Schließen (Esc)"


def test_an_arrow_keeps_what_was_changed_and_writes_nothing_else(app, window, case, cards,
                                                                 monkeypatch):
    _, ids = case
    seen, steps = cards
    saved = []
    save = app.service.save_photo_notes
    monkeypatch.setattr(app.service, "save_photo_notes",
                        lambda photo, *rest: saved.append(photo) or save(photo, *rest))

    def mark_defect_and_go_on(card):
        next(button for button in card.roles.buttons()
             if button.property("role") == "defect").setChecked(True)
        card.after_button.click()

    steps += [mark_defect_and_go_on, lambda card: card.before_button.click(),
              lambda card: card.close_button.click()]
    browse(window, app, ids[0])
    assert saved == [ids[0]]
    assert app.service.photo_role(ids[0]) == "defect"
    assert [card.photo_id for card in seen] == [ids[0], ids[1], ids[0]]


def test_the_cross_leaves_without_keeping(app, window, case, cards):
    _, ids = case
    seen, steps = cards

    def mark_hint_and_close(card):
        next(button for button in card.roles.buttons()
             if button.property("role") == "hint").setChecked(True)
        card.close_button.click()

    steps.append(mark_hint_and_close)
    browse(window, app, ids[0])
    assert len(seen) == 1 and app.service.photo_role(ids[0]) == ""


def test_page_down_goes_to_the_next_photo_on_the_real_card(app, window, case, qtbot):
    _, ids = case
    shown = []

    def open_card():
        return next(card for card in window.findChildren(PhotoPreview) if card.isVisible())

    def close_second():
        card = open_card()
        shown.append(card.photo_id)
        card.close_button.click()

    def page_down():
        card = open_card()
        shown.append(card.photo_id)
        QTimer.singleShot(0, close_second)
        QTest.keyClick(card, Qt.Key.Key_PageDown)

    QTimer.singleShot(0, page_down)
    browse(window, app, ids[0])
    assert shown == ids[:2]
    assert window.campaign.isEnabled()


def test_a_card_without_paging_has_the_cross_and_no_arrows(window, tmp_path):
    card = PhotoPreview("einzeln.jpg", "", write_photo(tmp_path / "einzeln.jpg"), window)
    assert card.close_button.toolTip() == "Schließen (Esc)"
    assert not hasattr(card, "after_button")
    QTest.keyClick(card, Qt.Key.Key_PageDown)  # nothing to page to, and nothing breaks
    assert card.wanted is None

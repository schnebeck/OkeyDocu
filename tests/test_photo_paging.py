# OkeyDocu - tests/test_photo_paging.py
# l10n: de
# The large photo view leads to the photo taken before and after it, closes by its cross, and
# leaves the overview it was opened from at the photo shown last.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

import pytest
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QTextCursor
from PySide6.QtTest import QTest

from okeydocu.campaign.photo_marks import PhotoMark
from okeydocu.campaign.photo_view import PhotoView
from okeydocu.ui import photo_browse
from okeydocu.ui.common import ROW_ID
from okeydocu.ui.photo_browse import browse, in_order
from okeydocu.ui.photo_preview import PhotoPreview

from .photo_ui_helpers import centre_of, make_campaign, open_stack, open_timeline, write_photo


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
    assert first.before_button.toolTip() == "Früheres Foto (←, Bild ↑)"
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


def open_card(window):
    return next(card for card in window.findChildren(PhotoPreview) if card.isVisible())


def press(window, key):
    """The key as the keyboard sends it: to whatever holds the focus in the window."""
    QTest.keyClick(window.windowHandle(), key)


def keyed(app, window, first, keys):
    """Opens the photo, presses one key per card and leaves the last card by its cross."""
    shown = []

    def step():
        card = open_card(window)
        shown.append(card.photo_id)
        if len(shown) > len(keys):
            card.close_button.click()
            return
        press(window, keys[len(shown) - 1])
        QTimer.singleShot(0, step)

    QTimer.singleShot(0, step)
    last = browse(window, app, first)
    return shown, last


@pytest.fixture
def active(window, qtbot):
    window.show()
    window.activateWindow()
    qtbot.waitUntil(window.isActiveWindow, timeout=2000)
    return window


@pytest.mark.parametrize("forth, back", [
    (Qt.Key.Key_Right, Qt.Key.Key_Left),
    (Qt.Key.Key_PageDown, Qt.Key.Key_PageUp),
])
def test_the_keys_page_forth_and_back_on_the_real_card(app, active, case, forth, back):
    _, ids = case
    shown, last = keyed(app, active, ids[0], [forth, forth, back])
    assert shown == [ids[0], ids[1], ids[2], ids[1]]
    assert last == ids[1]
    assert active.campaign.isEnabled()


def test_right_in_the_text_of_a_mark_moves_its_cursor_and_the_photo_stays(app, active, case):
    _, ids = case
    app.service.save_photo_notes(ids[0], "", [PhotoMark(1, 0.1, 0.1, 0.2, 0.2, "cable")],
                                 PhotoView())
    seen = []

    def in_the_text():
        card = open_card(active)
        edit = card.rows[1]
        edit.setFocus()
        edit.moveCursor(QTextCursor.MoveOperation.Start)
        press(active, Qt.Key.Key_Right)
        seen.append((edit.textCursor().position(), card.wanted, edit.hasFocus()))
        card.close_button.click()

    QTimer.singleShot(0, in_the_text)
    assert browse(active, app, ids[0]) == ids[0]
    assert seen == [(1, None, True)]


def test_right_on_the_choice_of_the_role_pages_and_the_role_stays(app, active, case):
    _, ids = case

    def on_the_role():
        card = open_card(active)
        card.roles.buttons()[0].setFocus()
        press(active, Qt.Key.Key_Right)
        QTimer.singleShot(0, lambda: open_card(active).close_button.click())

    QTimer.singleShot(0, on_the_role)
    assert browse(active, app, ids[0]) == ids[1]
    assert app.service.photo_role(ids[0]) == ""


def test_left_at_the_first_photo_stays_there(app, active, case):
    _, ids = case
    shown, last = keyed(app, active, ids[0], [Qt.Key.Key_Left])
    assert shown == [ids[0], ids[0]]
    assert last == ids[0]


def test_a_card_without_paging_has_the_cross_and_no_arrows(window, tmp_path):
    card = PhotoPreview("einzeln.jpg", "", write_photo(tmp_path / "einzeln.jpg"), window)
    assert card.close_button.toolTip() == "Schließen (Esc)"
    assert not hasattr(card, "after_button")
    QTest.keyClick(card, Qt.Key.Key_PageDown)  # nothing to page to, and nothing breaks
    assert card.wanted is None


def forth(steps, times):
    """The card goes on this often and is then closed by its cross."""
    steps += [lambda card: card.after_button.click()] * times
    steps.append(lambda card: card.close_button.click())


def test_browse_names_the_photo_shown_last(app, window, case, cards):
    _, ids = case
    forth(cards[1], 2)
    assert browse(window, app, ids[0]) == ids[2]


def test_the_timeline_chooses_the_photo_shown_last_and_brings_it_to_the_middle(
        qtbot, app, case, cards):
    campaign, ids = case
    timeline = open_timeline(qtbot, app, campaign)
    view = timeline.view
    forth(cards[1], 1)
    timeline.open_photo(ids[0])
    assert view.selected == ids[1]
    middle = (view.axis.left + view.axis.width) / 2
    assert abs(centre_of(view, ids[1]).x() - middle) <= 1


def test_the_timeline_stays_where_it_is_when_no_arrow_was_used(qtbot, app, case, cards):
    campaign, ids = case
    timeline = open_timeline(qtbot, app, campaign)
    view = timeline.view
    before = view.axis.start, view.selected
    forth(cards[1], 0)
    timeline.open_photo(ids[0])
    assert (view.axis.start, view.selected) == before


def test_the_stack_chooses_the_photo_shown_last_when_it_holds_it(qtbot, app, case, cards):
    campaign, ids = case
    app.service.stack_photo(ids[0])  # beside the photo without a time, which waits there
    stack = open_stack(qtbot, app, campaign)
    items = [stack.list.item(row) for row in range(stack.list.count())]
    rows = {item.data(ROW_ID): item for item in items}
    assert set(rows) == {ids[0], ids[3]}
    stack.list.setCurrentItem(rows[ids[0]])
    forth(cards[1], 1)  # ends on a photo of the timeline
    stack._open(rows[ids[0]])
    assert [item.data(ROW_ID) for item in stack.list.selectedItems()] == [ids[0]]
    forth(cards[1], 3)  # ends on the photo without a time
    stack._open(rows[ids[0]])
    assert [item.data(ROW_ID) for item in stack.list.selectedItems()] == [ids[3]]
    assert stack.list.currentItem() is rows[ids[3]]

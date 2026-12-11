# OkeyDocu - tests/test_head_picture.py
# The picture of the tested object in the head of the report.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

import io
import json

import pytest
from PIL import Image
from PySide6.QtCore import QMimeData, QPointF, Qt, QUrl
from PySide6.QtGui import QDropEvent

from okeydocu.campaign import seal
from okeydocu.reporting.context import build_context
from okeydocu.reporting.nodes import Fields, Photos
from okeydocu.reporting.pdf import render_pdf
from okeydocu.reporting.template import default_template_text, parse_template, resolve
from okeydocu.ui.common import ROW_ID
from okeydocu.ui.structure_tree import StructureTree


def picture(folder, name: str, size=(80, 60)):
    path = folder / name
    Image.new("RGB", size, "navy").save(path)
    return path


@pytest.fixture
def case(app, tmp_path):
    customer = app.db.add_customer("Sample Ltd")
    press = app.db.add_asset(customer, "machine", "Press")
    cabinet = app.db.add_asset(customer, "distribution_board", "Cabinet", parent_id=press)
    campaign = app.service.create(press, "Check", "Tester")
    front = app.service.add_attachment(campaign, picture(tmp_path, "front.png"), asset_id=press)
    app.service.set_head_picture(campaign, None)  # the tests choose the head picture themselves
    side = app.service.add_attachment(campaign, picture(tmp_path, "side.jpg", (60, 80)),
                                      asset_id=cabinet)
    return {"press": press, "cabinet": cabinet, "campaign": campaign, "front": front,
            "side": side}


def nodes(app, campaign):
    return resolve(parse_template(default_template_text()), build_context(app.service, campaign))


def head_of(app, campaign):
    row = app.service.head_picture(campaign)
    return row["id"] if row else None


# Choosing ------------------------------------------------------------------


@pytest.fixture
def bare(app):
    customer = app.db.add_customer("Sample Ltd")
    saw = app.db.add_asset(customer, "machine", "Saw")
    drive = app.db.add_asset(customer, "distribution_board", "Drive", parent_id=saw)
    return {"saw": saw, "drive": drive, "campaign": app.service.create(saw, "Check", "Tester")}


def test_the_first_picture_at_the_installation_heads_the_report(app, bare, tmp_path):
    campaign = bare["campaign"]
    plan = tmp_path / "plan.pdf"
    plan.write_bytes(b"%PDF-1.4 test")
    app.service.add_attachment(campaign, plan, asset_id=bare["saw"])
    app.service.add_attachment(campaign, picture(tmp_path, "drive.png"), asset_id=bare["drive"])
    app.service.add_attachment(campaign, picture(tmp_path, "loose.png", (9, 9)))
    assert head_of(app, campaign) is None
    first = app.service.add_attachment(campaign, picture(tmp_path, "saw.png"),
                                       asset_id=bare["saw"])
    assert head_of(app, campaign) == first
    app.service.add_attachment(campaign, picture(tmp_path, "back.png", (70, 50)),
                               asset_id=bare["saw"])
    assert head_of(app, campaign) == first


def test_a_later_picture_does_not_come_back_into_a_head_left_empty(app, bare, tmp_path):
    campaign = bare["campaign"]
    app.service.add_attachment(campaign, picture(tmp_path, "saw.png"), asset_id=bare["saw"])
    app.service.set_head_picture(campaign, None)
    app.service.add_attachment(campaign, picture(tmp_path, "back.png", (70, 50)),
                               asset_id=bare["saw"])
    assert head_of(app, campaign) is None


def test_a_chosen_picture_stays_when_the_installation_gets_its_first(app, bare, tmp_path):
    campaign = bare["campaign"]
    chosen = app.service.add_attachment(campaign, picture(tmp_path, "drive.png"),
                                        asset_id=bare["drive"])
    app.service.set_head_picture(campaign, chosen)
    app.service.add_attachment(campaign, picture(tmp_path, "saw.png"), asset_id=bare["saw"])
    assert head_of(app, campaign) == chosen


def test_choosing_another_picture_takes_the_place_from_the_first(app, case):
    app.service.set_head_picture(case["campaign"], case["front"])
    app.service.set_head_picture(case["campaign"], case["side"])
    assert head_of(app, case["campaign"]) == case["side"]
    roles = [row["role"] for row in app.service.attachments(case["campaign"])]
    assert roles.count("head") == 1


def test_the_choice_can_be_taken_back(app, case):
    app.service.set_head_picture(case["campaign"], case["front"])
    app.service.set_head_picture(case["campaign"], None)
    assert head_of(app, case["campaign"]) is None


def test_only_a_picture_at_an_element_can_be_chosen(app, case, tmp_path):
    plan = tmp_path / "plan.pdf"
    plan.write_bytes(b"%PDF-1.4 test")
    document = app.service.add_attachment(case["campaign"], plan, asset_id=case["press"])
    loose = app.service.add_attachment(case["campaign"], picture(tmp_path, "loose.png", (9, 9)))
    for attachment in (document, loose):
        app.service.set_head_picture(case["campaign"], attachment)
        assert head_of(app, case["campaign"]) is None


def test_a_picture_taken_off_its_element_leaves_the_head(app, case):
    app.service.set_head_picture(case["campaign"], case["front"])
    app.service.remove_attachment(case["front"])
    assert head_of(app, case["campaign"]) is None


def test_the_next_inspection_takes_the_head_picture_over_as_such(app, case):
    app.service.set_head_picture(case["campaign"], case["front"])
    app.service.close(case["campaign"])
    following = app.service.create(case["press"], "Next check", "Tester")
    earlier = app.service.earlier_attachments(following, case["press"])
    taken = app.service.take_over_attachment(following, earlier[0]["id"], case["press"])
    assert head_of(app, following) == taken


# Sealing ---------------------------------------------------------------------


def sealed_attachments(app, campaign) -> list[dict]:
    return json.loads(seal.content(app.db, campaign, "2026-01-01T00:00:00"))["attachments"]


def test_the_seal_names_the_role_only_where_there_is_one(app, case):
    assert all("role" not in row for row in sealed_attachments(app, case["campaign"]))
    app.service.set_head_picture(case["campaign"], case["front"])
    roles = [row.get("role") for row in sealed_attachments(app, case["campaign"])]
    assert roles.count("head") == 1 and roles.count(None) == 1


# In the report ---------------------------------------------------------------


def test_the_picture_stands_beside_the_fields_of_the_tested_object(app, case):
    assert all(node.picture is None for node in nodes(app, case["campaign"])
               if isinstance(node, Fields))
    app.service.set_head_picture(case["campaign"], case["front"])
    with_picture = [node for node in nodes(app, case["campaign"])
                    if isinstance(node, Fields) and node.picture is not None]
    assert len(with_picture) == 1
    assert "Press" in [value for _, value in with_picture[0].rows]
    assert with_picture[0].picture.exists()


def test_the_head_picture_is_not_shown_again_among_the_attachments(app, case):
    def shown():
        return [item[0].name for node in nodes(app, case["campaign"])
                if isinstance(node, Photos) for item in node.items]
    before = shown()
    app.service.set_head_picture(case["campaign"], case["front"])
    assert len(shown()) == len(before) - 1


@pytest.mark.parametrize("size", [(160, 120), (120, 160)])
def test_the_report_is_set_with_the_picture(app, case, tmp_path, size):
    wide = app.service.add_attachment(case["campaign"], picture(tmp_path, "wide.png", size),
                                      asset_id=case["press"])
    app.service.set_head_picture(case["campaign"], wide)
    target = io.BytesIO()
    render_pdf(nodes(app, case["campaign"]), target)
    assert target.getvalue().startswith(b"%PDF")


def test_a_picture_that_cannot_be_read_leaves_the_fields_as_they_are(app, case):
    app.service.set_head_picture(case["campaign"], case["front"])
    found = nodes(app, case["campaign"])
    for node in found:
        if isinstance(node, Fields) and node.picture is not None:
            node.picture.write_bytes(b"no picture")
    target = io.BytesIO()
    render_pdf(found, target)
    assert target.getvalue().startswith(b"%PDF")


# In the window ---------------------------------------------------------------


@pytest.fixture
def page(window, app, case):
    window.campaign.refresh()
    window.campaign.show_campaign(case["campaign"])
    return window.campaign


def entry(files, attachment_id):
    for index in range(files.list.count()):
        if files.list.item(index).data(ROW_ID) == attachment_id:
            return files.list.item(index)
    return None


def test_the_menu_of_a_picture_puts_it_into_the_head(page, app, case):
    files = page.place_files
    menu = files.entry_menu(entry(files, case["front"]))
    action = menu.actions()[0]
    assert action.isCheckable() and not action.isChecked()
    action.trigger()
    assert head_of(app, case["campaign"]) == case["front"]
    assert entry(files, case["front"]).text().startswith("front.png")
    assert entry(files, case["front"]).text() != "front.png"
    assert files.entry_menu(entry(files, case["front"])).actions()[0].isChecked()


def test_a_document_and_a_closed_campaign_offer_no_such_menu(page, app, case, tmp_path):
    plan = tmp_path / "plan.pdf"
    plan.write_bytes(b"%PDF-1.4 test")
    document = app.service.add_attachment(case["campaign"], plan, asset_id=case["press"])
    files = page.place_files
    files.show_target(case["campaign"], True, asset_id=case["press"])
    assert files.entry_menu(entry(files, document)) is None
    assert files.entry_menu(None) is None
    files.show_target(case["campaign"], False, asset_id=case["press"])
    assert files.entry_menu(entry(files, case["front"])) is None


def test_a_picture_file_dropped_on_the_machine_lies_at_it(page, app, case, tmp_path, qtbot):
    tree = next(found for found in page.findChildren(StructureTree)
                if found.root_id == case["press"])
    item = tree.topLevelItem(0)
    data = QMimeData()
    data.setUrls([QUrl.fromLocalFile(str(picture(tmp_path, "plate.png", (30, 20)))),
                  QUrl.fromLocalFile(str(tmp_path / "notes.txt"))])
    position = QPointF(tree.visualItemRect(item).center())
    event = QDropEvent(position, Qt.DropAction.CopyAction, data, Qt.MouseButton.LeftButton,
                       Qt.KeyboardModifier.NoModifier)
    tree.dropEvent(event)
    qtbot.wait(50)
    names = [row["original_name"] for row in
             app.service.attachments(case["campaign"], asset_id=case["press"])]
    assert names == ["front.png", "plate.png"]

# OkeyDocu - tests/test_plan_editor.py
# Creating, correcting and trying out plans, and instructions without a plan.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

import pytest
from PySide6.QtWidgets import QMessageBox

from okeydocu.campaign.plan import load_plans, parse_plan
from okeydocu.l10n import tr
from okeydocu.ui.campaign_views import AssignPlanOverlay
from okeydocu.ui.common import ROW_ID
from okeydocu.ui.plan_editor import PlanEditorPage
from okeydocu.ui.plan_test_run import PlanTestRun


@pytest.fixture
def editor(qtbot, app):
    page = PlanEditorPage(app)
    qtbot.addWidget(page)
    return page


def stored(app, editor):
    editor.save()
    row = next(r for r in app.db.plans() if r["key"] == editor.data["key"])
    return parse_plan(row["body"])


def shown_plan(editor):
    """The shipped plan the editor opens with: the first by its title."""
    return next(plan for plan in load_plans() if plan.key == editor.data["key"])


def test_seeded_plan_is_listed(editor):
    assert editor.plans.count() == len(load_plans())
    assert editor.steps.count() == len(shown_plan(editor).steps) > 0


def test_a_shipped_plan_is_titled_in_the_language_of_the_program(editor):
    assert editor.title.first.text() == tr("Machine – inspection at the place of installation")
    assert editor.plans.currentItem().text() == editor.title.first.text()


def test_a_double_click_on_a_plan_leads_to_its_name_and_the_list_follows(app, editor, qtbot):
    editor.show()
    editor.activateWindow()
    qtbot.waitUntil(editor.isActiveWindow)
    editor.plans.itemDoubleClicked.emit(editor.plans.currentItem())
    name = editor.title.first
    assert name.hasFocus() and name.selectedText() == name.text()
    editor.title.first.setText("Anlagenbesichtigung")
    editor.title.first.textEdited.emit("Anlagenbesichtigung")
    assert stored(app, editor).title == "Anlagenbesichtigung"
    assert editor.plans.currentItem().text() == "Anlagenbesichtigung"


def test_long_and_short_plan_names_begin_at_the_same_place(app, editor, qtbot):
    editor.plans.setFixedWidth(200)
    editor.show()
    qtbot.waitExposed(editor)
    qtbot.wait(50)
    plans = editor.plans
    image = plans.viewport().grab().toImage()
    paper = plans.palette().base().color().lightness()
    found = set()
    for row in range(plans.count()):
        if row == plans.currentRow():
            continue  # white on the selection colour
        rect = plans.visualItemRect(plans.item(row))
        rows = range(rect.top() + 4, rect.bottom() - 3)
        found.add(next(x for x in range(rect.left(), rect.left() + 60)
                       if any(image.pixelColor(x, y).lightness() < paper - 100 for y in rows)))
    texts = [plans.item(row).text() for row in range(plans.count())]
    widths = [plans.fontMetrics().horizontalAdvance(text) for text in texts]
    assert min(widths) < 180 < max(widths)  # some fit, some are cut
    assert len(found) == 1


def test_new_plan_is_saved_at_once(app, editor):
    editor.new_plan()
    assert editor.plans.count() == len(load_plans()) + 1
    assert editor.title.first.text() == "Neuer Messplan"
    assert stored(app, editor).steps == ()


def test_a_question_is_written_through_the_form(app, editor):
    editor.new_plan()
    editor.add_step("check")
    editor.form.title.first.setText("Abdeckung vorhanden?")
    editor.form.title.first.textEdited.emit("Abdeckung vorhanden?")
    step = stored(app, editor).steps[0]
    assert (step.kind, step.title, step.expected) == ("check", "Abdeckung vorhanden?", "yes")
    assert "Abdeckung" in editor.steps.item(0).text()


def test_form_shows_only_what_a_kind_needs(editor):
    editor.new_plan()
    editor.add_step("note")
    form = editor.form
    assert form.expected.isHidden() and form.function.isHidden() and form.question.isHidden()
    assert not form.text.isHidden() and form.names[form.text].text() == "Text"
    editor.add_step("measure")
    assert not form.function.isHidden() and not form.names[form.function].isHidden()
    assert form.text.isHidden() and form.names[form.text].isHidden()
    editor.add_step("check")
    shown = [field for field in (form.title, form.question, form.how, form.text, form.expected)
             if not field.isHidden()]
    assert len(shown) == 5


def test_question_and_procedure_of_a_check_are_written_through_the_form(app, editor):
    editor.new_plan()
    editor.add_step("check")
    form = editor.form
    form.title.first.setText("Abdeckung")
    form.title.first.textEdited.emit("Abdeckung")
    form.question.first.setPlainText("Sind alle Abdeckungen vorhanden und fest?")
    form.how.first.setPlainText("Rundgang um die Maschine.\n\n  An jeder Abdeckung ziehen. ")
    step = stored(app, editor).steps[0]
    assert step.question == "Sind alle Abdeckungen vorhanden und fest?"
    assert step.instructions == ("Rundgang um die Maschine.", "An jeder Abdeckung ziehen.")
    form.question.first.setPlainText("")
    form.how.first.setPlainText("")
    assert "question" not in editor.data["steps"][0]
    assert "instructions" not in editor.data["steps"][0]


def test_the_texts_a_shipped_question_has_are_shown_and_kept_in_their_own_language(app, editor):
    rows = [editor.plans.item(i) for i in range(editor.plans.count())]
    editor.plans.setCurrentItem(next(i for i in rows if i.data(ROW_ID) == "machine_inspection"))
    editor.steps.setCurrentRow(0)
    kept = dict(editor.data["steps"][0])
    form = editor.form
    assert form.question.first.toPlainText() == tr(kept["question"])
    lines = form.how.first.toPlainText().splitlines()
    assert lines == [tr(line) for line in kept["instructions"]]
    form.how.first.setPlainText("\n".join([lines[0], "Eigener Absatz."]))
    assert editor.data["steps"][0]["instructions"] == [kept["instructions"][0], "Eigener Absatz."]
    assert editor.data["steps"][0]["question"] == kept["question"]


def test_the_buttons_of_the_window_stand_in_the_last_row_of_the_form(app, qtbot):
    from okeydocu.ui.page_window import PageWindow
    page = PlanEditorPage(app)
    window = PageWindow(page, "Plans", 900, 600)
    qtbot.addWidget(window)
    assert window.footer.buttons == [page.run_button, window.close_button]
    assert page.form.isAncestorOf(window.footer)  # in the last row of the form
    foot = page.form.foot
    assert foot.itemAt(0).widget() is page.form.expected
    assert foot.itemAt(foot.count() - 1).widget() is window.footer
    page.released.setChecked(True)
    assert page.state.text() == tr("Saving …")


def test_measuring_point_tells_if_there_is_an_instruction(editor):
    editor.new_plan()
    editor.add_step("measure")
    assert "Sammlung" in editor.form.instruction_state.text()
    editor.form.function.setCurrentIndex(editor.form.function.findData("ures"))
    editor.form.function.activated.emit(editor.form.function.currentIndex())
    assert "noch keine" in editor.form.instruction_state.text()


def test_points_can_be_moved_and_removed(app, editor):
    editor.new_plan()
    for title in ("Eins", "Zwei"):
        editor.add_step("note")
        editor.form.title.first.setText(title)
        editor.form.title.first.textEdited.emit(title)
    editor.move_step(-1)
    assert [s.title for s in stored(app, editor).steps] == ["Zwei", "Eins"]
    editor.remove_step()
    assert len(stored(app, editor).steps) == 1


def test_changing_plans_saves_the_one_left(app, editor):
    editor.new_plan()
    editor.title.first.setText("Mein Plan")
    editor.title.first.textEdited.emit("Mein Plan")
    key = editor.data["key"]
    editor.plans.setCurrentRow(1 - editor.plans.currentRow())
    assert next(r for r in app.db.plans() if r["key"] == key)["title"] == "Mein Plan"


def test_copy_is_a_draft_of_its_own(app, editor):
    shipped = len(app.db.plans())
    editor.released.setChecked(True)
    editor.copy_plan()
    assert "(Kopie)" in editor.title.first.text()
    assert not editor.released.isChecked()
    assert len(app.db.plans()) == shipped + 1


def test_deleting_asks_first(app, editor):
    shipped = len(app.db.plans())
    editor.delete_button.click()  # the default answer in tests is no
    assert len(app.db.plans()) == shipped


def test_deleting_after_confirmation(app, editor, monkeypatch):
    monkeypatch.setattr(QMessageBox, "question", lambda *_: QMessageBox.StandardButton.Yes)
    key = editor.data["key"]
    editor.delete_button.click()
    assert key not in {row["key"] for row in app.db.plans()}
    assert len(app.db.plans()) == len(load_plans()) - 1


def test_an_empty_plan_cannot_be_tried(editor):
    editor.new_plan()
    assert not editor.run_button.isEnabled()


def test_a_test_run_leaves_no_trace(qtbot, app, editor):
    editor.run_button.click()
    run = editor.test_runs[0]
    qtbot.addWidget(run)
    assert run.page.steps.count() == editor.steps.count() > 0
    assert app.service.campaigns() == []
    run.close()


def test_a_test_run_takes_simulated_readings(qtbot, app):
    plan = app.service.plans()[0]
    run = PlanTestRun(plan)
    qtbot.addWidget(run)
    page = run.page
    page.device_set.setChecked(True)
    page.confirm_button.click()
    page.simulate_button.click()
    service = run.app.service
    assert len(service.measurements(run.campaign_id)) == 1
    run.close()


def test_menu_opens_the_editor(window):
    window.plans_action.trigger()
    assert window.plan_editor.isVisible()


def test_plan_can_be_assigned_to_an_open_campaign(window, app, asset, monkeypatch):
    campaign = app.service.create(asset, "T", "Anna")
    window.campaign.refresh()
    window.campaign.show_campaign(campaign)
    monkeypatch.setattr(AssignPlanOverlay, "exec", lambda self: 1)
    window.campaign.assign_action.trigger()
    assert len(app.service.steps(campaign)) == len(app.service.plans()[0].steps) > 0
    assert window.campaign.task_section.isVisible()
    assert window.campaign.current_work() is not window.guided  # assigned, not yet run
    window.campaign.plan_list.run_button.click()
    assert window.campaign.current_work() is window.guided


def test_a_closed_campaign_offers_no_assignment(window, app, asset):
    campaign = app.service.create(asset, "T", "Anna")
    app.service.close(campaign)
    window.campaign.refresh()
    window.campaign.show_campaign(campaign)
    assert not window.campaign.assign_action.isEnabled()


def test_without_plans_the_overlay_says_so(qtbot):
    overlay = AssignPlanOverlay([])
    qtbot.addWidget(overlay)
    assert not overlay.ok_button.isEnabled()
    assert "keinen Messplan" in overlay.hint.text()


def test_a_shipped_plan_is_edited_in_this_language_and_kept_in_its_own(app, editor):
    rows = [editor.plans.item(i) for i in range(editor.plans.count())]
    editor.plans.setCurrentItem(next(i for i in rows if i.data(ROW_ID) == "visual_inspection"))
    shown = tr("Visual inspection to DIN VDE 0100-600")
    assert editor.title.first.text() == shown
    first = tr("Documentation")
    assert first in editor.steps.item(0).text()
    editor.steps.setCurrentRow(0)
    assert editor.form.title.first.text() == first
    editor.form.title.first.textEdited.emit(first)  # touched, but left as shown
    editor.released.setChecked(True)  # saves the head as well
    editor.save()
    body = next(r for r in app.db.plans() if r["key"] == "visual_inspection")["body"]
    assert "title: Visual inspection to DIN VDE 0100-600" in body
    assert "title: Documentation" in body
    editor.form.title.first.setText("Unterlagen")
    editor.form.title.first.textEdited.emit("Unterlagen")
    assert editor.data["steps"][0]["title"] == "Unterlagen"  # a text of its own stays as typed

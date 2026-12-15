# OkeyDocu - okeydocu/ui/guided_actions.py
# What the operator does in a guided campaign: start it, confirm, measure, finish or skip a step.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from PySide6.QtWidgets import QMessageBox

from ..campaign.plan import Plan
from ..campaign.service import NO_INSTRUMENT
from ..devices import Capability
from ..l10n import tr
from .common import selected_id, show_error
from .guided_pages import ReasonOverlay
from .setting_warning import campaign_note


class GuidedActions:
    """Starts the campaign, then acts on the step chosen in the list."""

    guiding: int | None = None  # the step whose guide is open

    def start_campaign(
        self, asset_id: int, plan: Plan, title: str, tester: str, driver_key: str, port: str = "",
        user_id: int | None = None,
    ) -> int:
        """Opens the campaign at once; the instrument is read when it is entered."""
        campaign = self.app.service.create(asset_id, title, tester, plan, driver_key,
                                           user_id=user_id, awaiting=True)
        self.app.devices.ports[campaign] = port
        self.opened(campaign)
        return campaign

    def opened(self, campaign: int) -> None:
        self.campaign_id = campaign
        self.reload()
        self.started.emit(campaign)
        self.changed.emit()

    # Actions -------------------------------------------------------------

    def confirm(self) -> None:
        row = self._step()
        if row is None:
            return
        self.app.service.confirm_setup(row["id"])
        self.status.setText(tr("Setup confirmed. Now measure as often as needed and save on the"
                                " instrument."))
        self._fill_steps()

    def guide(self) -> None:
        """Opens the setup of the step shown and measures it through the guide of its
        function, at the step's element where it names one."""
        row = self._step()
        if row is None:
            return
        if row["status"] != "active":
            self.app.service.confirm_setup(row["id"])
            self._fill_steps()
        self.guiding = row["id"]
        step = self.app.service.plan_step(row)
        self.guide_wanted.emit(step.function, step.asset_id)

    def guide_closed(self) -> None:
        """The guide of a step was closed. With a reading on the step it is finished and the
        plan goes on; without one the step stays open."""
        step_id, self.guiding = self.guiding, None
        row = self.app.db.one("SELECT * FROM steps WHERE id=?", step_id) if step_id else None
        if row is None or row["status"] != "active":
            return
        if not self.app.service.measurements(self.campaign_id, step_id):
            return
        self.select_step(step_id)
        self.next_point()

    def simulate(self) -> None:
        """Stands in for the operator measuring and saving on the instrument."""
        driver = self.app.devices.driver(self._campaign())
        if Capability.SIMULATED_TRIGGER not in driver.capabilities:
            return
        reading = driver.simulate_measurement(self.simulate_function.currentData())
        if self.instrument.session is None:
            text = "   ".join(f"{r.label} {r.quantity.raw}" for r in reading.results[:2])
            self.status.setText(tr("Saved on the instrument: {values}. Not fetched yet.",
                                   values=text))

    def fetch(self) -> bool:
        result = self.instrument.fetch(self.campaign_id)
        if result is None:
            return False
        fetched = tr("{added} new, {assigned} assigned, {open} open.", added=result["added"],
                     assigned=result["assigned"], open=result["open"])
        note = campaign_note(self.app.db, self.campaign_id)
        self.status.setText(f"{fetched}  {note}".strip())
        self._fill_steps()
        self.changed.emit()
        return True

    # Going through the points --------------------------------------------

    def previous(self) -> None:
        self.steps.setCurrentRow(self.steps.currentRow() - 1)

    def _open_rows(self) -> list[int]:
        return [index for index, row in enumerate(self._rows())
                if row["status"] in ("pending", "active")]

    def _go_on(self) -> None:
        """All marks are redrawn, then the next step in the plan comes up. Past the last one
        the first step still open follows; with none open the last one stays."""
        row = self.steps.currentRow()
        self._fill_steps()
        if row + 1 < self.steps.count():
            self.steps.setCurrentRow(row + 1)
        elif self._open_rows():
            self.steps.setCurrentRow(self._open_rows()[0])
        self.changed.emit()

    def _closes_plan(self) -> bool:
        """On the last step, with no other step open, going on leaves nothing to come up."""
        last = self.steps.count() - 1
        return last >= 0 and self.steps.currentRow() == last and self._open_rows() in ([], [last])

    def _next_text(self) -> str:
        return tr("End test plan") if self._closes_plan() else tr("Next →")

    def _next_if_ready(self) -> None:
        if self.next_button.isEnabled():
            self.next_point()

    def next_point(self) -> None:
        """The button and the Enter key. Passing the last step with nothing left open says
        the plan is worked through."""
        closing = self._closes_plan()
        if self._pass_step() and closing and not self._open_rows():
            self.plan_done.emit()

    def _pass_step(self) -> bool:
        row = self._step()
        if row is None:
            return False
        step = self.app.service.plan_step(row)
        if step.kind == "check":
            self._store_check(row)
        elif step.kind == "note" and row["status"] != "done":
            self.app.service.finish_step(row["id"])
        elif row["status"] == "active":
            return self.finish()
        self._go_on()
        return True

    def _store_check(self, row) -> None:
        page = self.check_page
        given = self.app.service.step_answer(row["id"])
        if (page.choice, page.comment_text) == given:
            return
        if page.choice == "skip":
            self.app.service.skip_step(row["id"], page.comment_text)
        else:
            self.app.service.answer_step(row["id"], page.choice, page.comment_text)

    def _check_chosen(self, choice: str) -> None:
        """The expected answer needs no more words, anything else is worth a comment. A step
        left out with its reason already written goes on as well."""
        step = self.app.service.plan_step(self._step())
        self.check_page.show_hint()
        if choice == step.expected or self.check_page.reasoned:
            self._pass_step()
            return
        self._update_actions()
        self.check_page.comment.setFocus()

    def _check_edited(self) -> None:
        self.check_page.show_hint()
        self._update_actions()

    def finish(self) -> bool:
        """With a live connection every reading is here already, otherwise it is fetched.
        Says whether the step is finished."""
        row = self._step()
        campaign = self._campaign()
        pushed = self.instrument.session is not None or campaign["driver"] in NO_INSTRUMENT
        if row is None or not (pushed or self.fetch()):
            return False
        count = len(self.app.service.measurements(self.campaign_id, row["id"]))
        if count == 0:
            answer = QMessageBox.question(
                self, tr("No measurement"),
                tr("This step has no measurement. Count it as done anyway? The report then shows it"
                   " as not measured."),
            )
            if answer != QMessageBox.StandardButton.Yes:
                return False
        self.app.service.finish_step(row["id"])
        self._go_on()
        return True

    def skip(self, reason: str) -> None:
        row = self._step()
        if row is not None:
            self.app.service.skip_step(row["id"], reason)
            self._go_on()

    def _skip(self) -> None:
        overlay = ReasonOverlay(self)
        if overlay.exec():
            self.skip(overlay.reason.toPlainText().strip())

    def _assign_open(self) -> None:
        measurement = selected_id(self.open_table)
        row = self._step()
        if measurement is None or row is None:
            show_error(self, tr("Please choose a measurement and, on the left, the step."))
            return
        self.app.service.assign_manually(measurement, row["id"])
        self._fill_steps()
        self.changed.emit()

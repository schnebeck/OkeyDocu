# OkeyDocu - okeydocu/ui/campaign_views.py
# Parts of the campaign workspace: the change of tester, another plan and the run without one.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QPushButton,
)

from ..campaign.measuring_place import measured_functions
from ..campaign.plan import says_draft
from ..devices import Capability, driver_info, is_manual
from ..l10n import N_, tr
from .campaign_items import count_text
from .common import AppContext, function_short
from .board import UNIT, row_height
from .framed import Framed
from .guide_starter import GuideStarter
from .instrument_choice import named_instruments
from .overlay import Overlay
from .primary import primary, tint
from .users import UserChoice

POINTS = N_("{plan} ({count} points)")
DRAFT_POINTS = N_("{plan} (draft, {count} points)")


class TesterOverlay(Overlay):
    """The wrong person was chosen, or someone else takes over."""

    def __init__(self, app: AppContext, campaign, count: int, parent=None):
        super().__init__(tr("Change inspector"), parent)
        self.ok_button.setText(tr("Apply"))
        self.tester = UserChoice(app, campaign["user_id"])
        if campaign["user_id"] is None:  # no linked person: found by the name on record
            self.tester.combo.setCurrentIndex(max(self.tester.combo.findText(campaign["tester"]), 0))
        self.tester.changed.connect(self._update)
        self.measurements = QCheckBox(tr("Also for the previous {measurements}",
                                         measurements=count_text(count)))
        self.measurements.setChecked(count > 0)
        self.measurements.setVisible(count > 0)
        form = QFormLayout()
        form.addRow(tr("Inspector"), self.tester)
        self.body.addLayout(form)
        self.body.addWidget(self.measurements)
        self._update()

    def first_field(self):
        return self.tester.combo

    def _update(self) -> None:
        self.ok_button.setEnabled(self.tester.current_id() is not None)
        missing = not self.ok_button.isEnabled()
        self.hint.setText(tr("An inspector is still missing.") if missing else "")


class AssignPlanOverlay(Overlay):
    """Another plan to work through. Its points come after those already there."""

    def __init__(self, plans: list, parent=None):
        super().__init__(tr("Assign test plan"), parent)
        self.ok_button.setText(tr("Assign"))
        self.plan = QComboBox()
        for plan in plans:
            # A draft says so in the same brackets as its points.
            draft = not plan.released and not says_draft(plan.title)
            shown = DRAFT_POINTS if draft else POINTS
            self.plan.addItem(tr(shown, plan=plan.title, count=len(plan.steps)), plan)
        self.ok_button.setEnabled(bool(plans))
        self.hint.setText("" if plans else tr("There is no test plan yet."))
        form = QFormLayout()
        form.addRow(tr("Test plan"), self.plan)
        self.body.addLayout(form)

    def first_field(self):
        return self.plan


def booked_beside(service, campaign_id: int) -> tuple[tuple[int, str], ...]:
    """Slot and driver of each instrument measuring beside the campaign's own."""
    return tuple((booked.slot, booked.driver) for booked in service.instruments(campaign_id)
                 if booked.slot and driver_info(booked.driver) is not None)


class FreeRunView(Framed):
    """The row measuring starts from, made of controls alone: the instrument to measure
    with, pausing or resuming it, then at the right end the measurement to be guided
    through, the guide itself and entering a reading by hand. What the instrument is doing
    is said in the status bar, not here.

    The row stands out in a tint of the highlight colour, and the guide is the one button
    in that colour: the eye finds where to go on. It is one line of one height, whatever the
    campaign is doing, so what stands below keeps its place."""

    def __init__(self, app: AppContext, manual_button: QPushButton):
        super().__init__(joined=True)
        self.app = app
        self.session = None
        self.driver = None
        self.leading = False  # the operator is led by this row
        tint(self)
        # Paused, bringing the instrument back is the way on: the guide is not offered then.
        self.resume_button = primary(QPushButton(tr("Resume measuring")))
        self.pause_button = QPushButton(tr("Pause measuring"))
        self.simulate_function = QComboBox()
        self.simulate_button = QPushButton(tr("Simulate measurement"))
        self.simulate_button.clicked.connect(self.simulate)
        self.starter = GuideStarter()
        self.manual_button = manual_button
        self.manual_button.setFixedHeight(row_height())
        row = QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(2 * UNIT)
        row.addWidget(self.starter.chooser)
        row.addWidget(self.resume_button)
        row.addWidget(self.pause_button)
        row.addStretch(1)
        row.addWidget(self.simulate_function)
        row.addWidget(self.simulate_button)
        row.addWidget(self.starter)
        row.addWidget(self.manual_button)
        for button in (self.resume_button, self.pause_button):
            button.hide()
        self.setMinimumHeight(row_height() + self.box.contentsMargins().top()
                              + self.box.contentsMargins().bottom())
        self.box.addLayout(row)

    def show_campaign(self, campaign, session) -> None:
        self.leading = True
        self.session = session
        self.driver = driver = session.driver if session is not None else None
        simulated = driver is not None and Capability.SIMULATED_TRIGGER in driver.capabilities
        offered = tuple(driver.simulated_functions) if simulated else ()
        known = [self.simulate_function.itemData(index)
                 for index in range(self.simulate_function.count())]
        if list(offered) != known:  # each simulated instrument has its own functions
            self.simulate_function.clear()
            for key in offered:
                self.simulate_function.addItem(function_short(key), key)
        self.simulate_function.setVisible(simulated)
        self.simulate_button.setVisible(simulated)
        by_eye = is_manual(campaign["driver"])  # its guides need no connection
        self.starter.show_campaign(campaign["driver"] if driver is not None or by_eye else "",
                                   measured_functions(self.app.db, campaign["id"]),
                                   booked_beside(self.app.service, campaign["id"]),
                                   named_instruments(self.app.service, campaign["id"]))

    def show_idle(self) -> None:
        """Nothing is measured for the campaign on screen: no guide is offered."""
        self.leading = False
        self.session = self.driver = None
        self.simulate_function.hide()
        self.simulate_button.hide()
        self.starter.show_campaign("", set())

    def show_measuring(self, resumable: bool, live: bool) -> None:
        """The instrument can be brought to this campaign, or taken from it."""
        self.resume_button.setVisible(resumable)
        self.pause_button.setVisible(live)

    def simulate(self) -> None:
        self.driver.simulate_measurement(self.simulate_function.currentData())

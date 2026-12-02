# OkeyDocu - okeydocu/ui/campaign_views.py
# Parts of the campaign workspace: the change of tester, another plan and the run without one.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QPushButton,
)

from ..campaign.measuring_place import measured_functions
from ..campaign.plan import says_draft
from ..campaign.service import IMPORTED
from ..devices import Capability, driver_info, is_manual
from ..l10n import N_, tr
from .campaign_items import count_text
from .common import AppContext, function_short
from .board import UNIT, row_height
from .elided_label import ElidedLabel
from .framed import TEXT, Framed
from .guide_starter import GuideStarter
from .instrument_choice import named_instruments
from .instruction_panel import InstructionPanel
from .overlay import Overlay
from .status_badges import BAD, GOOD
from .users import UserChoice

GUIDANCE = {
    GOOD: N_("<b>Now measure on the instrument and press the share key.</b>"
             " Each value appears here at once and is saved."),
    BAD: N_("<b>The instrument is not connected.</b>"
            " Without a connection it shows the memory manager instead of sharing. Save there"
            " or wait, the app connects by itself."),
}
WAITING_GUIDANCE = N_("<b>Connecting to the instrument …</b>")
POINTS = N_("{plan} ({count} points)")
DRAFT_POINTS = N_("{plan} (draft, {count} points)")
MANUAL_GUIDANCE = N_(
    "<b>Enter readings by hand or add photos.</b>"
    " This campaign runs without an instrument."
)
BY_EYE_GUIDANCE = N_(
    "<b>Measure with a guided measurement and type in what the display shows.</b>"
    " The instrument of this campaign is read by eye; readings can also be entered by hand."
)
IMPORT_GUIDANCE = N_(
    "<b>Check and revise the imported data.</b> Ending the campaign seals the record, only then is"
    " the report created."
)
PAUSED = N_("<b>Measuring is paused.</b>"
            " Resume measuring connects the instrument with this campaign.")
ELSEWHERE = N_("<b>The instrument measures for another campaign.</b>"
               " Resume measuring brings it to this one.")
ENDED = N_("<b>The campaign is ended.</b> Its record is sealed and can only be read.")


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
    """The row below the head: what to do now, measuring without a plan, and on request how
    to wire it.

    One line of one height, whatever the campaign is doing: what to do now at the left, the
    guided measurement at the right end, as wide as the actions of the head above it. A
    campaign nothing is measured for only says so, and what stands below keeps its place."""

    def __init__(self, app: AppContext):
        super().__init__(top=False, joined=True)
        self.app = app
        self.session = None
        self.driver = None
        self.leading = False  # the operator is led by this row
        self.guidance = ElidedLabel()
        font = self.guidance.font()
        font.setBold(True)
        self.guidance.setFont(font)
        self.simulate_function = QComboBox()
        self.simulate_button = QPushButton(tr("Simulate measurement"))
        self.simulate_button.clicked.connect(self.simulate)
        # Help lives in the help menu; the action is there and works while this view shows.
        self.instruction_action = QAction(tr("Measurement instructions"), self)
        self.instruction_action.setCheckable(True)
        self.instruction_action.setShortcut(QKeySequence.StandardKey.HelpContents)
        self.instruction_action.setEnabled(False)
        self.instruction = InstructionPanel()
        self.instruction.setFixedHeight(260)
        self.instruction.hide()
        self.instruction_action.toggled.connect(self._toggle_instruction)
        self.instruction.read_requested.connect(self._read_selector)
        self.starter = GuideStarter()
        self.guidance.setMinimumHeight(row_height())
        row = QHBoxLayout()
        row.setContentsMargins(TEXT, 0, 0, 0)
        row.setSpacing(2 * UNIT)
        row.addWidget(self.guidance, 1)
        row.addWidget(self.simulate_function)
        row.addWidget(self.simulate_button)
        row.addWidget(self.starter.chooser)  # the starter alone shares the edges of the head
        row.addWidget(self.starter)
        self.box.addLayout(row)
        self.box.addWidget(self.instruction)

    def show_campaign(self, campaign, session) -> None:
        self._lead(True)
        self.session = session
        self.driver = driver = session.driver if session is not None else None
        simulated = driver is not None and Capability.SIMULATED_TRIGGER in driver.capabilities
        self.instruction.read_button.setVisible(
            driver is not None and Capability.SELECTOR in driver.capabilities
        )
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
        if driver is None:
            self._say(BY_EYE_GUIDANCE if by_eye else
                      IMPORT_GUIDANCE if campaign["driver"] == IMPORTED else MANUAL_GUIDANCE)

    def show_idle(self, text: str) -> None:
        """Nothing is measured for the campaign on screen: the row only says why."""
        self._lead(False)
        self.session = self.driver = None
        self.simulate_function.hide()
        self.simulate_button.hide()
        self.starter.show_campaign("", set())
        self._say(text)

    def _lead(self, leading: bool) -> None:
        self.leading = leading
        if not leading:
            self.instruction_action.setChecked(False)
        self.instruction_action.setEnabled(leading and self.isVisible())

    def align_starter(self, width: int | None) -> None:
        """The guide choice takes the width of the head's actions, so both share their edges."""
        least = self.starter.minimumSizeHint().width()
        self.starter.setFixedWidth(max(width or least, least))

    def _say(self, text: str) -> None:
        """The bold first sentence stays in view, what explains it waits under the mouse."""
        head, _, rest = tr(text).partition("</b>")
        self.guidance.setText(head.removeprefix("<b>"))
        self.guidance.setToolTip(tr(text) if rest.strip() else "")

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self.instruction_action.setEnabled(self.leading)

    def hideEvent(self, event) -> None:
        super().hideEvent(event)
        self.instruction_action.setEnabled(False)

    def _toggle_instruction(self, shown: bool) -> None:
        self.instruction.setVisible(shown)
        if shown:
            self._read_selector()

    def _read_selector(self) -> None:
        if self.session is not None:
            self.session.read_selector()

    def show_link(self, kind: str) -> None:
        self._say(GUIDANCE.get(kind, WAITING_GUIDANCE))

    def simulate(self) -> None:
        self.driver.simulate_measurement(self.simulate_function.currentData())

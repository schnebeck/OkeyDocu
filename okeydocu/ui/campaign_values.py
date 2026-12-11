# OkeyDocu - okeydocu/ui/campaign_values.py
# The measurements of the campaign on screen, narrowed to a point or a step.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from PySide6.QtCore import QTimer, Signal
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QLineEdit,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
)

from ..l10n import tr
from ..model import Verdict
from ..store.search import MeasurementFilter
from .board import UNIT, Strip, control_height
from .campaign_points import CampaignPoints
from .common import ROW_ID, RUN_ID, AppContext, row_of, selected_ids
from .framed import TEXT
from .measurement_overlays import MeasurementOverlay
from .measurement_view import ASSET, CAMPAIGN, CUSTOMER, MeasurementView
from .move_overlay import MoveOverlay
from .pixel_lines import LINE


FIND_WIDTH = 220  # of the filter


class CampaignValues(CampaignPoints, MeasurementView):
    """The measurements of one campaign, with what it is known for repeated nowhere."""

    named_columns = (CUSTOMER, ASSET, CAMPAIGN)
    place_requested = Signal(int)  # the element of the measurement should be shown
    point_chosen = Signal(int)  # new readings belong to this element now (0: the whole)
    detail_shown = Signal(bool, int, str)  # a row is chosen; its photos; the run of the line

    def __init__(self, app: AppContext):
        super().__init__(app)
        self._build_points()
        self.campaign_id: int | None = None
        self.point_id: int | None = None
        self.unplaced = False  # only what is booked onto no element
        self.of_list: dict = {}  # the steps of a test plan and the element its row stands at
        self.step_id: int | None = None
        self.in_plan = False  # a plan is being run: readings typed by hand go to its step
        self.manual_action, self.manual_button = self._action(
            tr("Manual measurement …"), tr("Manual measurement …"), self._enter_by_hand
        )
        # Entering by hand is a way of measuring: the row measuring starts from places the
        # button, the bar of the table goes without it.
        self.actions_row.removeWidget(self.manual_button)
        # How many rows there are and what all of them share stand in the bar, before the
        # filter that narrows them. The line gives way to the filter and fades where it
        # is cut.
        self.actions_row.removeWidget(self.count)
        self.common.setWordWrap(False)
        self.common.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        for index in reversed(range(self.actions_row.count())):
            if self.actions_row.itemAt(index).spacerItem() is not None:
                self.actions_row.takeAt(index)  # the stretch that parted tools and count
        self.actions_row.addSpacing(TEXT)
        self.actions_row.addWidget(self.count)
        self.actions_row.addWidget(self.common, 1)
        self.actions_row.addStretch(0)  # takes the room while `common` is hidden
        # Row actions live in the row's context menu and on keys; the bar keeps entering
        # by hand and a filter, so nothing in it stands grey most of the time.
        for button in (self.edit_measurement, self.delete_measurement, self.add_photo):
            button.hide()
        self.move_action = QAction(tr("Move to …"), self)
        self.move_action.triggered.connect(self._move_to)
        self.table.itemSelectionChanged.connect(self._update_move)
        self.editor.movable = True
        self.editor.place.move_requested.connect(self._move_to)
        self.editor.place.chosen.connect(self.place_requested)
        # Narrows the table to what failed; on show only while the campaign has defects.
        self.defects_button = QPushButton(tr("Defects only"), checkable=True)
        self.defects_button.setToolTip(tr("Shows only the measurements that failed."))
        self.defects_button.toggled.connect(lambda _: self.refresh())
        self.defects_button.hide()
        self.actions_row.addWidget(self.defects_button)
        self.find = QLineEdit(placeholderText=tr("Filter readings …"))
        self.find.setClearButtonEnabled(True)
        self.find.setFixedWidth(FIND_WIDTH)
        self.find.setFixedHeight(control_height())
        self._typing = QTimer(self, singleShot=True, interval=250)
        self._typing.timeout.connect(self.refresh)
        self.find.textChanged.connect(lambda: self._typing.start())
        self.actions_row.addWidget(self.find)
        self.bar = Strip(self.actions_row)
        self.bar.setMinimumHeight(control_height() + 2 * UNIT + LINE)
        self.table.setFrameShape(QFrame.Shape.NoFrame)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.bar)
        layout.addWidget(self.table, 1)
        # Rows are dragged onto the structure to book them there; several at once.
        self.table.setDragEnabled(True)
        self.table.setDragDropMode(QAbstractItemView.DragDropMode.DragOnly)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.refresh()

    def show_defects(self, count: int) -> None:
        """The button to narrow the table is there while there is something to narrow to."""
        self.defects_button.setVisible(count > 0 or self.defects_button.isChecked())

    def narrow_to_defects(self) -> None:
        """Only what failed, the runs it lies in unfolded, the first defect chosen."""
        self.defects_button.setChecked(True)
        failed = self.app.db.query(
            "SELECT id, run_id FROM measurements WHERE campaign_id=? AND verdict=?"
            " ORDER BY local_time, id", self.campaign_id, Verdict.FAILED.value)
        self.open_runs |= {row["run_id"] for row in failed if row["run_id"] is not None}
        self.refresh()
        if failed:
            self.select_measurement(failed[0]["id"])

    def show_campaign(self, campaign_id: int) -> None:
        if campaign_id != self.campaign_id:
            for control in (self.find, self.defects_button):
                control.blockSignals(True)
            self.find.clear()  # a filter belongs to the campaign it was typed for
            self.defects_button.setChecked(False)
            for control in (self.find, self.defects_button):
                control.blockSignals(False)
        self.campaign_id = campaign_id
        self.point_id, self.unplaced, self.of_list = None, False, {}
        self.refresh()

    def show_point(self, asset_id: int | None) -> None:
        self.point_id, self.unplaced, self.of_list = asset_id, False, {}
        self.refresh()

    def show_unplaced(self) -> None:
        self.point_id, self.unplaced, self.of_list = None, True, {}
        self.refresh()

    def show_list(self, step_ids: tuple[int, ...], asset_id: int) -> None:
        """What a test plan has booked at one element."""
        self.point_id, self.unplaced = None, False
        self.of_list = {"step_ids": step_ids, "at_id": asset_id}
        self.refresh()

    def show_step(self, step_id: int | None) -> None:
        self.step_id = step_id

    def select_measurement(self, measurement_id: int) -> None:
        """A step of a folded run opens the run first, so the step can be seen."""
        row = row_of(self.table, measurement_id)
        if row < 0:
            found = self.app.db.one("SELECT run_id FROM measurements WHERE id=?", measurement_id)
            if found and found["run_id"] is not None and found["run_id"] not in self.open_runs:
                self.toggle_run(found["run_id"])
                row = row_of(self.table, measurement_id)
        if row >= 0:
            self.table.selectRow(row)
            self.table.scrollToItem(self.table.item(row, 0))

    def show_newest(self) -> None:
        """A reading just came in: this is the one to look at, unless one is being corrected."""
        if self.table.rowCount() and not self.editor.dirty:
            # Wherever the sorting put it, the newest reading has the highest number.
            row = max(range(self.table.rowCount()),
                      key=lambda row: self.table.item(row, 0).data(ROW_ID) or -1)
            self.table.selectRow(row)
            self.table.scrollToItem(self.table.item(row, 0))

    def current_filter(self) -> MeasurementFilter | None:
        if self.campaign_id is None:
            return None
        return MeasurementFilter(
            text=self.find.text().strip(),
            campaign_id=self.campaign_id, point_id=self.point_id, unplaced=self.unplaced,
            **self.of_list,
            verdict=Verdict.FAILED.value if self.defects_button.isChecked() else None,
        )

    def _show_detail(self) -> None:
        super()._show_detail()
        self._show_point_or_measurement()
        current = self.table.currentItem()
        run = self.table.item(current.row(), 0).data(RUN_ID) if current else None
        name = self.app.service.run(run)["name"] if run is not None else ""
        chosen = self.editor.row is not None or self.current_point() is not None
        self.detail_shown.emit(chosen, self.gallery.count(), name)

    def _move_common_to_head(self, day: str, area: str) -> None:
        super()._move_common_to_head(day, area)
        self.common.setToolTip(self.common.text())
        # It follows the number of rows in one line.
        self.common.setText("·&nbsp; " + self.common.text())

    def _update_actions(self, row) -> None:
        super()._update_actions(row)
        campaign = self.app.service.campaign(self.campaign_id) if self.campaign_id else None
        is_open = bool(campaign) and campaign["status"] == "open"
        self.manual_action.setEnabled(is_open)
        self._update_move()
        self.manual_button.setVisible(is_open)

    def _update_move(self) -> None:
        campaign = self.app.service.campaign(self.campaign_id) if self.campaign_id else None
        is_open = bool(campaign) and campaign["status"] == "open"
        self.move_action.setEnabled(is_open and bool(selected_ids(self.table)))

    def _menu_actions(self) -> tuple:
        taken = (self.plan_action, None) if self.menu_run is not None else ()
        return (self.details_action, None, *taken, *self.point_actions(), self.edit_action,
                *self.path_actions(), self.photo_action, self.move_action, None,
                self.delete_action)

    def _many_actions(self) -> tuple:
        return (self.move_action, *self.path_actions(), None, self.delete_action)

    def _move_to(self) -> None:
        ids = selected_ids(self.table)
        root = self.app.service.campaign(self.campaign_id)["asset_id"]
        current = self.app.db.one("SELECT asset_id FROM measurements WHERE id=?", ids[0])
        overlay = MoveOverlay(self.app, root, len(ids), current["asset_id"], self)
        if overlay.exec():
            self.app.service.move_measurements(ids, overlay.chosen())
            self._after_change()

    def _place_path(self) -> str:
        root = self.app.service.campaign(self.campaign_id)["asset_id"]
        return self.app.service.place_path(self.point_id, root)

    def _enter_by_hand(self) -> None:
        dialog = MeasurementOverlay(self)
        if self.point_id is not None:
            dialog.location.setText(self._place_path())
        if dialog.exec():
            self.app.service.add_measurement(
                self.campaign_id, dialog.function.currentData(), dialog.values(),
                dialog.taken_at(), Verdict(dialog.verdict.currentData()),
                dialog.comment.toPlainText().strip(),
                dialog.location.text().strip(),
                step_id=self.step_id if self.in_plan else None,
                asset_id=self.point_id,
            )
            self._after_change()

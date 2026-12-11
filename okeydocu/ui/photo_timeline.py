# OkeyDocu - okeydocu/ui/photo_timeline.py
# Assign photos to measurements like clips in a video editor: two tracks on one time axis.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from datetime import datetime
from typing import Callable

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QStyle,
    QToolButton,
)

from ..l10n import N_, tr
from ..store import CampaignClosed
from .board import UNIT
from .common import AppContext, function_short, show_error
from .framed import TEXT, Framed
from .photo_overlays import TimelineAsking
from .photo_shared import shared_thumbs
from .photo_timeline_data import TimelineData
from .photo_timeline_model import default_gap_seconds, shift_text
from .photo_timeline_scroll import TimelineScroll
from .photo_timeline_view import WIDEST_RATIO, TrackView

NO_TIME = N_("This photo has no time taken. Please drag it onto a measurement.")
PICK_A_PHOTO = N_("First click a photo that is not pinned: the gap appears right before it.")
CLOSED = N_("The campaign is ended, photos can no longer be changed.")


class PhotoTimeline(TimelineAsking, Framed):
    """The track of measurements above the track of photos. Hint line below. A block of its
    own in a closed frame."""

    changed = Signal()
    measurement_chosen = Signal(int)
    close_requested = Signal()

    def __init__(self, app: AppContext):
        super().__init__()
        self.app = app
        self.campaign_id: int | None = None
        self.locked = False  # asked for by the window, on top of the campaign's own status
        self.closed = False
        self.rows: dict[int, object] = {}
        self.view = TrackView(shared_thumbs())
        self.view.describe = self._describe
        self.fit_button = self._button(tr("Fit"), tr("Fit everything into the width"),
                                       self.view.fit)
        self.gap_button = self._button(
            tr("Insert gap"), tr("Insert a gap before the chosen photo"), self._gap_at_selection
        )
        self.start_button = self._button(
            tr("Set start …"), tr("Enter the exact time of the first photo"), self._ask_start
        )
        self.scroll = TimelineScroll(self.view, WIDEST_RATIO)
        self.close_button = self._button(
            tr("Close"), tr("Hide the timeline; “Assign photos” above shows it again"),
            self.close_requested.emit,
        )
        closing = self.style().standardIcon(QStyle.StandardPixmap.SP_TitleBarCloseButton)
        self.close_button.setIcon(QIcon.fromTheme("window-close", closing))
        self.close_button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.shift_label = QLabel()
        self.hint_label = QLabel()
        self.hint_label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        bar = QHBoxLayout()
        bar.setContentsMargins(0, 0, 0, 0)
        bar.setSpacing(2 * UNIT)
        self.hint_label.setIndent(TEXT)
        for button in (self.fit_button, self.gap_button, self.start_button):
            bar.addWidget(button)
        bar.addStretch(1)
        bar.addWidget(self.shift_label)
        bar.addWidget(self.close_button)
        column = self.box
        column.addLayout(bar)
        column.addWidget(self.view, 1)
        column.addWidget(self.scroll)
        column.addWidget(self.hint_label)
        view = self.view
        view.hint.connect(self.hint_label.setText)
        view.shift_moved.connect(self._show_shift)
        view.shift_done.connect(self._shift)
        view.pin_done.connect(self._pin)
        view.photo_returned.connect(self._carried_to_strip)
        view.gap_resized.connect(self._resize_gap)
        view.gap_closed.connect(lambda gap: self._write(self.app.service.remove_photo_gap, gap))
        view.mark_clicked.connect(self.measurement_chosen)
        view.photo_opened.connect(self.open_photo)
        view.delete_pressed.connect(self._stack_selected)
        view.menu_wanted.connect(self._open_menu)
        self.hint_label.setText(view.mouse.idle_hint())

    @staticmethod
    def _button(text: str, tip: str, action: Callable[[], None]) -> QToolButton:
        button = QToolButton(text=text, toolTip=tip, autoRaise=True)
        button.clicked.connect(lambda: action())
        return button

    # Public --------------------------------------------------------------

    def show_campaign(self, campaign_id: int) -> None:
        self.campaign_id = campaign_id
        self.view.selected = self.view.chosen_mark = None
        self.refresh()
        self.view.fit()

    def refresh(self) -> None:
        """Read everything again. The zoom stays, so the place of the work stays in view."""
        if self.campaign_id is None:
            return
        service = self.app.service
        campaign = service.campaign(self.campaign_id)
        measurements = service.measurements(self.campaign_id)
        self.rows = {row["id"]: row for row in measurements}
        data = TimelineData.from_rows(
            measurements, service.photos(self.campaign_id), service.photo_gaps(self.campaign_id),
            campaign["photo_shift_s"], function_short,
        )
        paths = {p.id: service.photo_path(self.campaign_id, p.file_name) for p in data.photos}
        self.closed = campaign["status"] != "open"
        self.view.show_data(data, paths)
        self._apply_lock()
        self._show_shift(data.shift)

    def set_read_only(self, read_only: bool) -> None:
        self.locked = read_only
        self._apply_lock()

    def select_measurement(self, measurement_id: int | None) -> None:
        """Show the links of a measurement chosen elsewhere, for example in the table, and
        go to its first photo: chosen, and in the middle of the tracks while they are in
        view. A measurement that is chosen already moves nothing, so a click on its mark
        or a table read again leaves the tracks where they are."""
        view = self.view
        again = measurement_id == view.chosen_mark
        view.choose_mark(measurement_id)
        photo = view.data.first_photo_of(measurement_id)
        if again or photo is None:
            return
        if self.isVisible():
            view.centre_on(photo)
        else:
            view.set_selected(photo)

    @property
    def read_only(self) -> bool:
        return self.locked or self.closed

    def _apply_lock(self) -> None:
        self.view.set_read_only(self.read_only)
        self.gap_button.setEnabled(not self.read_only)
        self.start_button.setEnabled(not self.read_only)
        self.hint_label.setText(self.view.mouse.idle_hint())

    def _show_shift(self, seconds: float) -> None:
        self.shift_label.setText(shift_text(seconds))

    # Changing data --------------------------------------------------------

    def _write(self, work: Callable, *arguments) -> None:
        if self.read_only:
            return
        try:
            work(*arguments)
        except CampaignClosed:
            self.refresh()
            show_error(self, tr(CLOSED))
            return
        self.refresh()
        self.changed.emit()

    def _shift(self, seconds: float) -> None:
        self._write(self.app.service.set_photo_shift, self.campaign_id, seconds)

    def _pin(self, photo_id: int, measurement_id: int) -> None:
        self._write(self.app.service.pin_photo, photo_id, measurement_id)

    def _carried_to_strip(self, photo_id: int) -> None:
        rows = self.app.service.photos(self.campaign_id)
        row = next((known for known in rows if known["id"] == photo_id), None)
        if row is None or not row["taken_at"]:
            self.hint_label.setText(tr(NO_TIME))
        elif row["placement"] != "timeline":
            self._write(self.app.service.return_to_timeline, photo_id)

    def _add_gap(self, at: datetime) -> None:
        seconds = default_gap_seconds(self.view.axis.px_per_s)
        self._write(self.app.service.add_photo_gap, self.campaign_id, at, seconds)

    def _gap_at_selection(self) -> None:
        photo = self.view.data.photo(self.view.selected) if self.view.selected else None
        if photo is None or not photo.follows_time:
            self.hint_label.setText(tr(PICK_A_PHOTO))
        else:
            self._add_gap(photo.taken)

    def _resize_gap(self, gap_id: int, seconds: float) -> None:
        self._write(self.app.service.resize_photo_gap, gap_id, seconds)

    def _stack_selected(self) -> None:
        if self.view.selected is not None:
            self._write(self.app.service.stack_photo, self.view.selected)

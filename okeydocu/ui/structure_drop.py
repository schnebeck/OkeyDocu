# OkeyDocu - okeydocu/ui/structure_drop.py
# Dropping onto the structure tree: elements move, measurements are booked, photos are laid.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QMimeData, Qt, QTimer
from PySide6.QtWidgets import QAbstractItemView

from ..campaign.attachments import ATTACHMENT_KINDS
from .common import ROW_ID, selected_ids
from .photo_shared import PHOTO_MIME, dropped_photo
from .photo_to_place import place_photo

Position = QAbstractItemView.DropIndicatorPosition
UNPLACED = -1  # the item for measurements booked onto no element
LIST = -2  # an item for a test plan of the campaign, below the element its entries are at
REPORT = -3  # an item for a filed report of the campaign, at the foot of the installation


def is_element(row_id) -> bool:
    """Whether an item of the tree stands for an element of the structure."""
    return row_id is not None and row_id >= 0
FILES_MIME = "text/uri-list"


def dropped_files(mime: QMimeData) -> list[Path]:
    """The pictures and PDFs among the local files a drop carries."""
    paths = [Path(url.toLocalFile()) for url in mime.urls() if url.isLocalFile()]
    return [path for path in paths if path.suffix.lower() in ATTACHMENT_KINDS]


class StructureDrop:
    """Drag and drop of the structure tree; the tree supplies items, selection and `_apply`."""

    def mimeTypes(self) -> list[str]:
        """A photo and a file count as droppable, so the tree marks the element they are
        carried over."""
        return [*super().mimeTypes(), PHOTO_MIME, FILES_MIME]

    def _carries(self, event) -> bool:
        """Something for an open campaign: rows of its table, one of its photos, or pictures
        and PDFs from outside that are to lie at an element."""
        return self.bookable and (event.source() is self.measurement_source
                                  or dropped_photo(event.mimeData()) is not None
                                  or bool(dropped_files(event.mimeData())))

    def dragEnterEvent(self, event) -> None:
        if event.source() is self or self._carries(event):
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event) -> None:
        super().dragMoveEvent(event)
        target = self.itemAt(event.position().toPoint())
        valid = target is not None and is_element(target.data(0, ROW_ID))
        if target is None and event.source() is self and self.customer_id is not None:
            valid = True  # onto the empty area: to the top of the customer
        elif valid and event.source() is self:
            valid = target.data(0, ROW_ID) not in self.selected_ids()
        event.setAccepted(valid)

    def dropEvent(self, event) -> None:
        target = self.itemAt(event.position().toPoint())
        to_top = target is None and event.source() is self and self.customer_id is not None
        if not to_top and (target is None or not is_element(target.data(0, ROW_ID))):
            event.ignore()
            return
        target_id = None if to_top else target.data(0, ROW_ID)
        photo = dropped_photo(event.mimeData())
        if photo is not None:
            # Once the drag is over: laying it there may ask a question first.
            QTimer.singleShot(0, lambda: self._apply(
                lambda: place_photo(self, self.app.service, photo, target_id)))
            event.setDropAction(Qt.DropAction.MoveAction)
            event.accept()
            return
        files = dropped_files(event.mimeData())
        if files and event.source() is not self and self.campaign_id is not None:
            self._apply(lambda: [self.app.service.add_attachment(
                self.campaign_id, path, asset_id=target_id) for path in files])
            event.setDropAction(Qt.DropAction.CopyAction)
            event.accept()
            return
        moved = self.chosen_list() if event.source() is self else None
        if moved is not None:
            if self.bookable and target_id not in (None, moved.asset_id):
                self._apply(lambda: self.app.service.move_list(
                    self.campaign_id, moved.block, moved.asset_id, target_id))
        elif event.source() is self and self._loose_dragged():
            if self.bookable and target_id is not None:
                ids = self.app.service.unplaced_measurements(self.campaign_id)
                self._apply(lambda: self.app.service.move_measurements(ids, target_id))
        elif event.source() is self:
            moving = [i for i in self.selected_ids() if i != self.root_id]
            beside = self._beside(target_id)
            if beside is None:
                self._apply(lambda: [self.app.service.move_element(i, target_id) for i in moving])
            else:
                self._apply(lambda: self._place(moving, target_id, beside))
        else:
            ids = selected_ids(self.measurement_source)
            self._apply(lambda: self.app.service.move_measurements(ids, target_id))
        # Copy, not move: the views rebuild from the database, nothing is to be removed.
        event.setDropAction(Qt.DropAction.CopyAction)
        event.accept()

    def _loose_dragged(self) -> bool:
        """The row of what has no location is dragged, and no element with it: all its
        measurements go to the element it is dropped on."""
        chosen = [item.data(0, ROW_ID) for item in self.selectedItems()]
        return chosen == [UNPLACED]

    def _beside(self, target_id) -> bool | None:
        """Dropped on the line above or below an element: True after it, False before it;
        None dropped onto it. The installation a campaign shows has nothing beside it."""
        where = self.dropIndicatorPosition()
        if target_id is None or target_id == self.root_id or \
                where not in (Position.AboveItem, Position.BelowItem):
            return None
        return where == Position.BelowItem

    def _place(self, moving: list[int], target_id: int, after: bool) -> None:
        """The dragged elements keep their order among themselves."""
        for asset_id in reversed(moving) if after else moving:
            self.app.service.place_element(asset_id, target_id, after)

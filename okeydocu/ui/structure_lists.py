# OkeyDocu - okeydocu/ui/structure_lists.py
# The rows of the structure tree that are no elements: test plans and what has no location.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A test plan of the campaign stands below the element its entries are booked at, after the
elements there, with the number of those entries. It belongs to the campaign, not to the
installation: it is chosen to see its entries, dragged onto another element to move them, and
removed with them. What is booked onto no element stands in a row of its own at the foot."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QTreeWidgetItem

from ..campaign.list_places import ListAt
from ..l10n import tr
from .common import ROW_ID
from .kind_catalog import LIST_ICON, UNPLACED_ICON, element_icon
from .structure_drop import LIST, UNPLACED

AT = Qt.ItemDataRole.UserRole + 30  # the ListAt of a row that stands for a test plan
RIGHT = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter


class StructureLists:
    """Rows of the tree beside its elements; the tree supplies `items`, `bookable` and
    `lists_shown`."""

    def _row(self, title: str, count: int, icon: str, row_id: int, tip: str,
             drag_tip: str) -> QTreeWidgetItem:
        item = QTreeWidgetItem([title, str(count) if count else ""])
        item.setIcon(0, element_icon(icon))
        item.setData(0, ROW_ID, row_id)
        item.setTextAlignment(1, RIGHT)
        flags = Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable
        if self.bookable:  # the row takes its measurements along
            tip += " " + drag_tip
            flags |= Qt.ItemFlag.ItemIsDragEnabled
        item.setToolTip(0, tip)
        item.setFlags(flags)
        return item

    def _add_lists(self) -> None:
        if not self.lists_shown or self.campaign_id is None:
            return
        for found in self.app.service.lists_at(self.campaign_id):
            parent = self.items.get(found.asset_id)
            if parent is None:
                continue
            item = self._row(found.block.title, found.count, LIST_ICON, LIST,
                             found.block.title + "\n" + tr("Test plan of this campaign."),
                             tr("Drag it onto an element to book its entries there."))
            item.setData(0, AT, found)
            parent.addChild(item)

    def _add_loose(self, count: int) -> None:
        if count:
            self.addTopLevelItem(self._row(
                tr("No location"), count, UNPLACED_ICON, UNPLACED,
                tr("Measurements booked onto no element."),
                tr("Drag this row onto an element to book them all there.")))

    def chosen_list(self) -> ListAt | None:
        """The test plan whose row is the only one selected."""
        selected = self.selectedItems()
        return selected[0].data(0, AT) if len(selected) == 1 else None

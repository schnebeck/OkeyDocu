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
removed with them. The reports filed for the campaign stand at the foot of the installation
they speak of, the latest first; a double-click or the menu opens one. What is booked onto no
element stands in a row of its own at the foot of the tree."""

from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QMenu, QTreeWidgetItem

from ..campaign.list_places import ListAt
from ..l10n import moment, tr
from .common import ROW_ID
from .kind_catalog import LIST_ICON, REPORT_ICON, UNPLACED_ICON, element_icon
from .structure_drop import LIST, REPORT, UNPLACED

AT = Qt.ItemDataRole.UserRole + 30  # the ListAt of a row that stands for a test plan
FILED = Qt.ItemDataRole.UserRole + 31  # the id of the report a row stands for
RIGHT = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter


class StructureLists:
    """Rows of the tree beside its elements; the tree supplies `items`, `bookable` and
    `lists_shown`."""

    def _row(self, title: str, count: int, icon: str, row_id: int, tip: str,
             drag_tip: str = "") -> QTreeWidgetItem:
        item = QTreeWidgetItem([title, str(count) if count else ""])
        item.setIcon(0, element_icon(icon))
        item.setData(0, ROW_ID, row_id)
        item.setTextAlignment(1, RIGHT)
        flags = Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable
        if self.bookable and drag_tip:  # the row takes its measurements along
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

    def _add_reports(self) -> None:
        top = self.items.get(self.root_id)
        if not self.lists_shown or self.campaign_id is None or top is None:
            return
        for report in self.app.archive.reports(self.campaign_id):
            made = moment(datetime.fromisoformat(report["created_at"]))
            signed = " \u00b7 " + tr("signed") if report["signed_by"] else ""
            tip = f"{report['template_name']}{signed}\n" + tr("Double-click opens the report")
            item = self._row(tr("Report of {moment}", moment=made), 0, REPORT_ICON, REPORT, tip)
            item.setData(0, FILED, report["id"])
            top.addChild(item)

    def chosen_report(self) -> int | None:
        """The report whose row is the only one selected."""
        selected = self.selectedItems()
        return selected[0].data(0, FILED) if len(selected) == 1 else None

    def report_menu(self) -> QMenu:
        report_id = self.chosen_report()
        menu = QMenu(self)
        menu.addAction(QIcon.fromTheme("document-open"), tr("Open"),
                       lambda: self.report_opened.emit(report_id))
        menu.addAction(QIcon.fromTheme("document-save-as"), tr("Save as \u2026"),
                       lambda: self.report_saved.emit(report_id))
        return menu

    def _open_row(self, item: QTreeWidgetItem) -> None:
        if item.data(0, ROW_ID) == REPORT:
            self.report_opened.emit(item.data(0, FILED))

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

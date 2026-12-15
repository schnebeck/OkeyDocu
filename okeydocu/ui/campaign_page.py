# OkeyDocu - okeydocu/ui/campaign_page.py
# The workspace: every campaign on the left, the chosen one in the middle, its context on the right.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QSpacerItem, QStackedWidget, QVBoxLayout, QWidget

from ..l10n import tr
from .board import EDGE, Board, GutterSplitter
from .campaign_actions import CampaignActions
from .campaign_checks import CampaignChecks
from .campaign_confirm import CampaignConfirm
from .campaign_detail import CampaignDetail
from .campaign_display import CampaignDisplay
from .campaign_edge import CampaignEdge
from .campaign_guide import CampaignGuide
from .campaign_header import CampaignHeader
from .campaign_list import CampaignList
from .campaign_photos import CampaignPhotos
from .campaign_places import CampaignPlaces
from .campaign_plans import CampaignPlans
from .campaign_reports import CampaignReports
from .campaign_status import CampaignStatus
from .campaign_templates import CampaignTemplates
from .campaign_values import CampaignValues
from .campaign_views import FreeRunView
from .closing_row import ClosingRow
from .common import AppContext
from .dashboard import Dashboard
from .guided import GuidedPage
from .instrument_control import InstrumentControl
from .live_session import LiveSession
from .photo_tabs import PhotoTabs
from .side_panel import SidePanel
from .place_panel import PlacePanel
from .structure_panel import StructurePanel


class CampaignPage(CampaignDisplay, CampaignStatus, CampaignEdge, CampaignActions,
                   CampaignConfirm, CampaignPhotos, CampaignDetail, CampaignPlaces,
                   CampaignPlans, CampaignChecks, CampaignGuide, CampaignTemplates, QWidget):
    """Choosing a campaign only shows it. The instrument stays with the one measuring."""

    changed = Signal()
    report_requested = Signal(int)
    master_data_requested = Signal()
    page_requested = Signal(str)

    def __init__(self, app: AppContext):
        super().__init__()
        self.app = app
        self.campaign_id: int | None = None  # the one on screen
        self.live_id: int | None = None  # the one the instrument measures for
        self.session: LiveSession | None = None
        self.instrument = InstrumentControl(app, self)

        self.list = CampaignList(app)
        self.home = Dashboard(app)
        self.header = CampaignHeader()
        self.guided = GuidedPage(app, self.instrument)
        self.values = CampaignValues(app)
        self.free = FreeRunView(app, self.values.manual_button)
        self.closing = ClosingRow()
        self._build_status()
        self.notice.linkActivated.connect(lambda _: self.open_newest_report())

        self.structure_panel = StructurePanel(app)
        self.structure = self.structure_panel.tree
        self.structure.measurement_source = self.values.table
        self.structure.lists_shown = True
        self.place_targets: dict[int, int | None] = {}  # where new readings of a campaign go
        self.reports = CampaignReports(app)
        self.side = SidePanel()
        self.place = PlacePanel(app)
        self.place_files = self.place.files
        self._build_plans()
        self.task_section = self.side.add(tr("Measuring task"), self.task_panel, grows=False)
        self._build_task_actions()
        self.asset_section = self.side.add(tr("Location"), self.place, grows=False)
        self.loose_section = self.side.add(tr("Without a step"), self.guided.open_box)
        self.detail_section = self.side.add(tr("Measurement"), self.values.detail, grows=False)
        self.readings_section = self.side.add(tr("Readings"), self.values.readings, grows=False)
        self.files_section = self.side.add(tr("Attachments of the measurement"), self.values.files,
                                           grows=False)
        self._build_photos()
        self.photo_tabs = PhotoTabs(self.values.gallery, self.stack)
        self.photo_section = self.side.add(tr("Photos"), self.photo_tabs)
        self._build_photo_actions()
        self.report_section = self.side.add(tr("Reports"), self.reports)
        # Until a campaign needs them. Shown, they would count towards the minimum window size.
        for section in (self.task_section, self.loose_section, self.readings_section,
                        self.files_section, self.report_section):
            section.hide()

        self.work = GutterSplitter(Qt.Orientation.Vertical, objectName="campaign-panes")
        # The structure and what was measured on it, side by side like folders and files.
        self.board = Board("campaign-board", self.structure_panel, self.values, top=False)
        self.board.splitter.setStretchFactor(1, 1)
        self.board.splitter.setSizes([320, 900])
        self.work.addWidget(self.board)
        self.work.addWidget(self.timeline)
        self.work.setStretchFactor(0, 1)
        self.work.setStretchFactor(1, 0)
        self.work.setSizes([760, 206])
        # A plan being run takes the place of structure and table.
        self.middle = QStackedWidget()
        self.middle.addWidget(self.work)
        self.middle.addWidget(self.plan_run)
        centre = QWidget()
        centre_layout = QVBoxLayout(centre)
        centre_layout.setContentsMargins(0, 0, 0, 0)
        # Below the head, the row measuring starts from, the board and the row that ends
        # the campaign are the rows of one table.
        centre_layout.setSpacing(0)
        centre_layout.addWidget(self.header)
        centre_layout.addWidget(self.free)
        centre_layout.addWidget(self.middle, 1)
        self.closing_gap = QSpacerItem(0, 0)
        centre_layout.addItem(self.closing_gap)
        centre_layout.addWidget(self.closing)
        self.running = GutterSplitter(objectName="campaign")
        self.running.addWidget(centre)
        self.running.addWidget(self.side)
        self.running.setStretchFactor(0, 1)
        self.running.setSizes([860, 280])
        self.pages = QStackedWidget()
        self.pages.addWidget(self.home)
        self.pages.addWidget(self.running)
        self.splitter = GutterSplitter(objectName="campaigns")
        self.splitter.addWidget(self.list)
        self.splitter.addWidget(self.pages)
        self.splitter.setStretchFactor(1, 1)
        self.splitter.setSizes([230, 1130])
        layout = QVBoxLayout(self)
        layout.setContentsMargins(EDGE, EDGE, EDGE, EDGE // 2)
        layout.addWidget(self.splitter)
        self._build_edge()

        self._build_actions()

        self.list.new_button.clicked.connect(self.new_campaign)
        self.list.home_requested.connect(self.show_home)
        self.list.chosen.connect(self.show_campaign)
        self.list.resume_requested.connect(self._resume_from_list)
        self.home.start_requested.connect(self.new_campaign)
        self.home.master_data_requested.connect(self.master_data_requested)
        self.home.page_requested.connect(self.page_requested)
        self.home.campaign_requested.connect(self._from_home)
        self.home.due_requested.connect(self.new_campaign)
        self.header.home_requested.connect(self.show_home)
        self.list.menu_requested.connect(self._campaign_menu)
        self.free.resume_button.clicked.connect(self.resume)
        self.free.pause_button.clicked.connect(self.pause)
        self.closing.check_requested.connect(self._follow_check)
        self.closing.result_button.clicked.connect(self.show_noise_result)
        self.closing.finish_button.clicked.connect(self.finish)
        self.closing.delete_button.clicked.connect(self.delete_campaign)
        self.closing.draft_button.clicked.connect(self.show_draft)
        self.closing.report_button.clicked.connect(self.make_report)
        self.structure.chosen.connect(self._place_chosen)
        self.structure.changed.connect(self._data_changed)
        self.structure.list_removal.connect(self.remove_plan)
        self.structure.report_opened.connect(self.reports.open_filed)
        self.structure.report_saved.connect(self.reports.save_filed)
        self.structure_panel.actions.properties_requested.connect(self._edit_element)
        self.place.properties_requested.connect(self._edit_element)
        self.place_files.changed.connect(self.changed)
        self.place_files.photo_taken.connect(self._photos_changed)
        self._connect_photos()
        self.free.starter.requested.connect(self.open_guide)
        self.guided.started.connect(self._started)
        self.guided.changed.connect(self._data_changed)
        self.guided.step_shown.connect(self.values.show_step)
        self.guided.guide_wanted.connect(self.guide_step)
        self.guided.offers_guides = True
        self.guided.loose_counted.connect(self._show_loose)
        self.values.changed.connect(self._data_changed)
        self.values.edit_requested.connect(self._show_editor)
        self.reports.changed.connect(self.changed)
        self._update()

    def refresh(self) -> None:
        """Something outside changed, such as the master data or a measurement."""
        self._refresh_home()
        self.list.refresh()
        if self.campaign_id is not None:
            self.show_campaign(self.campaign_id)
        self._update()

    def _show_editor(self) -> None:
        self.detail_section.toggle.setChecked(True)

    def _data_changed(self) -> None:
        if self.campaign_id is not None:
            self.list.update_campaign(self.campaign_id)
            self.values.refresh()
            self.guided.show_open()  # a measurement deleted or moved leaves that list too
            self._show_plans(self.app.service.campaign(self.campaign_id))  # their progress
            self._refresh_photos()
            self._refresh_structure()
        self._refresh_home()
        self._update()
        self.changed.emit()

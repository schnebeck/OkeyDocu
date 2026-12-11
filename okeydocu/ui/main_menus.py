# OkeyDocu - okeydocu/ui/main_menus.py
# The menus of the main window and its status bar.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import QWidget

from .. import APP_NAME
from ..l10n import tr
from .board import EDGE
from .company_form import CompanyForm
from .context_help import ContextHelp
from .data_backup import back_up, restore
from .instrument_documents_menu import ManualActions
from .instrument_menu import InstrumentMenu
from .language_choice import LanguageOverlay
from .measuring_cards_overlay import MeasuringCardsOverlay
from .status_segments import Segments
from .users import UsersOverlay


class MainMenus:
    """Menus name the work, and the same actions stand behind the buttons."""

    def _build_menus(self) -> None:
        campaign, values = self.campaign, self.campaign.values
        bar = self.menuBar()

        menu = bar.addMenu(tr("&Campaign"))
        campaign.new_action.setShortcut(QKeySequence.StandardKey.New)
        menu.addAction(campaign.new_action)
        menu.addAction(campaign.next_order_action)
        self.import_action = menu.addAction(tr("Import from IZYTRONIQ …"))
        self.import_action.triggered.connect(self._import_izytron)
        menu.addSeparator()
        menu.addAction(campaign.resume_action)
        menu.addAction(campaign.pause_action)
        menu.addSeparator()
        menu.addAction(campaign.edit_action)
        menu.addAction(campaign.tester_action)
        menu.addAction(campaign.tasks_action)
        menu.addAction(campaign.areas_action)
        menu.addAction(campaign.assign_action)
        menu.addAction(campaign.draft_action)
        menu.addAction(campaign.finish_action)
        campaign.report_action.setShortcut(QKeySequence.StandardKey.Print)
        menu.addAction(campaign.report_action)
        menu.addAction(campaign.template_action)
        menu.addSeparator()
        menu.addAction(campaign.delete_action)
        menu.addSeparator()
        self.quit_action = menu.addAction(tr("Quit {name}", name=APP_NAME))
        self.quit_action.setShortcut(QKeySequence.StandardKey.Quit)
        self.quit_action.triggered.connect(self.close)

        menu = bar.addMenu(tr("&Edit"))
        menu.addAction(values.manual_action)
        menu.addAction(values.edit_action)
        menu.addAction(values.delete_action)
        menu.addSeparator()
        menu.addAction(values.photo_action)
        menu.addAction(campaign.photos_action)

        menu = bar.addMenu(tr("&View"))
        campaign.home_action.setShortcut(QKeySequence("Alt+Home"))
        menu.addAction(campaign.home_action)
        menu.addSeparator()
        self.drawer_action = menu.addAction(tr("Campaign list"))
        self.drawer_action.setShortcut(QKeySequence("F9"))
        self.drawer_action.setToolTip(tr("Unfolds the list; so does the mouse at the left"
                                         " window edge"))
        self.drawer_action.triggered.connect(lambda: campaign.drawer.toggle("list"))
        self.setup_action = menu.addAction(tr("Campaign setup"))
        self.setup_action.setShortcut(QKeySequence("Shift+F9"))
        self.setup_action.setToolTip(tr("Unfolds how the campaign on screen is set up; so"
                                        " does its tab at the left window edge"))
        self.setup_action.triggered.connect(lambda: campaign.drawer.toggle("setup"))
        self.setup_action.setEnabled(False)
        campaign.rail.changed.connect(
            lambda: self.setup_action.setEnabled("setup" in campaign.rail.keys()))
        self.list_action = menu.addAction(tr("Pin campaign list"))
        self.list_action.setCheckable(True)
        self.list_action.toggled.connect(campaign.pin_list)
        self.list_action.toggled.connect(lambda pinned: self.drawer_action.setEnabled(not pinned))
        self.side_action = self._toggle(menu, tr("Side panel"), campaign.side)
        values.edit_requested.connect(lambda: self.side_action.setChecked(True))
        menu.addAction(campaign.timeline_action)

        menu = bar.addMenu(tr("&Instruments"))
        menu.setToolTipsVisible(True)
        self.instrument_menu = InstrumentMenu(menu, campaign, self._open_settings)
        self.instrument_action = self.instrument_menu.set_up_action

        # What is looked up in daily work, apart from what is set up once.
        menu = bar.addMenu(tr("&Data"))
        self.master_data_action = menu.addAction(tr("Master data …"))
        self.master_data_action.triggered.connect(lambda: self.open_page(self.master_data))
        self.archive_action = menu.addAction(tr("Report archive …"))
        self.archive_action.triggered.connect(lambda: self.open_page(self.reports))
        menu.addSeparator()
        self.search_action = menu.addAction(tr("Search all readings …"))
        self.search_action.setShortcut(QKeySequence.StandardKey.Find)
        self.search_action.triggered.connect(lambda: self.open_page(self.measurements))
        menu.addSeparator()
        self.backup_action = menu.addAction(tr("Back up data \u2026"))
        self.backup_action.triggered.connect(lambda: back_up(self, self.app))
        self.restore_action = menu.addAction(tr("Restore data \u2026"))
        self.restore_action.triggered.connect(lambda: restore(self, self.app))

        menu = bar.addMenu(tr("&Settings"))
        self.company_action = menu.addAction(tr("Company …"))
        self.company_action.triggered.connect(self._edit_company)
        self.users_action = menu.addAction(tr("Users …"))
        self.users_action.triggered.connect(lambda: UsersOverlay(self.app, self).exec())
        self.settings_action = menu.addAction(tr("Instruments …"))
        self.settings_action.triggered.connect(self._open_settings)
        self.plans_action = menu.addAction(tr("Test plans …"))
        self.plans_action.triggered.connect(lambda: self.open_page(self.plan_editor))
        self.templates_action = menu.addAction(tr("Report templates …"))
        self.templates_action.triggered.connect(lambda: self.open_page(self.templates))
        self.kinds_action = menu.addAction(tr("Structure kinds …"))
        self.kinds_action.triggered.connect(lambda: self.open_page(self.kinds))
        self.choice_lists_action = menu.addAction(tr("Choice lists …"))
        self.choice_lists_action.triggered.connect(lambda: self.open_page(self.choice_lists))
        self.sites_action = menu.addAction(tr("Measuring sites \u2026"))
        self.sites_action.triggered.connect(lambda: self.open_page(self.sites))
        menu.addSeparator()
        self.language_action = menu.addAction(tr("Language …"))
        self.language_action.triggered.connect(lambda: LanguageOverlay(self).exec())

        menu = bar.addMenu(tr("&Help"))
        self.context_help = ContextHelp(self)
        self.help_action = menu.addAction(tr("Help here"))
        self.help_action.setShortcut(QKeySequence.StandardKey.HelpContents)
        self.help_action.setShortcutContext(Qt.ShortcutContext.ApplicationShortcut)
        self.help_action.triggered.connect(self.context_help.toggle)
        self.cards_action = menu.addAction(tr("Measuring cards \u2026"))
        self.cards_action.triggered.connect(lambda: MeasuringCardsOverlay(self).exec())
        self.manuals = ManualActions(menu, self.instrument_menu.measured_with)
        menu.addSeparator()
        self.about_action = menu.addAction(tr("About {name}", name=APP_NAME))
        self.about_action.triggered.connect(self._about)

    def _edit_company(self) -> None:
        """The template page shows the firm in its preview, so it draws that again."""
        if CompanyForm(self.app, self).exec():
            self.templates.refresh_company()
            self.templates.preview()

    def _toggle(self, menu, text: str, panel: QWidget) -> QAction:
        action = menu.addAction(text)
        action.setCheckable(True)
        action.setChecked(True)
        action.toggled.connect(panel.setVisible)
        return action

    def _build_status_bar(self) -> None:
        bar = self.statusBar()
        bar.setContentsMargins(EDGE, 0, EDGE, 0)
        self.segments = Segments()
        for widget in (self.campaign.summary, self.campaign.role_state,
                       self.campaign.instrument_state, self.campaign.clock, self.campaign.hints):
            self.segments.add(widget)
        bar.addWidget(self.segments)
        bar.addPermanentWidget(self.campaign.proxy_note)
        bar.addPermanentWidget(self.campaign.notice)

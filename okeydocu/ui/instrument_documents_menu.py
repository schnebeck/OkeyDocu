# OkeyDocu - okeydocu/ui/instrument_documents_menu.py
# The documents of one instrument, opened, attached and removed from the instruments menu.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The documents of the instrument named in the head of the instruments menu: each opens in the
desktop's viewer. Below them a manual, a calibration certificate or another document is
attached, and one is taken off again. A manual stands with every instrument of its model."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtGui import QAction, QDesktopServices, QIcon
from PySide6.QtWidgets import QApplication, QMenu, QMessageBox

from ..devices import instrument_documents as store
from ..l10n import N_, stored_day, tr
from .file_dialogs import open_file

KIND_TEXT = {store.MANUAL: N_("Manual"), store.CALIBRATION: N_("Calibration certificate"),
             store.OTHER: N_("Document")}
ATTACH_TEXT = {store.MANUAL: N_("Attach manual \u2026"),
               store.CALIBRATION: N_("Attach calibration certificate \u2026"),
               store.OTHER: N_("Attach other document \u2026")}


def document_text(document: store.Document) -> str:
    added = stored_day(document.added_at) if document.added_at else ""
    return f"{tr(KIND_TEXT[document.kind])} \u2013 {document.original_name} ({added})"


class ManualActions:
    """In the help menu, the manuals of the instrument measured with, each opening in the
    desktop's viewer; nothing where none is attached."""

    def __init__(self, menu: QMenu, measured_with):
        self.menu, self.measured_with = menu, measured_with
        self.shown: list = []
        self.before = menu.addSeparator()
        menu.aboutToShow.connect(self._list)

    def _list(self) -> None:
        for action in self.shown:
            self.menu.removeAction(action)
        self.shown = []
        current = self.measured_with()
        who = current.identity if current is not None else None
        if who is None or not who.serial_no:
            return
        for document in store.documents(current.driver, who.serial_no):
            if document.kind != store.MANUAL:
                continue
            action = QAction(tr("Manual: {name}", name=document.original_name), self.menu)
            action.triggered.connect(lambda _=False, entry=document: open_document(entry))
            self.menu.insertAction(self.before, action)
            self.shown.append(action)


def open_document(document: store.Document) -> None:
    QDesktopServices.openUrl(QUrl.fromLocalFile(str(store.path_of(document))))


class DocumentsMenu(QMenu):
    def __init__(self, parent=None):
        super().__init__(tr("Documents"), parent)
        self.setToolTipsVisible(True)
        self.instrument: tuple[str, str] | None = None  # driver and serial number
        self.aboutToShow.connect(self._list)

    def show_instrument(self, driver: str | None, serial_no: str | None) -> None:
        self.instrument = (driver, serial_no) if driver and serial_no else None
        self.setEnabled(self.instrument is not None)
        count = len(store.documents(*self.instrument)) if self.instrument else 0
        self.setTitle(tr("Documents ({count})", count=count) if count else tr("Documents"))

    def _list(self) -> None:
        self.clear()
        if self.instrument is None:
            return
        kept = store.documents(*self.instrument)
        for document in kept:
            icon = QIcon.fromTheme("application-pdf" if document.file_name.endswith(".pdf")
                                   else "image-x-generic")
            action = self.addAction(icon, document_text(document))
            action.triggered.connect(lambda _=False, entry=document: self._open(entry))
        if not kept:
            self.addAction(tr("No documents yet")).setEnabled(False)
        self.addSeparator()
        for kind in store.KINDS:
            action = self.addAction(tr(ATTACH_TEXT[kind]))
            action.triggered.connect(lambda _=False, chosen=kind: self._attach(chosen))
        if kept:
            removing = self.addMenu(tr("Remove document"))
            for document in kept:
                action = removing.addAction(document_text(document))
                action.triggered.connect(lambda _=False, entry=document: self._remove(entry))

    def _open(self, document: store.Document) -> None:
        open_document(document)

    def _attach(self, kind: str) -> None:
        name = open_file(
            QApplication.activeWindow(), tr(ATTACH_TEXT[kind]).rstrip(" \u2026"), "",
            tr("PDF and images") + " (*.pdf *.jpg *.jpeg *.png)")
        if not name:
            return
        try:
            store.attach(*self.instrument, kind, Path(name))
        except store.DocumentError:
            QMessageBox.warning(QApplication.activeWindow(), tr("Documents"), tr(
                "{name} cannot be kept with the instrument: only PDF files and images.",
                name=Path(name).name))
        except OSError:
            QMessageBox.warning(QApplication.activeWindow(), tr("Documents"),
                                tr("{name} could not be read.", name=Path(name).name))
        self.show_instrument(*self.instrument)

    def _remove(self, document: store.Document) -> None:
        store.remove(document)
        self.show_instrument(*self.instrument)

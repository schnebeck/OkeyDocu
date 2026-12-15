# OkeyDocu - okeydocu/__main__.py
# Application entry point.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import os
import signal
import sys

from . import APP_NAME, TAGLINE
from .campaign.secret_key import SecretKeyStore
from .l10n import tr
from .campaign.service import CampaignService
from .paths import data_dir
from .reporting.archive import ReportArchive
from .running import DataInUse, start_again, working
from .reporting.template import SHIPPED, STANDARD, shipped_template_text
from .reporting.template_model import in_program_language
from .store import Database, SchemaMismatch


def build_context():
    from .ui.common import AppContext

    root = data_dir()
    db = Database(root / "okeydocu.sqlite")
    if not db.templates():
        for file, name in SHIPPED.items():
            db.save_template(tr(name), in_program_language(shipped_template_text(file)))
        db.set_default_template(tr(SHIPPED[STANDARD]))  # whatever the names sort like
    supply(db, root)
    service = CampaignService(db, root, SecretKeyStore())
    service.seed_plans()
    return AppContext(db, service, ReportArchive(service))


def supply(db, root) -> None:
    """Adds the kinds and templates a later version brings, each once: the settings of the
    data folder note what was offered, so one deleted afterwards stays deleted."""
    from PySide6.QtCore import QSettings

    from .reporting.template_loading import LATER
    from .store.supply import later_kinds, supply_kinds

    settings = QSettings(str(root / "settings.ini"), QSettings.Format.IniFormat)

    def noted(key: str) -> set[str]:
        return set(str(settings.value(key, "") or "").split()) - {""}

    supply_kinds(db, noted("supplied/kinds"))
    names = {row["name"] for row in db.templates()}
    for file in sorted(set(LATER) - noted("supplied/templates")):
        if tr(SHIPPED[file]) not in names:
            db.save_template(tr(SHIPPED[file]), in_program_language(shipped_template_text(file)))
    for key, offered in (("supplied/kinds", later_kinds()), ("supplied/templates", set(LATER))):
        if not offered <= noted(key):
            settings.setValue(key, " ".join(sorted(noted(key) | offered)))
    settings.sync()


def choose_language(application) -> None:
    """The language stored in the settings, or the system's. Qt's own words, such as the
    context menu of a text field, follow it, and so do numbers in spin boxes."""
    from PySide6.QtCore import QLibraryInfo, QLocale, QTranslator

    from .l10n import current, set_language
    from .ui.language_choice import chosen_language

    set_language(chosen_language())
    QLocale.setDefault(QLocale(current()))
    translator = QTranslator(application)
    folder = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
    if translator.load(f"qtbase_{current()}", folder):
        application.installTranslator(translator)


def program_icon():
    """The program's own picture, for the window manager and the task bar."""
    from importlib import resources

    from PySide6.QtGui import QIcon

    return QIcon(str(resources.files("okeydocu") / "data" / "icons" / "okeydocu.svg"))


def desktop_name() -> str:
    """The name of the desktop entry the windows belong to: inside a Flatpak that is the
    application id, which the sandbox names."""
    return os.environ.get("FLATPAK_ID") or "okeydocu"


def options(arguments: list[str]):
    """What the command line asks for beyond the options Qt takes."""
    import argparse

    from .testprojects import PROJECTS

    parser = argparse.ArgumentParser(prog="okeydocu", description=TAGLINE)
    parser.add_argument("--testproject", choices=PROJECTS, metavar="NAME",
                        help="work on invented data of its own, ready to play with: "
                             + ", ".join(PROJECTS))
    parser.add_argument("--fresh", action="store_true",
                        help="with --testproject: begin the test project anew")
    task = parser.add_mutually_exclusive_group()
    task.add_argument("--backup", nargs="?", const=".", metavar="TARGET",
                      help="write the database and every file it names into one ZIP file and"
                           " end; TARGET is that file or a folder to put it in, by default the"
                           " current folder")
    task.add_argument("--restore", metavar="FILE",
                      help="put the backup FILE in the place of the data and end; the data that"
                           " are there are set aside, and the program must not run meanwhile")
    return parser.parse_known_args(arguments)[0]


def main() -> int:
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QApplication, QMessageBox

    from . import testprojects
    from .ui.main_window import MainWindow

    asked = options(sys.argv[1:])
    if asked.testproject:  # before anything opens the database
        testprojects.enter(asked.testproject, asked.fresh)
    if asked.backup is not None or asked.restore:  # no window: a script takes path and status
        from .backup_command import run, run_restore

        return run(asked.backup) if asked.restore is None else run_restore(asked.restore)
    application = QApplication(sys.argv)
    application.setApplicationName(APP_NAME)
    application.setDesktopFileName(desktop_name())
    application.setWindowIcon(program_icon())
    # An orderly exit lets instrument drivers leave Push/Print. A signal that comes while the
    # program is still starting quits it as soon as the event loop runs.
    for number in (signal.SIGINT, signal.SIGTERM):
        signal.signal(number, lambda *_: QTimer.singleShot(0, application.quit))
    choose_language(application)
    try:
        application.working = working(data_dir())  # held until the program ends
        context = build_context()
    except (SchemaMismatch, DataInUse) as err:
        QMessageBox.critical(None, APP_NAME, str(err))
        return 1
    if asked.testproject:
        testprojects.prepare(context, asked.testproject)
    window = MainWindow(context)
    if asked.testproject:
        window.setWindowTitle(f"{APP_NAME} – {tr('Test project')} {asked.testproject}")
    window.show()
    # Python only sees a signal while it runs, hence the timer.
    heartbeat = QTimer(interval=250)
    heartbeat.timeout.connect(lambda: None)
    heartbeat.start()
    status = application.exec()
    if getattr(application, "again", False):  # a restore put other data in place
        start_again()
    return status


if __name__ == "__main__":
    sys.exit(main())

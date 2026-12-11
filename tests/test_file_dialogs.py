# OkeyDocu - tests/test_file_dialogs.py
# Dialogs for a file to read or to write: local, through a mount, or copied by a tool.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest
from PySide6.QtCore import QUrl
from PySide6.QtWidgets import QFileDialog

from okeydocu.ui import file_dialogs
from okeydocu.ui.file_dialogs import open_file, open_files, save_file

REMOTE = "sftp://files.example/shared/"


class Share:
    """Stands for the tool: what lies behind REMOTE is kept in a folder of the test."""

    def __init__(self, folder: Path):
        self.folder = folder
        self.calls: list[list[str]] = []
        self.fails = ""

    def local(self, url: str) -> Path:
        if url.startswith(REMOTE):
            return self.folder / url[len(REMOTE):]
        return Path(QUrl(url).toLocalFile())

    def run(self, command, **options):
        self.calls.append(command)
        assert options["timeout"] == file_dialogs.TRANSFER_TIMEOUT_S
        if self.fails:
            return SimpleNamespace(returncode=1, stderr=self.fails)
        source, target = command[-2:]
        self.local(target).write_bytes(self.local(source).read_bytes())
        return SimpleNamespace(returncode=0, stderr="")


@pytest.fixture
def share(tmp_path, monkeypatch, qapp):
    found = Share(tmp_path / "share")
    found.folder.mkdir()
    monkeypatch.setattr(file_dialogs, "remote_tool", lambda: "copy-tool")
    monkeypatch.setattr(file_dialogs.subprocess, "run", found.run)
    return found


@pytest.fixture
def said(monkeypatch):
    errors: list[str] = []
    monkeypatch.setattr(file_dialogs, "show_error", lambda parent, text: errors.append(text))
    return errors


def answer(monkeypatch, name: str, *urls: str) -> None:
    found = [QUrl(url) for url in urls]
    value = found if name.endswith("Urls") else (found[0] if found else QUrl())
    monkeypatch.setattr(QFileDialog, name, lambda *_: (value, ""))


def test_with_neither_way_the_dialog_asks_for_local_files(tmp_path, monkeypatch, qapp):
    plan = tmp_path / "plan.pdf"
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *_: (str(plan), ""))
    monkeypatch.setattr(QFileDialog, "getOpenFileNames", lambda *_: ([str(plan)], ""))
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *_: (str(plan), ""))
    assert open_file(None, "Open") == str(plan)
    assert open_files(None, "Open") == [str(plan)]
    assert save_file(None, "Save", "plan.pdf", "", lambda target: target.write_text("x"))
    assert plan.read_text() == "x"


def test_a_local_file_is_read_where_it_lies(share, tmp_path, monkeypatch):
    plan = tmp_path / "plan.pdf"
    plan.write_text("local")
    answer(monkeypatch, "getOpenFileUrl", QUrl.fromLocalFile(str(plan)).toString())
    assert open_file(None, "Open") == str(plan)
    assert share.calls == []


def test_a_file_at_a_remote_place_is_fetched_before_it_is_read(share, monkeypatch):
    (share.folder / "plate.png").write_text("far")
    (share.folder / "plan.pdf").write_text("away")
    answer(monkeypatch, "getOpenFileUrls", REMOTE + "plate.png", REMOTE + "plan.pdf")
    found = [Path(name) for name in open_files(None, "Open")]
    assert [path.name for path in found] == ["plate.png", "plan.pdf"]
    assert [path.read_text() for path in found] == ["far", "away"]
    assert share.calls[0][:4] == ["copy-tool", "--noninteractive", "--overwrite", "copy"]


def test_leaving_the_dialog_gives_no_file(share, monkeypatch):
    answer(monkeypatch, "getOpenFileUrl")
    answer(monkeypatch, "getOpenFileUrls")
    answer(monkeypatch, "getSaveFileUrl")
    assert open_file(None, "Open") == ""
    assert open_files(None, "Open") == []
    assert not save_file(None, "Save", "plan.pdf", "", lambda target: target.write_text("x"))
    assert share.calls == []


def test_a_file_saved_to_a_remote_place_is_written_locally_and_handed_over(share, monkeypatch):
    answer(monkeypatch, "getSaveFileUrl", REMOTE + "report.pdf")
    written = []

    def write(target: Path) -> None:
        written.append(target)
        target.write_text("report")

    assert save_file(None, "Save", "report.pdf", "PDF (*.pdf)", write)
    assert (share.folder / "report.pdf").read_text() == "report"
    assert written[0].name == "report.pdf" and not written[0].exists()  # the local copy is gone


def test_a_file_saved_locally_is_written_where_it_goes(share, tmp_path, monkeypatch):
    target = tmp_path / "report.pdf"
    answer(monkeypatch, "getSaveFileUrl", QUrl.fromLocalFile(str(target)).toString())
    assert save_file(None, "Save", "report.pdf", "", lambda path: path.write_text("here"))
    assert target.read_text() == "here" and share.calls == []


def test_a_transfer_that_fails_is_said_and_gives_no_file(share, said, monkeypatch):
    share.fails = "no route to the host"
    answer(monkeypatch, "getOpenFileUrl", REMOTE + "plan.pdf")
    assert open_file(None, "Open") == ""
    answer(monkeypatch, "getSaveFileUrl", REMOTE + "report.pdf")
    assert not save_file(None, "Save", "report.pdf", "", lambda path: path.write_text("x"))
    assert said == ["plan.pdf: no route to the host", "no route to the host"]


def test_a_transfer_that_takes_too_long_is_stopped(share, said, monkeypatch):
    def hangs(command, **options):
        raise subprocess.TimeoutExpired(command, options["timeout"])

    monkeypatch.setattr(file_dialogs.subprocess, "run", hangs)
    answer(monkeypatch, "getOpenFileUrl", REMOTE + "plan.pdf")
    assert open_file(None, "Open") == ""
    assert len(said) == 1 and str(file_dialogs.TRANSFER_TIMEOUT_S) in said[0]


# Through the mount ---------------------------------------------------------------


@pytest.fixture
def mount(tmp_path, monkeypatch, qapp):
    """Stands for KIO FUSE: what lies behind REMOTE is a folder of the test."""
    folder = tmp_path / "mount"
    folder.mkdir()
    monkeypatch.setattr(file_dialogs, "fuse_offered", lambda: True)

    def mounted(url: QUrl) -> str:
        text = url.toString()
        return str(folder / text[len(REMOTE):]) if text.startswith(REMOTE) else ""

    monkeypatch.setattr(file_dialogs, "_mounted", mounted)
    return folder


def test_a_file_at_a_remote_place_is_read_where_the_mount_shows_it(mount, monkeypatch):
    (mount / "plate.png").write_text("far")
    answer(monkeypatch, "getOpenFileUrls", REMOTE + "plate.png")
    assert open_files(None, "Open") == [str(mount / "plate.png")]


def test_a_file_is_saved_into_the_mount(mount, monkeypatch):
    answer(monkeypatch, "getSaveFileUrl", REMOTE + "report.pdf")
    assert save_file(None, "Save", "report.pdf", "", lambda path: path.write_text("report"))
    assert (mount / "report.pdf").read_text() == "report"


def test_what_the_mount_does_not_show_is_copied_by_the_tool(mount, share, monkeypatch):
    (share.folder / "plan.pdf").write_text("copied")
    answer(monkeypatch, "getOpenFileUrl", REMOTE + "plan.pdf")
    found = Path(open_file(None, "Open"))
    assert found.read_text() == "copied" and mount not in found.parents
    assert len(share.calls) == 1


def test_a_place_the_mount_refuses_to_write_is_served_by_the_tool(mount, share, monkeypatch):
    answer(monkeypatch, "getSaveFileUrl", REMOTE + "report.pdf")

    def write(target: Path) -> None:
        if mount in target.parents:
            raise OSError("read-only")
        target.write_text("report")

    assert save_file(None, "Save", "report.pdf", "", write)
    assert (share.folder / "report.pdf").read_text() == "report"


def test_without_the_tool_a_place_the_mount_does_not_reach_is_said(mount, said, monkeypatch):
    answer(monkeypatch, "getOpenFileUrl", "smb://files.example/other/plan.pdf")
    assert open_file(None, "Open") == ""
    answer(monkeypatch, "getSaveFileUrl", "smb://files.example/other/report.pdf")
    assert not save_file(None, "Save", "report.pdf", "", lambda path: path.write_text("x"))
    assert len(said) == 2 and said[0].startswith("plan.pdf: ")


def test_what_goes_wrong_while_writing_is_said(share, said, tmp_path, monkeypatch):
    answer(monkeypatch, "getSaveFileUrl", QUrl.fromLocalFile(str(tmp_path / "x.pdf")).toString())

    def write(target: Path) -> None:
        raise OSError("the disk is full")

    assert not save_file(None, "Save", "x.pdf", "", write)
    assert said == ["the disk is full"]

# OkeyDocu - tests/test_backup.py
# The backup: one ZIP file with the database and every file it names.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

import json
import sqlite3
import zipfile
from datetime import datetime
from pathlib import Path

import pytest
from PIL import Image
from PySide6.QtWidgets import QFileDialog, QMessageBox

from okeydocu import backup_command, backup_delivery
from okeydocu.__main__ import options
from okeydocu.backup import CHECK, COPY, PACK, BackupError, Cancelled, backup_name, write_backup
from okeydocu.devices import instrument_documents
from okeydocu.reporting.template import default_template_text


def picture(folder: Path, name: str) -> Path:
    path = folder / name
    Image.new("RGB", (40, 30), "navy").save(path)
    return path


@pytest.fixture
def data(app, tmp_path):
    """An ended campaign with a picture, a document and a filed report, and what lies beside."""
    service = app.service
    customer = app.db.add_customer("Sample Ltd")
    press = app.db.add_asset(customer, "machine", "Press")
    campaign = service.create(press, "Check", "Tester")
    plan = tmp_path / "plan.pdf"
    plan.write_bytes(b"%PDF-1.4 test")
    service.add_attachment(campaign, picture(tmp_path, "front.png"), asset_id=press)
    service.add_attachment(campaign, plan, asset_id=press)
    service.close(campaign)
    app.archive.generate(campaign, "Standard", default_template_text(), "de")
    root = service.archive_root
    folder = service.folder(campaign)
    (root / "manual-instruments.json").write_text("[]", encoding="utf-8")
    (root / instrument_documents.FOLDER).mkdir()
    (root / instrument_documents.FOLDER / "manual.pdf").write_bytes(b"%PDF-1.4 manual")
    (root / "okeydocu.sqlite.before-something").write_bytes(b"old")
    for derived in ("drafts", "proxies"):
        (folder / derived).mkdir(exist_ok=True)
        (folder / derived / "made-again.bin").write_bytes(b"x")
    return {"root": root, "campaign": campaign, "folder": folder,
            "uuid": service.campaign(campaign)["uuid"]}


def names(path: Path) -> list[str]:
    with zipfile.ZipFile(path) as archive:
        return archive.namelist()


def test_the_backup_holds_the_database_and_every_file_it_names(app, data, tmp_path):
    backup = write_backup(data["root"], tmp_path / "backup.zip")
    held = names(backup.path)
    stored = [f"campaigns/{data['uuid']}/{table}/{row['file_name']}"
              for table in ("attachments", "reports")
              for row in app.db.query(f"SELECT file_name FROM {table}")]
    assert len(stored) == 3 and set(stored) <= set(held)
    assert {"okeydocu.sqlite", "manifest.json", "manual-instruments.json",
            "instrument-documents/manual.pdf"} <= set(held)
    assert backup.files == len(held) - 1 and backup.missing == ()
    assert backup.size == backup.path.stat().st_size


def test_what_is_made_again_is_left_out(data, tmp_path):
    held = names(write_backup(data["root"], tmp_path / "backup.zip").path)
    assert not [name for name in held if "drafts" in name or "proxies" in name]
    assert not [name for name in held if "before" in name]


def test_the_database_in_the_backup_is_whole_and_says_the_same(app, data, tmp_path):
    backup = write_backup(data["root"], tmp_path / "backup.zip")
    with zipfile.ZipFile(backup.path) as archive:
        archive.extract("okeydocu.sqlite", tmp_path / "out")
        manifest = json.loads(archive.read("manifest.json"))
    copy = sqlite3.connect(tmp_path / "out" / "okeydocu.sqlite")
    assert copy.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    assert copy.execute("SELECT title, status FROM campaigns").fetchall() == [("Check", "closed")]
    schema = copy.execute("PRAGMA user_version").fetchone()[0]
    copy.close()
    assert manifest["schema"] == schema and manifest["files"] == backup.files
    assert manifest["missing"] == [] and manifest["format"] == 1


def test_a_file_the_folder_lacks_is_listed_and_the_rest_is_saved(app, data, tmp_path):
    lost = app.db.one("SELECT file_name FROM attachments WHERE kind='pdf'")["file_name"]
    (data["folder"] / "attachments" / lost).unlink()
    backup = write_backup(data["root"], tmp_path / "backup.zip")
    name = f"campaigns/{data['uuid']}/attachments/{lost}"
    assert backup.missing == (name,) and name not in names(backup.path)
    with zipfile.ZipFile(backup.path) as archive:
        assert json.loads(archive.read("manifest.json"))["missing"] == [name]


def test_a_folder_as_target_takes_a_file_named_by_the_moment(data, tmp_path):
    steps = []
    backup = write_backup(data["root"], tmp_path, lambda *step: steps.append(step))
    assert backup.path.parent == tmp_path and backup.path.name.startswith("okeydocu-backup-")
    assert backup_name(datetime(2026, 5, 4, 9, 30, 5)) == "okeydocu-backup-20260504-093005.zip"
    stages = list(dict.fromkeys(stage for stage, _, _ in steps))
    assert stages == [PACK, CHECK]  # on the same disk the ZIP is only renamed into place
    for stage in stages:
        counts = [(done, total) for name, done, total in steps if name == stage]
        assert [done for done, _ in counts] == sorted(done for done, _ in counts)
        assert counts[-1][0] == counts[-1][1] > 0


def test_a_backup_that_fails_leaves_nothing_behind(data, tmp_path):
    with pytest.raises(OSError):
        write_backup(data["root"], tmp_path / "no-such-folder" / "backup.zip")
    empty = tmp_path / "empty"
    empty.mkdir()
    with pytest.raises(BackupError):
        write_backup(empty, tmp_path / "backup.zip")
    assert not list(tmp_path.glob("*.zip")) and not list(tmp_path.glob("*.part"))
    assert not list(data["root"].glob("backup-*")) and not list(empty.glob("backup-*"))


# On the way to the target -------------------------------------------------------


@pytest.fixture
def elsewhere(monkeypatch):
    """The target lies on another disk than the data, as a share or the portal of a sandbox."""
    monkeypatch.setattr(backup_delivery, "same_disk", lambda *_: False)


def test_a_target_on_another_disk_gets_one_copy_of_the_checked_zip(data, tmp_path, elsewhere):
    steps = []
    backup = write_backup(data["root"], tmp_path / "share.zip", lambda *step: steps.append(step))
    copied = [(done, total) for stage, done, total in steps if stage == COPY]
    assert copied[-1] == (backup.size, backup.size)
    assert [stage for stage, _, _ in steps].index(COPY) > [s for s, _, _ in steps].index(CHECK)
    assert "manifest.json" in names(backup.path)
    assert not list(tmp_path.glob("*.part")) and not list(data["root"].glob("backup-*"))


def test_a_cancelled_copy_leaves_nothing_behind(data, tmp_path, elsewhere):
    def progress(stage, done, total):
        if stage == COPY:
            raise Cancelled

    with pytest.raises(Cancelled):
        write_backup(data["root"], tmp_path / "share.zip", progress)
    assert not list(tmp_path.glob("share.zip*")) and not list(data["root"].glob("backup-*"))


def test_a_cancel_while_packing_leaves_nothing_behind(data, tmp_path):
    def progress(stage, done, total):
        raise Cancelled

    with pytest.raises(Cancelled):
        write_backup(data["root"], tmp_path / "backup.zip", progress)
    assert not list(tmp_path.glob("backup.zip*")) and not list(data["root"].glob("backup-*"))


def test_a_folder_left_by_an_ended_backup_goes_and_one_in_use_stays(data, tmp_path):
    left = data["root"] / "backup-left.part"
    left.mkdir()
    (left / "okeydocu-backup.zip").write_bytes(b"half")
    with backup_delivery.staging(data["root"]) as running:
        write_backup(data["root"], tmp_path / "backup.zip")
        assert running.is_dir() and not left.exists()
    assert not running.exists()


def test_without_room_on_the_disk_of_the_data_nothing_is_written(data, tmp_path, monkeypatch):
    usage = backup_delivery.shutil.disk_usage(tmp_path)
    monkeypatch.setattr(backup_delivery.shutil, "disk_usage",
                        lambda _: usage._replace(free=backup_delivery.ROOM))
    with pytest.raises(BackupError, match="Platz"):
        write_backup(data["root"], tmp_path / "backup.zip")
    assert not list(tmp_path.glob("backup.zip*")) and not list(data["root"].glob("backup-*"))


# From the command line ---------------------------------------------------------


def test_the_option_takes_a_target_or_the_current_folder():
    assert options([]).backup is None
    assert options(["--backup"]).backup == "."
    assert options(["--backup", "/tmp/x.zip"]).backup == "/tmp/x.zip"


def test_the_command_prints_the_path_alone_and_ends_with_zero(data, tmp_path, capsys):
    assert backup_command.run(str(tmp_path / "backup.zip")) == backup_command.DONE
    said = capsys.readouterr()
    assert said.out == f"{tmp_path / 'backup.zip'}\n"
    assert "files" in said.err and (tmp_path / "backup.zip").is_file()
    assert "backup: pack" in said.err and "MB" in said.err


def test_the_command_says_what_is_missing_by_its_exit_status(app, data, tmp_path, capsys):
    lost = app.db.one("SELECT file_name FROM attachments WHERE kind='pdf'")["file_name"]
    (data["folder"] / "attachments" / lost).unlink()
    assert backup_command.run(str(tmp_path)) == backup_command.INCOMPLETE
    assert f"missing campaigns/{data['uuid']}/attachments/{lost}" in capsys.readouterr().err


def test_the_command_that_fails_writes_nothing_and_ends_with_one(data, tmp_path, capsys):
    target = tmp_path / "no-such-folder" / "backup.zip"
    assert backup_command.run(str(target)) == backup_command.FAILED
    said = capsys.readouterr()
    assert said.out == "" and "backup failed" in said.err


MOUNTS = """\
36 35 0:30 / / rw - ext4 /dev/sda1 rw
40 36 0:35 / /tmp rw - tmpfs tmpfs rw
41 36 0:36 / /home/user rw - tmpfs tmpfs rw
42 41 8:1 /data /home/user/.var/app/x/data rw shared:1 - ext4 /dev/sda1 rw
43 41 8:1 /kept /home/user/kept\\040here rw - ext4 /dev/sda1 rw
"""


def test_the_file_system_is_that_of_the_innermost_mount():
    kind = backup_command.file_system
    assert kind(Path("/tmp/x"), MOUNTS) == "tmpfs"
    assert kind(Path("/home/user/backups"), MOUNTS) == "tmpfs"
    assert kind(Path("/home/user/.var/app/x/data/OkeyDocu"), MOUNTS) == "ext4"
    assert kind(Path("/home/user/kept here"), MOUNTS) == "ext4"
    assert kind(Path("/srv"), MOUNTS) == "ext4" and kind(Path("/srv"), "") == ""


def test_in_a_sandbox_a_backup_into_temporary_memory_is_refused(data, tmp_path, monkeypatch,
                                                                capsys):
    mounts = tmp_path / "mounts"
    mounts.write_text(f"40 36 0:35 / {tmp_path} rw - tmpfs tmpfs rw\n", encoding="utf-8")
    monkeypatch.setattr(backup_command, "MOUNTS", mounts)
    monkeypatch.setattr(backup_command, "SANDBOX", mounts)
    assert backup_command.run(str(tmp_path / "backup.zip")) == backup_command.FAILED
    said = capsys.readouterr()
    assert said.out == "" and "--filesystem=FOLDER" in said.err
    assert not (tmp_path / "backup.zip").exists()
    monkeypatch.setattr(backup_command, "SANDBOX", tmp_path / "absent")
    assert backup_command.run(str(tmp_path / "backup.zip")) == backup_command.DONE


# From the menu ---------------------------------------------------------------


def test_the_menu_writes_the_backup_and_says_what_it_holds(window, data, tmp_path, monkeypatch):
    target = tmp_path / "from-menu.zip"
    said = []
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *_: (str(target), ""))
    monkeypatch.setattr(QMessageBox, "information",
                        lambda parent, title, text: said.append(text))
    window.backup_action.trigger()
    assert "okeydocu.sqlite" in names(target)
    assert len(said) == 1 and "Dateien gesichert" in said[0] and "MB" in said[0]


def test_leaving_the_dialog_writes_nothing(window, data, tmp_path, monkeypatch):
    said = []
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *_: ("", ""))
    monkeypatch.setattr(QMessageBox, "information", lambda *found: said.append(found))
    window.backup_action.trigger()
    assert said == [] and not list(tmp_path.glob("*.zip"))

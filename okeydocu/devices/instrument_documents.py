# OkeyDocu - okeydocu/devices/instrument_documents.py
# Documents kept with an instrument: its manual, its calibration certificates, others.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A manual belongs to the model and serves every instrument of it; a calibration certificate,
or any other document, to one instrument, known by driver and serial number. The files are
copied into the user's data folder, named by their content, so the same file kept twice is
stored once and a document stays when the original is moved or deleted. A list beside them
says what each is. Documents describe one person's equipment and never go with the program."""

from __future__ import annotations

import hashlib
import json
import shutil
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

from ..paths import data_dir

MANUAL, CALIBRATION, OTHER = "manual", "calibration", "other"
KINDS = (MANUAL, CALIBRATION, OTHER)
SUFFIXES = (".pdf", ".jpg", ".jpeg", ".png")  # a certificate may come as a scan
FOLDER, INDEX = "instrument-documents", "instrument-documents.json"


class DocumentError(Exception):
    """The file cannot be kept with the instrument."""


@dataclass(frozen=True)
class Document:
    driver: str
    serial_no: str  # empty for a manual, which serves every instrument of the model
    kind: str
    file_name: str  # in the data folder
    original_name: str
    added_at: str  # ISO, to the second


def _folder(root: Path | None) -> Path:
    return (root or data_dir()) / FOLDER


def _load(root: Path | None) -> list[Document]:
    path = (root or data_dir()) / INDEX
    if not path.exists():
        return []
    try:
        entries = json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        return []
    fields = set(Document.__dataclass_fields__)
    return [Document(**{key: entry.get(key, "") for key in fields})
            for entry in entries if isinstance(entry, dict)]


def _save(documents: list[Document], root: Path | None) -> None:
    path = (root or data_dir()) / INDEX
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps([asdict(document) for document in documents], indent=1,
                               ensure_ascii=False), encoding="utf-8")


def documents(driver: str, serial_no: str, root: Path | None = None) -> list[Document]:
    """The manuals of the model, then the instrument's own documents, the newest first."""
    found = [document for document in _load(root) if document.driver == driver
             and (document.serial_no == serial_no or document.kind == MANUAL)]
    found.sort(key=lambda document: document.added_at, reverse=True)
    return sorted(found, key=lambda document: KINDS.index(document.kind))


def attach(driver: str, serial_no: str, kind: str, source: Path,
           root: Path | None = None) -> Document:
    if kind not in KINDS:
        raise DocumentError(f"unknown kind of document: {kind}")
    if source.suffix.lower() not in SUFFIXES:
        raise DocumentError(f"{source.name}: only PDF and images can be kept")
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    file_name = digest[:24] + source.suffix.lower()
    target = _folder(root) / file_name
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        shutil.copyfile(source, target)
    document = Document(driver, "" if kind == MANUAL else serial_no, kind, file_name,
                        source.name, datetime.now().replace(microsecond=0).isoformat())
    kept = [entry for entry in _load(root) if (entry.driver, entry.serial_no, entry.file_name)
            != (document.driver, document.serial_no, document.file_name)]
    _save([*kept, document], root)
    return document


def path_of(document: Document, root: Path | None = None) -> Path:
    return _folder(root) / document.file_name


def remove(document: Document, root: Path | None = None) -> None:
    """Off the list; the file goes where no other entry keeps it."""
    kept = [entry for entry in _load(root) if entry != document]
    _save(kept, root)
    if not any(entry.file_name == document.file_name for entry in kept):
        path_of(document, root).unlink(missing_ok=True)

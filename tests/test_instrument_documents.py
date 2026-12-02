# OkeyDocu - tests/test_instrument_documents.py
# Documents kept with an instrument: manuals by model, certificates by instrument.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

import pytest

from okeydocu.devices import instrument_documents as store
from okeydocu.ui.instrument_documents_menu import DocumentsMenu

METER, OTHER_METER = "EX-0001", "EX-0002"  # invented serial numbers


@pytest.fixture
def pdf(tmp_path):
    path = tmp_path / "certificate.pdf"
    path.write_bytes(b"%PDF-1.4 invented")
    return path


def test_a_manual_serves_every_instrument_of_the_model_a_certificate_only_its_own(
        tmp_path, pdf):
    root = tmp_path / "data"
    manual = tmp_path / "manual.pdf"
    manual.write_bytes(b"%PDF-1.4 manual")
    store.attach("brymen-bm877", METER, store.MANUAL, manual, root)
    store.attach("brymen-bm877", METER, store.CALIBRATION, pdf, root)
    mine = store.documents("brymen-bm877", METER, root)
    assert [document.kind for document in mine] == [store.MANUAL, store.CALIBRATION]
    assert [document.kind for document in store.documents("brymen-bm877", OTHER_METER, root)] \
        == [store.MANUAL]
    kept = store.path_of(mine[1], root)
    pdf.unlink()  # the original may go, the copy stays
    assert kept.read_bytes() == b"%PDF-1.4 invented"
    store.remove(mine[1], root)
    assert not kept.exists()
    assert [document.kind for document in store.documents("brymen-bm877", METER, root)] == \
        [store.MANUAL]


def test_only_pdf_files_and_images_are_kept(tmp_path):
    text = tmp_path / "notes.txt"
    text.write_text("invented")
    with pytest.raises(store.DocumentError):
        store.attach("brymen-bm877", METER, store.OTHER, text, tmp_path / "data")


def test_the_menu_lists_the_documents_and_offers_each_kind_to_attach(qapp, tmp_path, pdf,
                                                                    monkeypatch):
    monkeypatch.setenv("OKEYDOCU_DATA", str(tmp_path / "data"))
    store.attach("brymen-bm877", METER, store.CALIBRATION, pdf)
    menu = DocumentsMenu()
    menu.show_instrument("brymen-bm877", METER)
    assert "(1)" in menu.title()
    menu._list()
    texts = [action.text() for action in menu.actions() if not action.isSeparator()]
    assert "certificate.pdf" in texts[0]
    assert len(texts) == 1 + len(store.KINDS) + 1  # the document, attaching, removing
    menu.show_instrument("brymen-bm877", None)
    assert not menu.isEnabled()

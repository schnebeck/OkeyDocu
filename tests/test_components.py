# l10n: de
# OkeyDocu - tests/test_components.py
# The component list names each listed part with its serial number, by assembly.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from okeydocu.reporting.context import build_context
from okeydocu.reporting.nodes import Heading, Table
from okeydocu.reporting.template import resolve


def machine(app):
    """A machine with one cabinet; two parts in it carry the same serial number."""
    db = app.db
    customer = db.add_customer("Muster AG")
    root = db.add_asset(customer, "machine", "Presse", identifier="=M1")
    cabinet = db.add_asset(customer, "control_cabinet", "Schaltschrank", parent_id=root,
                           identifier="+S1")
    relay = db.add_asset(customer, "safety_io", "F-DI", parent_id=cabinet, identifier="-K1",
                         manufacturer="Muster", type="FDI-8", serial_no="S100")
    db.set_asset_features(relay, {"safety_function": "Not-Halt", "number_taken_from": "photo"})
    twin = db.add_asset(customer, "contactor", "Schütz", parent_id=cabinet, identifier="-Q1",
                        type="K3", serial_no="S100")
    db.set_asset_features(twin, {"safety_function": "Not-Halt"})
    fuse = db.add_asset(customer, "fuse", "Sicherung", parent_id=cabinet, identifier="-F1")
    stop = db.add_asset(customer, "emergency_stop", "Not-Halt Tür", parent_id=root,
                        identifier="-S1", type="NH-1")
    db.set_asset_features(stop, {"safety_function": "Not-Halt", "lot": "L7"})
    return root, fuse


def test_the_list_holds_the_safety_parts_by_assembly_and_marks_a_serial_twice(app):
    root, _ = machine(app)
    campaign = app.service.create(root, "Abnahme", "Prüfer")
    nodes = resolve({"blocks": [{"type": "components"}]}, build_context(app.service, campaign))
    assert [node.text for node in nodes if isinstance(node, Heading)] == [
        "+S1 Schaltschrank", "=M1 Presse"]
    cabinet, loose = (node for node in nodes if isinstance(node, Table))
    assert cabinet.headers == ["Kennung", "Bezeichnung", "Typ", "Serien-/Losnummer",
                               "Nummer aus", "Bemerkung"]
    assert cabinet.rows[0] == ["-K1", "F-DI", "Muster FDI-8", "S100", "Foto",
                               "! gleiche Seriennummer wie -Q1"]
    assert cabinet.rows[1][0] == "-Q1" and cabinet.rows[1][-1].endswith("-K1")
    assert loose.rows == [["-S1", "Not-Halt Tür", "NH-1", "Los L7", "", ""]]


def test_kinds_named_by_the_block_are_listed_too(app):
    root, fuse = machine(app)
    campaign = app.service.create(root, "Abnahme", "Prüfer")
    block = {"type": "components", "kinds": ["fuse"]}
    nodes = resolve({"blocks": [block]}, build_context(app.service, campaign))
    rows = [row[0] for node in nodes if isinstance(node, Table) for row in node.rows]
    assert "-F1" in rows


def test_tables_of_one_grid_share_their_columns():
    from okeydocu.reporting.pdf_tables import share_widths

    short = Table(["A", "B"], [["1", "kurz"]], grid="g")
    long = Table(["A", "B"], [["1234567", "ein viel längerer Text"]], grid="g")
    alone = Table(["A", "B"], [["1", "kurz"]])
    share_widths([short, long, alone], 400.0, ("Helvetica", "Helvetica-Bold"), 8.5)
    assert short.widths == long.widths and not hasattr(alone, "widths")

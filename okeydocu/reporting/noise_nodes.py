# OkeyDocu - okeydocu/reporting/noise_nodes.py
# The noise emission in the report: site, calibration checks, result at the workplaces.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The block `noise` of a template stands for the whole noise emission of a campaign that
measured it, and for nothing in one that did not: the site with its absorption area, the
calibration checks before and after the series, the table of the result at each workplace
and operating state, and what is to be declared. The figures are those of the result card."""

from __future__ import annotations

from html import escape

from ..campaign.areas import ELECTRICAL, NOISE_EMISSION
from ..campaign.noise_declaration import declared_rows, manual_sentences
from ..campaign.noise_summary import check_rows, declarations, headers, power_headers, \
    power_lines, power_rows, result_rows, site_rows
from ..l10n import tr
from .nodes import Fields, Heading, Markup, Node, Paragraph, Table


def noise_values(service, campaign_id: int) -> dict | None:
    if not service.performs(campaign_id, NOISE_EMISSION):
        return None
    return {"site": site_rows(service.campaign_site(campaign_id)),
            "checks": check_rows(service, campaign_id),
            "headers": headers(), "rows": result_rows(service, campaign_id),
            "power_headers": power_headers(), "power": power_rows(service, campaign_id),
            "declared": declared_rows(service, campaign_id),
            "sentences": manual_sentences(service, campaign_id),
            "notes": declarations(service, campaign_id) + power_lines(service, campaign_id)
            + service.area_departures(campaign_id)}


def areas_text(service, campaign_id: int) -> str:
    """The inspection areas of the campaign, an omitted one with its reason; nothing for one
    that inspected electrical safety alone, as every campaign did before there were areas."""
    found = service.areas(campaign_id)
    if [(area.key, area.omitted) for area in found] == [(ELECTRICAL, False)]:
        return ""
    return ", ".join(
        tr("{area} (omitted: {reason})", area=area.title, reason=area.omitted_reason)
        if area.omitted else area.title for area in found)


def noise_nodes(values: dict) -> list[Node]:
    noise = values.get("noise")
    if not noise:
        return []
    nodes: list[Node] = [Heading(Markup(escape(tr("Noise emission"))), 2),
                         Fields(noise["site"] + [(tr("Method"), tr(
                             "EN ISO 11202, emission sound pressure level at the workplace"))])]
    if noise["checks"]:
        nodes += [Heading(Markup(escape(tr("Calibration checks"))), 3),
                  Table([tr("Time"), tr("Serial number"), tr("Sound pressure level")],
                        noise["checks"])]
    if noise["rows"]:
        nodes += [Heading(Markup(escape(tr("Result at the workplaces"))), 3),
                  Table(noise["headers"], noise["rows"], stretch=1)]
    if noise["power"]:
        nodes += [Heading(Markup(escape(tr("Sound power, EN ISO 3746"))), 3),
                  Table(noise["power_headers"], noise["power"], stretch=1)]
    nodes += [Paragraph(line) for line in noise["notes"]]
    return nodes


def declaration_nodes(values: dict) -> list[Node]:
    """The block `declaration`: the declared values after EN ISO 4871 and the sentences for
    the instructions for use, for the noise emission declaration of a machine."""
    noise = values.get("noise")
    if not noise:
        return []
    nodes: list[Node] = [Heading(Markup(escape(tr("Declared noise emission values"))), 2)]
    if noise["declared"]:
        nodes.append(Table([tr("Quantity"), tr("Where"), tr("Operating state"), "L", "K",
                            tr("Declared")], noise["declared"], stretch=2))
    nodes += [Heading(Markup(escape(tr("Text for the instructions for use"))), 2)]
    nodes += [Paragraph(sentence) for sentence in noise["sentences"]]
    return nodes

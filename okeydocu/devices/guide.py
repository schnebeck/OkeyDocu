# OkeyDocu - okeydocu/devices/guide.py
# What a guided first measurement shows, station by station, for one measuring function.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A driver describes its instrument's side of a measurement: the stations its flow runs
through, which test lead goes into which row of sockets, how its probe is marked and where on
the test point it goes. A current clamp is a lead too, with a socket of its own and a conductor
it closes around. The test point is named by a kind of drawing, so the app can draw what
the tester has in front of them.

A flow is a list of stations of the kinds the application knows, in any number and order; the
first is always the element measured at. A kind new to the application is added there once and
is then open to every driver."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from ..l10n import N_
from .screen import Key, Screen

PLACE, SELECT, CONNECT, PREPARE, CONFIGURE, MEASURE = (
    "place", "select", "connect", "prepare", "configure", "measure")
# A sensor that measures when asked: it is pointed out among others in reach, and its
# readings are watched until it has taken on the air around it.
IDENTIFY, SETTLE = "identify", "settle"
# A meter read by eye: what its display shows is typed in at the last station.
READ = "read"
KIND_TITLES = {PLACE: N_("Installation"), SELECT: N_("Function"), CONNECT: N_("Test leads"),
               PREPARE: N_("Preparation"), CONFIGURE: N_("Settings"), MEASURE: N_("Measure"),
               IDENTIFY: N_("Identify"), SETTLE: N_("Settle"), READ: N_("Read off")}
LOWER, UPPER = "lower", "upper"  # how a limit bounds a reading


PROBE, CLAMP = "probe", "clamp"
REMOTE = "remote"  # a probe with a TEST button of its own, to start the test at the test point
# Asked of the element a guide is taken for: where the RCD stands that the measurement needs.
# An RCD of the building installation stands in front and is no element of the structure.
RCD_PLACE, IN_FRONT = "rcd_place", "upstream"


@dataclass(frozen=True)
class Lead:
    plug: str  # marking on the plug, as on the cable
    row: str  # the socket row in the panel drawing the plug covers, or its single socket
    probe: str  # marking on the probe
    terminal: str  # where on the test point the probe goes
    text: str  # what the tester does, to be translated
    tool: str = PROBE  # what the lead ends in: a probe on a terminal, a clamp round a conductor
    color: str = ""  # of the lead, where it has one of its own, such as red or black


@dataclass(frozen=True)
class Action:
    """`key` names a setting by the softkey row that shows it. The softkey to press is the one
    beside that row in the view on the display; a view without the row has no such setting."""

    parts: tuple[str, ...]  # what the tester works with, as named in the panel drawing
    text: str  # what to do with it, to be translated
    key: Key | None = None


@dataclass(frozen=True)
class Readout:
    """One figure the tester reads off the display and types in. `units` are those the
    display shows it in, the first offered first; `least` and `most` bound what the meter can
    show at all, in the base unit, so a slip of the finger is caught. A figure that bounds the
    measurement has a `limit` kind and a proposed limit, which the tester may change."""

    key: str  # result key in the vocabulary
    label: str  # as the display or the window names it, to be translated
    units: tuple[str, ...]
    least: float | None = None
    most: float | None = None
    limit: str = ""  # LOWER or UPPER, empty where the figure is judged by nothing
    proposed: str = ""  # a limit with its unit, such as "1MOhm"; empty: none proposed
    optional: bool = False  # may stay empty, such as a frequency the display does not show


@dataclass(frozen=True)
class Station:
    """One station of a flow. `select` turns a drawn dial where the guide names a position and
    the panel has one, and otherwise lists its actions; `prepare` and `configure` list their
    actions and point at the parts they name; `zoom` shows only those parts of the panel."""

    kind: str
    title: str = ""  # to be translated; empty: the kind's own name
    actions: tuple[Action, ...] = ()
    zoom: tuple[str, ...] = ()
    attached: tuple[str, ...] = ()  # the attachments on the instrument at this station

    def heading(self) -> str:
        return self.title or KIND_TITLES[self.kind]


DEFAULT_FLOW = tuple(Station(kind) for kind in (PLACE, SELECT, CONNECT, PREPARE, CONFIGURE,
                                                 MEASURE))


@dataclass(frozen=True)
class Guide:
    function: str
    title: str
    selector: int | None  # the dial position the instrument reports for it; None: no dial
    test_object: str  # kind of drawing of the test point
    test_point: str  # what the test point is, to be translated
    leads: tuple[Lead, ...]  # in the order the probes are placed
    caution: str = ""
    owner_feature: str = ""  # a feature the kind of element measured has, such as an RCD type
    element_features: tuple[str, ...] = ()  # what the guide needs that element to state
    # Whether the installation stays energised while measuring; None: the measurement
    # touches nothing of it, any state will do.
    live: bool | None = True
    preparation: tuple[tuple[str, str], ...] = ()  # what to do beforehand: heading, text
    selector_label: str = ""  # the target position as printed on the dial
    selector_note: str = ""  # what the position measures, to be translated
    settings: tuple[Action, ...] = ()  # what to set before measuring
    steps: tuple[Action, ...] = ()  # how to measure and store, in order
    screen: Screen | None = None  # the display at the guide's own dial position
    screens: tuple[tuple[int, Screen], ...] = ()  # at other positions that serve it, by value
    result_key: tuple[int, Key] | None = None  # softkey and its row once a reading stands
    results: tuple[str, ...] = ()  # functions of a reading that ends the measurement
    drawing_features: tuple[str, ...] = ()  # what the drawing of the test point prints
    every_path: bool = False  # AUTO measures every pair of conductors, there or not
    flow: tuple[Station, ...] = DEFAULT_FLOW
    variants: tuple[Variant, ...] = ()  # guides that take over for what the element states
    follow: Guide | None = None  # guided next in the same run, from where its flow begins
    readout: tuple[Readout, ...] = ()  # what is read off a meter read by eye
    # The pairs of conductors a meter read by eye is moved between, one reading each, such
    # as L1-PE; those the test point lacks are left out.
    paths: tuple[str, ...] = ()
    asks_state: bool = False  # the machine's operating state is typed in with the figures
    # Read position by position of the measurement surface round the machine, as numbered
    # there, instead of pair by pair of conductors.
    positions: bool = False

    def kinds(self) -> tuple[str, ...]:
        return tuple(station.kind for station in self.flow)

    def suited(self, stated: Callable[[str], str]) -> Guide:
        """The guide for an element: the first variant whose feature the element states with
        its value, as `stated` tells by feature key, or this guide itself."""
        return next((variant.guide for variant in self.variants
                     if stated(variant.feature) == variant.value), self)

    def served_at(self, value: int | None) -> bool:
        """Whether the dial position `value` serves the measurement: the guide's own, or one
        it has a view for."""
        return value == self.selector or value in dict(self.screens)

    def screen_at(self, value: int | None, measured: bool = False) -> Screen | None:
        """The view at the dial position `value`, the guide's own where that position has none;
        `measured` with a reading on it."""
        screen = dict(self.screens).get(value, self.screen)
        if screen is None or not measured or self.result_key is None:
            return screen
        return screen.with_key(*self.result_key)

    def chain(self) -> tuple[Guide, ...]:
        """This guide and those that follow it in the same run."""
        return (self, *(self.follow.chain() if self.follow is not None else ()))

    def ended_by(self, function: str) -> bool:
        """Whether a reading of `function` is the result this measurement waits for."""
        return function == self.function or function in self.results


@dataclass(frozen=True)
class Variant:
    """Where the element states `feature` as `value`, `guide` is the one to follow."""

    feature: str
    value: str
    guide: Guide


def _no_angle(_value: int) -> float | None:
    return None


def _no_position(_degrees: float) -> int:
    return 0


@dataclass(frozen=True)
class Attachment:
    """A part put onto the instrument for a while, such as a windscreen or a calibrator on the
    microphone: drawn over the front where a station has it on, at `box` (left, top, width,
    height in the front's units)."""

    name: str
    drawing: object  # SVG
    box: tuple[float, float, float, float]


@dataclass(frozen=True)
class PanelDrawing:
    """An instrument's front panel as drawn, and where its dial is in the drawing. An
    instrument worked by keys alone has no knob and no dial."""

    front: object  # SVG of the panel without the knob
    knob: object | None = None  # SVG of the knob, pointing up, turning about its centre
    dial: tuple[float, float] = (0.0, 0.0)
    knob_radius: float = 0.0
    dial_reach: float = 0.0  # a click this far from the centre still turns the dial
    angle_of: Callable[[int], float | None] = _no_angle  # reported position to degrees
    value_at: Callable[[float], int] = _no_position  # degrees from the top to a position
    display: str = ""  # the part a view of the display is drawn into
    softkeys: tuple[str, ...] = ()  # the keys beside the display, top to bottom
    # A hand-held meter stands upright beside the test point; its leads plug into single
    # jacks at its foot, named left to right, instead of rows of sockets at its side.
    upright: bool = False
    jacks: tuple[str, ...] = ()
    attachments: tuple[Attachment, ...] = ()

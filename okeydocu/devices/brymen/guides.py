# OkeyDocu - okeydocu/devices/brymen/guides.py
# The guided measurements of the Brymen BM877, read off its display and typed in.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""After the maker's manual of the BM870 series. The meter has no interface: each guide runs
through rotary switch, leads, preparation and keys as with any instrument, and ends with the
figures read off the display. The black lead goes into COM or, for insulation, into -INS; the
red one into the jack of the function. Earth continuity and insulation are measured with the
remote probe in that jack: its own TEST button starts the test at the test point, so the hands
stay on the measurement and need not reach for the meter. The earth continuity test measures
with at least 200 mA up to 2.199 ohms and refuses a circuit with more than 2 V on it; the
insulation test refuses one with more than 30 V and applies 100 to 120 percent of the test
voltage selected."""

from __future__ import annotations

from dataclasses import replace

from ...l10n import N_
from ..guide import (
    CONFIGURE, CONNECT, LOWER, MEASURE, PLACE, READ, REMOTE, SELECT, UPPER, Action, Guide,
    Lead, Readout, Station,
)
from . import screens
from .panel import EARTH, INS_500, INSULATION, OHMS, V_AC, V_DC

BLACK, RED = "#25282b", "#c8352b"
OHM = "\u03a9"
COM = ("COM", "jack-com", "COM")
VOLTS = ("V", "jack-v", "V \u03a9")
DEAD = (N_("Switch off and pull the plug"),
        N_("The meter refuses the test while more than 2 V (earth continuity) or 30 V"
           " (insulation) stand on the test point, and shows that voltage instead."))
LIVE = (N_("Leave it switched on"), N_("The voltage is measured on the live supply."))
KEYS = (N_("The keys"), N_("SELECT switches between the functions of a position, RANGE"
                           " leaves auto-ranging; held for a second each goes back."))


def flow(setting: tuple[Action, ...] = ()) -> tuple[Station, ...]:
    stations = [Station(PLACE), Station(SELECT, N_("Rotary switch")), Station(CONNECT)]
    if setting:
        stations.append(Station(CONFIGURE, N_("Keys"), setting, zoom=("keys",)))
    return (*stations, Station(MEASURE), Station(READ))


VOLTAGE = Guide(
    "u", N_("AC voltage"), V_AC, "main_switch", N_("Main switch, incoming terminals"),
    (Lead(*COM, "pe", N_("Place the black probe on the PE bar."), color=BLACK),
     Lead(*VOLTS, "in_l1", N_("Place the red probe on the incoming line conductor L1."),
          color=RED)),
    N_("Live parts are exposed: touch only the grips of the probes."),
    element_features=("line_conductors", "n_conductor"), live=True, preparation=(LIVE,),
    selector_label="Hz V\u223c",
    selector_note=N_("True RMS; the small digits show the frequency. SELECT switches to VFD"
                     " for the output of a frequency converter."),
    steps=(Action((), N_("Hold the probes in place: the voltage stands in the large digits,"
                         " its frequency in the small ones.")),
           Action((), N_("For further pairs of conductors move the probes and read each.")),),
    screen=screens.VOLTS_AC, results=("u",), drawing_features=("nominal_voltage",),
    paths=("L1-N", "L2-N", "L3-N", "L1-L2", "L2-L3", "L3-L1", "L1-PE", "L2-PE", "L3-PE", "N-PE"),
    flow=flow(), readout=(Readout("u", "U", ("V",), 0, 1100),
                          Readout("f", "f", ("Hz",), 10, 3000, optional=True)))
DC_VOLTAGE = Guide(
    "u_dc", N_("DC voltage"), V_DC, "dc_supply", N_("Output terminals of the DC supply"),
    (Lead(*COM, "minus", N_("Place the black probe on terminal -V."), color=BLACK),
     Lead(*VOLTS, "plus", N_("Place the red probe on terminal +V."), color=RED)),
    N_("Live parts are exposed: touch only the grips of the probes."), live=True,
    preparation=(LIVE,), selector_label="V \u2393",
    selector_note=N_("DC voltage, such as of a control supply or a capacitor still charged."),
    steps=(Action((), N_("Hold the probes in place and read the voltage with its sign.")),),
    screen=screens.VOLTS_DC, flow=flow(), readout=(Readout("u_dc", "U", ("V",), -1100, 1100),))
RESISTANCE = Guide(
    "r", N_("Resistance"), OHMS, "schuko_plug", N_("Plug of the load, pulled"),
    (Lead(*COM, "n_pin", N_("Place the black probe on contact N."), color=BLACK),
     Lead(*VOLTS, "l_pin", N_("Place the red probe on contact L."), color=RED)),
    N_("Measure only dead: the plug is pulled."), live=False, preparation=(DEAD, KEYS),
    selector_label=f"{OHM} \u00b7)))",
    selector_note=N_("Resistance up to 60 M\u03a9; SELECT switches to the continuity beeper and"
                     " the diode test."),
    steps=(Action((), N_("Hold the probes in place until the reading stands.")),),
    screen=screens.OHMS, flow=flow(), readout=(Readout("r", "R", (OHM, "k" + OHM, "M" + OHM),
                                                       0, 60e6),))

ZERO = Action(("key-hold", "key-compare"), N_(
    "With long leads: short the probes, press LOCK, then TEST, and press ZERO: the leads' own"
    " resistance is taken off the following readings. Press LOCK again to end."))
EARTH_TEST = Action((), N_(
    "Hold the remote probe on the contact and press and hold its TEST button until the reading"
    " stands. The small digits show the measuring current, 200 mA up to 2.199 \u03a9; below"
    " 2 \u03a9 the meter beeps."))
PROTECTIVE_CONDUCTOR = Guide(
    "rlo", N_("Protective conductor resistance"), EARTH, "cee_plug",
    N_("CEE plug and housing of the machine"),
    (Lead(*COM, "body", N_("Place the black probe on a bare metal spot of the housing."),
          color=BLACK),
     Lead("200mA", "jack-earth", N_("remote probe"), "pe_pin",
          N_("Place the remote probe on the PE contact of the CEE plug."), REMOTE, RED)),
    N_("Measure only dead: the plug is pulled."),
    element_features=("line_conductors", "n_conductor", "supply_connection"), live=False,
    preparation=(DEAD, (N_("Find a bare metal spot"), N_("Paint and rust falsify the result."))),
    selector_label="200mA",
    selector_note=N_("Earth continuity test with at least 200 mA, after IEC 61557-4, from 0.015"
                     " to 2.199 \u03a9."),
    steps=(EARTH_TEST,), screen=screens.EARTH, drawing_features=("rated_current",),
    flow=flow((ZERO,)),
    readout=(Readout("rlo", "R_LO", (OHM,), 0, 21.99, UPPER),))

COMPARE = Action(("key-compare",), N_(
    "Press COMPARE and step on to the limit, such as 1 M\u03a9: after the test PASS or FAIL"
    " lights up beside the reading. Held for a second it ends."))
INSULATION_TEST = Action((), N_(
    "Press and hold the TEST button of the remote probe until the reading stands; for a lasting"
    " test press LOCK on the meter first, then TEST once. The flashing flash warns of the test"
    " voltage; the small digits show the voltage actually applied."))
DISCHARGE = Action((), N_("Release TEST and leave the probes on: the meter discharges the test"
                          " point. The last reading stays on the display."))
INSULATION_GUIDE = Guide(
    "riso", N_("Insulation resistance"), INS_500, "cee_plug", N_("CEE plug of the machine,"
                                                                 " pulled"),
    (Lead("\u2212", "jack-ins", "\u2212INS", "pe_pin",
          N_("Place the black probe on the PE contact of the CEE plug."), color=BLACK),
     Lead("+", "jack-v", "+INS", "l_pin",
          N_("Place the remote probe on the contact of line conductor L1."), REMOTE, RED)),
    N_("The probes carry the test voltage: do not touch them, and leave them on until the"
       " meter has discharged the test point."),
    element_features=("line_conductors", "n_conductor", "supply_connection"), live=False,
    preparation=(DEAD, (N_("Switch on the main switch and every breaker"),
                        N_("Only what is connected through is measured."))),
    selector_label="500V",
    selector_note=N_("The test voltage is chosen with the rotary switch: 50, 100, 250, 500 or"
                     " 1000 V. 500 V is usual; lower where parts would not stand it. Motor"
                     " windings below 1 000 V rated are measured with 500 V (IEC 60034-27-4)."),
    steps=(INSULATION_TEST, DISCHARGE), screen=screens.insulation(500),
    screens=tuple((detent, view) for detent, view in screens.INSULATION_VIEWS.items()
                  if detent != INS_500),
    drawing_features=("rated_current",), every_path=True, flow=flow((COMPARE,)),
    paths=("L1-PE", "L2-PE", "L3-PE", "N-PE"),
    readout=(Readout("riso", "R_ISO", ("M" + OHM, "G" + OHM, "k" + OHM), 0, 30e9, LOWER,
                     "1M" + OHM),
             Readout("u_iso", "U_ISO", ("V",), 0, 1250)))

RATIO_KEYS = (Action(("key-pidar",), N_("Press PI/DAR: PI, pressed again DAR. The small digits"
                                         " show the time the test takes.")),
              Action(("key-hold", "key-test"), N_("Press LOCK and then TEST: the time counts"
                                                  " down, and the ratio stands at 00'00\".")))
POLARIZATION = replace(
    INSULATION_GUIDE, function="pi", title=N_("Polarization index (PI)"),
    selector_note=N_("PI is the insulation resistance after 10 minutes over that after"
                     " 1 minute. IEC 60034-27-4 asks at least 2.0 of high-voltage windings on"
                     " synthetic resin; for low-voltage machines it sets no minimum, and above"
                     " 5 000 M\u03a9 after 1 minute the PI tells nothing."),
    steps=(Action((), N_("Wait for the count-down: 10 minutes; leave the probes in place.")),
           DISCHARGE),
    screen=screens.POLARIZATION,
    screens=tuple((detent, screens.POLARIZATION) for detent in INSULATION if detent != INS_500),
    every_path=False, paths=(),
    flow=flow((*RATIO_KEYS,)), readout=(Readout("pi", "PI", ("",), 0, 5, LOWER),))
ABSORPTION = replace(
    POLARIZATION, function="dar", title=N_("Dielectric absorption ratio (DAR)"),
    selector_note=N_("DAR is the insulation resistance after 1 minute over that after 30"
                     " seconds. No standard sets a minimum; the meter's maker calls below 1.3"
                     " questionable and above 1.6 good."),
    steps=(Action((), N_("Wait for the count-down: 1 minute; leave the probes in place.")),
           DISCHARGE),
    screen=screens.ABSORPTION,
    screens=tuple((detent, screens.ABSORPTION) for detent in INSULATION if detent != INS_500),
    readout=(Readout("dar", "DAR", ("",), 0, 5, LOWER),))

GUIDES = {guide.function: guide for guide in (
    VOLTAGE, DC_VOLTAGE, PROTECTIVE_CONDUCTOR, INSULATION_GUIDE, POLARIZATION, ABSORPTION,
    RESISTANCE)}


def guide_for(function: str) -> Guide | None:
    return GUIDES.get(function)

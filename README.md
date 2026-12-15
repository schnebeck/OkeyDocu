**English** · [Deutsch](README.de.md)

![OkeyDocu – Field testing and documentation on the go](docs/images/banner.png)

# OkeyDocu

> [!CAUTION]
> ***Testing electrical installations and machines can kill.** Live parts, test voltages and
> machines that run during a test are a danger to life. This work is for electrically skilled
> persons only, with the training, knowledge and experience the rules of their country ask for;
> in Germany that is the Elektrofachkraft of DGUV Vorschrift 3 and, for tests, the person
> qualified to test of TRBS 1203. OkeyDocu guides and documents. It does not stand in for this
> qualification, for the manual of the instrument or for the safety rules of the workplace.*
>
> ***No warranty, use at your own risk.** The standards, limits and test plans in OkeyDocu are
> researched with care. They can still be incomplete, out of date or wrong, and they are no
> legal advice. Whoever signs a report answers for the test and for what it rests on. OkeyDocu
> is free software and comes without any warranty; liability is excluded as far as the law
> allows, see sections 15 and 16 of the [GPL](LICENSES/GPL-3.0-or-later.txt).*

OkeyDocu is for the people who test machines and electrical installations and have to show that
they did: the maker who places a machine on the market, electricians, inspectors and service
engineers who spend their day between control cabinets, motors and RCDs. They carry the measuring
instruments; OkeyDocu is the laptop at their side. Every reading lands in the right place of the
installation the moment it is taken, photos find their measurement by the time they were shot,
and the test report comes together while the work is still being done, not on the evening after.

It begins where the work begins: in which role is measured, and what is due in it. The
manufacturer of a machine chooses from what the program offers for placing it on the market, the
inspection, the electrical test and the functional tests to EN 60204-1 and the noise declaration
the Machinery Regulation asks for. Each task names the rule behind it and brings its test plan or
its measurements in the order of the work.

One campaign holds every instrument these tasks need: the installation tester that sends its
readings live, an insulation tester and a sound level meter that are read by eye, a climate
sensor for the conditions of the test. Each reading names the instrument it came from, and the
report lists them all.

No structure has to be typed in before the first measurement: elements are made on the way,
where they are found. A measurement is guided step by step on a drawing of the instrument's own
front panel, from the rotary switch to the probes on the terminals, and says which standard it
rests on and why it is taken. A finished inspection becomes a template for the next one, and the
template learns from every campaign until the order of the points, the hints and the remarks are
just right.

OkeyDocu is free software under the GPL. It is made for the Linux desktop and keeps all data on
the inspector's own computer. Instruments stand behind a hardware abstraction: each is a driver
that puts what it measures into one common vocabulary, and the program is the same for all of
them. Supported are the [GOSSEN METRAWATT](https://www.gossenmetrawatt.com) PROFITEST PRIME over
USB or Bluetooth, the Brymen BM877 and the PCE-428 sound level meter with its calibrator
PCE-SC 43 as meters read by eye, and over Bluetooth climate sensors such as the LYWSD03MMC and
the Tempest WEATHERmeter. A further instrument is a further driver.

OkeyDocu is built and tried on real inspections. With the PROFITEST PRIME it uses the Push/Print
mode: the inspector measures on the instrument as always, and where the store key would keep the
result in the instrument's memory, the instrument prints it to its interface instead, straight
to OkeyDocu.

**To try it at once:** the [latest release](https://github.com/schnebeck/OkeyDocu/releases/latest) carries a Flatpak package with two example
projects, simulated instruments and invented data. [Running](#running) says how to install it,
and how to run the program from the source to measure with instruments.

![The overview: open and ended campaigns, master data, plans and templates](docs/images/overview.png)

## What it does

**Measurement campaigns.** Every inspection is a campaign on an installation of a customer, with
its order number, contact person and inspector. Its page is worked from top to bottom. The head
names the campaign, customer, installation, order and contact person. The row below is where
measuring starts: the instrument to measure with, the measurement to take, and the button that
guides through it. Then the data: the readings in a table next to the structure of the
installation, like files next to folders. Dragging rows onto an element rebooks them; the tree
counts what has been measured this time against last time. The tree also holds what belongs to
the campaign alone: each test plan below the element its entries are booked at, dragged onto
another element to move them, and, once the campaign is ended, its filed reports at the foot of
the installation, opened or saved as a copy from there. The last row says what is still open
before the campaign can be ended, and ends it. The status bar says the state at any time:
campaign, role, instrument. What a campaign is run with, inspector, inspection areas and
instruments, waits in a drawer at the left edge, like the list of all campaigns.

![A campaign following a template, with a test plan assigned: structure, readings, open points and the chosen element](docs/images/campaign.png)

**Measuring tasks by role.** What is to be measured follows from the role. Whoever places a
machine on the market chooses, as its manufacturer, from what the program offers for that:

- inspecting the electrical equipment, EN 60204-1, 18.1
- testing the electrical equipment, EN 60204-1, 18.2 and 18.3
- testing the functions, EN 60204-1, 18.6
- determining the noise declaration, Regulation (EU) 2023/1230, annex III, 1.7.4.2

Each task names the rule behind it and brings what it needs: its test plan, or its kinds of
measurement in the order of the work, and its inspection area. The card also says where the role
measures, by the way the machine is supplied: at the pins of its plug, or from its supply
terminals onward, since the connection at the place of use is the installer's.

![The card of the measuring tasks: the manufacturer's role, where it measures, and three tasks ticked](docs/images/tasks.png)

Tasks are chosen when the campaign is started, or later in the side panel, which shows them and
how far each has come. The status bar names the role, so it is always in view what is being
worked on; the report does not state it. Roles and tasks are a catalogue file the program knows
none of by name, so a further field of work comes with entries and plans of its own.

**Several instruments in one campaign.** A campaign is not tied to one instrument. Further ones
are booked in beside its own, right from the campaign's setup, and out again while they have not
measured:

- the PROFITEST PRIME, whose readings arrive live by Push/Print over USB or Bluetooth
- meters read by eye, guided on a drawing of their own: the Brymen BM877 insulation tester, the
  PCE-428 sound level meter with its calibrator PCE-SC 43
- Bluetooth sensors for the conditions of the test: a climate sensor such as the LYWSD03MMC, the
  Tempest WEATHERmeter
- values entered by hand, and a simulator for trying everything out

![The instruments of a campaign: three booked, a sound level meter and its calibrator to add](docs/images/instruments-booked.png)

The instrument to measure with is chosen in a search field, by its picture, name or a
measurement it can take, and the list of measurements follows it. Each reading names the
instrument it came from, and the report lists every instrument with serial number and
calibration.

![The row measuring starts from: a climate sensor booked beside the PROFITEST PRIME is chosen and its measurement offered](docs/images/instruments-row.png)

**Inspection areas.** A campaign covers one or more fields with their own measurements and their
own condition for ending: electrical safety, noise emission. They are booked like instruments. An
area booked but not inspected this time is omitted with its reason and stays in the record.

**Live readings by Push/Print.** In Push/Print mode the PROFITEST PRIME keeps nothing in its own
memory: the softkey that otherwise stores a result shares it instead, printed to the interface. The
result therefore exists only in OkeyDocu, which stores it before anything else happens and books it
on the element chosen. The measurement itself is started and run on the instrument. The instrument
clock is set at the start of a campaign. A silent instrument is probed, and the status bar says
whether it is connected. Readings the inspector stored in the instrument's memory while the link
was down are fetched later. Values can also be entered by hand, and a built-in simulator delivers
random readings for trying everything out without an instrument.

**Settings checked against the equipment.** An RCD test arrives with the settings the instrument
was set to: rated residual current, type and rated current. OkeyDocu holds them against what the
RCD states on its rating plate: the RCD at the measured element, the nearest one above it, or
the RCD in front that the machine states. A difference raises a warning the moment the reading
arrives, while the inspector still stands at the RCD and can measure again. The reading stays
stored, marked in the table and named in the checks above it until the instrument, the RCD's
data or the booking is put right. A setting the RCD does not state is named instead of judged.

![An RCD tested with 300 mA and type AC, where the RCD states 30 mA and type A](docs/images/settings-check.png)

**The conditions of the test.** A small Bluetooth climate sensor, such as the LYWSD03MMC with
the open pvvx firmware, measures temperature and humidity; the Tempest WEATHERmeter adds air
pressure and wind. Sensors are found by model or as a whole class, narrowed by a filter, and an
enrolled one carries a green dot. Identifying a sensor makes its display show a number named in
the window, so the right one is found among several; it is then enrolled once under a name of
its own.

![Enrolling sensors: two in reach, one enrolled, the other chosen with its own name](docs/images/sensor-enrol.png)

The guided measurement lays the sensor out at the equipment and watches it until its
temperature has moved by less than 0.1 °C for a minute; only then is the reading taken.
Temperature and humidity are kept without a verdict and named in the report's head as the test
conditions, the sensor marked as not calibrated.

![The sensor out of a warm pocket, still settling at the equipment](docs/images/sensor-settle.png)

**Meters read by eye.** An instrument without an interface, such as the Brymen BM877
insulation tester, is registered once with its serial number and calibration dates and carries
a campaign of its own or stands beside another, for instance while the PROFITEST PRIME is away
for calibration. Its guides lead through rotary switch, leads and keys on a drawing of the meter
and end with the figures read off its display: typed in, checked against what the meter can
show at all, judged against a proposed limit and filed as this meter's readings. A report
names the class of accuracy such a meter states.

![The BM877 drawn upright beside the test point, its display showing the insulation resistance read off](docs/images/bm877.png)

**Noise emission of a machine.** The noise declaration of a machine is measured with a sound
level meter read by eye, the PCE-428, and worked off as numbered steps: the calibration check
before the series, the background noise, the level at each workplace with the machine running,
and the check again after the series. The two checks must agree within 0.5 dB, or the series is
void. A workplace is an element of its own below the machine and states the posture, which sets
the height of the microphone, and its distances to the main source; the guide draws it with the
microphone on its tripod. The measuring site is kept with its size and its equivalent absorption
area, qualified by one of the two methods of EN ISO 3744, annex A, and a campaign keeps a copy of
the site as it stood.

![A campaign of noise emission: the task as numbered steps in the side panel, the role in the status bar](docs/images/noise.png)

The result follows EN ISO 11202: readings averaged by workplace and operating state, corrected
for background noise and for the room, with the grade of accuracy reached and the uncertainty.
Where a workplace exceeds 80 dB(A), the sound power is due as well and is measured on a surface
around the machine to EN ISO 3746, position by position on a plan the guide draws. A card lists
every step of the calculation and what is to be declared; the noise emission declaration is a
report template of its own, with the dual-number values after EN ISO 4871 and the sentences for
the instructions for use.

**Guided measurement.** A measurement is guided station by station, and each instrument brings
its own flow. With the PROFITEST PRIME there are six: installation, rotary switch, test leads,
supply, mode and limits, measure. The first station shows the structure tree: elements of every
kind are made, moved and deleted there while measuring. The drawn knob stands where the
instrument reports it, and the position to turn to pulses until the switch serves the
measurement. The leads are laid one by one from the sockets to the terminals of the test point:
an RCD, a main switch, a CEE plug, a Schuko plug, a monitoring device, a touchable part, the
cores of the supply cable. The supply station says whether to measure live or dead. Mode and
limits shows the key block of the instrument alone, with the softkeys to set beside their
labels, and names the standards with their clauses the measurement rests on and what it is taken
for. The softkeys of the drawing can be pressed: they switch the view or open the list of a
setting and work it as on the instrument, with the choice the element states marked. A value
entered by hand, such as a limit of your own, can be sent from the laptop to the field opened
with the pen on the instrument; the instrument takes it over at once. For a protective
conductor limit the field already holds the one reckoned from length and cross-section of the
supply cable. The last
station waits for the result, puts its values on the drawn display and says where further
readings are taken.

Guided are voltage, protective conductor with 200 mA and 25 A, insulation with constant and
rising voltage, the three RCD tests, the loop impedance in its four ways (with the full test
current, and three made for a circuit behind an RCD), residual voltage, the response of
insulation monitors and residual current monitors, the leakage current at touchable parts, the
current with a clamp and the voltage drop. The list to choose from shows each with the marking
printed at its position of the rotary switch.

A guide follows what the element states. A machine, a device or a piece of equipment states its
supply connection: fixed, CEE plug or Schuko plug. Protective conductor and insulation are then
measured at the supply terminals, at the pulled CEE plug or at the pulled Schuko plug, each with
its own picture of the leads. Where the RCD at the element is of type B, the guide for the loop
impedance warns of the methods this type rules out and points at the one that fits. An RCD of
the building installation is no part of a machine: the guide asks where the RCD stands, the
machine states the one in front of it, and the measurement is taken at its main switch.

**Repeating a measurement.** Once a campaign holds a reading of a kind, the next measurement of
that kind runs the same stations and passes two of them by: the rotary switch where the
instrument already stands right, and the test leads where the probes go where they already are.
Supply, mode and limits and the measurement itself are shown every time, because whether to
measure live or dead and the limits of a new element are asked every time.

![Station 2: the knob turns to IΔN, the instrument still reports IF](docs/images/guide-dial.png)

![Station 3: leads from the socket rows to the terminals of the RCD](docs/images/guide-leads.png)

**Line conductors.** Elements state how many line conductors and whether N reach them, inherited
down the tree. The instrument's AUTO runs measure every pair of conductors; readings against a
conductor that is not there are kept but marked as not applicable and left out of verdict and
report. The guided voltage measurement follows the statement: with three line conductors it
measures the 400 V between L1, L2 and L3 with the phase sequence first and the single voltages
after, with one only those; a voltage that does not fit what is expected is pointed out.

**Photos, placed by the time they were taken.** Photos from a phone or a camera are added to a
campaign in one go, and each finds its measurement by the time it was taken, read from its EXIF
data or its file name. A timeline shows measurements and photos as tracks, like in video editing,
with a line from every photo to its measurement. Where the camera's clock is off, dragging one
photo sideways moves all of them until they sit on their measurements; dragging a photo up onto a
measurement ties just this one; a gap moves everything after a pause. A photo that fits nowhere
waits on a stack and can be dropped onto a row of the table later, or onto an element of the
structure, where it lies as a picture of that element.

![The camera's clock was 2½ minutes fast: one drag and every photo sits on its measurement](docs/images/photo-timeline.gif)

In the photo view a rectangle dragged across the photo becomes a numbered mark with its text, and
the photo is classed as documentation, notice or defect. It can be turned and cut; the original
file stays untouched as the evidence. The report prints the marks into the photo, the texts below
it, a defect in red.

![A photo of an RCD with two numbered marks, classed as a defect](docs/images/photo-marks.png)

**Test plans, repeat inspections and campaign templates.** A test plan leads through questions
and measurements in a wizard, each measurement through the guided measurement of its function
where the instrument has one; a visual inspection to DIN VDE 0100-600 and, for a machine to
EN 60204-1, its inspection, its functional tests and its electrical test come as drafts, each
question with the clause it rests on; they are copied, changed and renamed in an
editor of their own. A draft that has proved itself by being worked off in a campaign is released
from there. Any campaign takes any number of plans at any time, run in any order; each
must be worked off before the campaign is ended, and a step skipped with its reason counts as
worked off. A repeat inspection turns the last ended campaign into a list of open points. A
campaign template keeps the structure and the points of an inspection and can be used on the same
installation or copied onto another of the same build. As an open pattern it is edited along the
way and offers what a campaign did differently when it is ended; for series devices its points
and measurements are fixed, their order is free, and deviations need a reason.

![A test plan run on a machine: its first step opened the guided measurement at the machine, the test leads laid to PE bar and housing](docs/images/plan.png)

**Reports.** Reports are made from templates in a graphical editor with live preview, letterhead
and logo, in German or English, chosen for each report. A template block can show none,
one or many measurements per element. Five templates come along: one ordered by element, a
compact one, one that states the test plans first and then keeps each measured quantity
together in the order measured, the noise emission declaration, and the acceptance of the safety
functions of a machine. One of them is the default for new campaigns. A campaign is given its template, and its preview shows
the report drawn with it. The first picture attached to the installation stands in the head of
the report, beside the fields that describe the tested object; another is chosen from its menu.
Ordered by element, the answers of a test plan form a table of their own at their element, and
the questions left out, each with its reason, follow right below. A plan worked through at
several elements, such as one per emergency stop, can stand side by side as one table with a
column per element; a component list names every safety component with type and serial
number, by assembly, and marks a serial number two parts carry. A page break turns the pages
that follow across, so wide tables get the long side. A report names the day
measured on and, by the signature, the day the campaign was ended. Ending a campaign seals the
record;
archived PDFs carry a checksum and keep the template they were made with. Reports can be signed
as PAdES with an X.509 certificate from a PKCS#12 file or straight from an NSS database such as
the one of Firefox or Thunderbird; pinentry asks for the key password.

![The first page of a report](docs/images/report.png)

**Machines and their parts.** Besides installations, the structure knows the electrical
equipment of a machine, each with a picture of its own: control cabinet, switch-disconnector,
contactor, circuit breaker, fuse, power supply, drive controller, terminal strip, PLC, safety
controller, I/O and safety I/O modules, fieldbus, fan, sensor, interlocking device, emergency
stop, push button and indicator light, with a general kind per class of IEC 81346-2 for the
rest. Serial numbers are typed into one table of all parts below an element, by hand or with a
scanner, and compared with a list from the engineering tool or the maker: what matches, what is
missing, what differs and what the tree lacks.

**Records that last.** Measured values, units and time stamps cannot be changed once stored;
content changes to a measurement are logged and marked in the report. Closed campaigns are sealed
in a chain, so a deleted or altered record is detected. Inspection intervals per kind of element
lead to due dates and follow-up orders on the overview. All readings of all campaigns can be
searched and filtered by customer, installation, campaign, quantity, verdict, period and value
range.

**Data import.** A day of testing from an IZYTRONIQ database copy is imported as a campaign,
with its structure, measurements and inspections.

**German and English, made for Full HD.** The user interface speaks German or English, with
dates and numbers written the way the language writes them. Everything the program brings along
follows the language, kinds of elements, their features, quantities and verdicts; names the
inspector types in stay as they were written. The language of a report is chosen on its own,
independent of the program's language: an inspection worked in German can go to the customer as
a report in English. A test plan of one's own can carry its questions in several languages,
so they are answered in German and printed in English. The layout is made for Full HD screens (1920 × 1080), the usual
display of a laptop taken into the field.

![The same campaign in English and in German, each with names typed in its language](docs/images/languages.png)

## Standards

OkeyDocu takes its limits, test plans, inspection questions and hints from the standards below.
It names them where it uses them, in the measuring basis of every function and in the
questions of a plan, and words them in its own words: no text of a standard is shipped. They
inform the inspector; they do not stand in for the standard, and the inspector decides what
applies to an inspection and checks the edition in force.

- **Verification of installations:** DIN VDE 0100-600:2017 (IEC 60364-6), with
  DIN VDE 0100-410 for the disconnection of supply and DIN VDE 0100-520 with DIN 18015-1 for
  the voltage drop.
- **Electrical equipment of machines:** EN 60204-1:2018 (VDE 0113-1), chapter 18 as amended by
  A1:2025: protective bonding, insulation, voltage, residual voltage, loop impedance and
  functional tests, the short-circuit current rating of the machine and the documents of
  annex I. For those documents the plan of a machine inspection names IEC 82079-1,
  IEC 61082-1, IEC 81346-1 and -2, IEC 62023, IEC 62027, IEC 61666, IEC 62491 and the safety
  signs of ISO 7010; for the control cabinet EN 61439-1.
- **Electrical equipment after repair and in periodic testing:** DIN EN 50678 (VDE 0701) and
  DIN EN 50699 (VDE 0702), for protective conductor resistance and touch current, the latter
  measured as IEC 60990 describes.
- **Measuring methods and instruments:** the IEC 61557 series, part 2 (insulation), 3 (loop
  impedance), 4 (continuity), 6 (RCD), 7 (phase sequence), 8 (insulation monitoring),
  11 (residual current monitors) and 13 (current clamps); VDE 0413 for the conditions under
  which such instruments measure as specified.
- **Noise emission of machines:** Regulation (EU) 2023/1230, annex III, 1.7.4.2 for what is to
  be declared; EN ISO 11202 for the emission sound pressure level at the workplace, EN ISO 3746
  for the sound power, EN ISO 3744, annex A, for the qualification of the measuring site,
  EN ISO 4871 for the declared values; IEC 61672-1 and IEC 60942 for the classes of sound level
  meter and calibrator.
- **Protective devices:** EN 60898-1 and IEC 60947-2 for the tripping curves of circuit
  breakers, IEC 62020-1 for residual current monitors.

## Status

OkeyDocu is in active development. Its releases are on
[GitHub](https://github.com/schnebeck/OkeyDocu/releases), each with the Flatpak package to
install. The test plans and limits it ships are drafts for technical review; the inspector
decides what applies to an inspection.

## Running

OkeyDocu needs Python 3.12 and PySide6 from the distribution (package `python3-pyside6`), so that
the Plasma style is used.

    tools/setup-venv.sh
    .venv/bin/python -m okeydocu

`tools/install-desktop-entry.sh` adds the program and its icon to the start menu of the user
(`--remove` takes both out again). Data is kept in `~/.local/share/OkeyDocu`; `OKEYDOCU_DATA`
selects another folder. On a KDE desktop the dialogs that load or save a file also reach network
shares and paired devices, through KIO FUSE (`kio-fuse`) and, where that does not serve,
`kioclient`; elsewhere they offer local files.

A backup is one ZIP file with the database and every photo, attachment and report it names,
written from “Back up data …” in the Data menu or, for scripts and timers, without a window:

    .venv/bin/python -m okeydocu --backup /path/to/folder

The path of the ZIP is printed to standard output; the exit status is 0 for a complete backup, 1
where none was written and 3 where files the database names were absent. The program may run
meanwhile. The ZIP is packed and checked on the disk of the data first, which needs room for it,
and then goes to its target in one copy; to a share over a slow line the menu shows the time left
and can cancel.

    .venv/bin/python -m okeydocu --restore /path/to/okeydocu-backup-20260504-093005.zip

puts a backup in the place of the data. The program must not run meanwhile; a restore is refused
while it does. Nothing is deleted: the data that were there move into a folder
`before-restore-…` inside the data folder, and its path is printed. “Restore data …” in the Data
menu does the same from the running program, which then starts again on the data restored.

To try the program without an instrument and without data of your own:

    .venv/bin/python -m okeydocu --testproject prime

This starts it on an invented project in a folder of its own, with a simulated PROFITEST
PRIME: its front panel, dial, guides and setting lists, and random readings. A click on the
drawn dial turns the switch, and the last station of a guide has a button that measures.
`--testproject pce` starts on the same machine with a workplace, a measuring site and a campaign
of noise emission under way, measured with a sound level meter and its calibrator read by eye. A
project is kept from start to start; `--fresh` begins it anew.

### As a Flatpak

A Flatpak runs on any distribution that has Flatpak, whatever Python and Qt it ships: the KDE
runtime brings Qt with the Plasma style, the package the rest.

Every release carries the package, named by version and architecture as in
`OkeyDocu-0.9.2-x86_64.flatpak`; the [latest release](https://github.com/schnebeck/OkeyDocu/releases/latest) has the current one.
Downloaded, it is installed and started with

    flatpak install --user OkeyDocu-*.flatpak
    flatpak run io.github.schnebeck.OkeyDocu --testproject prime

Flatpak fetches the KDE runtime from Flathub. The launcher offers both example projects in its
menu. To build the package from the source instead:

    tools/flatpak-build.sh --install

The script needs `flatpak-builder`, takes runtime and SDK from Flathub and leaves the package in
`dist`, named the same way.

The sandbox of this package reaches the display and the key ring, nothing else: no measuring
instrument over USB or Bluetooth and no certificate store for signing a report. It is the
package to try the program with its simulated instruments; measuring needs the installation
above. Its data is kept in `~/.var/app/io.github.schnebeck.OkeyDocu/data/OkeyDocu`.

Files come in and go out through the file dialog of the desktop, which the sandbox is shown by a
portal; on a KDE desktop with KIO FUSE that dialog reaches network shares and paired devices as
well. A backup from the command line needs a folder the sandbox is given, since its own home
folder and `/tmp` end with it, and a backup into them is refused:

    flatpak run --filesystem=/path/to/folder io.github.schnebeck.OkeyDocu \
        --backup /path/to/folder

## Tests

    .venv/bin/python -m pytest

## Documentation

How the program is built is described in [docs/architecture.md](docs/architecture.md), the
instrument layer in [docs/hardware-abstraction.md](docs/hardware-abstraction.md), the rules the
surface follows in [docs/gui-design.md](docs/gui-design.md), those of the code in
[docs/coding-rules.md](docs/coding-rules.md). What the display of the PROFITEST PRIME shows at
each position of its rotary switch is noted in
[docs/profitest-prime-display.md](docs/profitest-prime-display.md).

The pictures of this page are rendered from invented data by `tools/readme-images.sh`, which
writes them to `docs/images` (English) and `docs/images/de` (German).

## License

OkeyDocu is written by Thorsten Schnebeck, who holds all rights to it. The code is programmed
with Claude by Anthropic, used as a coding agent under his direction.

GPL-3.0-or-later, see [LICENSES](LICENSES/GPL-3.0-or-later.txt). The program comes without any
warranty, as sections 15 and 16 of the licence say. The screenshots show invented
data.

The names of instruments, makers and programs mentioned here and in the program are names and
trademarks of their owners. OkeyDocu is not affiliated with any of them, and none of them
endorses it.

- GOSSEN METRAWATT, PROFITEST, IZYTRONIQ: GMC-Instruments GmbH, Gossen Metrawatt GmbH
- Brymen, BM877: Brymen Technology Corporation
- PCE Instruments, PCE-428, PCE-SC 43: PCE Instruments SE, PCE Deutschland GmbH
- Xiaomi, LYWSD03MMC: Xiaomi Inc.
- Tempest, WeatherFlow, WEATHERmeter: WeatherFlow-Tempest, Inc.
- Bluetooth: Bluetooth SIG, Inc.
- KDE, Plasma: KDE e.V.
- Qt, PySide: The Qt Company Ltd.
- Python: Python Software Foundation
- Flatpak, Flathub: GNOME Foundation, Inc.
- GitHub: GitHub, Inc.
- Linux: Linus Torvalds

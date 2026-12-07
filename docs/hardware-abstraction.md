# Hardware abstraction

OkeyDocu does not know any instrument. It knows a vocabulary of measuring functions,
results, quantities, outcomes and settings, and every instrument is translated into that
vocabulary before the application sees its data. An instrument that measures something new,
such as sound level at a machine, brings its words into the vocabulary and needs no change in
the user interface, the store or the reports.

## Three layers

```
 instrument ──► driver ──► mapping ──► app vocabulary ──► store, UI, reports
              (protocol)  (codes→keys)   (keys, names)
```

1. **Driver** (`okeydocu/devices/<instrument>/`): transport, protocol, events and the
   instrument's own texts. It implements `MeterDriver` from `devices/base.py` and declares what
   it can do in `capabilities`. It reads the instrument's records in the instrument's terms.
2. **Mapping** (`devices/<instrument>/mapping.py`): the one place where the instrument's codes
   appear. It turns a function code into a function key, a result code into a result key, an
   outcome code into a neutral word, a known setting into a setting key. The instrument's own
   record is stored unchanged with every measurement (`raw`), so the origin of each figure can
   always be traced. What the mapping does not know is passed through as the instrument's code
   and named by the instrument itself (see below).
3. **App vocabulary** (`okeydocu/vocabulary/`, data in `data/vocabulary/<domain>.yaml`):
   keys, symbols, units and English names. The program's language catalogues translate the
   names (`data/languages/<code>/vocabulary_<domain>.yaml`). Plans, templates, the store and the
   reports use only these keys.

The application never reads an instrument's texts directly. When it has to name a code the
mapping did not know, it asks `devices/naming.py`, which asks the drivers that registered
`InstrumentWords`: the driver says which texts are its codes and which of its languages matches
the program's, and the texts stored when the instrument was set up give the name.

## The vocabulary

A domain file lists what one field of measurement needs:

```yaml
# data/vocabulary/electrical.yaml (excerpt)
quantities:
  resistance: {unit: Ω, name: Resistance}
  voltage: {unit: V, name: Voltage}
results:
  rlo: {symbol: R_LO, quantity: resistance, name: Protective conductor resistance}
  rlo_plus: {symbol: R_LO^+, quantity: resistance, stands_for: rlo,
             name: "Protective conductor resistance, positive"}
  rlo_offset: {symbol: "R_LO,offset", quantity: resistance, name: Lead compensation}
  u_ln: {symbol: U_L-N, quantity: voltage, name: Voltage L-N}
functions:
  rlo: {symbol: R_LO, name: Protective conductor resistance, conditions: [rlo_offset]}
outcomes:
  right: {name: right}
settings:
  conductor: {name: Conductor}
```

- **Quantity**: what is measured, with its unit. `Quantity.parse` uses the units of all
  quantities to understand prefixes (`mΩ`, `kHz`); the text as the instrument sent it is always
  kept as `raw` and is what reports print.
- **Result**: one figure a function produces, with its symbol and quantity.
- **Function**: a measuring function as the inspector chooses it; plans and the step editor list
  these. Its label is `symbol – name`. It may list the results it produces (`results`), the
  results that state the conditions of a measurement (`conditions`, such as the lead
  compensation of RLO or the test voltage of RISO) and those that count only where the
  measurement did not pass (`on_fail`). A result may stand for another where that one is
  missing (`stands_for`, such as a current direction for RLO). An instrument sends
  its whole result block; `vocabulary/roles.py` tells from these lists, and from a figure without
  a value, what each figure is. Reports show conditions with the settings and leave out what does
  not count; the view "How it was measured" shows every figure with its role.
- **Outcome**: the neutral word of a check without a number (rotating field `right`), stored as
  that word so a report can print it in any language.
- **Setting**: a known setting of a function, such as the conductors a value was taken between.

Symbols are written as in mathematics (`vocabulary/notation.py`): one letter for the quantity,
`_` before its subscript and `^` before its superscript, as `R_LO`, `ΔR_LO`, `U_L1-L2` or
`R_LO^+`. Following ISO 80000 the letter is set in italic and the index, numbers, units and words
upright; the number of an outer conductor is set low as well, also inside an index. Where no type
styles are possible, as in a table on screen, the symbol is written plainly (`RLO`, `UL1-L2`).

Keys are stable: they are stored with every measurement. Names and symbols may change at any
time, and a language may write a symbol its own way (`I_clamp` is `I_Zange` in German). Two
files may not define the same key, and a field the loader does not know is refused, so an
unquoted comma in a name cannot go unnoticed.

## What a driver delivers for a function

The application does no measuring of its own: a driver hands over each measurement already
in the shape the vocabulary asks for, and reports show what they get. Where an instrument
cannot do something itself, its driver makes up for it.

Protective conductor resistance (`rlo`, `rlo_25a`) is always measured in both current
directions. A driver delivers

- where both directions agree: `rlo` alone, the value they agree on;
- where they differ: **no** `rlo`, but `rlo_plus` and `rlo_minus`, the higher first. The higher
  is the reference and is judged by the limit of `rlo`; the lower is named beside it.

A difference between the directions points to something that is not plain resistance, such as
a contact that rectifies, so a single value would hide it. The difference itself is not
delivered: no reading shows `rlo` together with both directions.

The vocabulary marks `rlo_plus` and `rlo_minus` with `stands_for: rlo`. A report shows the
reference in the column of `rlo` with its own symbol beside the value, such as
430 mΩ (R_LO⁻), and names the lower in the remark, such as R_LO⁺ = 340 mΩ.

The PROFITEST PRIME measures both directions itself and sends them always;
`profitest_prime/polarity.py` brings that into the contract, and the IZYTRONIQ import uses the
same function. An instrument that measures one direction at a time would have its driver join
two readings into one measurement.

## Passing unknown codes through

An instrument can always send more than its mapping knows: a new firmware, a rarely used
function, one of fifty settings. Nothing is guessed. The value keeps the instrument's code as its
key and is named from the instrument's own texts (for the PROFITEST PRIME its translation file,
read once when the instrument is set up). Without those texts the code is shown. Once such a code
turns out to matter, it gets a key in the vocabulary and a line in the mapping; measurements taken
before keep the code they were stored with.

## Adding an instrument: a sound level meter with an interface

The example is a hand-held sound level meter that sends a line per stored reading over a USB
serial port, such as `LEQ,A,F,78.4,2026-05-04T10:15:02`. Its package is called
`devices/sound_meter/` here. The sound level meter the program ships, the PCE-428, is read by
eye and needs neither transport nor mapping (see below).

1. **Vocabulary.** Sound is a field of its own, `data/vocabulary/acoustic.yaml`:

   ```yaml
   quantities:
     sound_level: {unit: dB, name: Sound pressure level}
   results:
     l_aeq: {symbol: L_Aeq, quantity: sound_level, name: A-weighted equivalent sound pressure level}
     l_cpeak: {symbol: L_Cpeak, quantity: sound_level, name: C-weighted peak sound pressure level}
     l_afmax: {symbol: L_AFmax, quantity: sound_level, name: "Highest A-weighted level, fast"}
     t_meas: {symbol: T, quantity: time, name: Measuring time}
   functions:
     spl_workplace: {symbol: L'pA, name: Sound pressure level at the workplace,
                     conditions: [t_meas]}
   settings:
     operating_state: {name: Operating state}
   ```

   The German names are in `data/languages/de/vocabulary_acoustic.yaml`
   (`Sound pressure level: Schalldruckpegel`, …). The l10n test fails until every name has one.
   An instrument of a field the vocabulary does not hold yet brings a file like this one.
2. **Driver package** `okeydocu/devices/sound_meter/`:
   - `discovery.py` finds the instrument (USB vendor and product id) and returns
     `FoundInstrument` entries; the operator never sees ports.
   - `transport.py` owns the serial port, with a timeout on every read and an allowlist of the
     commands the program may send. Commands are taken from the manufacturer's reference, never
     tried out on the instrument.
   - `driver.py` implements `MeterDriver`: `identify`, `read_clock`, `read_measurements` and,
     if the instrument pushes readings, `subscribe_live`. Capabilities say which of these work.
   - `mapping.py` turns `LEQ`/`A` into result `l_aeq`, `MAX`/`A`/`F` into `l_afmax` and
     `PEAK`/`C` into `l_cpeak`: the weightings are part of the key. A level with a weighting
     the vocabulary does not name passes through, like everything else. The line as received
     is kept as the measurement's `raw`.
3. **Description.** `devices/sound_meter/info.py` describes the driver as a `DriverInfo`
   (`devices/driver_info.py`), and `_load_builtin()` in `devices/registry.py` registers it.
   Only key, label and factory are needed. The others, where they apply:
   - `find`: lists the instruments that can be chosen now;
   - `words`: an `InstrumentWords`, if the instrument names its own codes;
   - `instructions`: its folder of instructions;
   - `panel`, `guide`, `guided`: its front panel as drawn, and the guided measurements it
     brings, by function;
   - `setting_list`, `softkey_view`: what a softkey of the drawn panel opens;
   - `pairing`: a `Pairing` for a wireless instrument that is paired once (steps on the
     instrument, default PIN, and the function that pairs and returns the port);
   - `preparing`: what the operator is told while the program gets the instrument ready;
   - `simulated`: for a software instrument whose readings may never be signed;
   - `enrolment`: an `Enrolment` for a wireless sensor that is made known once (instructions,
     and the functions that recognise one of its sensors in an advertisement heard, let one
     show itself, keep it under a name, drop it and tell whether it is kept; the search
     itself is one for all models, `devices/sensor_search.py`);

   The settings offer every kind with a pairing or an enrolment in one searchable choice,
   “Add instrument”, so their number does not change the card.
   - `companion`: the instrument is only booked beside a campaign's own, never its source;
   - `calibrated`: `False` marks its readings in the report as for information only;
   - `accuracy`, `accuracy_class`: its class to a standard, as info card and report name it;
   - `calibrator`: it gives a reference for other instruments and measures nothing;
   - `identity_of`: its identity by port without a connection, for booking it in;
   - `advice`: what its figures mean for the test, said while they are read;
   - `manual`, `registration`: it is read by eye and registered once (see the BM877).

   The application asks the registry (`driver_info`, `available_drivers`, `is_simulated`) and
   never imports a driver package. Texts in the description are English source texts; their
   translations go into `data/languages/<code>/<driver>.yaml`.
4. **Instructions.** How to set up and connect the instrument for a function lives with the
   driver: `devices/sound_meter/instructions/spl_workplace.yaml`, in the same form as the
   PROFITEST PRIME's (`devices/profitest_prime/instructions/`). They are written in English;
   their words go into each language's `instructions.yaml` catalogue, and the l10n test fails
   until every one has a German entry.
5. **Plans and tasks.** A plan step or a measuring task (`data/tasks.yaml`) names the function
   by its key, `spl_workplace`, and works like any other: the guided measurement waits for a
   reading of that function, and the report prints the results with their symbols. A step with
   a limit gets its verdict from the limit.
6. **Tests.** A test per layer with invented frames: the transport refuses commands outside its
   list, the mapping turns sample lines into the expected keys and keeps unknown tokens, the
   driver delivers `MeterMeasurement`s through a fake port. No test needs the instrument.

Nothing in `ui/`, `store/`, `campaign/` or `reporting/` changes for a new instrument.

## A meter read by eye: the BM877

`devices/brymen/` is the third kind: a meter without an interface. Its `DriverInfo` says
`manual=True` and brings a `Registration` (save, forget, the meters registered); its factory
stands for the meter where the program asks for an instrument and answers only who it is. Its
guides end in the station kind `read`, and each `Guide` lists in `readout` the figures read off
(`Readout`: result key, label, units, the range the meter can show, and a lower or upper
limit with its proposal). A lead whose tool is `remote` ends in a remote probe with a TEST
button of its own; its plug covers the button's contacts, named `contacts-…` after its jack
in the drawing. Its panel drawing stands `upright` with `jacks` at its foot, and its
display is an `Lcd` view instead of a `Screen`.

`devices/pce/` holds two more of this kind, the sound level meter PCE-428 and its calibrator
PCE-SC 43 (`devices/read_by_eye.py` holds what every such model shares). Each names its class
(`accuracy`). The calibrator says `calibrator=True` and `companion=True`: it is booked beside
the meter, measures nothing, and its guide puts it on the microphone as an `Attachment` of the
meter's drawing. A panel drawing need not have a dial.

## A sensor beside the instrument: the climate sensor

`devices/climate/` is the second kind of driver: an instrument that applies nothing to the
installation, so the application may take its reading (`Capability.TAKE`). It shows the parts
such a driver brings:

- **Transport and protocols.** `bluez.py` speaks to BlueZ over D-Bus; `protocols.py` holds one
  `Protocol` per advertisement format (key, label, 16-bit UUID, decoder). A decoder takes the
  service data and returns a `Reading` or nothing; an encrypted or unknown format is refused,
  never guessed. Readings of several advertisements are merged, since one may carry only the
  battery.
- **Driver.** `driver.py` listens in a thread in short, bounded turns and keeps the latest
  reading and how steady it is. A command (point out, rename, read the identity) waits for the
  end of a turn and connects; the radio is never shared. `latest()` gives the reading, its age
  and the seconds of steady readings still missing; `take()` makes a `MeterMeasurement` of it.
- **Guide.** Two station kinds serve such sensors: `identify` (the sensor shows itself) and
  `settle` (its readings are watched until they stand). Like every kind they are open to every
  driver; their handling is in `ui/station_sensor.py`.
- **Vocabulary.** `data/vocabulary/ambient.yaml`: function `ambient` with the results `t_air`,
  `rh` and `u_battery`.

`devices/weathermeter/` is a second sensor of this kind, with air pressure and wind besides. It
shares the search, the enrolment and the two station kinds, and brings its own protocol
(`protocol.py`).

## Checklist

- Device codes appear only in `devices/<instrument>/mapping.py`.
- Nothing outside `devices/` imports a driver package; the application asks the registry.
  Four places know a driver by design: the UI drives the simulator itself (demos, test runs of
  a plan), the IZYTRONIQ import reads results a PROFITEST PRIME took, with its mapping, the
  test projects register invented instruments of their kinds, and the picture of the
  calibration check draws the calibrator from its driver's drawing (`ui/test_object_sound.py`).
- The instrument's record is kept as `raw`; an unknown code stays the key.
- New keys exist in `data/vocabulary/`, new names in every language catalogue.
- Only commands from the instrument's documented reference are sent, through an allowlist.
- Every blocking call has a timeout; every loop over instrument data has an end.
- Tests use invented data only.

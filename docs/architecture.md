# Architecture

## Data model

    customers ─< assets (tree of elements, kind from asset_kinds) ─ kind_features
                   └─< campaigns ─< measurements ─< measured_values
                          └─< reports

| Term | Meaning |
|---|---|
| Campaign | One inspection appointment at an installation. It is the unit from which a report is made. |
| Measurement | One operation with a point in time, a function and a verdict. It has 0 to n measured values. |
| Measured value | `kind` is `number`, `text` or `photo`. |

What a campaign is run with stands in rows of its own beside it, each described where it is
used: its further instruments (`campaign_instruments`), its inspection areas (`campaign_areas`),
its measuring tasks (`campaign_tasks`), the measuring site of a noise measurement
(`campaign_site`) and the steps of its plans and points (`steps`).

Numbers are stored twice: `raw` is the text of the instrument and is printed unchanged,
`base_value` and `base_unit` serve for comparing and filtering (`2.05MΩ` becomes
2050000 Ω). A value filter stays within its unit.

Every instrument measurement keeps its origin: the record of the instrument (`raw_data`), serial number,
firmware, time of arrival at the PC with time zone. The GUID of an instrument occurs only once in the
whole database.

The program does not migrate databases. It creates a new database in the current schema and
rejects any other schema version at start. A required conversion runs beforehand with an external
tool.

A photo is attached as a measured value to the measurement it belongs to. If it cannot be assigned
unambiguously, it becomes a measurement of its own with the function `foto`. Such photos do not count
towards the overall result.

## Structure

The structure of a customer is a tree of any depth (`assets`), freely nestable as in
IZYTRONIQ. Every element is a measuring point: a reading goes to the element chosen, an RCD
measurement straight onto the RCD; the kind “measuring point” is only the most general one.
Elements side by side keep an order of their own (`assets.position`, the name breaks ties;
`campaign/element_order.py`): a new one goes behind its last sibling, one moved below another
element behind that one's children, a group takes the place of its first element. The tree, the
report and every list of elements follow it. “Move up” and “Move down” (Ctrl+↑, Ctrl+↓) in the
context menu shift the element chosen; dropped on the line between two elements it goes there,
dropped onto an element it goes below it. The kinds of the elements are in `asset_kinds`, their features in `kind_features`; both can be
changed under Settings → Structure kinds (`ui/kinds_page.py`). The kinds from `data/kinds.yaml` are
supplied. Every kind names its IZYTRONIQ kind code for the import and a test interval. Feature values are
collected at the element (`features_json`); empty ones are not stored and are shown nowhere. When a
kind is deleted, its elements get a substitute kind, and their values stay stored invisibly.
A feature can offer a choice list (`kind_features.choice_list`); the element form then shows
it as a choice field that also accepts other values. A choice list is a small table in
the database: values are rows (`choice_values`), properties are columns (`choice_attributes`), a
fact is a cell (`choice_facts`). A value also carries a help text, a characteristic curve
(`breaker 3 5`: range of instantaneous tripping in multiples of Iₙ), an image of its own, such as
the characteristic curve from a data sheet, and the suitable measuring functions with a hint
(`choice_methods`). Several features share one list, “Supply cable” for example that of the cable types.
A new database starts with `data/choice_lists.yaml`, `data/kinds.yaml` assigns the features to the
lists; they are edited under Settings → Choice lists (`ui/choice_lists_page.py`).
Supplied texts are stored in English in the database and translated through the catalogues; the
facts are checked against two independent sources each.

The electrical equipment of a machine has kinds of its own, named as IEC 81346-2 classes them:
concrete parts with a picture of their own (control cabinet, switch-disconnector, contactor,
circuit breaker, fuse, power supply, drive controller, terminal strip, PLC, safety controller,
I/O and safety I/O module, fieldbus module, fan, sensor, interlocking device, emergency stop,
push button, indicator light and more), and per class a general kind for what has none, marked
by its letter (Q, F, T, K, S, P). A kind with `safety: true` in `data/kinds.yaml` also takes the
features every safety component notes (`safety:` there): safety function, where its number was
read, lot and permitted substitutes. A kind marked `since` came with a later version: the first
start of that version adds it to a database an earlier one made, with the choice lists its
features name (`store/supply.py`). The settings of the data folder (`settings.ini`, group
`supplied`) note what was offered, so a kind deleted afterwards stays deleted; shipped
templates of a later version (`LATER` in `reporting/template_loading.py`) are added the same
way.

“Components …” in the menu of the tree opens the parts below the chosen element as one table in
the order of the tree (`ui/components_dialog.py`): identifier, designation, kind, maker, type,
serial number, lot and where the number was read. A cell saves at once. Typing starts editing and
Return goes on to the cell below, so a scanner that ends each code with Return fills a column
part by part; several lines pasted fill it downwards (`ui/components_table.py`). The table shows
the safety components, the elements whose kind offers a safety function or that name one, or all
elements. A list of serial numbers is compared with it (`serials/`): a spreadsheet, read with the
standard library from its first sheet, or CSV. A column headed as serial number and one headed
as designation win; without them a row counts when a cell holds a reference designation and its
last cell the number, as in the lists makers keep. A line belongs to the element whose
designation it names, the same one or the end of a longer one. Each part then reads “matches”,
“missing”, “differs” or “not in the list”, lines no element takes stand below as “not in the
tree”, and a number two parts carry is marked; the missing numbers are taken in one step and
note the list as their source.

The tooltip of a value (`ui/choice_tips.py`) names only the properties in which the values
of the list differ: for B, C, D “Circuit breaker” is left out, next to fuses it is
there. A characteristic curve is drawn for the element: its rated current turns multiples into amperes, its
system type together with the rated current gives the required disconnection time, at which Iₐ is marked. The tooltip
itself is a general component (`ui/rich_tip.py`) for text, table and images that any
widget can use through `install_tip`. F1 in the choice field sets all values of the list side by side in these
properties, the chosen one in bold; the field takes the key before the help of the program. The system type is usually given at the machine or supply:
if it is missing at the element, the one of the next element above applies (`ui/suited_methods.py`).

In the campaign the side panel shows the chosen element (`ui/place_panel.py`) with the same
tooltips at its features. Below it are the suitable measurements, collected from the values
of all features; the tooltip of a measurement names the values that call for it, with their hints.
So at an unfamiliar machine one sees what can be measured at an element. “Cores of the cable” counts all cores of a cable like the
core count of the PROFITEST PRIME (NYM-J 5×2.5: 5, a single core: 1), “Poles of the protective device”
states whether one, two, three or four poles are switched.

Every element has a test basis (`basis`). When empty, it follows that of the element above; the top
one needs one, and the form says so as long as it is missing. The report names it in the title (“Test report
to …”), and an element with a different one of its own names it in its card.
In the report the language files translate kinds and features through their key (`kinds`,
`features`), not through the German name: the German word “Leiter” is a ladder as a kind and a
conductor in a measured value. Kinds and features created by the user stay German.

A measurement is attached to an element (`asset_id`); its location in the report is the path to it. Rebooking,
renaming and moving rewrite this path in open campaigns (`campaign/structure.py`);
sealed measurements stay where they are, and an element they are attached to cannot be
deleted. A push of the instrument brings no location; it lands at the element chosen in the tree. A fetch
from the instrument memory brings the instrument path; missing elements are created as measuring points.
What is booked onto no element stands in the row “No location” below the structure; rows of the table
are dragged from there onto an element, and in an open campaign the row itself is dragged onto one to
book all it holds there (`ui/structure_drop.py`).

A test plan assigned to a campaign lies at an element (`campaign/list_places.py`): the installation the
campaign tests, until it is moved. A step that names no element of its own is at home there, and its
answer is booked there and names that place. Readings follow the element chosen while measuring. In the
tree of the campaign a plan stands below its home and below every element it has entries at, after the
elements there, with the number of those entries (`ui/structure_lists.py`). It is no element: it belongs
to the campaign, is chosen to see its entries in the table, dragged onto another element to move them
and the home of its steps, and removed from its menu or with Delete, together with what it holds. The
reports filed for an ended campaign stand at the foot of the installation they speak of, the latest
first, each named by the moment it was made; a double-click or its menu opens the file, the menu also
saves a copy where the user wants it, and choosing one shows the whole installation. A tree that only picks a place, as in the measuring window, shows
neither plans nor reports.

An inspection becomes due when, since the closing of the last campaign at an element, its
interval (its own or that of the kind) has run out, 30 days in advance. A closed campaign
with defects waits for a follow-up until a campaign refers to it through `follows_id`
(`campaign/due.py`). The overview shows both under “Due”.

## What is fixed about a measurement

Measured value, unit and timestamp are final. Database triggers enforce this, not only the
user interface. The offset of the instrument clock may recompute `local_time`; `device_time` stays.

Function, measuring location, inspector, comment and verdict can be overwritten, and per measured value
designation, limits and verdict (`EDITABLE_FIELDS`). Correcting texts and deleting duplicate measurements is
everyday work and leaves no note. Of a deleted measurement only the identifier remains, so that it
does not come back on a fetch. Changes to function, verdict and limits, in contrast, are recorded with
old and new value in `measurement_log`, which can only be appended to. In the report
such measurements are marked “changed” and those entered by hand “manual”.

## Open and closed

A campaign is open, also after an import, and can be revised. A report is made
only from a closed campaign, so at that point at the latest it is closed. Before that a
preview (`drafts/entwurf.pdf`, with the notice “PREVIEW”, not archived) shows what it would look like.
“End campaign …” closes, seals, files the PDF and signs in one step. The certificate
is checked beforehand; if something fails after that, the record stays sealed and the report can
be made later under “Reports”.

Closing seals the record (`campaign/seal.py`): a SHA-256 sum is formed over all contents
and authenticated with a key from the desktop's password store (HMAC), reached through the
freedesktop Secret Service (`campaign/secret_key.py`), as served by KWallet or GNOME Keyring.
Every seal contains the previous one. Master data are not part of it; a renamed customer is no manipulation. Before every
report and every signature the seal is checked; a modified record is rejected.

Limits: whoever has the key can forge a seal. The disappearance of the latest campaign
does not show in the chain. That is why the seal is printed in the report: a signed report
anchors it outside this computer. If the key is lost, the data can still be checked
against the sum, but their authenticity cannot.

## Closed campaigns

Database triggers prevent any change to measurements, measured values and steps of a
closed campaign, also when bypassing the program. Reports are made only from closed
campaigns. A signature creates a new archive entry; the original is kept.

## Backup and restore

A backup is one ZIP file laid out as the data folder (`backup.py`): the database, every photo,
attachment and report it names, the JSON lists and `settings.ini` beside it, the documents attached to
instruments, and a `manifest.json` that says when, by which version of program and schema it was made
and which files were missing. The database is taken with SQLite's own backup into a file of its own and
checked, so the program may run meanwhile. The files of the campaigns are collected by what the database
says, not by what lies in the folders: previews, the reduced copies of photos and the example projects
are made again and stay out, and a file the database names but the folder lacks is listed while the rest
is saved. Pictures and PDF files are
stored as they are, everything else is compressed. Unpacked into an empty data folder the backup is the
data of the program again; the key that seals closed campaigns stays in the key ring of the desktop and
is not part of it, and the path of a certificate points outside the data folder.

The backup is put together in a folder of its own inside the data folder, `backup-<random>.part`, on
the disk the data lie on (`backup_delivery.py`), and not in `/tmp`, which is memory inside a Flatpak:
the snapshot of the database, then the ZIP, which is read back there entry by entry against its
checksums. The disk needs room for the files taken in. Where the target lies on the same disk, the
checked ZIP is renamed into place; elsewhere, a network share or the portal of a sandbox, it is copied
in one pass in pieces of 1 MB under another name, which becomes its name once every byte arrived and
the copy has the size of the original. KIO FUSE sends every write to the server on its own and
waits for the answer; with a round trip of 45 ms over a VPN, pieces of 64 KB reached about
210 KB/s and pieces of 1 MB about 730 KB/s, the speed of a copy by KIO without FUSE, and larger
pieces brought no more. So a backup that is there is whole, the line to the target
carries each byte once, and reading back costs no transfer. The folder holds a lock while its backup
runs; a folder whose lock is free was left by a backup ended from outside and goes when the next
backup begins. Progress is told by stage, packing, checking and copying, in bytes, and the one
listening may call the backup off: it stops after the piece at hand and leaves nothing behind.

“Back up data …” in the Data menu asks where the file goes, with the dialogs that reach remote places,
and says what was saved (`ui/data_backup.py`). The backup runs in a thread of its own, so the window
stays alive through a copy that takes hours (`ui/backup_run.py`); its dialog names stage and target,
the megabytes done and, once a stage has run a few seconds, the time left at the rate so far. Cancel,
Escape and the close button of the dialog call it off. `okeydocu --backup [TARGET]`
does the same without a window, for scripts and timers (`backup_command.py`): TARGET is the file or a
folder to put it in under a name with the moment, by default the current folder. The path of the ZIP
goes to standard output alone on its line, progress and errors to standard error, and the exit status
is 0 for a complete backup, 1 where none was written and 3 where it was written without files the
database names. Inside a Flatpak the home folder and `/tmp` are temporary memory of the sandbox, so a
file written there is gone when the command ends: a backup into a folder that the mount table names
as `tmpfs` is refused there, and the message says how the sandbox is given a folder that stays.

`okeydocu --restore FILE` puts a backup in the place of the data (`restore.py`). Nothing changes until
the backup has proven whole: the manifest has to name this format and the version of the database this
program works with, every entry has to stay inside the data folder and be of a kind a backup holds, and
the folder needs the room. The ZIP is then unpacked into a folder of its own inside the data folder,
which checks each entry against its checksum, and the database is checked by itself. Only then the two
change places: what the data folder holds of the kind a backup holds moves into
`before-restore-<moment>`, the unpacked files move in, and a move that fails is taken back. Nothing is
deleted; whoever is sure removes the folder set aside. A journal that a crash left beside the database
moves aside with it and can never be applied to the database restored. Files keep the time they had in
the backup. The path of the folder set aside goes to standard output, nothing where the data folder was
empty; the exit status is 0, 1 where nothing was changed, and 3 where the backup itself was made
without files the database named.

A restore needs the data folder alone. A lock on `okeydocu.lock` in the data folder says who is at work
there (`running.py`): every running program shares it, a restore asks for it alone and is refused while
a program holds it, and a program that starts during a restore is refused. The system drops the lock
when its holder ends, however it ends.

“Restore data …” in the Data menu does the same from the running program (`ui/data_backup.py`). The
backup chosen is looked into first, so a file that is no backup is named while the work goes on; the
question then names the moment the backup was made, and Cancel is what Enter takes. On “Restore” the
program lets go of its data: the window closes, which ends the work with the instruments, the database
is closed and the lock is given back. After the restore, done or failed, the program puts itself in its
own place with the command line it was started with (`start_again` in `running.py`) and so opens the
data restored, or the data as they were. `--fresh` is left out of that command line: a test project
restored is not begun anew.

## The 0/1/n problem in templates

A template is a list of blocks. A `measurements` block does not fix how many
measurements there are, but describes three presentations between which the data decide:

| Data | Presentation |
|---|---|
| 0 | Sentence with a reason, or the block is left out (`none: {hide: true}`) |
| 1 | Form with designation and value |
| n | Table with min and max row |

Measurements of different functions do not share a table, because their columns do not
fit together; each function is counted on its own. The min/max comparison runs over
`base_value`; the original text is shown.

A measurement block first names what its measurements have in common: settings of the instrument,
measuring conditions such as the R_LO offset, and limits. The table below shows per measurement only what
differs, and what was measured (`reporting/measurement_table.py`). Values that only count for a
failed measurement get a column only in that case. Measured values are shown as number and
unit with a prefix in steps of a thousand (p, n, µ, m, k, M, G, T), such as `220 mΩ`; only
the decimal point is moved, never rounded. Quantity symbols are italic with an upright subscript index.

Remarks belong in the row of their measurement: comment, notes, attachments and references to photos
are listed one below the other in the column “Remark”. Photos are numbered through the report (`[3]`);
the remark refers to them, with the notice number if the photo is marked (“see note 1 in
[3]”). The PDF places every photo like a footnote on the page of the row that names it, with the
list of notices below: at most three side by side and two rows per page
(`reporting/pdf_photos.py`).

The block `structure` orders the measurements along the structure tree of the installation. With `order: place`
every element with measurements is a section with its features and within it one block per measured
quantity; with `order: function` every measured quantity appears once, with what all its elements share,
and below it per element only what differs from that. With `order: function_time` every measured quantity has one table for the whole
installation, in the order measured, each row naming its place; the shipped template “Report by
measured quantity” uses it. In both orders by quantity the test plans of the campaign come first
(`reporting/plan_sections.py`): each plan under its name with its answers in one table, the
questions left out with their reason and the steps without a reading, whenever they were worked
on; the readings of its measuring steps stand with all others under their quantity. A step goes
by the number it has in its plan (`step_numbers` in `campaign/plan_blocks.py`): the table of
answers is numbered by it instead of counted, and a step left out, not measured or named as the
point of a reading carries it before its title. A gap in the numbers of the table is therefore a
step listed below it, and a remark can refer to a step by its number. The standard
template uses `order: place`. There the answers of a plan stand at the element they are booked at, in a
table of their own under the name of the plan and numbered by its steps; what the plan left open follows
right below, at the first element it has answers at (`_by_place` in `reporting/structure.py`). A plan
without any answer stands ahead of the elements with what it left open. In no order does a step of a plan
follow at the end of the block: only a point outside any plan that found no measurement is listed there
with its reason. With `layout: compact` every element has
a single table over all measurement types in the order of the measurements, with measurement type, result,
limit and remark; what the measurements of one measurement type share at the element is stated once above it.
What a plan left open follows the table of the element and names its plan. The
template “Standard report, compact” uses it. Every element shows below its heading what
it is as a test object: identifier, manufacturer, type, features and its remark.

At the foot, location, date and name are already on the lines (`fills` of the block `signature`): the seat
of the own company, the creation date and the inspector, whose stored signature replaces the
name. The digital signature comes after that.

`resolve()` turns template and data into document nodes, `render_pdf()` makes the PDF from them.
Placeholders run in a Jinja sandbox, so that a template cannot reach program internals.

The report language is independent of the program language and is stored with the report.
`reporting/language.py` holds it during generation (`speaking`). Texts of the program are
English and translated with `tr`; texts of templates, plans and records may be written in any
catalogued language and go through `pick`, which recognises them in the catalogues, and a
template text may also be given per language. What no catalogue knows stays as written. Measured values
are never rounded; only the decimal separator and spacing follow the language. Notes and attachments on
measurements are shown with them, those on locations in the block `attachments`.

A campaign names the report template its preview and its report are drawn with
(`campaigns.report_template`, `campaign/report_choice.py`); it is chosen among the properties of the
campaign, offered when a campaign is created, and comes selected when the campaign is ended. One template
is the default (`templates.standard`, set in the template editor; the first by name while none is marked): a
campaign that names no template, or one that is gone, takes it.

A filed report keeps the name and the text of the template it was made with. A further report of an ended
campaign is therefore independent of what became of the templates since: the dialog offers the templates of
the campaign's own reports first, marked “as filed” where today's template of that name reads differently
or is gone, the latest of them selected; a campaign without a report takes the default template. Renaming a
template in the editor carries the name along to the open campaigns that were given it.

A report carries two dates. The day of the test (`campaign.date`) is the day measured on, or the first
and the last where the test took several; answers of an inspection count as measurements. The date of the
report (`report.date`) stands by the signature and is the day the campaign was ended and sealed; a preview
shows today. When a campaign was created dates nothing: `tested_at` of a campaign row is its first
measurement and names the creation only while nothing is measured. The calibration of the instrument is
judged on the last day measured.

The overall result does not overstate: a step still open, left empty or skipped without a reason gives
“Not completely tested”, never “Passed”, and so does a report in which nothing is judged. A step skipped
with its reason is no gap: the result stays what the answers and measurements give, and the report lists
the step with its reason, questions of an inspection under a heading of their own.

## Languages

All texts are in English in the code and are looked up when shown: `tr("Serial number
{serial}", serial=…)`, counted with `plural()`, module constants marked with `N_()` and translated where
they appear (`okeydocu/l10n/`). Every language has a folder under `data/languages/<code>/`:
`language.yaml` with names and formats for date, time and decimal separator, next to it catalogue files per
area with `texts` (English → language) and `contexts` for an English word that needs two
translations. A text may appear in several files, but only with the same translation.

The program language is chosen under “Settings → Language” and applies from the next start;
“As the system” takes the system language at every start. The notice below it appears in the
language currently chosen. Only languages with `program: true` are offered; the others serve
reports. `speaking()` sets a different language for one thread, for example for a report whose
language is preset to the program language.

Stored words (step titles, template lines, result names) can be written in any catalogue
language. `in_language()` recognises them through the catalogues and returns them in the current
language; anything unknown stays as it is. These words are in `stored*.yaml`. So a template
written in German also reads as an English report. The supplied standard template is
English and is stored in the program language when the database is created.

Structure kinds and features come in English from `data/kinds.yaml`. When read from the database
they appear in the current language as long as their name is one of the supplied ones, in whatever
language; it is recognised through the key, so that “Leiter” stays the ladder. A
renamed kind keeps its name.

Supplied test plans (`data/plans/`) and the measurement instructions of the drivers are English. On
loading, `campaign/plan_language.py` translates their texts (title, settings, warnings, steps,
source, connection diagram) into the program language; the German versions are in
`data/languages/de/instructions.yaml`. Keys, functions, sockets and terminal IDs stay
untranslated. A self-written plan stays in the language in which it was written.
A campaign stores its steps in the language at its start; reading a step
(`plan_step`) tells its texts in the current language again wherever a catalogue knows them, and
reports in a different language find the title the same way. The plan editor shows a supplied
plan's title, points and texts in the program language; a text left as shown keeps the stored
source text, so the plan stays translatable, and only a text actually changed is stored as typed.

A plan of its own can also give its texts per language, without a catalogue: the plan's name and a
step's title, question, text, instructions and warnings may each be written as `{en: …, de: …}`, a
list of paragraphs as `{en: [...], de: [...]}`. Reading such a plan gathers these texts under the
step's `languages`, together with the plan's name under `plan`, and a stored step keeps them. The
program shows its own language, a protocol its own (`plan_name` for the plan's name, the
question of an answer asked again); a language not given falls back to English, then to the first
one written. The plan editor offers a second language beside the program's, preset to one the plan
already gives (`ui/plan_text_pair.py`); each text then has a field for it beneath. Written in both,
a text is kept per language; emptied down to the program's language, it is kept once again.

`tests/test_l10n.py` requires, for every marked text and every word of the supplied plans and
instructions, a German entry with the same placeholders, and reports entries that nothing
uses.

## Instrument abstraction

Three layers: driver, mapping, vocabulary. In detail and with the example of a
sound level meter in [hardware-abstraction.md](hardware-abstraction.md).

`devices/base.py` defines `MeterDriver`: `identify()`, `read_clock()`, `read_measurements()`
and optionally `subscribe_live()`. The interface only reads. It can neither start a measurement
nor change instrument settings, because the inspector does that at the instrument. The one
exception is an instrument that applies nothing to the installation, a climate sensor: with the
capability `TAKE` the application takes its latest reading when the tester asks for it. A new instrument
is a new driver in `devices/registry.py`; the application stays unchanged. Only its mapping knows the codes of the
instrument (`devices/profitest_prime/mapping.py`); functions, results,
quantities, result words and settings are named in the app after their vocabulary
(`okeydocu/vocabulary/`, `data/vocabulary/*.yaml`).

When a campaign starts with an instrument, the instrument identity, the clock offset and the measurements
already present are recorded. After that only what is new is fetched, with corrected time.

### Several instruments in a campaign

A campaign is opened with its own instrument, or by hand without one. Further instruments are
booked in beside it at any time and booked out again while none of the campaign's readings came
from them (“Instruments → Book in or out …”, `ui/instrument_booking.py`). The card lists the
instruments booked, the one measured with in bold, to choose or book out, and below them the
instruments known here that can be added, narrowed by a search and several picked at once. The
campaign's own instrument stays in the campaign row, slot 0; each further one is a row of
`campaign_instruments` with its driver, identity, clock offset and the moment it was booked,
its slot the row's id (`campaign/instruments.py`). A reading names its instrument by source
(`device:<driver>`) and serial number, and `receive(..., slot=)` files it with that instrument's
identity and offset. The table belongs to the seal: its rows are sealed with the campaign, and
a campaign without further instruments is sealed exactly as one with a single instrument.

An instrument booked beside another never becomes the campaign's own (`DriverInfo.companion`):
when the own one leaves, the campaign is measured by hand with the others still beside it. Such
instruments are not offered as the source of a new campaign. Every instrument counts the same
in the report: the template block `devices` repeats its blocks for each, as `steps` does for
each step, and the fields of `device` stand for the instrument of the repetition. Outside a
repetition `device` is the campaign's own.

### Inspection areas

A campaign holds one or more inspection areas, fields with their own measurements and their
own condition for closing: electrical safety, noise emission (`campaign/areas.py`). They are
booked like instruments, in the card “Campaign → Inspection areas …” or from their row in the
setup of the campaign (`ui/area_booking.py`); the setup lists them. Booking out leaves no trace and asks for
nothing. An area booked but not inspected this time is omitted instead: it stays in the record,
so “Omit …” first asks why in a line below the list. It is taken up again with a click. An area leaves, or is omitted, only
while nothing of the campaign was measured in it, and a campaign keeps at least one.

A campaign without a row in `campaign_areas` covers electrical safety alone. The rows appear
with the first change and go again when the campaign is back to that, so such a campaign is
sealed exactly as before; the rows of a closed campaign are sealed with it and frozen by
triggers. Closing asks every area that is booked and not omitted: electrical safety its steps,
points and assignments as before, every other area for what it lacks; the closing row names
each.
Only a campaign that inspected electrical safety starts the interval of its element anew, so a
campaign for noise alone leaves the next electrical inspection where it was.

### Measuring tasks

A measuring task says what somebody in a role has to measure, by which rule, and what the
program brings for it. Roles and tasks are data, `data/tasks.yaml`, read by
`campaign/task_catalog.py`; the program knows none of them by name. A role states its title,
what it does with the object and, by the way the object is supplied, where its measurements
begin. A task names its role, the rule that asks for it by code and clause, its inspection
area, and either a test plan by key or measuring functions in the order of the work; a
function may state how often it is due and a condition that decides whether it is due at all.
A role is offered once a task names it, so a further field of work enters by entries in the
catalogue and by its plans, without a change to the program. The texts of the catalogue are
English and translated like those of the plans.

The tasks chosen for a campaign stand in `campaign_tasks`, sealed with it and frozen by
triggers (`campaign/measuring_tasks.py`). Choosing a task assigns its plan, whose block the
row keeps, and books its area, or takes it up again where it was omitted. A task goes as it
came: with its plan, and with its area where no other task chosen names it and nothing was
measured in it. A task something was measured or answered for stays. Removing a plan from the
campaign takes the task that brought it along.

The functions of a task are worked in the order given. One is done once it was measured as
often as the task asks. One whose condition says no is left out; the conditions are functions
of the program by name (`CONDITIONS`), each true, false, or not known yet. The next is the
first open one of which nothing was measured, else the first open at all: so a check that
frames a series comes first, and again once everything between is there.

The card “Campaign → Measuring task …”, also behind “Choose …” at the heading of the section,
chooses them (`ui/task_card.py`). It asks for the role
with one button each; where the catalogue offers a single role, that one stands as a heading.
Below, each task of the role has a tick, its rule, and what it brings: the steps of its plan
or the number of its kinds of measurement. A campaign measures in one role, so taking another
leaves the tasks of the first. A task begun keeps its tick and holds the role. Where the role
states where its measurements begin, the card names how the object of the campaign is
supplied and says it.

The section “Measuring task” is the first of the side panel (`ui/task_panel.py`). It names the
role, or says that no task is chosen yet. The test plans follow, a plan a task brought under
the title and the rule of that task, any other under its own name; the list is as high as its
plans and, without one, absent together with what runs and removes a plan. Each task measured
function by function follows with its rule, its functions as numbered steps
(`ui/step_list.py`), its note and what it has to declare. A step done carries the tick, one
not due the dash, the next the arrow. The choice of the measure row shows the same functions
with the same numbers; clicking a step sets its function there, and the function set there is
the step marked as chosen. The functions are named as the guide of a booked instrument names
them, else by the vocabulary. “Assign test plan …” stands last. An ended campaign shows the
section without what changes it.

A campaign can start with its tasks: the start dialog has a row “Measuring task”
(`ui/task_choice.py`) that says role and number of what is chosen and opens the same card,
there for the installation chosen, as the campaign does not exist yet. The keys wait in the
row; creating the campaign chooses them, which assigns plans and books areas. Tasks chosen set
the plan of the dialog to none, as they bring their plans; a plan picked beside them comes on
top, unless a task brings that very plan. A repeat inspection and a campaign template bring
their own list and close the row. The role is working knowledge, not a result: it stands in
the section and in the status bar, and no report states it.

### Climate sensor

`devices/climate/` reads a small Bluetooth LE thermometer and hygrometer, such as the Xiaomi
LYWSD03MMC running the open pvvx firmware. It talks to BlueZ over D-Bus (`jeepney`,
`bluez.py`), every call with a timeout, every listening turn bounded in time and messages.
The sensor sends its readings openly in advertisements; `protocols.py` reads BTHome v2, the
pvvx format and the ATC1441 format, each by its 16-bit service UUID, and the firmware a sensor
is sold with is read over a connection (`commands.py`). A further protocol is one entry in
`PROTOCOLS`.

A sensor is enrolled once (“Settings → Instruments …”, where “Add instrument” offers every kind
in one searchable choice, `ui/instrument_adding.py`; the card is `ui/sensor_enrolment.py`): the
sensors in reach are listed, the one chosen shows itself on its
display (the pvvx command 0x22 shows a number and a face for a few seconds and stores nothing),
and it is kept under a name of the tester's choosing, which it also takes on as its Bluetooth
name. Address, name and what the sensor told of itself are kept in `climate-sensors.json` in
the user's data folder, never with the program; only enrolled sensors are offered.

The guided measurement “Ambient conditions” points the sensor out, lays it out in free air at
the equipment and watches it settle: it counts as settled once its temperature has moved by
less than 0.1 °C for a minute (`settling.py`). Only then is the reading taken. The measurement
has no verdict; outside 0 to 35 °C or far from 20 °C the window says what that means for the
test. The report's head names the latest such measurement as the test conditions, with its
time and the sensor that took it, and the list of instruments marks the sensor as not
calibrated, its values for information.

### WEATHERmeter

`devices/weathermeter/` reads the Tempest (WeatherFlow) WEATHERmeter, a hand-held meter of
wind, temperature, humidity and air pressure. It sends no readings openly: it is woken by a
short press of its centre button, and once a program connects and switches on the
notifications of characteristic `961f0005`, a packet of 16 bytes arrives every second
(`protocol.py`: wind in mm/s, temperature in tenths of a degree, humidity in percent, pressure
in tenths of a hectopascal). Nothing is written to it beyond that. The driver holds the
connection while its window is open and connects anew whenever the meter is woken again; a
meter left without a connection switches itself off. It has no display, so it is pointed out
by connecting to it. Its readings settle like those of the climate sensors, with a step of
0.15 °C, since tenths flicker by one while the air stands. The meters enrolled are kept in
`weathermeters.json` in the user's data folder.

Sensors of every model are found in one search (`devices/sensor_search.py`): BlueZ does not
start a second search of the same program beside a first one, so each model only recognises
its own among the advertisements heard (`Enrolment.recognise`). The settings offer the class
"Every sensor" before the single models.

### Brymen BM877, read by eye

`devices/brymen/` describes the Brymen BM877, an insulation tester and multimeter without any
interface. The program never connects to it (`DriverInfo.manual`). It is registered once in the
settings with its serial number, a name and the dates of its calibration certificate
(`Registration`, `devices/manual_known.py`, kept in `manual-instruments.json` in the user's data
folder), offered like any instrument, and can carry a campaign of its own, for instance while
the PROFITEST PRIME is away for calibration, or be booked beside another. A campaign it carries
is opened from its registration and never waits for an instrument to answer.

Its guides run through the same stations as the PRIME's, rotary switch, test leads, preparation,
keys and measuring, and end in a station of their own, `read` (`ui/station_read.py`,
`ui/read_form.py`): the tester types in what the display shows, unit by unit, with ">" where it
shows its range exceeded. A figure the meter cannot show at all is refused; a figure that
bounds the measurement has a limit beside it, proposed by the guide (1 MΩ for insulation) or the
element (the protective conductor's limit by length and cross-section), and the verdict follows.
The figures go out like a reading pushed by an instrument and are filed as this meter's, with
its serial number. Voltage and insulation are read off pair by pair of conductors (`Guide.paths`), as far
as the test point has them: the next pair still open is offered, each reading carries its
pair, and once all are stored the station says where to measure next. A click on the drawn dial says where the tester has turned the switch, as the
meter reports nothing. At a motor or generator the limits proposed follow IEC 60034-27-4
(`campaign/winding_limits.py`): an insulation resistance of 5 MΩ below 1 000 V rated and
100 MΩ above, a polarization index of 2.0 only for high-voltage windings, and none for the
dielectric absorption ratio, for which the standard knows no criterion.

The meter is drawn upright, after measures taken off a photo, in shapes of its own and without
its maker's logo (`tools/bm877-svg.py` writes `devices/brymen/panel/`). It stands beside the
test point, its leads red and black from single jacks at its foot (`PanelDrawing.upright`,
`jacks`). Earth continuity and insulation are measured with the remote probe, which carries a
TEST button of its own: the test is started at the test point, and the hands stay on the
measurement. It is drawn with that button on its grip and with its plug reaching over the
button's contacts above the jack (lead tool `remote`). Its segment display (`devices/lcd.py`, `ui/lcd_art.py`) draws every digit from seven
segments, unlit ones faintly as on the glass, with the secondary reading, the symbols and the
bar graph; it shows the test voltage selected, TEST while measuring, and after reading the
figures typed in, with PASS or FAIL where COMPARE judges them. The guides are AC voltage with
frequency, DC voltage, resistance, protective conductor resistance with at least 200 mA
(IEC 61557-4), insulation resistance at 50 to 1000 V (IEC 61557-2), polarization index and
dielectric absorption ratio.

### PCE-428 and PCE-SC 43, read by eye

`devices/pce/` describes the sound level meter PCE-428, class 2 to IEC 61672-1, and the sound
calibrator PCE-SC 43, class 2 to IEC 60942, 94, 104 and 114 dB at 1 kHz. Both are registered
like the BM877 (`devices/read_by_eye.py` holds what every such model shares). A driver names its
class (`DriverInfo.accuracy`, `accuracy_class`), which the info card and the report show
(`device.accuracy`). The calibrator measures nothing (`DriverInfo.calibrator`): it is booked
beside the meter and never becomes a campaign's own instrument. The meter has a serial interface
and a USB modem mode, but its manual lists no commands, so it is read by eye.

Its drawings come from `tools/pce428-svg.py`, `tools/sc43-svg.py` and
`tools/pce-attachments-svg.py`, after measures taken off the maker's front view. A drawing
need not have a dial: `PanelDrawing.knob` is then empty and the panel takes no click. What is
put on the instrument for a while, the windscreen or the calibrator on the microphone, is an
`Attachment` of the drawing, drawn over the front where a station has it on
(`Station.attached`) and pointed at like any part.

The guided calibration check (`devices/pce/guides.py`) takes the windscreen off, puts the
calibrator on, waits for the level and reads it off. Beside the meter, where an electrical guide
shows the test point, it shows the calibrator with 94 dB lit (`ui/test_object_sound.py`). The
check belongs to the noise emission area (`campaign/areas.py`, `area_of`), whose closing asks
for a check before and after each series, the two within 0.5 dB, or the series is void
(`campaign/noise_checks.py`, after EN ISO 11202, 4.2). A calibrator of a class below 1 is named
as a departure in the status bar, without blocking.

At the workplace the meter takes two guided readings (EN ISO 11202): the background noise
with the machine off and the level with it running, each giving L_Aeq, L_Cpeak, L_AFmax and the
measuring time. The meter is set up once with three profiles, so one run shows all three. A
workplace is an element of its own below the machine (kind `workplace`), stating the posture,
which sets the height of the microphone, and the nearest and farthest distance to the main
source, which the environmental correction K3 needs. Beside the meter the guide draws the
workplace (`ui/test_object_workplace.py`): machine and main source, the microphone on its tripod
at the height of the head, the operator only outlined. A guide that `asks_state` takes the
machine's operating state with the figures, stored as the parameter `operating_state`; the read
form offers the states typed so far in the campaign, so repetitions keep one wording.

A noise measurement needs the site it is taken in, with its equivalent absorption area A
(`campaign/acoustics.py`). Sites are kept under Settings → Measuring sites (`ui/sites_page.py`,
tables `sites` and `site_checks`): size, open faces and every qualification with method, date,
state and A, the newest counting. The approximate method of EN ISO 3744, A.3.5, takes alpha from
its table A.1 and counts open faces fully; it holds only where length and width are below three
times the height. A campaign that measures noise chooses a site from its setup and keeps a copy of
it as it stood (`campaign/site_choice.py`, table `campaign_site`), sealed with the campaign, so a
later change of the site leaves the record as it was. A site may also be measured by the direct
method of EN ISO 3744, A.3.4: one steady source, a loudspeaker will do, read on a hemisphere of
radius r once outdoors over hard ground and once at the site; equation A.6 gives A from the rise
of the energetic means, without a known sound power of the source.

The result at the workplaces follows EN ISO 11202 (`campaign/workplace_eval.py`): by workplace and
operating state the readings are averaged energetically, the background noise gives dL and K1,
the distances of the workplace and A give K3 after annex A.1, and LpA = L'pA - K1 - K3 with the
highest LpCpeak. Grade 2 needs a meter of class 1, dL of 6 dB and K3 at the farthest distance of
4 dB at most, otherwise grade 3; U = 1.6 sigma_tot from sigma_R0 of the grade and the spread of
the repetitions. The card behind "Result …" in the closing row (`ui/noise_result.py`) lists every step
and what the Machinery Regulation asks to be declared. Closing waits for a site with A, a level at
a workplace, its background noise and its distances.

The report carries the same through the template block `noise` (`reporting/noise_nodes.py`): site
with its absorption area, calibration checks, the result table and what is to be declared, the
departures from the norms below. `{{ campaign.areas }}` names the inspection areas, an omitted one
with its reason, and stays empty for a campaign of electrical safety alone. Noise readings are
figures, not passes: they stay out of the overall verdict, and a campaign of noise alone says
that its emission was determined. The drawing of the workplace takes the posture the workplace
states: seated, a seat and the microphone 0.80 m above it.

The sound power follows EN ISO 3746 (`campaign/power_surface.py`, `campaign/power_eval.py`).
A machine states its reference box (width, depth, height), its placement, free-standing, at a
wall or in a corner, and the measuring distance d, 1 m where none is given. The faces of the
measurement surface that do not stand on a wall sum up to the standard's S; each is divided into
the fewest equal rectangles with sides of at most 3 d, a microphone in the middle of each,
numbered front, right, back, left, top. The guides "Sound pressure level on the measurement
surface" and its background noise read position by position, the read form offering the next
position still open (`Guide.positions`, parameter `position`), beside a plan of the surface with
the positions numbered (`ui/test_object_surface.py`). The levels are averaged by the share of
the surface each position stands for; K1 vanishes above 10 dB, K2 comes from the site's A and
must not exceed 7 dB; LWA = Lp - K1 - K2 + 10 lg S. Where a workplace exceeds 80 dB(A), closing
waits for LWA, as the Machinery Regulation asks it declared.

The noise emission declaration is a shipped report template of its own
(`data/templates/noise_declaration.yaml`), chosen for a campaign like any other: the machine, the
block `declaration` (`campaign/noise_declaration.py`) with the declared dual-number values after
EN ISO 4871, L and K each rounded half up to whole decibels, K the expanded uncertainty of the
measurement, and the sentences for the instructions for use, only those that apply: LpA or that
it does not exceed 70 dB(A), LpCpeak or that it does not exceed 130 dB(C), LWA or that it need
not be declared, the operating conditions and the standards measured to.

### PROFITEST PRIME

USB CDC at 115200 8N1 or Bluetooth over an RFCOMM socket (channel 1). The inspector only chooses the
instrument; the app does not show ports and addresses. `discovery.py` finds it through the USB ID
(1CD7:0117) and among the paired devices of BlueZ; a paired instrument is also in the
list when it is switched off. Internally the port is called `/dev/ttyACM0` or `bt:<address>`.

Once, the dialog under “Settings” sets up the Bluetooth pairing. For this `pairing.py` drives
`bluetoothctl` with an agent for the PIN. The PIN is not stored.

A campaign starts in every switch position in which the clock can be set. The
instrument memory is not read in doing so, because over Bluetooth that takes 15 s and needs the position Setup.
Instead time separates old and new: new is what lies from `stored_since` on.

Instrument accesses run through `run_busy()` outside the GUI thread. The database connection belongs to
the GUI thread, so the workers only read from the instrument and storing follows afterwards.

**Instrument texts:** measurements keep the TS codes the instrument sends for measured quantities and
settings, as IZYTRONIQ does too (there with the prefix `PROFITEST_`). The words for them are in the
translation file of the instrument (`DATABASEXML:GET:TRANSLATIONFILE`, 12 languages, about one minute over
Bluetooth). When setting up through “Settings → Instruments”, over Bluetooth after pairing or over
USB with “Set up …”, the program checks what is present and transfers what is missing
(`ui/instrument_prepare.py`, tables `device_texts` and `device_text_sets`). The texts apply to the
firmware with which they were read; if a campaign start finds a different firmware, the same
comparison follows with a waiting window. Settings are shown in words, such as “RLO - Polung: Automatische
Umpolung”; without texts the code stays. The IZYTRONIQ import keys settings by code in the same way,
conductor references neutrally as `conductor`. The manufacturer texts belong to the local data, never into the repo.
Settings the vocabulary knows are stored under its key instead of the code (`mapping.SETTINGS`):
the RCD type, the rated residual current and the rated current of an RCD test, so they can be held
against the element.

**RCD tests against their RCD** (`campaign/setting_check.py`): only RCD tests are checked. Their
settings describe the RCD: the nearest element at or above the measured one whose kind has an RCD
type, or, where none stands there, the RCD in front that the installation states. Each setting that element states is compared with it: numbers in base units, so 30 mA meets a
feature of 30 in mA; words without spaces, dashes and a leading “Typ”, so “A - EV” is not “A”. A
value that is not known, or a code without words, is not compared. An RCD test without an RCD
element is a finding, and so is an RCD that does not state type, rated residual current or rated
current. Before measuring, the instructions name the values of the RCD (“RCD type: A”), “as on the
rating plate” where it states none, and warn when the chosen place has no RCD; a point of a repeat
inspection takes them from the element instead of from the measurement back then. A pushed
measurement with a finding opens a warning window at once (`ui/setting_warning.py`), while further
readings keep arriving. In the table its row stays orange with the findings as tooltip, the closing
row of the campaign counts such measurements with a link to the next one, and an import or fetch names
their number. The check runs on display, so correcting the element's data or the place a reading is
booked on takes the mark away. The report states the settings as they were and judges nothing about
them.

**Test and instrument log:** “Settings → Instruments → Test …” connects briefly and checks
connection, instrument ID, calibration, clock, rotary switch, subscribing to and unsubscribing from Push/Print and the
instrument texts (`devices/instrument_check.py`, `ui/instrument_test.py`). Nothing is set or measured
in doing so; a deviating clock or an overdue calibration is a notice, not an error. Every run
stays in `instrument_tests`. “Instrument log …” shows per serial number the history from these runs
and the campaigns in which the instrument was used, with firmware, calibration and the deviation of the
clock as found before setting it (`campaign/instrument_history.py`, `ui/instrument_log.py`).
The log needs no connection.

`transport.py` keeps a fixed list of allowed commands: read commands, the three commands of the
push mode, the query of the rotary switch and the three lines of a value entry. Everything else is rejected before sending, because write commands replace the
instrument contents and an unknown command could trigger a measurement with real test voltage.

**Value entry:** `enter_value()` types a value into the entry field the operator has opened on the
instrument, such as the editable limit at the end of a limit list (`value_entry.py`). `USERINPUT`
puts text into the buffer of the barcode scanner, which the instrument reads 200 ms after the last
character. With the on-screen keyboard open, plain text goes into the field; text framed by stars is
a scanner command. The driver sends `*DEL*ALL*` (empty the field), the value and `*OK*` (the
keyboard's Enter), 0.6 s apart. The value holds only digits, point and slash, the characters of the
instrument's keyboard; the instrument does not check what the scanner types. No other star command is
sent: none presses a key or starts a measurement, and `*EDIT*OBJ*` sets the current database object
without a check, after which a search walks the object tree in a circle and stops the instrument
until its power is cut. A value equal to a fixed entry of the list selects that entry. In the
measuring window, "Send a value …" beside an open list asks for the number
(`ui/typed_value.py`); once the instrument has taken it, the drawn list shows it as taken over.
For a protective conductor limit in ohms, the number the element gives stands in the field, from
length and cross-section of its supply cable (`conductor_limit`), as the guide proposes it.

A reader thread owns the connection and separates replies from unsolicited events. Commands
run one at a time; replies are matched through the command echo. Commands without an XML form reply with
a text line without echo.

**Rotary switch:** `read_selector()` returns the position and the possible functions. It is queried only at
fixed points: when a step is set up and at the press of a button, never continuously and never during a
step that is measuring. The instrument writes an event piece by piece, and nothing keeps a reply from
landing in the middle of it.

**Push/Print:** `subscribe_live()` switches the mode on. Every press of Save produces one event; the
measurement goes to the callback first, the acknowledgement after that. A push does not stay in the instrument memory,
so the receiver has the only copy. That is why even an unreadable record is delivered unchanged
as the function `unreadable`. The driver leaves the mode on closing, at
program exit, and after a crash on the next connect. If the connection breaks, it reports this
and reconnects, but only to the same instrument. The callbacks run on a thread of their own.
Only the interface that subscribed can unsubscribe. If that fails, or the
connection comes back by another route, the app asks to switch the instrument off and on again.

- Stored measurements are fetched on request, not continuously: the instrument shows
  a screen of its own meanwhile. It releases them only with the rotary switch at Setup;
  otherwise error 402 comes.
- The instrument codes (`TSnnnn`) in `mapping.py` follow the translation file of the instrument. Unknown
  codes are kept as code and named from the instrument texts when shown.
- The instrument has only one voltage function. If it brings line-to-line voltages, it counts as
  phase sequence measurement `u3`. The phase sequence itself is in `VERIFICATION` and is stored as a neutral word
  (`right`, `left`), so that reports in any language stay possible.
- The instrument writes the ohm sign U+2126, not the Greek omega. `Quantity.parse`
  normalises the unit; `raw` keeps the original.
- `passed` only counts next to a limit. Pure information values such as the mains voltage come
  with `passed="false"` even in passed measurements.

## Import from IZYTRONIQ

`importing/izytron.py` reads a copy of the IZYTRONIQ database read-only and creates one test day as a
campaign, open like any other, with installation tree, measurements and visual inspection. The offset of the instrument clock
on that day is given by the call; it depends on the date. Times from visual inspections are already local time.
Department and contact person come along: the department of the installation (`Abstract_Device.Department`),
otherwise that of the contact person, and the first active contact person of the customer (`Contact`) with
phone, as a substitute mobile number, and e-mail. The cost centre that IZYTRONIQ keeps per test object
belongs to the customer; it is not taken over, because the cost centre of a campaign is the own one.

    python -m okeydocu.importing.izytron COPY.sqlite --offset -120

## Instrument clock

The clock of the instrument has no time zone and no daylight saving time, and loses about 35 s per month.
That is why `CampaignService.start()` sets it to the laptop time before every campaign, without asking.
The aim is that there is no offset. For this the laptop time must be right, that is, run via NTP.

Setting is verified: if a deviation of 3 s or more remains, the instrument counts as not read.

A campaign is created before the instrument is asked anything (`create(..., awaiting=True)`), so it
exists and stays open whatever the instrument does. The first contact (`ui/instrument_start.py`)
reads identity and clock and stores them with `take_start()`, together with the first entry in
`clock_checks`. While the instrument does not answer, a message offers “Try again” and “Connect later”;
a cancel counts as later. A campaign that `awaits_instrument()` is read the next time it is entered,
by resuming it from the header, the list or the overview.

In the normal case there is therefore no offset, and the user interface shows nothing about the clock: the
status display appears only for an unchecked or deviating clock, the report line “Instrument clock”
only when an offset has actually corrected times. “Instrument → Set clock …” checks and sets
after asking, in any position of the rotary switch. A push does not stay in the instrument memory; if the
connection has run without interruption since the start of the campaign, nothing with the old time is there, and
the clock is set directly. After an abort, a pause or a restart of the program it first fetches
what is stored in the instrument; this fetch needs the position Setup. The offset is kept as a safeguard. `clock_checks` records every check, every measurement
stores its offset (`clock_offset_s`) next to `device_time` and `local_time`. It is needed
for instruments without a settable clock, for a deviation during the campaign and for measurements of an
earlier day, whose offset can be given by hand. If the clock is set during a campaign,
the app asks beforehand and first fetches the measurements from the instrument that still carry the old time.

## Measurement campaign

The main window is ordered by the work, not by kinds of data. In the middle is the
chosen campaign (`ui/campaign_page.py`) with its measured values, on the right, collapsible, the measuring
task with the test plans, location, chosen measurement, its readings, its attachments, photos and reports
(`ui/side_panel.py`). The editor of the
measurement hands its table of readings and its attachments to sections of their own
(`ui/campaign_detail.py`), whose headings count what they hold; for an open point, a run or no row they
stay hidden. Sections without content shrink there to a grey line that says what would appear there;
only open sections with content get free height. The sections stand on each other as the rows of one
table: the first on show begins the frame, each closes it below for the next. The photo timeline
below the board is a block of its own in a closed frame.

The list of all campaigns (`ui/campaign_list.py`) does not lie permanently next to the work, and
neither does the setup of the campaign on screen (`ui/campaign_setup.py`). Each waits behind a
tab at the left window edge (`ui/edge_rail.py`), its name written upwards, and the page keeps
the width of the tabs free. Their field slides over the content as a drawer
(`ui/edge_drawer.py`) while the mouse is on its tab or on the field, and goes when the mouse
leaves; the bare window edge shows the field shown last, so in the maximised window it is
enough to push the mouse to the screen edge. A click on the tab, or F9 for the list and
Shift+F9 for the setup, holds the field until the same click or key or Escape sends it away.
The mouse is polled at intervals, not tracked, so that no widget has to report its movements.
“View → Pin campaign list” puts the list fixed next to the pages and takes its tab away; its
width is then kept across a restart. The tab of the setup is there while a campaign is on
screen. The button with the house before the title leads to the overview.

The setup names what the campaign is run with, a row each, the name dimmed above its value:
customer and installation, job and contact person, inspector, inspection areas, the measuring
site of a noise measurement, the instruments (`ui/campaign_lines.py`). The pencil at the right
edge of a row opens what changes it; an ended campaign shows its setup without pencils.

A customer's installation exists once, with its structure; every campaign against it is an order
of its own, with its job number and contact person. The list therefore stands as a tree: customers
by name, below each the installations campaigns were run on (by their place, so a campaign on a
part of an installation names its path), and below those the orders, the open ones first, then
the newest. An order shows its title, its job number and contact person, and when it was started
with how many measurements (`ui/campaign_items.py`). Folded customers and installations stay
folded across a refresh until one of their orders is shown. In the master data, an element
lists the orders run on it below its form (`ui/asset_orders.py`); a double click shows one in the
main window, and “New campaign …” starts one on that element.

To the left of the measured values is the structure of the installation like folders in a file manager
(`ui/structure_tree.py`): dragging rows of the table onto an element rebooks them; context menu, F2,
Del and Ins work on the tree. Without a mouse, “Move to …” in the context menu of a row rebooks
(`ui/move_overlay.py`). The number per element is “this inspection / last inspection”. Tree and table
are in a drawn frame (`ui/board.py`): one toolbar of equal height each, then the header rows
of tree and table on one line. Every line in the frame runs from one line to another: the
toolbars are ruled off below, and the rule between the panes is a bare line from the frame
above to the frame below, grabbed a few pixels to either side. The toolbar of the table says
how many rows there are and what all of them have in common, a line that fades out where the
filter field at its end leaves it no room; edit, photo, move and delete of a row are in its
context menu and on F2 and Del, so nothing stands permanently greyed out in the picture.
Explanatory sentences are tooltips, such as at the header “Structure”. Between the main blocks
of the window lie 8 px of window background; a stored splitter position does not change that.

The campaign page is worked from top to bottom (rules in [gui-design.md](gui-design.md)). Its
head (`ui/campaign_header.py`) stands free: the title and one line with customer, installation,
job and contact person, cut where the room ends. Below it the middle is one table: blocks
(`ui/framed.py`) standing on each other without room between them, in one frame, a line
between the rows. The first row is where measuring starts (`FreeRunView` in
`ui/campaign_views.py`): the instrument the guides are for, pausing or resuming, the choice of
a guided measurement with its button, and entering a measurement by hand. The row stands in a
tint of the highlight colour and its guide button in that colour (`ui/primary.py`); paused,
the button that brings the instrument back takes that part. Running a plan, the plan and its
buttons stand in the same place and tint (`ui/plan_run.py`). An ended campaign has no such
row, and the board begins the frame. The board, or steps and wizard of a plan, continue the
table, and the row that ends the campaign closes it (`ui/closing_row.py`): left what is left
before ending, right the result of an inspection area, the preview of the report and the
button that ends the campaign, or the one that creates the report once it is ended. An entry of
what is left that leads to its rows is a link; a note carries a triangle, a defect a disc, the
end reached a tick (`ui/campaign_checks.py`). With the photo timeline shown below the board,
the closing row is a block of its own below the timeline. One unit (`UNIT` in `ui/board.py`)
lies between a frame and what stands in it, two between controls in a row, so the contents of
all rows begin and end on the same two lines down the window. A text that may run out of room
is one line and ends in an ellipsis or fades out (`ui/elided_label.py`), so no row changes its
height. No block touches the border of the window.

Frames and rules are laid on the pixels of the screen (`ui/pixel_lines.py`). A window scaled by
a fraction, 125 % for example, puts the edges of a widget between two pixels; a line drawn in
the widget's own units can then fall on the pixel outside the widget and vanish, or come out
twice as thick as its neighbour. The area of the widget is therefore rounded first, the way Qt
rounds it, and each line is laid along an edge of that area, as thick as the whole part of the
scale. A frame lies on the pixels next to its inside, a rule on the last pixels of its bar, so
lines of widgets that touch meet. The rule between two panes fills its handle; where the handle
covers a pixel more, the line spreads over it, lighter.

Measuring function, measurement and test run are three levels. The measuring function says what is measured
(RISO, RLO). A measurement is a result, a measured value or the answer to a question. A
test run (table `runs`, `campaign/runs.py`) is a named sequence of such steps, for example a
visual inspection by questionnaire: the measurement points to it with `run_id` and names in `step_name`
its step (“Accessibility”). The IZYTRONIQ import creates a test run for every inspection entered at the PC;
measurements from the instrument stay single. In the table a test run is one
row with name, number of steps and defects (`ui/measurement_runs.py`); a click on the time
folds the steps open below it. When sorting they stay below their head, whatever the
column and whatever the direction. Moving the row moves all steps. In the seal,
test run and step name appear only where they exist, so that older seals stay valid.

The user interface speaks of measurements and inspections, not of functions: what is measured are
measured quantities with value, unit and limits, assessed together. The column “Designation” names the
measured quantity (RISO) or, for an inspection, the step (Accessibility). Internally the key stays
`function`, because instrument and report distinguish by it.

A repeat inspection (`campaign/repeat.py`, `campaign/repeat_checks.py`) turns the last
ended campaign of the same installation into a list of open points. They lie as steps with the
plan key `repeat` in the campaign and carry element, designation, limits and settings
of the measurement back then, its origin, hint and remark, but no measured value. The list is
filled in any order; there is no guided sequence: every measurement that arrives, by
Push/Print, by hand or by rebooking, takes the open point at the same element with the same
designation; several such points are separated by the conductor (L1-PE, …). If a limit or setting
differs from last time, ending the campaign requires a reason; the program sets nothing at the instrument,
it only checks what arrived. A point can be skipped with a reason. The campaign can be ended as soon as
no point is open any more. Open points are grey in the table (`ui/campaign_points.py`), the
structure tree shows with “now / last time” where something is still missing. When chosen, a point shows in the
side panel (`ui/repeat_point.py`) what is to be measured, the hint from last time to take over,
edit or discard, the remark from back then and the photos of the measurement back then; new
measured values then land at its element. Below a measurement that has taken a point, the
values from last time appear only after that, with a notice on a marked change (`ui/repeat_compare.py`).

Besides the remark that appears in the report, every measurement has a hint on how it was carried out. It
comes back at the next repeat as the hint for the point. The report shows it only beneath the
measurement's photos marked as a notice, before the texts of their marks, and in the remark of the
notices table (`reporting/footnotes.py`, `photo_texts`).

In the measurement box, instead of a long path, the booked element is shown with its icon, above it small
and shortened from the left the way to it (`ui/place_line.py`). The pen next to it rebooks the measurement,
the name shows the element in the tree. Only a measurement without an element shows the free location text.

Overlays that change something have “Apply” and “Cancel”; only “Apply” saves. This
also holds for the properties of an element, whose form in the master data, in contrast, stores every finished field
at once. Lists in which every change has its own dialog close with “Back”.

Left in the closing row is what remains before the campaign can be ended (`ui/campaign_checks.py`):
measurements without location, defects and open points, or that it can be ended. “without location” jumps to
these measurements, “defects” from defect to defect; the tooltip names the open points.

The columns of the measured value table are managed by `ui/table_columns.py`: dragging at the header arranges
them, a click sorts. The context menu of the header sorts by the clicked column
and shows and hides columns. Time, photo count and measured value sort by their value instead of by
the text, measured values first by function, then by magnitude. A column whose value is the same in all rows
gives way to the line above the table as long as “Name equal values above the table” is
on; columns hidden by hand stay away in any case. Arrangement, sorting and selection
apply per view and are kept for the next start. Every row begins with a mark for its
verdict (`ui/verdict_marks.py`) that differs in shape and colour, even when the column
“Verdict” is shown above as a common value. For inspection questions the answer stands before the question
(`ui/measurement_cells.py`), such as “no – Is complete circuit documentation available?”.

With a test plan, connection diagram and instructions of the step are above the measured values;
the guided measurement leads through a measurement, and F1 shows help for the place (see Help).
The status bar says the state in segments, so it is always in view (`ui/status_segments.py`):
the campaign, open or ended; the role it measures in once a task is chosen, with the tasks in
its tool tip; the instrument with its state in a word (`ui/instrument_state.py`),
connected, not connected, paused, measuring for another campaign, read by eye, with a green or
red mark for the connection and the sentence on what to do in its tool tip; the instrument
clock while it asks for attention; and notes that depart from a rule without standing in the
way of ending, each behind a triangle.

Without a chosen campaign the middle shows the overview (`ui/dashboard.py`): open and
closed measurements separately as cards with their next step, a search over all of them and
tiles for master data, test plans, templates, archive, users and instrument. The order follows
the data (start, last measurement, closing, last report); the campaign for which
measuring is going on is always in front. The program starts there; “Overview” (Alt+Home) leads back
without interrupting a running measurement.

Title and installation of an open campaign are changed by “Edit campaign …” (`ui/campaign_edit.py`). The
installation may only change if afterwards no measurement and no file is attached to a location outside the new
installation (`misplaced` in `campaign/editing.py`); moving to the parent installation is therefore always possible.
“New campaign” and “Edit campaign” ask for contact person and order in the same way
(`ui/campaign_order.py`): job number and contact person are visible; department, extension,
e-mail and cost centre fold open below. A new campaign proposes the last contact of the customer;
cost centre and job number belong to one order and start empty. The header of the campaign names
customer, installation, job number and contact person.
“Next order …” in the context menu of an ended campaign (and in the menu “Campaign”) starts a new
order on the same installation that repeats exactly this one, not just the last one ended,
and takes over its contact person; its job number starts empty.
A right click in the campaign list offers what is currently possible with the campaign.
A campaign is deleted after asking; its folder with photos, files and reports goes
to the trash. For a sealed one an entry remains in `deleted_campaigns` with its seal
and an HMAC from the same key. The seal check of the next campaign accepts it. The
trigger `campaign_no_delete` lets a sealed campaign go only with this entry, so whoever deletes
bypassing the program still breaks the chain.
The change log stays on deletion; since SQLite reassigns IDs of deleted rows,
an entry belongs only to the measurement whose `device_uid` and campaign it carries.

What does not belong to the single campaign opens a window of its own next to it: master data, templates,
report archive and the search over all measured values. Buttons and menus share the same `QAction`,
so that they never offer something different.

Window sizes, splitters, collapsed sections and hidden bars are kept across a
restart (`ui/view_memory.py`). Splitters are stored while dragging, not on
exit: at that point, for example, the section of the guided step is often not visible at all and would come back without space.

**Viewing and measuring are separate.** A click in the list shows a campaign without touching the
instrument. Only “Resume measuring” or a double click gives it the instrument. The window therefore
remembers two campaigns: the one shown (`campaign_id`) and the one measuring (`live_id`). Whoever views another
campaign during a measurement interrupts nothing. Every reading carries the campaign to which its
session belongs and lands there, whatever is currently shown. Instrument actions are locked
as long as the instrument is measuring for another campaign.

As long as a campaign is measuring, `LiveSession` keeps the instrument in push mode and reconnects when it
disappears. A push goes first into `CampaignService.receive()`, which stores it at once, assigns it to the
active step or leaves it open. The connection is exclusive: for fetching from the instrument
and the clock check the session briefly steps aside (`ui/instrument_control.py`). Before closing
it is disconnected, so that no reading hits a closed record.

## Help

F1 opens a narrow window beside the window it is pressed in, with help for the place there:
the start page, a campaign, a page such as the master data, or the station of a guide
(`ui/context_help.py`). It names the place in a line, what the tester does there in a few
points, and the keys that work there, printed as the keyboard of the language prints them; a
guide's help links its measuring card. It follows the active window and the station while it is
open. The texts stand in `data/help.yaml`, by place, and are translated like every other text.

A measuring card holds on one page what to look up about a function (`ui/measuring_cards.py`,
"Help → Measuring cards …"): standards, the first sentence of why it is measured, the limit a
guide proposes, the pairs of conductors, per instrument the position of its rotary switch, what
to do beforehand, the caution and where to measure next. It is written from the basis, the
guides and the instruments, so nothing is kept twice; "PDF …" writes every card listed, one to
an A4 page, to take along. Where a manual is attached to the instrument measured with, the help
menu offers it too, opening in the desktop's viewer.

"Help → About OkeyDocu" (`ui/about_card.py`) names the program, its version and its licence, and
carries the two notices the README opens with: testing electrical installations and machines is
work for electrically skilled persons only, and the program comes without warranty, its
standards, limits and plans being researched with care and no legal advice.

## Guided measurement

Measuring without a plan, the campaign offers the measurements the instrument's driver has a
guide for (`ui/guide_starter.py`). The instrument to measure with stands beside it in a search
field (`ui/instrument_choice.py`), shown with a single instrument too, so it is always clear
which one measures. The menu Instruments (`ui/instrument_menu.py`) books instruments in or out,
picks the one to measure with among those booked or opens the same search, and sets the
instruments up; below, set off by a head with its name and serial number, it offers what
concerns that one instrument: its info with picture and calibration dates
(`ui/instrument_info.py`), reading its memory, setting its clock and its clock offset where it
is the instrument connected, and its documents. A manual is attached to the model and stands
with every instrument of it, a calibration certificate or another document to the one instrument
by driver and serial number (`devices/instrument_documents.py`,
`ui/instrument_documents_menu.py`). The files, PDF or images, are copied into the user's data
folder under `instrument-documents/`, named by their content, and listed in `instrument-
documents.json`; each opens in the desktop's viewer. The search lists the instruments booked,
each with a small picture drawn from its front panel (`ui/instrument_pictures.py`), its name and
the symbols of its measurements, and finds an instrument by name, maker, model, serial number,
kind or measurement. The choice of measurements then holds that instrument's guides only, so a
measurement two instruments can take is taken with the one chosen; a measurement searched for is
chosen with it. A guide opened otherwise, such as for a point of an inspection plan, comes from
the instrument chosen where it has one, else from the first booked that does. The first
measurement of a kind in a campaign opens its own window (`ui/measuring_window.py`) that leads
through the stations of the guide; no station can be skipped, but “Next” never waits for the
instrument, the tester confirms by going on. A later measurement of the same kind is a repeat
(`ui/repeat_run.py`): it runs the same stations and passes two of them by, the rotary switch
where the instrument already stands right and the leads where the probes go where they already
are. Where they are is what the run before left: the leads of the last guide of the run that
booked the campaign's latest reading of this kind (`campaign/last_measured.py`), and within a
run the leads of the station before. Supply, mode and limits and the measurement are shown every
time. The button that goes on keeps one width and one place for all its texts. The choice of
measurements shows for each the marking printed at its dial position, cut from the drawing of
the front panel (`ui/dial_icons.py`).

The guide belongs to the driver, because every instrument chooses, connects, sets and measures
in its own way. A guide (`devices/guide.py`) names a flow: stations of the kinds the application
knows, in any number and order. The application shows each kind in one way
(`ui/station_kinds.py`); the words, the parts of the panel to point at and the test point come
from the driver. A kind new to the application is added there once and is then open to every
driver; the user interface never imports a driver.

- **place** (`ui/place_station.py`), always first: the element measured at, chosen in the
  structure tree. The tree is the one of the campaign (`ui/structure_panel.py`) and is worked on
  in the same way: elements of every kind are made, renamed, moved, grouped and deleted while
  measuring. A guide that names an owner feature, such as the RCD type, is taken at the nearest
  element of a kind with that feature at or above the chosen one; where none stands there, one
  is entered and made below the chosen element, which is kept per campaign as the place for
  further new ones. What is typed at the element stays while the tree is worked on. The element
  kept becomes where the readings go. Opened with no element to book on, the tree marks none and
  the station cannot be left until one is picked, the installation itself included. Where a
  measurement needs an RCD and none stands at or above the chosen element, the station asks
  where the RCD stands (`ui/rcd_where.py`): in the installation, to be made on the way, or in
  front of it, in the building installation. An RCD in front is no element. Type, rated
  residual current and rated current are stated at the nearest element at or above that can
  state them, a machine, a device or a piece of equipment (`campaign/upstream_rcd.py`); the
  readings go to the element chosen, and the guide takes its variant at the supply, with the
  probes on the incoming terminals of the main switch
  (`devices/profitest_prime/guides_in_front.py`). An element that states an RCD in front is
  measured that way without being asked again.
- **select** (`ui/dial_station.py`): with a drawn dial and a position named, the knob turns there;
  otherwise the station says what to choose. The instrument is asked where it stands on entering
  the station and on request, never in a steady stream; a position that serves the measurement
  moves on by itself.
- **connect**: plug over its row of sockets, grey lead, probe on its terminal, laid one after the
  other. The test point is a drawing of its own per kind (`ui/test_object*.py`): an RCD, the
  terminals of a main switch, incoming or outgoing, a CEE plug with the machine housing, a
  monitoring device with its alarm lamp beside the terminals it watches, a touchable part,
  the cores of the supply cable. A drawing names every place a probe can go; the guide picks
  its own. A current clamp is a lead as well (`Lead.tool`): a round plug over its own socket
  and the clamp closed around a conductor in place of a probe. An RCD is drawn
  with the supply at its lower terminals and the outgoing circuit at the upper ones, where the
  probes go; screws show a cross recess. Each test point is drawn in the state the guide
  measures in (`Guide.live`): the handle of the main switch (`ui/switch_handle.py`), drawn
  beside the main switch's contact block and beside the RCD, lies across with “O OFF” in its
  window or stands upright with “I ON”, the lever of the RCD is up or down. Where the
  installation stays live, the place station shows the warning sign for electricity
  (`ui/warning_sign.py`, after ISO 7010 W012). The bench keeps room below the panel for the
  test point, its probes and the turns of the leads, so no lead leaves the picture.
- **prepare** and **configure**: what to do and which parts of the panel to use; configure can
  close in on parts, such as display and softkeys, and lists what the element states.
- **measure**: the keys in order; the station waits for the result of its own function and shows
  it once it has arrived. Results go on being stored by the campaign as usual.

The PROFITEST PRIME runs six stations: installation, rotary switch, test leads, supply, mode and
limits, measure. The simulator runs three: installation, function, measure; it has no panel
drawing, so the window shows the test point instead of the bench. The front panel is a drawing
of the driver package (`devices/profitest_prime/panel/`).

The display of the drawn panel shows what the instrument shows. A driver describes a view
(`devices/screen.py`): the function's sign, a reading, the measuring path or a small line per
row, and for each softkey what its row names, in the instrument's own short labels. A label can
stand for what the element states, such as the rated residual current of the RCD measured. The
application draws the view in its own strokes (`ui/screen_art.py`) into the part of the panel
the drawing names as its display, each row at the height of the softkey beside it, so the key a
guide points at stands next to its label. The display is dark while the element is chosen and
carries the share symbol at the measure station. A reading and a small line name the values
of a result they show, by the keys of the vocabulary: once the result has arrived, they carry
its values with the unit it came with in place of their dashes, and the measuring path names
the pair of conductors measured.

A softkey of a setting opens its setting list on the instrument, the second kind of view
(`SettingList`): the settings of that softkey in a column on the left, the choices of the
selected one on the right, page by page. The driver hands out the list of a view's softkey row
(`DriverInfo.setting_list`, for the PROFITEST PRIME `setting_lists.py`), and the view a
softkey row switches to at once, such as from one voltage to the three of a three-phase
supply (`DriverInfo.softkey_view`). A setting counts the pages the instrument has where not
all of them are known (`Setting.of`, `Setting.before`). At the station that sets the
instrument up, the softkeys of the drawn panel work as on the instrument
(`ui/list_station.py`), whether the guide names them or not: a click on a softkey that
switches the view shows the other view until the station is left, a click on the softkey
beside a setting opens its list on the drawn
display (`ui/list_art.py`); there the softkeys move the cursor up and down, pass to the
choices, where the third one confirms the choice under the cursor, and take the list over,
which closes it. The list keeps what was taken over, and a setting that describes the test
point shows on the view from then on; the element's own statement stays what it was. The
choice the element states, such as the rated residual current of the RCD, is framed, on the
page it stands on, and the softkeys that work a list are pointed at. A key clicked is shown
going down for a moment (`ui/key_press.py`). A link beside each such setting opens the list as
well and steps through its settings.

A guide names a setting by the softkey row that shows it, not by a key. Where several dial
positions serve one measurement, the guide names the view of each (`Guide.screens`); the view
shown is the one of the position the instrument reported, the softkey pointed at is the one
beside the row in that view, and a setting the view does not have is left out. So the RCD
tripping test points at the first softkey for the RCD data at IΔN and at the second at
IF+IΔN. A guide is served by its own position and by those it names a view for
(`Guide.served_at`), whatever else a position can produce: the four loop impedance positions
each have a guide of their own, with other probes and settings, and none passes for another.

What a measurement rests on belongs to its function, not to an instrument: `data/basis.yaml`
names per function the standards with their clauses, why the inspector takes the measurement and
where to measure next (`vocabulary/basis.py`). The station for mode and limits shows standards and purpose below
its settings, with the key block of the instrument alone in view; once a reading has arrived, the measure station says where further
readings are taken, each booked to the element it was taken at. Every driver's guide for a
function shows the same. Standards are codes and read the same in every language; the texts are
translated by the catalogues.

Where the element states what a limit follows from, the station proposes one and shows the
reckoning (`ui/limit_text.py`). For the protective conductor (`campaign/conductor_limit.py`) that
is the cable length and the cross-section: the resistance of the copper conductor plus a tenth of
an ohm for the contacts. On a plug this is the limit of the appliance tests, measured from the PE
contact of the plug, as the proposal says; these tests give a cord of
up to 1.5 mm² a fixed limit by its length instead and are a supplement where a machine is tested;
where the connection is not stated the sum is shown as what to expect. At a fixed connection
the protective conductor is measured from the PE bar of the machine, behind the supply cable,
so nothing is reckoned from the cable there. A reading from the plug to any point of a machine
runs over the supply cable of the machine, so an element that states no cable of its own is
reckoned with the cable of the nearest element above that states one
(`campaign/supply_cable.py`), and the reckoning names that element; length, cross-section and
material of two elements are never mixed. Where the element states the rated current and
the characteristic of its protective device, the station also names what supplementary
protective bonding may have at most (`campaign/bonding_limit.py`, EN 60204-1, A.1.3): 50 V
divided by the current that trips the device, taken as the upper end of the instantaneous
range its curve in the list of characteristics names; a fuse has no such range and gives no
value. Nothing is proposed from what the element does not state.

For the loop impedance the station tells what the protective device in front asks for
(`campaign/loop_limit.py`, EN 60204-1, A.1.2): the short-circuit current of the loop measured
cold has to reach one and a half times the current that trips the device, and the loop may have
two thirds of the voltage to earth divided by that current. The device is the nearest one stated
at or above the element the readings go to (`campaign/protection.py`), taken whole and named
where another element states it; what an RCD states as its own characteristic is no overcurrent
device, the breaker part of an RCBO is. The voltage to earth follows from a usual nominal
voltage, and without one only the current is told. A fuse, a TT and an IT system give no value.
The instrument reckons its own limit from the device set on it, so the value is also the check
of that setting.

The words of a station stand in a scroll area (`ui/station_words.py`): on a low window nothing
is cut off, and the keys below keep their place.

The PROFITEST PRIME's views (`devices/profitest_prime/screens.py`) are kept per rotary switch
position; [profitest-prime-display.md](profitest-prime-display.md) tells what was read from the
instrument. Its guides stand with their kind (`guides_voltage.py`, `guides_rcd.py`,
`guides_resistance.py` for what is measured dead at the pulled plug, `guides_loop.py`,
`guides_residual.py`, `guides_monitor.py`, `guides_current.py`, `guides_drop.py`) on common
parts (`guide_parts.py`): voltage, protective conductor with 200 mA and with 25 A from the
mains, insulation with constant and with rising voltage, RCD tripping time, tripping current
and both in one run, loop impedance, residual voltage, the response of an insulation monitor
and of a residual current monitor, the leakage current at a touchable part, the current with a
clamp, the voltage drop. A monitor only raises an alarm: its guides have the tester stop the
instrument's clock by hand and rate the response before the result can be shared. The loop
impedance with the full test current is taken at the incoming terminals of the main switch; the
three ways made for a circuit behind an RCD are taken at the outgoing side of that RCD, as its
tests are.

## Line conductors at a test point

An electrical element states how many line conductors reach it (`line_conductors`, 1 or 3)
and whether N does (`n_conductor`, with N or without N). What it leaves open it takes from the
nearest element above that states it (`campaign/line_conductors.py`); an empty field in the
guide shows the value from above as its placeholder.

The PROFITEST PRIME has no measurement for a single line conductor: AUTO measures every pair of
conductors, whether they are there or not. A reading whose conductor path, such as L2-PE or
N-PE, needs a conductor the element lacks is not applicable. It stays stored as it came and is
shown grey with “not applicable” in the table, but it counts towards no verdict, no defect and
no report. The mark is worked out whenever it is needed, so it follows the element when its
statement changes. Readings without a conductor path are never marked.

The guide follows the statement: one line conductor draws L and N at the main switch and a
three-pole CEE plug, without N the N lead is left out, and the settings station advises
skipping pairs or choosing the measuring path by hand where AUTO would name conductors that are
not there.

The voltage measurement follows it as well. A guide may name another guide for what the element
states (`Guide.variants`) and guides that follow in the same run (`Guide.follow`); the driver
decides, the window only lays their stations one behind the other (`ui/guide_run.py`), each
station showing the leads, settings, steps and result of the guide it belongs to. The PROFITEST
PRIME names one variant: with three line conductors the view U3~ measures between L1, L2 and L3
first, the probes on the three incoming terminals, then the view U takes the single voltages.
That view measures between the probes L and PE only; its measuring path names the pair of
conductors they are on and switches nothing, and with AUTO the instrument names the pairs one
after the other. With one line conductor, or none stated, the run stays the single voltages.
Changing the statement at the place station lays the run out anew at once. Probes on
neighbouring terminals carry their markings in two lines.

A voltage received is compared with what the element lets expect
(`campaign/expected_voltage.py`): the system's voltage between two line conductors, that divided
by √3 against N or PE; 400 V and 230 V unless the element states a nominal voltage. A reading
more than a tenth off is named below the result in the measure station; N against PE is not
judged. A frequency more than a hundredth off 50 Hz, or off what the element states as its
supply frequency, is named as well. Both spans are those EN 60204-1, 4.3.2, builds a machine
for.

The short-circuit current depends on the place. The installation states the impedance and
the short-circuit current of its supply, as the enquiry form of EN 60204-1, annex B, asks the
operator for them; a machine states what its maker rates its equipment for, the short-circuit
current rating. A short-circuit current received above that rating is named below the result
(`campaign/short_circuit.py`, 7.2.9 and 7.10): it holds for the supply measured at. One below
it is not judged: a loop measurement between two conductors gives less than the current
between three line conductors and may be off by up to 30 % (IEC 61557-3, 6.2).

## Campaign templates

A campaign template (`campaign/templates.py`) keeps the element tree below the installation it
was made on, its blueprint, and every point measured there in the order measured, without a
measured value. A point is the point of a repeat inspection tied to a blueprint node instead of
an element. Templates lie in the table `plans` under keys beginning with `template_`; the list of
test plans leaves them out. “Save as campaign template …” makes one from a campaign that holds
something; “Campaign templates …” on the test plans page edits title, mode, the order of the
points and their hints (`ui/template_editor.py`).

A new campaign may take a template (`campaign/template_use.py`). On the installation it was made
on, each node is the element it came from; one deleted since is made again. On another
installation the tree below it is made anew, after its names and identifiers were shown for
editing. The points then lie in the campaign like those of a repeat inspection and take arriving
readings at their element in any order (`has_points` in `campaign/point_plans.py`). After a
reading took a point, readings go on to the element of the next open point, so following the
template's order needs no click on the laptop; the order is a suggestion and nothing is blocked.

A template is open (a pattern) or series (for series devices). Open, the campaign may move, remove and add points on the way (a
reading that took no point is taken over as one), skipping needs no reason and differing limits or
settings need none either. When the campaign is ended, a card lists what the campaign did differently: new
points, points left out, the order as measured, new hints (`campaign/template_learning.py`); each
line is taken into the template on its own, which then remembers the campaign. In series mode the
points and the measurements due at them are fixed, their order is free as everywhere, and the
rules of the repeat inspection apply: a differing limit or setting needs a reason.

## Windows, cards and their footer

Every card over the window and every page in a window of its own ends in the same footer
(`ui/footer_bar.py`): a hint on the left that says what is missing, the buttons on the right,
the main one last. Buttons stand side by side; only where the footer is too narrow they stack, in
the same order, and the hint stands above them. The page windows (`ui/page_window.py`) close with
“Close”, Esc or Ctrl+W; a field being edited is left first, so a page that stores a field when it
is left keeps what was typed. “Close” is the last button of that one row: a page with buttons of
its own for the foot puts them there in `fill_footer`, as the plan editor does with its test run. A page
that ends in a row of buttons takes the footer into that row in `place_footer`: in the plan editor it
stands in the last row of the form, beside the expected answer and level with the buttons below the
two lists. The measuring window uses the same footer for Back and Next.

## Photos and attachments

A photo is not a measured value but is in its own table `photos`. Its capture time stays
unchanged; `placement` says what decides its assignment:

- `timeline`: it belongs to the nearest measurement. A shift (`photo_shift_s`) moves all
  photos, a gap (`photo_gaps`) everything from its point in time on.
- `pinned`: a person has assigned it to a measurement; the timeline leaves it alone.
- `stack`: it lies on the stack without assignment; the file is kept.

The timeline (`ui/photo_timeline.py`) shows measurements and photos on a time axis as in video editing.
A line connects every photo with its measurement. Dragging a photo sideways shifts all of them, dragging it
upwards onto a measurement assigns only this one firmly. The track under the pointer decides what
happens on release, and the hint line says so beforehand. Photos can also be dragged onto a table row.
The timeline is a tool for assigning: it is below the table as long as it is needed.
“Assign photos” at the heading of the section “Photos” (F7) shows it, “Close” in its bar hides it
again; “Photos …” beside it imports photos;
after an import it opens by itself. A scroll bar below the tracks follows zoom and panning.
The stack is in the side panel.

Table and timeline follow each other. A click on a mark chooses its row. A row chosen in the table
marks its measurement on the tracks and takes them to its photo, the earliest when it has several
(`select_measurement` in `ui/photo_timeline.py`, `first_photo_of` in `ui/photo_timeline_data.py`):
the photo is chosen and panned to the middle at the zoom the tracks have. A hidden timeline only
chooses the photo and stays fitted. A measurement without a photo moves nothing, and neither does
the measurement that is chosen already, so a click on a mark and a table that is read again leave
the tracks where they are.

The image files are not in the database but unchanged in the folder of the campaign
(`campaigns/<uuid>/photos/`), named after the beginning of their SHA-256 checksum. The table `photos`
keeps file name, checksum, capture time and assignment; through the checksum the seal also covers the
file. A photo is never converted: the original remains the evidence. Enlarging would add no
detail, so there is no minimum resolution by upscaling; the photo view names the
pixels and warns below 1000 on the long side that the photo looks coarse in the report.

Rotating and cropping do not change the original. A photo has a view
(`campaign/photo_view.py`): a rotation by quarter turns clockwise (`rotation`) and after that
a section of the rotated image (`crop`, as fractions “x y width height”). The large photo view
rotates and crops; marks refer to the view and are converted on a change,
so that they stay on the same spot. Report and thumbnails show the photo through its
view. The seal includes rotation and crop only where they exist.

For report and thumbnails there are proxies (`campaign/photo_proxies.py`): reduced, upright
rotated JPEG copies with at most 1400 pixels on the long side in the folder `proxies/` of the campaign,
named after original and size. A proxy carries the modification time of its original; if it differs,
it is created again, so proxy and original stay in step. When a campaign is opened and after
an import, missing proxies are created in the background on all cores but one; the status line
counts along, and “Report preview” waits until all are finished. Before every report the program removes
proxies without an original, those of a different size and remains of aborted writes; a deleted
photo takes its proxy with it. Without marks the proxy goes into the PDF unchanged, with marks
it is painted on and encoded again. Proxies are not part of the seal and can be deleted at any time. The
report is drawn beside the window, which stays usable meanwhile.

From the photos of the chosen measurement in the side panel (`ui/photo_gallery.py`) a photo can be
dragged onto another row of the table. It then belongs only to that measurement; there is no multiple
assignment. The cross in the corner of every thumbnail detaches the photo from the measurement as long as
the campaign is open: it goes to the unassigned photos; file, marks and role
are kept. Deleting is possible only there. Both kinds are in the section “Photos” of the side panel
as tabs “Measurement” and “Unassigned” (`ui/photo_tabs.py`); holding a photo over
a tab while dragging opens it. Dropped on the tab “Measurement”, it belongs to the chosen measurement. As long as photos belong to no measurement, the section and the
tab are orange, the closing row reports “n photos not assigned” and leads there with a click,
and the card that ends the campaign points out that they are missing in the report.

The photo view (`ui/photo_preview.py`, `ui/photo_canvas.py`) takes numbered marks: a
rectangle dragged over the photo gives an area with a number, and the text next to it explains it. A click
on a row highlights its area; with “Show all” off the marks stay hidden
until their row is chosen. Next to it is what the photo goes into the report as: Documentation,
Notice or Defect. Marks (table `photo_marks`, in fractions of the upright rotated image)
and role (`photos.role`) are stored only with “Apply”. The report draws the
frames with their numbers into the photo and puts the role and the texts below the image; a defect
is shown there in red. In the seal both appear only where they exist, so that older seals stay valid.

The photo view leads through the photos of the campaign in the order they were taken
(`ui/photo_browse.py`, `ui/photo_paging.py`): an arrow on each side of the photo, also Left and Right
or Page Up and Page Down, opens the photo taken before or after it, and the line below counts
“Photo n of m”. Left and Right stay with a text that moves its cursor with them; from any other
control the card takes the focus before the key is pressed, so the key reaches the arrows. A photo
without a capture time comes last, a photo whose file is gone is passed over, and at either end the
arrow is off. Wherever the view was opened from, timeline, unassigned photos or the photos of a
measurement, the order is that of the whole campaign. An arrow stores changed marks, role, rotation
and crop like “Apply”; the cross beside the heading and Esc leave without storing.

When the view is left on another photo than the one it was opened with, the place it was opened
from goes there: the timeline chooses that photo and pans it to the middle of the tracks at the
zoom it has (`centre_on` in `ui/photo_timeline_placing.py`), the unassigned photos and the photos
of a measurement choose its entry and scroll it to the middle. A list that does not hold the photo
stays as it is.

Attachments (`attachments`) are comments, images and PDFs on a measurement or a location. They always belong
to a campaign, so that a record stays complete in itself. Removing detaches them from measurement
and location; deleting ends them together with the file. Photos, gaps, attachments and their files are part of the seal.

A photo belongs to a measurement, an image attachment to a location. A photo dropped onto an element of
the structure tree or onto the files of the chosen element becomes such an attachment
(`campaign/photo_places.py`, `ui/photo_to_place.py`): the file is written as the photo was turned and cut,
and the photo leaves timeline and stack. Marks and the role of a hint or a defect exist only on photos, so
a photo carrying them is laid there only after a question. Pictures and PDFs dragged from the file
manager onto an element of the structure tree lie at that element as well (`ui/structure_drop.py`), the
installation itself included.

The program reads and writes local files, and a dialog that asks for a local file hides every place
the desktop reaches by a protocol of its own: a network share, a paired phone. Where a file is read at
once or written once, the dialog comes from `ui/file_dialogs.py`, which on a KDE desktop offers those
places as well, by two ways. KIO FUSE, the way KDE gives programs that do not speak its protocols, is
asked over the session bus (`mountUrl` of `org.kde.KIOFuse.VFS`) for the local path of the file, which
is then read or written where it lies. Where the mount is not offered, does not show the file or refuses
to write it, `kioclient` copies: a file to read is fetched into a folder of its own, which lasts as long
as the program runs, and a file to save is written locally and handed over. Mounting and copying are
single calls with a time limit, and what the tool reports is shown as it is. With neither at hand, as on
another desktop or in a sandbox, the dialogs ask for local files only. In a Flatpak that is no loss:
the dialog there is the desktop's own, shown through the file chooser portal, and the portal of KDE
offers the remote places itself where KIO FUSE is installed and hands the file over as a local one. A path the program keeps and
opens again later, such as that of a certificate or of the NSS database, is asked for with the plain
dialog, since neither a mount nor a fetched copy would stay.

One picture at an element of a campaign can stand in the head of its report: the column `role` of the
attachment says `head`, chosen from the menu of the entry in the files of the element, which then names
it (`campaign/attachments.py`, `ui/place_files.py`). The first picture attached to the installation the
campaign tests takes that place by itself, unless one is chosen already; a later one leaves the choice to
the menu, so a head left empty stays empty. Choosing another picture takes the place from the
first, and a picture taken off its element leaves the head. The report sets it at the right of the fields
that describe the tested object, flush with their top and the right of the printed area
(`reporting/pdf_picture.py`): the fields beside it are narrower, those below it take the full width again.
The block `attachments` leaves it out, so it is not printed twice. The seal names the role only where
there is one, so a campaign without such a picture is sealed as it would be without the column. Taking
the picture over into the next inspection keeps its role, unless that campaign already has such a picture.

Files and notes of the last ended inspection of the same installation appear in a new campaign
grey with date at the respective element (`campaign/carry_over.py`, `ui/place_files.py`). What was then attached to
a measurement of the element counts as at the element; what was attached to the campaign itself, as at the
installation. “Take over” copies the entry into the open campaign; the closed one stays unchanged
and sealed. What has been taken over no longer appears as an offer. Storage at elements independent of
campaigns deliberately does not exist: only a parts list with history would give it a purpose.

## Users

A user has title, name, signature and optionally a certificate (`ui/users.py`). The field of the
signature stands for the line in the report (`ui/signature_pad.py`): the whole field is stored in the
format 4:1; the line lies at three quarters of its height and is recorded in the PNG. With “Align”
the signature is pulled onto the line and resized with the mouse wheel; the report puts the
line of the field onto its own, and descenders reach below it. Of the certificate
only path, holder and expiry date are in the database; the password is never stored. It serves
only for checking and signing. A user who already has campaigns is only hidden on removal.

A campaign refers to the user (`user_id`) and additionally records the name as text
(`tester`). On closing, the signature is added as a copy, and its hash is part of the seal; a preview
shows the current signature of the inspector. Later
changes to the user therefore do not touch the record. As long as the campaign is open, the
inspector can be changed, on request also for the measurements so far. This is recorded, but does not mark any
measurement as changed in the report, because it says nothing about the result. A pushed measurement
names the inspector of the campaign; the text of the instrument stays in `raw_data`.

## Inputs

Inputs are overlays, not windows of their own (`ui/overlay.py`). The card lies over the
dimmed window and is used like a dialog with `exec()`. The work behind it stays visible
and goes on; a measured value arrives during this too. Enter confirms, Esc cancels, a click
beside it does nothing. A grey main button explains itself: to its left is what is still missing.
Overlays can be nested, for example “New …” at the inspector in the campaign start.

## Test plans and wizard

A test plan is a sequence of points: `check` (question with yes, no or skip), `measure`
(measurement) and `note` (hint). Plans are stored as YAML in the table `plans` and are edited under
Settings → Test plans (`ui/plan_editor.py`). Changes save themselves; the name is one of them,
and a double click on a plan in the list or F2 leads to its field (`ui/list_rename.py`). The test run
(`ui/plan_test_run.py`) shows the plan in the wizard with a simulated instrument in a throwaway database.
Adding, copying and deleting a plan lie in `ui/plan_editor_plans.py`, the points in
`ui/plan_editor_points.py`.

The form of a point (`ui/plan_step_form.py`) shows what its kind has, each field below its name and as
wide as the column. A question has its title, the question as it is asked (`question`; left empty, the
title is the question), how it is checked (`instructions`, one paragraph a line), the explanation (`text`)
and the expected answer; a hint has heading and text; a measurement its title and measured quantity. Texts
of several lines are blocks that share the height of the form. A shipped text is shown in the language of
the program; left as shown, also line by line, it stays in the language it is kept in. What is left empty
is not written into the plan.

The instructions per measuring range belong to the instrument and lie with its driver
(`devices/profitest_prime/instructions/`), one file per measuring function: rotary switch,
settings, warnings, connection diagram, procedure and the operation of the device under test (`dut`). A measuring point
takes them over through its function. The free measurement shows the same instructions on request and there follows
the rotary switch and the last measured value. For a function without instructions the app says so; it never shows anything unrelated.

A campaign gets a plan at its start, or none; more are added through “Assign test plan”, in the
side panel or the campaign menu, at any time while it is open, also a campaign with the points of a repeat
inspection or a campaign template; a plan added must be worked off before the campaign is ended, as must
those points. Every point is recorded as a copy in `steps`, so a corrected plan does not change any
campaign. A plan that is not released is a draft, and the campaign and its report say so behind its name.
A draft proves itself by being worked off: once all its steps are answered, measured or left out, the
open campaign offers “Release …” in its list of plans (`campaign/plan_release.py`, `ui/plan_list.py`).
The steps of the campaign then lose the mark, and the stored plan is released with it where it is still
the one worked off, a draft of that name whose points are those of the campaign; a plan changed since
stays a draft. An ended campaign keeps the name it is sealed with. A point of a repeat or a template carries its `origin` and belongs to no plan; the
steps of one assignment share a block id (`PlanStep.block`), so every assignment stays a plan of
its own (`campaign/plan_blocks.py`), even if the same plan is assigned twice or points lie between
its steps. `plan_key` says where the points came from (repeat, template) and wins over a test
plan's key; `plan_title` names them first, then each plan. The report shows each step by its own
kind: points as in a repeat inspection, plan steps as steps.

The campaign always shows structure and measurements. Its plans are in the side panel under
“Measuring task” with their progress (`ui/plan_list.py`). “Run” puts the plan in the place of
structure and table (`ui/plan_run.py`), with only that plan's steps in the wizard's list; a
campaign started with a plan begins with it straight away.
Nothing fixes the order: any plan may be run at any time, and running one sets a running plan
aside as “Pause test plan” does; inside a plan every point can be chosen in the list.
“Pause test plan” leaves everything as it is; a step that is measuring then waits for its setup again;
“Continue” goes on at the first open step. A point already answered, measured or skipped is
answered again or measured again (“Measure step again”) in place of what it had. “End test plan …” asks for a reason with which
every step still open counts as skipped. “Remove …” names what goes with it and, after
asking, deletes the steps with all measurements and answers booked on them.

The list of steps (`ui/step_list.py`) numbers each step by its place in its plan, the same
number the report uses. A title wraps below its own beginning, not below the number. A step that
is settled carries its mark at the right edge: a tick, a cross where its answer or the reading
taken last failed, a dash for one left out, a triangle for one being measured; an open step
carries none. Steps keep a third of a line apart and take
turns in their background. The step on show is headed by its number and title.

The wizard (`ui/guided.py`) shows one point after the other with progress, Back and Next.
The expected answer goes on at once; any other waits for an optional comment.
Skipping needs a reason. Y, N and S answer without the mouse. An answer is stored like a measured value
(`visual_inspection`), so it appears in the table and in the report. Answering again
replaces the old answer. In the report, answers form a table; hints do not appear there.

A measuring point whose function the campaign's instrument has a guide for runs through that guide:
"Guided measurement …" opens the step's setup and the measuring window (`MeasuringWindow`) for the
function, at the element the step names or the one readings go to; the repeat of a function already
measured in the campaign runs shortened, as without a plan. Closing the window with a reading on the
step finishes it and brings up the next one; without a reading the step stays open. The setup can also
be confirmed by hand, with a tick for rotary switch and settings; a step whose function has no guide
lists its instructions in the page and runs only that way: confirm, measure, Next.
With a live connection every value is already there; without it, Next fetches the instrument memory. A measured value
is assigned to the active step if the function fits; otherwise it is listed under “Without a step” while a
plan is run, ready to be assigned to the step shown. A measurement taken beside the plans and booked on an
element is where it belongs. Only one with neither a step nor an element counts as unassigned: the overview
names it, and in a campaign with plans it stands against ending.
Without an instrument, values are entered by hand; they land in the step shown.

Five drafts are supplied (`released: false`, `data/plans/`). “Machine – electrical inspection”
measures; its connection data come from the operating instructions, limits and order are
proposals. “Machine – inspection to EN 60204-1” and “Machine – functional tests to EN 60204-1”
ask what clauses 18.1 and 18.6 want looked at and tried. “Visual inspection to DIN VDE 0100-600”
asks for the items of inspection (6.4.2.2 and 6.4.2.3 a–p). The questions are worded in the
program's own words and checked per item against at least two independent sources; every
question names its clause. These three plans for a machine are what the manufacturer's measuring
tasks bring (`data/tasks.yaml`); they ask nothing that depends on where the machine will stand.
“Machine – inspection at the place of installation” asks that part: the supply with its voltage,
short-circuit current and impedance, the connection of the supply and its protective conductor,
extraneous conductive parts, cables laid on site and the surroundings. It belongs to no measuring
task and is assigned as a plan by whoever is in charge at the place. Its questions on supply,
connection, bonding and cables follow the clauses they name as read in the text of the standard. Yes means in order, No is a defect, skipping needs a reason, as with
a sequence of the instrument.

An imported sequence, for example a visual inspection from IZYTRONIQ, becomes a draft plan in the own database
through the context menu of the table, “Take over as test plan” (`campaign/runs.py`): every question
an inspection question, every measurement a measuring step of its function.

### Simulator

`devices/simulator.py` is a full driver: it delivers random values, occasionally outside
the limits, and has a random clock offset. With the measuring function a
wrongly set rotary switch can also be reproduced. Its description carries `simulated=True`; by this, not
by the key, the application recognises simulations. Reports from simulations carry a notice
and cannot be signed. A simulated instrument is made by the factory of its driver and names the
functions it can be asked to measure (`simulated_functions`).

### Test projects

`python -m okeydocu --testproject prime` starts the program on invented data of its own
(`okeydocu/testprojects/`), in the folder `testprojects/prime` below the program's data: the
real records are never touched. The project is laid out on the first start and kept from then
on; `--fresh` begins it anew. Its records are sealed without a key, so the password store of the
desktop is left alone. The project registers the simulated PROFITEST PRIME
(`devices/profitest_prime/simulated.py`): the panel, the dial, the guides and the setting lists
of the instrument, with random readings. In a guided measurement a click on the drawn dial
turns its switch, and the last station has a button that lets it measure. The plant of the
project (`testprojects/plant.py`) is also what the pictures of the README show. A campaign with a simulated
instrument is also offered the simulated climate sensor (`devices/climate/simulated.py`), which
comes out of a warm pocket and settles within seconds.

`--testproject pce` is the same plant for noise measurement (`testprojects/pce.py`): the press
given a reference box and a workplace, a measuring site qualified by the approximate method,
and a campaign with the measuring task of the noise declaration under way, electrical safety
omitted, measured with an invented PCE-428 and its calibrator read by eye. The check after the
series and the sound power are left to be tried with the guides.

## Template editor

The templates page shows a template as a block list with properties and a live preview for 0, 1
and 4 measurements. Data are inserted from a list, display conditions are chosen. The tab
“Source” shows the same template as YAML; changes there also apply in the layout.

### Letterhead and closing

The pages after the first carry a head with installation and campaign on the left, read from
the letterhead's lines upwards, and the title aligned right, shortened first if it is too long
(`reporting/pdf_pages.py`); the day of the inspection stands in the
middle of every foot, between the identifier and the page number. The name of a standard such as
DIN EN 60204-1 never breaks across lines (`kept_standards` in `reporting/pdf_tables.py`). A lower
and an upper limit read as a range, `0 ms < ta < 300 ms`; instrument settings write their numbers
with the decimal sign of the report language. A table of up to half a page is not split. Notices
of one element that say the same share one row of the notices table. A preview carries no
signature.

The block “Letterhead” opens the report: a QR code with the identifier of the inspection (its UUID,
the same as in the footer), next to it title and lines below, below that a frame with
two parties: the customer, and who tested, headed “Customer” and “Tested by” as the dialogs of
the campaign speak of the customer and of nobody else. Every line may contain data fields; a line whose data fields are all empty is left out
together with its label, such as “Phone:” without a number. Department, contact person, extension and e-mail
belong to the campaign, not to the customer: the contact person changes with the order. It is set under
“Edit campaign …”; a new campaign takes over that of the last campaign of the same customer.
In the letterhead it appears below the address of the customer. The own cost centre is also a
value of the campaign and appears with the own company; it is not carried over into the next campaign. The own
company is set once centrally under Settings → Company (table `company`, one row): name,
address, phone, e-mail, website and logo. Templates access it through the data fields `company.*`;
the letterhead sets the logo to the right of the title. A logo block with an image of its own
remains for templates that need a different image. Warning notices such as “PREVIEW” are directly
below the letterhead. The signature line can carry the result framed above it, green for
passed, red for failed; its fields may contain data fields, such as the name of the
inspector.

### Component list and check lists side by side

The block “Component list” (`reporting/components.py`) lists every part below the installation
that names a safety function, or is of a kind the block names (`kinds:`), with type, serial or lot
number, where the number was read and its remarks, under the assembly right below the
installation it sits in. A serial number two parts carry is marked on both.

The block “Check lists side by side” (`reporting/checklists.py`, `reporting/checklist_nodes.py`)
gathers a test plan assigned at several elements, such as one per emergency stop, into one
sheet: a row per step, a column per element headed by the last part of its reference
designation, the marks pass, fail and n/a, and the remarks of a row at its end, said once where
all elements share them. A note of the plan opens a section, so a plan holds a check list and a
shutdown matrix one under the other. Past `columns` elements (6) a further table takes the
rest. Where a template holds this block, the measurements by structure leave out the answers it
shows; the summary still counts them.

Tables of one grid (`Table.grid`) share their columns, measured over all their rows, so the
tables of a block line up one under the other (`share_widths` in `reporting/pdf_tables.py`).

### Page break

The block “Page break” starts a new page, upright or across (`orientation: portrait` or
`landscape`, empty keeps it); the pages that follow keep the orientation, and a break ahead of
all text turns the first page (`reporting/pdf_document.py`). Tables there get the room of the
long side. Running head, foot and page number follow the width of the page they stand on; a logo
placed for an upright page keeps to the edges it is nearest to. The shipped template “Safety
acceptance” keeps its first page upright and turns the rest across.

Headings stay with what follows. Before a table a new page begins if the header row
and the first rows no longer fit, before a photo row if one row of images no longer fits. If
a table runs over a page, the next page begins with the heading and “(continued)”, then
the header row. Paragraphs leave no single line at the end or beginning of a page. Column widths
follow the content: every column gets at least its longest word, short values together with their
unit stay on one line, and when space is short only columns with long texts give way. Between
number and unit there is a narrow no-break space.

### Logo

The block “Logo” stands outside the text flow and is placed on the page by coordinates in millimetres,
on the first or on every page. It is moved and scaled on a
page thumbnail, through number fields or with quick positions; the aspect ratio is kept.

The image is embedded into the template (`images:` at the end of the YAML, key from the content) and
reduced on import to at most 1000 pixels edge length. So a template stays complete without extra files,
and an archived report keeps the logo that applied then. SVG files are converted on
import into a transparent bitmap.

If a logo is at the top or bottom page margin, the text gives way. This can be switched off;
a logo in the middle of the page does not displace any text.

## Signature

Signing is done as PAdES with an X.509 certificate from a PKCS#12 file or from an NSS
database, such as the one of Firefox or Thunderbird (`reporting/nss.py`). This can also be an
S/MIME certificate. The file or database stays where it is; an NSS database is opened read-only
through the NSS softoken over PKCS#11, and its folder is free to choose. The program only
remembers the reference in `settings.ini`; key and password are stored nowhere. Where pinentry
is installed it asks for the key password (`ui/pinentry.py`), up to three times; otherwise the
password is typed into the form.

Signing turns an archived report into a signed one: the entry takes the signed file, its checksum
and the signer, and keeps its date. The unsigned file goes, since the signed PDF holds it byte for
byte as its first revision. Ending a campaign with a signature therefore files exactly one report; if
signing fails, the unsigned report stays and can be signed later from the archive. Before signing, a dialog shows name, e-mail, issuer and validity.
Expired certificates and pure encryption certificates are rejected.

An e-mail certificate gives a technically valid signature. Whether a PDF program shows it as
trustworthy depends on whether it trusts the issuer.

## Packaging

`packaging/flatpak/` holds a Flatpak that runs on any distribution: the KDE runtime brings Qt
with the Breeze style, the PySide base application of Flathub the Python binding built against
that Qt, and `python-deps.yaml` every other package as a wheel with address and checksum, so the
build needs no network. `tools/flatpak-deps.py` writes that file from the dependencies of
`pyproject.toml` in the versions `requirements.txt` pins; `tests/test_flatpak.py` fails when the
two drift apart. `tools/flatpak-build.sh` builds the application and packs it into one file in
`dist`, named by version and architecture as in `OkeyDocu-0.9.2-x86_64.flatpak`; a release carries that
file under that name.

Inside the sandbox the windows belong to the desktop entry named after the application id
(`desktop_name` in `__main__.py`), and the data lies below `XDG_DATA_HOME`, which the sandbox
points at its own folder. The sandbox reaches the display and the key ring of the desktop, which
holds the key of the seal. It reaches no measuring instrument, no Bluetooth and no certificate
store; the launcher therefore offers the test projects with their simulated instruments as actions.

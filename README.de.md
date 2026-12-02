[English](README.md) · **Deutsch**

![OkeyDocu – Prüfen und Dokumentieren vor Ort](docs/images/de/banner.png)

# OkeyDocu

OkeyDocu ist für die Menschen gemacht, die elektrische Anlagen und Maschinen sicher halten:
Elektrikerinnen und Elektriker, Prüfer und Servicetechniker, die ihren Tag zwischen Schaltschränken,
Motoren und RCDs verbringen. Sie tragen das Messgerät; OkeyDocu ist der Laptop an ihrer Seite.
Jeder Messwert, den das Gerät sendet, landet im Moment der Messung an der richtigen Stelle der
Anlage, Fotos finden ihre Messung über die Zeit, zu der sie aufgenommen wurden, und das
Prüfprotokoll entsteht, während die Arbeit noch läuft, nicht erst am Abend danach.

OkeyDocu geht von dem aus, was der Prüfer tatsächlich vorfindet. Vor der ersten Messung muss keine
Struktur eingetippt werden: Elemente entstehen unterwegs, dort, wo sie gefunden werden. Eine
Messung wird Schritt für Schritt auf einer Zeichnung der Frontplatte des Messgeräts geführt, vom
Drehschalter bis zu den Prüfspitzen an den Klemmen, und nennt die Norm, auf der sie beruht, und
wozu sie gemacht wird. Die nächste Messung gleicher Art durchläuft dieselben Schritte und überspringt,
was unverändert bleibt. Eine abgeschlossene Prüfung wird zur Vorlage für die nächste, und die
Vorlage lernt aus jeder Kampagne, bis Reihenfolge der Punkte, Hinweise und Bemerkungen stimmen.

OkeyDocu ist freie Software unter der GPL. Es ist für den Linux-Desktop gemacht, hält alle Daten
auf dem eigenen Rechner des Prüfers und spricht mit dem Messgerät über USB oder Bluetooth. Gebaut
und erprobt wird es an echten Prüfungen mit dem
[GOSSEN METRAWATT](https://www.gossenmetrawatt.com) PROFITEST PRIME und nutzt dessen
Push/Print-Betrieb: Der Prüfer misst wie gewohnt am Gerät, und wo die Speichertaste das Ergebnis
sonst im Gerätespeicher ablegen würde, gibt das Gerät es stattdessen an seiner Schnittstelle aus,
direkt an OkeyDocu. Messgeräte stehen hinter einer Treiberschnittstelle, weitere können folgen.

![Die Übersicht: offene und abgeschlossene Kampagnen, Stammdaten, Prüfpläne und Vorlagen](docs/images/de/overview.png)

## Was es kann

**Messkampagnen.** Jede Prüfung ist eine Kampagne an einer Anlage eines Kunden, mit
Vorgangsnummer, Ansprechpartner und Prüfer. Der Arbeitsbereich ist eine gerahmte Tabelle, deren
Zeilen ihre Kanten teilen. Die erste sagt, worum es in der Kampagne geht, je eine Zeile für Kunde,
Anlage, Prüfer und Prüfplan, und hält, was sich damit tun lässt: Messung unterbrechen, Fotos,
Protokoll-Vorschau, Kampagne beenden, und daneben, was vor dem Abschluss noch offen ist. Die
zweite sagt, was jetzt am Messgerät zu tun ist, und startet eine geführte Messung. Die dritte hält
die Daten: die Messwerte in einer Tabelle neben dem Aufbau der Anlage, wie Dateien neben Ordnern.
Zeilen, die auf ein Element gezogen werden, werden umgebucht; der Baum zählt, was diesmal gegenüber
dem letzten Mal gemessen wurde.

![Eine Kampagne nach Vorlage mit zugewiesenem Prüfplan: Aufbau, Messwerte, offene Punkte und das gewählte Element](docs/images/de/campaign.png)

**Live-Messwerte per Push/Print.** Im Push/Print-Betrieb behält der PROFITEST PRIME nichts im
eigenen Speicher: Der Softkey, der sonst ein Ergebnis speichert, gibt es stattdessen an die
Schnittstelle aus. Das Ergebnis gibt es also nur in OkeyDocu, das es speichert, bevor irgendetwas
anderes geschieht, und auf das gewählte Element bucht. Die Messung selbst wird am Gerät gestartet
und durchgeführt. Die Uhr des Geräts wird zu Beginn einer Kampagne gestellt. Ein stummes Gerät wird
abgefragt, und die Statusleiste zeigt, ob es verbunden ist. Messwerte, die der Prüfer bei
unterbrochener Verbindung im Gerätespeicher abgelegt hat, werden später ausgelesen. Werte lassen
sich auch von Hand eingeben, und ein eingebauter Simulator liefert Zufallswerte, um alles ohne
Messgerät auszuprobieren.

**Einstellungen gegen das Betriebsmittel geprüft.** Eine RCD-Prüfung kommt mit den Einstellungen
an, auf die das Gerät gestellt war: Bemessungsfehlerstrom, Typ und Bemessungsstrom. OkeyDocu hält
sie gegen das, was der RCD auf seinem Typenschild angibt: der RCD am gemessenen Element, der
nächste darüber oder der vorgeschaltete RCD, den die Maschine angibt. Eine Abweichung löst eine
Warnung aus, sobald der Messwert eintrifft, solange der Prüfer noch am RCD steht und nachmessen
kann. Der Messwert bleibt gespeichert, in der Tabelle markiert und in den Prüfungen darüber
genannt, bis Gerät, Angaben des RCD oder Buchung berichtigt sind. Eine Einstellung, die der RCD
nicht angibt, wird genannt statt bewertet.

![Ein RCD mit 300 mA und Typ AC geprüft, wo der RCD 30 mA und Typ A angibt](docs/images/de/settings-check.png)

**Mehrere Messgeräte und die Bedingungen der Prüfung.** Weitere Messgeräte werden neben dem
eigenen in eine Kampagne gebucht, direkt aus dem Kopf der Kampagne, und wieder ausgebucht, solange
sie nicht gemessen haben. Das Gerät, mit dem gemessen wird, wird in einem Suchfeld gewählt, nach
Bild, Name oder einer Messung, die es kann; jeder Messwert nennt das Gerät, von dem er stammt, und
das Protokoll führt alle Geräte auf.

![Der Kopf der Kampagne nennt den PROFITEST PRIME und einen daneben gebuchten Klimasensor; der Sensor ist gewählt und seine Messung angeboten](docs/images/de/instruments-head.png)

Ein kleiner Bluetooth-Klimasensor (etwa der LYWSD03MMC mit der offenen pvvx-Firmware) ist einer
davon, das Tempest WEATHERmeter ein weiterer, zusätzlich mit Luftdruck und Wind. Sensoren werden
nach Modell oder als ganze Klasse gesucht, über einen Filter eingegrenzt, und ein angemeldeter
trägt einen grünen Punkt. Beim Identifizieren zeigt das Display des Sensors eine Zahl, die im
Fenster genannt wird, so dass unter mehreren der richtige gefunden wird; danach wird er einmal
unter einem eigenen Namen angemeldet.

![Sensoren anmelden: zwei in Reichweite, einer angemeldet, der andere mit eigenem Namen gewählt](docs/images/de/sensor-enrol.png)

Die geführte Messung legt den Sensor am Betriebsmittel aus und beobachtet ihn, bis sich seine
Temperatur eine Minute lang um weniger als 0,1 °C geändert hat; erst dann wird gemessen.
Temperatur und Feuchte werden ohne Bewertung gespeichert und im Kopf des Protokolls als
Prüfbedingungen genannt, der Sensor als nicht kalibriert gekennzeichnet.

![Der Sensor, frisch aus einer warmen Tasche, gleicht sich am Betriebsmittel noch an](docs/images/de/sensor-settle.png)

**Abgelesene Messgeräte.** Ein Messgerät ohne Schnittstelle, etwa das Isolationsmessgerät Brymen
BM877, wird einmal mit Seriennummer und Kalibrierdaten angemeldet und führt eine eigene Kampagne
oder steht neben einem anderen Gerät, zum Beispiel solange der PROFITEST PRIME zur Kalibrierung
ist. Seine Anleitungen führen auf einer Zeichnung des Geräts durch Drehschalter, Messleitungen und
Tasten und enden mit den Werten, die von seinem Display abgelesen werden: eingegeben, gegen das
geprüft, was das Gerät überhaupt anzeigen kann, gegen einen vorgeschlagenen Grenzwert bewertet und
als Messwerte dieses Geräts abgelegt.

![Das BM877 hochkant neben der Prüfstelle, sein Display zeigt den abgelesenen Isolationswiderstand](docs/images/de/bm877.png)

**Geführte Messung.** Eine Messung wird Station für Station geführt, und jedes Messgerät bringt
seinen eigenen Ablauf mit. Beim PROFITEST PRIME sind es sechs: Anlage, Drehschalter, Messleitungen,
Versorgung, Modus und Grenzwerte, Messen. Die erste Station zeigt den Strukturbaum: Elemente jeder
Art werden dort während des Messens angelegt, verschoben und gelöscht. Der gezeichnete Drehknopf
steht dort, wo das Gerät ihn meldet, und die anzufahrende Stellung pulsiert, bis der Schalter zur
Messung passt. Die Messleitungen werden einzeln von den Buchsen zu den Klemmen der Prüfstelle
gelegt: ein RCD, ein Hauptschalter, ein CEE-Stecker, ein Schukostecker, ein Überwachungsgerät, ein
berührbares Teil, die Adern der Zuleitung. Die Station Versorgung sagt, ob unter Spannung oder
spannungsfrei gemessen wird. Modus und Grenzwerte zeigt den Tastenblock des Geräts allein, mit den
einzustellenden Softkeys neben ihren Beschriftungen, und nennt die Normen samt Abschnitten, auf
denen die Messung beruht, und wozu sie gemacht wird. Die Softkeys der Zeichnung lassen sich
drücken: Sie schalten die Ansicht um oder öffnen die Liste einer Einstellung und bedienen sie wie
am Gerät, mit der vom Element angegebenen Wahl markiert. Die letzte Station wartet auf das
Ergebnis, setzt seine Werte auf das gezeichnete Display und sagt, wo weiter gemessen wird.

Geführt werden Spannung, Schutzleiter mit 200 mA und 25 A, Isolation mit fester und ansteigender
Spannung, die drei RCD-Prüfungen, die Schleifenimpedanz auf ihre vier Arten (mit vollem
Prüfstrom und drei für einen Stromkreis hinter einem RCD), Restspannung, das Ansprechen von
Isolationsüberwachungen und Differenzstromüberwachungen, der Ableitstrom an berührbaren Teilen,
der Strom mit der Zange und der Spannungsfall. Die Auswahlliste zeigt jede Messung mit der
Beschriftung ihrer Stellung am Drehschalter.

Eine Anleitung folgt dem, was das Element angibt. Eine Maschine, ein Gerät oder ein Betriebsmittel
gibt seinen Anschluss an: fest, CEE-Stecker oder Schukostecker. Schutzleiter und Isolation werden
dann an den Einspeiseklemmen, am gezogenen CEE-Stecker oder am gezogenen Schukostecker gemessen,
jeweils mit eigenem Bild der Messleitungen. Ist der RCD am Element vom Typ B, warnt die Anleitung
zur Schleifenimpedanz vor den Verfahren, die dieser Typ ausschließt, und zeigt auf das passende.
Ein RCD der Gebäudeinstallation gehört nicht zur Maschine: Die Anleitung fragt, wo der RCD steht,
die Maschine gibt den vorgeschalteten an, und gemessen wird an ihrem Hauptschalter.

**Messung wiederholen.** Sobald eine Kampagne einen Messwert einer Art hat, durchläuft die nächste
Messung dieser Art dieselben Stationen und überspringt zwei davon: den Drehschalter, wenn das Gerät
schon richtig steht, und die Messleitungen, wenn die Prüfspitzen dorthin gehören, wo sie schon
sind. Versorgung, Modus und Grenzwerte und die Messung selbst werden jedes Mal gezeigt, weil
Messen unter Spannung oder spannungsfrei und die Grenzwerte eines neuen Elements jedes Mal
gefragt sind.

![Station 2: Der Knopf dreht auf IΔN, das Gerät meldet noch IF](docs/images/de/guide-dial.png)

![Station 3: Messleitungen von den Buchsenreihen zu den Klemmen des RCD](docs/images/de/guide-leads.png)

**Außenleiter.** Elemente geben an, wie viele Außenleiter und ob N bei ihnen ankommen, vererbt
entlang des Baums. Die AUTO-Messungen des Geräts messen jedes Leiterpaar; Messwerte gegen einen
Leiter, der nicht vorhanden ist, bleiben erhalten, werden aber als entfallen gekennzeichnet und
aus Bewertung und Protokoll herausgelassen. Die geführte Spannungsmessung folgt der Angabe: Bei
drei Außenleitern misst sie die 400 V zwischen L1, L2 und L3 mit dem Drehfeld zuerst und danach
die Einzelspannungen, bei einem nur diese; eine Spannung, die nicht zum Erwarteten passt, wird
benannt.

**Fotos, über ihre Aufnahmezeit zugeordnet.** Fotos von Telefon oder Kamera werden einer
Kampagne in einem Zug hinzugefügt, und jedes findet seine Messung über die Aufnahmezeit, gelesen
aus den EXIF-Daten oder dem Dateinamen. Eine Zeitleiste zeigt Messungen und Fotos als Spuren wie
im Videoschnitt, mit einer Linie von jedem Foto zu seiner Messung. Geht die Uhr der Kamera falsch,
verschiebt ein seitlich gezogenes Foto alle, bis sie auf ihren Messungen sitzen; ein nach oben auf
eine Messung gezogenes Foto bindet nur dieses eine; eine Lücke verschiebt alles nach einer Pause.
Ein Foto, das nirgends passt, wartet auf einem Stapel und kann später auf eine Zeile der Tabelle
gezogen werden, oder auf ein Element des Aufbaus, wo es als Bild dieses Elements liegt.

![Die Kamerauhr ging 2½ Minuten vor: einmal ziehen, und jedes Foto sitzt auf seiner Messung](docs/images/de/photo-timeline.gif)

In der Fotoansicht wird ein über das Foto gezogenes Rechteck zu einer nummerierten Markierung mit
eigenem Text, und das Foto wird als Dokumentation, Hinweis oder Mangel eingestuft. Es lässt sich
drehen und zuschneiden; die Originaldatei bleibt als Beleg unberührt. Das Protokoll druckt die
Markierungen ins Foto, die Texte darunter, einen Mangel in Rot.

![Ein Foto eines RCD mit zwei nummerierten Markierungen, als Mangel eingestuft](docs/images/de/photo-marks.png)

**Prüfpläne, Wiederholungsprüfungen und Kampagnenvorlagen.** Ein Prüfplan führt in einem
Assistenten durch Fragen und Messungen; eine Besichtigung nach DIN VDE 0100-600 und, für eine
Maschine nach EN 60204-1, deren Besichtigung, Funktionsprüfungen und elektrische Prüfung liegen
als Entwürfe bei, jede Frage mit dem Abschnitt, auf dem sie beruht; sie werden in einem eigenen
Editor kopiert, geändert und umbenannt. Jede Kampagne nimmt jederzeit beliebig viele Pläne auf, in
beliebiger Reihenfolge abgearbeitet; jeder muss vor dem Abschluss der Kampagne abgearbeitet sein,
und ein mit Begründung übersprungener Messschritt gilt als abgearbeitet. Eine Wiederholungsprüfung
macht aus der letzten abgeschlossenen Kampagne eine Liste offener Punkte. Eine Kampagnenvorlage
behält Aufbau und Punkte einer Prüfung und lässt sich an derselben Anlage verwenden oder auf eine
andere gleicher Bauart kopieren. Als offenes Muster wird sie unterwegs bearbeitet und bietet beim
Abschluss an, was eine Kampagne anders gemacht hat; für Seriengeräte sind ihre Punkte und
Messungen fest, ihre Reihenfolge frei, und Abweichungen brauchen eine Begründung.

**Protokolle.** Protokolle entstehen aus Vorlagen in einem grafischen Editor mit Live-Vorschau,
Briefkopf und Logo, auf Deutsch oder Englisch, für jedes Protokoll gewählt. Ein Vorlagenblock kann
je Element keine, eine oder viele Messungen zeigen. Drei Vorlagen liegen bei: eine nach Elementen
geordnet, eine kompakte und eine, die zuerst die Prüfpläne nennt und dann jede Messgröße in der
Reihenfolge der Messung zusammenhält. Eine davon ist die Voreinstellung für neue Kampagnen. Eine
Kampagne bekommt ihre Vorlage, und ihre Vorschau zeigt das damit gezeichnete Protokoll. Ein
Protokoll nennt den Messtag und, bei der Unterschrift, den Tag, an dem die Kampagne abgeschlossen
wurde. Der Abschluss einer Kampagne versiegelt den Datensatz; archivierte PDFs tragen eine
Prüfsumme und behalten die Vorlage, mit der sie entstanden sind. Protokolle lassen sich als PAdES
mit einem X.509-Zertifikat aus einer PKCS#12-Datei oder direkt aus einer NSS-Datenbank wie der von
Firefox oder Thunderbird signieren; pinentry fragt nach dem Passwort des Schlüssels.

![Die erste Seite eines Protokolls](docs/images/de/report.png)

**Aufzeichnungen, die Bestand haben.** Messwerte, Einheiten und Zeitstempel lassen sich nach dem
Speichern nicht mehr ändern; inhaltliche Änderungen an einer Messung werden protokolliert und im
Protokoll gekennzeichnet. Abgeschlossene Kampagnen werden in einer Kette versiegelt, so dass ein
gelöschter oder veränderter Datensatz erkannt wird. Prüfintervalle je Elementart führen zu
Fälligkeiten und Folgeaufträgen in der Übersicht. Alle Messwerte aller Kampagnen lassen sich
durchsuchen und nach Kunde, Anlage, Kampagne, Messgröße, Bewertung, Zeitraum und Wertebereich
filtern.

**Datenübernahme.** Ein Prüftag aus einer IZYTRONIQ-Datenbankkopie wird als Kampagne übernommen,
mit Aufbau, Messungen und Prüfungen.

**Deutsch und Englisch, gemacht für Full HD.** Die Oberfläche spricht Deutsch oder Englisch, mit
Datum und Zahlen so geschrieben, wie die Sprache sie schreibt. Alles, was das Programm mitbringt,
folgt der Sprache: Elementarten, ihre Merkmale, Messgrößen und Bewertungen; Namen, die der Prüfer
eintippt, bleiben, wie sie geschrieben wurden. Die Sprache eines Protokolls wird eigens gewählt,
unabhängig von der Sprache des Programms: Eine auf Deutsch durchgeführte Prüfung kann als
englisches Protokoll an den Kunden gehen. Das Layout ist für Full-HD-Bildschirme (1920 × 1080)
gemacht, die übliche Anzeige eines Laptops im Außeneinsatz.

![Dieselbe Kampagne auf Englisch und auf Deutsch, jeweils mit Namen in ihrer Sprache](docs/images/de/languages.png)

## Normen

OkeyDocu entnimmt seine Grenzwerte, Prüfpläne, Prüffragen und Hinweise den unten genannten Normen.
Es nennt sie dort, wo es sie verwendet, in der Grundlage jeder Messung und in den Fragen eines
Plans, und fasst sie in eigene Worte: Es wird kein Normtext mitgeliefert. Sie informieren den
Prüfer; sie ersetzen die Norm nicht, und der Prüfer entscheidet, was für eine Prüfung gilt, und
prüft die gültige Ausgabe.

- **Prüfung von Anlagen:** DIN VDE 0100-600:2017 (IEC 60364-6), mit DIN VDE 0100-410 für die
  Abschaltung und DIN VDE 0100-520 mit DIN 18015-1 für den Spannungsfall.
- **Elektrische Ausrüstung von Maschinen:** EN 60204-1:2018 (VDE 0113-1), Kapitel 18 in der
  Fassung von A1:2025: Schutzleitersystem, Isolation, Spannung, Restspannung, Schleifenimpedanz und
  Funktionsprüfungen, die Kurzschlussfestigkeit der Maschine und die Unterlagen nach Anhang I. Für
  diese Unterlagen nennt der Plan einer Maschinenprüfung IEC 82079-1, IEC 61082-1, IEC 81346-1 und
  -2, IEC 62023, IEC 62027, IEC 61666, IEC 62491 und die Sicherheitszeichen nach ISO 7010; für den
  Schaltschrank EN 61439-1.
- **Elektrische Geräte nach Instandsetzung und bei Wiederholungsprüfung:** DIN EN 50678 (VDE 0701)
  und DIN EN 50699 (VDE 0702), für Schutzleiterwiderstand und Berührungsstrom, letzterer gemessen,
  wie IEC 60990 es beschreibt.
- **Messverfahren und Messgeräte:** die Reihe IEC 61557, Teil 2 (Isolation), 3
  (Schleifenimpedanz), 4 (Durchgang), 6 (RCD), 7 (Drehfeld), 8 (Isolationsüberwachung),
  11 (Differenzstromüberwachung) und 13 (Strommesszangen); VDE 0413 für die Bedingungen, unter
  denen solche Geräte wie angegeben messen.
- **Schutzeinrichtungen:** EN 60898-1 und IEC 60947-2 für die Auslösekennlinien von
  Leitungsschutzschaltern, IEC 62020-1 für Differenzstromüberwachungen.

## Stand

OkeyDocu wird aktiv entwickelt und hat noch keine erste Veröffentlichung. Die mitgelieferten
Prüfpläne und Grenzwerte sind Entwürfe zur fachlichen Prüfung; der Prüfer entscheidet, was für eine
Prüfung gilt.

## Starten

OkeyDocu braucht Python 3.12 und PySide6 aus der Distribution (Paket `python3-pyside6`), damit der
Plasma-Stil verwendet wird.

    tools/setup-venv.sh
    .venv/bin/python -m okeydocu

`tools/install-desktop-entry.sh` trägt das Programm mit seinem Symbol ins Startmenü des Benutzers
ein (`--remove` nimmt beides wieder heraus). Daten liegen in `~/.local/share/OkeyDocu`;
`OKEYDOCU_DATA` wählt einen anderen Ordner.

Um das Programm ohne Messgerät und ohne eigene Daten auszuprobieren:

    .venv/bin/python -m okeydocu --testproject prime

Das startet es mit einem erfundenen Projekt in einem eigenen Ordner, mit einem simulierten
PROFITEST PRIME: Frontplatte, Drehschalter, Anleitungen und Einstellungslisten, und Zufallswerte.
Ein Klick auf den gezeichneten Drehschalter dreht ihn, und die letzte Station einer Anleitung hat
einen Knopf, der misst. Das Projekt bleibt von Start zu Start erhalten; `--fresh` beginnt es neu.

## Tests

    .venv/bin/python -m pytest

## Dokumentation

Der Aufbau des Programms ist in [docs/architecture.md](docs/architecture.md) beschrieben, die
Geräteschicht in [docs/hardware-abstraction.md](docs/hardware-abstraction.md), die Regeln der
Oberfläche in [docs/gui-design.md](docs/gui-design.md); diese Dokumente sind englisch.

Die Bilder dieser Seite werden von `tools/readme-images.sh` aus erfundenen Daten erzeugt, das sie
nach `docs/images` (englisch) und `docs/images/de` (deutsch) schreibt.

## Lizenz

OkeyDocu wird von Thorsten Schnebeck geschrieben, der alle Rechte daran hält. Der Code wird mit
Claude von Anthropic programmiert, eingesetzt als Coding-Agent unter seiner Leitung.

GPL-3.0-or-later, siehe [LICENSES](LICENSES/GPL-3.0-or-later.txt). Die Bildschirmfotos zeigen
erfundene Daten. PROFITEST PRIME, IZYTRONIQ und GOSSEN METRAWATT sind Namen ihres Inhabers.
OkeyDocu steht in keiner Verbindung zu ihm.

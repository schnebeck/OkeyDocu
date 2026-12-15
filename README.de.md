[English](README.md) · **Deutsch**

![OkeyDocu – Prüfen und Dokumentieren vor Ort](docs/images/de/banner.png)

# OkeyDocu

> [!CAUTION]
> ***Messen und Prüfen an elektrischen Anlagen und Maschinen ist lebensgefährlich.** Gefahr geht
> von spannungsführenden Teilen aus, von Prüfspannungen und von Maschinen, die während der
> Prüfung laufen. Diese Arbeiten dürfen nur Elektrofachkräfte mit der nötigen Ausbildung,
> Kenntnis und Erfahrung ausführen (DGUV Vorschrift 3), Prüfungen nur zur Prüfung befähigte
> Personen (TRBS 1203); außerhalb Deutschlands gelten die Regeln des jeweiligen Landes.
> OkeyDocu führt und dokumentiert. Es ersetzt weder diese Qualifikation noch die
> Bedienungsanleitung des Messgeräts oder die Sicherheitsregeln am Arbeitsplatz.*
>
> ***Keine Gewähr, Benutzung auf eigene Gefahr.** Normen, Grenzwerte und Prüfpläne in OkeyDocu
> sind sorgfältig recherchiert. Sie können trotzdem unvollständig, veraltet oder fehlerhaft
> sein und sind keine Rechtsberatung. Für die Prüfung und ihre Grundlagen ist verantwortlich,
> wer das Protokoll unterschreibt. OkeyDocu ist freie Software und wird ohne jede
> Gewährleistung bereitgestellt; die Haftung ist ausgeschlossen, soweit das Gesetz es zulässt,
> siehe Abschnitte 15 und 16 der [GPL](LICENSES/GPL-3.0-or-later.txt).*

OkeyDocu unterstützt alle, die Maschinen und elektrische Anlagen prüfen und das nachweisen
müssen: Hersteller, die eine Maschine in Verkehr bringen, Elektrofachkräfte, Prüfer und
Servicetechniker, deren Arbeitsplatz zwischen Schaltschrank, Motor und RCD liegt. Die Messgeräte
bleiben in ihrer Hand, OkeyDocu läuft auf dem Laptop daneben. Jeder Messwert wird im Moment der
Messung dem richtigen Teil der Anlage zugeordnet, Fotos finden ihre Messung über die
Aufnahmezeit, und das Prüfprotokoll entsteht während der Prüfung statt im Nachgang.

Am Anfang steht die Frage, mit der auch die Arbeit beginnt: In welcher Rolle wird gemessen, und
was steht dafür an? Der Hersteller einer Maschine wählt aus dem, was das Programm für das
Inverkehrbringen anbietet: Besichtigung, elektrische Prüfung und Funktionsprüfung nach
EN 60204-1 sowie die Geräuschangabe nach der Maschinenverordnung. Jede Aufgabe nennt ihre
Rechtsgrundlage und bringt ihren Prüfplan oder ihre Messungen in der Reihenfolge der Arbeit mit.

Eine Kampagne fasst alle Messgeräte zusammen, die diese Aufgaben brauchen: den
Installationstester, der seine Messwerte live sendet, ein Isolationsmessgerät und einen
Schallpegelmesser, die abgelesen werden, einen Klimasensor für die Prüfbedingungen. Jeder
Messwert ist seinem Gerät zugeordnet, und das Protokoll führt alle auf.

OkeyDocu orientiert sich an der Praxis vor Ort. Eine Anlage muss nicht vorab erfasst werden;
Elemente werden dort angelegt, wo man sie vorfindet. Wie eine Messung korrekt und normgerecht
durchzuführen ist, wird für jede Messgröße interaktiv am Bildschirm illustriert, durchgeführt
und erklärt. Jede abgeschlossene Prüfung kann als Vorlage für die nächste dienen und wird von
Kampagne zu Kampagne präziser.

OkeyDocu ist freie Software unter der GPL. Es läuft unter Linux und hält alle Daten lokal auf
dem eigenen Rechner. Messgeräte sind über eine Hardware-Abstraktion angebunden: Jedes Gerät ist
ein Treiber, der seine Messungen in ein gemeinsames Vokabular übersetzt; das Programm selbst
bleibt für alle gleich. Unterstützt werden der PROFITEST PRIME von
[GOSSEN METRAWATT](https://www.gossenmetrawatt.com) per USB oder Bluetooth, als abgelesene
Geräte das Brymen BM877 und der Schallpegelmesser PCE-428 mit dem Kalibrator PCE-SC 43 sowie
per Bluetooth Klimasensoren wie der LYWSD03MMC und das Tempest WEATHERmeter. Ein weiteres Gerät
kommt als weiterer Treiber hinzu.

Entwickelt und erprobt wird OkeyDocu im Prüfalltag. Beim PROFITEST PRIME nutzt es den
Push/Print-Betrieb: Der Prüfer misst wie gewohnt am Gerät; das Ergebnis geht jedoch nicht in
den Gerätespeicher, sondern direkt an OkeyDocu.

**Gleich ausprobieren:** Die [aktuelle Version](https://github.com/schnebeck/OkeyDocu/releases/latest) enthält ein Flatpak-Paket mit zwei
Beispielprojekten, simulierten Messgeräten und erfundenen Daten. Unter
[Installation und Start](#installation-und-start) steht, wie es installiert wird und wie das
Programm zum Messen mit Geräten aus dem Quelltext läuft.

![Die Übersicht: offene und abgeschlossene Kampagnen, Stammdaten, Prüfpläne und Vorlagen](docs/images/de/overview.png)

## Funktionen

**Messkampagnen.** Jede Prüfung ist eine Kampagne an der Anlage eines Kunden, mit
Vorgangsnummer, Ansprechpartner und Prüfer. Die Arbeitsansicht wird von oben nach unten
abgearbeitet:
- Der **Kopf** nennt Kampagne, Kunde, Anlage, Vorgang und Ansprechpartner.
- Die **Messzeile** ist der Ort, an dem eine Messung beginnt: Messgerät, Messart und der Knopf
  zur geführten Messung.
- Der **Datenbereich** stellt die Messwerte dem Aufbau der Anlage gegenüber. Messwerte lassen
  sich per Ziehen umbuchen, und der Anlagenbaum vergleicht den aktuellen Messumfang mit dem der
  letzten Prüfung. Im Baum stehen auch die Prüfpläne der Kampagne, jeweils unter dem Element, an
  dem ihre Einträge gebucht sind; wer einen Plan auf ein anderes Element zieht, bucht seine
  Einträge um. Nach dem Abschluss hängen die abgelegten Protokolle unter der Anlage und lassen
  sich von dort öffnen oder als Kopie speichern.
- Die **Abschlusszeile** zeigt, was vor dem Abschluss noch offen ist, und beendet die Kampagne.
- Die **Statuszeile** nennt jederzeit den Stand: Kampagne, Rolle, Messgerät.

Womit eine Kampagne arbeitet, also Prüfer, Prüfbereiche und Messgeräte, liegt wie die Liste
aller Kampagnen in einer Schublade am linken Fensterrand.

![Eine Kampagne nach Vorlage mit Prüfplan: Aufbau, Messwerte, offene Punkte und das gewählte Element](docs/images/de/campaign.png)

**Messaufgaben nach Rolle.** Was zu messen ist, ergibt sich aus der Rolle. Wer eine Maschine in
Verkehr bringt, wählt als Hersteller aus dem Angebot des Programms:
- elektrische Ausrüstung besichtigen, EN 60204-1, 18.1
- elektrische Ausrüstung prüfen, EN 60204-1, 18.2 und 18.3
- Funktionen prüfen, EN 60204-1, 18.6
- Geräuschangabe ermitteln, Verordnung (EU) 2023/1230, Anhang III, 1.7.4.2

Jede Aufgabe nennt ihre Rechtsgrundlage und bringt mit, was sie braucht: ihren Prüfplan oder
ihre Messarten in der Reihenfolge der Arbeit, dazu ihren Prüfbereich. Die Karte sagt außerdem,
wo in dieser Rolle gemessen wird, je nach Anschluss der Maschine: an den Stiften des Steckers
oder ab den Netzanschlussklemmen. Der Anschluss am Einsatzort ist Sache des Errichters.

![Die Karte der Messaufgaben: die Rolle des Herstellers, der Ort der Messung und drei gewählte Aufgaben](docs/images/de/tasks.png)

Gewählt wird beim Anlegen der Kampagne oder später in der Seitenleiste, die die Aufgaben mit
ihrem Stand zeigt. Die Statuszeile nennt die Rolle, damit immer sichtbar ist, woran gerade
gearbeitet wird; im Protokoll steht sie nicht. Rollen und Aufgaben sind eine Katalogdatei, die
das Programm nicht beim Namen kennt: Ein weiteres Arbeitsfeld kommt mit eigenen Einträgen und
Plänen hinzu.

**Mehrere Messgeräte in einer Kampagne.** Eine Kampagne ist nicht an ein Messgerät gebunden.
Weitere werden direkt in der Einrichtung der Kampagne eingebucht und lassen sich wieder
ausbuchen, solange sie nicht gemessen haben:
- der PROFITEST PRIME, dessen Messwerte per Push/Print über USB oder Bluetooth live eintreffen
- abgelesene Messgeräte, geführt an ihrem eigenen Abbild: das Isolationsmessgerät Brymen BM877
  und der Schallpegelmesser PCE-428 mit dem Kalibrator PCE-SC 43
- Bluetooth-Sensoren für die Prüfbedingungen: Klimasensoren wie der LYWSD03MMC und das Tempest
  WEATHERmeter
- Eingabe von Hand sowie ein Simulator zum Ausprobieren

![Die Messgeräte einer Kampagne: drei gebucht, ein Schallpegelmesser und sein Kalibrator zum Hinzufügen](docs/images/de/instruments-booked.png)

Das jeweils verwendete Gerät wird über ein Suchfeld gewählt, anhand von Abbildung, Bezeichnung
oder unterstützter Messung; die Liste der Messarten folgt dem Gerät. Jeder Messwert ist seinem
Messgerät zugeordnet, und das Protokoll führt alle eingesetzten Geräte mit Seriennummer und
Kalibrierung auf.

![Die Messzeile: Der neben dem PROFITEST PRIME eingebuchte Klimasensor ist gewählt, seine Messung wird angeboten](docs/images/de/instruments-row.png)

**Prüfbereiche.** Eine Kampagne umfasst ein oder mehrere Felder mit eigenen Messungen und
eigener Bedingung für den Abschluss: elektrische Sicherheit und Geräuschemission. Sie werden
gebucht wie Messgeräte. Ein gebuchter Bereich, der diesmal nicht geprüft wird, entfällt mit
Begründung und bleibt im Datensatz.

**Messwerte live per Push/Print.** Im Push/Print-Betrieb legt der PROFITEST PRIME keine
Ergebnisse im eigenen Speicher ab, sondern überträgt sie direkt an OkeyDocu. Dort wird jedes
Ergebnis sofort gesichert und dem gewählten Element zugeordnet. Zu Beginn einer Kampagne wird die
Geräteuhr gestellt, die Statusleiste zeigt den Verbindungszustand. Ohne Verbindung im Gerät
gespeicherte Messungen lassen sich nachträglich auslesen. Messwerte können auch von Hand erfasst
werden, und ein Simulator erlaubt das Ausprobieren ohne Messgerät.

**Abgleich der Prüfeinstellung mit dem RCD.** Jede RCD-Messung enthält die am Messgerät
eingestellten Werte: Bemessungsdifferenzstrom, Typ und Bemessungsstrom. OkeyDocu gleicht sie mit
den Typenschilddaten des zugehörigen RCD ab, auch wenn dieser übergeordnet oder der Maschine
vorgeschaltet ist. Abweichungen werden sofort gemeldet, solange eine Nachmessung noch möglich ist.
Der Messwert bleibt gespeichert und gekennzeichnet, bis Einstellung, RCD-Daten oder Zuordnung
korrigiert sind. Fehlende Angaben am RCD werden benannt, aber nicht bewertet.

![Ein RCD wurde mit 300 mA und Typ AC geprüft, laut Typenschild hat er 30 mA und Typ A](docs/images/de/settings-check.png)

**Prüfbedingungen.** Bluetooth-Klimasensoren wie der LYWSD03MMC mit freier pvvx-Firmware
messen Temperatur und Luftfeuchte; das Tempest WEATHERmeter erfasst zusätzlich Luftdruck und
Wind.
Sensoren lassen sich nach Modell oder Geräteklasse suchen und filtern; angemeldete Sensoren sind
gekennzeichnet. Zur eindeutigen Identifikation zeigt der Sensor auf Anforderung eine Kennzahl im
Display, danach wird er einmalig unter eigenem Namen angemeldet.

![Sensoren anmelden: zwei in Reichweite, einer schon angemeldet, der andere gewählt und benannt](docs/images/de/sensor-enrol.png)

In der geführten Messung wird der Sensor am Betriebsmittel platziert. Der Messwert wird erst
übernommen, wenn sich die Temperatur eine Minute lang um weniger als 0,1 °C geändert hat.
Temperatur und Luftfeuchte erscheinen ohne Bewertung als Prüfbedingungen im Protokollkopf; der
Sensor ist dort als nicht kalibriert ausgewiesen.

![Der Sensor kommt aus einer warmen Jackentasche und gleicht sich noch an](docs/images/de/sensor-settle.png)

**Messgeräte ohne Schnittstelle.** Geräte, die nur abgelesen werden können, wie das
Isolationsmessgerät Brymen BM877, werden einmalig mit Seriennummer und Kalibrierdaten angelegt.
Sie können eine eigene Kampagne führen oder ergänzend eingebucht werden, etwa während der
PROFITEST PRIME zur Kalibrierung ist. Die Anleitung zeigt Drehschalter, Messleitungen und Tasten
am Abbild des Geräts; abschließend wird der Displaywert eingegeben. OkeyDocu prüft ihn auf
Plausibilität, bewertet ihn gegen einen vorgeschlagenen Grenzwert und speichert ihn als Messwert
dieses Geräts. Spannung und Isolation werden Leiterpaar für Leiterpaar erfasst. Das Protokoll
nennt die Genauigkeitsklasse, die ein solches Gerät angibt.

![Das BM877 neben der Prüfstelle; das Display zeigt den abgelesenen Isolationswiderstand](docs/images/de/bm877.png)

**Geräuschemission einer Maschine.** Die Geräuschangabe einer Maschine wird mit einem
abgelesenen Schallpegelmesser, dem PCE-428, ermittelt und als nummerierte Schritte abgearbeitet:
- Kalibrierprüfung vor der Messreihe
- Fremdgeräusch bei stehender Maschine
- Schalldruckpegel an jedem Arbeitsplatz bei laufender Maschine
- Kalibrierprüfung nach der Messreihe; weichen beide um mehr als 0,5 dB voneinander ab, ist die
  Reihe ungültig

Ein Arbeitsplatz ist ein eigenes Element unterhalb der Maschine. Er gibt die Körperhaltung an,
aus der sich die Mikrofonhöhe ergibt, und die Abstände zur Hauptquelle; die Anleitung zeichnet
ihn mit dem Mikrofon auf dem Stativ. Die Messumgebung wird mit Abmessungen und äquivalenter
Absorptionsfläche geführt, bestimmt nach einem der beiden Verfahren aus EN ISO 3744, Anhang A.
Die Kampagne bewahrt eine Kopie der Messumgebung im Zustand der Messung.

![Eine Kampagne zur Geräuschemission: die Aufgabe als nummerierte Schritte in der Seitenleiste, die Rolle in der Statuszeile](docs/images/de/noise.png)

Ausgewertet wird nach EN ISO 11202: Mittelung je Arbeitsplatz und Betriebszustand, Korrektur
für Fremdgeräusch und Raum, dazu die erreichte Genauigkeitsklasse und die Messunsicherheit.
Überschreitet ein Arbeitsplatz 80 dB(A), ist auch die Schallleistung fällig. Sie wird nach
EN ISO 3746 auf einer Messfläche um die Maschine gemessen, Position für Position nach einem
Plan, den die Anleitung zeichnet. Eine Karte zeigt jeden Rechenschritt und was anzugeben ist.
Die Geräuschemissionsangabe ist eine eigene Protokollvorlage mit den Zweizahl-Angaben nach
EN ISO 4871 und den Sätzen für die Betriebsanleitung.

**Geführte Messung.** Die geführte Messung gliedert jeden Ablauf in Stationen; jedes Messgerät
bringt seinen eigenen Ablauf mit. Beim PROFITEST PRIME sind es sechs:
- **Anlage:** Auswahl des Messorts im Anlagenbaum. Elemente lassen sich hier während der Messung
  anlegen, verschieben und löschen.
- **Drehschalter:** Das Abbild zeigt die gemeldete Schalterstellung und hebt die erforderliche
  hervor, bis sie eingestellt ist.
- **Messleitungen:** Die Leitungen werden Schritt für Schritt von den Buchsen zur Prüfstelle
  geführt, etwa an RCD, Hauptschalter, CEE- oder Schukostecker, Überwachungsgerät, berührbare
  Teile oder die Adern der Zuleitung.
- **Versorgung:** Angabe, ob unter Spannung oder spannungsfrei gemessen wird.
- **Modus und Grenzwerte:** Darstellung des Tastenblocks mit den einzustellenden Softkeys,
  ergänzt um die maßgeblichen Normabschnitte und den Zweck der Messung. Die Softkeys sind
  bedienbar wie am Gerät; die vom Element vorgegebene Einstellung ist markiert. Einen frei
  einstellbaren Wert, etwa einen eigenen Grenzwert, schickt der Laptop in das Feld, das am Gerät
  mit dem Stift geöffnet ist; das Gerät übernimmt ihn sofort. Für den Schutzleiterwiderstand
  steht dort schon der Grenzwert, der sich aus Länge und Querschnitt der Anschlussleitung ergibt.
- **Messen:** Das Ergebnis erscheint im Display-Abbild, zusammen mit dem Hinweis, wo als Nächstes
  zu messen ist.

Geführte Messungen gibt es für:
- Spannung
- Schutzleiterwiderstand mit 200 mA und 25 A
- Isolationswiderstand mit fester und ansteigender Prüfspannung
- die drei RCD-Prüfungen
- Schleifenimpedanz in vier Varianten: mit vollem Prüfstrom sowie drei Verfahren für Stromkreise
  hinter einem RCD
- Restspannung
- Ansprechwerte von Isolations- und Differenzstromüberwachungen
- Ableitstrom an berührbaren Teilen
- Strommessung mit Zange
- Spannungsfall

Die Auswahlliste zeigt zu jeder Messung die zugehörige Drehschalterstellung.

Die Anleitung passt sich den Angaben des Elements an. Je nach Anschlussart (fest, CEE- oder
Schukostecker) werden Schutzleiter und Isolation an den Einspeiseklemmen oder am gezogenen
Stecker gemessen, jeweils mit passender Leitungsführung. Bei einem RCD vom Typ B weist die
Anleitung zur Schleifenimpedanz auf ungeeignete Verfahren hin und empfiehlt das passende. Liegt
der RCD in der Gebäudeinstallation statt in der Maschine, wird seine Lage abgefragt und am
Hauptschalter der Maschine gemessen.

**Wiederholte Messungen.** Liegt in einer Kampagne bereits ein Messwert derselben Art vor,
entfallen zwei Stationen: der Drehschalter, wenn er bereits richtig steht, und die
Messleitungen, wenn die Prüfspitzen schon richtig sitzen. Versorgung, Grenzwerte und die Messung
selbst werden stets abgefragt, da sie sich von Element zu Element unterscheiden können.

![Station 2: Der Knopf dreht auf IΔN, das Gerät steht noch auf IF](docs/images/de/guide-dial.png)

![Station 3: Messleitungen von den Buchsen zu den Klemmen des RCD](docs/images/de/guide-leads.png)

**Außenleiter.** Für jedes Element ist hinterlegt, wie viele Außenleiter anliegen und ob ein
Neutralleiter vorhanden ist; untergeordnete Elemente übernehmen diese Angaben. Die AUTO-Messungen
des Geräts erfassen alle Leiterpaare. Messwerte zu nicht vorhandenen Leitern bleiben gespeichert,
gelten jedoch als entfallen und gehen weder in die Bewertung noch ins Protokoll ein. Die
geführte Spannungsmessung prüft bei drei Außenleitern zunächst Drehfeld und Außenleiterspannungen,
anschließend die Einzelspannungen; bei einem Außenleiter nur diese. Unplausible Spannungen werden
gemeldet.

**Fotos, zugeordnet über die Aufnahmezeit.** Fotos von Smartphone oder Kamera werden gesammelt
importiert und anhand der Aufnahmezeit aus EXIF-Daten oder Dateinamen ihrer Messung zugeordnet.
Eine Zeitleiste stellt Messungen und Fotos wie im Videoschnitt als Spuren dar.
- Eine falsch gehende Kamerauhr lässt sich korrigieren, indem man ein Foto verschiebt; alle
  übrigen folgen.
- Einzelne Fotos lassen sich gezielt einer Messung zuordnen.
- Pausen in der Aufnahmefolge lassen sich als Lücke berücksichtigen.
- Nicht zuordenbare Fotos werden gesammelt und können später einer Messung oder einem Element
  zugewiesen werden.

![Die Kamerauhr ging 2½ Minuten vor: einmal ziehen, und alle Fotos sitzen auf ihren Messungen](docs/images/de/photo-timeline.gif)

Im Foto lassen sich Bereiche markieren und nummeriert beschriften. Jedes Foto wird als
Dokumentation, Hinweis oder Mangel eingestuft und kann gedreht und zugeschnitten werden; die
Originaldatei bleibt als Beleg unverändert. Das Protokoll zeigt die Markierungen im Foto, die
Beschriftungen darunter und Mängel in Rot.

![Foto eines RCD mit zwei nummerierten Markierungen, als Mangel eingestuft](docs/images/de/photo-marks.png)

**Prüfpläne, Wiederholungsprüfungen und Vorlagen.** Prüfpläne führen als Assistent durch Fragen
und Messungen; jede Messung läuft über die geführte Messung ihrer Messart, wo das Messgerät eine
hat. Als Entwürfe enthalten sind die Besichtigung nach DIN VDE 0100-600 sowie für
Maschinen nach EN 60204-1 Besichtigung, Funktionsprüfungen und elektrische Prüfung; jede Frage
verweist auf ihren Normabschnitt. Ein eigener Editor erlaubt es, Pläne zu kopieren, anzupassen
und umzubenennen. Hat sich ein Entwurf in einer Kampagne bewährt, wird er nach dem Abarbeiten
direkt dort freigegeben.
- Einer Kampagne lassen sich beliebig viele Pläne zuweisen, die in beliebiger Reihenfolge
  abgearbeitet werden. Vor dem Abschluss müssen alle erledigt sein; begründet übersprungene
  Messschritte gelten als erledigt.
- Eine Wiederholungsprüfung erzeugt aus der letzten abgeschlossenen Kampagne eine Liste offener
  Prüfpunkte.
- Eine Kampagnenvorlage übernimmt Aufbau und Prüfpunkte einer Prüfung, für dieselbe oder eine
  baugleiche Anlage. Offene Vorlagen entwickeln sich mit jeder Prüfung weiter; beim Abschluss
  werden Abweichungen zur Übernahme angeboten. Für Seriengeräte sind Prüfpunkte und Messungen
  verbindlich, nur die Reihenfolge ist frei, und Abweichungen sind zu begründen.

![Ein Prüfplan an einer Maschine: Sein erster Schritt hat die geführte Messung an der Maschine geöffnet, die Messleitungen liegen an PE-Schiene und Gehäuse](docs/images/de/plan.png)

**Protokolle.** Protokolle entstehen aus Vorlagen, die in einem grafischen Editor mit
Live-Vorschau, Briefkopf und Logo gestaltet werden. Die Sprache, Deutsch oder Englisch, wird je
Protokoll gewählt. Mitgeliefert werden fünf Vorlagen: nach Elementen gegliedert, kompakt, nach
Prüfplänen und Messgrößen geordnet, die Geräuschemissionsangabe und die Abnahme der
Sicherheitsfunktionen einer Maschine. Eine davon ist Standard für neue Kampagnen. Das
Protokoll nennt den Messtag und bei der Unterschrift das Abschlussdatum.

Das erste Bild an der Anlage erscheint im Protokollkopf neben den Angaben zum Prüfobjekt; ein
anderes lässt sich über sein Kontextmenü wählen. In der Gliederung nach Elementen stehen die
Antworten eines Prüfplans als eigene Tabelle bei ihrem Element, die begründet ausgelassenen
Fragen direkt darunter. Ein Prüfplan, der an mehreren Elementen abgearbeitet wurde, etwa an
jedem Not-Halt, steht auf Wunsch als eine Tabelle mit einer Spalte je Element. Die Bauteilliste
nennt jedes Sicherheitsbauteil mit Typ und Seriennummer, nach Baugruppen, und markiert eine
Seriennummer, die zwei Teile tragen. Ein Seitenumbruch stellt die folgenden Seiten quer, damit
breite Tabellen die lange Seite bekommen.

**Maschinen und ihre Bauteile.** Neben Anlagen kennt die Struktur die elektrische Ausrüstung
einer Maschine, jedes Teil mit eigenem Symbol: Schaltschrank, Lasttrennschalter, Schütz,
Leitungsschutzschalter, Sicherung, Netzteil, Antriebsregler, Klemmleiste, SPS,
Sicherheitssteuerung, E/A- und Sicherheits-E/A-Baugruppen, Feldbus, Lüfter, Sensor,
Verriegelungseinrichtung, Not-Halt, Drucktaster und Leuchtmelder, dazu je Klasse nach
IEC 81346-2 eine allgemeine Art für den Rest. Seriennummern werden in einer Tabelle aller Teile
unter einem Element erfasst, von Hand oder mit dem Scanner, und mit einer Liste aus dem
Engineering-Werkzeug oder vom Hersteller abgeglichen: Was stimmt, was fehlt, was abweicht und
was dem Baum fehlt.

Mit dem Abschluss wird die Kampagne versiegelt. Archivierte PDFs erhalten eine Prüfsumme und
bewahren die verwendete Vorlage. Protokolle lassen sich als PAdES signieren, mit einem
X.509-Zertifikat aus einer PKCS#12-Datei oder aus einer NSS-Datenbank, etwa der von Firefox oder
Thunderbird.

![Die erste Seite eines Protokolls](docs/images/de/report.png)

**Belastbare Nachweise.** Messwerte, Einheiten und Zeitstempel sind nach dem Speichern
unveränderlich. Inhaltliche Änderungen an einer Messung werden protokolliert und im Protokoll
kenntlich gemacht. Abgeschlossene Kampagnen sind kryptografisch verkettet, sodass gelöschte oder
veränderte Datensätze erkannt werden. Prüfintervalle je Elementart ergeben Fälligkeiten und
Folgeaufträge. Sämtliche Messwerte aller Kampagnen sind durchsuchbar und nach Kunde, Anlage,
Kampagne, Messgröße, Bewertung, Zeitraum und Wertebereich filterbar.

**Datenübernahme.** Prüftage aus einer IZYTRONIQ-Datenbankkopie lassen sich samt Aufbau,
Messungen und Prüfungen als Kampagne übernehmen.

**Zweisprachig, ausgelegt auf Full HD.** Oberfläche und Protokolle gibt es auf Deutsch und
Englisch, mit landesüblicher Schreibweise von Datum und Zahlen. Alle mitgelieferten Inhalte wie
Elementarten, Merkmale, Messgrößen und Bewertungen folgen der gewählten Sprache; eigene Eingaben
bleiben unverändert. Die Protokollsprache ist unabhängig von der Oberfläche wählbar, sodass eine
auf Deutsch durchgeführte Prüfung als englisches Protokoll an den Kunden gehen kann. Eigene Prüfpläne können ihre Fragen in
mehreren Sprachen enthalten: Beantwortet wird auf Deutsch, gedruckt auf Englisch. Die
Oberfläche ist auf Full-HD-Bildschirme (1920 × 1080) ausgelegt, wie sie bei Laptops im
Außeneinsatz üblich sind.

![Dieselbe Kampagne auf Englisch und auf Deutsch, jeweils mit Namen in der eigenen Sprache](docs/images/de/languages.png)

## Normen

Grenzwerte, Prüfpläne, Prüffragen und Hinweise in OkeyDocu beruhen auf den folgenden Normen.
OkeyDocu nennt sie dort, wo sie angewendet werden, und gibt ihren Inhalt in eigenen Worten
wieder; Normtexte werden nicht mitgeliefert. Die Angaben dienen der Orientierung und ersetzen
nicht die Norm. Welche Anforderungen für eine Prüfung gelten und welche Ausgabe maßgeblich ist,
entscheidet der Prüfer.

- **Prüfung von Anlagen:** DIN VDE 0100-600:2017 (IEC 60364-6), ergänzt um DIN VDE 0100-410 für
  die Abschaltbedingungen und DIN VDE 0100-520 mit DIN 18015-1 für den Spannungsfall.
- **Elektrische Ausrüstung von Maschinen:** EN 60204-1:2018 (VDE 0113-1), Kapitel 18 in der
  Fassung A1:2025: Schutzleitersystem, Isolation, Spannung, Restspannung, Schleifenimpedanz und
  Funktionsprüfungen, Kurzschlussfestigkeit sowie die Dokumentation nach Anhang I. Für die
  Dokumentation verweist der Prüfplan auf IEC 82079-1, IEC 61082-1, IEC 81346-1 und -2,
  IEC 62023, IEC 62027, IEC 61666, IEC 62491 und die Sicherheitszeichen nach ISO 7010, für den
  Schaltschrank auf EN 61439-1.
- **Elektrische Geräte nach Instandsetzung und bei Wiederholungsprüfungen:** DIN EN 50678
  (VDE 0701) und DIN EN 50699 (VDE 0702) für Schutzleiterwiderstand und Berührungsstrom, dieser
  gemessen nach IEC 60990.
- **Messverfahren und Messgeräte:** Normenreihe IEC 61557, Teil 2 (Isolation), 3
  (Schleifenimpedanz), 4 (Durchgang), 6 (RCD), 7 (Drehfeld), 8 (Isolationsüberwachung),
  11 (Differenzstromüberwachung) und 13 (Strommesszangen), dazu VDE 0413 für die Bedingungen,
  unter denen solche Geräte ihre Genauigkeit einhalten.
- **Geräuschemission von Maschinen:** Verordnung (EU) 2023/1230, Anhang III, 1.7.4.2 für die
  geforderten Angaben; EN ISO 11202 für den Emissions-Schalldruckpegel am Arbeitsplatz,
  EN ISO 3746 für die Schallleistung, EN ISO 3744, Anhang A, für die Eignung der Messumgebung und
  EN ISO 4871 für die Angabe der Werte; IEC 61672-1 und IEC 60942 für die Klassen von
  Schallpegelmesser und Kalibrator.
- **Schutzeinrichtungen:** EN 60898-1 und IEC 60947-2 für die Auslösekennlinien von
  Leitungsschutzschaltern, IEC 62020-1 für Differenzstromüberwachungen.

## Entwicklungsstand

OkeyDocu befindet sich in aktiver Entwicklung. Die veröffentlichten Versionen stehen auf
[GitHub](https://github.com/schnebeck/OkeyDocu/releases), jeweils mit dem Flatpak-Paket zum
Installieren. Die mitgelieferten Prüfpläne und Grenzwerte sind Entwürfe und noch fachlich zu
prüfen. Welche Anforderungen für eine Prüfung gelten, entscheidet der Prüfer.

## Installation und Start

OkeyDocu benötigt Python 3.12 und PySide6 aus der Distribution (Paket `python3-pyside6`), damit
der Plasma-Stil verwendet wird.

    tools/setup-venv.sh
    .venv/bin/python -m okeydocu

`tools/install-desktop-entry.sh` richtet einen Startmenüeintrag mit Programmsymbol ein;
`--remove` entfernt ihn wieder. Die Daten liegen in `~/.local/share/OkeyDocu`, ein anderer
Ordner lässt sich über `OKEYDOCU_DATA` festlegen. Unter KDE erreichen die Dialoge zum Laden und
Speichern auch Netzwerkfreigaben und gekoppelte Geräte: über KIO FUSE (`kio-fuse`) und, wo das
nicht greift, über `kioclient`. Sonst bieten sie lokale Dateien an.

Eine Datensicherung ist eine ZIP-Datei mit der Datenbank und allen Fotos, Anhängen und
Protokollen, die sie nennt. Sie entsteht über „Daten sichern …“ im Menü „Daten“ oder, für Skripte
und Zeitpläne, ohne Fenster:

    .venv/bin/python -m okeydocu --backup /pfad/zum/ordner

Der Pfad der ZIP-Datei erscheint auf der Standardausgabe. Der Rückgabewert ist 0 bei
vollständiger Sicherung, 1, wenn keine geschrieben wurde, und 3, wenn in der Datenbank genannte
Dateien fehlten. Das Programm darf währenddessen laufen. Gepackt und geprüft wird die
ZIP-Datei zuerst auf dem Datenträger der Daten, dort braucht sie Platz; danach wird sie in einem
Durchgang ans Ziel kopiert. Bei einer Freigabe hinter einer langsamen Leitung zeigt der Dialog die
Restzeit und lässt sich abbrechen.

    .venv/bin/python -m okeydocu --restore /pfad/zu/okeydocu-backup-20260504-093005.zip

spielt eine Sicherung zurück. Das Programm darf dabei nicht laufen, sonst wird das Zurückspielen
abgelehnt. Gelöscht wird nichts: Die vorhandenen Daten wandern in einen Ordner
`before-restore-…` im Datenordner, dessen Pfad ausgegeben wird. „Daten wiederherstellen …“ im
Menü „Daten“ erledigt dasselbe aus dem laufenden Programm, das danach mit den zurückgespielten
Daten neu startet.

Zum Ausprobieren ohne Messgerät und ohne eigene Daten:

    .venv/bin/python -m okeydocu --testproject prime

OkeyDocu startet dann mit einem erfundenen Beispielprojekt in einem separaten Ordner und einem
simulierten PROFITEST PRIME, einschließlich Frontplatte, Drehschalter, Anleitungen,
Einstellungslisten und Zufallsmesswerten. Der gezeichnete Drehschalter lässt sich per Klick
verstellen, die letzte Station einer Anleitung löst eine Messung aus.
`--testproject pce` zeigt dieselbe Maschine mit Arbeitsplatz, Messumgebung und einer laufenden
Kampagne zur Geräuschemission, gemessen mit abgelesenem Schallpegelmesser und Kalibrator. Ein
Projekt bleibt über Programmstarts hinweg erhalten; `--fresh` setzt es zurück.

### Als Flatpak

Ein Flatpak läuft auf jeder Distribution mit Flatpak, gleich welches Python und welches Qt sie
mitbringt: Die KDE-Laufzeit liefert Qt samt Plasma-Stil, das Paket alles Übrige.

Jede veröffentlichte Version bringt das Paket mit, benannt nach Version und Architektur wie
`OkeyDocu-0.9.2-x86_64.flatpak`; das aktuelle hängt an der [aktuellen Version](https://github.com/schnebeck/OkeyDocu/releases/latest).
Nach dem Herunterladen wird es so installiert und gestartet:

    flatpak install --user OkeyDocu-*.flatpak
    flatpak run io.github.schnebeck.OkeyDocu --testproject prime

Die KDE-Laufzeit holt Flatpak von Flathub. Der Starter bietet beide Beispielprojekte in seinem
Menü an. Wer das Paket lieber selbst aus dem Quelltext baut:

    tools/flatpak-build.sh --install

Das Skript braucht `flatpak-builder`, holt Laufzeit und SDK von Flathub und legt das Paket
unter demselben Namen in `dist` ab.

Die Sandbox dieses Pakets erreicht nur die Anzeige und den Schlüsselbund: kein Messgerät über
USB oder Bluetooth und keinen Zertifikatsspeicher zum Signieren eines Protokolls. Es ist das
Paket zum Ausprobieren mit simulierten Messgeräten; zum Messen dient die Installation oben. Die
Daten liegen in `~/.var/app/io.github.schnebeck.OkeyDocu/data/OkeyDocu`.

Dateien kommen und gehen über den Dateidialog des Desktops, den ein Portal in die Sandbox
reicht; unter KDE mit KIO FUSE erreicht dieser Dialog auch Netzwerkfreigaben und gekoppelte
Geräte. Eine Datensicherung per Kommandozeile braucht einen Ordner, der der Sandbox mitgegeben
wird: Ihr eigener Home-Ordner und `/tmp` enden mit ihr, eine Sicherung dorthin wird abgelehnt.

    flatpak run --filesystem=/pfad/zum/ordner io.github.schnebeck.OkeyDocu \
        --backup /pfad/zum/ordner

## Tests

    .venv/bin/python -m pytest

## Dokumentation

Der Programmaufbau ist in [docs/architecture.md](docs/architecture.md) beschrieben, die
Geräteanbindung in [docs/hardware-abstraction.md](docs/hardware-abstraction.md) und die
Gestaltungsregeln der Oberfläche in [docs/gui-design.md](docs/gui-design.md), die Regeln für
den Code in [docs/coding-rules.md](docs/coding-rules.md). Was das Display des PROFITEST PRIME in
jeder Stellung des Drehschalters zeigt, steht in
[docs/profitest-prime-display.md](docs/profitest-prime-display.md). Diese Dokumente liegen auf
Englisch vor.

Die Abbildungen dieser Seite erzeugt `tools/readme-images.sh` aus erfundenen Daten, auf
Englisch in `docs/images` und auf Deutsch in `docs/images/de`.

## Lizenz

OkeyDocu wird von Thorsten Schnebeck entwickelt, der sämtliche Rechte daran hält. Programmiert
wird mit Claude von Anthropic, das unter seiner Leitung als Coding-Agent eingesetzt wird.

GPL-3.0-or-later, siehe [LICENSES](LICENSES/GPL-3.0-or-later.txt). Das Programm wird ohne
jede Gewährleistung bereitgestellt, wie es die Abschnitte 15 und 16 der Lizenz festhalten. Die
Abbildungen zeigen erfundene Daten.

Die Namen der Geräte, Hersteller und Programme, die hier und im Programm genannt werden, sind
Namen und Marken ihrer Inhaber. OkeyDocu steht mit keinem von ihnen in Verbindung und wird von
keinem von ihnen empfohlen.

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

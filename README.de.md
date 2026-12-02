[English](README.md) · **Deutsch**

![OkeyDocu – Prüfen und Dokumentieren vor Ort](docs/images/de/banner.png)

# OkeyDocu

OkeyDocu ist für alle, die elektrische Anlagen und Maschinen prüfen: Elektrofachkräfte, Prüfer
und Servicetechniker, die ihren Arbeitstag zwischen Schaltschränken, Motoren und RCDs
verbringen. Sie haben das Messgerät in der Hand, OkeyDocu läuft auf dem Laptop daneben. Jeder
Messwert, den das Gerät schickt, landet sofort beim richtigen Teil der Anlage. Fotos ordnen sich
anhand ihrer Aufnahmezeit der passenden Messung zu. Und das Prüfprotokoll entsteht während der
Arbeit, nicht erst abends am Schreibtisch.

Dabei geht OkeyDocu von der Praxis aus. Niemand muss vor der ersten Messung die Anlage
abtippen: Elemente legt man unterwegs an, dort, wo man sie vorfindet. Jede Messung wird Schritt
für Schritt auf einer Zeichnung des Messgeräts erklärt, vom Drehschalter bis zu den
Prüfspitzen an den Klemmen, mit der zugrunde liegenden Norm und dem Zweck der Messung. Bei der
nächsten Messung derselben Art überspringt die Anleitung, was schon passt. Aus einer
abgeschlossenen Prüfung wird eine Vorlage für die nächste, und diese Vorlage wird mit jeder
Kampagne besser, bis Reihenfolge, Hinweise und Bemerkungen stimmen.

OkeyDocu ist freie Software unter der GPL. Es läuft unter Linux, speichert alle Daten
ausschließlich auf dem eigenen Rechner und verbindet sich per USB oder Bluetooth mit dem
Messgerät. Entwickelt und erprobt wird es bei echten Prüfungen mit dem PROFITEST PRIME von
[GOSSEN METRAWATT](https://www.gossenmetrawatt.com). Dabei kommt der Push/Print-Modus zum
Einsatz: Man misst wie gewohnt am Gerät, doch statt das Ergebnis im Gerätespeicher abzulegen,
schickt das Gerät es direkt an OkeyDocu. Die Anbindung der Messgeräte läuft über Treiber,
weitere Geräte lassen sich also ergänzen.

![Die Übersicht: offene und abgeschlossene Kampagnen, Stammdaten, Prüfpläne und Vorlagen](docs/images/de/overview.png)

## Funktionen

**Messkampagnen.** Jede Prüfung ist eine Kampagne an einer Anlage eines Kunden, mit
Vorgangsnummer, Ansprechpartner und Prüfer. Die Arbeitsansicht ist in drei Bereiche gegliedert:
- Oben steht der **Kopf** mit Kunde, Anlage, Prüfer und Prüfplan. Daneben die Befehle für die
  Kampagne (Messung unterbrechen, Fotos, Protokoll-Vorschau, Kampagne beenden) und was vor dem
  Abschluss noch fehlt.
- Darunter steht eine Zeile, die sagt, was **jetzt am Messgerät** zu tun ist, und von der aus
  man eine geführte Messung startet.
- Im **Datenbereich** stehen die Messwerte in einer Tabelle neben dem Aufbau der Anlage, ähnlich
  wie Dateien neben Ordnern. Zieht man Messwerte auf ein anderes Element, werden sie umgebucht.
  Der Baum zeigt, wie viel diesmal im Vergleich zum letzten Mal gemessen wurde.

![Eine Kampagne nach Vorlage mit Prüfplan: Aufbau, Messwerte, offene Punkte und das gewählte Element](docs/images/de/campaign.png)

**Messwerte live per Push/Print.** Im Push/Print-Modus speichert der PROFITEST PRIME nichts
selbst. Der Softkey, der sonst speichert, schickt das Ergebnis über die Schnittstelle an
OkeyDocu. Das Ergebnis existiert also nur dort; OkeyDocu sichert es deshalb als Erstes und bucht
es auf das gewählte Element. Gemessen wird weiterhin am Gerät. Beim Start einer Kampagne wird
die Uhr des Geräts gestellt. Meldet sich das Gerät nicht, fragt OkeyDocu nach, und die
Statusleiste zeigt den Verbindungszustand. Hat man ohne Verbindung im Gerät gespeichert, liest
OkeyDocu diese Werte später aus. Messwerte lassen sich auch von Hand eingeben. Zum Ausprobieren
ohne Messgerät gibt es einen Simulator, der Zufallswerte liefert.

**Geräteeinstellung gegen den RCD geprüft.** Eine RCD-Messung bringt die Einstellungen mit, auf
denen das Gerät stand: Bemessungsdifferenzstrom, Typ und Bemessungsstrom. OkeyDocu vergleicht
sie mit den Angaben auf dem Typenschild des RCD. Das ist der RCD am gemessenen Element, der
nächste darüber, oder der vorgeschaltete RCD, den die Maschine angibt. Passt etwas nicht,
erscheint sofort eine Warnung, solange man noch vor dem RCD steht und nachmessen kann. Der
Messwert bleibt gespeichert und markiert, bis Geräteeinstellung, RCD-Angaben oder Buchung
korrigiert sind. Gibt der RCD einen Wert nicht an, wird das genannt, aber nicht bewertet.

![Ein RCD wurde mit 300 mA und Typ AC geprüft, laut Typenschild hat er 30 mA und Typ A](docs/images/de/settings-check.png)

**Mehrere Messgeräte und die Umgebungsbedingungen.** Weitere Messgeräte lassen sich direkt im
Kopf der Kampagne einbuchen, und wieder ausbuchen, solange sie noch nichts gemessen haben. Mit
welchem Gerät gemessen wird, wählt man in einem Suchfeld: nach Bild, Name oder einer Messung,
die das Gerät beherrscht. Jeder Messwert weiß, von welchem Gerät er stammt, und das Protokoll
führt alle verwendeten Geräte auf.

![Im Kopf der Kampagne stehen der PROFITEST PRIME und ein Klimasensor; der Sensor ist gewählt, seine Messung wird angeboten](docs/images/de/instruments-head.png)

Dazu gehören zum Beispiel ein kleiner Bluetooth-Klimasensor (etwa der LYWSD03MMC mit der freien
pvvx-Firmware) und das Tempest WEATHERmeter, das auch Luftdruck und Wind misst. Sensoren findet
man nach Modell oder als ganze Gruppe, eingegrenzt über einen Filter; angemeldete tragen einen
grünen Punkt. Damit man unter mehreren Sensoren den richtigen erwischt, lässt man ihn eine Zahl
anzeigen, die auch im Fenster steht. Danach meldet man ihn einmal unter einem eigenen Namen an.

![Sensoren anmelden: zwei in Reichweite, einer schon angemeldet, der andere gewählt und benannt](docs/images/de/sensor-enrol.png)

Bei der geführten Messung legt man den Sensor am Betriebsmittel ab. OkeyDocu wartet, bis sich
die Temperatur eine Minute lang um weniger als 0,1 °C ändert, und übernimmt erst dann den Wert.
Temperatur und Luftfeuchte werden ohne Bewertung gespeichert und im Protokollkopf als
Prüfbedingungen angegeben; der Sensor ist dort als nicht kalibriert gekennzeichnet.

![Der Sensor kommt aus einer warmen Jackentasche und gleicht sich noch an](docs/images/de/sensor-settle.png)

**Messgeräte ohne Schnittstelle.** Ein Gerät, das man nur ablesen kann, etwa das
Isolationsmessgerät Brymen BM877, wird einmal mit Seriennummer und Kalibrierdaten angemeldet.
Es kann eine eigene Kampagne führen oder neben einem anderen Gerät eingebucht werden, zum
Beispiel wenn der PROFITEST PRIME gerade zur Kalibrierung ist. Die Anleitungen zeigen
Drehschalter, Messleitungen und Tasten auf einer Zeichnung des Geräts. Am Ende tippt man ab,
was das Display zeigt. OkeyDocu prüft, ob das Gerät diesen Wert überhaupt anzeigen kann,
bewertet ihn gegen einen vorgeschlagenen Grenzwert und speichert ihn als Messwert dieses
Geräts. Spannung und Isolation werden dabei Leiterpaar für Leiterpaar abgelesen.

![Das BM877 neben der Prüfstelle; das Display zeigt den abgelesenen Isolationswiderstand](docs/images/de/bm877.png)

**Geführte Messung.** Jede Messung führt in Stationen durch den Ablauf, und jedes Messgerät hat
seinen eigenen. Beim PROFITEST PRIME sind es sechs: Anlage, Drehschalter, Messleitungen,
Versorgung, Modus und Grenzwerte, Messen.
- **Anlage:** Hier steht der Anlagenbaum. Während des Messens kann man Elemente anlegen,
  verschieben und löschen.
- **Drehschalter:** Der gezeichnete Knopf steht so, wie das Gerät es meldet. Die richtige
  Stellung blinkt, bis der Schalter passt.
- **Messleitungen:** Die Leitungen werden nacheinander von den Buchsen zur Prüfstelle gelegt,
  zum Beispiel an einen RCD, einen Hauptschalter, einen CEE- oder Schukostecker, ein
  Überwachungsgerät, ein berührbares Teil oder die Adern der Zuleitung.
- **Versorgung:** Hier steht, ob unter Spannung oder spannungsfrei gemessen wird.
- **Modus und Grenzwerte:** Zu sehen ist nur der Tastenblock des Geräts, mit den Softkeys, die
  eingestellt werden müssen. Dazu die Normen mit Abschnitt und der Zweck der Messung. Die Softkeys
  der Zeichnung lassen sich drücken und bedienen die Einstellungen wie am Gerät; der Wert, den das
  Element vorgibt, ist markiert.
- **Messen:** Die Station wartet auf das Ergebnis, zeigt es im gezeichneten Display und sagt, wo
  weiter gemessen wird.

Geführt werden:
- Spannung
- Schutzleiter mit 200 mA und 25 A
- Isolation mit fester und ansteigender Spannung
- die drei RCD-Prüfungen
- Schleifenimpedanz auf vier Arten: mit vollem Prüfstrom und drei Verfahren für Stromkreise
  hinter einem RCD
- Restspannung
- das Ansprechen von Isolations- und Differenzstromüberwachungen
- Ableitstrom an berührbaren Teilen
- Strom mit der Zange
- Spannungsfall

In der Auswahlliste steht bei jeder Messung die Beschriftung ihrer Drehschalterstellung.

Die Anleitung richtet sich nach den Angaben des Elements. Eine Maschine, ein Gerät oder ein
Betriebsmittel gibt an, wie es angeschlossen ist: fest, mit CEE-Stecker oder mit Schukostecker.
Schutzleiter und Isolation werden dann an den Einspeiseklemmen oder am gezogenen Stecker
gemessen, jeweils mit eigenem Bild der Messleitungen. Hat das Element einen RCD vom Typ B, warnt
die Anleitung zur Schleifenimpedanz vor ungeeigneten Verfahren und nennt das passende. Liegt der
RCD in der Gebäudeinstallation und nicht in der Maschine, fragt die Anleitung danach, wo er
sitzt, und gemessen wird am Hauptschalter der Maschine.

**Messung wiederholen.** Hat eine Kampagne schon einen Messwert einer Art, überspringt die
nächste Messung dieser Art zwei Stationen: den Drehschalter, wenn er schon richtig steht, und die
Messleitungen, wenn die Prüfspitzen schon an der richtigen Stelle sind. Versorgung, Modus und
Grenzwerte sowie das Messen selbst kommen jedes Mal, denn ob unter Spannung gemessen wird und
welche Grenzwerte gelten, kann sich bei jedem Element ändern.

![Station 2: Der Knopf dreht auf IΔN, das Gerät steht noch auf IF](docs/images/de/guide-dial.png)

![Station 3: Messleitungen von den Buchsen zu den Klemmen des RCD](docs/images/de/guide-leads.png)

**Außenleiter.** Jedes Element gibt an, wie viele Außenleiter ankommen und ob ein N dabei ist;
im Baum gilt das nach unten weiter. Die AUTO-Messungen des Geräts messen jedes Leiterpaar. Werte
gegen einen Leiter, den es an dieser Stelle gar nicht gibt, bleiben gespeichert, gelten aber als
entfallen und fließen weder in die Bewertung noch ins Protokoll ein. Die geführte
Spannungsmessung richtet sich danach: Bei drei Außenleitern misst sie zuerst das Drehfeld und
die 400 V zwischen L1, L2 und L3, dann die Einzelspannungen; bei einem Außenleiter nur diese.
Passt eine Spannung nicht zum erwarteten Wert, weist OkeyDocu darauf hin.

**Fotos, zugeordnet über die Aufnahmezeit.** Fotos von Handy oder Kamera lassen sich in einem
Rutsch zu einer Kampagne hinzufügen. Jedes findet seine Messung über die Aufnahmezeit aus den
EXIF-Daten oder dem Dateinamen. Eine Zeitleiste zeigt Messungen und Fotos als Spuren, ähnlich
wie im Videoschnitt, mit einer Linie von jedem Foto zu seiner Messung.
- Geht die Uhr der Kamera falsch, zieht man ein Foto zur Seite, und alle anderen wandern mit,
  bis sie auf ihren Messungen liegen.
- Zieht man ein Foto nach oben auf eine Messung, wird nur dieses eine zugeordnet.
- Eine Lücke verschiebt alles nach einer Pause.
- Fotos ohne passende Messung warten auf einem Stapel. Man kann sie später auf eine Zeile der
  Tabelle ziehen oder auf ein Element, dem sie dann als Bild zugeordnet sind.

![Die Kamerauhr ging 2½ Minuten vor: einmal ziehen, und alle Fotos sitzen auf ihren Messungen](docs/images/de/photo-timeline.gif)

In der Fotoansicht zieht man ein Rechteck über eine Stelle im Foto; daraus wird eine nummerierte
Markierung mit eigenem Text. Jedes Foto lässt sich als Dokumentation, Hinweis oder Mangel
einstufen, drehen und zuschneiden. Die Originaldatei bleibt dabei als Beleg unverändert. Im
Protokoll erscheinen die Markierungen im Foto und die Texte darunter, Mängel in Rot.

![Foto eines RCD mit zwei nummerierten Markierungen, als Mangel eingestuft](docs/images/de/photo-marks.png)

**Prüfpläne, Wiederholungsprüfungen und Vorlagen.** Ein Prüfplan führt wie ein Assistent durch
Fragen und Messungen. Als Entwürfe liegen bei: eine Besichtigung nach DIN VDE 0100-600 sowie für
Maschinen nach EN 60204-1 die Besichtigung, die Funktionsprüfungen und die elektrische Prüfung.
Jede Frage nennt den Normabschnitt, auf dem sie beruht. In einem eigenen Editor lassen sich die
Pläne kopieren, ändern und umbenennen.
- Eine Kampagne kann jederzeit beliebig viele Pläne bekommen, die in beliebiger Reihenfolge
  abgearbeitet werden. Vor dem Abschluss muss jeder Plan erledigt sein; ein mit Begründung
  übersprungener Messschritt zählt als erledigt.
- Eine Wiederholungsprüfung macht aus der letzten abgeschlossenen Kampagne eine Liste offener
  Punkte.
- Eine Kampagnenvorlage übernimmt Aufbau und Prüfpunkte einer Prüfung. Man nutzt sie an derselben
  Anlage oder kopiert sie auf eine baugleiche. Als offene Vorlage wird sie unterwegs angepasst und
  schlägt beim Abschluss vor, was die Kampagne anders gemacht hat. Für Seriengeräte sind Punkte und
  Messungen festgelegt, nur die Reihenfolge ist frei, und jede Abweichung braucht eine Begründung.

**Protokolle.** Protokolle entstehen aus Vorlagen, die man in einem grafischen Editor mit
Live-Vorschau, Briefkopf und Logo gestaltet, auf Deutsch oder Englisch, für jedes Protokoll
einzeln wählbar. Ein Vorlagenblock kann je Element keine, eine oder mehrere Messungen zeigen.
Drei Vorlagen liegen bei: eine nach Elementen sortiert, eine kompakte und eine, die zuerst die
Prüfpläne aufführt und dann jede Messgröße in der Reihenfolge der Messung zusammenfasst. Eine
davon ist Standard für neue Kampagnen. Jede Kampagne hat ihre Vorlage, und die Vorschau zeigt das
fertige Protokoll. Im Protokoll stehen der Messtag und, bei der Unterschrift, das Datum des
Abschlusses.

Mit dem Abschluss wird die Kampagne versiegelt. Archivierte PDFs tragen eine Prüfsumme und
behalten die Vorlage, mit der sie erstellt wurden. Protokolle lassen sich als PAdES signieren,
mit einem X.509-Zertifikat aus einer PKCS#12-Datei oder direkt aus einer NSS-Datenbank, etwa der
von Firefox oder Thunderbird; das Passwort fragt pinentry ab.

![Die erste Seite eines Protokolls](docs/images/de/report.png)

**Nachweise, auf die man sich verlassen kann.** Messwerte, Einheiten und Zeitstempel lassen
sich nach dem Speichern nicht mehr ändern. Inhaltliche Änderungen an einer Messung werden
protokolliert und im Protokoll gekennzeichnet. Abgeschlossene Kampagnen sind in einer Kette
versiegelt; wird ein Datensatz gelöscht oder verändert, fällt das auf. Aus den Prüfintervallen
je Elementart ergeben sich Fälligkeiten und Folgeaufträge in der Übersicht. Alle Messwerte aller
Kampagnen lassen sich durchsuchen und nach Kunde, Anlage, Kampagne, Messgröße, Bewertung,
Zeitraum und Wertebereich filtern.

**Datenübernahme.** Ein Prüftag aus einer IZYTRONIQ-Datenbankkopie lässt sich als Kampagne
übernehmen, mit Aufbau, Messungen und Prüfungen.

**Deutsch und Englisch, ausgelegt auf Full HD.** Die Oberfläche gibt es auf Deutsch und
Englisch, Datum und Zahlen jeweils in der passenden Schreibweise. Alles, was das Programm
mitbringt, wechselt die Sprache mit: Elementarten, ihre Merkmale, Messgrößen und Bewertungen.
Selbst eingegebene Namen bleiben, wie sie sind. Die Sprache des Protokolls wählt man unabhängig
von der Oberfläche: Eine auf Deutsch durchgeführte Prüfung kann als englisches Protokoll zum
Kunden gehen. Die Oberfläche ist für Full-HD-Bildschirme (1920 × 1080) ausgelegt, wie sie
typische Laptops im Außeneinsatz haben.

![Dieselbe Kampagne auf Englisch und auf Deutsch, jeweils mit Namen in der eigenen Sprache](docs/images/de/languages.png)

## Normen

Grenzwerte, Prüfpläne, Prüffragen und Hinweise in OkeyDocu stützen sich auf die unten
genannten Normen. OkeyDocu nennt sie dort, wo sie gelten, in der Grundlage jeder Messung und bei
den Fragen eines Prüfplans, und gibt ihren Inhalt in eigenen Worten wieder; Normtexte werden
nicht mitgeliefert. Die Angaben sind eine Hilfe und ersetzen die Norm nicht. Welche Regeln für
eine Prüfung gelten und welche Ausgabe aktuell ist, entscheidet der Prüfer.

- **Prüfung von Anlagen:** DIN VDE 0100-600:2017 (IEC 60364-6), dazu DIN VDE 0100-410 für die
  Abschaltung im Fehlerfall und DIN VDE 0100-520 mit DIN 18015-1 für den Spannungsfall.
- **Elektrische Ausrüstung von Maschinen:** EN 60204-1:2018 (VDE 0113-1), Kapitel 18 in der
  Fassung von A1:2025: Schutzleitersystem, Isolation, Spannung, Restspannung, Schleifenimpedanz
  und Funktionsprüfungen, die Kurzschlussfestigkeit der Maschine und die Unterlagen nach Anhang I.
  Für diese Unterlagen nennt der Prüfplan einer Maschine IEC 82079-1, IEC 61082-1, IEC 81346-1
  und -2, IEC 62023, IEC 62027, IEC 61666, IEC 62491 und die Sicherheitszeichen nach ISO 7010,
  für den Schaltschrank EN 61439-1.
- **Elektrische Geräte nach Instandsetzung und bei Wiederholungsprüfungen:** DIN EN 50678
  (VDE 0701) und DIN EN 50699 (VDE 0702) für Schutzleiterwiderstand und Berührungsstrom, diesen
  gemessen nach IEC 60990.
- **Messverfahren und Messgeräte:** die Reihe IEC 61557, Teil 2 (Isolation), 3
  (Schleifenimpedanz), 4 (Durchgang), 6 (RCD), 7 (Drehfeld), 8 (Isolationsüberwachung),
  11 (Differenzstromüberwachung) und 13 (Strommesszangen), dazu VDE 0413 für die Bedingungen,
  unter denen solche Geräte die angegebene Genauigkeit einhalten.
- **Schutzeinrichtungen:** EN 60898-1 und IEC 60947-2 für die Auslösekennlinien von
  Leitungsschutzschaltern, IEC 62020-1 für Differenzstromüberwachungen.

## Stand

OkeyDocu wird aktiv entwickelt und ist noch nicht offiziell veröffentlicht. Die mitgelieferten
Prüfpläne und Grenzwerte sind Entwürfe, die noch fachlich geprüft werden. Was für eine Prüfung
gilt, entscheidet der Prüfer.

## Installation und Start

OkeyDocu braucht Python 3.12 und PySide6 aus der Distribution (Paket `python3-pyside6`), damit
der Plasma-Stil greift.

    tools/setup-venv.sh
    .venv/bin/python -m okeydocu

`tools/install-desktop-entry.sh` trägt das Programm mit Symbol ins Startmenü ein; mit `--remove`
wird beides wieder entfernt. Die Daten liegen in `~/.local/share/OkeyDocu`, ein anderer Ordner
lässt sich über `OKEYDOCU_DATA` einstellen.

Zum Ausprobieren ohne Messgerät und ohne eigene Daten:

    .venv/bin/python -m okeydocu --testproject prime

Damit startet OkeyDocu mit einem erfundenen Beispielprojekt in einem eigenen Ordner und einem
simulierten PROFITEST PRIME, samt Frontplatte, Drehschalter, Anleitungen, Einstellungslisten und
Zufallswerten. Ein Klick auf den gezeichneten Drehschalter dreht ihn, und die letzte Station
einer Anleitung hat einen Knopf zum Messen. Das Projekt bleibt zwischen zwei Starts erhalten;
mit `--fresh` beginnt es von vorn.

## Tests

    .venv/bin/python -m pytest

## Dokumentation

Wie das Programm aufgebaut ist, beschreibt [docs/architecture.md](docs/architecture.md), die
Anbindung der Messgeräte [docs/hardware-abstraction.md](docs/hardware-abstraction.md) und die
Gestaltungsregeln der Oberfläche [docs/gui-design.md](docs/gui-design.md). Diese Dokumente sind
auf Englisch.

Die Bilder auf dieser Seite erzeugt `tools/readme-images.sh` aus erfundenen Daten, auf Englisch
nach `docs/images` und auf Deutsch nach `docs/images/de`.

## Lizenz

OkeyDocu wird von Thorsten Schnebeck geschrieben, der alle Rechte daran hält. Programmiert wird
mit Claude von Anthropic, das unter seiner Leitung als Coding-Agent arbeitet.

GPL-3.0-or-later, siehe [LICENSES](LICENSES/GPL-3.0-or-later.txt). Die Bildschirmfotos zeigen
erfundene Daten. PROFITEST PRIME, IZYTRONIQ und GOSSEN METRAWATT sind Marken ihres Inhabers.
OkeyDocu steht in keiner Verbindung zu ihm.

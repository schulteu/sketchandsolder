# SketchAndSolder

**[Deutsch](#deutsch) · [English](#english)**

---

## Deutsch

SketchAndSolder - Prototypen auf Loch-, Streifenraster- und Pad-Platinen planen: Bauteile anordnen, verdrahten, berechnen

SketchAndSolder ist ein Editor für alle, die ihre Schaltungen auf Lochraster- oder Streifenrasterplatinen aufbauen. Du legst die Bauteile auf dem Bildschirm auf die Platine, ziehst Drähte und Lötbahnen und siehst Bestückungsseite und Lötseite, bevor der Lötkolben warm wird. Dazu kommen Rechner für Spulen, Filter und Spannungsregler, die besonders Funkamateuren und Hobbyelektronikern Arbeit abnehmen.

![SketchAndSolder mit einem kleinen 5-V-Netzteil](docs/main_de.png)

### Was SketchAndSolder kann

- **Platinen:** Auswahl in einem Fenster mit Symbolen, Vorschau und Optionen, auf Wunsch gleich mit SMA- oder BNC-Buchse oder SMA-Stecker am linken und rechten Rand, für Pad-Platinen auch als flach aufgelötete SMA-Buchse für die Platinenkante; Lochraster und Streifenraster in Standardgrößen oder eigenen Maßen, mit Trennstellen für die Kupferstreifen, auf Wunsch mit vier 4-mm-Befestigungsbohrungen in kupferfreien Ecken; dazu Pad-Platinen mit quadratischen Kupferinseln für „Ugly Construction“ und SMD, Pad-Raster (2,54 bis 10,16 mm) und Trennspalt einstellbar, mit Warnung, wenn zwei Pins eines Bauteils auf demselben Pad liegen. Für HF-Aufbauten gibt es sie auch mit durchgehender Massefläche um jede Kupferinsel und auf Wunsch vier 4-mm-Bohrungen in den Ecken
- **Zwei Seiten:** Drähte oben, Lötbahnen unten, umschaltbar per Knopf in der Werkzeugleiste; die Lötseite wird spiegelverkehrt angezeigt, so wie du sie beim Löten siehst
- **Beinchen ziehen:** die Anschlussdrähte bedrahteter Bauteile lassen sich auf allen Platinen einzeln mit der Maus auf ein anderes Loch oder Pad ziehen, zum Beispiel die Beinchen eines Transistors auf verschiedene Kupferstreifen; der Körper bleibt liegen
- **Verdrahtung ändern:** Drähte und Lötbahnen in der Mitte anfassen und auf ein anderes Loch ziehen, die Enden bleiben liegen; in der Lötseitenansicht sind Lötbahnen auch unter Bauteilen greifbar
- **HF-Abschirmung und Masseflächen:** Gehäuse aus Blechwänden (Kupfer oder Weißblech, von oben gesehen, ohne Deckel) wie einen Draht einzeichnen, dazu schraffierte Blechflächen als Masse auf der Bestückungs- oder Lötseite; angelötete Löcher werden einzeln gekennzeichnet und zählen bei Netzen und Kurzschlussprüfung mit; liegt eine Fläche auf benutztem Kupfer, das nicht mit ihr verlötet ist, warnt das Programm
- **Bauteilbibliothek:** gut 500 Einträge, von Widerständen, Kondensatoren und Halbleitern über Röhrenfassungen, Trafos, Kühlkörper, Taster und Drehschalter bis zu Mikrocontroller-Boards, einem DDS-Board (AD9833) und einem OLED-Display (1,3 Zoll, I2C) mit Pinbelegung; Kondensatoren, Dioden und LEDs tragen ihr Schaltzeichen, Elkos mit Polung, Z-, Schottky- und Kapazitätsdioden mit eigenem Zeichen; gängige Dioden von 1N4148 bis BZX55 sind schon dabei, ebenso die NF-Verstärker LM386, TDA1519C, TDA2002, TDA2003 und TDA2030A, die Operationsverstärker µA741, NE5532, NE5534, TL071, TL072, TL074, TL081, TL082, TL084, LM358 und LM324, der HF-Mischer NE612 / SA612A, die Röhren ECC81, ECC82, ECC83, EL84, EL34 und PCL82 mit Kennwerten je System, 23 TTL-ICs von 7400 bis 74595 (Gatter, Inverter, 7474 und 74123 mit Innenschaltbild), IC-Fassungen von DIP-8 bis DIP-40 (schmal und breit, das IC wird einfach auf dieselben Löcher gesetzt und geht beim Verschieben, Drehen und Spiegeln der Fassung mit), Eisenpulver- und Ferrit-Ringkerne von Amidon (T-37 bis T-130, FT23 bis FT240), auch bifilar und trifilar gewickelt für Baluns und Übertrager, und die Tonnenspulen Würth WE-TI mit vergleichbaren Fastron-Typen (10 µH bis 68 mH), dazu Quarze HC-6/U, HC49/U, HC49/4H, HC-49/U3H (KX-3H) und KX-38 mit Schaltzeichen und eine Quarzfassung für HC-6/U, SMD-Widerstände (mit Zahlencode) und -Keramikkondensatoren 0805 und 1206, SMD-Induktivitäten, SMD-Ferritperlen und SMD-LEDs 0805/1206, SMD-Tantalkondensatoren A bis D, SMD-Transistoren, FETs und Dioden im SOT-23, SOD-123, MiniMELF und SMA (z. B. BC847, MMBFJ310, 2N7002, 1N4148W, BAT54, BZT52), die Drehgeber Alps EC12 mit und ohne Drucktaster, Klebeplatinen mit Lötfahnen für ICs von DIP-8 bis DIP-40, SOP-8 bis SOP-28, MSOP-10, SOT-89 und SOT-223, die an beliebiger Stelle aufgeklebt werden, und quadratische Pads für Röhrenfassungen (Miniatur 7-polig, Loktal, Noval, Oktal) mit Lötaugen im Raster; die Anschlussbelegung steht bei Halbleitern, Reglern und ICs direkt in den Eigenschaften, bei Dioden, Transistoren, FETs, Operationsverstärkern, NF-Verstärkern und Spannungsreglern auch die wichtigsten Kennwerte (min., typ., max.)
- **Suche:** Tippen im Suchfeld (Strg+F) zeigt nur noch die Treffer mit ihren Kategorien; mehrere Wörter, Baureihen (BC547 findet BC546/7/8) sowie deutsche und englische Begriffe funktionieren, die Kategorien sind alphabetisch sortiert und beim Start zugeklappt, ganz oben stehen die zehn zuletzt verwendeten Bauteile
- **Eigene Bauteile:** als JSON-Dateien im Ordner `library/`, ohne Programmieren
- **Kennwerte:** die wichtigsten Datenblattangaben direkt in den Eigenschaften, eigene PDFs lassen sich zuordnen
- **Beschriftung:** Bezeichner und Wert untereinander am Bauteil, der Typ wird beim Setzen gleich als Wert eingetragen; mit der Maus an eine freie Stelle ziehbar oder mit Strg+B automatisch so angeordnet, dass sich nichts überdeckt; der Wert lässt sich pro Bauteil ausblenden; dazu Anschlusspins mit Textfeld und freie Texte auf der Platine
- **Netze prüfen:** ein Klick auf ein Loch hebt alles hervor, was damit verbunden ist
- **Kurzschlüsse finden:** sind Anschlusspins mit verschiedenen Funktionen wie +12 V und GND über Drähte, Lötbahnen oder Kupferstreifen direkt verbunden, warnt das Programm sofort und zeigt den Weg auf der Platine
- **Pins auf demselben Streifen:** liegen zwei Pins eines Bauteils ohne Trennstelle auf demselben Kupferstreifen, zeigen rote Ringe und ein Knopf in der Statusleiste die Stelle; gewollte Verbindungen kennzeichnest du per Rechtsklick als „absichtlich verbunden“; unter einem IC setzt ein Rechtsklick alle Trennstellen zwischen den Pinreihen auf einmal, und beim Verschieben oder Drehen wandern sie mit, beim Löschen verschwinden sie
- **Offene Pins zählen:** ein Knopf in der Werkzeugleiste zählt die Pins, die noch mit nichts verbunden sind, markiert sie auf der Platine und listet sie auf, ein Klick auf eine Zeile springt zum Pin; absichtlich freie Pins lassen sich per Rechtsklick ausnehmen
- **Neu nummerieren:** ein Knopf schließt nach dem Löschen die Lücken in der Nummerierung (R1, R3, R7 wird R1, R2, R3) oder nummeriert nach der Lage auf der Platine, auf Wunsch nur für ausgewählte Bauteilarten oder ab einer eigenen Startnummer (z. B. R101), und zeigt vorher alle Änderungen; die Liste alt → neu lässt sich kopieren oder drucken
- **Ausgabe:** Druck im Maßstab 1:1 mit Bestückungsseite und Lötseite zentriert untereinander auf einem Blatt, auch tintensparend, sowie PDF, PNG und Stückliste als CSV; die Druckoptionen bleiben gespeichert und lassen sich mit einem Klick zurücksetzen, vor dem Druck kommt ein Hinweis, wenn ein Kurzschluss, offene Pins oder zwei Pins eines Bauteils auf demselben Kupferstreifen oder Pad da sind
- **Warnhinweis Hochspannung:** für Projekte mit lebensgefährlicher Spannung wie Röhrenschaltungen, je Projekt einschaltbar, erscheint über der Platine, im Ausdruck und im PNG
- **Fertigung:** für Pad-Platinen eine Ätzvorlage als PDF im Maßstab 1:1 (positiv oder negativ) und G-Code für Fräsen mit GRBL, für die Trennspalte und auf Wunsch für Bohrungen und Umriss mit Haltestegen, dazu Gerber-Dateien; für die IC-Klebeplatinen und die Röhrenpads Gerber-Dateien als ZIP für einen Leiterplattenhersteller, mehrere Größen auf einem Nutzen
- **Werkzeugkasten (F2):** alle achtzehn Rechner in einem Fenster, mit Symbol, Kurzbeschreibung und Suche
- **Rechner:** Ringkernspulen (Eisenpulver und Ferrit), Übertrager mit zwei Wicklungen (mit Leistungsprüfung, zum Beispiel für Antennen), bifilare und trifilare Baluns (mit Leistungsprüfung und oberer Grenzfrequenz) und Luftspulen, Schwingkreis, Drehko-Anpassung (nennt passende Drehkondensatoren aus der Bibliothek und legt sie mit Cp und Cs auf die Platine), Tiefpass und Hochpass, Diplexer, Bandfilter, Bandpässe für die Amateurfunkbänder nach Zverev mit Bodediagramm und Formeln, Impedanzverlauf eines vertikalen Antennendrahts über Länge, Frequenz, Speisepunkt, Winkel der Radials und Höhe über dem Boden mit Übergabe an das LC-Anpassglied, Mantelwellensperren (Strombalun) aus Koaxkabel auf Ferritkernen mit Sperrwirkung und Erwärmung, LC-Anpassglieder für Antennen und Quarzfilter (L, Pi, T) mit SWR-Kurve, Dämpfungsglieder in T- und Pi-Form aus E12- oder E24-Werten, bei Bedarf in Reihe oder parallel, auch für ungleiche Widerstände, Oszillatoren nach Colpitts, Clapp, Hartley und Pierce mit zwei Schaltbildern und Rechenweg der wirksamen Kapazität, wahlweise Abstimmbereich und gezogenem Quarz (VXO), Verstärkerstufen in Emitter-, Kollektor- und Basisschaltung mit Transistor oder JFET, auch als Pufferstufe hinter dem Oszillator, Beschaltung des Mischers NE612 / SA612A mit Bandfilter, Übertrager oder kapazitivem Teiler am Eingang und ZF-Übertrager oder Operationsverstärker (Direktmischer) am Ausgang, LM317 und Lastkondensatoren für Quarze; jeder Rechner mit Schaltbild druckt es als Schaltplan mit Bauteilliste und den Bezeichnern von der Platine
- **Sicherung:** ungespeicherte Änderungen werden alle paar Minuten gesichert und nach einem Absturz beim nächsten Start angeboten; beim Speichern bleibt die vorige Fassung als `<Name>.lrp.bak` erhalten
- **Fehlerprotokoll:** unerwartete Programmfehler erscheinen als Meldung mit den letzten Aktionen und stehen in `error_log.txt` im Benutzerordner (**Hilfe > Fehlerprotokoll**); es wird nichts versendet
- **Bibliotheken und Updates:** **Hilfe > Bibliotheken und Updates** zeigt Python, PySide6-Essentials und shiboken6 mit Version und prüft auf Knopfdruck und einmal pro Woche nach dem Start (nur, wenn du beim ersten Start zustimmst) auf neuere Versionen und gemeldete Sicherheitslücken (Abfrage bei pypi.org, unter Windows auch nuget.org)
- **Handbuch:** unter **Hilfe > Handbuch** oder mit F1, durchsuchbar und in der eingestellten Sprache, von den ersten Schritten bis zur Tabelle aller Tastenkürzel
- **Sprache:** Deutsch und Englisch, im Programm umschaltbar; Übersetzung und Handbuch liegen im Ordner `languages/`, veränderte Dateien erkennt das Programm am Hashcode und benutzt sie nicht

| Lötseite | Tiefpass-Rechner |
|---|---|
| ![Lötseite der Platine](docs/solder_side.png) | ![Tiefpass-Rechner mit Schaltskizze](docs/lowpass_de.png) |

**Werkzeugkasten**

![Werkzeugkasten mit allen Rechnern](docs/toolbox_de.png)

### Installation und Start

Lade das Projekt über **Code > Download ZIP** herunter und entpacke es vollständig. Im Zweig `main` liegt die geprüfte Fassung. Der Zweig `develop` ist der Arbeitsstand und kann Fehler enthalten.

- **Windows:** Doppelklick auf `SketchAndSolder.bat`. Beim ersten Start legt sie eine Verknüpfung mit dem Programmsymbol auf den Desktop. Löschst du die Verknüpfung, kommt sie nicht wieder; nach einem Umzug des Programmordners wird sie neu angelegt.
- **Linux:** im Terminal `sh SketchAndSolder.sh`. Auch hier entsteht beim ersten Start eine Desktop-Verknüpfung, sofern der Desktop Symbole anzeigt, und ein Eintrag im Anwendungsmenü. Startet die Verknüpfung nicht, im Rechtsklickmenü „Start erlauben“ wählen.

Beide Startdateien prüfen, ob Python 3.15 oder neuer (64 Bit) vorhanden ist, und installieren nach Rückfrage die fehlenden Module (PySide6 ab 6.12). Viele Linux-Distributionen liefern noch ein älteres Python, dann bitte Python 3.15 zusätzlich installieren. Fehlt Python, zeigen sie den Weg zum [Download](https://www.python.org/downloads/).

Von Hand geht es auch:

```
python -m pip install -r requirements.txt
python SketchAndSolder.py
```

### Beispielprojekte

Im Ordner [examples](examples) liegen fertige Projekte zum Ausprobieren. Öffne sie im Programm über **Datei > Beispiel öffnen**. Das Beispiel wird als Kopie geöffnet, das Original bleibt unverändert. Willst du das Original ändern, nimm **Datei > Öffnen …**. Die Projektdaten (Name, Ersteller, Beschreibung, Historie) stehen unter **Datei > Projektdaten …** und in der Datei `<Name>_projekt.json` daneben.

- `power_supply_5v.lrp`: Netzteil 12 V auf 5 V mit 7805, Verpolschutzdiode und Betriebs-LED
- `alternating_flasher.lrp`: Wechselblinker mit zwei LEDs und zwei BC547 an 5 V auf Lochraster, gut für den Einstieg, berechnet, nicht aufgebaut
- `active_crossover.lrp`: aktive Frequenzweiche für einen Dipol-Lautsprecher, ein Kanal mit fünf TL072, Trennfrequenz 200 Hz über steckbare Widerstände änderbar, Netzteil ±12 V mit 7812 und 7912 (Trafo außerhalb), Lochraster 160 × 100 mm, berechnet, nicht aufgebaut
- `smd_amplifier_bc847.lrp`: Verstärkerstufe mit SMD-Bauteilen auf der Pad-Platine, BC847B an 12 V, berechnet, nicht aufgebaut

### Fertigungsdaten

Im Ordner [gerber](gerber) liegen fertige Gerber- und Bohrdateien der Röhrenpads und IC-Klebeplatinen für den Leiterplattenhersteller, einzeln und als Nutzen. Lies vor dem Bestellen von Röhrenpads die [Hinweise zu den Lochkreisen](gerber/README.md).

### Datenblätter

SketchAndSolder liefert keine Datenblätter und keine Links dazu mit. Die wichtigsten Kennwerte stehen direkt in den Eigenschaften der Bauteile. Eigene PDFs lassen sich per Rechtsklick zuordnen.

### Sicherheit und Mitmachen

- **Sicherheitslücken** bitte wie in [SECURITY.md](SECURITY.md) beschrieben melden, nicht als öffentliches Issue.
- **Tests** laufen auf GitHub bei jedem Hochladen, dazu eine Prüfung der Bibliotheken auf bekannte Lücken.
- **Bestandteile** stehen in der SBOM [sbom.cdx.json](sbom.cdx.json) (CycloneDX), Änderungen im [Änderungsprotokoll](CHANGELOG.md).
- **Mitmachen:** Hinweise und Testaufruf stehen in [CONTRIBUTING.md](CONTRIBUTING.md).

### Autor und Lizenz

Uwe Schultes, DL9UWE. Vollständig durch „Vibecoding mit Claude“ erstellt.

Kontakt: info@sketchandsolder.de

SketchAndSolder ist Open Source unter der **GNU General Public License, Version 3** (GPL v3). Du darfst es nutzen, ändern und weitergeben, auch gegen Bezahlung. Wenn du es weitergibst, ob geändert oder nicht, musst du den Quellcode unter derselben Lizenz mitliefern oder anbieten, die Hinweise auf den Autor erhalten und deine Änderungen kennzeichnen. Verbindlich sind die Texte in [LICENSE](LICENSE) und [NOTICE](NOTICE).

Für Platinen, Schaltpläne und Fertigungsdaten, die du mit SketchAndSolder selbst entwirfst, gilt die GPL nicht. Sie gehören dir.

**Fremde Software:** SketchAndSolder benutzt Qt und PySide6 (The Qt Company) unter der Lizenz LGPL 3 sowie Python unter der PSF-Lizenz. Sie werden getrennt installiert und sind nicht Teil von SketchAndSolder.

**Marken:** Namen von Herstellern und Produkten können Marken ihrer jeweiligen Inhaber sein. Sie bezeichnen hier nur die Bauteile und Programme. SketchAndSolder ist ein unabhängiges Hobbyprojekt und steht in keiner Verbindung zu diesen Firmen.

SketchAndSolder ist eine Planungshilfe ohne Gewähr. Bitte prüfe Pinbelegungen und Rechenergebnisse vor dem Aufbau anhand der Datenblätter.

---

## English

SketchAndSolder - plan prototypes on perfboard, stripboard and pad boards: place components, wire them up, calculate

SketchAndSolder is an editor for everyone who builds circuits on perfboard or stripboard. You place the components on the board on screen, draw wires and solder traces, and see both the component side and the solder side before the soldering iron is even warm. It also includes calculators for coils, filters and voltage regulators, which are especially handy for radio amateurs and electronics hobbyists.

![SketchAndSolder showing a small 5 V power supply](docs/main_en.png)

### What SketchAndSolder can do

- **Boards:** chosen in a window with icons, preview and options, optionally with an SMA or BNC jack or an SMA plug at the left and right edge, for pad boards also as an edge-mount SMA jack soldered flat onto the copper; perfboard and stripboard in standard sizes or your own dimensions, with track cuts for the copper strips, optionally with four 4 mm mounting holes in copper-free corners; plus pad boards with square copper islands for “ugly construction” and SMD, adjustable pad pitch (2.54 to 10.16 mm) and isolation gap, with a warning if two pins of a component share a pad. For RF projects they also come with a continuous ground plane around every copper island and optionally four 4 mm holes in the corners
- **Two sides:** wires on top, solder traces below, switched with a toolbar button; the solder side is shown mirrored, just as you see it while soldering
- **Pull leads:** the leads of through-hole components can be dragged one by one to another hole or pad on every type of board, for example the legs of a transistor onto different copper strips; the body stays in place
- **Rerouting:** grab wires and solder traces in the middle and drag them to another hole, the ends stay in place; in the solder side view, traces can be grabbed underneath components too
- **RF shielding and ground sheets:** draw enclosures made of metal walls (copper or tinplate, seen from above, without a lid) like a wire, plus hatched metal sheets as ground on the component or solder side; soldered holes are marked individually and count for nets and the short circuit check; the program warns if a sheet lies on copper in use that is not soldered to it
- **Component library:** over 500 entries, from resistors, capacitors and semiconductors to tube sockets, transformers, heat sinks, push buttons, rotary switches, microcontroller boards, a DDS board (AD9833) and an OLED display (1.3 inch, I2C) with pinouts; capacitors, diodes and LEDs show their circuit symbol, electrolytics with polarity, Zener, Schottky and varicap diodes with their own symbol; common diodes from 1N4148 to BZX55 are included, as are the audio amplifiers LM386, TDA1519C, TDA2002, TDA2003 and TDA2030A, the operational amplifiers µA741, NE5532, NE5534, TL071, TL072, TL074, TL081, TL082, TL084, LM358 and LM324, the RF mixer NE612 / SA612A, the tubes ECC81, ECC82, ECC83, EL84, EL34 and PCL82 with key data for each section, 23 TTL ICs from 7400 to 74595 (gates, inverters, 7474 and 74123 with an internal circuit diagram), IC sockets from DIP-8 to DIP-40 (narrow and wide, simply place the IC on the same holes, it moves, rotates and mirrors along with the socket), Amidon iron powder and ferrite toroids (T-37 to T-130, FT23 to FT240), also with bifilar and trifilar windings for baluns and transformers, and the Würth WE-TI drum core inductors with comparable Fastron types (10 µH to 68 mH), plus HC-6/U, HC49/U, HC49/4H, HC-49/U3H (KX-3H) and KX-38 crystals with their circuit symbol and a socket for HC-6/U, SMD resistors (with number code) and ceramic capacitors 0805 and 1206, SMD inductors, SMD ferrite beads and SMD LEDs 0805/1206, SMD tantalum capacitors A to D, SMD transistors, FETs and diodes in SOT-23, SOD-123, MiniMELF and SMA (e.g. BC847, MMBFJ310, 2N7002, 1N4148W, BAT54, BZT52), the Alps EC12 rotary encoders with and without push switch, stick-on boards with solder lugs for ICs from DIP-8 to DIP-40, SOP-8 to SOP-28, MSOP-10, SOT-89 and SOT-223 that are glued on anywhere, and square pads for tube sockets (miniature 7-pin, loctal, noval, octal) with solder eyes on the grid; for semiconductors, regulators and ICs the pinout is shown right in the properties, for diodes, transistors, FETs, operational amplifiers, audio amplifiers and voltage regulators also the key data (min., typ., max.)
- **Search:** typing in the search field (Ctrl+F) reduces the list to the matches and their categories; several words, type series (BC547 finds BC546/7/8) and both German and English terms work, categories are sorted alphabetically and collapsed at startup, with the ten most recently used components at the top
- **Your own components:** as JSON files in the `library/` folder, no programming needed
- **Key data:** the most important datasheet figures directly in the properties, and you can assign your own PDFs
- **Labels:** reference and value on two lines next to each part, the type is filled in as value when placing; drag them to a free spot with the mouse or press Ctrl+B to arrange them so that nothing overlaps; the value can be hidden per part; plus connection pins with a text box and free text on the board
- **Check nets:** click a hole to highlight everything connected to it
- **Find short circuits:** if connection pins with different functions such as +12 V and GND are directly connected by wires, solder traces or copper strips, the program warns immediately and shows the path on the board
- **Pins on the same strip:** if two pins of a component are on the same copper strip without a track cut between them, red rings and a button in the status bar show the place; mark intended connections as “intentionally connected” by right-clicking; under an IC, a right-click places all track cuts between the pin rows at once, and they go along when you move or rotate the IC and disappear when you delete it
- **Count open pins:** a toolbar button counts the pins that are not connected to anything yet marks them on the board and lists them, clicking a line jumps to the pin; pins left open on purpose can be excluded with a right-click
- **Renumber:** a button closes the gaps in the numbering after deleting components (R1, R3, R7 becomes R1, R2, R3) or numbers by position on the board, optionally for selected component types only or from a start number of your choice (e.g. R101), and lists all changes first; the list old → new can be copied or printed
- **Output:** printing at 1:1 scale with component side and solder side centred on one sheet, with an ink-saving option, plus PDF, PNG and a bill of materials as CSV; print options are remembered and can be reset with one click, before printing you are warned about short circuits, open pins or two pins of a component on the same copper strip or pad
- **High voltage warning:** for projects with lethal voltage such as tube circuits, switched on per project, shown above the board, on printouts and in the PNG
- **Manufacturing:** for pad boards, etching artwork as a 1:1 PDF (positive or negative) and G-code for GRBL mills, covering the isolation gaps and optionally holes and the outline with holding tabs, plus Gerber files; for the stick-on IC boards and the tube pads, Gerber files as a ZIP for a circuit board manufacturer, several sizes on one panel
- **Toolbox (F2):** all eighteen calculators in one window, with symbol, short description and search
- **Calculators:** toroid coils (iron powder and ferrite), transformers with two windings (with power check, for example for antennas), bifilar and trifilar baluns (with power check and upper frequency limit) and air coils, resonant circuits, variable capacitor matching (suggests matching parts from the library and places them with Cp and Cs on the board), low-pass and high-pass filters, diplexers, band-pass filters, band-pass filters for the amateur bands after Zverev with Bode plot and formulas, impedance of a vertical antenna wire over length, frequency, feed point, radial angle and height above ground, passed on to the LC matching network, common mode chokes (current baluns) made of coax cable on ferrite cores with choking impedance and heating, LC matching networks for antennas and crystal filters (L, pi, T) with SWR curve, T and pi attenuators made of E12 or E24 values, in series or parallel where needed, also for unequal resistances, Colpitts, Clapp, Hartley and Pierce oscillators with two circuit diagrams, the calculation steps of the effective capacitance, optional tuning range and pulled crystal (VXO), common emitter, collector and base amplifier stages with transistor or JFET, also as a buffer after the oscillator, circuitry for the NE612 / SA612A mixer with band filter, transformer or capacitive divider at the input and IF transformer or operational amplifier (direct conversion) at the output, LM317 and crystal load capacitors; every calculator with a circuit diagram prints it as a schematic with parts list and the designators from the board
- **Backup:** unsaved changes are backed up every few minutes and offered at the next start after a crash; saving keeps the previous version as `<name>.lrp.bak`
- **Error log:** unexpected program errors are shown in a message with your last actions and recorded in `error_log.txt` in the user folder (**Help > Error log**); nothing is sent
- **Libraries and updates:** **Help > Libraries and updates** lists Python, PySide6-Essentials and shiboken6 with their versions and checks for newer versions and reported vulnerabilities, at the click of a button and once a week after startup if you agree to this at the first start (asks pypi.org and, on Windows, nuget.org)
- **Manual:** under **Help > Manual** or with F1, searchable and in the selected language, from first steps to a table of all keyboard shortcuts
- **Language:** German and English, switchable in the program; translation and manual are in the `languages/` folder, the program detects modified files by their hash and does not use them

| Solder side | Low-pass calculator |
|---|---|
| ![Solder side of the board](docs/solder_side.png) | ![Low-pass calculator with circuit sketch](docs/lowpass_en.png) |

**Toolbox**

![Toolbox with all calculators](docs/toolbox_en.png)

### Installation and start

Download the project via **Code > Download ZIP** and extract it completely. The `main` branch holds the tested version. The `develop` branch is work in progress and may contain bugs.

- **Windows:** double-click `SketchAndSolder.bat`. On first start it puts a shortcut with the program icon on the desktop. If you delete the shortcut, it does not come back; after moving the program folder it is created again.
- **Linux:** run `sh SketchAndSolder.sh` in a terminal. This also creates a desktop shortcut on first start, provided your desktop shows icons, and an entry in the application menu. If the shortcut does not start, choose “Allow Launching” from its right-click menu.

Both start files check for Python 3.15 or newer (64-bit) and install missing modules after asking you (PySide6 6.12 or newer). Many Linux distributions still ship an older Python; in that case please install Python 3.15 alongside it. If Python is missing, they point you to the [download](https://www.python.org/downloads/).

You can also do it by hand:

```
python -m pip install -r requirements.txt
python SketchAndSolder.py
```

The program starts in German. To switch, use the menu **Sprache / Language**.

### Example projects

The [examples](examples) folder contains finished projects to try out. Open them in the program via **File > Open example**. The example opens as a copy, the original stays unchanged. To edit the original, use **File > Open …**. The project data (name, author, description, history) is shown under **File > Project data …** and stored next to the project in `<name>_projekt.json`.

- `power_supply_5v.lrp`: 12 V to 5 V power supply with a 7805, reverse polarity protection diode and power LED
- `alternating_flasher.lrp`: alternating flasher with two LEDs and two BC547 at 5 V on perfboard, good for getting started, calculated, not built
- `active_crossover.lrp`: active crossover for a dipole loudspeaker, one channel with five TL072, 200 Hz crossover frequency adjustable with plug-in resistors, ±12 V power supply with 7812 and 7912 (external transformer), perfboard 160 × 100 mm, calculated, not built
- `smd_amplifier_bc847.lrp`: amplifier stage with SMD parts on a pad board, BC847B at 12 V, calculated, not built

### Production data

The [gerber](gerber) folder contains ready-made Gerber and drill files of the tube pads and stick-on IC boards for the circuit board manufacturer, as single boards and as panels. Read the [notes on the hole circles](gerber/README.md) before ordering tube pads.

### Datasheets

SketchAndSolder does not come with datasheets or links to them. The key data are shown directly in the properties of the components. You can assign your own PDFs via right-click.

### Security and contributing

- **Vulnerabilities:** please report them as described in [SECURITY.md](SECURITY.md), not as a public issue.
- **Tests** run on GitHub for every push, together with a check of the libraries for known vulnerabilities.
- **Components** are listed in the SBOM [sbom.cdx.json](sbom.cdx.json) (CycloneDX), changes in the [changelog](CHANGELOG.md).
- **Contributing:** guidelines and test commands are in [CONTRIBUTING.md](CONTRIBUTING.md).

### Author and license

Uwe Schultes, DL9UWE. Created entirely by "vibe coding with Claude".

Contact: info@sketchandsolder.de

SketchAndSolder is open source under the **GNU General Public License, version 3** (GPL v3). You may use, change and share it, also for a fee. If you pass it on, changed or not, you must include or offer the source code under the same license, keep the author notices and mark your changes. The texts in [LICENSE](LICENSE) and [NOTICE](NOTICE) are binding.

The GPL does not apply to boards, schematics and manufacturing data that you design with SketchAndSolder yourself. They belong to you.

**Third-party software:** SketchAndSolder uses Qt and PySide6 (The Qt Company) under the LGPL 3 license and Python under the PSF license. They are installed separately and are not part of SketchAndSolder.

**Trademarks:** Names of manufacturers and products may be trademarks of their respective owners. They are used here only to identify the components and programs. SketchAndSolder is an independent hobby project and is not affiliated with these companies.

SketchAndSolder is a planning aid without warranty. Please check pinouts and calculated values against the datasheets before you build.

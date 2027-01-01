# SketchAndSolder – Entwicklerdateien (nicht in die ZIPs)

scripts/  Generatoren für library/*.json (gen_*.py) und Nachbearbeitung (apply_*.py)
tests/    Offscreen-Tests tNN.py

## Bibliothek neu bauen
Aus /tmp starten (nicht aus scripts/, dort hängt der Start). Erst Generatoren, dann apply_*.py, ZULETZT apply_english.py:
  python3 scripts/gen_XYZ.py <library>          # z. B. gen_breakout.py, gen_mcu.py, gen_fuse.py, gen_regler_smd.py …
  python3 scripts/gen_dio_types.py <library>    # Diodentypen, NACH apply_english.py (liest diodes_packages.json)
  python3 scripts/apply_groups.py <library>; apply_generic.py; apply_pinlabels.py; apply_datasheets.py
  python3 scripts/apply_english.py <library> <datasheets>
  python3 scripts/gen_audio.py <library>        # NF-Verstärker, englischer Name direkt
  python3 scripts/gen_drum.py <library>         # Tonnenspulen Würth WE-TI, englischer Name direkt
  python3 scripts/gen_opamp.py <library>        # Operationsverstärker mit Kennwerten ("specs"), englischer Name direkt
  python3 scripts/gen_mixers.py <library>       # HF-Mischer (NE612/SA612A) mit Belegung und Kennwerten, englischer Name direkt
  python3 scripts/gen_ttl.py <library>          # TTL-ICs 7400 bis 74595 mit Belegung und Kennwerten, englischer Name direkt
  python3 scripts/gen_ic_sockets.py <library>   # IC-Fassungen ("socket": true), englischer Name direkt
  python3 scripts/gen_crystals.py <library>     # Quarze HC49/U, HC49/4H, KX-3H, KX-38, HC-6/U und Quarzfassung, englischer Name direkt
  python3 scripts/gen_smd_passives.py <library> # SMD R und C 0805/1206, englischer Name direkt
  python3 scripts/gen_example_smd.py <Programmordner> <Ziel>    # Beispielprojekt smd_amplifier_bc847
  python3 scripts/gen_resistor_sockets.py <library> # Steckfassung für Widerstände (zwei Buchsenkontakte), englischer Name direkt
  python3 scripts/gen_example_crossover.py <Programmordner> <Ziel>    # Beispielprojekt active_crossover (aktive Frequenzweiche mit Netzteil, sucht die Lötbahnen selbst)
  python3 scripts/gen_example_flasher.py <Programmordner> <Ziel>    # Beispielprojekt alternating_flasher (Wechselblinker)
  python3 scripts/gen_smd_beads.py <library>    # SMD-Ferritperlen 0805/1206 mit Kennwerten je Impedanz, englischer Name direkt
  python3 scripts/gen_smd_inductors.py <library>    # SMD-Induktivitäten 0805/1206 mit Kennwerten je Wert, englischer Name direkt
  python3 scripts/gen_smd_leds_caps.py <library>    # SMD-LEDs 0805/1206 und SMD-Tantalkondensatoren A bis D mit Kennwerten, englischer Name direkt
  python3 scripts/gen_smd_semis.py <library>    # SMD-Transistoren, FETs und Dioden (SOT-23, SOD-123, MiniMELF, SMA) mit Belegung und Kennwerten, liest die Kürzel aus apply_tr_specs.py und apply_dio_specs.py, englischer Name direkt
  python3 scripts/gen_carriers.py <library>     # IC-Klebeplatinen DIP-8 bis DIP-40 und SMD ("glued", Lagen für Gerber), englischer Name direkt
  python3 scripts/gen_tube_pads.py <library>    # Pads für Röhrenfassungen (Bohrungen, Lötaugen), Quellen der Lochkreise im Skriptkopf, englischer Name direkt
  python3 scripts/gen_tubes.py <library>        # Röhren mit Belegung und Kennwerten je System (ECC81, ECC82, ECC83, EL84, EL34, PCL82), Lochbild aus tube_sockets_*.json, nach gen_noval.py, gen_octal.py und apply_english.py, englischer Name direkt
  python3 scripts/gen_encoders.py <library>     # Drehgeber Alps EC12 mit Kennwerten, englischer Name direkt
  python3 scripts/gen_switches.py <library>     # Taster (6 × 6 mm, Schurter MTG) und Drehschalter Lorlin CK mit Kennwerten und Bestellnummern, englischer Name direkt
  python3 scripts/gen_dds.py <library>          # DDS-Boards (AD9833) mit Kennwerten, englischer Name direkt
  python3 scripts/gen_displays.py <library>     # Displays (OLED 1,3 Zoll I2C) mit Kennwerten, englischer Name direkt
  python3 scripts/gen_rf_plugs.py <library>     # SMA-Stecker stehend/liegend und SMA-Buchse Platinenkante in rf_connectors.json, nach gen_hf.py und apply_english.py
  python3 scripts/apply_reg_specs.py <library>  # Kennwerte für 78xx, 79xx und LM317 (TO-220, SMD), nach gen_regler*.py und apply_english.py
  python3 scripts/gen_reg_to92.py <library>     # 78Lxx, 79Lxx im TO-92 mit Belegung und Kennwerten, nach apply_english.py, englischer Name direkt
  python3 scripts/apply_reg_package.py <library> # TO-220-Zeichnung in Datenblattmaßen, Untergruppen mit dem Gehäuse vorn, nach gen_regler*.py und apply_english.py
  python3 scripts/apply_tr_specs.py <library>   # Kennwerte für Transistoren und FETs, nach gen_trtypes.py und apply_english.py
  python3 scripts/apply_dio_specs.py <library>  # Kennwerte für Dioden, Z-Dioden je Spannung ("specs_by_value"), nach gen_dio_types.py
  python3 scripts/apply_passive_specs.py <library> # Kennwerte für Zementwiderstände, Kühlkörper, Potis, Trimmer, Sicherungshalter, Ringkerne, nach apply_english.py
  python3 scripts/apply_more_specs.py <library> # Kennwerte für Trafos (je Bestellnummer), Tonnenspulen, Drehkondensatoren, Mikrocontroller-Boards, nach gen_drum.py und gen_mcu.py
  python3 scripts/apply_pinout.py <library>     # Anschlussbelegung für die Eigenschaften, nach apply_english.py
  python3 scripts/gen_reg_flat.py <library>     # 78xx, 79xx, LM317 im TO-220 liegend, übernimmt Belegung und Kennwerte der stehenden, nach apply_pinout.py und apply_reg_package.py
  python3 scripts/gen_ferrite.py <library> <Programmordner> # Ferrit-Ringkerne FT23 bis FT240, Maße aus FERRITE_CORES, nach apply_passive_specs.py (liest toroids_amidon.json)
  python3 scripts/gen_multifilar.py <library>   # Ringkerne bifilar/trifilar (Eisenpulver und Ferrit), nach gen_ferrite.py, englischer Name direkt
  python3 scripts/strip_datasheets.py <library> # entfernt "datasheet" und datasheet_links.json, nach apply_pinout.py
Keine PDFs und keine Links zu Datenblättern mitliefern: neue Bauteile bekommen Kennwerte ("specs"). SHIPPED_DS und SHIPPED_DS_URLS (SketchAndSolder.py) nur für ältere Versionen behalten.

Poltabelle ZV_POLES (Bandpass nach Zverev) neu rechnen: pip install mpmath; python3 scripts/gen_zverev_poles.py <Testkopie>

## Testen (offscreen)
Alle Tests mit Auswertung: python3 dev/run_tests.py (aus dem Programmordner; liest die Zeile "Regression:" unten, eigene Kopie je Test, Rückgabewert 1 bei FAIL/Traceback). Nur einzelne: python3 dev/run_tests.py t72 t150. Kurztest auch für Windows: smoke.
Beispiele: Uwe legt in examples/ beliebig eigene Beispiele ab. Tests lesen daher NIE den echten Ordner examples/, sondern die feste Vorlage dev/tests/data/examples/ (run_tests.py kopiert sie als examples/ in die Testkopie; bei Handaufruf ebenso kopieren). Keine feste Anzahl von Beispielen annehmen. Ob sich die echten Beispiele öffnen lassen, meldet run_tests.py am Ende nur als Hinweis (tests/check_examples.py).
Prüfwerkzeuge: pip install -r requirements.txt -r dev/requirements-dev.txt
GitHub: .github/workflows/tests.yml startet alle Tests (Linux), smoke (Windows und Linux mit ältesten Versionen), pip-audit, bandit und gen_sbom.py --check.
pip install PySide6; pip install pymupdf numpy (t97 t100 t108 t111 t161 t270 t271 t305 t352); apt libegl1 libgl1 libxkbcommon0 libfontconfig1 libdbus-1-3
Testkopie: Ordner mit SketchAndSolder.py, library/, languages/, examples/ aus dev/tests/data/, LICENSE, NOTICE (z. B. /tmp/lt20)
  cd tests && python3 t72.py /tmp/lt20 new      # je Test; 0 Tracebacks = ok
Regression: t31 t45 t66 t72 t73 t76 t78 t79 t82 t89 t90 t91 t92 t93 t94 t95 t96 t97 t98 t99 t100 t102 t103 t104 t105 t106 t108 t109 t110 t111 t112 t113 t114 t115 t116 t117 t118 t119 t120 t121 t125 t126 t130 t132 t131 t133 t134 t140 t142 t143 t144 t145 t146 t150 t151 t152 t153 t160 t161 t170 t180 t181 t190 t200 t201 t202 t203 t204 t205 t206 t207 t208 t210 t211 t212 t213 t214 t220 t215 t230 t240 t250 t260 t270 t271 t280 t281 t290 t291 t300 t301 t302 t303 t304 t305 t306 t307 t308 t309 t310 t320 t321 t330 t331 t340 t341 t342 t343 t344 t345 t346 t347 t348 t349 t350 t351 t352 t360 t361 t362 t363 t364 t365 t370 t371 t372 t380 t373 t374 t375 t376 t377 t390 t391 t392 t393 t400 t401 t402 t403 t404 t405 t410 t411 t420 t421 t422 t430 t431 t440 t441 t450 (t95 beendet Unterprozesse hart). Danach library/own_*.json in der Testkopie löschen.

Achtung: ein älterer Test löscht examples/ in der Testkopie; t94–t97 daher zuerst oder mit frischer Kopie laufen lassen.

## Fertigungsdaten
Der Ordner gerber/ enthält fertige ZIPs der Röhrenpads und IC-Klebeplatinen. Nach Änderungen an gen_tube_pads.py oder gen_carriers.py: python3 dev/gen_gerber.py, dazu gerber/README.md von Hand anpassen (t291 vergleicht).

## Handbuch
Texte in languages/manual_de.json und languages/manual_en.json (Hilfe > Handbuch, F1), je Thema eine Liste von Zeilen, Auszeichnung siehe Abschnitt „Handbuch“ in SketchAndSolder.py. Neue Funktionen in beiden Dateien nachtragen (gleiche Themen, gleiche Reihenfolge), dann python3 dev/gen_languages.py, danach t150.

## Sprachdateien (languages/, seit v2026-12-27n)
Neuer Oberflächentext: im Programm T("deutscher Text"), Übersetzung in languages/en.json unter "texts" eintragen ("deutscher Text": "English text"), dann python3 dev/gen_languages.py. Das prüft Platzhalter, doppelte und fehlende Übersetzungen und trägt die SHA-256 in LANG_HASHES (SketchAndSolder.py) ein. Ohne diesen Schritt lehnt SketchAndSolder die Datei ab und startet auf Deutsch; t380 meldet das. LANG_HASHES nie von Hand ändern. Zeilenenden (LF/CRLF) zählen beim Hashcode nicht.
Kompilieren: languages/ mitgeben, z. B. PyInstaller --add-data "languages:languages" (--add-data "library:library" ebenso); find_lang_dir() sucht neben dem Programm, im entpackten Paket und neben der ausführbaren Datei.

## Neue Version ausliefern (Reihenfolge)
1. VERSION hochzählen, Eintrag in CHANGELOG.md, neuen Test in die Zeile "Regression:" aufnehmen
2. python3 dev/gen_languages.py (PFLICHT nach jeder Änderung in languages/), dann python3 dev/gen_sbom.py (PFLICHT nach jeder Änderung an SketchAndSolder.py/.bat/.sh oder languages/, sonst schlägt der Testlauf auf GitHub fehl)
3. python3 dev/run_tests.py
4. python3 dev/build_release.py <Ordner> baut Hashcodes der Sprachdateien, SBOM, ZIP und SHA256SUMS.txt
5. Hochladen immer nach develop: git push. Erst wenn Uwe die Fassung geprüft hat und der Testlauf unter Actions grün ist: git push origin develop:main. Nie direkt auf main committen, sonst lehnt Git diesen Schritt ab.

Auf GitHub gehören aus dev/ nur README.md, run_tests.py, gen_languages.py, gen_sbom.py, gen_gerber.py, build_release.py, requirements-dev.txt und die Tests der Regression samt smoke.py, check_examples.py und tests/data/.

## ZIP
sketchandsolder_weitergabe.zip: Ordner SketchAndSolder/ mit SketchAndSolder.py, SketchAndSolder.bat, SketchAndSolder.ico, SketchAndSolder.sh (ausführbar), SketchAndSolder.png, requirements.txt, LICENSE, NOTICE, SECURITY.md, CHANGELOG.md, sbom.cdx.json, languages/, library/ (ohne own_*/eigene_*, ohne Datenblätter), examples/ (alle .lrp und _projekt.json samt Unterordnern, automatisch), gerber/
VERSION in SketchAndSolder.py bei jeder Änderung hochzählen.
SketchAndSolder.bat: Codepage 850, CRLF (nicht als UTF-8 speichern!). Mindestversion PySide6 6.12 und Python 3.15 steht in SketchAndSolder.bat (T_VER, T_MOD) und requirements.txt.
SketchAndSolder.ico: scripts/gen_ico.py <Ordner mit SketchAndSolder.py> <Ziel.ico>, nach Änderung am Programmsymbol neu erzeugen; SketchAndSolder.png (Linux-Verknüpfung) ist deren 256er-Bild.
Test der Linux-Verknüpfung: tests/t141_shortcut_linux.sh (erwartet /tmp/w/app mit den Dateien und t141_stub.py als /tmp/w/stub.py).
Test der .bat: Wine mit sauberem env (env -i) und Windows-Python aus dem nuget-Paket python; Qt 6.12 lädt unter Wine 9 nicht, 6.7.3 schon.
SketchAndSolder.sh: POSIX-sh, LF, mit dash und shellcheck geprüft. Mindestversion PySide6 6.12 und Python 3.15 steht auch dort (T_VER, T_MOD).
Bibliotheken und Updates: neue Importe in STDLIB_USED bzw. PIP_LIBS eintragen (t280 prüft), neue Python-Versionen in PYTHON_SUPPORT. t280 mit LIVE=1 fragt pypi.org und nuget.org wirklich ab.

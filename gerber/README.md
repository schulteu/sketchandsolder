# Fertigungsdaten für Röhrenpads und IC-Klebeplatinen

*English version below.*

Fertige Gerber- und Bohrdateien für den Leiterplattenhersteller. Lade ein ZIP so, wie es ist, beim Hersteller hoch.

## Röhrenpads

> **Miss vor dem Bestellen die Lötstifte deiner Röhrenfassung nach.** Nicht alle Lochkreise sind durch ein Datenblatt belegt, siehe unten. Die Dateien wurden mit einem unabhängigen Gerber-Programm gelesen, aber noch nie bei einem Hersteller gefertigt.

| Fassung | Einzelne Platine | Maße |
|---|---|---|
| Miniatur 7-polig (B7G) | tube_pad_b7g.zip | 33,02 × 33,02 mm |
| Loktal (B8G) | tube_pad_loctal.zip | 48,26 × 48,26 mm |
| Noval (B9A) | tube_pad_noval.zip | 43,18 × 43,18 mm |
| Oktal (K8A) | tube_pad_octal.zip | 48,26 × 48,26 mm |

Jeden Nutzen gibt es zweimal: ohne Zusatz mit Ritzlinien (V-Cut, z. B. PCBWay) und mit dem Zusatz _saw mit aufgedruckten Schnittlinien (z. B. AISLER).

| Nutzen | Maße | Inhalt |
|---|---|---|
| tube_pad_b7g_panel_3x3.zip | 99,06 × 99,06 mm | 9 × Miniatur 7-polig (B7G) |
| tube_pad_b7g_panel_3x3_saw.zip | 99,06 × 99,06 mm | 9 × Miniatur 7-polig (B7G) |
| tube_pad_loctal_panel_2x2.zip | 96,52 × 96,52 mm | 4 × Loktal (B8G) |
| tube_pad_loctal_panel_2x2_saw.zip | 96,52 × 96,52 mm | 4 × Loktal (B8G) |
| tube_pad_noval_panel_2x2.zip | 86,36 × 86,36 mm | 4 × Noval (B9A) |
| tube_pad_noval_panel_2x2_saw.zip | 86,36 × 86,36 mm | 4 × Noval (B9A) |
| tube_pad_octal_panel_2x2.zip | 96,52 × 96,52 mm | 4 × Oktal (K8A) |
| tube_pad_octal_panel_2x2_saw.zip | 96,52 × 96,52 mm | 4 × Oktal (K8A) |

### Wie sicher sind die Lochkreise?

| Fassung | Innen | Außen |
|---|---|---|
| Miniatur | 9,53 mm, Stiftkreis der Röhre | 14,6 mm, **aus einer Zeichnung abgelesen** |
| Loktal | 17,3 mm, Stiftkreis der Röhre 17,45 mm | 26,5 mm, **geschätzt, von Oktal übernommen** |
| Noval | 11,9 mm, Stiftkreis der Röhre | 21,0 mm, Datenblatt Belton VT9-PT |
| Oktal | 17,3 mm, Datenblatt Belton VT8-PT: 17,2 mm | 26,5 mm, **Anwendermessung aus einem Forum** |

### Bestellangaben für Röhrenpads

- FR4, 1,6 mm, zweiseitig, Kupfer 35 µm, verzinnt, Lötstopplack und Druck auf beiden Seiten
- Bohrungen durchkontaktiert (PTH), nur die 4-mm-Bohrungen an den Ecken und die 8-mm-Bohrung in der Mitte (Oktal, Loktal) nicht (NPTH). Das 8-mm-Loch wird gefräst und steht als Kreis auf der Umrisslage
- **PCBWay:** Nutzen ohne Zusatz, „Panel by Customer“, ein Design. PCBWay ritzt entlang der mit V-CUT bezeichneten Linien, du brichst die Pads ab.
- **AISLER:** einzelne Pads oder der Nutzen mit dem Zusatz _saw zum Selbersägen. AISLER ritzt nicht.
- Abgeglichen am 28.12.2026 mit den veröffentlichten Regeln beider Hersteller: Kupferring mind. 0,35 mm, Kupferabstand mind. 1,3 mm zwischen den Anschlüssen, Lacksteg mind. 0,13 mm, Kupfer zum Rand 1,3 mm.
- Prüfe vor dem Bestellen die Vorschau des Herstellers.

## IC-Klebeplatinen

Kleine Platinen mit Lötfahnen zum Aufkleben, ohne Bohrungen und ohne Kupfer auf der Unterseite. Die Lötflächen der SMD-Größen sind mit den Empfehlungen von onsemi und Diodes Incorporated (SOT-89) abgeglichen und außen zum Löten von Hand verlängert.

| Größe | Einzelne Platine | Maße |
|---|---|---|
| DIP-8 | carrier_dip8.zip | 15,24 × 20,32 mm |
| DIP-14 | carrier_dip14.zip | 22,86 × 20,32 mm |
| DIP-16 | carrier_dip16.zip | 25,40 × 20,32 mm |
| DIP-18 | carrier_dip18.zip | 27,94 × 20,32 mm |
| DIP-20 | carrier_dip20.zip | 30,48 × 20,32 mm |
| DIP-24 | carrier_dip24.zip | 35,56 × 20,32 mm |
| DIP-28 | carrier_dip28.zip | 40,64 × 20,32 mm |
| DIP-24 breit | carrier_dip24_wide.zip | 35,56 × 27,94 mm |
| DIP-28 breit | carrier_dip28_wide.zip | 40,64 × 27,94 mm |
| DIP-32 breit | carrier_dip32_wide.zip | 45,72 × 27,94 mm |
| DIP-40 breit | carrier_dip40_wide.zip | 55,88 × 27,94 mm |
| SOP-8 | carrier_sop8.zip | 15,24 × 20,32 mm |
| SOP-14 | carrier_sop14.zip | 22,86 × 20,32 mm |
| SOP-16 | carrier_sop16.zip | 25,40 × 20,32 mm |
| SOP-20 | carrier_sop20.zip | 30,48 × 27,94 mm |
| SOP-24 | carrier_sop24.zip | 35,56 × 27,94 mm |
| SOP-28 | carrier_sop28.zip | 40,64 × 27,94 mm |
| MSOP-10 | carrier_msop10.zip | 17,78 × 20,32 mm |
| SOT-89 | carrier_sot89.zip | 12,70 × 20,32 mm |
| SOT-223 | carrier_sot223.zip | 12,70 × 20,32 mm |

Jeden Nutzen gibt es zweimal: ohne Zusatz mit Ritzlinien zum Abbrechen (V-Cut, z. B. PCBWay) und mit dem Zusatz _saw mit aufgedruckten Schnittlinien zum Selbersägen (z. B. AISLER, dort wird nicht geritzt).

| Nutzen | Maße | Inhalt |
|---|---|---|
| carrier_panel_dip8-20.zip | 93,98 × 81,28 mm | 4 × DIP-8, 4 × DIP-14, 4 × DIP-16, 4 × DIP-20 |
| carrier_panel_dip8-20_saw.zip | 93,98 × 81,28 mm | 4 × DIP-8, 4 × DIP-14, 4 × DIP-16, 4 × DIP-20 |
| carrier_panel_dip18.zip | 83,82 × 81,28 mm | 12 × DIP-18 |
| carrier_panel_dip18_saw.zip | 83,82 × 81,28 mm | 12 × DIP-18 |
| carrier_panel_dip24-28.zip | 76,20 × 81,28 mm | 4 × DIP-24, 4 × DIP-28 |
| carrier_panel_dip24-28_saw.zip | 76,20 × 81,28 mm | 4 × DIP-24, 4 × DIP-28 |
| carrier_panel_dip24-32_wide.zip | 81,28 × 83,82 mm | 3 × DIP-24 breit, 3 × DIP-32 breit |
| carrier_panel_dip24-32_wide_saw.zip | 81,28 × 83,82 mm | 3 × DIP-24 breit, 3 × DIP-32 breit |
| carrier_panel_dip28-40_wide.zip | 96,52 × 83,82 mm | 3 × DIP-28 breit, 3 × DIP-40 breit |
| carrier_panel_dip28-40_wide_saw.zip | 96,52 × 83,82 mm | 3 × DIP-28 breit, 3 × DIP-40 breit |
| carrier_panel_sop8-16.zip | 78,74 × 81,28 mm | 8 × SOP-8, 4 × SOP-14, 4 × SOP-16 |
| carrier_panel_sop8-16_saw.zip | 78,74 × 81,28 mm | 8 × SOP-8, 4 × SOP-14, 4 × SOP-16 |
| carrier_panel_msop10_sot.zip | 86,36 × 81,28 mm | 8 × MSOP-10, 8 × SOT-89, 8 × SOT-223 |
| carrier_panel_msop10_sot_saw.zip | 86,36 × 81,28 mm | 8 × MSOP-10, 8 × SOT-89, 8 × SOT-223 |
| carrier_panel_sop20.zip | 91,44 × 83,82 mm | 9 × SOP-20 |
| carrier_panel_sop20_saw.zip | 91,44 × 83,82 mm | 9 × SOP-20 |
| carrier_panel_sop24-28.zip | 76,20 × 83,82 mm | 3 × SOP-24, 3 × SOP-28 |
| carrier_panel_sop24-28_saw.zip | 76,20 × 83,82 mm | 3 × SOP-24, 3 × SOP-28 |

### Bestellangaben für IC-Klebeplatinen

- FR4, 1,6 mm, Kupfer 35 µm, verzinnt (HASL), Lötstopplack oben und unten, Druck oben
- Keine Bohrungen: Die Bohrdatei PTH.drl ist leer, B_Cu.gbl enthält absichtlich kein Kupfer.
- **PCBWay:** ZIP ohne Zusatz, „Panel by Customer“, dazu die Zahl der verschiedenen Größen im Nutzen angeben. Verschiedene Größen kosten einen Aufpreis.
- **AISLER:** ZIP mit dem Zusatz _saw oder einzelne Platinen. Dateien mit Ritzlinien passen dort nicht, die Umrisslage darf nur den Umriss enthalten. Eigene Nutzen fertigt AISLER auf Risiko des Bestellers.
- Abgeglichen am 28.12.2026 mit den veröffentlichten Regeln beider Hersteller: Kupferabstand mind. 0,20 mm, Leiterbahn mind. 0,20 mm, Kupfer zum Rand 0,65 mm, Lacksteg mind. 0,10 mm, Druck 0,15 mm Strich und 1,1 mm Schrifthöhe (Webadresse, beide Hersteller verlangen mind. 0,8 mm). Gefertigt wurden sie noch nicht.

## Inhalt eines ZIPs

| Datei | Lage |
|---|---|
| F_Cu.gtl, B_Cu.gbl | Kupfer oben und unten |
| F_Mask.gts, B_Mask.gbs | Lötstopplack oben und unten |
| F_Silkscreen.gto, B_Silkscreen.gbo | Druck oben und unten (unten nur bei Röhrenpads) |
| Edge_Cuts.gm1 | Umriss, beim Nutzen zum Abbrechen auch die Ritzlinien; bei Oktal und Loktal das 8-mm-Loch |
| PTH.drl, NPTH.drl | Bohrungen mit und ohne Durchkontaktierung (NPTH nur bei Röhrenpads) |

Andere Zusammenstellungen macht das Programm unter **Datei > Röhrenpads fertigen** und **Datei > IC-Klebeplatinen fertigen**. Es gilt die Lizenz von SketchAndSolder, siehe [LICENSE](../LICENSE).

**Vorsicht:** Röhrenschaltungen führen oft mehrere hundert Volt, auch noch nach dem Abschalten. Lötaugen und Lötstellen liegen offen.

---

# Production data for tube pads and stick-on IC boards

Ready-made Gerber and drill files for the circuit board manufacturer. Upload a ZIP to the manufacturer as it is.

## Tube pads

> **Measure the solder pins of your socket before ordering.** Not all hole circles are backed by a datasheet, see below. The files were read with an independent Gerber program but have never been made by a manufacturer.

| Socket | Single board | Size |
|---|---|---|
| Miniature 7-pin (B7G) | tube_pad_b7g.zip | 33.02 × 33.02 mm |
| Loctal (B8G) | tube_pad_loctal.zip | 48.26 × 48.26 mm |
| Noval (B9A) | tube_pad_noval.zip | 43.18 × 43.18 mm |
| Octal (K8A) | tube_pad_octal.zip | 48.26 × 48.26 mm |

Every panel comes in two versions: without a suffix with scoring lines (V-cut, e.g. PCBWay), and with the suffix _saw with printed cutting lines (e.g. AISLER).

| Panel | Size | Contents |
|---|---|---|
| tube_pad_b7g_panel_3x3.zip | 99.06 × 99.06 mm | 9 × Miniature 7-pin (B7G) |
| tube_pad_b7g_panel_3x3_saw.zip | 99.06 × 99.06 mm | 9 × Miniature 7-pin (B7G) |
| tube_pad_loctal_panel_2x2.zip | 96.52 × 96.52 mm | 4 × Loctal (B8G) |
| tube_pad_loctal_panel_2x2_saw.zip | 96.52 × 96.52 mm | 4 × Loctal (B8G) |
| tube_pad_noval_panel_2x2.zip | 86.36 × 86.36 mm | 4 × Noval (B9A) |
| tube_pad_noval_panel_2x2_saw.zip | 86.36 × 86.36 mm | 4 × Noval (B9A) |
| tube_pad_octal_panel_2x2.zip | 96.52 × 96.52 mm | 4 × Octal (K8A) |
| tube_pad_octal_panel_2x2_saw.zip | 96.52 × 96.52 mm | 4 × Octal (K8A) |

### How reliable are the hole circles?

| Socket | Inner | Outer |
|---|---|---|
| Miniature | 9.53 mm, pin circle of the tube | 14.6 mm, **read off a drawing** |
| Loctal | 17.3 mm, pin circle of the tube 17.45 mm | 26.5 mm, **estimated, taken over from octal** |
| Noval | 11.9 mm, pin circle of the tube | 21.0 mm, Belton VT9-PT datasheet |
| Octal | 17.3 mm, Belton VT8-PT datasheet: 17.2 mm | 26.5 mm, **user measurement from a forum** |

### Order details for tube pads

- FR4, 1.6 mm, double-sided, 35 µm copper, tinned, solder mask and silkscreen on both sides
- Plated through-holes (PTH), except the 4 mm corner holes and the 8 mm centre hole (octal, loctal), which are not plated (NPTH). The 8 mm hole is milled and drawn as a circle on the outline layer
- **PCBWay:** panel without suffix, “Panel by Customer”, one design. PCBWay scores along the lines marked V-CUT, you snap the pads off.
- **AISLER:** single pads, or the panel with the suffix _saw for sawing yourself. AISLER does not score.
- Compared on 2026-12-28 with the published rules of both manufacturers: annular ring at least 0.35 mm, copper spacing between terminals at least 1.3 mm, solder mask web at least 0.13 mm, copper to edge 1.3 mm.
- Check the preview of the manufacturer before ordering.

## Stick-on IC boards

Small boards with solder lugs for gluing on, without holes and without copper on the bottom. The pads of the SMD sizes were compared with the recommendations of onsemi and Diodes Incorporated (SOT-89) and are extended outwards for soldering by hand.

| Size | Single board | Dimensions |
|---|---|---|
| DIP-8 | carrier_dip8.zip | 15.24 × 20.32 mm |
| DIP-14 | carrier_dip14.zip | 22.86 × 20.32 mm |
| DIP-16 | carrier_dip16.zip | 25.40 × 20.32 mm |
| DIP-18 | carrier_dip18.zip | 27.94 × 20.32 mm |
| DIP-20 | carrier_dip20.zip | 30.48 × 20.32 mm |
| DIP-24 | carrier_dip24.zip | 35.56 × 20.32 mm |
| DIP-28 | carrier_dip28.zip | 40.64 × 20.32 mm |
| DIP-24 wide | carrier_dip24_wide.zip | 35.56 × 27.94 mm |
| DIP-28 wide | carrier_dip28_wide.zip | 40.64 × 27.94 mm |
| DIP-32 wide | carrier_dip32_wide.zip | 45.72 × 27.94 mm |
| DIP-40 wide | carrier_dip40_wide.zip | 55.88 × 27.94 mm |
| SOP-8 | carrier_sop8.zip | 15.24 × 20.32 mm |
| SOP-14 | carrier_sop14.zip | 22.86 × 20.32 mm |
| SOP-16 | carrier_sop16.zip | 25.40 × 20.32 mm |
| SOP-20 | carrier_sop20.zip | 30.48 × 27.94 mm |
| SOP-24 | carrier_sop24.zip | 35.56 × 27.94 mm |
| SOP-28 | carrier_sop28.zip | 40.64 × 27.94 mm |
| MSOP-10 | carrier_msop10.zip | 17.78 × 20.32 mm |
| SOT-89 | carrier_sot89.zip | 12.70 × 20.32 mm |
| SOT-223 | carrier_sot223.zip | 12.70 × 20.32 mm |

Every panel comes in two versions: without a suffix with scoring lines for snapping off (V-cut, e.g. PCBWay), and with the suffix _saw with printed cutting lines for sawing yourself (e.g. AISLER, who do not score).

| Panel | Dimensions | Contents |
|---|---|---|
| carrier_panel_dip8-20.zip | 93.98 × 81.28 mm | 4 × DIP-8, 4 × DIP-14, 4 × DIP-16, 4 × DIP-20 |
| carrier_panel_dip8-20_saw.zip | 93.98 × 81.28 mm | 4 × DIP-8, 4 × DIP-14, 4 × DIP-16, 4 × DIP-20 |
| carrier_panel_dip18.zip | 83.82 × 81.28 mm | 12 × DIP-18 |
| carrier_panel_dip18_saw.zip | 83.82 × 81.28 mm | 12 × DIP-18 |
| carrier_panel_dip24-28.zip | 76.20 × 81.28 mm | 4 × DIP-24, 4 × DIP-28 |
| carrier_panel_dip24-28_saw.zip | 76.20 × 81.28 mm | 4 × DIP-24, 4 × DIP-28 |
| carrier_panel_dip24-32_wide.zip | 81.28 × 83.82 mm | 3 × DIP-24 wide, 3 × DIP-32 wide |
| carrier_panel_dip24-32_wide_saw.zip | 81.28 × 83.82 mm | 3 × DIP-24 wide, 3 × DIP-32 wide |
| carrier_panel_dip28-40_wide.zip | 96.52 × 83.82 mm | 3 × DIP-28 wide, 3 × DIP-40 wide |
| carrier_panel_dip28-40_wide_saw.zip | 96.52 × 83.82 mm | 3 × DIP-28 wide, 3 × DIP-40 wide |
| carrier_panel_sop8-16.zip | 78.74 × 81.28 mm | 8 × SOP-8, 4 × SOP-14, 4 × SOP-16 |
| carrier_panel_sop8-16_saw.zip | 78.74 × 81.28 mm | 8 × SOP-8, 4 × SOP-14, 4 × SOP-16 |
| carrier_panel_msop10_sot.zip | 86.36 × 81.28 mm | 8 × MSOP-10, 8 × SOT-89, 8 × SOT-223 |
| carrier_panel_msop10_sot_saw.zip | 86.36 × 81.28 mm | 8 × MSOP-10, 8 × SOT-89, 8 × SOT-223 |
| carrier_panel_sop20.zip | 91.44 × 83.82 mm | 9 × SOP-20 |
| carrier_panel_sop20_saw.zip | 91.44 × 83.82 mm | 9 × SOP-20 |
| carrier_panel_sop24-28.zip | 76.20 × 83.82 mm | 3 × SOP-24, 3 × SOP-28 |
| carrier_panel_sop24-28_saw.zip | 76.20 × 83.82 mm | 3 × SOP-24, 3 × SOP-28 |

### Order details for stick-on IC boards

- FR4, 1.6 mm, 35 µm copper, tinned (HASL), solder mask top and bottom, silkscreen on top
- No holes: the drill file PTH.drl is empty, B_Cu.gbl intentionally contains no copper.
- **PCBWay:** ZIP without suffix, “Panel by Customer”, and enter the number of different sizes in the panel. Different sizes cost extra.
- **AISLER:** ZIP with the suffix _saw, or single boards. Files with scoring lines do not fit there, the outline layer may only contain the outline. AISLER makes customer panels at the customer's risk.
- Compared on 2026-12-28 with the published rules of both manufacturers: copper spacing at least 0.20 mm, traces at least 0.20 mm, copper to edge 0.65 mm, solder mask web at least 0.10 mm, silkscreen 0.15 mm stroke and 1.1 mm text height (web address, both manufacturers require at least 0.8 mm). They have not been manufactured yet.

## Contents of a ZIP

| File | Layer |
|---|---|
| F_Cu.gtl, B_Cu.gbl | copper top and bottom |
| F_Mask.gts, B_Mask.gbs | solder mask top and bottom |
| F_Silkscreen.gto, B_Silkscreen.gbo | silkscreen top and bottom (bottom only for tube pads) |
| Edge_Cuts.gm1 | outline, for snap-off panels also the scoring lines; for octal and loctal the 8 mm hole |
| PTH.drl, NPTH.drl | plated and non-plated holes (NPTH only for tube pads) |

The program makes other combinations under **File > Manufacture tube pads** and **File > Manufacture stick-on IC boards**. The SketchAndSolder license applies, see [LICENSE](../LICENSE).

**Caution:** tube circuits often carry several hundred volts, even after switching off. Solder eyes and joints are exposed.

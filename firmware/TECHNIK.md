# Technik: wie Z2-Re:Connect gebaut ist

Adressen sind Kern-1-RAM (Basis 0x10000). Alle Angaben stammen aus der Analyse eigener Geräte; NI-Firmware liegt
nicht in diesem Repo.

## Aufbau des Firmware-Abbilds
| Offset | Inhalt |
|---|---|
| 0x00 | XMOS-Image-Kopf: Kennung 0x1a551e5, Prüfwörter, Größe, Version |
| 0x20 | Segmenttabelle: Länge Kern 0, Lage und Länge Kern 1 |
| 0x34 | Kern 0: Mixer-DSP (EQ, Filter, Crossfader, Limiter, Meter), Bedienfeld, Einstellungen |
| danach | Kern 1: USB (XUD), Endpoint 0, Audio-Puffer, HID, Netzwerk-Funktion (CDC-ECM „ni-mx2“) |

Gespeichert ist das Abbild bitweise gespiegelt (jedes Byte), nicht verschlüsselt. Gebaut wird mit xTIMEcomposer
14.4.1 (`build/build_image.sh`, `xflash --upgrade`); mit unveränderten NI-Kernen ist das Ergebnis byte-gleich zum
Original.

## Flash und Update-Platz
Der Flash enthält Lader, Werks-Abbild (nie beschrieben) und einen Update-Platz. NIs DFU und der Installer schreiben
nur in den Update-Platz; ein Abbild mit falscher Prüfsumme startet nicht, dann startet der Lader das Werks-Abbild.

| Platine | Werks-Firmware | Flash-Chip | Update-Platz |
|---|---|---|---|
| ältere | 30 | Atmel | 0x20000 |
| „MX2 REAR REV 8“ | 51 | Macronix MX25L8006E | 0x19000 |

Die Einstellungen (Datensätze mit Kennung 0x11300001) liegen hinter dem Suchfenster des Laders.

## Der Patch
1. **Descriptor:** Die 55 Byte der Netzwerk-Schnittstelle (CDC-ECM, Interface 5/6) werden durch USB-MIDI 1.0 ersetzt
   (Bulk EP 0x03 / 0x84, 512 Byte). Die Descriptor-Vorlage wird dafür verlegt; Länge und bNumInterfaces werden
   angepasst. Ein Sprung in Endpoint 0 sorgt dafür, dass MIDI immer gemeldet wird.
2. **Baustein:** `stage2/` (`midi_glue.c` + `z2midi/`, Haken aus `gen_hooks.py`) liegt im unbenutzten
   Netzwerk-Paketpuffer und füllt ihn vollständig. Das Löschen des Speichers beim Start beginnt erst dahinter.
3. **Haken** im HID-Thread von NI: Start (MIDI-IN-Endpunkt einrichten), jeder HID-Bericht (→ MIDI an EP 0x84),
   Fertig-Meldungen von EP 0x84 und Empfang auf EP 0x03 (→ LED-Berichte 0x80/0x81, Feature 0xF1).
4. **Interrupt-Routinen** lesen den Token-Kanal über `sp[6]` statt über `dp`, damit die Haken keine Interrupts sperren
   müssen (sonst fiel der Z2 gelegentlich vom USB-Bus).
5. **Kalibrierte Analogwerte (ab Beta 3):** Kern 1 holt die Regler-Werte für den Panel-Bericht 0x02 bei Kern 0 ab. NI
   fragt dort die Rohwerte an; der Patch stellt an zwei Aufrufstellen den Parameter von 1 auf 0 (`mkmsk r2,1` →
   `ldc r2,0`, je 2 Byte), dann liefert Kern 0 die Werte mit der Werks-Kalibrierung des Geräts (Minimum..Maximum auf den
   vollen Bereich, Mittelstellung mit kleiner Totzone). Vorher erreichten Fader, deren Endwerte nicht ganz bis 0 bzw.
   zum Maximum gehen, nie CC 0 oder 127 (tote Stellen am Crossfader). Der Baustein selbst ist unverändert.
6. **Mic/AUX bleibt im Master (ab Beta 4):** Mit der LED-Übernahme schickt der Baustein Feature 0xF1 an den Z2. Byte 2
   steuert das Audio-Routing; Bit 0x40 heißt „Mic/AUX intern in den Master mischen“. Bis Beta 3 war es 0, dann ging
   Mic/AUX nur noch an den Computer (USB IN 1/2) und war am Master stumm, bis der Z2 vom Strom ging. Jetzt `F1 B3 40`.
   Am Gerät nachgewiesen (Senden von `F1 B3 40` holt AUX sofort zurück); das Zurücklesen von 0xF1 zeigt Byte 2 nicht.
   Damit der Baustein weiter genau bis zum bekannten freien Wort reicht, liegt vor dem Empfangspuffer ein Füller von
   20 Byte (`gen_hooks.py`, `PAD`).
7. **Master-Pegelanzeige (ab Beta 4, Kern 0):** NI hebt den Master-Pegel für die LED-Stufen um +9 dB an (Faktor 2,818
   in 8.24 im Konstantenbereich von Kern 0, einmal geladen). Mit djay war die Anzeige bei MASTER auf 12 Uhr schon ab
   etwa −18 dBFS rot und ab −12 dBFS ganz rot. Der Faktor ist jetzt 0,708 (−3 dB), die Anzeige also 12 dB später;
   am Gerät mit Testtönen geprüft.
8. **Kopfhörer im DVS-Betrieb (ab Beta 5, Kern 0):** NIs Cue-Mix (`cuexf`) ist kein echtes Überblenden: Zwischen etwa
   12 % und 88 % des Reglerwegs liegen Cue-Bus (USB 3/4 + Cue-Sends) und Main-Bus (mit USB 1/2, +5 dB) beide voll am
   Kopfhörer. Weil djay seinen Master-Anteil schon auf USB 3/4 mischt, war der Master doppelt im Kopfhörer. Der Aufruf
   von NIs Crossfade im Mixer-Prozess (42: 0x1743a, 51: 0x17466) zeigt jetzt auf eine eigene Routine von 32 Byte in
   einer Lücke aus Füllbytes (42: 0x1a308, 51: 0x1a334, Quelle `firmware/tile0_cue/cue_cave.S`). Sie liest, ob eine
   TRAKTOR-Taste ihren Kanal stumm schaltet (`out_gain` gain2 = 0 bei Mixer+0x78 / +0x300, von NIs Code gepflegt).
   Wenn ja, kopiert sie den Cue-Bus unverändert in den Kopfhörerweg; wenn nein, springt sie in NIs Crossfade wie
   bisher. Im Simulator gegen NIs Funktion geprüft (beide Tasten aus: bitgleich), am Gerät erprobt (Macronix-Variante).
   Sonst ändert sich in Kern 0 nichts; das Abbild behält seine Größe.

## Adressen (Kern 1)
| Größe | Firmware 42 | Firmware 51 |
|---|---|---|
| dp / cp | 0x189e0 / 0x187a0 | 0x189b0 / 0x18790 |
| Descriptor-Vorlage (389 Byte) | 0x18dd4 | 0x18e80 |
| Längen-Variable | 0x1934c | 0x193f8 |
| Sprung / Ziel in Endpoint 0 | 0x11f70 / 0x11f8e | 0x11f8c / 0x11faa |
| Speicher-Löschen beim Start | 0x18514 | 0x18594 |
| Netzwerk-Puffer (8 × 0x1fc) | 0x19f8c..0x1af6c | 0x19ffc..0x1afdc |
| Baustein | 0x19f90..0x1af6c | 0x19ffc..0x1afd8 |
| Haken-Stellen | 0x12d5e, 0x12c6c, 0x12e62 | 0x12d6a, 0x12c78, 0x12e6e |
| Interrupt-Stellen | 0x14dc2, 0x14e00 | 0x14e2e, 0x14e6c |
| Kalibrierte Werte (Aufrufstellen) | 0x12aee, 0x12cd2 | 0x12afa, 0x12cde |
| Master-Pegel-Faktor (Kern 0, Wort / Ladestelle) | 0x1c784 / 0x16e66 | 0x1c784 / 0x16e92 |

Die Verschiebungen zwischen 42 und 51 sind nicht einheitlich; keine Adresse pauschal verschieben. In der 51 liegt der
Baustein am Puffer-Anfang: NIs OUT-Interrupt schreibt bei einem vollen 512-Byte-Paket ein Wort hinter den
Empfangspuffer, und bei Puffer+4 träfe das eine lebende Variable.

Warum eine eigene Fassung für 51: Firmware 51 wählt die Ablage der Einstellungen nach dem Flash-Hersteller, Firmware
42 kennt nur die Atmel-Ablage; außerdem gehören Kern 0 und Kern 1 der 51 zusammen (neue Befehle zwischen den Kernen).

## Bekannte Grenzen
- **Netzwerk-Modus:** Ein gespeichertes Einstellungsbit (Datensatz 0x11300001, Wort 8, Bit 0; per versteckter
  Tastenkombination setzbar) schaltet NIs Netzwerk-Funktion ein. Dann benutzt NI den Puffer, in dem der Baustein liegt.
  Im Auslieferungszustand ist das Bit 0; der Installer prüft es vor dem Schreiben.
- Ein regelwidrig langes OUT-Paket (ab 514 Byte) überschreibt eine Variable dahinter; ein regelkonformer Host sendet
  das nie.
- `mg_midi` läuft bei sehr großen MIDI-Paketen bis ~0,1 ms; harmlos, weil der USB-Kern so lange NAKt.
- NIs PC-Treiber kann die LED-Hoheit über eine eigene Anfrage umstellen; am iPad kommt sie nicht vor.
- Die Kalibrierung ist die im Gerät gespeicherte (ab Werk bzw. zuletzt mit NIs Treiber gemacht). Neu kalibrieren geht
  nur mit NIs Firmware und Treiber am Computer, nicht unter Z2-Re:Connect.

## Sicherheit
- Geschrieben wird nur der Update-Platz; das Werks-Abbild bleibt unangetastet.
- Der Installer schreibt nur Abbilder, deren Prüfsumme exakt einer getesteten Fassung entspricht, und liest danach
  zurück.
- Startet ein Abbild, aber USB/DFU ist defekt, hilft nur ein SPI-Programmer (`rescue/`).

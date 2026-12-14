# Z2-Re:Connect 0.9.0 Beta 5 – Installer

Z2-Re:Connect bringt den Native Instruments Traktor Kontrol Z2 ohne Treiber ans iPad und iPhone (als Standard-USB-Gerät
wahrscheinlich auch an Android, Mac und Linux, dort noch ungetestet): Audio **und** USB-MIDI,
zum Beispiel mit djay Pro (4 Decks, DVS), dazu vier Pad-Ebenen pro Deck über DECK A/C bzw. B/D.
**0.9.0 Beta 5 ist der fünfte öffentliche Testlauf** (neu: Kopfhörer im DVS-Betrieb, bei eingeschalteter TRAKTOR-Taste gibt der Z2 nur djays Kopfhörersignal aus; seit Beta 4: Mic/AUX bleibt im Master hörbar, Master-Pegelanzeige erst kurz vor der Übersteuerung rot; seit Beta 3: Fader und Regler mit der Werks-Kalibrierung; seit Beta 2: Cue-Farben, Pegelanzeigen A/B, LEDs nach USB-Neuverbinden). Ein Z2 mit Beta 2 oder Beta 3 wird einfach aktualisiert, auch die Fassung für Werks-Firmware 51. Rückmeldungen von Testern sind ausdrücklich erwünscht.
English: start the program with `--lang en`; all prompts are available in English.

**Privates Hobby-Projekt ohne kommerziellen Hintergrund, um alte, aber gute Technik weiter zu nutzen. Benutzung auf eigene Gefahr, ohne jede Gewähr. Kein Produkt von Native Instruments. Wer nicht weiß, wofür er diese Firmware braucht, sollte sie nicht installieren.**
Vor dem Flashen zeigt der Installer diesen Hinweis auf Englisch; weiter geht es nur nach Eingabe von `I UNDERSTAND`.

## Inhalt
| Datei | Zweck |
|---|---|
| `Z2-ReConnect-Installer.exe` (Windows) / `Z2 ReConnect Installer.app` (macOS) | der Installer |
| `THIRD_PARTY_NOTICES.txt` (Windows) | Lizenzen der XMOS-Bibliotheken in der Bridge-Firmware |

Das djay-Mapping ist ein eigener Download (`Z2-ReConnect-djay-Mapping-v10.zip`).

## Stand
| Teil | Stand |
|---|---|
| Firmware 0.9.0 Beta 5 (Basis Firmware 42) | Funktionen wie Beta 4; Beta-5-Abbild (Macronix-Variante) am Gerät geschrieben, Kopfhörer im DVS-Betrieb mit djay geprüft (Windows). Die Fassung für Werks-Firmware 51 ist am Gerät noch nicht erprobt (gleiche Änderung, im Abbild geprüft) |
| Update Beta 2/3/4 → Beta 5 | alle Wege (42, Variante, 51) gegen ein simuliertes Gerät getestet (`test_beta5_updates.py`); mit dem Installer am Gerät noch nicht erprobt |
| Installer Windows (Fenster und Text) | am Entwicklungsgerät benutzt; Ablauf zusätzlich gegen ein simuliertes Gerät getestet (`test_installer.py`) |
| Installer macOS | eigenständige App (Apple Silicon + Intel), automatisch geprüft, auf einem echten Mac **ungetestet** |
| Zwischenschritt, Werks-Firmware 51 (nur Windows) | an mehreren Geräten erprobt (seit 2.12.2026) |
| Zwischenschritt, Werks-Firmware 30 (nur Windows) | erprobt |

## Voraussetzungen
- Z2 mit **Firmware 42** (letzte Version von Native Instruments) oder einer älteren Z2-Re:Connect-Version, oder (nur
  Windows) mit **Werks-Firmware 51 oder 30**, siehe „Zwischenschritt“ unten.
- Z2 am Netzteil, per USB direkt am Rechner (kein Hub).
- Windows: der Z2-Treiber von Native Instruments muss installiert sein. Traktor muss geschlossen sein.
- macOS: kein Treiber nötig.

## Starten
- **Windows:** `Z2-ReConnect-Installer.exe` doppelklicken. Zuerst läuft das Intro (Klick oder Taste überspringt es), dann öffnet sich der Assistent.
- **macOS:** ZIP entpacken, `Z2 ReConnect Installer` doppelklicken – nichts muss zusätzlich installiert werden.
  Die App ist nicht von Apple beglaubigt: beim ersten Start Rechtsklick → Öffnen bzw. (macOS 15+)
  Systemeinstellungen → Datenschutz & Sicherheit → „Dennoch öffnen“. Protokoll: `~/Library/Logs/Z2-ReConnect-Installer.log`.
- Aus dem Quelltext: `python z2_installer.py` (macOS/Linux vorher `pip install pyusb libusb-package`). `--no-intro` lässt das Intro weg,
  `--cli` zeigt statt des Fensters das Textmenü; `check`, `backup`, `install`, `restore` gehen auch direkt als Befehl.

## Der Assistent
0. **Sprache** – Englisch oder Deutsch, gilt für den ganzen Assistenten.
1. **Willkommen** – was das Programm macht und was vorbereitet sein muss.
2. **Hinweis** – auf Englisch; weiter geht es nur mit dem Häkchen „I have read and understood this notice …“.
3. **Gerät prüfen** – liest die Firmware, speichert sie **immer automatisch als Backup** und prüft sie. Auf den Z2 wird nichts geschrieben.
4. **Installieren** – Backup, Rückfrage, Schreiben mit Fortschrittsbalken, Neustart, Kontrolle.
5. **Fertig** – Hinweis auf das djay-Mapping und den Speicherort des Backups.

Das Backup ist Pflicht und lässt sich nicht abschalten: Ohne gültiges Backup wird nichts geschrieben.
Unter **Erweitert …**: Backup zurückschreiben (erst nach bestätigtem Hinweis), Backup-Ordner öffnen.
Backups liegen in `Dokumente/Z2-Firmware-Backup`.

## Textmenü (`--cli`)
1. **Prüfen** – Sicherheitsmodus. Liest die Firmware aus dem Z2 und sagt, ob dieses Gerät geeignet ist. Es wird nichts geschrieben.
2. **Backup** – sichert die aktuelle Firmware nach `Dokumente/Z2-Firmware-Backup`.
3. **Installieren** – Prüfung, Hinweis (mit „I UNDERSTAND“ bestätigen), Backup, Rückfrage, Schreiben, Neustart, Kontrolle. Bei einer älteren Z2-Re:Connect-Version: Update.
4. **Backup zurückschreiben** – stellt eine gesicherte Firmware wieder her, zum Beispiel die Original-Firmware 42.

## Was die Sicherheitsprüfung tut
1. Das Gerät meldet sich als Traktor Kontrol Z2 (USB 17CC:1130).
2. Die Firmware wird zweimal ausgelesen; beide Durchgänge müssen identisch sein.
3. Der Aufbau des Abbilds wird geprüft.
4. Die Prüfsumme (SHA-256) muss **exakt** einer Firmware entsprechen, für die ein Patch gebaut wurde
   (NI-Firmware 42 oder eine ältere Z2-Re:Connect-Version).
5. Die neue Firmware wird lokal gebaut; ihre Prüfsumme muss exakt der getesteten Version entsprechen.

Nur wenn alle Punkte stimmen, wird geschrieben. Damit landet auf jedem Gerät Byte für Byte dieselbe Firmware, die auf dem
Entwicklungsgerät läuft. Weicht die Firmware im Gerät ab (andere Version, andere Hardware-Revision, fremde Firmware), lehnt
das Programm ab.

Grenze der Prüfung: Sie vergleicht die Firmware, nicht die Elektronik. Sollte es Z2 mit gleicher Firmware 42, aber anderer
Hardware geben, erkennt die Prüfung das nicht.

## Zwischenschritt für Z2 mit Werks-Firmware 51 oder 30 (nur Windows)
Diese Geräte haben keine Firmware 42 im Update-Platz. Der Windows-Installer enthält dafür die Bridge-Firmware
(`z2rc_bridge.z2bridge`, Version 2, eigener Code). Die Mac-App lehnt diese Geräte ab und verweist auf Windows.

1. **Prüfen** erkennt die Werks-Firmware mit leerem (oder unvollständigem) Update-Platz und zeigt, welcher Weg gilt.
   - Version 51 (neuere Platine „REV 8“, Flash-Chip Macronix MX25L8006E): an mehreren Geräten erprobt. Braucht keine
     Updater-Datei; die Patch-Datei `*.z2p51` ist im Programm enthalten.
   - Version 30 (Flash-Chip Atmel): erprobt. Braucht die Datei von NIs Device Updater (getestet: 1.2.0 und 1.7.0) im
     Ordner Downloads; der Installer liest daraus die Firmware 42, nur auf diesem Rechner (`z2_updater_fw.py`). Findet
     er sie nicht, fragt die Oberfläche danach; in der Textversion `--updater PFAD`.
   - Andere Versionen: abgelehnt.
2. **Installieren:** Hinweis, Warnung und Rückfrage. Der Installer schreibt die Bridge, startet neu und prüft, ob sie
   sich meldet, ob ihr Probestart-Zähler läuft und ob das Zurücklesen stimmt.
3. **Version 51:** Er liest das Werks-Abbild zweimal über die Bridge aus dem Flash und vergleicht die Prüfsumme mit der
   bekannten Version 51. Er prüft, dass hinter dem Update-Platz kein altes Abbild liegt, baut mit der Patch-Datei die
   neue Firmware, schreibt sie über die Bridge und liest vor und nach dem Neustart zurück. Passt etwas nicht, schreibt
   er nichts weiter und schaltet die Bridge ab. Die Fassung auf Basis der Firmware 42 wird auf diesen Geräten nie
   geschrieben.
4. **Version 30:** Er schreibt über die Bridge Z2-Re:Connect mit dem zusätzlichen Macronix-Chip-Eintrag
   (`z2_macronix.py`) und liest vor und nach dem Neustart zurück. Ohne Updater-Datei: Übergabe an NIs
   Updater-Programm (nur beim Atmel-Chip).

**Rückwege, solange die Bridge läuft:** Klappt nach dem Schreiben der Bridge etwas nicht, schaltet der Installer sie
selbst über USB ab (er liest den Flash, lässt die Bridge 4 Byte ihres eigenen Abbilds löschen und liest wieder);
danach aus- und einschalten, und die Werks-Firmware läuft. Ebenso: viermal aus- und einschalten (die Bridge löscht
sich selbst) oder SHIFT + SETTINGS beim Einschalten 5 s halten.

- **Läuft die Bridge schon,** fragt der Installer erneut nach Zustimmung, bevor er die Firmware schreibt.
- **NIs versteckter Netzwerk-Modus** verträgt sich nicht mit Z2-Re:Connect (sein Code benutzt denselben Speicher). Der
  Installer liest die gespeicherte Einstellung über die Bridge; ist der Modus eingeschaltet, schreibt er nichts weiter
  und schaltet die Bridge ab.
- **Bridge Version 1** (erste Tester-Version vom 26.11.2026) wird nur erkannt, nie geschrieben. Hängt ein Gerät
  darauf: `rescue/`.
- **Protokoll** jedes Schritts: `Z2-ReConnect-Bridge-Protokoll.txt` im Backup-Ordner, ohne Seriennummer und ohne
  Firmware.

## Wenn etwas schiefgeht
- Nach dem Schreiben liest das Programm zurück. Weicht das Ergebnis ab, schreibt es automatisch das Backup zurück.
- Bricht das Schreiben ab (Strom, Kabel), startet der Z2 mit seiner Werks-Firmware und bleibt per USB erreichbar.
  Der Werks-Bereich wird vom Programm nie beschrieben. Z2 aus- und einschalten, Programm starten, Menüpunkt 4.
- Backups werden nie überschrieben. Der Dateiname enthält den Anfang der Prüfsumme; beschädigte Dateien werden abgelehnt.

## Rechtliches
Das Programm enthält **keine** Firmware von Native Instruments. Die Patch-Dateien (`z2reconnect_0.9.0-beta5.z2patch` für NI-Firmware 42, `…_fw51.z2p51` für
Werks-Firmware 51, `…_from_beta4`, `…_from_beta4_variant`, `…_fw51_from_beta4`, `…_from_beta3`, `…_from_beta3_variant`, `…_fw51_from_beta3`, `…_from_beta2`, `…_from_beta2_variant`, `…_fw51_from_beta2`,
`…_from_beta1` sowie `…_from_3b` und `…_from_dev5` (frühe Testfassungen) für Updates, je unter 3 KB) enthalten nur Kopier-Anweisungen und die neu hinzugekommenen
Bytes; die Original-Firmware kommt immer aus dem eigenen Gerät.
Backups (`*.z2backup`) enthalten die Original-Firmware und dürfen **nicht** weitergegeben werden.

## Für Entwickler
- `make_patch.py` erzeugt eine Patch-Datei aus Ausgangs-Abbild und neuem Abbild. Alle Patch-Dateien im Ordner müssen dasselbe
  Ziel-Abbild bauen.
- `python test_installer.py <nifw42_dump> <neues_abbild> [<z2reconnect_3b>]` prüft den Ablauf ohne Gerät.
- `python test_bridge_path.py <bridge.bin> <nifw42_dump> <neues_abbild>` prüft den Zwischenschritt gegen ein simuliertes
  Gerät (Werks-Firmware 30 und 51, Bridge v2, Updater-Datei, Notbremse, NI-Updater, FW 42). Die Werks-Firmware 51
  ist dabei eine Attrappe (`test_fw51_fake.py`), keine NI-Firmware.
- `z2reconnect_0.9.0-beta5_fw51.z2p51` ist die Patch-Datei für Geräte mit Werks-Firmware 51 (Quelle: das Werks-Abbild
  aus dem Gerät), `…_fw51_from_beta2.z2p51`, `…_fw51_from_beta3.z2p51` und `…_fw51_from_beta4.z2p51` die Updates der 51er-Fassungen von Beta 2, 3 und 4 (normaler DFU-Weg, auch am Mac).
- `python test_beta5_updates.py <b2_42> <b2_variante> <b2_51> <b3_42> <b3_variante> <b3_51> <b4_42> <b4_variante> <b4_51> <b5_42> <b5_variante> <b5_51>` prüft die Update-Wege
  von Beta 2, 3 und 4: jede Fassung bleibt in ihrer Familie (42, Macronix-Variante, 51). Der zugehörige Baustein entsteht mit `Z2_FW=51 firmware/stage2/build_blob.sh`.
- `z2rc_bridge.z2bridge` ist die Bridge-Firmware (eigener Code, Quelle nicht in diesem Repo); `build_windows.ps1`
  prüft ihre Prüfsumme und packt sie ins Programm.
- `python make_release.py` packt die Veröffentlichung (Windows-ZIP, Mac-ZIP, djay-Mapping).
- `z2_gui.py` ist die Oberfläche (tkinter); die Arbeit macht weiter die Klasse `Installer` in `z2_installer.py`.
- `intro.frames` ist die Start-Animation: 160 PNG-Bilder (432 × 540, 20 Bilder/s) in einer Datei.
- `build_windows.ps1`, `build_mac.sh`, `.github/workflows/build.yml` bauen die Programme (ohne djay-Mapping).
- `make_mac_app.py` baut unter Windows das Mac-ZIP mit eigenständiger App (Python-Bausteine aus `mac_vendor/`, per SHA-256 geprüft).

## Veröffentlichung (Beta 5)
`build_windows.ps1` → `dist_win/`, `python make_mac_app.py` → `dist_mac/`, dann `python make_release.py` → `release/`:
Windows-ZIP und Mac-ZIP (je Installer + Anleitung Pad-Ebenen, **ohne** djay-Mapping) und `Z2-ReConnect-djay-Mapping-v10.zip` (Mapping, Belegungsbild, Ebenen-Anleitung, DVS-Hinweis).

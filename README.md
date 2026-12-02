<h1 align="center">Re:Connect</h1>

<p align="center">
  <img src="grafik/re_connect_intro.gif" alt="Z2 Re:Connect animation" width="400">
</p>

## Z2-Re:Connect

**Use the Native Instruments Traktor Kontrol Z2 without drivers on iPad and iPhone, and as a standard USB device
probably also on Android, Mac and Linux: audio and USB-MIDI.**
For example with djay Pro (4 decks, DVS), with four pad layers per deck, cue colours on the pads and level meters.

| Device | Status |
|---|---|
| iPad, iPhone (djay Pro) | **tested** |
| Android, Mac, Linux | should work: the Z2 then reports itself as a standard USB device (USB Audio Class 2.0 + USB-MIDI). **Not tested yet.** On some Android devices only stereo may reach the apps; the device must support USB host (OTG). Feedback welcome. |

*[Deutsche Version weiter unten](#deutsch)*

![Four layers per pad row](grafik/z2_ebenen_en.png)

![Controls in djay](grafik/z2_djay_mapping_en.png)

> **Private hobby project with no commercial background. Not a product of Native Instruments or Algoriddim.
> Use at your own risk, without any warranty.** Current version: **0.9.0 Beta 2**, a public test run.

> [!CAUTION]
> **Units with factory firmware 51 (later board, flash chip Macronix MX25L8006E):** use **tester version 3**
> (2.12.2026) only. It installs a build of Z2-Re:Connect made from the unit's own factory firmware 51. It has **not run
> on such a unit yet**: please test it only if you have an SPI programmer. Tester version 2 wrote a firmware-42 based
> build on these units, which does not fit the later board, and has been withdrawn. A unit that still hangs on the
> first tester version (all LEDs on) cannot be helped over USB: see [`rescue/`](rescue/) and issue #2.

> [!WARNING]
> **Known issues:** Z2 units **without firmware 42** (factory firmware, empty update slot) need **tester version 3**
> (see below). The Mac version of the installer is experimental.

## Why this project?
I'm not a programmer or an IT specialist. I've been a DJ for many years and always loved my DJ gear, and it made me sad
that some devices simply can't be used anymore at some point. It's a real shame to watch good equipment gather dust until
it ends up in the bin.

That's how the idea for the **Re:Connect project** came about: breathing new life into old DJ and music hardware.
The Traktor Kontrol Z2 is the first device.

## Z2 units without firmware 42 (factory firmware, e.g. "firmware 51")
Some Z2 units report **firmware 51** (or another factory version). NI's Device Updater shows *Newest Firmware 42* and
*Installed Firmware 51* with a green check mark and offers nothing.

- A Z2 has two firmware slots: the factory firmware, which is never changed, and an update slot. On these units the
  **update slot is empty**, and the factory firmware cannot be read over USB. The normal installer therefore gets no data.
- Z2-Re:Connect is a small patch on top of NI's firmware read from **your own device**. No NI firmware is ever
  distributed here.
- A first memory image of a firmware-51 unit (2.12.2026) showed: these units have a later board with another flash chip,
  and firmware 42 does not fit it (it does not know where that chip stores the settings). They therefore get their own
  build, made from their factory firmware 51.

**The intermediate step (tester version 3, Windows).**
1. The tester installer writes a small, own **bridge firmware** (version 2) into the update slot. It contains no NI code
   (its source code will be published later). The factory firmware is never written.
2. What comes next depends on the factory firmware:
   - **51:** the installer reads the factory firmware from your unit through the bridge, compares it with the known
     version 51, builds Z2-Re:Connect from it and writes it. NI's Device Updater is not needed. If the factory firmware
     is not the known one, nothing else is written and the bridge is switched off again.
   - **30:** the installer takes firmware 42 from the file of NI's **Device Updater** (free, from Native Instruments;
     tested: 1.2.0 and 1.7.0), which you download yourself and leave in your Downloads folder. You do not run it.
3. The installer restarts the Z2 and reads back to verify.

**Ways back while the bridge runs:** on an error the installer switches the bridge off over USB by itself; then switch
the Z2 off and on and the factory firmware runs again. Also: switch the Z2 off and on four times (the bridge deletes
itself), or hold SHIFT + SETTINGS for 5 s while switching on.

| Factory firmware | Status |
|---|---|
| 30 (Atmel flash chip) | every step **proven on one unit** (1.12.2026) |
| 51 (later board "REV 8", Macronix flash chip) | built and checked on the computer, also against the memory image of such a unit, but **not run on any unit yet**; the installer demands a confirmation word. **Only with an SPI programmer at hand.** |
| other | refused, nothing is written |

**Remaining risk:** if the new firmware does not start, only an SPI programmer helps. Please only test if you accept
that.

**Never use NI's updater program on a firmware-51 unit,** neither while the bridge is running nor afterwards: its
firmware 42 does not belong on these units.

**Known limitation (all builds):** NI's hidden network mode of the Z2 does not go together with Z2-Re:Connect. It is
off as delivered. If you ever switched it on, please do not install.

**How to check your unit:** open NI Device Updater. If *Installed Firmware* shows **42**, use the normal installer. If
it shows a factory version such as **51** or **30**, you need the tester version. Please report every test, also a
successful one, as an issue. Attach the files `Z2-ReConnect-Bridge-Protokoll.txt` and `Z2-ReConnect-Diagnose.txt` from
`Documents\Z2-Firmware-Backup` (no serial numbers, no firmware inside) and, if possible, a photo of the memory chip.

## Download and install
The ready-to-use programs are under **[Releases](../../releases)** (on the right side of this page):

| File | What for |
|---|---|
| `Z2-ReConnect-0.9.0-beta2-Windows.zip` | Installer for Windows |
| `Z2-ReConnect-0.9.0-beta2-Mac.zip` | Installer for macOS (Apple Silicon and Intel) |
| `Z2-ReConnect-djay-Mapping-v8.zip` | Matching mapping for djay Pro on iPad |
| `Z2-ReConnect-0.9.0-beta2-Tester3-Windows.zip` | **Tester version 3** with the intermediate step for units without firmware 42 (see above). Extract it first: the EXE and `z2rc_bridge.z2bridge` must be side by side. Replaces tester versions 1 and 2. |

**Requirements:** Z2 with firmware 42 (the last NI version) or an older Z2-Re:Connect version, Z2 connected to its power
supply and plugged directly into the computer via USB (no hub). On Windows, the NI driver for the Z2 must be installed.

The installer first reads the firmware from your Z2, **always makes a backup** and only writes if the firmware matches
the expected version exactly. With the backup you can go back to the original firmware at any time.
Start it with `--lang en` or pick English on the first page. The full guide (German) is in
[`installer/LIESMICH.md`](installer/LIESMICH.md).

## What's inside?
| Folder | Contents |
|---|---|
| `installer/` | Installer (Python, window and text version), patch files, build scripts |
| `firmware/` | Source code of the new firmware parts (USB-MIDI, buttons → MIDI, MIDI → LEDs) and the patch description |
| `djay/` | djay mapping and the script that generates it |
| `grafik/` | Control overview images (German and English) |

The MIDI assignment is described in [`firmware/README.md`](firmware/README.md) (German).

## Legal: no NI firmware in this repository
This repository contains **no firmware from Native Instruments**. The patch files (`*.z2patch`, `*.z2p51`, each under
3 KB) only contain copy instructions and the newly written bytes. The original firmware always comes from your own
device. The bridge firmware is own code. For units with factory firmware 30 the installer reads firmware 42 from NI's
Device Updater file that you downloaded yourself, on your computer only; for units with factory firmware 51 it reads
the factory firmware from the unit itself.
Backups (`*.z2backup`) contain the original firmware and must **not** be shared.
"Native Instruments", "Traktor" and "Kontrol" are trademarks of Native Instruments, "djay" of Algoriddim.

## Feedback
Please report bugs, questions and test reports as an **[issue](../../issues)**. Helpful details: operating system,
device model (iPad/iPhone/Android …), app, and what exactly happened.

## License
Own code and own documents: [MIT](LICENSE).

---

<a id="deutsch"></a>
# Z2-Re:Connect (Deutsch)

**Den Native Instruments Traktor Kontrol Z2 ohne Treiber am iPad und iPhone nutzen und als Standard-USB-Gerät
wahrscheinlich auch an Android, Mac und Linux: Audio und USB-MIDI.**
Zum Beispiel mit djay Pro (4 Decks, DVS), mit vier Pad-Ebenen pro Deck, Cue-Farben auf den Pads und Pegelanzeigen.

| Gerät | Stand |
|---|---|
| iPad, iPhone (djay Pro) | **getestet** |
| Android, Mac, Linux | sollte gehen: Der Z2 meldet sich dann als Standard-USB-Gerät (USB Audio Class 2.0 + USB-MIDI). **Noch nicht getestet.** Bei manchen Android-Geräten kommt eventuell nur Stereo bei den Apps an; das Gerät muss USB-Host (OTG) können. Rückmeldungen erwünscht. |

![Vier Ebenen pro Pad-Reihe](grafik/z2_ebenen.png)

![Belegung in djay](grafik/z2_djay_mapping.png)

> **Privates Hobby-Projekt ohne kommerziellen Hintergrund. Kein Produkt von Native Instruments oder Algoriddim.
> Benutzung auf eigene Gefahr, ohne jede Gewähr.** Aktueller Stand: **0.9.0 Beta 2**, ein öffentlicher Testlauf.

> [!CAUTION]
> **Geräte mit Werks-Firmware 51 (neuere Platine, Flash-Chip Macronix MX25L8006E):** Bitte nur die
> **Tester-Version 3** (2.12.2026) benutzen. Sie installiert eine Fassung von Z2-Re:Connect, die aus der Werks-Firmware 51
> des eigenen Geräts gebaut wird. Sie ist **noch auf keinem solchen Gerät gelaufen**: bitte nur testen, wenn du einen
> SPI-Programmer hast. Die Tester-Version 2 schrieb auf diesen Geräten eine Fassung auf Basis der Firmware 42, die
> nicht zur neueren Platine passt, und ist zurückgezogen. Einem Gerät, das noch auf der ersten Tester-Version hängt
> (alle LEDs an), ist über USB nicht zu helfen: siehe [`rescue/`](rescue/) und Issue #2.

> [!WARNING]
> **Bekannte Probleme:** Z2 **ohne Firmware 42** (Werks-Firmware, leerer Update-Platz) brauchen die
> **Tester-Version 3** (siehe unten). Die Mac-Version des Installers ist experimentell.

## Warum dieses Projekt?
Ich bin kein Programmierer und kein IT-Spezialist, sondern lege seit vielen Jahren als DJ auf. Meine DJ-Hardware fand ich
immer toll, und es hat mich traurig gemacht, dass man manche Geräte irgendwann einfach nicht mehr benutzen kann. Es ist
sehr schade, guten Geräten beim Verstauben zuzusehen, bis sie am Ende auf dem Müll landen.

So ist die Idee zum **Re:Connect-Projekt** entstanden: alter DJ- und Musik-Hardware neues Leben einhauchen.
Der Traktor Kontrol Z2 ist das erste Gerät.

## Z2 ohne Firmware 42 (Werks-Firmware, z. B. „Firmware 51“)
Manche Z2 melden **Firmware 51** (oder eine andere Werks-Version). NIs Device Updater zeigt dann *Newest Firmware 42*
und *Installed Firmware 51* mit grünem Haken und bietet nichts an.

- Ein Z2 hat zwei Firmware-Plätze: die Werks-Firmware, die nie verändert wird, und einen Update-Platz. Bei diesen
  Geräten ist der **Update-Platz leer**, und die Werks-Firmware lässt sich über USB nicht auslesen. Der normale
  Installer bekommt deshalb keine Daten.
- Z2-Re:Connect ist ein kleiner Patch auf NIs Firmware aus dem **eigenen Gerät**. NI-Firmware wird hier nie verteilt.
- Ein erstes Speicherabbild eines 51-Geräts (2.12.2026) zeigte: Diese Geräte haben eine neuere Platine mit einem anderen
  Flash-Chip, und die Firmware 42 passt nicht dazu (sie kennt die Ablage der Einstellungen auf diesem Chip nicht). Sie
  bekommen deshalb eine eigene Fassung, gebaut aus ihrer Werks-Firmware 51.

**Der Zwischenschritt (Tester-Version 3, Windows).**
1. Der Tester-Installer schreibt eine kleine, eigene **Bridge-Firmware** (Version 2) in den Update-Platz. Sie enthält
   keinen NI-Code (ihr Quelltext wird später veröffentlicht). Die Werks-Firmware wird nie beschrieben.
2. Wie es weitergeht, hängt von der Werks-Firmware ab:
   - **51:** Der Installer liest die Werks-Firmware über die Bridge aus deinem Gerät, vergleicht sie mit der bekannten
     Version 51, baut daraus Z2-Re:Connect und schreibt es. NIs Device Updater wird nicht gebraucht. Ist die
     Werks-Firmware nicht die bekannte, wird nichts weiter geschrieben und die Bridge wieder abgeschaltet.
   - **30:** Der Installer nimmt die Firmware 42 aus der Datei von NIs **Device Updater** (kostenlos bei Native
     Instruments; getestet: 1.2.0 und 1.7.0), die du selbst herunterlädst und im Ordner Downloads lässt. Gestartet
     wird er nicht.
3. Der Installer startet den Z2 neu und liest zur Kontrolle zurück.

**Rückwege, solange die Bridge läuft:** Bei einem Fehler schaltet der Installer die Bridge selbst über USB ab; danach
den Z2 aus- und einschalten, und die Werks-Firmware läuft wieder. Ebenso: den Z2 viermal aus- und einschalten (die
Bridge löscht sich selbst) oder SHIFT + SETTINGS beim Einschalten 5 s halten.

| Werks-Firmware | Stand |
|---|---|
| 30 (Flash-Chip Atmel) | jeder Schritt **an einem Gerät erprobt** (1.12.2026) |
| 51 (neuere Platine „REV 8“, Flash-Chip Macronix) | am Rechner gebaut und geprüft, auch gegen das Speicherabbild eines solchen Geräts, aber **noch auf keinem Gerät gelaufen**; der Installer verlangt ein Bestätigungswort. **Nur mit SPI-Programmer zur Hand.** |
| andere | wird abgelehnt, es wird nichts geschrieben |

**Restrisiko:** Startet die neue Firmware nicht, hilft nur ein SPI-Programmer. Bitte nur testen, wenn du das in Kauf
nimmst.

**Auf einem 51-Gerät nie NIs Updater-Programm benutzen,** weder während die Bridge läuft noch danach: Seine
Firmware 42 gehört nicht auf diese Geräte.

**Bekannte Einschränkung (alle Fassungen):** NIs versteckter Netzwerk-Modus des Z2 verträgt sich nicht mit
Z2-Re:Connect. Im Auslieferungszustand ist er aus. Wer ihn je eingeschaltet hat, bitte nicht installieren.

**So prüfst du dein Gerät:** NIs Device Updater öffnen. Steht bei *Installed Firmware* **42**, nimm den normalen
Installer. Steht dort eine Werks-Version wie **51** oder **30**, brauchst du die Tester-Version. Bitte melde jeden Test
als Issue, auch einen erfolgreichen. Hänge die Dateien `Z2-ReConnect-Bridge-Protokoll.txt` und
`Z2-ReConnect-Diagnose.txt` aus `Dokumente\Z2-Firmware-Backup` an (ohne Seriennummer, ohne Firmware) und wenn möglich
ein Foto vom Speicherchip.

## Herunterladen und installieren
Die fertigen Programme liegen unter **[Releases](../../releases)** (rechts auf dieser Seite):

| Datei | Wofür |
|---|---|
| `Z2-ReConnect-0.9.0-beta2-Windows.zip` | Installer für Windows |
| `Z2-ReConnect-0.9.0-beta2-Mac.zip` | Installer für macOS (Apple Silicon und Intel) |
| `Z2-ReConnect-djay-Mapping-v8.zip` | passendes Mapping für djay Pro am iPad |
| `Z2-ReConnect-0.9.0-beta2-Tester3-Windows.zip` | **Tester-Version 3** mit Zwischenschritt für Geräte ohne Firmware 42 (siehe oben). Zuerst entpacken: Die EXE und `z2rc_bridge.z2bridge` müssen nebeneinander liegen. Ersetzt die Tester-Versionen 1 und 2. |

**Voraussetzungen:** Z2 mit Firmware 42 (letzte NI-Version) oder einer älteren Z2-Re:Connect-Version,
Z2 am Netzteil und per USB direkt am Rechner (kein Hub). Unter Windows muss der NI-Treiber für den Z2 installiert sein.

Der Installer liest zuerst die Firmware aus deinem Z2, **legt immer ein Backup an** und schreibt nur, wenn die
Firmware exakt der erwarteten Version entspricht. Mit dem Backup kommst du jederzeit zur Original-Firmware zurück.
Die ganze Anleitung steht in [`installer/LIESMICH.md`](installer/LIESMICH.md).

## Was ist drin?
| Ordner | Inhalt |
|---|---|
| `installer/` | Installer (Python, Fenster- und Textversion), Patch-Dateien, Build-Skripte |
| `firmware/` | Quelltext der neuen Firmware-Teile (USB-MIDI, Tasten → MIDI, MIDI → LEDs) und die Patch-Beschreibung |
| `djay/` | djay-Mapping und das Skript, das es erzeugt |
| `grafik/` | Belegungsbilder (deutsch und englisch) |

Die MIDI-Belegung steht in [`firmware/README.md`](firmware/README.md).

## Rechtliches: keine NI-Firmware in diesem Repo
Dieses Repository enthält **keine Firmware von Native Instruments**. Die Patch-Dateien (`*.z2patch`, `*.z2p51`, je unter
3 KB) enthalten nur Kopier-Anweisungen und die neu geschriebenen Bytes. Die Original-Firmware kommt immer aus dem
eigenen Gerät. Die Bridge-Firmware ist eigener Code. Bei Geräten mit Werks-Firmware 30 liest der Installer die
Firmware 42 aus der Datei von NIs Device Updater, die du selbst heruntergeladen hast, nur auf deinem Rechner; bei
Geräten mit Werks-Firmware 51 liest er die Werks-Firmware aus dem Gerät selbst.
Backups (`*.z2backup`) enthalten die Original-Firmware und dürfen **nicht** weitergegeben werden.
„Native Instruments“, „Traktor“ und „Kontrol“ sind Marken von Native Instruments, „djay“ von Algoriddim.

## Rückmeldungen
Fehler, Fragen und Testberichte bitte als **[Issue](../../issues)** melden. Hilfreich sind: Betriebssystem, Gerätemodell (iPad/iPhone/Android …),
App, und was genau passiert ist.

## Lizenz
Eigener Code und eigene Dokumente: [MIT](LICENSE).

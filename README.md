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

## Why this project?
I'm not a programmer or an IT specialist. I've been a DJ for many years and always loved my DJ gear, and it made me sad
that some devices simply can't be used anymore at some point. It's a real shame to watch good equipment gather dust until
it ends up in the bin.

That's how the idea for the **Re:Connect project** came about: breathing new life into old DJ and music hardware.
The Traktor Kontrol Z2 is the first device.

## Which download do I need?
Open NI's Device Updater and look at *Installed Firmware*:

| Installed firmware | Download | Status |
|---|---|---|
| **42** (last NI version) or an older Z2-Re:Connect | `Z2-ReConnect-0.9.0-beta2-Windows.zip` or `…-Mac.zip` | Windows tested, Mac experimental |
| **30** (factory firmware, update slot empty) | `Z2-ReConnect-0.9.0-beta2-Tester3-Windows.zip` + the file of NI's Device Updater in your Downloads folder | proven on one unit |
| **51** (later board "REV 8", Macronix flash chip) | `Z2-ReConnect-0.9.0-beta2-Tester3-Windows.zip` | **proven on one unit** (2.12.2026); an SPI programmer at hand is still recommended |
| other | – | refused, nothing is written |

All files are under **[Releases](../../releases)**. The djay mapping is a separate download:
`Z2-ReConnect-djay-Mapping-v8.zip`. Extract the tester package first: the EXE and `z2rc_bridge.z2bridge` must be side
by side. How the tester version works (intermediate "bridge" firmware, ways back) is described in
[`installer/LIESMICH.md`](installer/LIESMICH.md) and in the package itself.

> [!IMPORTANT]
> - **Never use NI's updater program on a firmware-51 unit:** its firmware 42 does not fit the later board.
> - **NI's hidden network mode** does not go together with Z2-Re:Connect. It is off as delivered; the tester version
>   checks it.
> - **A unit that hangs on the first tester version** (all LEDs on, shows up as "Z2 Re:Connect Bridge") cannot be
>   helped over USB: see the SPI rescue in [`rescue/`](rescue/). It brought one firmware-51 unit back so far.

**Audio settings in djay** (needed for DVS to work):

| Setting | Value |
|---|---|
| Mixer mode | Internal |
| Output | Traktor Kontrol Z2 ch 1-2 |
| Headphones | Traktor Kontrol Z2 ch 3-4 |
| DVS input deck 1 | Traktor Kontrol Z2 ch 3-4 |
| DVS input deck 2 | Traktor Kontrol Z2 ch 5-6 |

On the mixer, the two **TRAKTOR** buttons at the top (A and B) must be on, lit orange. Then switch DVS on with
**REL / INTL**.

**Requirements:** Z2 on its power supply, plugged directly into the computer via USB (no hub), Traktor closed. On
Windows, the NI driver for the Z2 must be installed.

The installer reads the firmware from your Z2 first, **always makes a backup** and only writes if the firmware matches
the expected version exactly. With the backup you can go back to the original firmware at any time. Start it with
`--lang en` or pick English on the first page.

Please report every test, also a successful one, as an **[issue](../../issues)**: operating system, device
(iPad/iPhone/Android …), app, what happened. After a tester run please attach `Z2-ReConnect-Bridge-Protokoll.txt` and
`Z2-ReConnect-Diagnose.txt` from `Documents\Z2-Firmware-Backup` (no serial number, no firmware inside).

## What's inside?
| Folder | Contents |
|---|---|
| `installer/` | Installer (Python, window and text version), patch files, tests, build scripts |
| `firmware/` | Source code of the new firmware parts, MIDI assignment ([`firmware/README.md`](firmware/README.md)) and technical notes ([`firmware/TECHNIK.md`](firmware/TECHNIK.md)), both in German |
| `djay/` | djay mapping, the script that generates it, and the control list |
| `grafik/` | Control overview images (German and English) |
| `rescue/` | SPI programmer rescue for units hanging on the first tester version |

## Legal: no NI firmware in this repository
This repository contains **no firmware from Native Instruments**. The patch files (`*.z2patch`, `*.z2p51`, each under
3 KB) only contain copy instructions and the newly written bytes. The original firmware always comes from your own
device, or for factory firmware 30 from NI's Device Updater file that you downloaded yourself, read on your computer
only. The bridge firmware is own code.
Backups (`*.z2backup`) and flash dumps contain the original firmware and must **not** be shared.
"Native Instruments", "Traktor" and "Kontrol" are trademarks of Native Instruments, "djay" of Algoriddim.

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

## Warum dieses Projekt?
Ich bin kein Programmierer und kein IT-Spezialist, sondern lege seit vielen Jahren als DJ auf. Meine DJ-Hardware fand ich
immer toll, und es hat mich traurig gemacht, dass man manche Geräte irgendwann einfach nicht mehr benutzen kann. Es ist
sehr schade, guten Geräten beim Verstauben zuzusehen, bis sie am Ende auf dem Müll landen.

So ist die Idee zum **Re:Connect-Projekt** entstanden: alter DJ- und Musik-Hardware neues Leben einhauchen.
Der Traktor Kontrol Z2 ist das erste Gerät.

## Welchen Download brauche ich?
NIs Device Updater öffnen und bei *Installed Firmware* nachsehen:

| Installierte Firmware | Download | Stand |
|---|---|---|
| **42** (letzte NI-Version) oder ältere Z2-Re:Connect | `Z2-ReConnect-0.9.0-beta2-Windows.zip` oder `…-Mac.zip` | Windows getestet, Mac experimentell |
| **30** (Werks-Firmware, Update-Platz leer) | `Z2-ReConnect-0.9.0-beta2-Tester3-Windows.zip` + die Datei von NIs Device Updater im Ordner Downloads | an einem Gerät erprobt |
| **51** (neuere Platine „REV 8“, Flash-Chip Macronix) | `Z2-ReConnect-0.9.0-beta2-Tester3-Windows.zip` | **an einem Gerät erprobt** (2.12.2026); ein SPI-Programmer zur Hand ist weiter empfohlen |
| andere | – | wird abgelehnt, es wird nichts geschrieben |

Alle Dateien liegen unter **[Releases](../../releases)**. Das djay-Mapping ist ein eigener Download:
`Z2-ReConnect-djay-Mapping-v8.zip`. Das Tester-Paket zuerst entpacken: Die EXE und `z2rc_bridge.z2bridge` müssen
nebeneinander liegen. Wie die Tester-Version arbeitet (Zwischenschritt mit „Bridge“-Firmware, Rückwege), steht in
[`installer/LIESMICH.md`](installer/LIESMICH.md) und im Paket selbst.

> [!IMPORTANT]
> - **Auf einem 51-Gerät nie NIs Updater-Programm benutzen:** Seine Firmware 42 passt nicht zur neueren Platine.
> - **NIs versteckter Netzwerk-Modus** verträgt sich nicht mit Z2-Re:Connect. Im Auslieferungszustand ist er aus; die
>   Tester-Version prüft das.
> - **Ein Gerät, das auf der ersten Tester-Version hängt** (alle LEDs an, meldet sich als „Z2 Re:Connect Bridge“), ist
>   über USB nicht zu retten: siehe die SPI-Rettung in [`rescue/`](rescue/). Sie hat bisher ein 51-Gerät
>   zurückgeholt.

**Audio-Einstellungen in djay** (nötig, damit DVS funktioniert):

| Einstellung | Wert |
|---|---|
| Mixer-Modus | Intern |
| Ausgabe | Traktor Kontrol Z2 Kanal 1-2 |
| Kopfhörer | Traktor Kontrol Z2 Kanal 3-4 |
| DVS-Eingang Deck 1 | Traktor Kontrol Z2 Kanal 3-4 |
| DVS-Eingang Deck 2 | Traktor Kontrol Z2 Kanal 5-6 |

Am Mischpult müssen die beiden oberen **TRAKTOR**-Tasten (A und B) eingeschaltet sein und orange leuchten. Danach
DVS mit **REL / INTL** einschalten.

**Voraussetzungen:** Z2 am Netzteil, per USB direkt am Rechner (kein Hub), Traktor geschlossen. Unter Windows muss der
NI-Treiber für den Z2 installiert sein.

Der Installer liest zuerst die Firmware aus deinem Z2, **legt immer ein Backup an** und schreibt nur, wenn die
Firmware exakt der erwarteten Version entspricht. Mit dem Backup kommst du jederzeit zur Original-Firmware zurück.

Bitte melde jeden Test, auch einen erfolgreichen, als **[Issue](../../issues)**: Betriebssystem, Gerät
(iPad/iPhone/Android …), App, was passiert ist. Nach einem Tester-Lauf bitte `Z2-ReConnect-Bridge-Protokoll.txt` und
`Z2-ReConnect-Diagnose.txt` aus `Dokumente\Z2-Firmware-Backup` anhängen (ohne Seriennummer, ohne Firmware).

## Was ist drin?
| Ordner | Inhalt |
|---|---|
| `installer/` | Installer (Python, Fenster- und Textversion), Patch-Dateien, Tests, Build-Skripte |
| `firmware/` | Quelltext der neuen Firmware-Teile, MIDI-Belegung ([`firmware/README.md`](firmware/README.md)) und Technik ([`firmware/TECHNIK.md`](firmware/TECHNIK.md)) |
| `djay/` | djay-Mapping, das Skript, das es erzeugt, und die Belegungsliste |
| `grafik/` | Belegungsbilder (deutsch und englisch) |
| `rescue/` | Rettung mit SPI-Programmer für Geräte, die auf der ersten Tester-Version hängen |

## Rechtliches: keine NI-Firmware in diesem Repo
Dieses Repository enthält **keine Firmware von Native Instruments**. Die Patch-Dateien (`*.z2patch`, `*.z2p51`, je unter
3 KB) enthalten nur Kopier-Anweisungen und die neu geschriebenen Bytes. Die Original-Firmware kommt immer aus dem
eigenen Gerät oder, bei Werks-Firmware 30, aus der selbst heruntergeladenen Datei von NIs Device Updater, gelesen nur
auf deinem Rechner. Die Bridge-Firmware ist eigener Code.
Backups (`*.z2backup`) und Flash-Dumps enthalten die Original-Firmware und dürfen **nicht** weitergegeben werden.
„Native Instruments“, „Traktor“ und „Kontrol“ sind Marken von Native Instruments, „djay“ von Algoriddim.

## Lizenz
Eigener Code und eigene Dokumente: [MIT](LICENSE).

<h1 align="center">Re:Connect</h1>

<p align="center">
  <img src="grafik/re_connect_intro.gif" alt="Z2 Re:Connect animation" width="400">
</p>

## Z2-Re:Connect

**Use the Native Instruments Traktor Kontrol Z2 without drivers on iPad and iPhone, and as a standard USB device
probably also on Android, Mac and Linux: audio and USB-MIDI.**
For example with djay Pro (4 decks, DVS), with four pad layers per deck, cue colours on the pads and level meters.
**New: the Z2 now also controls the new features of djay 6** (Pre-Trigger, sections / TrackSense, Phrase Sync, Magic
Cue Points, Crossfader FX) with the djay mapping version 10.

| Device | Status |
|---|---|
| iPad, iPhone (djay Pro) | **tested** |
| Mac (djay Pro) | **works** (reported by a tester), no matter whether the firmware was installed with Windows or Mac. With NI's Z2 software installed, see the Mac notes below. |
| Android, Linux | should work: the Z2 then reports itself as a standard USB device (USB Audio Class 2.0 + USB-MIDI). **Not tested yet.** On some Android devices only stereo may reach the apps; the device must support USB host (OTG). Feedback welcome. |

*[Deutsche Version weiter unten](#deutsch)*

## Is this for you?
> **Happy with your Z2 in Traktor? Then simply leave it as it is and don't install this firmware.**
> The main goal of this project is using the Z2 with **iOS (iPad / iPhone) and djay**. Everything else, including
> Traktor on the computer, comes second.

![Now with djay 6: controls in djay](grafik/z2_djay_mapping_en.png)

![Four layers per pad row plus FLUX](grafik/z2_ebenen_en.png)

![Quick start in 3 steps](grafik/z2_schnellstart_en.png)

> **Private hobby project with no commercial background. Not a product of Native Instruments or Algoriddim.
> Use at your own risk, without any warranty.** Current version: **0.9.0 Beta 5**, a public test run.
> New in Beta 5: headphones in DVS mode. While a TRAKTOR button is on, the Z2 only outputs djay's headphone signal and
> no longer adds the master itself (until now the master was in the headphones twice and very loud at 12 o'clock).
> CUE MIX then controls djay's headphone mix (mapping version 10, needs Beta 5).
> A Z2 running Beta 2, 3 or 4 is simply updated with the new installer.

## Why this project?
I'm not a programmer or an IT specialist. I've been a DJ for many years and always loved my DJ gear, and it made me sad
that some devices simply can't be used anymore at some point. It's a real shame to watch good equipment gather dust until
it ends up in the bin.

That's how the idea for the **Re:Connect project** came about: breathing new life into old DJ and music hardware.
The Traktor Kontrol Z2 is the first device.

## Download
Under **[Releases](../../releases)**: `Z2-ReConnect-0.9.0-beta5-Windows.zip` or `…-Mac.zip`, plus the djay mapping
`Z2-ReConnect-djay-Mapping-v10.zip`. The installer finds out by itself which firmware your Z2 has (its check writes
nothing):

| Firmware in the Z2 | Windows | Mac |
|---|---|---|
| **42** (last NI version) or an older Z2-Re:Connect | tested | experimental |
| **51** (factory firmware of the later board "REV 8") | proven on several units | not possible, please use Windows |
| **30** (factory firmware of early units) | proven; needs the file of NI's Device Updater (1.2.0 or 1.7.0) in your Downloads folder | not possible, please use Windows |
| other | refused, nothing is written | refused |

> [!NOTE]
> **This table is only about the installer, i.e. the computer you install with, not about where the Z2 works
> afterwards.** The firmware is stored in the Z2 itself. A Z2 installed with Windows works on a Mac, iPad and iPhone
> exactly the same as one installed with the Mac installer. If your Z2 has firmware 51 or 30 and you only use a Mac,
> borrow a Windows PC once for the installation, then use the Z2 on your Mac.

On factory firmware 51 and 30 the installer first writes a small **bridge firmware** (own code) into the update slot and
then Z2-Re:Connect through it. The factory firmware is never touched. On 51 it builds Z2-Re:Connect from the factory
firmware of your own unit; NI's Device Updater is not needed. Details: [`installer/LIESMICH.md`](installer/LIESMICH.md).

> [!IMPORTANT]
> - **Never use NI's updater program on a firmware-51 unit:** its firmware 42 does not fit the later board.
> - **NI's hidden network mode** does not go together with Z2-Re:Connect. It is off as delivered; the installer checks
>   it before writing.
> - **If a unit hangs on the bridge** (all LEDs on, shows up as "Z2 Re:Connect Bridge"): switch it off and on four
>   times. If that does not help, see the SPI programmer rescue in [`rescue/`](rescue/).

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

**djay on a Mac (or PC) with NI's Z2 software installed**, e.g. because you still use Traktor there:
- **The Z2 shows up twice as a MIDI device.** One is the USB-MIDI device of Z2-Re:Connect (built into the firmware,
  MIDI channel 1); the djay mapping belongs to this one. The other comes from NI's driver / Controller Editor on the
  computer. In djay, use the mapping only on "Traktor Kontrol Z2" and leave "Traktor Kontrol Z2 MIDI" without a
  mapping. The right one: all knobs and EQs work and the pads show the cue colours.
- **LEDs flash or light up orange**: that is NI's Controller Editor switching the LEDs. Import the template from
  [`djay/controller-editor/`](djay/controller-editor/), Traktor is not affected.
- Without NI's Z2 software (or on iPad/iPhone) there is only one device and no LED conflict.

**Requirements:** Z2 on its power supply, plugged directly into the computer via USB (no hub), Traktor closed. On
Windows, the NI driver for the Z2 must be installed.

The installer checks the firmware in your Z2 first and only writes if it matches the expected version exactly. Start it
with `--lang en` or pick English on the first page.

**Going back to the original firmware:**
- **Z2 with NI firmware 42:** the installer makes a backup before the first install. With it you can go back to the
  original firmware. Keep that file.
- **Z2 with factory firmware 30 or 51:** the installer has **no way back to the original firmware yet** and cannot make a
  backup of it. The factory firmware itself stays untouched in the Z2.

Please report every test, also a successful one, as an **[issue](../../issues)**: operating system, device
(iPad/iPhone/Android …), app, what happened. After an install through the bridge please attach `Z2-ReConnect-Bridge-Protokoll.txt` and
`Z2-ReConnect-Diagnose.txt` from `Documents\Z2-Firmware-Backup` (no serial number, no firmware inside).

## What's inside?
| Folder | Contents |
|---|---|
| `installer/` | Installer (Python, window and text version), patch files, tests, build scripts |
| `firmware/` | Source code of the new firmware parts, MIDI assignment ([`firmware/README.md`](firmware/README.md)) and technical notes ([`firmware/TECHNIK.md`](firmware/TECHNIK.md)), both in German |
| `djay/` | djay mapping, the script that generates it, and the control list; `controller-editor/`: template against LED conflicts when NI's software is installed next to djay |
| `grafik/` | Images: controls, pad guide and quick start (German and English) |
| `rescue/` | SPI programmer rescue for units hanging on the bridge |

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
**Neu: Der Z2 steuert jetzt auch die neuen Funktionen von djay 6** (Pre-Trigger, Abschnitte / TrackSense, Phrase Sync,
Magic Cue Points, Crossfader FX) mit dem djay-Mapping Version 10.

| Gerät | Stand |
|---|---|
| iPad, iPhone (djay Pro) | **getestet** |
| Mac (djay Pro) | **funktioniert** (Rückmeldung eines Testers), egal ob die Firmware mit Windows oder Mac installiert wurde. Mit installierter NI-Software für den Z2: siehe Mac-Hinweise unten. |
| Android, Linux | sollte gehen: Der Z2 meldet sich dann als Standard-USB-Gerät (USB Audio Class 2.0 + USB-MIDI). **Noch nicht getestet.** Bei manchen Android-Geräten kommt eventuell nur Stereo bei den Apps an; das Gerät muss USB-Host (OTG) können. Rückmeldungen erwünscht. |

## Ist das etwas für dich?
> **Du bist mit deinem Z2 und Traktor zufrieden? Dann lass ihn einfach so, wie er ist, und installiere diese Firmware nicht.**
> Hauptziel dieses Projekts ist es, den Z2 mit **iOS (iPad / iPhone) und djay** zu benutzen. Alles andere, auch Traktor
> am Computer, ist zweitrangig.

![Jetzt mit djay 6: Belegung in djay](grafik/z2_djay_mapping.png)

![Vier Ebenen pro Pad-Reihe plus FLUX](grafik/z2_ebenen.png)

![Schnellstart in 3 Schritten](grafik/z2_schnellstart.png)

> **Privates Hobby-Projekt ohne kommerziellen Hintergrund. Kein Produkt von Native Instruments oder Algoriddim.
> Benutzung auf eigene Gefahr, ohne jede Gewähr.** Aktueller Stand: **0.9.0 Beta 5**, ein öffentlicher Testlauf.
> Neu in Beta 5: Kopfhörer im DVS-Betrieb. Ist eine TRAKTOR-Taste an, gibt der Z2 nur noch djays Kopfhörersignal aus und
> mischt den Master nicht mehr selbst dazu (bisher war der Master doppelt im Kopfhörer und schon auf 12 Uhr sehr laut).
> CUE MIX steuert dann djays Kopfhörer-Mix (Mapping Version 10, braucht Beta 5).
> Ein Z2 mit Beta 2, 3 oder 4 wird mit dem neuen Installer einfach aktualisiert.

## Warum dieses Projekt?
Ich bin kein Programmierer und kein IT-Spezialist, sondern lege seit vielen Jahren als DJ auf. Meine DJ-Hardware fand ich
immer toll, und es hat mich traurig gemacht, dass man manche Geräte irgendwann einfach nicht mehr benutzen kann. Es ist
sehr schade, guten Geräten beim Verstauben zuzusehen, bis sie am Ende auf dem Müll landen.

So ist die Idee zum **Re:Connect-Projekt** entstanden: alter DJ- und Musik-Hardware neues Leben einhauchen.
Der Traktor Kontrol Z2 ist das erste Gerät.

## Download
Unter **[Releases](../../releases)**: `Z2-ReConnect-0.9.0-beta5-Windows.zip` oder `…-Mac.zip`, dazu das djay-Mapping
`Z2-ReConnect-djay-Mapping-v10.zip`. Welche Firmware dein Z2 hat, erkennt der Installer selbst (seine Prüfung schreibt
nichts):

| Firmware im Z2 | Windows | Mac |
|---|---|---|
| **42** (letzte NI-Version) oder ältere Z2-Re:Connect | getestet | experimentell |
| **51** (Werks-Firmware der neueren Platine „REV 8“) | an mehreren Geräten erprobt | nicht möglich, bitte Windows benutzen |
| **30** (Werks-Firmware früher Geräte) | erprobt; braucht die Datei von NIs Device Updater (1.2.0 oder 1.7.0) im Ordner Downloads | nicht möglich, bitte Windows benutzen |
| andere | wird abgelehnt, es wird nichts geschrieben | wird abgelehnt |

> [!NOTE]
> **Diese Tabelle betrifft nur den Installer, also den Rechner, mit dem du installierst, und nicht, wo der Z2 danach
> läuft.** Die Firmware steckt im Z2 selbst. Ein mit Windows installierter Z2 funktioniert am Mac, iPad und iPhone genauso
> wie einer, der mit dem Mac-Installer installiert wurde. Hat dein Z2 Firmware 51 oder 30 und du nutzt nur einen Mac,
> leih dir für die Installation einmal einen Windows-PC und nutze den Z2 danach an deinem Mac.

Bei Werks-Firmware 51 und 30 schreibt der Installer zuerst eine kleine **Bridge-Firmware** (eigener Code) in den
Update-Platz und darüber dann Z2-Re:Connect. Die Werks-Firmware wird nie angefasst. Bei 51 baut er Z2-Re:Connect aus
der Werks-Firmware deines eigenen Geräts; NIs Device Updater wird nicht gebraucht. Einzelheiten:
[`installer/LIESMICH.md`](installer/LIESMICH.md).

> [!IMPORTANT]
> - **Auf einem 51-Gerät nie NIs Updater-Programm benutzen:** Seine Firmware 42 passt nicht zur neueren Platine.
> - **NIs versteckter Netzwerk-Modus** verträgt sich nicht mit Z2-Re:Connect. Im Auslieferungszustand ist er aus; der
>   Installer prüft das vor dem Schreiben.
> - **Hängt ein Gerät auf der Bridge** (alle LEDs an, meldet sich als „Z2 Re:Connect Bridge“): viermal aus- und
>   einschalten. Hilft das nicht, siehe die Rettung mit SPI-Programmer in [`rescue/`](rescue/).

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

**djay am Mac (oder PC) mit installierter NI-Software für den Z2**, z. B. weil dort noch Traktor läuft:
- **Der Z2 erscheint zweimal als MIDI-Gerät.** Eines ist das USB-MIDI-Gerät von Z2-Re:Connect (in der Firmware,
  MIDI-Kanal 1); dafür ist das djay-Mapping. Das andere kommt von NIs Treiber / Controller Editor am Computer. In djay
  das Mapping nur bei „Traktor Kontrol Z2“ nutzen und „Traktor Kontrol Z2 MIDI“ ohne Mapping lassen. Am richtigen
  funktionieren alle Regler und EQs, und die Pads zeigen die Cue-Farben.
- **LEDs blinken oder leuchten orange:** Das ist NIs Controller Editor, der die LEDs schaltet. Die Vorlage aus
  [`djay/controller-editor/`](djay/controller-editor/) importieren; Traktor ist davon nicht betroffen.
- Ohne NIs Z2-Software (und am iPad/iPhone) gibt es nur ein Gerät und keinen LED-Konflikt.

**Voraussetzungen:** Z2 am Netzteil, per USB direkt am Rechner (kein Hub), Traktor geschlossen. Unter Windows muss der
NI-Treiber für den Z2 installiert sein.

Der Installer prüft zuerst die Firmware in deinem Z2 und schreibt nur, wenn sie exakt der erwarteten Version entspricht.

**Zurück zur Original-Firmware:**
- **Z2 mit NI-Firmware 42:** Der Installer legt vor der ersten Installation ein Backup an. Damit kommst du zur
  Original-Firmware zurück. Bewahre die Datei auf.
- **Z2 mit Werks-Firmware 30 oder 51:** Der Installer hat **noch keinen Rückweg zur Original-Firmware** und kann davon kein
  Backup anlegen. Die Werks-Firmware selbst bleibt unverändert im Z2.

Bitte melde jeden Test, auch einen erfolgreichen, als **[Issue](../../issues)**: Betriebssystem, Gerät
(iPad/iPhone/Android …), App, was passiert ist. Nach einer Installation über die Bridge bitte `Z2-ReConnect-Bridge-Protokoll.txt` und
`Z2-ReConnect-Diagnose.txt` aus `Dokumente\Z2-Firmware-Backup` anhängen (ohne Seriennummer, ohne Firmware).

## Was ist drin?
| Ordner | Inhalt |
|---|---|
| `installer/` | Installer (Python, Fenster- und Textversion), Patch-Dateien, Tests, Build-Skripte |
| `firmware/` | Quelltext der neuen Firmware-Teile, MIDI-Belegung ([`firmware/README.md`](firmware/README.md)) und Technik ([`firmware/TECHNIK.md`](firmware/TECHNIK.md)) |
| `djay/` | djay-Mapping, das Skript, das es erzeugt, und die Belegungsliste; `controller-editor/`: Vorlage gegen LED-Konflikte, wenn neben djay NIs Software installiert ist |
| `grafik/` | Bilder: Belegung, Pad-Anleitung und Schnellstart (deutsch und englisch) |
| `rescue/` | Rettung mit SPI-Programmer für Geräte, die auf der Bridge hängen |

## Rechtliches: keine NI-Firmware in diesem Repo
Dieses Repository enthält **keine Firmware von Native Instruments**. Die Patch-Dateien (`*.z2patch`, `*.z2p51`, je unter
3 KB) enthalten nur Kopier-Anweisungen und die neu geschriebenen Bytes. Die Original-Firmware kommt immer aus dem
eigenen Gerät oder, bei Werks-Firmware 30, aus der selbst heruntergeladenen Datei von NIs Device Updater, gelesen nur
auf deinem Rechner. Die Bridge-Firmware ist eigener Code.
Backups (`*.z2backup`) und Flash-Dumps enthalten die Original-Firmware und dürfen **nicht** weitergegeben werden.
„Native Instruments“, „Traktor“ und „Kontrol“ sind Marken von Native Instruments, „djay“ von Algoriddim.

## Lizenz
Eigener Code und eigene Dokumente: [MIT](LICENSE).

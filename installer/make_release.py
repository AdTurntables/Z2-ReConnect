"""Packt die Veroeffentlichung 0.9.0 Beta 5 nach release/ (vorher build_windows.ps1 und make_mac_app.py ausfuehren):

  Z2-ReConnect-0.9.0-beta5-Windows.zip   Installer-EXE (mit Bridge), Schnellstart und Anleitung Pad-Ebenen (DE/EN), Kurzanleitung, Lizenzen
  Z2-ReConnect-0.9.0-beta5-Mac.zip       Kopie aus dist_mac/ (App, Anleitung Pad-Ebenen, Kurzanleitung)
  Z2-ReConnect-djay-Mapping-v10.zip       djay-Mapping, Belegungsbild (DE/EN), Schnellstart und Anleitung Pad-Ebenen (DE/EN), Kurzanleitung
"""
import os, shutil, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
G = "../grafik/"
DATE = (2026, 12, 3, 0, 0, 0)
OUT = "release"

WIN_README = """Z² Re:Connect 0.9.0 Beta 5 – Windows
====================================

DEUTSCH
Neu in Beta 5: Kopfhörer im DVS-Betrieb. Ist eine TRAKTOR-Taste an, gibt der Z2 nur noch djays Kopfhörersignal aus
und mischt den Master nicht mehr selbst dazu (bisher war der Master doppelt im Kopfhörer und schon auf 12 Uhr sehr
laut). CUE MIX steuert dann djays Kopfhörer-Mix (djay-Mapping Version 10).
Ein Z2 mit Beta 2, 3 oder 4 wird einfach aktualisiert (gleicher Ablauf).

1. Z2 mit Netzteil per USB anschließen und einschalten. Der NI-Treiber für den Z2 muss installiert sein.
   NIs Device Updater und Traktor geschlossen lassen.
2. "Z2-ReConnect-Installer.exe" starten und den Schritten folgen. Vor dem Schreiben wird automatisch ein Backup
   der aktuellen Firmware im Ordner Dokumente\\Z2-Firmware-Backup gespeichert.
   Der Installer erkennt selbst, welche Firmware im Z2 ist:
   - Firmware 42: direkter Weg.
   - Werks-Firmware 51 (neuere Platine "REV 8"): Zwischenschritt über eine kleine Bridge-Firmware. Der Installer
     liest die Werks-Firmware aus deinem Gerät und baut daraus Z² Re:Connect. NIs Updater wird nicht gebraucht.
     Auf diesen Geräten NIE NIs Updater-Programm benutzen.
   - Werks-Firmware 30: ebenfalls über die Bridge. Dafür bei Native Instruments den "Device Updater" (1.2.0 oder
     1.7.0) herunterladen und die ZIP-Datei im Ordner Downloads lassen; der Installer liest daraus nur auf deinem
     Rechner die Firmware 42.
   Den Z2 während des Schreibens eingeschaltet und angeschlossen lassen.
3. Das passende djay-Mapping (Version 10) gibt es als eigenes Paket "Z2-ReConnect-djay-Mapping".
4. "Schnellstart.png" zeigt alles in 3 Schritten, "Anleitung Pad-Ebenen.png" die Pads und FLUX.
Falls etwas schiefgeht: https://github.com/AdTurntables/Z2-ReConnect (Rettung im Ordner rescue).

ENGLISH
New in Beta 5: headphones in DVS mode. While a TRAKTOR button is on, the Z2 only outputs djay's headphone signal
and no longer adds the master itself (until now the master was in the headphones twice and very loud at 12 o'clock).
CUE MIX then controls djay's headphone mix (djay mapping version 10).
A Z2 running Beta 2, 3 or 4 is simply updated (same steps).

1. Connect the Z2 (with power supply) via USB and switch it on. The NI driver for the Z2 must be installed.
   Keep NI's Device Updater and Traktor closed.
2. Start "Z2-ReConnect-Installer.exe" and follow the steps. Before anything is written, a backup of the current
   firmware is saved automatically in Documents\\Z2-Firmware-Backup.
   The installer detects which firmware the Z2 has:
   - Firmware 42: direct path.
   - Factory firmware 51 (later board "REV 8"): intermediate step through a small bridge firmware. The installer
     reads the factory firmware from your unit and builds Z² Re:Connect from it. NI's updater is not needed.
     NEVER use NI's updater program on these units.
   - Factory firmware 30: also through the bridge. For this, download NI's "Device Updater" (1.2.0 or 1.7.0) and
     leave the ZIP file in your Downloads folder; the installer reads firmware 42 from it, on your computer only.
   Keep the Z2 switched on and connected while writing.
3. The matching djay mapping (version 10) comes as a separate package, "Z2-ReConnect-djay-Mapping".
4. "Quick start.png" shows everything in 3 steps, "Guide pad layers.png" the pads and FLUX.
If something goes wrong: https://github.com/AdTurntables/Z2-ReConnect (rescue folder).

Private hobby project, not affiliated with Native Instruments or Algoriddim, no warranty. Use at your own risk.
THIRD_PARTY_NOTICES.txt: licences of the XMOS libraries inside the bridge firmware.
"""

DJAY_README = """Z² Re:Connect – djay Pro Mapping Version 10
============================================

DEUTSCH
Braucht einen Z2 mit der Firmware Z² Re:Connect 0.9.0 Beta 5 oder neuer und djay 6.
Mit älterer Firmware (Beta 2 bis 4) bitte Mapping Version 9 nehmen (im Release von Beta 4).
1. "Traktor Kontrol Z2.djayMidiMapping" aufs iPad kopieren (z. B. über die Dateien-App) und in djay öffnen bzw.
   unter Einstellungen -> MIDI importieren. Ein älteres Z2-Mapping vorher entfernen.
2. Audio-Einstellungen in djay (nötig, damit DVS funktioniert):
   - Mixer-Modus: Intern
   - Ausgabe: Traktor Kontrol Z2 Kanal 1-2
   - Kopfhörer: Traktor Kontrol Z2 Kanal 3-4
   - DVS-Eingang Deck 1: Traktor Kontrol Z2 Kanal 3-4, Deck 2: Traktor Kontrol Z2 Kanal 5-6
   Am Mischpult die beiden oberen TRAKTOR-Tasten (A und B) einschalten, sie leuchten dann orange.
   Danach DVS mit REL / INTL einschalten.
3. Schnellstart: "Schnellstart.png". Belegung: "Belegung djay.png". Pads und FLUX: "Anleitung Pad-Ebenen.png".
Neu in Version 10: CUE MIX steuert djays Kopfhörer-Mix (Cue / Master). Bei eingeschalteter TRAKTOR-Taste gibt der Z2
ab Beta 5 nur djays Kopfhörersignal aus, es wird also nichts doppelt gemischt. PHONES, MASTER und BOOTH regelt weiter
nur der Z2 selbst.
Seit Version 9 (braucht djay 6): FLUX gehalten schaltet je Deck eine Pre-Trigger-Ebene für die Pads (Pre-Trigger Cue,
Neural-Mix-Spuren per Pre-Trigger, Pre-Align), Ebene 4 mit Abschnitten (TrackSense) und Phrase Sync, SHIFT+FLUX = Slip,
SHIFT+SNAP Automix, SHIFT+QUANT Crossfader FX, SHIFT+SETTINGS Transition Now, SHIFT+REL/INTL Filter FX.
Mit djay 5 laufen die bisherigen Funktionen weiter, die neuen nicht. Version 8: Cue-Farben, Pegelanzeigen A/B.
Am Computer mit installierter NI-Software für den Z2 erscheint der Z2 zweimal als MIDI-Gerät: das Mapping nur bei
"Traktor Kontrol Z2" nutzen, nicht bei "Traktor Kontrol Z2 MIDI" (dort kein Mapping).
Nur wenn am Computer neben djay NIs Z2-Software (Controller Editor) installiert ist und die LEDs orange blinken:
"DJ Pro Clean Off.nckz2" im Controller Editor importieren (File -> Import...) und für den Z2 auswählen.

ENGLISH
Needs a Z2 running the Z² Re:Connect firmware 0.9.0 Beta 5 or newer, and djay 6.
With older firmware (Beta 2 to 4) please use mapping version 9 (in the Beta 4 release).
1. Copy "Traktor Kontrol Z2.djayMidiMapping" to the iPad (e.g. with the Files app) and open it in djay or
   import it under Settings -> MIDI. Remove an older Z2 mapping first.
2. Audio settings in djay (needed for DVS to work):
   - Mixer mode: Internal
   - Output: Traktor Kontrol Z2 ch 1-2
   - Headphones: Traktor Kontrol Z2 ch 3-4
   - DVS input deck 1: Traktor Kontrol Z2 ch 3-4, deck 2: Traktor Kontrol Z2 ch 5-6
   On the mixer, switch on the two TRAKTOR buttons at the top (A and B); they then light orange.
   Then switch DVS on with REL / INTL.
3. Quick start: "Quick start.png". Controls: "Controls djay.png". Pads and FLUX: "Guide pad layers.png".
New in version 10: CUE MIX controls djay's headphone mix (cue / master). While a TRAKTOR button is on, the Z2 with
Beta 5 or newer only outputs djay's headphone signal, so nothing is mixed twice. PHONES, MASTER and BOOTH are still
controlled by the Z2 itself only.
Since version 9 (needs djay 6): holding FLUX switches a pre-trigger layer for the pads per deck (pre-trigger cue,
Neural Mix stems via pre-trigger, pre-align), layer 4 with sections (TrackSense) and Phrase Sync, SHIFT+FLUX = slip,
SHIFT+SNAP Automix, SHIFT+QUANT Crossfader FX, SHIFT+SETTINGS Transition Now, SHIFT+REL/INTL Filter FX.
With djay 5 the previous functions keep working, the new ones don't. Version 8: cue colours, level meters A/B.
On a computer with NI's Z2 software installed, the Z2 shows up twice as a MIDI device: use the mapping only on
"Traktor Kontrol Z2", not on "Traktor Kontrol Z2 MIDI" (no mapping there).
Only if NI's Z2 software (Controller Editor) is installed on the computer next to djay and the LEDs flash orange:
import "DJ Pro Clean Off.nckz2" in the Controller Editor (File -> Import...) and select it for the Z2.

Unofficial community project, not affiliated with Native Instruments or Algoriddim, no warranty.
"""


def add(z, path, data):
    info = zipfile.ZipInfo(path, date_time=DATE)
    info.external_attr = 0o100644 << 16
    info.create_system = 3
    info.compress_type = zipfile.ZIP_DEFLATED
    z.writestr(info, data, compresslevel=9)


def pack(name, items):
    out = os.path.join(OUT, name + ".zip")
    with zipfile.ZipFile(out, "w") as z:
        for src, dst in items:
            add(z, name + "/" + dst, src if isinstance(src, bytes) else open(src, "rb").read())
    print(out, os.path.getsize(out) // 1024, "KB,", len(items), "Dateien")


os.makedirs(OUT, exist_ok=True)
GUIDES = [(G + "z2_schnellstart.png", "Schnellstart.png"), (G + "z2_schnellstart_en.png", "Quick start.png"),
          (G + "z2_ebenen.png", "Anleitung Pad-Ebenen.png"), (G + "z2_ebenen_en.png", "Guide pad layers.png")]
pack("Z2-ReConnect-0.9.0-beta5-Windows",
     [("dist_win/Z2-ReConnect-Installer.exe", "Z2-ReConnect-Installer.exe")] + GUIDES +
     [(WIN_README.replace("\n", "\r\n").encode("utf-8-sig"), "LIES MICH - READ ME.txt"),
      ("../rescue/THIRD_PARTY_NOTICES.txt" if os.path.isfile("../rescue/THIRD_PARTY_NOTICES.txt")
       else "../Z2-ReConnect-GitHub/rescue/THIRD_PARTY_NOTICES.txt", "THIRD_PARTY_NOTICES.txt")])
shutil.copyfile("dist_mac/Z2-ReConnect-0.9.0-beta5-Mac.zip", os.path.join(OUT, "Z2-ReConnect-0.9.0-beta5-Mac.zip"))
print(os.path.join(OUT, "Z2-ReConnect-0.9.0-beta5-Mac.zip"), "kopiert")
pack("Z2-ReConnect-djay-Mapping-v10",
     [("../djay/Traktor Kontrol Z2.djayMidiMapping", "Traktor Kontrol Z2.djayMidiMapping"),
      ("../djay/controller-editor/DJ Pro Clean Off.nckz2", "DJ Pro Clean Off.nckz2"),
      (G + "z2_djay_mapping.png", "Belegung djay.png"), (G + "z2_djay_mapping_en.png", "Controls djay.png")] + GUIDES +
     [(DJAY_README.replace("\n", "\r\n").encode("utf-8-sig"), "LIES MICH - READ ME.txt")])

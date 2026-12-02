"""Packs the TESTER package of the installer with the bridge (intermediate step) into release/:

  Z2-ReConnect-0.9.0-beta2-Tester-Windows.zip
      Z2-ReConnect-Installer.exe      (dist_win, built by build_windows.ps1 from the current sources)
      z2rc_bridge.z2bridge            (the bridge firmware, sha256 must equal z2_installer.BRIDGE_SHA256)
      LIESMICH-TESTER.txt             (DE/EN: what it does, risks, way back, what to send)
      THIRD_PARTY_NOTICES.txt         (XMOS sc_flash + sc_xud licences, used inside the bridge)

Only these files, explicitly listed (no glob): never firmware dumps, backups, NI firmware or diagnosis files.
Windows only (the bridge path is not tested with libusb on macOS/Linux yet).
"""
import hashlib, os, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import z2_installer as zi

BR = os.path.join(HERE, "..", "firmware", "newfw", "bridge")       # development tree
if not os.path.isdir(BR):
    BR = os.path.join(HERE, "..", "firmware", "bridge")           # public repository layout
SRC_BRIDGE = os.path.join(BR, "image", "z2rc_bridge_dfu.bin")
EXE = os.path.join(HERE, "dist_win", "Z2-ReConnect-Installer.exe")
OUT = os.path.join(HERE, "release", "Z2-ReConnect-0.9.0-beta2-Tester3-Windows.zip")   # Tester 1: Bridge v1; Tester 2: 42er-Variante auch fuer 51
DATE = (2026, 12, 2, 0, 0, 0)

README = """Z² Re:Connect 0.9.0 Beta 2 – TESTER-Version 3 mit Zwischenschritt (Windows)
============================================================================

DEUTSCH
Für wen: Z2, bei denen der normale Installer meldet, dass keine Firmware 42 im Speicher ist
(NIs Device Updater sagt dann "aktuell" und bietet nichts an).

Neu in Tester 3 (02.12.2026) – betrifft Geräte mit Werks-Firmware 51:
- Für diese Geräte gibt es jetzt eine eigene Fassung von Z² Re:Connect, die auf ihrer Werks-Firmware 51
  aufbaut statt auf der Firmware 42. Grund: Die Firmware 42 passt nicht zur neueren Platine (sie kennt
  die Ablage der Einstellungen auf deren Flash-Chip nicht). Tester 2 bitte auf diesen Geräten NICHT
  mehr benutzen.
- Der Installer liest die Werks-Firmware über die Bridge aus DEINEM Gerät, baut daraus die neue Firmware
  und schreibt sie. NIs Device Updater wird bei diesen Geräten gar nicht mehr gebraucht.
- Für Geräte mit Werks-Firmware 30 ändert sich nichts gegenüber Tester 2.

Vorbereitung:
1. Diese ZIP-Datei in einen Ordner ENTPACKEN. "Z2-ReConnect-Installer.exe" und "z2rc_bridge.z2bridge"
   müssen nebeneinander liegen.
2. Nur bei Werks-Firmware 30: bei Native Instruments "Device Updater" herunterladen (getestet: 1.2.0
   und 1.7.0) und die ZIP-Datei im Ordner Downloads lassen. Der Installer liest daraus die Firmware 42,
   nur auf deinem Rechner. Findet er die Datei nicht, fragt er danach.
3. NIs Device Updater und Traktor geschlossen lassen.

Was passiert:
1. Der Installer prüft den Z2 (nur lesend) und zeigt, welcher Weg für dein Gerät gilt.
2. Er schreibt eine kleine Bridge-Firmware (eigener Code, ohne Audio/MIDI) in den Update-Platz.
   Die Werks-Firmware wird dabei nie beschrieben.
3. Werks-Firmware 51: Er liest die Werks-Firmware zweimal über die Bridge und vergleicht sie mit der
   bekannten Version 51. Passt sie nicht, schreibt er nichts weiter und schaltet die Bridge wieder ab.
4. Er schreibt über die Bridge Z² Re:Connect, startet den Z2 neu und liest zur Kontrolle zurück.
   Den Z2 währenddessen eingeschaltet und angeschlossen lassen.

Stand der Tests:
- Werks-Firmware 30 (Flash-Chip Atmel): der ganze Weg ist an einem Gerät erprobt.
- Werks-Firmware 51 (neuere Platine "REV 8", Flash-Chip Macronix): NOCH AUF KEINEM GERÄT GELAUFEN.
  Die neue Firmware ist am Rechner gebaut und gründlich geprüft (auch gegen das Speicherabbild eines
  solchen Geräts), aber nie gestartet worden. Der Installer verlangt ein eigenes Bestätigungswort.
  BITTE NUR TESTEN, WENN DU EINEN SPI-PROGRAMMER HAST (3,3 V, SOIC-8-Klemme) und damit umgehen kannst.
- Andere Versionen: werden abgelehnt.

Rückwege:
- Solange die Bridge läuft: Der Installer schaltet sie bei einem Fehler selbst über USB ab; danach den Z2
  aus- und einschalten, und die Werks-Firmware startet wieder. Ebenso: den Z2 viermal aus- und einschalten
  (die Bridge löscht sich selbst) oder SHIFT + SETTINGS beim Einschalten 5 Sekunden halten.
- Wenn Z² Re:Connect läuft: wie beim normalen Installer (die Werks-Firmware bleibt immer im Gerät).
- Startet die neue Firmware gar nicht (Gerät meldet sich nicht mehr am USB): nur mit SPI-Programmer.
  Anleitung und Skript: https://github.com/AdTurntables/Z2-ReConnect/tree/main/rescue

WICHTIG bei Geräten mit Werks-Firmware 51: NIE NIs Updater-Programm benutzen, weder während die Bridge
läuft noch danach. Seine Firmware 42 gehört nicht auf diese Geräte.

Bekannte Einschränkung (alle Fassungen): NIs versteckter Netzwerk-Modus des Z2 verträgt sich nicht mit
Z² Re:Connect. Im Auslieferungszustand ist er aus. Wer ihn je eingeschaltet hat, bitte nicht installieren.

Wer noch die erste Tester-Version auf einem 51-Gerät hängen hat (alle LEDs an): Dieses Paket hilft dort
NICHT über USB. Erst die Rettung mit dem SPI-Programmer (Link oben), dann dieser Installer.

Bitte schicke nach jedem Test (auch wenn es klappt) die Dateien "Z2-ReConnect-Bridge-Protokoll.txt" und
"Z2-ReConnect-Diagnose.txt" aus Dokumente\\Z2-Firmware-Backup und wenn möglich ein Foto vom Speicherchip.
Die Dateien enthalten keine Seriennummer und keine Firmware.

ENGLISH
Who it is for: Z2 units where the normal installer reports that no firmware 42 is in memory
(NI's Device Updater then says "up to date" and offers nothing).

New in tester 3 (2 Dec 2026) – concerns units with factory firmware 51:
- These units now get their own build of Z² Re:Connect, based on their factory firmware 51 instead of
  firmware 42. Reason: firmware 42 does not fit the later board (it does not know where the settings
  are stored on its flash chip). Please do NOT use tester 2 on these units any more.
- The installer reads the factory firmware from YOUR unit through the bridge, builds the new firmware
  from it and writes it. NI's Device Updater is not needed at all on these units.
- Nothing changes for units with factory firmware 30 compared with tester 2.

Preparation:
1. EXTRACT this ZIP file into a folder. "Z2-ReConnect-Installer.exe" and "z2rc_bridge.z2bridge" must be
   side by side.
2. Factory firmware 30 only: download "Device Updater" from Native Instruments (tested: 1.2.0 and 1.7.0)
   and leave the ZIP file in your Downloads folder. The installer reads firmware 42 from it, on your
   computer only. If it does not find the file, it asks for it.
3. Keep NI's Device Updater and Traktor closed.

What happens:
1. The installer checks the Z2 (read only) and shows which path applies to your unit.
2. It writes a small bridge firmware (own code, no audio/MIDI) into the update slot.
   The factory firmware is never written.
3. Factory firmware 51: it reads the factory firmware twice through the bridge and compares it with the
   known version 51. If it does not match, nothing else is written and the bridge is switched off again.
4. Through the bridge it writes Z² Re:Connect, restarts the Z2 and reads back to verify.
   Leave the Z2 switched on and connected meanwhile.

Test status:
- Factory firmware 30 (Atmel flash chip): the whole path is proven on one unit.
- Factory firmware 51 (later board "REV 8", Macronix flash chip): HAS NOT RUN ON ANY UNIT YET.
  The new firmware was built and checked thoroughly on the computer (also against the memory image of
  such a unit), but it has never been started. The installer demands a separate confirmation word.
  PLEASE TEST ONLY IF YOU HAVE AN SPI PROGRAMMER (3.3 V, SOIC-8 clip) and know how to use it.
- Other versions: refused.

Ways back:
- While the bridge runs: on an error the installer switches it off over USB by itself; then switch the Z2
  off and on, and the factory firmware starts again. Also: switch the Z2 off and on four times (the bridge
  deletes itself) or hold SHIFT + SETTINGS for 5 seconds while switching on.
- When Z² Re:Connect runs: as with the normal installer (the factory firmware always stays in the unit).
- If the new firmware does not start at all (unit no longer shows up on USB): SPI programmer only.
  Guide and script: https://github.com/AdTurntables/Z2-ReConnect/tree/main/rescue

IMPORTANT on units with factory firmware 51: NEVER use NI's updater program, neither while the bridge is
running nor afterwards. Its firmware 42 does not belong on these units.

Known limitation (all builds): NI's hidden network mode of the Z2 does not go together with
Z² Re:Connect. It is off as delivered. If you ever switched it on, please do not install.

If a 51 unit still hangs on the FIRST tester version (all LEDs on): this package does NOT help there over
USB. First the rescue with the SPI programmer (link above), then this installer.

After every test (also when it works) please send the files "Z2-ReConnect-Bridge-Protokoll.txt" and
"Z2-ReConnect-Diagnose.txt" from Documents\\Z2-Firmware-Backup and, if possible, a photo of the memory chip.
The files contain no serial number and no firmware.

Private hobby project, not affiliated with Native Instruments or XMOS, no warranty. Use at your own risk.
"""

NOTICES_HEAD = """THIRD PARTY NOTICES – Z² Re:Connect Bridge firmware (z2rc_bridge.z2bridge)
==========================================================================

The bridge firmware is own code (firmware/newfw/bridge). It contains, compiled in, these XMOS libraries:
  - sc_flash, module_flash (commit c39116c), licence below
  - sc_xud 2.4.1 (commit 81cf9ac), module_xud, licence below
and the small C run-time start-up code and C library routines of the XMOS xTIMEcomposer 14.4.1 tools.
No Native Instruments code or data is contained.

"""


def main():
    problems = []
    bridge = open(SRC_BRIDGE, "rb").read()
    if hashlib.sha256(bridge).hexdigest() != zi.BRIDGE_SHA256:
        problems.append("bridge image sha256 != BRIDGE_SHA256 (%s)" % hashlib.sha256(bridge).hexdigest())
    if zi.find_fw51_patch() is None:
        problems.append("patch file for factory firmware 51 (*.z2p51) missing or not matching the installer")
    if not os.path.isfile(EXE):
        problems.append("missing %s - run build_windows.ps1 first" % EXE)
    elif os.path.getmtime(EXE) < os.path.getmtime(os.path.join(HERE, "z2_installer.py")):
        problems.append("dist_win exe is older than z2_installer.py - rebuild with build_windows.ps1")
    lic_flash = open(os.path.join(BR, "third_party", "sc_flash", "LICENSE.txt"), encoding="utf-8").read()
    lic_xud = open(os.path.join(BR, "third_party", "sc_xud_LICENSE.txt"), encoding="utf-8").read()
    if problems:
        for p in problems: print("PROBLEM:", p)
        sys.exit(1)
    notices = (NOTICES_HEAD + "---------------- sc_flash ----------------\n" + lic_flash +
               "\n---------------- sc_xud ----------------\n" + lic_xud)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    entries = [("Z2-ReConnect-Installer.exe", open(EXE, "rb").read()),
               (zi.BRIDGE_FILE, bridge),
               ("LIESMICH-TESTER.txt", README.replace("\n", "\r\n").encode("utf-8")),
               ("THIRD_PARTY_NOTICES.txt", notices.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))]
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in entries:
            zi_ = zipfile.ZipInfo(name, DATE); zi_.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi_, data)
    with zipfile.ZipFile(OUT) as z:
        names = z.namelist()
    print("written %s\n  %s\n  sha256 %s" % (OUT, ", ".join(names), hashlib.sha256(open(OUT, "rb").read()).hexdigest()))
    assert names == [e[0] for e in entries]


if __name__ == "__main__":
    main()

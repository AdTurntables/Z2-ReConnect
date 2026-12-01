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
OUT = os.path.join(HERE, "release", "Z2-ReConnect-0.9.0-beta2-Tester2-Windows.zip")   # Tester 1: ...-Tester-Windows.zip (Bridge v1)
DATE = (2026, 12, 1, 0, 0, 0)

README = """Z² Re:Connect 0.9.0 Beta 2 – TESTER-Version 2 mit Zwischenschritt (Windows)
============================================================================

DEUTSCH
Für wen: Z2, bei denen der normale Installer meldet, dass keine Firmware 42 im Speicher ist
(NIs Device Updater sagt dann "aktuell" und bietet nichts an).

Neu in Tester 2 (01.12.2026):
- NIs Updater-PROGRAMM wird nicht mehr bedient. Der Installer braucht nur noch die DATEI von NIs
  Device Updater (kostenloser Download bei Native Instruments, getestet: 1.2.0 und 1.7.0). Er liest
  daraus die Firmware 42, nur auf deinem Rechner, und baut daraus Z² Re:Connect.
- Neue Bridge (Version 2): Sie kennt auch den Flash-Chip der neueren Z2-Platinen (Macronix MX25L8006E)
  und lässt sich vom Installer über USB abschalten.
- Werks-Firmware 51 ist nicht mehr gesperrt, aber NUR für Tester mit SPI-Programmer (siehe unten).

Vorbereitung:
1. Diese ZIP-Datei in einen Ordner ENTPACKEN. "Z2-ReConnect-Installer.exe" und "z2rc_bridge.z2bridge"
   müssen nebeneinander liegen.
2. Bei Native Instruments "Device Updater" herunterladen und die ZIP-Datei im Ordner Downloads lassen
   (nicht starten, nicht entpacken nötig). Findet der Installer sie nicht, fragt er nach der Datei.
3. NIs Device Updater und Traktor geschlossen lassen.

Was passiert:
1. Der Installer prüft den Z2 (nur lesend) und zeigt, ob er die Updater-Datei gefunden hat.
2. Er schreibt eine kleine Bridge-Firmware (eigener Code, ohne Audio/MIDI) in den Update-Platz.
   Die Werks-Firmware wird dabei nie beschrieben.
3. Er schreibt über die Bridge Z² Re:Connect, startet den Z2 neu und liest zur Kontrolle zurück.
   Den Z2 währenddessen eingeschaltet und angeschlossen lassen.

Stand der Tests:
- Werks-Firmware 30 (Flash-Chip Atmel): der ganze Weg ist an einem Gerät erprobt.
- Werks-Firmware 51 (neuere Platine "REV 8", Flash-Chip Macronix): NOCH AUF KEINEM GERÄT GELAUFEN.
  Der Installer verlangt die Updater-Datei und ein eigenes Bestätigungswort.
  BITTE NUR TESTEN, WENN DU EINEN SPI-PROGRAMMER HAST (3,3 V, SOIC-8-Klemme) und damit umgehen kannst.
  Unbekannt ist vor allem, ob die Firmware 42 auf der neueren Platine überhaupt startet.
- Andere Versionen: werden abgelehnt.

Rückwege:
- Solange die Bridge läuft: Der Installer schaltet sie bei einem Fehler selbst über USB ab; danach den Z2
  aus- und einschalten, und die Werks-Firmware startet wieder. Ebenso: den Z2 viermal aus- und einschalten
  (die Bridge löscht sich selbst) oder SHIFT + SETTINGS beim Einschalten 5 Sekunden halten.
- Wenn Z² Re:Connect läuft: wie beim normalen Installer (Backup zurückspielen ist hier nicht nötig, die
  Werks-Firmware bleibt immer im Gerät).
- Startet die neue Firmware gar nicht (Gerät meldet sich nicht mehr am USB): nur mit SPI-Programmer.
  Anleitung und Skript: https://github.com/AdTurntables/Z2-ReConnect/tree/main/rescue

WICHTIG bei Geräten mit Werks-Firmware 51: NIE NIs Updater-Programm benutzen, während die Bridge läuft.
Seine Firmware 42 kennt den Flash-Chip dieser Geräte nicht; danach gäbe es über USB keinen Rückweg.

Wer noch die erste Tester-Version auf einem 51-Gerät hängen hat (alle LEDs an): Dieses Paket hilft dort
NICHT über USB. Erst die Rettung mit dem SPI-Programmer (Link oben), dann dieser Installer.

Bitte schicke nach jedem Test (auch wenn es klappt) die Dateien "Z2-ReConnect-Bridge-Protokoll.txt" und
"Z2-ReConnect-Diagnose.txt" aus Dokumente\\Z2-Firmware-Backup und wenn möglich ein Foto vom Speicherchip.
Die Dateien enthalten keine Seriennummer und keine Firmware.

ENGLISH
Who it is for: Z2 units where the normal installer reports that no firmware 42 is in memory
(NI's Device Updater then says "up to date" and offers nothing).

New in tester 2 (1 Dec 2026):
- You no longer operate NI's updater PROGRAM. The installer only needs the FILE of NI's Device Updater
  (free download from Native Instruments, tested: 1.2.0 and 1.7.0). It reads firmware 42 from it, on
  your computer only, and builds Z² Re:Connect from it.
- New bridge (version 2): it also knows the flash chip of the later Z2 boards (Macronix MX25L8006E)
  and can be switched off by the installer over USB.
- Factory firmware 51 is no longer blocked, but ONLY for testers with an SPI programmer (see below).

Preparation:
1. EXTRACT this ZIP file into a folder. "Z2-ReConnect-Installer.exe" and "z2rc_bridge.z2bridge" must be
   side by side.
2. Download "Device Updater" from Native Instruments and leave the ZIP file in your Downloads folder
   (no need to start or extract it). If the installer does not find it, it asks for the file.
3. Keep NI's Device Updater and Traktor closed.

What happens:
1. The installer checks the Z2 (read only) and shows whether it found the updater file.
2. It writes a small bridge firmware (own code, no audio/MIDI) into the update slot.
   The factory firmware is never written.
3. Through the bridge it writes Z² Re:Connect, restarts the Z2 and reads back to verify.
   Leave the Z2 switched on and connected meanwhile.

Test status:
- Factory firmware 30 (Atmel flash chip): the whole path is proven on one unit.
- Factory firmware 51 (later board "REV 8", Macronix flash chip): HAS NOT RUN ON ANY UNIT YET.
  The installer demands the updater file and a separate confirmation word.
  PLEASE TEST ONLY IF YOU HAVE AN SPI PROGRAMMER (3.3 V, SOIC-8 clip) and know how to use it.
  The main unknown is whether firmware 42 starts on the later board at all.
- Other versions: refused.

Ways back:
- While the bridge runs: on an error the installer switches it off over USB by itself; then switch the Z2
  off and on, and the factory firmware starts again. Also: switch the Z2 off and on four times (the bridge
  deletes itself) or hold SHIFT + SETTINGS for 5 seconds while switching on.
- When Z² Re:Connect runs: as with the normal installer (the factory firmware always stays in the unit).
- If the new firmware does not start at all (unit no longer shows up on USB): SPI programmer only.
  Guide and script: https://github.com/AdTurntables/Z2-ReConnect/tree/main/rescue

IMPORTANT on units with factory firmware 51: NEVER use NI's updater program while the bridge is running.
Its firmware 42 does not know the flash chip of these units; afterwards there would be no way back over USB.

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

"""Z² Re:Connect – Installer (Windows, macOS, Linux).

Bringt die Firmware Z² Re:Connect (Audio + USB-MIDI nach USB-Standard; getestet am iPad/iPhone) auf einen Native Instruments Traktor Kontrol Z2:
  1. liest die Firmware aus dem angeschlossenen Z2 (Backup),
  2. prueft, ob es genau eine Firmware ist, fuer die ein Patch gebaut und getestet wurde
     (Original-Firmware 42 von Native Instruments oder eine aeltere Z² Re:Connect-Version),
  3. baut daraus lokal die neue Firmware und prueft deren Pruefsumme,
  4. schreibt sie, startet den Z2 neu und liest zur Kontrolle zurueck.
Die Original-Firmware ist nicht Teil dieses Programms; sie kommt immer aus dem eigenen Geraet.

  z2_installer            Menue
  z2_installer check      nur pruefen, es wird nichts geschrieben
  z2_installer backup     Backup der aktuellen Firmware
  z2_installer install    Z² Re:Connect installieren
  z2_installer restore    ein Backup zurueckschreiben
Ohne Befehl startet die grafische Oberflaeche; --cli zeigt stattdessen das Textmenue.
Optionen: --lang de|en, --backup-dir <Ordner>, --no-intro, --cli
"""
import glob, hashlib, json, locale, os, struct, sys, time, zlib

import z2_updater_fw, z2_macronix

VERSION = "0.9.0 Beta 5"               # fuenfter oeffentlicher Testlauf
PRODUCT = "Z² Re:Connect"
FW_VERSION = "0.9.0 Beta 5"            # Beta 4 + Kopfhoerer im DVS-Betrieb: TRAKTOR-Taste an = nur USB 3/4 (Kern 0)
FW_NAME = PRODUCT + " " + FW_VERSION   # Name der Firmware, die dieser Installer bringt
NI42_SHA256 = "208c0767c06baa0b99bd0600ced536dbef336b0218af885cd58f71e228198b16"   # NI-Firmware 42 (Pruefsumme, keine Daten)
VID, PID_RUN, PID_DFU = 0x17CC, 0x1130, 0x1132
XFER = 64
MAX_IMAGE = 2 * 1024 * 1024
STATE_IDLE, STATE_DNLOAD_IDLE, STATE_ERROR = 2, 5, 10

# --- Zwischenschritt "Bridge" (Tester-Funktion, 26.11.2026). Nur aktiv, wenn die Bridge-Datei neben dem
# Programm liegt (seit 03.12.2026 ins Windows-Programm eingebaut; vorher nur im Tester-Paket). Fuer Z2 mit Werks-Firmware und LEEREM Update-Platz:
# die Bridge meldet Version 1, NIs Device Updater spielt dann Firmware 42 auf, danach laeuft der normale Weg.
# Eigener Code (firmware/newfw/bridge, BRIDGE_STATUS.md), kein NI-Code, keine NI-Daten.
BRIDGE_FILE = "z2rc_bridge.z2bridge"
BRIDGE_SHA256 = "8fb01668890aee2fac89cb6fde9cf8c7f47887e23a521e0b8db6db95fab88c3b"   # Bridge v2, am Geraet erprobt 01.12.2026
# (v1 war 1cbeedc0..., bcdDevice 0x0001: kennt den Macronix-Chip nicht und hat keinen Roh-Zugriff)
# Only this build is read back completely or written again. Any other bridge build (they only ever existed
# on the developer's unit) is identified by its header block alone and never read further: 2ef5b85e hangs
# EP0 after a complete read, 9d880032 cannot rewrite itself (BRIDGE_STATUS "Befund 1/2").
BRIDGE_HEAD_SHA256 = "2b19e65e129f37c0a3a2a6187ba69d1c69eacfc20e52a218c42e6457c7e021c7"   # its first UPLOAD block
BRIDGE_BCD = 0x0002
BRIDGE_BCD_OLD = (0x0001,)             # bridge v1: recognised, never written or read completely
# --- Weg ohne NIs Updater-Programm (01.12.2026): Firmware 42 kommt aus der vom Nutzer selbst geladenen Datei von NIs
# Device Updater 1.2.0 (z2_updater_fw.py, nur lokal gelesen), daraus entsteht Z2 Re:Connect, und die bekommt den Eintrag fuer den
# Flash-Chip der spaeteren Platinen (Macronix MX25L8006E, z2_macronix.py). Die Bridge v2 schreibt das Ergebnis.
VARIANT_SHA256 = "bd73a9118ec8c23ff1157d673507f3aeb05a465e9851e6b058dd49c40994ced2"   # Beta 5 mit Macronix-Eintrag (am Geraet erprobt 14.12.2026)
# fruehere Varianten (Beta 2 am Geraet erprobt 01.12.2026, Beta 3 03.12.2026, Beta 4 08.12.2026): Update auf die Beta-5-Variante
OLD_VARIANTS = {"a75fc8a589c21fdef567d17cb109c03e96cc7225aead558332d23aea25172d27",
                "74e52eb5b36f8a8b79b1b4378c10f053adb0fb747833b92a493e91fd0ece4e0a",
                "f1a1862e7d1282d3295894128d3ca18fb653a7e389adcd5bf9f46b413d174bb2"}
UPDATER_ENV = "Z2_DEVICE_UPDATER"
# Roh-Zugriff der Bridge v2 (firmware/newfw/bridge/dfu/rawcmd.h): UPLOAD-Bloecke
RAW_INFO, RAW_ARM, RAW_CLOSE, RAW_BANK0, RAW_READ0, RAW_KILL0 = 0xC7B0, 0xC7B8, 0xC7BF, 0xC7C0, 0xD000, 0xE000
RAW_BANK_SIZE = 0x40000
CHIP_ATMEL = 0x1F4401                  # AT25DF041A: der Chip der Geraete mit Werks-Firmware 30
CHIP_SIZE = {0x1F4401: 0x80000, 0xC22014: 0x100000}
# Werks-Firmware 51 (neuere Platine): eigener Weg seit 02.12.2026. Der Installer liest das Werks-Abbild ueber die
# Bridge aus dem Geraet selbst und baut daraus mit der Patch-Datei *.z2p51 die neue Firmware (Portierung auf 51).
# Die 42er-Variante wird auf diesen Geraeten NICHT mehr geschrieben: Firmware 42 kennt die Einstellungs-Ablage des
# Macronix-Chips nicht (firmware/fw51/PORT_FW51.md).
FW51_FACTORY_SHA256 = "e07d7c0d4f71835e27bdae760241ffcc7c1fddbc1f8bd4b4481bd15d5418ccbd"
FW51_FACTORY_SIZE = 96100
FW51_TARGET_SHA256 = "d7f234adf3af95dd0cccc6e52006800215150eb584f11496ae02646a5157d747"   # Beta 5 fuer Werks-Firmware 51
# fruehere Fassungen fuer 51 (Beta 2 am Geraet erprobt 02.12.2026, Beta 3, Beta 4): Update ueber den normalen DFU-Weg mit *.z2p51
FW51_OLD_TARGETS = {"785967ed99bb12fba088c0b1cab9428fb50e44cc4f03410507b654f720eeded9",
                    "3caacea3366deb53991552f40be3aca88d731dbad0e81a35e9a2459d2f163169",
                    "61d85dd7fab5f85beebe2310a8a23cf51fae59e97a027f35821482921372eb58"}
FW51_PATCH_EXT = ".z2p51"
FACTORY_BCD_FW51 = (0x0033,)
FACTORY_BCD_OK = {0x001E: 30, 0x0033: 51}   # Werks-Firmware 30 und 51: an Geraeten erprobt (51 seit 2./3.12.2026)
# Werks-Firmware 51 (neuere Platine, Flash-Chip Macronix MX25L8006E): seit Tester 2 (01.12.2026) mit eigenem
# Bestaetigungswort und NUR mit der Device-Updater-Datei erlaubt. Auf einem solchen Geraet noch nie gelaufen.
FACTORY_BCD_TESTER = {}                # (bis 2.12.2026: 51 nur mit Tester-Bestaetigungswort)
# GESPERRT nach einem fehlgeschlagenen Tester-Bericht (28.11.2026): ein 51-Geraet blieb nach dem Zwischenschritt
# haengen (alle LEDs an, kein Rueckweg). Bis die Ursache geklaert ist, wird auf diesen Versionen nichts geschrieben.
FACTORY_BCD_BLOCKED = {}               # (28.11.-01.12.2026 war hier 51 gesperrt: Bridge v1 kannte den Chip nicht)
TRIAL_QUERY = 0xC7A0                   # UPLOAD-Block: Probestart-Bericht der Bridge ("Z2PB", nichts aendert sich)
BRIDGE_LOG = "Z2-ReConnect-Bridge-Protokoll.txt"

# ----------------------------------------------------------------------------- Texte
T = {
    "title": (PRODUCT + " – Installer %s", PRODUCT + " – installer %s"),
    "menu": ("\n  1  Prüfen (es wird nichts auf den Z2 geschrieben, Backup automatisch)\n  2  Backup der aktuellen Firmware\n  3  " + PRODUCT + " installieren\n"
             "  4  Backup zurückschreiben (Original wiederherstellen)\n  5  Beenden\n",
             "\n  1  Check (nothing is written)\n  2  Back up the current firmware\n  3  Install " + PRODUCT + "\n"
             "  4  Write a backup back (restore the original)\n  5  Quit\n"),
    "choice": ("Auswahl: ", "Choice: "),
    "nodev": ("Kein Z2 gefunden. Bitte Netzteil und USB-Kabel anschließen und einschalten.",
              "No Z2 found. Connect the power supply and the USB cable and switch it on."),
    "nodev_win": ("Unter Windows muss der Z2-Treiber von Native Instruments installiert sein.",
                  "On Windows the Native Instruments Z2 driver must be installed."),
    "multi": ("Es sind mehrere Z2 angeschlossen. Bitte nur ein Gerät anschließen.",
              "More than one Z2 is connected. Connect only one device."),
    "found": ("Z2 gefunden: USB %04x:%04x, Geräteversion %d", "Z2 found: USB %04x:%04x, device version %d"),
    "reading": ("Lese Firmware aus dem Z2 (Durchgang %d von 2) ...", "Reading firmware from the Z2 (pass %d of 2) ..."),
    "read_fail": ("Die Firmware ließ sich nicht auslesen (%s).", "The firmware could not be read (%s)."),
    "read_empty": ("Der Z2 liefert keine Firmware. Vermutlich läuft er noch mit der Werks-Firmware ohne Update. "
                   "Bitte zuerst mit dem Programm von Native Instruments auf Firmware 42 aktualisieren.",
                   "The Z2 returns no firmware. It probably still runs the factory firmware without an update. "
                   "Update it to firmware 42 with the Native Instruments tool first."),
    "read_empty_ver": ("Der Z2 meldet die Geräteversion %d und gibt seine Firmware nicht heraus. Z² Re:Connect braucht die "
                       "Original-Firmware 42 von Native Instruments (Geräteversion 42).\n\n"
                       "Bitte zuerst den „Device Updater“ von Native Instruments starten (Windows oder Mac):\n"
                       "• Bietet er ein Update für den Z2 an: installieren und danach diesen Installer erneut starten.\n"
                       "• Meldet er, der Z2 sei aktuell: bitte die angezeigte Firmware-Version und die Datei "
                       "„Z2-ReConnect-Diagnose.txt“ (im Backup-Ordner) an den Entwickler schicken. Am Z2 wurde nichts verändert.",
                       "The Z2 reports device version %d and does not hand out its firmware. Z² Re:Connect needs the "
                       "Native Instruments original firmware 42 (device version 42).\n\n"
                       "Please run the Native Instruments 'Device Updater' first (Windows or Mac):\n"
                       "• If it offers an update for the Z2: install it, then start this installer again.\n"
                       "• If it says the Z2 is up to date: please send the firmware version it shows and the file "
                       "'Z2-ReConnect-Diagnose.txt' (in the backup folder) to the developer. Nothing on the Z2 was changed."),
    "read_diff": ("Zwei Lesedurchgänge ergaben unterschiedliche Daten. Abbruch – bitte USB-Kabel und Anschluss prüfen.",
                  "Two read passes returned different data. Stopping – check the USB cable and port."),
    "fw_is": ("Firmware im Gerät: %s\n  %d Bytes, SHA-256 %s", "Firmware in the device: %s\n  %d bytes, SHA-256 %s"),
    "fw_source": ("Original-Firmware 42 von Native Instruments", "Native Instruments original firmware 42"),
    "fw_target": ("%s (bereits installiert)" % FW_NAME, "%s (already installed)" % FW_NAME),
    "fw_older": ("ältere Version von %s (Update auf %s möglich)" % (PRODUCT, FW_NAME), "older version of %s (update to %s available)" % (PRODUCT, FW_NAME)),
    "fw_unknown": ("unbekannt", "unknown"),
    "c_dev": ("Gerät ist ein Traktor Kontrol Z2", "Device is a Traktor Kontrol Z2"),
    "c_read": ("Firmware zweimal identisch ausgelesen", "Firmware read twice with identical result"),
    "c_struct": ("Aufbau des Firmware-Abbilds ist gültig", "Firmware image structure is valid"),
    "c_backup": ("Backup der Firmware im Gerät automatisch gespeichert", "Backup of the firmware in the device saved automatically"),
    "c_known": ("Firmware ist genau eine getestete Ausgangsversion", "Firmware is exactly one of the tested base versions"),
    "c_build": ("Neue Firmware lokal gebaut, Prüfsumme stimmt mit der getesteten Version überein",
                "New firmware built locally, checksum matches the tested version"),
    "ok": ("  [ OK ]  ", "  [ OK ]  "), "bad": ("  [NEIN]  ", "  [ NO ]  "),
    "verdict_ok": ("\nErgebnis: Dieser Z2 ist für %s geeignet." % FW_NAME,
                   "\nResult: this Z2 is suitable for %s." % FW_NAME),
    "verdict_update": ("\nErgebnis: Auf diesem Z2 läuft eine ältere Version. Das Update auf %s ist möglich (Menüpunkt 3)." % FW_NAME,
                       "\nResult: this Z2 runs an older version. The update to %s is available (menu item 3)." % FW_NAME),
    "verdict_done": ("\nErgebnis: Auf diesem Z2 läuft %s bereits. Es ist nichts zu tun." % FW_NAME,
                     "\nResult: this Z2 already runs %s. Nothing to do." % FW_NAME),
    "verdict_no": ("\nErgebnis: Dieser Z2 wird NICHT unterstützt. Es wird nichts geschrieben.\n"
                   "Die Firmware im Gerät weicht von der getesteten Version ab. Mögliche Gründe: andere "
                   "Firmware-Version (nicht 42), andere Hardware-Revision oder eine fremde Firmware.",
                   "\nResult: this Z2 is NOT supported. Nothing will be written.\n"
                   "The firmware in the device differs from the tested version. Possible reasons: another "
                   "firmware version (not 42), another hardware revision, or third-party firmware."),
    "backup_saved": ("Backup gespeichert: %s", "Backup saved: %s"),
    "backup_same": ("Dieses Backup gibt es schon: %s", "This backup already exists: %s"),
    "warn": ("\nACHTUNG\n  - Der Z2 muss am Netzteil hängen.\n  - USB-Kabel und Strom während des Schreibens nicht trennen.\n"
             "  - Traktor und andere Audio-Programme vorher schließen.\n  - Benutzung auf eigene Gefahr, ohne Gewähr.\n",
             "\nWARNING\n  - The Z2 must be on its power supply.\n  - Do not unplug USB or power while writing.\n"
             "  - Close Traktor and other audio software first.\n  - Use at your own risk, without warranty.\n"),
    "confirm": ("Zum Schreiben bitte %s eintippen (alles andere bricht ab): ",
                "Type %s to write (anything else cancels): "),
    "yes_word": ("JA", "YES"),
    "cancel": ("Abgebrochen. Es wurde nichts geschrieben.", "Cancelled. Nothing was written."),
    "writing": ("Schreibe %d Bytes ...", "Writing %d bytes ..."),
    "progress": ("\r  %3d %%", "\r  %3d %%"),
    "restart": ("Starte den Z2 neu ...", "Restarting the Z2 ..."),
    "wait": ("Warte auf den Z2 ...", "Waiting for the Z2 ..."),
    "no_return": ("Der Z2 hat sich nach dem Neustart nicht wieder gemeldet. Bitte aus- und einschalten und das "
                  "Programm neu starten. Mit Menüpunkt 4 lässt sich das Backup zurückschreiben.",
                  "The Z2 did not come back after the restart. Switch it off and on and start this program again. "
                  "Menu item 4 writes the backup back."),
    "verify": ("Lese zur Kontrolle zurück ...", "Reading back for verification ..."),
    "verify_ok": ("Kontrolle bestanden: Die Firmware im Gerät ist Byte für Byte die erwartete.",
                  "Verification passed: the firmware in the device matches byte for byte."),
    "verify_bad": ("Kontrolle FEHLGESCHLAGEN: Die Firmware im Gerät weicht ab.",
                   "Verification FAILED: the firmware in the device differs."),
    "auto_restore": ("Schreibe jetzt automatisch das Backup zurück ...", "Writing the backup back automatically ..."),
    "restore_ok": ("Das Backup ist wieder im Gerät.", "The backup is back in the device."),
    "restore_bad": ("Auch das Zurückschreiben schlug fehl. Der Z2 startet in diesem Fall mit seiner Werks-Firmware "
                    "und bleibt per USB erreichbar. Bitte aus- und einschalten und Menüpunkt 4 wiederholen.\nBackup: %s",
                    "Writing the backup back failed as well. In that case the Z2 boots its factory firmware and "
                    "stays reachable over USB. Switch it off and on and repeat menu item 4.\nBackup: %s"),
    "done": ("\nFertig. Der Z2 läuft jetzt mit %s. Am iPad (und anderen Geräten mit USB-Audio/MIDI) erscheint er als Audio- und MIDI-Gerät.\n"
             "Das passende djay-Mapping (Version 10, für djay 6) gibt es als eigenes Paket 'Z2-ReConnect-djay-Mapping'." % FW_NAME,
             "\nDone. The Z2 now runs %s. On an iPad (and other devices with USB audio/MIDI) it shows up as an audio and MIDI device.\n"
             "The matching djay mapping (version 10, for djay 6) comes as a separate package, 'Z2-ReConnect-djay-Mapping'." % FW_NAME),
    "restored": ("\nFertig. Das Backup ist zurückgeschrieben und geprüft.", "\nDone. The backup is written back and verified."),
    "no_backups": ("Keine Backups in %s gefunden.", "No backups found in %s."),
    "pick_backup": ("Welches Backup zurückschreiben? Nummer (Enter = Abbruch): ", "Which backup to write back? Number (Enter = cancel): "),
    "backup_corrupt": ("Diese Backup-Datei ist beschädigt oder kein Z2-Abbild (%s). Sie wird nicht geschrieben.",
                       "This backup file is damaged or not a Z2 image (%s). It will not be written."),
    "same_already": ("Diese Firmware ist bereits im Gerät. Es ist nichts zu tun.", "This firmware is already in the device. Nothing to do."),
    "err": ("FEHLER: %s", "ERROR: %s"),
    "enter": ("\nEnter zum Beenden ...", "\nPress Enter to quit ..."),
    "disclaimer_ask": ("Zum Fortfahren bitte %s eintippen (alles andere bricht ab): ",
                       "Type %s to continue (anything else cancels): "),
    "fw_factory_empty": ("Werks-Firmware %d mit leerem Update-Platz (es gibt nichts auszulesen)",
                         "factory firmware %d with an empty update slot (nothing to read)"),
    "fw_bridge": ("Z² Re:Connect Bridge (Zwischenschritt), aktueller Stand", "Z² Re:Connect Bridge (intermediate step), current"),
    "fw_bridge_other": ("Z² Re:Connect Bridge (Zwischenschritt), anderer Stand", "Z² Re:Connect Bridge (intermediate step), other build"),
    "fw_factory_junk": ("Werks-Firmware %d, im Update-Platz liegt ein unvollständiges Abbild (z. B. nach Stromausfall beim Aufspielen)",
                        "factory firmware %d, the update slot holds an incomplete image (e.g. after a power loss while writing)"),
    "verdict_bridge_junk": ("\nErgebnis: Im Update-Platz liegt kein startbares Abbild (es ist gesichert). Der Zwischenschritt kann "
                            "den Platz neu beschreiben (Menüpunkt 3).",
                            "\nResult: the update slot holds no bootable image (it has been backed up). The intermediate step can "
                            "write the slot again (menu item 3)."),
    "junk_confirm": ("\nDer Update-Platz wird dabei gelöscht und neu beschrieben (das unvollständige Abbild ist gesichert).\n"
                     "Zum Fortfahren bitte %s eintippen (alles andere bricht ab): ",
                     "\nThe update slot will be erased and written again (the incomplete image has been backed up).\n"
                     "Type %s to continue (anything else cancels): "),
    "busy_other": ("Ein anderes Programm schreibt gerade auf den Z2 (z. B. NIs Device Updater). Bitte warten, bis es fertig "
                   "ist, es schließen und den Installer dann neu starten. Es wurde nichts gesendet.",
                   "Another program is writing to the Z2 right now (e.g. NI's Device Updater). Please wait until it is "
                   "done, close it and then start the installer again. Nothing was sent."),
    "kind_changed": ("Der Z2 hat sich seit der Prüfung verändert (anderes Gerät oder andere Firmware). Bitte erneut prüfen. "
                     "Es wurde nichts geschrieben.",
                     "The Z2 has changed since the check (other unit or other firmware). Please check again. Nothing was written."),
    "bridge_other_advice": ("\nAuf dem Z2 läuft ein anderer Stand der Bridge. Bitte den Z2 bis zu viermal aus- und einschalten, bis "
                            "der Installer wieder die Werks-Firmware meldet (die Bridge löscht sich dabei selbst), und dann den "
                            "Zwischenschritt neu starten.",
                            "\nAnother build of the bridge runs on the Z2. Please switch the Z2 off and on up to four times until "
                            "the installer reports the factory firmware again (the bridge deletes itself), then start the "
                            "intermediate step again."),
    "bridge_noreturn": ("\nDie Bridge wurde geschrieben, aber der Z2 hat sich nach dem Neustart nicht rechtzeitig gemeldet "
                        "(Windows richtet das neue Gerät beim ersten Mal manchmal langsam ein). Bitte den Installer neu starten "
                        "und prüfen lassen - NICHT aus- und einschalten, solange das nicht geklärt ist.",
                        "\nThe bridge was written, but the Z2 did not come back in time after the restart (Windows sometimes "
                        "sets up the new device slowly the first time). Please start the installer again and let it check - "
                        "do NOT switch the Z2 off and on until that is clear."),
    "c_bridge_file": ("Bridge-Datei vorhanden, Prüfsumme stimmt", "Bridge file present, checksum matches"),
    "c_empty_twice": ("Update-Platz zweimal leer gelesen", "Update slot read empty twice"),
    "c_factory_ver": ("Werks-Firmware-Version ist für den Zwischenschritt freigegeben", "Factory firmware version is approved for the intermediate step"),
    "verdict_bridge": ("\nErgebnis: Dieser Z2 hat keine Firmware 42 im Speicher. Mit dem ZWISCHENSCHRITT "
                       "geht es trotzdem: Der Installer spielt eine kleine Bridge-Firmware auf, danach installiert NIs "
                       "Device Updater die Firmware 42, und dann läuft der normale Weg (Menüpunkt 3 startet den Zwischenschritt).",
                       "\nResult: this Z2 has no firmware 42 in memory. The INTERMEDIATE STEP still works: "
                       "the installer writes a small bridge firmware, then NI's Device Updater installs firmware 42, and then "
                       "the normal path follows (menu item 3 starts the intermediate step)."),
    "verdict_bridge_nofile": ("\nErgebnis: Dieser Z2 hat keine Firmware 42 im Speicher. Dafür gibt es den Zwischenschritt nur in der "
                              "Tester-Version des Installers (Datei %s fehlt oder stimmt nicht). Es wird nichts geschrieben." % BRIDGE_FILE,
                              "\nResult: this Z2 has no firmware 42 in memory. The intermediate step for that exists only in the "
                              "tester version of the installer (file %s missing or wrong). Nothing is written." % BRIDGE_FILE),
    "bridge_running": ("\nAuf dem Z2 läuft die Bridge (Zwischenschritt). Probestart: %s, %d von %d Starts gezählt.",
                       "\nThe bridge (intermediate step) runs on the Z2. Trial start: %s, %d of %d starts counted."),
    "bridge_state": (("aus", "aktiv", "bestätigt", "inaktiv (fremde Seite)", "inaktiv (Prüfproblem)", "gelöscht",
                      "Grenze erreicht", "veraltet - bitte Z2 neu starten"),
                     ("off", "active", "confirmed", "inactive (foreign page)", "inactive (check problem)", "erased",
                      "limit reached", "stale - please restart the Z2")),
    "bridge_warn": ("\nZWISCHENSCHRITT - bitte lesen:\n"
                    "  - Es wird eine kleine Bridge-Firmware in den LEEREN Update-Platz geschrieben. Die Werks-Firmware bleibt unberührt.\n"
                    "  - Danach: Z2 NICHT aus- und einschalten, sondern NIs Device Updater starten (getestet: 1.2.0).\n"
                    "    Er zeigt 'Installed 1 / Newest 42' und spielt Firmware 42 auf. Dann diesen Installer erneut starten.\n"
                    "  - Rückweg, falls etwas nicht klappt: den Z2 dreimal aus- und einschalten (die Bridge löscht sich dann\n"
                    "    selbst, die Werks-Firmware startet wieder) oder SHIFT + SETTINGS beim Einschalten 5 s halten.\n"
                    "  - Restrisiko: Hat dein Z2 einen anderen Flash-Chip als die erprobten Geräte, kann er auf der Bridge\n"
                    "    hängen bleiben; dann hilft nur ein SPI-Programmer. Installiere nur, wenn du das in Kauf nimmst.\n",
                    "\nINTERMEDIATE STEP - please read:\n"
                    "  - A small bridge firmware is written into the EMPTY update slot. The factory firmware stays untouched.\n"
                    "  - Afterwards: do NOT switch the Z2 off and on; start NI's Device Updater instead (tested: 1.2.0).\n"
                    "    It shows 'Installed 1 / Newest 42' and installs firmware 42. Then start this installer again.\n"
                    "  - Way back if something fails: switch the Z2 off and on three times (the bridge then deletes itself,\n"
                    "    the factory firmware starts again) or hold SHIFT + SETTINGS for 5 s while switching on.\n"
                    "  - Remaining risk: if your Z2 has a different flash chip than the tested units, it can hang on the\n"
                    "    bridge; then only an SPI programmer helps. Only install if you accept that.\n"),
    "bridge_untested": ("\nACHTUNG: Werks-Firmware %d ist für den Zwischenschritt NOCH NICHT an einem Gerät erprobt.\n"
                        "Du wärst einer der ersten Tester. Bitte schicke danach die Datei '%s' aus dem Backup-Ordner.\n"
                        "Zum Fortfahren bitte %s eintippen (alles andere bricht ab): ",
                        "\nWARNING: factory firmware %d has NOT been tested with the intermediate step on any unit yet.\n"
                        "You would be one of the first testers. Please send the file '%s' from the backup folder afterwards.\n"
                        "Type %s to continue (anything else cancels): "),
    "tester_word": ("WEITER", "CONTINUE"),
    "bridge_blocked": ("\nDer Zwischenschritt ist für Werks-Firmware %d GESPERRT: Bei einem Tester blieb so ein Gerät danach "
                       "hängen. Bis die Ursache geklärt ist, schreibt der Installer auf diesen Geräten nichts.",
                       "\nThe intermediate step is BLOCKED for factory firmware %d: on a tester's unit it hung afterwards. "
                       "Until the cause is found, the installer writes nothing on these units."),
    "c_updater": ("Datei von NIs Device Updater gefunden, Firmware 42 darin geprüft",
                  "NI Device Updater file found, firmware 42 inside verified"),
    "updater_hint": ("\nHinweis: Die Datei von NIs Device Updater 1.2.0 wurde nicht gefunden. Mit ihr kann der Installer die "
                     "fertige Firmware direkt aufspielen, ohne dass du NIs Updater-Programm bedienen musst. Bitte bei Native "
                     "Instruments 'Device Updater 1.2.0' herunterladen und die ZIP-Datei im Ordner Downloads lassen oder im "
                     "Installer auswählen. Die Datei wird nur auf diesem Rechner gelesen.",
                     "\nNote: the file of NI's Device Updater 1.2.0 was not found. With it the installer can write the finished "
                     "firmware directly, without you operating NI's updater program. Please download 'Device Updater 1.2.0' from "
                     "Native Instruments and leave the ZIP file in your Downloads folder or select it in the installer. The file "
                     "is only read on this computer."),
    "verdict_need_updater": ("\nErgebnis: Für diesen Z2 wird die Datei von NIs Device Updater 1.2.0 gebraucht (siehe Hinweis). "
                             "Ohne sie wird nichts geschrieben.",
                             "\nResult: this Z2 needs the file of NI's Device Updater 1.2.0 (see the note). Without it nothing "
                             "is written."),
    "bridge_need_updater": ("\nDie Bridge läuft, aber die Datei von NIs Device Updater 1.2.0 fehlt. WICHTIG: Bei diesem Z2 NICHT "
                            "NIs Updater-Programm benutzen (seine Firmware 42 kennt den Flash-Chip dieses Geräts nicht). Bitte die "
                            "Updater-ZIP-Datei herunterladen, in den Ordner Downloads legen und diesen Installer erneut starten. "
                            "Der Z2 kann eingeschaltet bleiben; nach vier Starts ohne Abschluss löscht sich die Bridge selbst.",
                            "\nThe bridge is running, but the file of NI's Device Updater 1.2.0 is missing. IMPORTANT: on this Z2 "
                            "do NOT use NI's updater program (its firmware 42 does not know this unit's flash chip). Please "
                            "download the updater ZIP file, put it into your Downloads folder and start this installer again. The "
                            "Z2 can stay switched on; after four starts without finishing the bridge deletes itself."),
    "updater_pick_ask": ("Die Datei von NIs Device Updater 1.2.0 wurde nicht gefunden. Mit ihr spielt der Installer die fertige "
                         "Firmware direkt auf (NIs Updater-Programm wird dann nicht gebraucht). Die Datei gibt es kostenlos bei "
                         "Native Instruments; sie wird nur auf diesem Rechner gelesen.\n\nJetzt die heruntergeladene Datei "
                         "(ZIP oder DeviceUpdater.exe) auswählen?",
                         "The file of NI's Device Updater 1.2.0 was not found. With it the installer writes the finished "
                         "firmware directly (NI's updater program is then not needed). The file is a free download from Native "
                         "Instruments; it is only read on this computer.\n\nSelect the downloaded file (ZIP or "
                         "DeviceUpdater.exe) now?"),
    "updater_pick_bad": ("In dieser Datei wurde die Firmware 42 für den Z2 nicht gefunden. Erwartet wird NIs Device Updater "
                         "(getestet: 1.2.0 und 1.7.0) als ZIP-Datei oder DeviceUpdater.exe.",
                         "Firmware 42 for the Z2 was not found in this file. Expected is NI's Device Updater (tested: 1.2.0 and "
                         "1.7.0) as ZIP file or DeviceUpdater.exe."),
    "updater_pick_title": ("Datei von NIs Device Updater auswählen", "Select the file of NI's Device Updater"),
    "variant_write": ("\nSchreibe %s über die Bridge ..." % FW_NAME, "\nWriting %s through the bridge ..." % FW_NAME),
    "variant_done": ("\nFertig: %s ist installiert und geprüft. NIs Updater-Programm wird nicht gebraucht." % FW_NAME,
                     "\nDone: %s is installed and verified. NI's updater program is not needed." % FW_NAME),
    "variant_failed": ("\nDas Aufspielen über die Bridge hat nicht geklappt. Den Z2 aus- und wieder einschalten und diesen "
                       "Installer erneut starten: Er zeigt, was jetzt auf dem Gerät läuft. "
                       "Bitte die Datei '%s' aus dem Backup-Ordner an den Entwickler schicken." % BRIDGE_LOG,
                       "\nWriting through the bridge did not work. Switch the Z2 off and on and start this installer again: it "
                       "shows what is running on the unit now. Please send the file '%s' from the backup folder to the developer."
                       % BRIDGE_LOG),
    "variant_noreturn": ("\nDie Firmware wurde geschrieben und geprüft, aber der Z2 hat sich nach dem Neustart nicht gemeldet. "
                         "Bitte den Z2 aus- und einschalten und diesen Installer erneut starten. Meldet er sich gar nicht mehr, "
                         "läuft die Firmware auf dieser Platine nicht; dann hilft nur ein SPI-Programmer (Anleitung im Projekt "
                         "unter 'rescue'). Bitte die Datei '%s' an den Entwickler schicken." % BRIDGE_LOG,
                         "\nThe firmware was written and verified, but the Z2 did not come back after the restart. Please "
                         "switch the Z2 off and on and start this installer again. If it does not show up at all any more, the "
                         "firmware does not run on this board; then only an SPI programmer helps (guide in the project under "
                         "'rescue'). Please send the file '%s' to the developer." % BRIDGE_LOG),
    "bridge_off_try": ("\nDie Bridge wird über USB abgeschaltet (Flash lesen, 4 Byte schreiben, wieder lesen). Das dauert "
                       "einige Minuten. Bitte den Z2 so lange eingeschaltet lassen ...",
                       "\nSwitching the bridge off over USB (read the flash, write 4 bytes, read again). This takes a few "
                       "minutes. Please leave the Z2 switched on ..."),
    "bridge_off_ok": ("\nDer Zwischenschritt hat nicht geklappt, aber die Bridge wurde über USB sauber abgeschaltet. Bitte den "
                      "Z2 jetzt aus- und wieder einschalten: Es startet wieder die Werks-Firmware. "
                      "Bitte die Datei '%s' aus dem Backup-Ordner an den Entwickler schicken." % BRIDGE_LOG,
                      "\nThe intermediate step did not work, but the bridge was switched off cleanly over USB. Please switch "
                      "the Z2 off and on now: the factory firmware starts again. Please send the file '%s' from the backup "
                      "folder to the developer." % BRIDGE_LOG),
    "bridge_written": ("\nBridge geschrieben und geprüft. Probestart aktiv (Start %d von %d).",
                       "\nBridge written and verified. Trial start active (start %d of %d)."),
    "bridge_handoff": ("\nJETZT:\n  1. Den Z2 NICHT aus- und einschalten. Diesen Installer schließen.\n"
                       "  2. Erst jetzt NIs Device Updater starten (getestet: Version 1.2.0, enthält Firmware 42 für den Z2).\n"
                       "     Er zeigt 'Installed Firmware 1 / Newest Firmware 42'. Auf Update klicken und warten.\n"
                       "     Wirkt er danach still, ist er meist trotzdem fertig: dann einfach schließen.\n"
                       "  3. Den Updater schließen und diesen Installer erneut starten: Er erkennt die Firmware 42 und\n"
                       "     installiert %s.\n" % FW_NAME,
                       "\nNOW:\n  1. Do NOT switch the Z2 off and on. Close this installer.\n"
                       "  2. Only now start NI's Device Updater (tested: version 1.2.0, contains firmware 42 for the Z2).\n"
                       "     It shows 'Installed Firmware 1 / Newest Firmware 42'. Click update and wait.\n"
                       "     If it looks idle afterwards it is usually done anyway: just close it.\n"
                       "  3. Close the updater and start this installer again: it detects firmware 42 and\n"
                       "     installs %s.\n" % FW_NAME),
    "bridge_warn_gui": ("Zwischenschritt: Es wird eine kleine Bridge-Firmware in den Update-Platz geschrieben, "
                        "die Werks-Firmware bleibt unberührt. Danach den Z2 nicht aus- und einschalten, sondern NIs Device Updater "
                        "starten (getestet: 1.2.0), der dann Firmware 42 aufspielt. Rückweg, falls etwas nicht klappt: den Z2 bis zu "
                        "viermal aus- und einschalten oder SHIFT + SETTINGS beim Einschalten 5 s halten. Restrisiko: Bei einem "
                        "unbekannten Flash-Chip kann der Z2 auf der Bridge hängen bleiben, dann hilft nur ein SPI-Programmer.\n\n"
                        "Bridge jetzt schreiben?",
                        "Intermediate step: a small bridge firmware is written into the update slot, the factory "
                        "firmware stays untouched. Afterwards do not switch the Z2 off and on but start NI's Device Updater "
                        "(tested: 1.2.0), which then installs firmware 42. Way back if something fails: switch the Z2 off and on up "
                        "to four times or hold SHIFT + SETTINGS for 5 s while switching on. Remaining risk: with an unknown flash "
                        "chip the Z2 can hang on the bridge; then only an SPI programmer helps.\n\nWrite the bridge now?"),
    "bridge_fallback": ("\nDer Zwischenschritt hat nicht geklappt. Rückweg: den Z2 bis zu viermal aus- und einschalten, bis der "
                        "Installer wieder die Werks-Firmware meldet (die Bridge löscht sich dann selbst), oder SHIFT + SETTINGS beim "
                        "Einschalten 5 s halten. Danach läuft wieder die Werks-Firmware. "
                        "Bitte die Datei '%s' aus dem Backup-Ordner an den Entwickler schicken." % BRIDGE_LOG,
                        "\nThe intermediate step did not work. Way back: switch the Z2 off and on up to four times until the "
                        "installer reports the factory firmware again (the bridge then deletes itself), or hold SHIFT + SETTINGS "
                        "for 5 s while switching on. The factory firmware then runs again. "
                        "Please send the file '%s' from the backup folder to the developer." % BRIDGE_LOG),
    "bridge_refresh_ask": ("\nDie Bridge ist ein älterer Stand oder hat schon %d von %d Starts verbraucht. Neu aufspielen (setzt den "
                           "Zähler zurück)? %s eintippen, sonst Abbruch: ",
                           "\nThe bridge is an older build or has already used %d of %d starts. Write it again (resets the "
                           "counter)? Type %s, anything else cancels: "),
    "need_usb": ("Für macOS/Linux fehlt das Python-Paket 'pyusb' bzw. 'libusb-package' (pip install pyusb libusb-package).",
                 "On macOS/Linux the Python packages 'pyusb' and 'libusb-package' are required (pip install pyusb libusb-package)."),
}
# --- Texte des Zwischenschritts, Stand Tester 2 (01.12.2026): Weg mit der Device-Updater-Datei, Bridge v2
T.update({
    "verdict_bridge": ("\nErgebnis: Dieser Z2 hat keine Firmware 42 im Speicher. Mit dem ZWISCHENSCHRITT geht "
                       "es trotzdem: Der Installer spielt eine kleine Bridge-Firmware auf und danach über sie %s. Dafür "
                       "braucht er die Datei von NIs Device Updater (siehe Zeile oben; Menüpunkt 3 startet den Zwischenschritt)." % FW_NAME,
                       "\nResult: this Z2 has no firmware 42 in memory. The INTERMEDIATE STEP still works: the "
                       "installer writes a small bridge firmware and then, through it, %s. For that it needs the file of NI's "
                       "Device Updater (see the line above; menu item 3 starts the intermediate step)." % FW_NAME),
    "bridge_warn": ("\nZWISCHENSCHRITT - bitte lesen:\n"
                    "  - Es wird eine kleine Bridge-Firmware in den Update-Platz geschrieben. Die Werks-Firmware bleibt unberührt.\n"
                    "  - Mit der Datei von NIs Device Updater schreibt der Installer danach sofort %s über die Bridge.\n"
                    "    Ohne die Datei (nur bei Werks-Firmware 30): Z2 NICHT aus- und einschalten, NIs Device Updater starten,\n"
                    "    der Firmware 42 aufspielt, dann diesen Installer erneut starten.\n"
                    "  - Rückwege, solange die Bridge läuft: Der Installer kann sie über USB abschalten; oder den Z2 viermal\n"
                    "    aus- und einschalten (die Bridge löscht sich selbst); oder SHIFT + SETTINGS beim Einschalten 5 s halten.\n"
                    "  - Restrisiko: Startet die neue Firmware auf deinem Gerät gar nicht, hilft nur ein SPI-Programmer.\n"
                    "    Installiere nur, wenn du das in Kauf nimmst.\n" % FW_NAME,
                    "\nINTERMEDIATE STEP - please read:\n"
                    "  - A small bridge firmware is written into the update slot. The factory firmware stays untouched.\n"
                    "  - With the file of NI's Device Updater the installer then writes %s through the bridge at once.\n"
                    "    Without the file (factory firmware 30 only): do NOT switch the Z2 off and on, start NI's Device Updater,\n"
                    "    which installs firmware 42, then start this installer again.\n"
                    "  - Ways back while the bridge runs: the installer can switch it off over USB; or switch the Z2 off and on\n"
                    "    four times (the bridge deletes itself); or hold SHIFT + SETTINGS for 5 s while switching on.\n"
                    "  - Remaining risk: if the new firmware does not start on your unit at all, only an SPI programmer helps.\n"
                    "    Only install if you accept that.\n" % FW_NAME),
    "bridge_warn_gui": ("Zwischenschritt: Es wird eine kleine Bridge-Firmware in den Update-Platz geschrieben, "
                        "die Werks-Firmware bleibt unberührt. Mit der Datei von NIs Device Updater schreibt der Installer danach "
                        "sofort %s über die Bridge. Rückwege, solange die Bridge läuft: Abschalten über USB durch den Installer, "
                        "viermal aus- und einschalten oder SHIFT + SETTINGS beim Einschalten 5 s halten. Restrisiko: Startet die "
                        "neue Firmware auf deinem Gerät gar nicht, hilft nur ein SPI-Programmer.\n\nJetzt beginnen?" % FW_NAME,
                        "Intermediate step: a small bridge firmware is written into the update slot, the "
                        "factory firmware stays untouched. With the file of NI's Device Updater the installer then writes %s "
                        "through the bridge at once. Ways back while the bridge runs: switch-off over USB by the installer, "
                        "switching off and on four times, or holding SHIFT + SETTINGS for 5 s while switching on. Remaining "
                        "risk: if the new firmware does not start on your unit at all, only an SPI programmer helps.\n\n"
                        "Start now?" % FW_NAME),
    "bridge_untested": ("\nACHTUNG: Werks-Firmware %d ist NOCH NICHT an einem Gerät erprobt. Diese Geräte haben eine neuere Platine "
                        "mit einem anderen Flash-Chip (Macronix). Bridge und neue Firmware kennen ihn, gelaufen sind sie darauf "
                        "aber noch nie. Bitte NUR testen, wenn du einen SPI-Programmer (3,3 V, SOIC-8-Klemme) hast und damit "
                        "umgehen kannst: Startet die neue Firmware nicht, ist er der einzige Rückweg.\n"
                        "Bitte schicke danach die Datei '%s' aus dem Backup-Ordner.\n"
                        "Zum Fortfahren bitte %s eintippen (alles andere bricht ab): ",
                        "\nWARNING: factory firmware %d has NOT been tested on any unit yet. These units have a newer board with "
                        "a different flash chip (Macronix). The bridge and the new firmware know it, but they have never run on "
                        "it. Please test ONLY if you have an SPI programmer (3.3 V, SOIC-8 clip) and know how to use it: if the "
                        "new firmware does not start, it is the only way back.\n"
                        "Please send the file '%s' from the backup folder afterwards.\n"
                        "Type %s to continue (anything else cancels): "),
})

# --- Normaler Installer seit 03.12.2026: Bridge im Programm, nur unter Windows
T.update({
    "verdict_bridge_nofile": (
        ("\nErgebnis: Dieser Z2 läuft noch mit seiner Werks-Firmware (30 oder 51). Für diese Geräte braucht der Installer "
         "den Zwischenschritt über die Bridge, und den gibt es bisher nur im Windows-Installer. Bitte den Windows-Installer "
         "benutzen. Bei Werks-Firmware 51 NIE NIs Updater-Programm benutzen. Es wird nichts geschrieben.")
        if sys.platform != "win32" else
        ("\nErgebnis: Dieser Z2 läuft noch mit seiner Werks-Firmware. Die Bridge-Datei im Programm fehlt oder stimmt nicht. "
         "Bitte das Paket neu herunterladen und vollständig entpacken. Es wird nichts geschrieben."),
        ("\nResult: this Z2 still runs its factory firmware (30 or 51). For these units the installer needs the "
         "intermediate step through the bridge, which so far exists only in the Windows installer. Please use the Windows "
         "installer. On factory firmware 51 NEVER use NI's updater program. Nothing is written.")
        if sys.platform != "win32" else
        ("\nResult: this Z2 still runs its factory firmware. The bridge file inside the program is missing or wrong. "
         "Please download the package again and extract it completely. Nothing is written.")),
})

# --- Texte fuer Geraete mit Werks-Firmware 51, Stand 02.12.2026: eigene Portierung, keine Updater-Datei
T.update({
    "c_fw51": ("Patch-Datei für Werks-Firmware 51 liegt bei", "Patch file for factory firmware 51 is present"),
    "netmode_on": ("\nIn den gespeicherten Einstellungen dieses Z2 ist NIs versteckter Netzwerk-Modus eingeschaltet (oder war es "
                   "einmal). Damit verträgt sich %s nicht, deshalb wurde nichts weiter geschrieben. Der Installer hat versucht, "
                   "die Bridge über USB abzuschalten; bitte den Z2 aus- und wieder einschalten (falls er danach nicht normal "
                   "startet: viermal aus- und einschalten, jeweils 10 Sekunden warten). Bitte schicke die Datei '%s' aus dem "
                   "Backup-Ordner, dann schauen wir uns das an." % (FW_NAME, BRIDGE_LOG),
                   "\nThe stored settings of this Z2 have NI's hidden network mode switched on (or had it once). %s does not go "
                   "together with it, so nothing else was written. The installer tried to switch the bridge off over USB; "
                   "please switch the Z2 off and on (if it does not start normally afterwards: switch it off and on four times, "
                   "waiting 10 seconds each time). Please send the file '%s' from the backup folder and we will look into it."
                   % (FW_NAME, BRIDGE_LOG)),
    "bridge_warn": ("\nZWISCHENSCHRITT - bitte lesen:\n"
                    "  - Es wird eine kleine Bridge-Firmware in den Update-Platz geschrieben. Die Werks-Firmware bleibt unberührt.\n"
                    "  - Danach schreibt der Installer sofort %s über die Bridge: bei Werks-Firmware 51 gebaut aus der\n"
                    "    Werks-Firmware deines Geräts, bei Werks-Firmware 30 mit der Datei von NIs Device Updater.\n"
                    "    Nur bei Werks-Firmware 30 ohne diese Datei: Z2 NICHT aus- und einschalten, NIs Device Updater starten,\n"
                    "    der Firmware 42 aufspielt, dann diesen Installer erneut starten.\n"
                    "  - Rückwege, solange die Bridge läuft: Der Installer kann sie über USB abschalten; oder den Z2 viermal\n"
                    "    aus- und einschalten (die Bridge löscht sich selbst); oder SHIFT + SETTINGS beim Einschalten 5 s halten.\n"
                    "  - Restrisiko: Startet die neue Firmware auf deinem Gerät gar nicht, hilft nur ein SPI-Programmer.\n"
                    "    Installiere nur, wenn du das in Kauf nimmst.\n" % FW_NAME,
                    "\nINTERMEDIATE STEP - please read:\n"
                    "  - A small bridge firmware is written into the update slot. The factory firmware stays untouched.\n"
                    "  - Then the installer writes %s through the bridge at once: on factory firmware 51 built from the\n"
                    "    factory firmware of your unit, on factory firmware 30 with the file of NI's Device Updater.\n"
                    "    Only on factory firmware 30 without that file: do NOT switch the Z2 off and on, start NI's Device\n"
                    "    Updater, which installs firmware 42, then start this installer again.\n"
                    "  - Ways back while the bridge runs: the installer can switch it off over USB; or switch the Z2 off and on\n"
                    "    four times (the bridge deletes itself); or hold SHIFT + SETTINGS for 5 s while switching on.\n"
                    "  - Remaining risk: if the new firmware does not start on your unit at all, only an SPI programmer helps.\n"
                    "    Only install if you accept that.\n" % FW_NAME),
    "bridge_warn_gui": ("Zwischenschritt: Es wird eine kleine Bridge-Firmware in den Update-Platz geschrieben, "
                        "die Werks-Firmware bleibt unberührt. Danach schreibt der Installer sofort %s über die Bridge (bei "
                        "Werks-Firmware 51 gebaut aus der Werks-Firmware deines Geräts, bei Werks-Firmware 30 mit der Datei von "
                        "NIs Device Updater). Rückwege, solange die Bridge läuft: Abschalten über USB durch den Installer, "
                        "viermal aus- und einschalten oder SHIFT + SETTINGS beim Einschalten 5 s halten. Restrisiko: Startet die "
                        "neue Firmware auf deinem Gerät gar nicht, hilft nur ein SPI-Programmer.\n\nJetzt beginnen?" % FW_NAME,
                        "Intermediate step: a small bridge firmware is written into the update slot, the "
                        "factory firmware stays untouched. Then the installer writes %s through the bridge at once (on factory "
                        "firmware 51 built from the factory firmware of your unit, on factory firmware 30 with the file of NI's "
                        "Device Updater). Ways back while the bridge runs: switch-off over USB by the installer, switching off "
                        "and on four times, or holding SHIFT + SETTINGS for 5 s while switching on. Remaining risk: if the new "
                        "firmware does not start on your unit at all, only an SPI programmer helps.\n\n"
                        "Start now?" % FW_NAME),
    "variant_done": ("\nFertig: %s ist installiert und geprüft. NIs Updater-Programm wird nicht gebraucht." % FW_NAME,
                     "\nDone: %s is installed and verified. NI's updater program is not needed." % FW_NAME),
    "verdict_bridge51": ("\nErgebnis: Dieser Z2 hat Werks-Firmware 51 (neuere Platine). Mit dem ZWISCHENSCHRITT "
                         "geht es: Der Installer spielt eine kleine Bridge-Firmware auf, liest über sie die Werks-Firmware aus "
                         "deinem Gerät, baut daraus %s und schreibt sie. NIs Device Updater wird nicht gebraucht "
                         "(Menüpunkt 3 startet den Zwischenschritt)." % FW_NAME,
                         "\nResult: this Z2 has factory firmware 51 (later board). The INTERMEDIATE STEP works: "
                         "the installer writes a small bridge firmware, reads the factory firmware from your unit through it, "
                         "builds %s from it and writes it. NI's Device Updater is not needed (menu item 3 starts the "
                         "intermediate step)." % FW_NAME),
    "verdict_need_fw51": ("\nErgebnis: Dieser Z2 hat Werks-Firmware 51. Dafür fehlt die Patch-Datei (*.z2p51) neben dem Programm. "
                          "Bitte das vollständige Paket entpacken. Es wird nichts geschrieben.",
                          "\nResult: this Z2 has factory firmware 51. The patch file for it (*.z2p51) is missing next to the "
                          "program. Please extract the complete package. Nothing is written."),
    "fw51_read": ("\nLese die Werks-Firmware über die Bridge aus dem Z2 (zweimal, zum Vergleich) ...",
                  "\nReading the factory firmware from the Z2 through the bridge (twice, to compare) ..."),
    "bridge_no_fw_off": ("\nFür diesen Z2 gibt es keine passende Firmware: Seine Werks-Firmware ist nicht die bekannte Version 51, "
                         "oder die Patch-Datei fehlt. Es wurde nichts weiter geschrieben, und die Bridge wurde über USB sauber "
                         "abgeschaltet. Bitte den Z2 aus- und wieder einschalten: Er startet dann wieder mit der Werks-Firmware. "
                         "Bitte schicke die Datei '%s' aus dem Backup-Ordner." % BRIDGE_LOG,
                         "\nThere is no matching firmware for this Z2: its factory firmware is not the known version 51, or the "
                         "patch file is missing. Nothing else was written, and the bridge was switched off cleanly over USB. "
                         "Please switch the Z2 off and on: it then starts with the factory firmware again. Please send the "
                         "file '%s' from the backup folder." % BRIDGE_LOG),
    "bridge_no_fw": ("\nFür diesen Z2 gibt es keine passende Firmware, und die Bridge ließ sich nicht über USB abschalten. "
                     "WICHTIG: NICHT NIs Updater-Programm benutzen. Den Z2 viermal aus- und einschalten (jeweils 10 Sekunden "
                     "warten): Die Bridge löscht sich dann selbst, und die Werks-Firmware startet wieder. Bitte schicke die "
                     "Datei '%s' aus dem Backup-Ordner." % BRIDGE_LOG,
                     "\nThere is no matching firmware for this Z2, and the bridge could not be switched off over USB. "
                     "IMPORTANT: do NOT use NI's updater program. Switch the Z2 off and on four times (wait 10 seconds each "
                     "time): the bridge then deletes itself and the factory firmware starts again. Please send the file "
                     "'%s' from the backup folder." % BRIDGE_LOG),
    "bridge_untested": ("\nACHTUNG: Werks-Firmware %d ist NOCH NICHT an einem Gerät erprobt. Diese Geräte haben eine neuere Platine "
                        "mit einem anderen Flash-Chip (Macronix). Die neue Firmware wird aus der Werks-Firmware deines eigenen "
                        "Geräts gebaut und ist am Rechner geprüft, gelaufen ist sie auf einem solchen Gerät aber noch nie. "
                        "Bitte NUR testen, wenn du einen SPI-Programmer (3,3 V, SOIC-8-Klemme) hast und damit umgehen kannst: "
                        "Startet die neue Firmware nicht, ist er der einzige Rückweg.\n"
                        "Bitte schicke danach die Datei '%s' aus dem Backup-Ordner.\n"
                        "Zum Fortfahren bitte %s eintippen (alles andere bricht ab): ",
                        "\nWARNING: factory firmware %d has NOT been tested on any unit yet. These units have a newer board with "
                        "a different flash chip (Macronix). The new firmware is built from the factory firmware of your own "
                        "unit and has been checked on the computer, but it has never run on such a unit. Please test ONLY if "
                        "you have an SPI programmer (3.3 V, SOIC-8 clip) and know how to use it: if the new firmware does not "
                        "start, it is the only way back.\n"
                        "Please send the file '%s' from the backup folder afterwards.\n"
                        "Type %s to continue (anything else cancels): "),
})

LANG = 0

# Shown in English before every installation, whatever language is set. Only "I UNDERSTAND" continues.
DISCLAIMER = """
==============================================================================
  PLEASE READ BEFORE FLASHING
==============================================================================
  Z² Re:Connect is a private, non-commercial hobby project. Its only purpose
  is to keep old but good hardware - the Traktor Kontrol Z2 - in use with
  today's devices such as the iPad.

  - It is not affiliated with, endorsed or supported by Native Instruments.
  - There is no commercial background. Nothing is sold, nothing is offered
    as a product or service.
  - There is NO WARRANTY of any kind. You use this software and firmware
    entirely at your own risk. Nobody accepts any liability for damage to
    your device, loss of data or any other consequence.
  - Flashing a modified firmware can, in rare cases, leave a device unusable.

  If you do not know what you need this firmware for, do NOT install it.
==============================================================================
"""
DISCLAIMER_DE = """
==============================================================================
  BITTE VOR DEM AUFSPIELEN LESEN
==============================================================================
  Z² Re:Connect ist ein privates, nicht kommerzielles Hobbyprojekt. Sein
  einziger Zweck ist, alte, aber gute Hardware - den Traktor Kontrol Z2 - mit
  heutigen Geräten wie dem iPad weiter nutzen zu können.

  - Es steht in keiner Verbindung zu Native Instruments und wird von Native
    Instruments weder unterstützt noch empfohlen.
  - Es gibt keinen kommerziellen Hintergrund. Es wird nichts verkauft und
    nichts als Produkt oder Dienstleistung angeboten.
  - Es gibt KEINE GEWÄHRLEISTUNG irgendeiner Art. Du benutzt diese Software
    und Firmware vollständig auf eigene Gefahr. Niemand übernimmt eine Haftung
    für Schäden am Gerät, Datenverlust oder andere Folgen.
  - Das Aufspielen einer veränderten Firmware kann in seltenen Fällen ein
    Gerät unbrauchbar machen.

  Wenn du nicht weißt, wofür du diese Firmware brauchst, installiere sie NICHT.
==============================================================================
"""
DISCLAIMER_WORD = "I UNDERSTAND"


def disclaimer_text():
    """Der Hinweis in der gewaehlten Sprache (LANG 0 = Deutsch)."""
    return DISCLAIMER_DE if LANG == 0 else DISCLAIMER


def t(key, *a):
    s = T[key][LANG]
    return s % a if a else s


def say(key, *a):
    print(t(key, *a), flush=True)


class Z2Error(Exception):
    pass


# ----------------------------------------------------------------------------- Patch
def load_patch(path):
    raw = open(path, "rb").read()
    if raw[:8] != b"Z2PATCH1": raise Z2Error("bad patch file")
    n = struct.unpack_from("<I", raw, 8)[0]
    return json.loads(raw[12:12 + n].decode()), zlib.decompress(raw[12 + n:])


def apply_patch(head, body, src):
    """Baut das Ziel-Abbild. Gibt None zurueck, wenn Quelle oder Ergebnis nicht exakt passen."""
    if len(src) != head["source_size"] or hashlib.sha256(src).hexdigest() != head["source_sha256"]: return None
    out, i = bytearray(), 0
    while i < len(body):
        if body[i] == 0:
            off, n = struct.unpack_from("<II", body, i + 1); i += 9
            if off + n > len(src): return None
            out += src[off:off + n]
        elif body[i] == 1:
            n = struct.unpack_from("<I", body, i + 1)[0]; i += 5
            out += body[i:i + n]; i += n
        else:
            return None
    out = bytes(out)
    if len(out) != head["target_size"] or hashlib.sha256(out).hexdigest() != head["target_sha256"]: return None
    return out


def _here():
    return [getattr(sys, "_MEIPASS", ""), os.path.dirname(os.path.abspath(sys.argv[0])), os.path.dirname(os.path.abspath(__file__))]


def find_patches():
    """Alle Patch-Dateien des ersten Ordners, der welche hat. Alle muessen dasselbe Ziel-Abbild bauen."""
    for d in _here():
        ps = sorted(glob.glob(os.path.join(d, "*.z2patch")))
        if ps:
            pats = [load_patch(p) for p in ps]
            if len({h["target_sha256"] for h, _ in pats}) != 1: raise Z2Error("patch files build different targets")
            return pats
    raise Z2Error("patch file (*.z2patch) not found next to the program")


def find_fw51_patch():
    """(Kopf, Rumpf) der Patch-Datei fuer Werks-Firmware 51 oder None. Nur die Datei mit genau den erwarteten Pruefsummen."""
    for d in _here():
        if not d: continue
        for p in sorted(glob.glob(os.path.join(d, "*" + FW51_PATCH_EXT))):
            try: h, body = load_patch(p)
            except (OSError, ValueError, Z2Error, zlib.error): continue
            if (h.get("source_sha256") == FW51_FACTORY_SHA256 and h.get("source_size") == FW51_FACTORY_SIZE
                    and h.get("target_sha256") == FW51_TARGET_SHA256):
                return h, body
    return None


def find_fw51_updates():
    """Patch-Dateien fuer 51-Geraete, auf denen schon eine fruehere Z2-Re:Connect-Fassung fuer 51 laeuft:
    [(Kopf, Rumpf)], nur mit Quelle in FW51_OLD_TARGETS und Ziel FW51_TARGET_SHA256."""
    out = []
    for d in _here():
        if not d: continue
        for p in sorted(glob.glob(os.path.join(d, "*" + FW51_PATCH_EXT))):
            try: h, body = load_patch(p)
            except (OSError, ValueError, Z2Error, zlib.error): continue
            if h.get("source_sha256") in FW51_OLD_TARGETS and h.get("target_sha256") == FW51_TARGET_SHA256:
                out.append((h, body))
        if out: return out
    return out


def find_file(name):
    for d in _here():
        p = os.path.join(d, name)
        if d and os.path.isfile(p): return p
    return None


def default_updater_places():
    """Wo die Datei von NIs Device Updater 1.2.0 ueblicherweise liegt (vom Nutzer selbst geladen): neben dem
    Programm, in Downloads und auf dem Schreibtisch, als ZIP oder entpackt. Es wird nur gelesen."""
    home = os.path.expanduser("~")
    out = []
    for d in list(_here()) + [os.getcwd(), os.path.join(home, "Downloads"), os.path.join(home, "Desktop")]:
        for pat in ("DeviceUpdater*.zip", "Device*Updater*.zip", os.path.join("Device Updater", "DeviceUpdater.exe"),
                    "DeviceUpdater.exe", os.path.join("DeviceUpdater*", "Device Updater", "DeviceUpdater.exe")):
            for p in sorted(glob.glob(os.path.join(d, pat))):
                if p not in out and os.path.isfile(p): out.append(p)
    return out[:12]


def load_intro_frames():
    """intro.frames: b"Z2FRAMES", Anzahl, Bilddauer in ms, dann je Bild Laenge + PNG. Rueckgabe (pngs, ms) oder None."""
    p = find_file("intro.frames")
    if not p: return None
    raw = open(p, "rb").read()
    if raw[:8] != b"Z2FRAMES": return None
    n, ms = struct.unpack_from("<II", raw, 8)
    o, out = 16, []
    for _ in range(n):
        ln = struct.unpack_from("<I", raw, o)[0]; o += 4
        out.append(raw[o:o + ln]); o += ln
    return out, ms


_REV = bytes(int("{:08b}".format(b)[::-1], 2) for b in range(256))


def image_problems(img):
    """Pruefungen am Abbild selbst (XMOS-Upgrade-Abbild, jedes Byte bit-gespiegelt)."""
    if len(img) < 64 or len(img) > MAX_IMAGE: return "size %d" % len(img)
    if len(img) % XFER: return "length not a multiple of %d" % XFER
    plain = bytes(_REV[b] for b in img[:16])
    tag, size = struct.unpack_from("<I", plain, 0)[0], struct.unpack_from("<I", plain, 12)[0]
    if tag != 0x1A551E5: return "tag %08x" % tag
    if not 0 < size <= len(img): return "size field %d" % size
    for o in range(0, len(img) - 255, 256):
        if img[o:o + 256] == b"\xff" * 256: return "empty page at %#x" % o
    return None


# ----------------------------------------------------------------------------- Geraete-Zugriff
class WinBackend:
    """Windows: ueber den installierten NI-Treiber (Geraete-IOCTLs)."""
    I_INFO, I_DNLOAD, I_UPLOAD, I_GETSTATUS, I_CLRSTATUS, I_GETSTATE, I_RESET, I_GETDESC = \
        0x80862400, 0x80862408, 0x8086240C, 0x80862410, 0x80862414, 0x80862418, 0x80862424, 0x80892004

    def __init__(self):
        import ctypes, ctypes.wintypes as wt
        self.ct, self.wt = ctypes, wt
        self.k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        self.sa = ctypes.WinDLL("setupapi", use_last_error=True)
        class GUID(ctypes.Structure):
            _fields_ = [("d1", wt.DWORD), ("d2", wt.WORD), ("d3", wt.WORD), ("d4", ctypes.c_ubyte * 8)]
        class SPDID(ctypes.Structure):
            _fields_ = [("cbSize", wt.DWORD), ("g", GUID), ("Flags", wt.DWORD), ("r", ctypes.c_void_p)]
        self.GUID, self.SPDID = GUID, SPDID
        self.guid = GUID(0x938FA945, 0xD818, 0x48A1, (ctypes.c_ubyte * 8)(0xBE, 0x66, 0x69, 0x21, 0xB0, 0xD6, 0x49, 0xCF))
        self.sa.SetupDiGetClassDevsW.restype = ctypes.c_void_p
        self.sa.SetupDiGetClassDevsW.argtypes = [ctypes.POINTER(GUID), wt.LPCWSTR, wt.HWND, wt.DWORD]
        self.sa.SetupDiEnumDeviceInterfaces.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(GUID), wt.DWORD, ctypes.POINTER(SPDID)]
        self.sa.SetupDiGetDeviceInterfaceDetailW.argtypes = [ctypes.c_void_p, ctypes.POINTER(SPDID), ctypes.c_void_p, wt.DWORD, ctypes.POINTER(wt.DWORD), ctypes.c_void_p]
        self.sa.SetupDiDestroyDeviceInfoList.argtypes = [ctypes.c_void_p]
        self.k32.CreateFileW.restype = wt.HANDLE
        self.k32.CreateFileW.argtypes = [wt.LPCWSTR, wt.DWORD, wt.DWORD, ctypes.c_void_p, wt.DWORD, wt.DWORD, wt.HANDLE]
        self.k32.DeviceIoControl.argtypes = [wt.HANDLE, wt.DWORD, ctypes.c_void_p, wt.DWORD, ctypes.c_void_p, wt.DWORD, ctypes.POINTER(wt.DWORD), ctypes.c_void_p]
        self.k32.CloseHandle.argtypes = [wt.HANDLE]
        self.h = None

    def _paths(self):
        ct, wt = self.ct, self.wt
        hs = self.sa.SetupDiGetClassDevsW(ct.byref(self.guid), None, None, 0x12)
        out, i = [], 0
        while True:
            d = self.SPDID(); d.cbSize = ct.sizeof(d)
            if not self.sa.SetupDiEnumDeviceInterfaces(hs, None, ct.byref(self.guid), i, ct.byref(d)): break
            i += 1; need = wt.DWORD()
            self.sa.SetupDiGetDeviceInterfaceDetailW(hs, ct.byref(d), None, 0, ct.byref(need), None)
            buf = ct.create_string_buffer(need.value); struct.pack_into("I", buf, 0, 8)
            if self.sa.SetupDiGetDeviceInterfaceDetailW(hs, ct.byref(d), buf, need, None, None):
                out.append(ct.wstring_at(ct.addressof(buf) + 4))
        self.sa.SetupDiDestroyDeviceInfoList(hs)
        low = [p.lower() for p in out]
        return [p for p, l in zip(out, low) if "vid_17cc" in l and (("pid_1130" in l and "mi_03" in l) or "pid_1132" in l)]

    def count(self):
        return len(self._paths())

    def open(self):
        self.close()
        ps = self._paths()
        if len(ps) != 1: raise Z2Error("nodev" if not ps else "multi")
        h = self.k32.CreateFileW(ps[0], 0xC0000000, 3, None, 3, 0, None)
        if h in (None, self.wt.HANDLE(-1).value): raise Z2Error("open failed (%d)" % self.ct.get_last_error())
        self.h = h
        dd = self._io(self.I_GETDESC, struct.pack("<IBBH", 0, 1, 0, 0), 18)
        vid, pid, bcd = struct.unpack_from("<HHH", dd, 8)
        return {"vid": vid, "pid": pid, "bcd": bcd}

    def close(self):
        if self.h: self.k32.CloseHandle(self.h); self.h = None

    def _io(self, code, inb=b"", outlen=0):
        ct = self.ct
        ib = ct.create_string_buffer(inb, len(inb)) if inb else None
        ob = ct.create_string_buffer(outlen) if outlen else None
        got = self.wt.DWORD()
        if not self.k32.DeviceIoControl(self.h, code, ib, len(inb), ob, outlen, ct.byref(got), None):
            raise OSError("device request %08x failed (%d)" % (code, ct.get_last_error()))
        return ob.raw[:got.value] if ob else b""

    def get_state(self): return self._io(self.I_GETSTATE, outlen=1)[0]
    def get_status(self): return self._io(self.I_GETSTATUS, outlen=6)
    def clr_status(self): self._io(self.I_CLRSTATUS)
    def abort(self): self._io(0x8086241C)
    def upload(self, block): return self._io(self.I_UPLOAD, struct.pack("<H", block), XFER)
    def dnload(self, block, data): self._io(self.I_DNLOAD, struct.pack("<HH", block, len(data)) + data + bytes(512 - len(data)))
    def reset(self):
        try: self._io(self.I_RESET)
        except OSError: pass                      # the device drops off the bus while answering


class UsbBackend:
    """macOS / Linux: USB-DFU-Anfragen direkt ueber libusb (pyusb)."""
    def __init__(self):
        try:
            import usb.core, usb.util
        except ImportError:
            raise Z2Error(t("need_usb"))
        self.usb = usb
        try:
            import libusb_package
            self._find = libusb_package.find
        except ImportError:
            self._find = usb.core.find
        self.dev, self.intf = None, None

    def _devs(self):
        return [d for d in self._find(find_all=True, idVendor=VID) if d.idProduct in (PID_RUN, PID_DFU)]

    def count(self):
        return len(self._devs())

    def open(self):
        self.close()
        ds = self._devs()
        if len(ds) != 1: raise Z2Error("nodev" if not ds else "multi")
        self.dev = ds[0]
        self.intf = None
        for cfg in self.dev:
            for i in cfg:
                if i.bInterfaceClass == 0xFE and i.bInterfaceSubClass == 1: self.intf = i.bInterfaceNumber
        if self.intf is None: raise Z2Error("no DFU interface")
        try:
            if self.dev.is_kernel_driver_active(self.intf): self.dev.detach_kernel_driver(self.intf)
        except (NotImplementedError, self.usb.core.USBError):
            pass
        try: self.usb.util.claim_interface(self.dev, self.intf)
        except self.usb.core.USBError: pass
        return {"vid": self.dev.idVendor, "pid": self.dev.idProduct, "bcd": self.dev.bcdDevice}

    def close(self):
        if self.dev is not None:
            try: self.usb.util.dispose_resources(self.dev)
            except Exception: pass
        self.dev = None

    # The first DNLOAD block erases the whole upgrade slot before its status stage (old image 64 KiB
    # + slot 128 KiB = 48 x 4 KiB erases: about 2.4 s typical, up to about 10 s on a slow chip;
    # measured 25.11.2026 on the bridge). 5 s was too tight, so OUT requests get 30 s.
    OUT_TIMEOUT_MS = 30000

    def _out(self, req, value, data=b""):
        try: self.dev.ctrl_transfer(0x21, req, value, self.intf, data, self.OUT_TIMEOUT_MS)
        except self.usb.core.USBError as e: raise OSError(str(e))

    def _in(self, req, value, n):
        try: return bytes(self.dev.ctrl_transfer(0xA1, req, value, self.intf, n, 5000))
        except self.usb.core.USBError as e: raise OSError(str(e))

    def get_state(self): return self._in(5, 0, 1)[0]
    def get_status(self): return self._in(3, 0, 6)
    def clr_status(self): self._out(4, 0)
    def abort(self): self._out(6, 0)
    def upload(self, block): return self._in(2, block, XFER)
    def dnload(self, block, data): self._out(1, block, data)
    def reset(self):
        try: self._out(0xF0, 0)                   # XMOS: restart
        except OSError: pass


def make_backend():
    return WinBackend() if sys.platform == "win32" else UsbBackend()


# ----------------------------------------------------------------------------- Ablauf
class Installer:
    def __init__(self, backend, backup_dir, ask=input, sleep=time.sleep):
        self.b, self.backup_dir, self.ask, self.sleep = backend, backup_dir, ask, sleep
        self.on_progress = None                   # GUI: Fortschritt 0..100 beim Schreiben
        self.last_backup = None
        self.patches = find_patches()
        self.target_sha = self.patches[0][0]["target_sha256"]
        self.updater_path = os.environ.get(UPDATER_ENV) or None   # NIs Device Updater (Datei des Nutzers), sonst Suche

    # --- Geraet
    def connect(self):
        try:
            info = self.b.open()
        except Z2Error as e:
            if str(e) == "nodev":
                raise Z2Error(t("nodev") + ("\n" + t("nodev_win") if sys.platform == "win32" else ""))
            if str(e) == "multi": raise Z2Error(t("multi"))
            raise
        if info["vid"] != VID or info["pid"] not in (PID_RUN, PID_DFU): raise Z2Error(t("nodev"))
        say("found", info["vid"], info["pid"], info["bcd"])
        self.bcd = info["bcd"]
        self.diag = ["%s %s, %s, USB %04x:%04x, bcdDevice 0x%04x" % (PRODUCT, VERSION, sys.platform, info["vid"], info["pid"], info["bcd"])]
        return info

    def _note(self, msg):
        """Diagnose-Zeile (geht bei leerer Firmware in Z2-ReConnect-Diagnose.txt im Backup-Ordner)."""
        if not hasattr(self, "diag"): self.diag = []
        self.diag.append(msg)
        print("[diag] " + msg, file=sys.stderr, flush=True)

    def _write_diag(self):
        try:
            os.makedirs(self.backup_dir, exist_ok=True)
            p = os.path.join(self.backup_dir, "Z2-ReConnect-Diagnose.txt")
            open(p, "w", encoding="utf-8").write("\n".join(getattr(self, "diag", [])) + "\n")
        except OSError:
            pass

    def _idle(self):
        """Bringt die DFU-Schnittstelle in den Ruhezustand (nach dem Start steht sie oft auf dfuERROR)."""
        for _ in range(5):
            try: st = self.b.get_state()
            except OSError as e: st = STATE_ERROR; self._note("get_state: %s" % e)
            self._note("state %s" % st)
            if st in (0, STATE_IDLE): return
            if st in (3, 4, 5, 6, 7):                 # a download/manifestation of ANOTHER program is running
                raise Z2Error(t("busy_other"))
            try:
                if st == 9: self.b.abort()            # dfuUPLOAD-IDLE -> ABORT (like z2_bridge_trial.idle)
                else: self.b.clr_status()             # dfuERROR (or unknown) -> CLRSTATUS
            except (OSError, AttributeError): pass
            self.sleep(0.5)

    def _read_once(self):
        self._idle()
        data, block = bytearray(), 0
        while True:
            chunk = self.b.upload(block)
            if block == 0: self._note("upload block 0: %d bytes" % len(chunk))
            data += chunk; block += 1
            if len(chunk) < XFER: break
            if len(data) > MAX_IMAGE: raise Z2Error("image too large")
        self._idle()
        return bytes(data)

    def read_firmware(self, passes=2, allow_empty=False):
        """Liest die Firmware; direkt nach dem Start liefert der Z2 manchmal 0 Bytes, dann nochmal versuchen.
        allow_empty: bei einer fuer den Zwischenschritt freigegebenen Werks-Version ist "leer" ein gueltiges
        Ergebnis - aber nur, wenn ALLE Durchgaenge mit allen Wiederholungen leer sind (sonst Fehler)."""
        got = []
        for n in range(passes):
            say("reading", n + 1)
            data = b""
            for attempt in range(4):
                try:
                    data = self._read_once()
                except OSError as e:
                    self._note("read error: %s" % e)
                    if attempt == 3: self._write_diag(); raise Z2Error(t("read_fail", e))
                    data = b""
                if data: break
                self.sleep(3)
            if not data:
                try:
                    st = self.b.get_status()
                    self._note("status %s" % st.hex())
                except OSError as e:
                    st = None; self._note("get_status: %s" % e)
                self._write_diag()
                if allow_empty and st is not None and st[0] == 0:
                    got.append(b""); continue
                bcd = getattr(self, "bcd", 42)
                if bcd in FACTORY_BCD_OK: raise Z2Error(t("verdict_bridge_nofile").strip())
                raise Z2Error(t("read_empty") if bcd == 42 else t("read_empty_ver", bcd))
            got.append(data)
        if any(g != got[0] for g in got): raise Z2Error(t("read_diff"))
        return got[0]

    def classify(self, img):
        """target: neue Firmware schon drin · source: NI-Firmware 42 · older: aeltere Z² Re:Connect-Version · unknown"""
        sha = hashlib.sha256(img).hexdigest()
        if sha in (self.target_sha, VARIANT_SHA256, FW51_TARGET_SHA256): return "target"   # VARIANT: mit Macronix-Eintrag; FW51: Portierung
        if sha in FW51_OLD_TARGETS:                      # 51-Geraet mit frueherer 51er-Fassung: nur mit *.z2p51
            return "older" if any(h["source_sha256"] == sha for h, _ in find_fw51_updates()) else "unknown"
        for h, _ in self.patches:
            if sha == h["source_sha256"]: return "source" if sha == NI42_SHA256 else "older"
        return "unknown"

    def build(self, img):
        """Neues Abbild fuer das Abbild im Geraet, immer in derselben Familie: 51er-Fassung bleibt 51er-Fassung,
        Macronix-Variante bleibt Variante, sonst die normale Fassung auf Basis der Firmware 42. None: nicht moeglich."""
        sha = hashlib.sha256(img).hexdigest()
        if sha in FW51_OLD_TARGETS:
            for h, body in find_fw51_updates():
                if sha == h["source_sha256"]:
                    new = apply_patch(h, body, img)
                    return new if new is not None and hashlib.sha256(new).hexdigest() == FW51_TARGET_SHA256 else None
            return None
        for h, body in self.patches:
            if sha == h["source_sha256"]:
                new = apply_patch(h, body, img)
                if sha in OLD_VARIANTS and new is not None:      # Variante: wieder mit Macronix-Eintrag
                    try: new, _info = z2_macronix.macronix_variant(new)
                    except ValueError: return None
                    if hashlib.sha256(new).hexdigest() != VARIANT_SHA256: return None
                return new
        return None

    # --- Pruefung
    def check(self, quiet_backup=False):
        """Sicherheitspruefung. Schreibt nichts auf den Z2. Rueckgabe: (art, abbild, neues_abbild).
        Die gelesene Firmware wird IMMER sofort als Backup gespeichert (Pflicht, nicht abschaltbar).
        Klappt das nicht, bricht die Pruefung mit Fehler ab, und es kann nichts installiert werden."""
        self.connect()
        if self.bcd == BRIDGE_BCD or self.bcd in BRIDGE_BCD_OLD:
            return self._check_bridge()
        if self.bcd in FACTORY_BCD_BLOCKED and self.bridge_image() is not None:
            self._log("check: factory firmware %d (bcdDevice 0x%04x) - intermediate step BLOCKED for this version"
                      % (FACTORY_BCD_BLOCKED[self.bcd], self.bcd))
            say("bridge_blocked", FACTORY_BCD_BLOCKED[self.bcd])
        eligible = (self.bridge_image() is not None and self.bcd not in FACTORY_BCD_BLOCKED
                    and (self.bcd in FACTORY_BCD_OK or self.bcd in FACTORY_BCD_TESTER))
        img = self.read_firmware(allow_empty=eligible)
        if not img:
            return self._check_factory_empty()
        self.save_backup(img)
        kind = self.classify(img)
        if eligible and kind == "unknown":
            return self._check_factory_junk(img)
        new = self.build(img) if kind in ("source", "older") else None
        say("fw_is", t(KIND_TEXT[kind]),
            len(img), hashlib.sha256(img).hexdigest())
        results = [("c_dev", True), ("c_read", True), ("c_backup", True), ("c_struct", image_problems(img) is None)]
        if kind != "target":
            results += [("c_known", kind in ("source", "older")),
                        ("c_build", new is not None and image_problems(new) is None)]
        for key, good in results: print(t("ok" if good else "bad") + t(key))
        if kind == "target": say("verdict_done")
        elif all(g for _, g in results): say("verdict_update" if kind == "older" else "verdict_ok")
        else:
            say("verdict_no"); new = None
            kind = "unknown"
        return kind, img, new

    # --- Backup
    def save_backup(self, img):
        os.makedirs(self.backup_dir, exist_ok=True)
        sha = hashlib.sha256(img).hexdigest()
        for p in glob.glob(os.path.join(self.backup_dir, "*_%s.z2backup" % sha[:12])):
            if open(p, "rb").read() == img:
                say("backup_same", p); self.last_backup = p; return p
        path = os.path.join(self.backup_dir, "Z2_%s_%s.z2backup" % (time.strftime("%Y-%m-%d_%H%M%S"), sha[:12]))
        with open(path, "wb") as f: f.write(img)
        if open(path, "rb").read() != img: raise Z2Error("backup file could not be written correctly")
        with open(path + ".txt", "w", encoding="utf-8") as f:
            f.write("Traktor Kontrol Z2 firmware backup\nsha256 %s\nbytes %d\nfirmware %s\n" %
                    (sha, len(img), self.classify(img)))
        say("backup_saved", path)
        self.last_backup = path
        return path

    def backup(self):
        self.connect()
        return self.save_backup(self.read_firmware())

    # --- Schreiben
    def _wait(self, want, timeout):
        t0 = time.time()
        while True:
            st = self.b.get_status()
            if st[0] != 0: raise Z2Error("DFU status %d, state %d" % (st[0], st[4]))
            if st[4] in want: return st[4]
            if st[4] == STATE_ERROR: raise Z2Error("DFU error state (status 0)")   # never wanted: stop at once
            if time.time() - t0 > timeout: raise Z2Error("timeout, state %d" % st[4])
            self.sleep(max(st[1] | st[2] << 8 | st[3] << 16, 1) / 1000.0)

    def write(self, img):
        """Schreibt ein Abbild. Der Werks-Bereich des Z2 wird dabei nie beruehrt."""
        if image_problems(img): raise Z2Error("image check failed: %s" % image_problems(img))
        self._idle()
        say("writing", len(img))
        n = len(img) // XFER
        for blk in range(n):
            self.b.dnload(blk, img[blk * XFER:(blk + 1) * XFER])
            if blk == 0 and getattr(self, "quirk_retry", False):
                # NIs Werks-/42-Firmware: DNLOAD aus appIDLE -> dfuERROR (Status 0), es wurde NICHTS geschrieben.
                # Genau einmal: CLRSTATUS (-> dfuIDLE) und Block 0 noch einmal. Jeder weitere Fehler bricht ab.
                st = self.b.get_status()
                if st[0] == 0 and st[4] == STATE_ERROR:
                    self._note("dnload block 0: dfuERROR/status 0 (NI quirk) -> CLRSTATUS, retry once")
                    self.b.clr_status()
                    if self.b.get_state() != STATE_IDLE: raise Z2Error("DFU not idle after CLRSTATUS")
                    self.b.dnload(0, img[:XFER])
            self._wait((STATE_DNLOAD_IDLE,), 30)
            if blk % 16 == 0 or blk == n - 1:
                if self.on_progress: self.on_progress((blk + 1) * 100 // n)
                else: sys.stdout.write(t("progress", (blk + 1) * 100 // n)); sys.stdout.flush()
        if not self.on_progress: print()
        self.b.dnload(n, b"")
        st = self._wait((STATE_IDLE, 7, 8), 60)
        if st != STATE_IDLE:
            try: self.b.clr_status()
            except OSError: pass

    def restart(self, wait=30):
        say("restart")
        self.b.reset(); self.b.close()
        self.sleep(4)
        say("wait")
        for _ in range(wait):
            try:
                if self.b.count() == 1:
                    self.sleep(2); self.b.open(); return True
            except (OSError, Z2Error):
                pass
            self.sleep(1)
        return False

    def write_and_verify(self, img):
        self.write(img)
        if not self.restart(): raise Z2Error(t("no_return"))
        say("verify")
        back = self.read_firmware(passes=1)
        return back == img

    def _ask(self, prompt, key):
        """key: disclaimer | confirm | tester | junk | refresh. The GUI answers by key (ask.keyed = True)."""
        f = self.ask
        return f(prompt, key) if getattr(f, "keyed", False) else f(prompt)

    def accept_disclaimer(self):
        print(disclaimer_text())
        a = self._ask(t("disclaimer_ask", DISCLAIMER_WORD), "disclaimer")
        return " ".join(a.strip().upper().split()) == DISCLAIMER_WORD

    def confirm(self):
        print(t("warn"))
        return self._ask(t("confirm", t("yes_word")), "confirm").strip().upper() == t("yes_word")

    def install(self, expect_kind=None):
        kind, img, new = self.check()
        if expect_kind is not None and kind != expect_kind:
            say("kind_changed"); return False
        if kind in ("factory_empty", "factory_junk"): return self.install_bridge(new, junk=kind == "factory_junk")
        if kind in ("bridge", "bridge_other"): return self.bridge_followup(kind, new)
        if kind == "target": return True
        if new is None: return False
        backup_path = self.last_backup                  # von check() gespeichert
        if not backup_path or not os.path.isfile(backup_path) or open(backup_path, "rb").read() != img:
            raise Z2Error("no valid backup - nothing written")
        if not self.accept_disclaimer():
            say("cancel"); return False
        if not self.confirm():
            say("cancel"); return False
        try:
            good = self.write_and_verify(new)
        except (OSError, Z2Error) as e:
            say("err", e); good = False
            reachable = False
            try: reachable = self.b.count() == 1
            except OSError: pass
            if not reachable:                      # nichts erreichbar: kein automatischer Versuch
                say("backup_saved", backup_path); return False
        if good:
            say("verify_ok"); say("done"); return True
        say("verify_bad"); say("auto_restore")
        try:
            self.connect()
            if self.write_and_verify(img):
                say("restore_ok"); return False
        except (OSError, Z2Error) as e:
            say("err", e)
        say("restore_bad", backup_path)
        return False

    # --- Zwischenschritt "Bridge"
    def bridge_image(self):
        """Die Bridge-Datei neben dem Programm, nur wenn ihre Pruefsumme genau stimmt (sonst None).
        Nur unter Windows (NIs Treiber): der Weg mit libusb (macOS/Linux) ist noch nicht am Geraet erprobt."""
        if not hasattr(self, "_bridge"):
            self._bridge = None
            p = find_file(BRIDGE_FILE) if sys.platform == "win32" else None
            if p:
                d = open(p, "rb").read()
                if hashlib.sha256(d).hexdigest() == BRIDGE_SHA256 and image_problems(d) is None and len(d) % 256 == 0:
                    self._bridge = d
        return self._bridge

    def _log(self, msg):
        """Protokoll des Zwischenschritts (ohne Seriennummer, ohne Firmware-Bytes) im Backup-Ordner."""
        self._note(msg)
        try:
            os.makedirs(self.backup_dir, exist_ok=True)
            with open(os.path.join(self.backup_dir, BRIDGE_LOG), "a", encoding="utf-8") as f:
                f.write("%s  %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg))
        except OSError:
            pass

    def bridge_query(self):
        """Probestart-Bericht der Bridge (UPLOAD-Block TRIAL_QUERY, aendert nichts). None = keine Bridge."""
        self._idle()
        try:
            r = self.b.upload(TRIAL_QUERY)
        except OSError as e:
            self._note("bridge query: %s" % e); return None
        if len(r) != 16 or r[:4] != b"Z2PB":
            try: self.b.abort()
            except (OSError, AttributeError): pass
            return None
        return {"state": r[4], "starts": r[5], "max": r[6], "result": r[7]}

    def _check_factory_empty(self):
        ver = FACTORY_BCD_OK.get(self.bcd) or FACTORY_BCD_TESTER.get(self.bcd)
        say("fw_is", t("fw_factory_empty", ver), 0, "-")
        self._log("check: factory firmware %d (bcdDevice 0x%04x), update slot empty, %s" % (
            ver, self.bcd, "tested version" if self.bcd in FACTORY_BCD_OK else "UNTESTED version (tester confirmation needed)"))
        bimg = self.bridge_image()
        results = [("c_dev", True), ("c_empty_twice", True), ("c_factory_ver", True), ("c_bridge_file", bimg is not None)]
        if self.bcd in FACTORY_BCD_FW51:
            # Werks-Firmware 51: die neue Firmware wird aus dem Werks-Abbild des Geraets gebaut, keine Updater-Datei
            p51 = find_fw51_patch()
            results.append(("c_fw51", p51 is not None))
            self._log("check: patch for factory firmware 51: %s" % ("present" if p51 else "MISSING"))
            for key, good in results: print(t("ok" if good else "bad") + t(key))
            if bimg is None:
                say("verdict_bridge_nofile"); return "unknown", b"", None
            if p51 is None:
                say("verdict_need_fw51"); return "unknown", b"", None
            say("verdict_bridge51")
            return "factory_empty", b"", bimg
        var, why = self.variant_image()
        results.append(("c_updater", var is not None))
        self._log("check: Device Updater file: %s" % ("found, firmware 42 verified" if var is not None else why))
        for key, good in results: print(t("ok" if good else "bad") + t(key))
        if bimg is None:
            say("verdict_bridge_nofile"); return "unknown", b"", None
        if var is None and self.bcd not in FACTORY_BCD_OK:
            # unerprobte Werks-Version (anderer Flash-Chip moeglich): nie ohne die fertige Firmware anfangen
            say("updater_hint"); say("verdict_need_updater"); return "unknown", b"", None
        if var is None: say("updater_hint")
        say("verdict_bridge")
        return "factory_empty", b"", bimg

    def _check_factory_junk(self, img):
        ver = FACTORY_BCD_OK.get(self.bcd) or FACTORY_BCD_TESTER.get(self.bcd)
        say("fw_is", t("fw_factory_junk", ver), len(img), hashlib.sha256(img).hexdigest())
        self._log("check: factory firmware %d (bcdDevice 0x%04x), slot holds an unknown/incomplete image (%d bytes, sha %s), "
                  "backed up" % (ver, self.bcd, len(img), hashlib.sha256(img).hexdigest()[:16]))
        for key, good in (("c_dev", True), ("c_read", True), ("c_backup", True), ("c_factory_ver", True), ("c_bridge_file", True)):
            print(t("ok" if good else "bad") + t(key))
        say("verdict_bridge_junk")
        return "factory_junk", img, self.bridge_image()

    def _check_bridge(self):
        q = self.bridge_query()
        if q is None:
            say("fw_is", t("fw_unknown"), 0, "-"); say("verdict_no"); return "unknown", b"", None
        self.bridge_trial = q
        states = t("bridge_state")
        st = states[q["state"]] if q["state"] < len(states) else str(q["state"])
        # header block first; read the whole image only if it is exactly the current build
        self._idle()
        head = self.b.upload(0)
        try: self.b.abort()
        except (OSError, AttributeError): pass
        cur = self.bridge_image()
        if self.bcd == BRIDGE_BCD and hashlib.sha256(head).hexdigest() == BRIDGE_HEAD_SHA256:   # current build: safe to read completely
            img = self.read_firmware(passes=1)
            sha = hashlib.sha256(img).hexdigest()
            kind = "bridge" if sha == BRIDGE_SHA256 else "bridge_other"
        else:
            img, sha, kind = b"", "-", "bridge_other"
        say("fw_is", t("fw_" + kind), len(img), sha)
        say("bridge_running", st, q["starts"], q["max"])
        self._log("check: bridge running (%s), trial state %d starts %d/%d" % (kind, q["state"], q["starts"], q["max"]))
        if kind == "bridge_other": self._bsay("bridge_other_advice")
        elif find_fw51_patch() is not None:
            self.fw51_target(quiet=True)                     # nur lesen: steht Werks-Firmware 51 im Geraet?
        return kind, img, cur

    def _bsay(self, key):
        self.bridge_msg = key
        say(key)

    def _confirm_word(self, prompt, word, key):
        return " ".join(self._ask(prompt, key).strip().upper().split()) == word

    def install_bridge(self, bimg, junk=False):
        """Schreibt die Bridge in den Update-Platz (leer oder unvollstaendig), prueft sie, erklaert den naechsten Schritt."""
        self.bridge_write_started, self.bridge_result = False, None
        if bimg is None or hashlib.sha256(bimg).hexdigest() != BRIDGE_SHA256:
            raise Z2Error("bridge file missing or wrong - nothing written")
        if getattr(self, "bcd", None) in FACTORY_BCD_BLOCKED:
            raise Z2Error("factory firmware %d is blocked for the intermediate step - nothing written" % FACTORY_BCD_BLOCKED[self.bcd])
        if not self.accept_disclaimer():
            say("cancel"); return False
        print(t("bridge_warn"))
        if self.bcd not in FACTORY_BCD_OK:
            ver = FACTORY_BCD_TESTER.get(self.bcd)
            if ver is None or not self._confirm_word(t("bridge_untested", ver, BRIDGE_LOG, t("tester_word")),
                                                     t("tester_word"), "tester"):
                say("cancel"); self._log("cancelled at the untested-version confirmation"); return False
        if junk and not self._confirm_word(t("junk_confirm", t("tester_word")), t("tester_word"), "junk"):
            say("cancel"); self._log("cancelled at the incomplete-slot confirmation"); return False
        if not self.confirm():
            say("cancel"); return False
        self._log("write bridge %s (%d bytes) via factory DFU%s" % (BRIDGE_SHA256[:16], len(bimg), " over an incomplete slot" if junk else ""))
        self.bridge_write_started = True
        try:
            self.quirk_retry = True
            try: self.write(bimg)
            finally: self.quirk_retry = False
            self._log("write done")
        except (OSError, Z2Error) as e:
            say("err", e); self._log("write FAILED: %s" % e); self._bsay("bridge_fallback"); return False
        if not self.restart(wait=90):
            self._log("written, but the Z2 did not come back within 90 s"); self._bsay("bridge_noreturn"); return False
        try:
            info = self.connect()
            self._log("after restart: bcdDevice 0x%04x" % info["bcd"])
            if info["bcd"] != BRIDGE_BCD: raise Z2Error("device did not come back as the bridge (bcd 0x%04x)" % info["bcd"])
            q = self.bridge_query()
            self._log("trial report: %s" % q)
            if q is None or q["state"] != 1: raise Z2Error("bridge trial counter not active: %s" % q)
            say("verify")
            back = self.read_firmware(passes=1)
            self._log("readback sha %s" % hashlib.sha256(back).hexdigest()[:16])
            if back != bimg: raise Z2Error(t("verify_bad"))
        except (OSError, Z2Error) as e:
            say("err", e); self._log("FAILED: %s" % e)
            if getattr(self, "bcd", None) == BRIDGE_BCD and self.bridge_switch_off(bimg):
                self._bsay("bridge_off_ok"); return False
            self._bsay("bridge_fallback"); return False
        say("bridge_written", q["starts"], q["max"])
        self._log("bridge installed and verified")
        return self.bridge_continue(q, confirmed=True)

    # --- Bridge v2: Roh-Zugriff, Notbremse, Weiterweg ohne NIs Updater-Programm
    def bridge_raw(self, block):
        """Ein Roh-Befehl der Bridge v2 (Bericht "Z2RW"). None = keine Antwort (z. B. Bridge v1)."""
        r = self.b.upload(block)
        if len(r) != 32 or r[:4] != b"Z2RW":
            try: self.b.abort()
            except (OSError, AttributeError): pass
            return None
        return {"kind": r[5], "res": r[6], "armed": r[7], "jedec": int.from_bytes(r[8:12], "little"),
                "kill_addr": int.from_bytes(r[16:20], "little"), "kill_res": r[20]}

    def _raw_read_all(self, size):
        data, bank = bytearray(), -1
        for a in range(0, size, XFER):
            if a // RAW_BANK_SIZE != bank:
                bank = a // RAW_BANK_SIZE
                rep = self.bridge_raw(RAW_BANK0 + bank)
                if rep is None or rep["res"]: raise Z2Error("raw access: bank %d refused" % bank)
            c = self.b.upload(RAW_READ0 + (a % RAW_BANK_SIZE) // XFER)
            if len(c) != XFER: raise Z2Error("raw access: read at 0x%x returned %d bytes" % (a, len(c)))
            data += c
        return bytes(data)

    def _raw_read(self, addr, n):
        """n Bytes ab addr ueber den Roh-Zugriff der Bridge (64-Byte-Einheiten). Nur lesen."""
        a0 = addr - addr % XFER
        data, bank = bytearray(), -1
        for a in range(a0, addr + n, XFER):
            if a // RAW_BANK_SIZE != bank:
                bank = a // RAW_BANK_SIZE
                rep = self.bridge_raw(RAW_BANK0 + bank)
                if rep is None or rep["res"]: raise Z2Error("raw access: bank %d refused" % bank)
            c = self.b.upload(RAW_READ0 + (a % RAW_BANK_SIZE) // XFER)
            if len(c) != XFER: raise Z2Error("raw access: read at 0x%x returned %d bytes" % (a, len(c)))
            data += c
        return bytes(data[addr - a0:addr - a0 + n])

    def factory_from_flash(self):
        """Das Werks-Abbild, ueber die Bridge aus dem Flash gelesen (zweimal, muss gleich sein). None, wenn der
        Flash-Anfang nicht wie erwartet aussieht. Liest nur."""
        word = lambda b, i: int.from_bytes(bytes(_REV[x] for x in b[4 * i:4 * i + 4]), "little")
        self._idle()
        rep = self.bridge_raw(RAW_INFO)
        if rep is None or rep["res"] or not rep["kind"]: return None
        w0 = word(self._raw_read(0, XFER), 0)
        if w0 >= 0x4000: return None
        fac = (w0 + 2) * 4
        head = self._raw_read(fac, XFER)
        size = word(head, 5)
        if word(head, 0) != 0x1A551E5 or not 0x1000 <= size <= 0x40000 or size % 4: return None
        img = self._raw_read(fac, size)
        if self._raw_read(fac, size) != img: raise Z2Error("factory image: two reads differ")
        try: self.bridge_raw(RAW_CLOSE)
        except (OSError, Z2Error): pass
        return img

    def stray_images(self):
        """Der Startlader nimmt das LETZTE gueltige Abbild mit hoechster Version. Liegt hinter dem Update-Platz noch
        eine Abbild-Marke (Rest eines frueheren Versuchs), koennte er die statt der neuen Firmware starten. Liest ueber
        die Bridge von der Bridge bis zum Ende des Suchfensters und liefert die Adressen solcher Marken (leer = gut),
        None wenn die Lage nicht verstanden wird. Liest nur."""
        word = lambda b, i: int.from_bytes(bytes(_REV[x] for x in b[4 * i:4 * i + 4]), "little")
        bimg = self.bridge_image()
        if bimg is None: return None
        self._idle()
        head = self._raw_read(0, XFER)
        w0, limit = word(head, 0), word(head, 3)
        if w0 >= 0x4000 or limit % 256 or not 0x20000 <= limit <= 0x400000: return None
        fac = (w0 + 2) * 4
        size = word(self._raw_read(fac, XFER), 5)
        if not 0x1000 <= size <= 0x40000: return None
        lo = (fac + size + 255) & ~255
        data = self._raw_read(lo, limit - lo)
        tag = bytes(_REV[x] for x in (0x1A551E5).to_bytes(4, "little"))
        w5 = word(bimg, 5)
        body = bimg[:w5] if 0 < w5 <= len(bimg) else bimg
        here = [a for a in range(0, len(data) - len(body) + 1, 256) if data[a:a + len(body)] == body]
        if len(here) != 1: return None
        end = here[0] + 0x20000                                  # the install erases the whole slot (0x20000 bytes)
        return [lo + a for a in range(end, len(data), 256) if data[a:a + 4] == tag]

    def network_mode(self):
        """NIs versteckter Netzwerk-Modus (gespeichertes Einstellungsbit: Datensatz mit Kennung 0x11300001, Wort 8,
        Bit 0) vertraegt sich nicht mit Z2 Re:Connect: NIs Code ueberschreibt dann den Speicher unseres Bausteins.
        Liest ueber die Bridge die 64 KiB hinter dem Suchfenster (dort liegen die Einstellungen) und liefert
        False = aus (kein Datensatz hat das Bit; auch: gar kein Datensatz = Werkszustand), True = in mindestens
        einem Datensatz gesetzt, None = Lage nicht verstanden. Liest nur."""
        word = lambda b, i: int.from_bytes(bytes(_REV[x] for x in b[4 * i:4 * i + 4]), "little")
        self._idle()
        rep = self.bridge_raw(RAW_INFO)
        if rep is None or rep["res"] or not rep["kind"]: return None
        limit = word(self._raw_read(0, XFER), 3)
        if limit % 256 or not 0x20000 <= limit <= 0x400000: return None
        data = self._raw_read(limit, 0x10000)
        magic = (0x11300001).to_bytes(4, "little")              # the settings are stored plain, not bit-reversed
        recs = [a for a in range(0, len(data), 256) if data[a:a + 4] == magic]
        on = [limit + a for a in recs if data[a + 32] & 1]
        self._log("settings records behind 0x%x: %d, network mode bit set in %d" % (limit, len(recs), len(on)))
        return bool(on)

    def fw51_ready(self):
        """True: dieses Geraet geht den 51er-Weg und die Patch-Datei liegt bei (fuer die Oberflaeche)."""
        if find_fw51_patch() is None: return False
        return getattr(self, "bcd", None) in FACTORY_BCD_FW51 or getattr(self, "factory51", None) is True

    def fw51_target(self, quiet=False):
        """(Abbild, Text): Z2 Re:Connect fuer Geraete mit Werks-Firmware 51, gebaut aus dem Werks-Abbild DIESES Geraets
        (ueber die Bridge gelesen) und der Patch-Datei. (None, Grund) sonst. self.factory51: True/False/None(unbekannt).
        Schreibt nichts."""
        self.factory51 = None
        try:
            if not quiet: say("fw51_read")
            fac = self.factory_from_flash()
        except (OSError, Z2Error) as e:
            self._log("factory image read failed: %s" % e); return None, "read failed"
        if fac is None:
            self._log("factory image: flash start not understood"); return None, "flash start not understood"
        sha = hashlib.sha256(fac).hexdigest()
        self.factory51 = sha == FW51_FACTORY_SHA256
        self._log("factory image in the flash: %d bytes, sha256 %s%s" % (len(fac), sha[:16], " = factory firmware 51" if self.factory51 else ""))
        if not self.factory51: return None, "factory image is not the known firmware 51"
        p = find_fw51_patch()
        if p is None: return None, "patch file for firmware 51 missing"
        img = apply_patch(p[0], p[1], fac)
        if img is None or hashlib.sha256(img).hexdigest() != FW51_TARGET_SHA256 or image_problems(img):
            return None, "built image does not match"
        return img, "built from the unit's factory firmware 51"

    def bridge_switch_off(self, bimg):
        """Notbremse: die Bridge loescht die 4 Marken-Bytes ihres eigenen Abbilds, danach startet wieder die
        Werks-Firmware. Liest den ganzen Flash vorher zweimal und nachher einmal; genau 4 Byte duerfen sich aendern.
        True = erledigt. Schreibt sonst nichts."""
        say("bridge_off_try")
        try:
            self._idle()
            rep = self.bridge_raw(RAW_INFO)
            if rep is None or rep["res"] or not rep["kind"]:
                self._log("switch-off: no raw access (%s)" % rep); return False
            cap = rep["jedec"] & 0xFF
            size = CHIP_SIZE.get(rep["jedec"]) or (1 << cap if 0x10 <= cap <= 0x18 else None)
            self._log("switch-off: flash id %06x, kind %d, size %s" % (rep["jedec"], rep["kind"], size))
            if not size: return False
            d1 = self._raw_read_all(size)
            if self._raw_read_all(size) != d1:
                self._log("switch-off: two reads differ - nothing written"); return False
            w5 = int.from_bytes(bytes(_REV[x] for x in bimg[20:24]), "little")
            body = bimg[:w5] if 0 < w5 <= len(bimg) else bimg
            hits = [a for a in range(0, len(d1) - len(body) + 1, 256) if d1[a:a + len(body)] == body]
            if len(hits) != 1 or hits[0] < 0x1000:
                self._log("switch-off: bridge found %d time(s) - nothing written" % len(hits)); return False
            a = hits[0]
            rep = self.bridge_raw(RAW_BANK0 + a // RAW_BANK_SIZE)
            rep = self.bridge_raw(RAW_ARM)
            if rep is None or rep["res"] or not rep["armed"]:
                self._log("switch-off: arming failed (%s)" % rep); return False
            rep = self.bridge_raw(RAW_KILL0 + (a % RAW_BANK_SIZE) // 256)
            if rep is None or rep["res"]:
                self._log("switch-off at 0x%x refused: %s" % (a, rep)); return False
            d3 = self._raw_read_all(size)
            diff = [i for i in range(size) if d3[i] != d1[i]]
            if diff != [a, a + 1, a + 2, a + 3] or d3[a:a + 4] != bytes(4):
                self._log("switch-off: %d bytes differ after the write (expected the 4 tag bytes)" % len(diff)); return False
            self.bridge_raw(RAW_CLOSE)
            self._log("switch-off done: only 0x%x..0x%x changed, factory firmware starts after power off/on" % (a, a + 3))
            return True
        except (OSError, Z2Error) as e:
            self._log("switch-off FAILED: %s" % e); return False

    def variant_image(self):
        """(Abbild, Quelle): Z2 Re:Connect mit Macronix-Eintrag, gebaut aus Firmware 42 in der Device-Updater-Datei des
        Nutzers. (None, Grund), wenn keine passende Datei da ist. Liest nur lokal, schreibt nichts."""
        if getattr(self, "_variant_for", 0) == self.updater_path: return self._variant
        res = (None, "no Device Updater file found")
        for p in ([self.updater_path] if self.updater_path else default_updater_places()):
            ni42, why = z2_updater_fw.from_path(p)
            if ni42 is None or hashlib.sha256(ni42).hexdigest() != NI42_SHA256:
                res = (None, why or "checksum"); continue
            tgt = self.build(ni42)
            try:
                var, _info = z2_macronix.macronix_variant(tgt) if tgt is not None else (None, "")
            except ValueError as e:
                res = (None, str(e)); continue
            if var is None or hashlib.sha256(var).hexdigest() != VARIANT_SHA256 or image_problems(var):
                res = (None, "built image does not match the tested one"); continue
            res = (var, p); break
        self._variant_for, self._variant = self.updater_path, res
        return res

    def bridge_continue(self, q, confirmed=False):
        """Die Bridge laeuft und ist geprueft. Mit Updater-Datei: die fertige Firmware direkt ueber die Bridge
        schreiben. Ohne: Uebergabe an NIs Updater-Programm, aber nur beim Atmel-Chip (Firmware 42 kennt keinen anderen)."""
        self.bridge_result = q
        rep = None
        try:
            self._idle(); rep = self.bridge_raw(RAW_INFO)
        except (OSError, Z2Error) as e:
            self._note("bridge raw info: %s" % e)
        jedec = rep["jedec"] if rep and rep["kind"] and not rep["res"] else None
        self._log("bridge flash report: %s" % ("id %06x kind %d" % (rep["jedec"], rep["kind"]) if rep else "none"))
        route, var = "42", None
        if find_fw51_patch() is not None or jedec != CHIP_ATMEL:
            var, why = self.fw51_target()
            if var is not None: route = "51"
        if route == "42" and (getattr(self, "factory51", None) is True or jedec != CHIP_ATMEL):
            # Werks-Firmware 51 oder ein anderer Chip als der Atmel, aber keine passende Firmware: nichts schreiben,
            # die 42er-Variante gehoert nicht auf diese Geraete. Bridge sauber abschalten.
            self._log("no firmware for this unit (%s; flash chip %s): nothing written" % (why if var is None else "-", "%06x" % jedec if jedec else "unknown"))
            bimg = self.bridge_image()
            if bimg is not None and self.bridge_switch_off(bimg):
                self._bsay("bridge_no_fw_off"); return False
            self._bsay("bridge_no_fw"); return False
        try: net = self.network_mode()
        except (OSError, Z2Error) as e:
            self._log("network mode check failed: %s" % e); net = None
        if net is not False:
            self._log("network mode %s: nothing written" % ("ON" if net else "not readable"))
            bimg = self.bridge_image()
            off = bimg is not None and self.bridge_switch_off(bimg)
            self._bsay("netmode_on" if net else ("bridge_no_fw_off" if off else "bridge_no_fw")); return False
        if route == "51":
            try: stray = self.stray_images()
            except (OSError, Z2Error) as e:
                self._log("stray image scan failed: %s" % e); stray = None
            self._log("image marks behind the update slot: %s" % ("not understood" if stray is None else [hex(a) for a in stray] or "none"))
            if stray is None or stray:
                bimg = self.bridge_image()
                if bimg is not None and self.bridge_switch_off(bimg):
                    self._bsay("bridge_no_fw_off"); return False
                self._bsay("bridge_no_fw"); return False
        if route == "42": var, why = self.variant_image()
        if var is None:
            if jedec == CHIP_ATMEL:
                self._log("no Device Updater file (%s): hand-off to NI Device Updater" % why)
                self._bsay("bridge_handoff"); return True
            self._log("no Device Updater file (%s) and flash chip %s: NI's updater must NOT be used" % (why, jedec))
            self._bsay("bridge_need_updater"); return False
        if not confirmed and not (self.accept_disclaimer() and self.confirm()):
            say("cancel"); self._log("cancelled before writing the firmware through the bridge"); return False
        self._log("write %s through the bridge: %s" % (FW_NAME, "port to factory firmware 51 (%s)" % FW51_TARGET_SHA256[:16]
                                                       if route == "51" else "42 with Macronix entry (%s)" % VARIANT_SHA256[:16]))
        say("variant_write")
        self.bridge_write_started = True
        try:
            for attempt in (1, 2):
                self.write(var)
                back = self.read_firmware(passes=1)          # the bridge shows the new image at once
                self._log("readback before restart: %s" % hashlib.sha256(back).hexdigest()[:16])
                if back == var: break
                if attempt == 2: raise Z2Error(t("verify_bad"))
            if not self.restart(wait=90):
                self._log("firmware written and verified, but the Z2 did not come back"); self._bsay("variant_noreturn"); return False
            info = self.connect()
            self._log("after restart: bcdDevice 0x%04x" % info["bcd"])
            back = self.read_firmware(passes=1)
            if back != var: raise Z2Error(t("verify_bad"))
        except (OSError, Z2Error) as e:
            say("err", e); self._log("FAILED: %s" % e); self._bsay("variant_failed"); return False
        self._log("%s installed and verified" % FW_NAME)
        say("verify_ok"); self._bsay("variant_done")
        return True

    def bridge_followup(self, kind, bimg):
        """Die Bridge laeuft schon: Uebergabe-Text; viele Starts verbraucht -> neu aufspielen anbieten."""
        self.bridge_write_started, self.bridge_result = False, None
        q = getattr(self, "bridge_trial", None) or {"starts": 0, "max": 3, "state": 0}
        if kind == "bridge_other":
            return False                                  # bridge_other_advice was shown by the check
        if q["starts"] < 2:
            return self.bridge_continue(q)
        if bimg is None:
            say("verdict_bridge_nofile"); return False
        if not self._confirm_word(t("bridge_refresh_ask", q["starts"], q["max"], t("yes_word")), t("yes_word"), "refresh"):
            return self.bridge_continue(q)
        self._log("refresh bridge (starts %d/%d)" % (q["starts"], q["max"]))
        self.bridge_write_started = True
        try:
            self.write(bimg)
            if not self.restart(wait=90):
                self._log("refresh written, no return"); self._bsay("bridge_noreturn"); return False
            info = self.connect()
            q2 = self.bridge_query()
            back = self.read_firmware(passes=1)
            if info["bcd"] != BRIDGE_BCD or q2 is None or q2["state"] != 1 or back != bimg:
                raise Z2Error(t("verify_bad"))
        except (OSError, Z2Error) as e:
            say("err", e); self._log("refresh FAILED: %s" % e); self._bsay("bridge_fallback"); return False
        self._log("refresh done, trial %s" % q2)
        say("bridge_written", q2["starts"], q2["max"])
        return self.bridge_continue(q2)

    def restore(self, path=None):
        if path is None:
            files = sorted(glob.glob(os.path.join(self.backup_dir, "*.z2backup")))
            if not files:
                say("no_backups", self.backup_dir); return False
            for i, p in enumerate(files):
                img = open(p, "rb").read()
                kind = t(KIND_TEXT[self.classify(img)])
                print("  %d  %s  (%s)" % (i + 1, os.path.basename(p), kind))
            a = self.ask(t("pick_backup")).strip()
            if not a.isdigit() or not 1 <= int(a) <= len(files):
                say("cancel"); return False
            path = files[int(a) - 1]
        img = open(path, "rb").read()
        prob = image_problems(img)
        name = os.path.basename(path)
        if prob is None and name.endswith(".z2backup") and "_" in name:      # Dateiname traegt die Pruefsumme
            if name[:-9].rsplit("_", 1)[1] != hashlib.sha256(img).hexdigest()[:12]: prob = "checksum"
        if prob:
            say("backup_corrupt", prob); return False
        self.connect()
        current = self.read_firmware()
        if current == img:
            say("same_already"); return True
        self.save_backup(current)                  # auch der Stand vor dem Zurueckschreiben wird gesichert
        if not self.confirm():
            say("cancel"); return False
        if self.write_and_verify(img):
            say("verify_ok"); say("restored"); return True
        say("verify_bad")
        return False


KIND_TEXT = {"source": "fw_source", "target": "fw_target", "older": "fw_older", "unknown": "fw_unknown",
             "bridge": "fw_bridge", "bridge_other": "fw_bridge_other"}


def default_backup_dir():
    return os.path.join(os.path.expanduser("~"), "Documents", "Z2-Firmware-Backup")


def main(argv=None, backend=None, ask=input):
    global LANG
    argv = list(sys.argv[1:] if argv is None else argv)
    lang = (locale.getlocale()[0] or os.environ.get("LANG") or "en").lower()
    backup_dir, interactive = default_backup_dir(), False
    intro = backend is None and "--no-intro" not in argv
    if "--no-intro" in argv: argv.remove("--no-intro")
    cli = "--cli" in argv or backend is not None
    if "--cli" in argv: argv.remove("--cli")
    if "--lang" in argv:
        i = argv.index("--lang"); lang = argv[i + 1]; del argv[i:i + 2]
    if "--backup-dir" in argv:
        i = argv.index("--backup-dir"); backup_dir = argv[i + 1]; del argv[i:i + 2]
    updater = None
    if "--updater" in argv:
        i = argv.index("--updater"); updater = argv[i + 1]; del argv[i:i + 2]
    LANG = 0 if lang.startswith(("de", "german")) else 1
    if not argv and not cli:
        try:
            import z2_gui
        except Exception:
            z2_gui = None
        if z2_gui is not None and z2_gui.available():
            return z2_gui.run(sys.modules[__name__], backup_dir, intro)
    say("title", VERSION)
    ok = False
    try:
        inst = Installer(backend or make_backend(), backup_dir, ask)
        if updater: inst.updater_path = updater
        cmd = argv[0] if argv else None
        if cmd is None:
            interactive = True
            while True:
                print(t("menu"))
                c = ask(t("choice")).strip()
                try:
                    if c == "1": inst.check()
                    elif c == "2": inst.backup()
                    elif c == "3": inst.install()
                    elif c == "4": inst.restore()
                    elif c == "5": ok = True; break
                except (Z2Error, OSError) as e:
                    say("err", e)
                finally:
                    inst.b.close()
        elif cmd == "check": ok = inst.check()[0] in ("source", "older", "target", "factory_empty", "factory_junk", "bridge")
        elif cmd == "backup": ok = bool(inst.backup())
        elif cmd == "install": ok = inst.install()
        elif cmd == "restore": ok = inst.restore(argv[1] if len(argv) > 1 else None)
        else: print(__doc__)
    except (Z2Error, OSError) as e:
        say("err", e)
    except (KeyboardInterrupt, EOFError):
        print()
    if interactive or getattr(sys, "frozen", False) and not argv:
        try: ask(t("enter"))
        except (KeyboardInterrupt, EOFError): pass
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

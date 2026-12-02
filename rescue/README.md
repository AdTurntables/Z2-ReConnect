# Rescue: Z2 hangs on the bridge (SPI programmer)

*[Deutsch weiter unten](#deutsch)*

**Is this for you?** Only if all of this is true:
- you used the intermediate step (tester version) and your Z2 now hangs on the bridge;
- after switching on, all LEDs are on, there is no audio, and the Z2 shows up on the PC as "Z2 Re:Connect Bridge"
  with version 1 (NI's Device Updater shows *Installed Firmware 1* and the update fails);
- switching it off and on four times and SHIFT + SETTINGS do not help.

This happens on units with a flash chip the bridge does not support, for example a **Macronix MX25L8006E** (see
issue #2). Your **factory firmware is very likely untouched**. Only the bridge in the update area has to be switched
off: 4 bytes are cleared, and the boot loader then starts your factory firmware again.

> [!WARNING]
> You open the device and work on the board at your own risk. Take your time.
> The dumps you read contain Native Instruments' firmware: **keep them private, do not upload or share them.**

## What you need
- A **CH341A** USB programmer with a **SOIC-8 test clip**. Use a **3.3 V version** or a 3.3 V adapter: the classic
  black CH341A puts 5 V on the data lines, and the flash chip is a 3.3 V part.
- On the PC:
  - [flashrom](https://www.flashrom.org/) (Windows build; version 1.7.0 worked) and, for the CH341A, the **WinUSB**
    driver, installed with [Zadig](https://zadig.akeo.ie/);
  - Python 3;
  - from this folder `z2_spi_rescue.py`;
  - the bridge file you installed. For the FIRST tester version (26.11.2026) that is
    [`z2rc_bridge_tester1.z2bridge`](z2rc_bridge_tester1.z2bridge) in this folder (identical to `z2rc_bridge.z2bridge`
    of that package; the current tester package contains another, newer bridge).

## Steps
1. **Switch the Z2 off and unplug ALL cables** (power supply and USB). Open the case.
2. Find the **8-pin flash chip** next to the XMOS chip. On the units known so far it is labelled U24, for example
   "MXIC 25L8006E". Find **pin 1**: it is marked by a small round dimple moulded into the chip, **bottom left when
   the label reads the right way up**. Do not go by paint marks or smudges on the chip; on one unit a white paint
   mark sat on the opposite edge.
3. Put the clip on the chip. The **red wire is pin 1**, on the side of the dimple. Connect the clip to the CH341A and
   the CH341A to the PC. The Z2 stays switched off and unplugged.
4. **Read the chip twice:**
   ```
   flashrom -p ch341a_spi -r dump1.bin
   flashrom -p ch341a_spi -r dump2.bin
   ```
   flashrom usually detects the chip on its own (the Macronix chip shows up as
   "MX25L8005/MX25L8006E/MX25L8008E/MX25V8005", 1024 kB). Only if it lists several chip names, add the matching one:
   `-c "MX25L8005/MX25L8006E/MX25L8008E/MX25V8005"`. If no chip is found: re-seat the clip and check pin 1.
5. **Run the script:**
   ```
   python z2_spi_rescue.py dump1.bin dump2.bin z2rc_bridge_tester1.z2bridge rescued.bin
   ```
   It only continues if both reads are identical and the bridge is found **exactly once**, byte for byte. It writes
   `rescued.bin`, which differs from your dump in exactly 4 bytes. If it says **STOP**, write nothing and post the
   output in issue #2. The output contains no firmware.
6. **Write it back** (flashrom verifies automatically):
   ```
   flashrom -p ch341a_spi -w rescued.bin
   ```
   If you needed `-c "…"` in step 4, add it here too. Wait for "VERIFIED".
7. Remove the clip, close the case, connect power and USB, switch on. The Z2 should start with its **factory firmware**
   again: NI's Device Updater then shows its old version, for example *Installed Firmware 51*.
8. Please report the result in issue #2. Each report helps to support these units properly.

**Keep `dump1.bin` safely and privately.** It is the complete backup of your flash.

## If the programmer cannot read the chip (board "MX2 REAR REV 8", factory firmware 51)
On this board the programmer's 3.3 V pin feeds not only the flash chip but the whole 3.3 V rail of the board. That
draws too much current: the programmer drops out and finds no chip, or reads garbage. Typical sign: without the clip
the CH341A works, but as soon as the clip is on it drops off USB, and flashrom reports
`Couldn't open device 1a86:5512` or `LIBUSB_TRANSFER_TIMED_OUT`. One tester solved it like this
(it worked on one unit, so far it is the only known way short of desoldering the chip):
1. **Disconnect the VCC wire of the clip** (chip pin 8, 3.3 V) so the programmer no longer supplies power: cut it,
   or bend away / remove that pin at the adapter. Check with a multimeter (continuity) which wire goes to pin 8
   before you cut anything. All other wires stay connected.
2. **Power the board from its own power supply** instead. The mixer's ribbon cable and power cable are short: put
   the board on something raised, right next to the open case, so that both still reach.
3. **Connect ground**: a wire from the programmer's GND to the grounding point of the case (where the board is
   normally screwed to the case). Without a common ground the programmer reads nothing useful.
4. **Order:** clip on the chip first, then switch the Z2 on, and only then plug the CH341A into the PC. Continue with
   step 4 above (read twice, script, write, wait for "VERIFIED"); the Z2 stays on for reading and writing. The script only
   continues if both reads are identical, which also catches a read that was disturbed while the board was running.
5. Switch off, remove the clip, put everything back together.

---

<a id="deutsch"></a>
# Rettung: Z2 hängt auf der Bridge (SPI-Programmer)

**Ist das für dich?** Nur wenn alles davon zutrifft:
- Du hast den Zwischenschritt (Tester-Version) benutzt, und dein Z2 hängt jetzt auf der Bridge.
- Nach dem Einschalten leuchten alle LEDs, es gibt kein Audio, und am PC meldet sich der Z2 als
  „Z2 Re:Connect Bridge“ mit Version 1 (NIs Device Updater zeigt *Installed Firmware 1*, das Update scheitert).
- Viermal Aus/Ein und SHIFT + SETTINGS helfen nicht.

Das passiert bei Geräten mit einem Flash-Chip, den die Bridge nicht unterstützt, zum Beispiel **Macronix MX25L8006E**
(siehe Issue #2). Deine **Werks-Firmware ist sehr wahrscheinlich unberührt**. Abgeschaltet werden muss nur die Bridge
im Update-Bereich: 4 Byte werden gelöscht, dann startet der Lader wieder die Werks-Firmware.

> [!WARNING]
> Gerät öffnen und an der Platine arbeiten geschieht auf eigene Gefahr. Lass dir Zeit.
> Die ausgelesenen Dateien enthalten die Firmware von Native Instruments: **privat behalten, nicht hochladen oder
> weitergeben.**

## Was du brauchst
- Einen USB-Programmer **CH341A** mit **SOIC-8-Klemme**. Nimm eine **3,3-V-Ausführung** oder einen 3,3-V-Adapter: Der
  klassische schwarze CH341A legt 5 V auf die Datenleitungen, der Flash-Chip ist aber ein 3,3-V-Baustein.
- Am PC:
  - [flashrom](https://www.flashrom.org/) (Windows-Version; 1.7.0 hat funktioniert) und für den CH341A den
    **WinUSB**-Treiber, installiert mit [Zadig](https://zadig.akeo.ie/);
  - Python 3;
  - aus diesem Ordner `z2_spi_rescue.py`;
  - die Bridge-Datei, die aufgespielt wurde. Bei der ERSTEN Tester-Version (26.11.2026) ist das
    [`z2rc_bridge_tester1.z2bridge`](z2rc_bridge_tester1.z2bridge) in diesem Ordner (identisch mit `z2rc_bridge.z2bridge`
    aus jenem Paket; das aktuelle Tester-Paket enthält eine andere, neuere Bridge).

## Schritte
1. **Z2 ausschalten und ALLE Kabel abziehen** (Netzteil und USB). Gehäuse öffnen.
2. Den **8-beinigen Flash-Chip** neben dem XMOS-Chip suchen. Bei den bisher bekannten Geräten heißt er U24, zum
   Beispiel „MXIC 25L8006E“. **Pin 1** suchen: Er ist durch eine kleine runde, eingeprägte Vertiefung im Chip
   markiert, **unten links, wenn die Beschriftung richtig herum lesbar ist**. Nicht nach Farbpunkten oder Flecken auf
   dem Chip gehen; bei einem Gerät saß ein weißer Farbfleck an der gegenüberliegenden Kante.
3. Die Klemme aufsetzen. Die **rote Ader ist Pin 1**, auf der Seite der Vertiefung. Klemme an den CH341A, CH341A an den PC.
   Der Z2 bleibt aus und ohne Kabel.
4. **Den Chip zweimal auslesen:**
   ```
   flashrom -p ch341a_spi -r dump1.bin
   flashrom -p ch341a_spi -r dump2.bin
   ```
   Meist erkennt flashrom den Chip von selbst (der Macronix-Chip erscheint als
   „MX25L8005/MX25L8006E/MX25L8008E/MX25V8005“, 1024 kB). Nur wenn flashrom mehrere Chip-Namen nennt, den passenden
   angeben:
   `-c "MX25L8005/MX25L8006E/MX25L8008E/MX25V8005"`. Wird kein Chip gefunden: Klemme neu aufsetzen, Pin 1 prüfen.
5. **Das Skript ausführen:**
   ```
   python z2_spi_rescue.py dump1.bin dump2.bin z2rc_bridge_tester1.z2bridge rescued.bin
   ```
   Es macht nur weiter, wenn beide Lesungen gleich sind und die Bridge **genau einmal** byte-genau gefunden wird. Dann
   schreibt es `rescued.bin`, die sich von deinem Dump in genau 4 Byte unterscheidet. Meldet es **STOP**: nichts
   schreiben, die Ausgabe in Issue #2 posten. Sie enthält keine Firmware.
6. **Zurückschreiben** (flashrom prüft danach selbst):
   ```
   flashrom -p ch341a_spi -w rescued.bin
   ```
   Falls in Schritt 4 `-c "…"` nötig war, hier ebenfalls angeben. Warten, bis „VERIFIED“ erscheint.
7. Klemme abnehmen, Gehäuse schließen, Netzteil und USB anschließen, einschalten. Der Z2 sollte wieder mit seiner
   **Werks-Firmware** starten. NIs Device Updater zeigt dann wieder die alte Version, zum Beispiel
   *Installed Firmware 51*.
8. Bitte das Ergebnis in Issue #2 melden. Jede Rückmeldung hilft, diese Geräte richtig zu unterstützen.

**`dump1.bin` sicher und privat aufbewahren.** Das ist die vollständige Sicherung deines Flashs.

## Wenn der Programmer den Chip nicht lesen kann (Platine „MX2 REAR REV 8“, Werks-Firmware 51)
Auf dieser Platine versorgt der 3,3-V-Anschluss des Programmers nicht nur den Flash-Chip, sondern die ganze
3,3-V-Leitung der Platine. Das zieht zu viel Strom: Der Programmer bricht ab und findet keinen Chip oder liest Unsinn.
Typisches Zeichen: Ohne Klemme funktioniert der CH341A, sobald die Klemme sitzt, fällt er vom USB, und flashrom meldet
`Couldn't open device 1a86:5512` oder `LIBUSB_TRANSFER_TIMED_OUT`.
Ein Tester hat es so gelöst (an einem Gerät erprobt; bisher der einzige bekannte Weg ohne Auslöten des Chips):
1. **Die VCC-Ader der Klemme trennen** (Chip-Pin 8, 3,3 V), damit der Programmer keinen Strom mehr liefert:
   durchschneiden oder den Pin am Adapter wegbiegen/entfernen. Vorher mit dem Multimeter (Durchgang) prüfen, welche
   Ader zu Pin 8 führt. Alle anderen Adern bleiben verbunden.
2. **Die Platine stattdessen über ihr eigenes Netzteil versorgen.** Flachbandkabel und Netzkabel im Mischpult sind
   kurz: Die Platine erhöht direkt neben das offene Gehäuse legen, damit beide noch reichen.
3. **Masse verbinden:** ein Draht vom GND des Programmers zum Massepunkt des Gehäuses (dort, wo die Platine sonst am
   Gehäuse verschraubt ist). Ohne gemeinsame Masse liest der Programmer nichts Brauchbares.
4. **Reihenfolge:** erst die Klemme auf den Chip, dann den Z2 einschalten, erst dann den CH341A am PC einstecken. Mit
   Schritt 4 oben weitermachen (zweimal lesen, Skript, schreiben, auf „VERIFIED“ warten); der Z2 bleibt dabei an.
   Das Skript macht nur weiter, wenn beide Lesungen gleich sind; das fängt auch eine Lesung ab, die bei laufender
   Platine gestört wurde.
5. Ausschalten, Klemme abnehmen, alles wieder zusammenbauen.

# Z2-Re:Connect – Firmware und MIDI-Belegung

Z2-Re:Connect ist ein kleiner Patch auf NIs eigene Firmware (Firmware 42, bei Geräten mit Werks-Firmware 51 deren
Firmware 51). Er ersetzt die nie benutzte Netzwerk-Schnittstelle durch **USB-MIDI 1.0** und fügt einen Baustein hinzu,
der Tasten, Regler und Encoder in MIDI übersetzt und LEDs per MIDI schaltet. Audio, der eingebaute Mixer und HID für
Traktor am Computer bleiben unverändert.

Stand 0.9.0 Beta 5: USB-MIDI, Pad-Ebenen, Cue-Farben, Pegelanzeigen A/B und Neuverbinden am iPad mit djay getestet
(auf Basis Firmware 42). Seit Beta 3 kommen die Regler- und Faderwerte kalibriert aus NIs Bedienfeld; seit Beta 4 bleibt Mic/AUX im Master und die Master-Pegelanzeige ist 12 dB später rot; seit Beta 5 gibt der Z2 bei eingeschalteter TRAKTOR-Taste nur USB 3/4 auf den Kopfhörer (siehe TECHNIK.md). Technik, Adressen und bekannte Grenzen: [`TECHNIK.md`](TECHNIK.md).

## MIDI-Belegung (MIDI-Kanal 1)
**Vom Z2 zur App**
- **48 Tasten** → Note On (Velocity 127) / Note Off, Noten 36–83. Taste i = Bit (i % 8) von Byte 3 + i/8 des Panel-Berichts.
  - 36 TRAKTOR A · 37 TRAKTOR B · 38 SNAP · 39 SETTINGS · 40 QUANT · 43 BROWSE drücken
  - 44 LOAD A · 45 LOAD B · 46 CUE A · 47 CUE B · 48 REL/INTL A · 49 REL/INTL B · 50 SYNC A · 51 SYNC B
  - 52 MIC · 53 FX1 ON · 54 A-FX1 · 55 A-FX2 · 58 LOOP A drücken
  - 60 DECK C · 61 DECK A · 62–65 Pads A1–A4 · 66 FLUX A
  - 68 SHIFT · 69 DECK B · 70 DECK D · 71–74 Pads B1–B4 · 75 FLUX B
  - 76 FX2 ON · 77 B-FX1 · 78 B-FX2 · 81 LOOP B drücken · 83 Crossfader-Reverse-Schalter
  - Die übrigen Noten (41, 42, 56, 57, 59, 67, 79, 80, 82) liegen auf Bits, deren Bedeutung noch unbekannt ist.
- **26 Regler/Fader** → CC (0–127, mit Hysterese; Werte mit der Werks-Kalibrierung des Geräts, ab Beta 3):
  - 20 Mic/Aux Vol · 21 Mic/Aux Tone · 22 Kopfhörer · 23 Cue Mix · 24 Master · 25 Booth bzw. XF-Kurve
  - 26 FX1 Dry/Wet · 27 FX1 FX
  - 28 Gain A · 29 Hi A · 30 Mid A · 31 Low A · 102 Filter A
  - 103 FX2 Dry/Wet · 104 FX2 FX
  - 105 Gain B · 106 Hi B · 107 Mid B · 108 Low B · 109 Filter B
  - 110 Deck C Vol · 111 Deck D Vol · 112 Fader A · 113 Fader B · 114 Crossfader · 115 XF-Kurve bzw. Booth
- **3 Encoder** → relative CC: 16 Browse · 17 Loop A · 18 Loop B. Wert 1…7 = rechts, 127…121 = links.
- Beim Verbinden werden einmal alle Regler-Positionen gesendet.
- **Pad-Ebenen:** DECK A / DECK C (rechts DECK B / DECK D) schalten je Seite um, die Firmware lässt die DECK-LEDs selbst leuchten.
  Ebene 1 = beide aus, 2 = A/B an, 3 = C/D an, 4 = beide an. Die Pads senden ihre Noten (62–65, 71–74) auf **Kanal 1, 4, 5, 6** für Ebene 1–4.
  Note Off geht auf den Kanal, auf dem die Taste gedrückt wurde. Die DECK-Tasten senden ihre Noten weiter auf Kanal 1.

**Von der App zum Z2 (LEDs)**
- Note mit gleicher Nummer wie die Taste (Kanal 1) → LED dieser Taste. Die Velocity 0–127 bestimmt die Helligkeit, Note Off = aus.
- **Pads:** Pad-Note auf Kanal 1, 4, 5 oder 6 → Helligkeit des Pads in Ebene 1–4. Die Firmware merkt sich jede Ebene und zeigt die aktive in ihrer Farbe: 1 blau, 2 lila, 3 gelb, 4 weiß. LED-Noten für DECK A–D von der App werden ignoriert.
- **Cue-Farben:** Velocity 1–16 = Farbe voll, 17–32 = dieselbe Farbe gedimmt, in jeder Ebene: 1 rot, 2 rotorange, 3 orange, 4 bernstein, 5 gelb, 6 limette, 7 grün, 8 frühlingsgrün, 9 cyan, 10 himmelblau, 11 blau, 12 indigo, 13 violett, 14 magenta, 15 pink, 16 weiß. Andere Werte wie bisher (Helligkeit in der Ebenenfarbe). Das djay-Mapping (ab Version 8) schickt diese Werte über `userInfo` (`padColorsActive`/`padColorsDimmed`).
- Am Gerät gemessen (20.11.2026): Jede Tasten-Note trifft ihre eigene LED. Rel/Intl A/B haben zwei Farben (0x12/0x13 bzw. 0x1A/0x1B); die Note schaltet die grüne (0x13/0x1B). Deck C/D haben eine zweite LED (0x0B/0x0C).
- Weitere LEDs ohne Taste: 0x80/0x01 kleines Dreieck oben, 0x80/0x02 Schallplattensymbol (orange), 0x81/0x01, 0x09, 0x11, 0x19 = Buchstaben A, B, C, D der Pegelanzeige, 0x81/0x21 MST, 0x81/0x27 USB-Symbol.
- **Kanal 2, CC n (1–94)** → LED n des Berichts 0x80, roh. Dazu gehören die Pad-RGB-Kanäle 0x1D–0x34 und die 7-Segment-Anzeigen 0x35–0x5E (Reihenfolge der Segmente g, c, b, a, f, e, d).
- **Kanal 3, CC 65–68** → Pegelanzeige A, B, C, D als Balken: Wert 0–7 = Anzahl leuchtender LEDs (C/D zeigen bei Master-Hoheit der Hardware weiter den Master).
- **Kanal 3, CC n (1–40)** → LED n des Berichts 0x81, roh: VU-Meter A 0x02–0x08, B 0x0A–0x10, C/Master-L 0x12–0x18, D/Master-R 0x1A–0x20, MST 0x21, MIC 0x22, Cue A/B 0x23/0x24, TRAKTOR A/B 0x25/0x26, USB 0x27, XF-Reverse 0x28.
- **LED-Hoheit:** Mit dem ersten LED-Befehl übernimmt die App die LED-Gruppen Deck A, Deck B, 7-Segment, USB-Symbol und Browse (Maske 0xB3). Master- und Mic-VU bleiben bei der Hardware.
  Ändern lässt sich die Maske über **Kanal 16**: CC 126 setzt die Bits 0–6 (01 Deck A, 02 Deck B, 04 Master-VU, 08 Mic, 10 7-Segment, 20 USB, 40 unbekannt), CC 127 ≥ 64 setzt Bit 7 (Browse).
  Byte 2 von 0xF1 (Audio) ist 0x40: Der Z2 mischt Mic/AUX weiter selbst in den Master (ab Beta 4; mit 0 verstummte AUX bis zum Neustart).

## Bauen
- Kern-Code: `z2midi/` (C99). Host-Tests: `gcc -std=c99 -Wall -Wextra -Werror z2midi.c test_z2midi.c`.
- Baustein bauen + XS1-Simulator-Test: `stage2/build_blob.sh` (WSL; `Z2_FW=51` für die Fassung auf Firmware 51).
  Ohne C-Startcode (`-nostartfiles`, Einstieg `_start` in `hooks.S`), sonst passt er nicht in den Netzwerk-Puffer:
  Er belegt ihn vollständig, für Neues muss erst Platz geschaffen werden.
- Firmware-Modul: `stage2/` (`midi_glue.c`, `gen_hooks.py` → `hooks.S` / `hooks_fw51.S`). Simulator-Test: `stage2/sim_test.c`.
- Patch, Abbild bauen und Flashen: Die Entwickler-Werkzeuge dafür sind bewusst **nicht** Teil dieses Repos, weil sie
  ohne die Sicherheitsprüfungen des Installers auf den Z2 schreiben.
- **Installieren und zurück zur Original-Firmware:** nur mit dem Installer (`installer/`). Zurück geht es mit
  dem Backup der NI-Firmware 42; für Geräte mit Werks-Firmware 30 oder 51 gibt es noch keinen Rückweg.

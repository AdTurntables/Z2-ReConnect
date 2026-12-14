# Z2-Belegung in djay (iPad, 4 Decks, djay mischt)

Belegung des djay-Mappings (Version 10). MIDI-Kanal 1, wenn nicht anders angegeben. Version 10 braucht die Firmware
**0.9.0 Beta 5 oder neuer** (wegen CUE MIX, siehe unten) und **djay 6**:
Pre-Trigger, Pre-Align, Abschnitte (TrackSense), Crossfader FX und Filter FX gibt es erst dort. Die Nummern stimmen mit der Tabelle in [`firmware/README.md`](../firmware/README.md) überein.

## Audio-Einstellungen in djay (nötig für DVS)
| Einstellung | Wert |
|---|---|
| Mixer-Modus | Intern |
| Ausgabe | Traktor Kontrol Z2 Kanal 1-2 |
| Kopfhörer | Traktor Kontrol Z2 Kanal 3-4 |
| DVS-Eingang Deck 1 | Traktor Kontrol Z2 Kanal 3-4 |
| DVS-Eingang Deck 2 | Traktor Kontrol Z2 Kanal 5-6 |

Am Mischpult müssen die beiden oberen TRAKTOR-Tasten (A und B) eingeschaltet sein und orange leuchten. Danach DVS
mit REL / INTL einschalten.

## Mixer
| Bedienelement | sendet | djay-Funktion | mit SHIFT |
|---|---|---|---|
| Gain A / B | CC 28 / 105 | Deck 1 / 2: Gain | |
| Hi A / B | CC 29 / 106 | Deck 1 / 2: High EQ | |
| Mid A / B | CC 30 / 107 | Deck 1 / 2: Mid EQ | |
| Low A / B | CC 31 / 108 | Deck 1 / 2: Low EQ | |
| Filter A / B | CC 102 / 109 | Deck 1 / 2: Filter | |
| Linefader A / B | CC 112 / 113 | Deck 1 / 2: Lautstärke | |
| Deck C Vol / Deck D Vol | CC 110 / 111 | Deck 3 / 4: Lautstärke | |
| Crossfader | CC 114 | Crossfader | |
| XF-Kurve | CC 115 | Crossfader-Kurve | |
| XF-Reverse | Note 83 | Hamster-Schalter umschalten | |
| CUE A / B | Note 46 / 47 | Deck 1 / 2: Vorhören | Deck 3 / 4: Vorhören |
| Kopfhörer | CC 22 | nicht belegt: regelt der Z2 selbst | |
| Cue Mix | CC 23 | djays Kopfhörer-Mix (Cue / Master) | |
| Master | CC 24 | nicht belegt: regelt der Z2 selbst | |
| Booth | CC 25 | nicht belegt: regelt der Z2 selbst | |
| Mic/Aux Vol | CC 20 | Mikrofon: Lautstärke | |
| Mic/Aux Tone | CC 21 | Mikrofon: Echo-Dauer | |
| MIC | Note 52 | Mikrofon an/aus | |
| TRAKTOR A / B | Note 36 / 37 | nicht belegt (Hardware-Eingangswahl) | |

## Bibliothek und Allgemein
| Bedienelement | sendet | djay-Funktion | mit SHIFT |
|---|---|---|---|
| SHIFT | Note 68 | Modifier | |
| BROWSE drehen | CC 16 (rel.) | Titelliste blättern (ohne Richtungsumkehr) | Quellenliste blättern |
| BROWSE drücken | Note 43 | Quellen ↔ Titel wechseln | zurück |
| LOAD A / B | Note 44 / 45 | Titel in Deck 1 / 2 laden | in Deck 3 / 4 laden |
| SNAP | Note 38 | Bibliothek ein/aus | Automix an/aus |
| SETTINGS | Note 39 | Ansicht wechseln | Crossfader FX: Übergang jetzt (Transition Now) |
| QUANT | Note 40 | Quantize an/aus | Crossfader FX an/aus |

## Deck-Steuerung
| Bedienelement | sendet | djay-Funktion | mit SHIFT |
|---|---|---|---|
| REL/INTL A / B | Note 48 / 49 | Deck 1 / 2: DVS an/aus (Steuermodus) | nächster Filter FX |
| SYNC A / B | Note 50 / 51 | Deck 1 / 2: Sync | Sync-Master |
| FLUX A / B | Note 66 / 75 | Deck 1 / 2: FLUX halten = Pre-Trigger-Ebene (leuchtet, solange gedrückt) | Slip-Modus |
| LOOP A / B drehen | CC 17 / 18 (rel.) | Deck 1 / 2: Loop-Länge | Loop verschieben |
| LOOP A / B drücken | Note 58 / 81 | Deck 1 / 2: Auto-Loop an/aus | Reloop |

## Effekte
| Bedienelement | sendet | djay-Funktion | mit SHIFT |
|---|---|---|---|
| A-FX1 / A-FX2 | Note 54 / 55 | Deck 1: FX 1 / FX 2 an/aus | |
| B-FX1 / B-FX2 | Note 77 / 78 | Deck 2: FX 1 / FX 2 an/aus | |
| FX Dry/Wet links / rechts | CC 26 / 103 | Deck 1 / 2: FX 1 Wet/Dry | |
| FX Parameter links / rechts | CC 27 / 104 | Deck 1 / 2: FX 1 Parameter | |
| FX1 ON / FX2 ON | Note 53 / 76 | Deck 1 / 2: Echo Out | |

## Pads und Ebenen
| Bedienelement | sendet | Funktion |
|---|---|---|
| DECK A / DECK B | Note 61 / 69 | Ebenen-Taste 1 (schaltet die Firmware) |
| DECK C / DECK D | Note 60 / 70 | Ebenen-Taste 2 (schaltet die Firmware) |
| Pads links | Note 62–65 | |
| Pads rechts | Note 71–74 | |

| Ebene | DECK A/B | DECK C/D | Pads 1–4 | FLUX gehalten | mit SHIFT |
|---|---|---|---|---|---|
| 1 | aus | aus | Cue-Punkte 1–4 (Kanal 1) | Pre-Trigger Cue 1–4 | Cue löschen |
| 2 | an | aus | Cue-Punkte 5–8 (Kanal 4) | Pre-Trigger Cue 5–8 | Cue löschen |
| 3 | aus | an | Neural Mix an/aus: Vocals, Melodie, Bass, Drums (Kanal 5) | dieselbe Spur per Pre-Trigger | Spur solo |
| 4 | an | an | Abschnitt zurück, Abschnitt vor, Phrase Sync, Loop über den Abschnitt (Kanal 6) | Pre-Align Cue 1–4 | Beat Jump 1 Phrase zurück / vor, Magic Cue Points an/aus, Play/Pause per Pre-Trigger |

Die Ebenen schaltet die Firmware selbst. Pad-Farbe je Ebene: 1 blau, 2 lila, 3 gelb, 4 weiß.

**FLUX halten** schaltet für sein Deck eine zweite Belegung der Pads ein (djay-Modifier 4 für Deck 1, 5 für Deck 2), wie
SHIFT: FLUX gedrückt halten, Pad drücken, loslassen. Danach sind die Pads wieder normale Cues. Pre-Trigger
und Pre-Align führen die Aktion nicht sofort aus, sondern am Ende des laufenden Abschnitts bzw. passend zur Phrase
(TrackSense in djay 6). Die Pads zeigen dabei weiter die Cue-Farben. SHIFT wirkt unabhängig von FLUX.

**Kopfhörer, Master und Booth** regelt der Z2 selbst. Bis Version 8 lagen sie zusätzlich auf djays Reglern
und wurden dadurch doppelt geregelt (bei 12 Uhr stand djay schon auf Maximum). Seit Version 9 sind sie nicht belegt; djays
eigene Regler bleiben, wo du sie hinstellst.

**Cue Mix** steuert seit Version 10 djays Kopfhörer-Mix. Dazu gehört die Firmware ab Beta 5: Ist mindestens eine
TRAKTOR-Taste an (DVS), gibt der Z2 nur djays Kopfhörersignal aus und mischt selbst keinen Master dazu. djay bestimmt
dann den Kopfhörer allein, auch mit der Pre-Cueing-Option „Auto Select“. Sind beide TRAKTOR-Tasten aus (echtes Vinyl),
mischt der Z2 wie ab Werk Cue und Master. Mit älterer Firmware (Beta 2 bis 4) bitte Mapping Version 9 nehmen, sonst ist
der Master doppelt im Kopfhörer.

**LEDs blinken orange oder leuchten alle orange?** Dann schaltet NIs Controller Editor die LEDs mit (nur wenn NIs
Z2-Software auf demselben Computer installiert ist). Abhilfe: die Vorlage aus [`controller-editor/`](controller-editor/)
im Controller Editor auswählen. Das Mapping gehört auf das Gerät „Traktor Kontrol Z2“, nicht auf „Traktor Kontrol Z2 MIDI“.

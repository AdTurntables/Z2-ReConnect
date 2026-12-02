"""Builds the English versions of the graphics from the German HTML files."""
import re, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def conv(src, dst, R, pre=None):
    s = open(src, encoding="utf-8").read()
    if pre: s = pre(s)
    for a, b in R:
        assert a in s, a
        s = s.replace(a, b)
    open(dst, "w", encoding="utf-8").write(s)

LAYERS = [("EBENE 1", "LAYER 1"), ("EBENE 2", "LAYER 2"), ("EBENE 3", "LAYER 3"), ("EBENE 4", "LAYER 4")]

conv("z2_djay_mapping.html", "z2_djay_mapping_en.html", [
    ('<html lang="de">', '<html lang="en">'),
    ('Was macht <span>welcher Knopf?</span>', 'What does <span>each control do?</span>'),
    ('<span><b>4 Decks</b> am iPad</span><span><b>djay mischt</b> intern</span><span><b>DVS</b> per REL/INTL</span><span>4 Pad-Ebenen</span><span><b>Cue-Farben</b> + Pegel</span>',
     '<span><b>4 decks</b> on iPad</span><span><b>djay mixes</b> internally</span><span><b>DVS</b> via REL/INTL</span><span>4 pad layers</span><span><b>Cue colours</b> + meters</span>'),
    ('<h3>EFFEKTE</h3>', '<h3>EFFECTS</h3>'), ('<h3>BIBLIOTHEK</h3>', '<h3>LIBRARY</h3>'),
    ('Gain + EQ Deck 1 / 2', 'Gain + EQ deck 1 / 2'), ('Filter Deck 1 / 2', 'Filter deck 1 / 2'),
    ('Lautstärke Deck 1 / 2', 'Volume deck 1 / 2'), ('Lautstärke Deck 3 / 4', 'Volume deck 3 / 4'),
    ('Vorhören Deck 1 / 2<span class="s">Deck 3 / 4</span>', 'Headphone cue deck 1 / 2<span class="s">deck 3 / 4</span>'),
    ('Crossfader + Kurve', 'Crossfader + curve'), ('Hamster-Modus an/aus', 'Hamster mode on/off'),
    ('Kopfhörer · Cue/Mix', 'Headphones · cue/mix'), ('Main und Booth', 'Main and booth'),
    ('Mikro an/aus · Pegel · Echo', 'Mic on/off · level · echo'),
    ('FX 1 / FX 2 an Deck 1 / 2', 'FX 1 / FX 2 on deck 1 / 2'),
    ('<b style="color:var(--text)">Echo Out</b> Deck 1 / 2', '<b style="color:var(--text)">Echo out</b> deck 1 / 2'),
    ('<span class="k">XF · XF-KURVE</span>', '<span class="k">XF · XF CURVE</span>'),
    ('<span class="k">FX-REGLER</span>', '<span class="k">FX KNOB</span>'),
    ('BROWSE drehen', 'BROWSE turn'), ('BROWSE drücken', 'BROWSE push'), ('LOOP drehen', 'LOOP turn'), ('LOOP drücken', 'LOOP push'),
    ('Titel blättern<span class="s">Quellen blättern</span>', 'Scroll tracks<span class="s">scroll sources</span>'),
    ('Quellen ↔ Titel<span class="s">zurück</span>', 'Sources ↔ tracks<span class="s">back</span>'),
    ('Laden in Deck 1 / 2<span class="s">in Deck 3 / 4</span>', 'Load to deck 1 / 2<span class="s">to deck 3 / 4</span>'),
    ('Bibliothek ein/aus', 'Show/hide library'), ('Ansicht wechseln', 'Switch view'), ('Quantize an/aus', 'Quantize on/off'),
    ('DVS an/aus (Timecode)', 'DVS on/off (timecode)'), ('Sync<span class="s">Sync-Master</span>', 'Sync<span class="s">sync master</span>'),
    ('Slip-Modus', 'Slip mode'), ('Loop-Länge<span class="s">Loop verschieben</span>', 'Loop length<span class="s">move loop</span>'),
    ('Auto-Loop an/aus<span class="s">Reloop</span>', 'Auto loop on/off<span class="s">reloop</span>'),
    ('Eingang (Hardware)', 'Input select (hardware)'),
    ('PADS · EBENEN MIT DECK A + C (RECHTS B + D)', 'PADS · LAYERS VIA DECK A + C (RIGHT: B + D)'),
    *LAYERS,
    ('<div class="t">Cue 1–4</div><div class="d">in Cue-Farbe · SHIFT löscht</div>', '<div class="t">Cues 1–4</div><div class="d">in cue colour · SHIFT deletes</div>'),
    ('<div class="t">Cue 5–8</div><div class="d">in Cue-Farbe · SHIFT löscht</div>', '<div class="t">Cues 5–8</div><div class="d">in cue colour · SHIFT deletes</div>'),
    ('<p>djay-Audioeinstellungen: Mixer-Modus <b>Intern</b>, Ausgabe <b style="white-space:nowrap">Kanal 1-2</b>, Kopfhörer <b style="white-space:nowrap">Kanal 3-4</b>, DVS-Eingang <b style="white-space:nowrap">Deck 1 = Kanal 3-4</b>, <b style="white-space:nowrap">Deck 2 = Kanal 5-6</b>. Am Z2 die oberen <b>TRAKTOR</b>-Tasten A und B einschalten (leuchten orange), dann DVS mit <b>REL / INTL</b>.</p>',
     '<p>djay audio settings: mixer mode <b>Internal</b>, output <b style="white-space:nowrap">ch 1-2</b>, headphones <b style="white-space:nowrap">ch 3-4</b>, DVS input <b style="white-space:nowrap">deck 1 = ch 3-4</b>, <b style="white-space:nowrap">deck 2 = ch 5-6</b>. On the Z2 switch on the <b>TRAKTOR</b> buttons A and B at the top (lit orange), then DVS with <b>REL / INTL</b>.</p>'),
    ('Vocals · Melodie · Bass · Drums', 'Vocals · melody · bass · drums'),
    ('<div class="t">frei</div><div class="d">für eigene Belegung</div>', '<div class="t">free</div><div class="d">map it your way</div>'),
    ('<b>Braucht die Firmware Z² Re:Connect 0.9.0 Beta 2 · Mapping Version 8.</b><br>Inoffizielles Community-Projekt, nicht von Native Instruments oder Algoriddim.',
     '<b>Requires the Z² Re:Connect 0.9.0 Beta 2 firmware · mapping version 8.</b><br>Unofficial community project, not affiliated with Native Instruments or Algoriddim.'),
])
print("ok")

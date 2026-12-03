# Controller Editor template: no LED conflict with djay (Mac/Windows with NI software)

**Only needed if NI's Z2 software (driver, Controller Editor) is installed on the same computer as djay**, for example
because you still use Traktor there. On iPad/iPhone it is not needed.

**Problem:** NI's Controller Editor keeps talking to the Z2 and switches the LEDs itself: pads flash orange when pressed
and then djay's cue colours come back.

**Fix:** import `DJ Pro Clean Off.nckz2` in the Controller Editor (File → Import…) and select it for the Z2. In this
template the controls are switched off, so the Controller Editor leaves the LEDs alone. Traktor does not use Controller
Editor templates and keeps working as before. To undo it, select your previous template again.

If you only use djay on this computer, you can instead remove NI's Z2 software with Native Access.

**Two Z2 MIDI devices in djay?** With NI's software installed, the Z2 shows up twice: the USB-MIDI device of
Z2-Re:Connect (use the djay mapping on this one) and a device from NI's driver / Controller Editor (switch it off in
djay). With the right one, all knobs and EQs work and the pads show the cue colours.

Made and tested by a tester on macOS, thank you!

---

# Controller-Editor-Vorlage: kein LED-Konflikt mit djay (Mac/Windows mit NI-Software)

**Nur nötig, wenn auf demselben Computer wie djay NIs Software für den Z2 installiert ist** (Treiber, Controller
Editor), zum Beispiel weil dort noch Traktor benutzt wird. Am iPad/iPhone braucht es das nicht.

**Problem:** NIs Controller Editor spricht weiter mit dem Z2 und schaltet die LEDs selbst: Pads blinken beim Drücken
orange, danach kommen die Cue-Farben von djay zurück.

**Lösung:** `DJ Pro Clean Off.nckz2` im Controller Editor importieren (File → Import…) und für den Z2 auswählen. In
dieser Vorlage sind die Bedienelemente abgeschaltet, der Controller Editor lässt die LEDs in Ruhe. Traktor benutzt keine
Controller-Editor-Vorlagen und funktioniert weiter wie bisher. Rückgängig: die vorherige Vorlage wieder auswählen.

Wer am Computer nur djay benutzt, kann stattdessen NIs Z2-Software mit Native Access entfernen.

**Zwei Z2-MIDI-Geräte in djay?** Mit installierter NI-Software erscheint der Z2 zweimal: das USB-MIDI-Gerät von
Z2-Re:Connect (dafür das djay-Mapping nutzen) und ein Gerät von NIs Treiber / Controller Editor (in djay ausschalten).
Am richtigen funktionieren alle Regler und EQs, und die Pads zeigen die Cue-Farben.

Erstellt und unter macOS getestet von einem Tester, danke!

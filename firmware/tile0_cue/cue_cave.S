// Beta 5: headphones in DVS mode (core 0). Own code.
// Replaces the call of NI's cue crossfade (LinXfade "cuexf") in the mixer process.
// In: r0 = cuexf state, r1 = cue bus (USB 3/4 + cue sends), r2 = main bus, r3 = output, r4 = mixer object.
// Mixer+0x78 / +0x300 hold out_gain gain2 of channel A / B: 0 while the TRAKTOR button mutes the channel.
// A TRAKTOR button on: the cue bus goes to the headphones unchanged (djay mixes the headphones).
// Both off: NI's crossfade as before (tail jump, lr untouched).
    .text
    .globl cue_cave
    .align 2
cue_cave:
    ldc   r11, 0x1e
    ldw   r11, r4[r11]
    bf    r11, .Lcopy
    ldc   r11, 0xc0
    ldw   r11, r4[r11]
    bf    r11, .Lcopy
    bu    XFADE
.Lcopy:
    ldc   r11, 32
.Lloop:
    sub   r11, r11, 1
    ldw   r0, r1[r11]
    stw   r0, r3[r11]
    bt    r11, .Lloop
    retsp 0
cue_cave_end:

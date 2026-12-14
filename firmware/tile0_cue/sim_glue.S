// Test glue: call cue_cave with r4 = mixer like NI's mixer process does.
#define XFADE ni_xfade
#include "cue_cave.S"
    .globl call_cave
    .align 2
call_cave:                       // (obj, a, b, out, mixer)
    entsp 2
    stw   r4, sp[1]
    ldw   r4, sp[3]
    bl    cue_cave
    ldw   r4, sp[1]
    retsp 2

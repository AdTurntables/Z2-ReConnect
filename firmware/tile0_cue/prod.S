// Production bytes: cave at CAVE, NI's crossfade at XF, call site at CALL (absolute addresses given by -D).
    .text
callsite:
    bl    callsite + (CAVE - CALL)
    .align 4
#define XFADE cue_cave - (CAVE - XF)
#include "cue_cave.S"

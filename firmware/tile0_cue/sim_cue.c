/* Simulator test of cue_cave against NI's own crossfade (bytes taken from the local tile image at build time). */
#include <stdio.h>
#include <string.h>
extern void ni_xfade(int *obj, int *a, int *b, int *out);
extern void call_cave(int *obj, int *a, int *b, int *out, int *mixer);
static unsigned seed = 12345;
static int rnd(void) { seed = seed * 1664525u + 1013904223u; return (int)seed >> 8; }   /* 24-bit audio */
static int mixer[0x7b0 / 4];
int main(void) {
    int a[32], b[32], o1[32], o2[32], st1[7], st2[7], fails = 0, c, blk, i;
    static const int gains[4][2] = {{0x1000000, 0x1000000}, {0, 0x1000000}, {0x1000000, 0}, {0, 0}};
    for (c = 0; c < 4; c++) {
        int *obj = mixer + 0x698 / 4;
        /* targets, feedback, current, steps: a move in progress, like after a turn of CUE MIX */
        int init[7] = {0x7fffff80, 0x20000000, 0, 0x10000000, 0x7fffff80, 0x00400000, 0x00300000};
        memset(mixer, 0x55, sizeof mixer);
        mixer[0x78 / 4] = gains[c][0]; mixer[0x300 / 4] = gains[c][1];
        memcpy(obj, init, sizeof init); memcpy(st1, init, sizeof init);
        for (blk = 0; blk < 200; blk++) {
            for (i = 0; i < 32; i++) { a[i] = rnd(); b[i] = rnd(); o1[i] = o2[i] = rnd(); }
            call_cave(obj, a, b, o2, mixer);
            if (c == 0) {                              /* both TRAKTOR buttons off: must equal NI exactly */
                ni_xfade(st1, a, b, o1);
                if (memcmp(o1, o2, sizeof o1) || memcmp(st1, obj, sizeof st1)) fails++;
            } else {                                   /* a TRAKTOR button on: output = cue bus, state untouched */
                if (memcmp(a, o2, sizeof a) || memcmp(init, obj, sizeof init)) fails++;
            }
        }
        memcpy(st2, obj, sizeof st2);
        printf("case %d (A %s, B %s): %s\n", c, gains[c][0] ? "off" : "TRAKTOR", gains[c][1] ? "off" : "TRAKTOR",
               fails ? "FAIL" : "ok");
    }
    for (i = 0; i < 0x7b0 / 4; i++)                    /* nothing else in the mixer object touched */
        if (i != 0x78 / 4 && i != 0x300 / 4 && (i < 0x698 / 4 || i >= 0x698 / 4 + 7) && mixer[i] != 0x55555555) fails++;
    printf(fails ? "CUE CAVE TEST FAILED\n" : "CUE CAVE TEST PASSED\n");
    return fails != 0;
}

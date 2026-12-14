"""Beta 5: headphones in DVS mode (core 0, firmware 42 and 51). Own code, source: firmware/tile0_cue/cue_cave.S.

  python patch_tile0_cue.py <t0_in.bin> <t0_out.bin>

NI's cue mix ("cuexf") puts cue bus and main bus both at full level on the headphones over most of the CUE MIX
travel, and djay adds its own master part on USB 3/4, so the headphones got the master twice. With this patch the
mixer process calls a small routine in the unused alignment gap before 0x1a380 instead of NI's crossfade: while a
TRAKTOR button mutes its channel (out_gain gain2 = 0 at mixer+0x78 / +0x300) the cue bus (USB 3/4) goes to the
headphones unchanged, otherwise NI's crossfade runs as before. Nothing else changes; the image keeps its size.
"""
import sys

BASE = 0x10000
CALL_OLD = bytes.fromhex("02f060d5")          # bl fn_1617e (42) / fn_161aa (51), same distance in both
CALL_NEW = bytes.fromhex("05f065d3")          # bl cave, same distance in both
CAVE = bytes.fromhex("de6a" "f34d" "c67a"     # ldc r11,0x1e ; ldw r11,r4[r11] ; bf r11,copy
                     "03f0c06a" "f34d" "c27a" # ldc r11,0xc0 ; ldw r11,r4[r11] ; bf r11,copy
                     "83f00e77"               # bu NI crossfade (tail jump)
                     "e06a" "3d9a" "874c"     # copy: ldc r11,32 ; loop: sub r11,r11,1 ; ldw r0,r1[r11]
                     "8ffcec07" "c576" "c077")  # stw r0,r3[r11] ; bt r11,loop ; retsp 0
#           call site, cave,   NI crossfade, gap end (next code block, aligned to 0x80)
SITES = {"42": (0x1743a, 0x1a308, 0x1617e, 0x1a380),
         "51": (0x17466, 0x1a334, 0x161aa, 0x1a380)}
SETUP = bytes.fromhex("1af01868095dc010")     # ldc r0,0x698 ; ldw r4,sp[9] ; add r0,r4,r0 (24 bytes before the call)


def patch(t0):
    t = bytearray(t0)
    fw = [k for k, (call, *_) in SITES.items() if t[call - BASE:call - BASE + 4] == CALL_OLD]
    assert len(fw) == 1, "cue mix call not found (already patched or unknown firmware)"
    call, cave, xf, end = SITES[fw[0]]
    assert t[call - 24 - BASE:call - 16 - BASE] == SETUP, "unexpected code before the cue mix call"
    assert t[xf - BASE:xf - BASE + 2] == bytes.fromhex("4777"), "NI crossfade not at the expected address"
    assert not any(t[cave - BASE:end - BASE]), "alignment gap is not empty"
    assert call + 4 + 2 * 0x1765 == cave and cave + 0x12 - 2 * 0x20ce == xf, "branch distances do not fit"
    t[call - BASE:call - BASE + 4] = CALL_NEW
    t[cave - BASE:cave - BASE + len(CAVE)] = CAVE
    return bytes(t), fw[0]


if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    out, fw = patch(open(sys.argv[1], "rb").read())
    open(sys.argv[2], "wb").write(out)
    print("firmware %s: cue mix call redirected, %d bytes of own code in the gap" % (fw, len(CAVE)))

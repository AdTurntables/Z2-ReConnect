#!/usr/bin/env python3
"""Z2-Re:Connect – SPI rescue for a Z2 that hangs on the bridge (e.g. a unit with an unsupported flash chip).

  python z2_spi_rescue.py <dump1.bin> <dump2.bin> <z2rc_bridge.z2bridge> [<output.bin>]

What it does (offline, on your own computer; nothing is sent anywhere):
  1. Both dumps (two separate reads of the flash chip with an SPI programmer) must be byte-identical.
  2. It searches the dump for the bridge firmware EXACTLY as it is in z2rc_bridge.z2bridge (from the tester
     package), on any 256-byte boundary. It must be found exactly once.
  3. It writes a copy of the dump in which ONLY the first 4 bytes of that bridge (its image tag) are 0x00.
     The boot loader then no longer sees the bridge and starts the factory firmware again.
  4. It checks that exactly 4 bytes differ and prints what it found (no firmware content is printed).
Additionally it reports how the boot loader would see the flash, as far as our model of the loader goes (taken
from a factory firmware 30 unit). On other units that model may not fit; that is reported, not fatal.

Write the output file back with your SPI programmer, then remove the clip and switch the Z2 on.
Keep the dumps PRIVATE: they contain Native Instruments' firmware. Do not share or upload them.
Own code (Z2-Re:Connect), MIT licence. No warranty.
"""
import hashlib, os, struct, sys

TAG = 0x01A551E5
REV = bytes(int("{:08b}".format(b)[::-1], 2) for b in range(256))
SELF_ID = bytes([ord(c) for c in "Z2RCSELF"] + [
    0xa6, 0xc8, 0xd3, 0x21, 0x7f, 0x41, 0x32, 0xaa, 0xa1, 0x46, 0x12, 0xa0, 0x7b, 0x83, 0x90, 0x83,
    0x36, 0xc2, 0xb9, 0x79, 0x28, 0x6f, 0xb2, 0xf5])           # dfu/selfcheck.c bridge_self_id


def word(d, a):
    return struct.unpack("<I", bytes(REV[b] for b in d[a:a + 4]))[0] if a + 4 <= len(d) else None


def crc_step(c, x):                                        # xcore crc32 instruction, poly 0xEDB88320
    for i in range(32):
        b = c & 1
        c = (c >> 1) | (((x >> i) & 1) << 31)
        if b:
            c ^= 0xEDB88320
    return c


def loader_valid(d, a):
    """Our model of the loader's check (factory firmware 30): tag, header CRC, body CRC. Returns version or None."""
    if word(d, a) != TAG or a + 256 > len(d):
        return None
    h = [word(d, a + 4 * i) for i in range(64)]
    c = 0xFFFFFFFF
    for x in h[4:64]:
        c = crc_step(c, x)
    if (~crc_step(c, h[1])) & 0xFFFFFFFF:
        return None
    n = (h[5] >> 2) - 4
    if n <= 0 or a + 0x10 + 4 * n > len(d):
        return None
    c = 0xFFFFFFFF
    for i in range(n):
        c = crc_step(c, word(d, a + 0x10 + 4 * i))
    return h[4] if not ((~crc_step(c, h[2])) & 0xFFFFFFFF) else None


def loader_view(d):
    """What the loader would start (model). Returns (text, factory_ok)."""
    w0, s, l = word(d, 0), word(d, 8), word(d, 12)
    fac = (w0 + 2) * 4 if w0 is not None and w0 < 0x4000 else None
    fv = loader_valid(d, fac) if fac is not None else None
    if fac is None or s is None or not l or s % 256 or l % 256 or not s < l:      # s == 0: REV 8 boards (dump 2.12.2026)
        return "loader config words not understood by our model (other loader?)", False
    pick, best, valid = (fac if fv is not None else None), (fv or 0), []
    for a in range(s, min(l, len(d)), 256):
        v = loader_valid(d, a)
        if v is not None:
            valid.append((a, v))
            if v >= best:
                best, pick = v, a
    return ("factory image at 0x%x: %s; search window 0x%x..0x%x; valid upgrade images: %s; loader would start: %s"
            % (fac, "valid" if fv is not None else "NOT valid in our model", s, l,
               ", ".join("0x%x (v%d)" % x for x in valid) or "none",
               ("0x%x" % pick) if pick is not None else "nothing (model)"), fv is not None)


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    d1, d2, br = (open(p, "rb").read() for p in argv[:3])
    out = argv[3] if len(argv) > 3 else os.path.splitext(argv[0])[0] + "_rescued.bin"
    print("dump 1: %d bytes, sha256 %s" % (len(d1), hashlib.sha256(d1).hexdigest()))
    print("dump 2: %d bytes, sha256 %s" % (len(d2), hashlib.sha256(d2).hexdigest()))
    print("bridge: %d bytes, sha256 %s" % (len(br), hashlib.sha256(br).hexdigest()))
    if d1 != d2:
        print("STOP: the two dumps differ. Re-seat the clip, read again until two reads are identical.")
        return 1
    if len(d1) < 0x10000 or len(d1) & (len(d1) - 1):
        print("STOP: unexpected dump size (expected a power of two, e.g. 524288 or 1048576 bytes).")
        return 1
    if d1.count(b"\xff") == len(d1) or d1.count(b"\x00") == len(d1):
        print("STOP: the dump is empty (all 0xFF or 0x00): the programmer did not read the chip.")
        return 1
    if word(br, 0) != TAG or len(br) % 256:
        print("STOP: this is not the bridge file z2rc_bridge.z2bridge from the tester package.")
        return 1
    w5 = word(br, 20)
    body = br[:w5] if 0 < w5 <= len(br) else br
    hits = [a for a in range(0, len(d1) - len(body) + 1, 256) if d1[a:a + len(body)] == body]
    print("bridge found at: %s" % (", ".join("0x%x" % a for a in hits) or "nowhere"))
    if len(hits) != 1:
        print("STOP: the bridge must be found exactly once. Nothing written. Please post this output.")
        return 1
    a = hits[0]
    if a < 0x1000:
        print("STOP: bridge below 0x1000 (where the boot loader lives) - unexpected. Nothing written.")
        return 1
    ids = d1.count(bytes(REV[b] for b in SELF_ID))
    print("bridge self id in the dump: %d time(s)" % ids)
    before, ok_before = loader_view(d1)
    fixed = bytearray(d1)
    fixed[a:a + 4] = b"\x00\x00\x00\x00"
    fixed = bytes(fixed)
    diff = [i for i in range(len(d1)) if d1[i] != fixed[i]]
    if diff != [a, a + 1, a + 2, a + 3]:
        print("STOP: internal check failed (%d bytes differ)." % len(diff))
        return 1
    after, ok_after = loader_view(fixed)
    print("loader model before: " + before)
    print("loader model after:  " + after)
    if not ok_after:
        print("NOTE: our loader model (from a firmware-30 unit) does not fully understand this flash. That is expected on"
              " other board revisions and does not make the rescue unsafe: only the bridge's 4-byte tag is changed.")
    open(out, "wb").write(fixed)
    print("\nwritten: %s\n  sha256 %s\n  only bytes 0x%x..0x%x changed (bridge tag -> 00 00 00 00)"
          % (out, hashlib.sha256(fixed).hexdigest(), a, a + 3))
    print("Next: write this file back with your SPI programmer (and verify), remove the clip, switch the Z2 on.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

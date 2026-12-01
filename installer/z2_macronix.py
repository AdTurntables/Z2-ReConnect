"""Z2 Re:Connect: make a firmware image know the flash chip of the later Z2 boards (Macronix MX25L8006E).

Background (BRIDGE_STATUS.md, 28.11.-01.12.2026): Z2 units with factory firmware 51 ("MX2 REAR REV 8") carry a
Macronix MX25L8006E instead of the Atmel AT25DF041A. Firmware 42 - and so Z2 Re:Connect, which is a patch on top of
it - lists six flash chips, none of them the Macronix. Without it the firmware cannot reach its own flash (no later
update, no way back). The chip list is a plain data table inside the image: this module replaces the entry of a chip
no Z2 was ever built with (Altera EPCS1, 128 KiB) by the Macronix entry and repairs the image checksum.

The Macronix values are the chip's own commands (data sheet); NI uses the same ones for this chip in other devices
(seen read-only in Device Updater 1.2.0). Nothing here contains NI code or data.

    variant, info = macronix_variant(image)      # image: firmware as the installer handles it (flash form)

NOT yet run on any device. Own code (Z2-Re:Connect).
"""
import struct

TAG = 0x01A551E5
REV = bytes(int("{:08b}".format(b)[::-1], 2) for b in range(256))
ENTRY = 112                                       # bytes per chip entry (28 words)


def _entry(flash_id, pages, id_cmd, id_bytes, id_value, erase_size, prot_type, prot, layout, sector, log2=()):
    w = [0] * 28
    w[0], w[1], w[2], w[3], w[4] = flash_id, 256, pages, 3, 8
    w[5] = id_cmd | 0 << 8 | id_bytes << 16
    w[6], w[7], w[8] = id_value, 0x20, erase_size
    w[9] = 0x06 | 0x04 << 8                        # WREN, WRDI
    w[10], w[11], w[12] = prot_type, prot, 0x02    # protection type, values, page program
    w[13] = 0x0B | 1 << 8                          # fast read, 1 dummy byte
    w[14], w[15] = layout, sector
    b = bytearray(struct.pack("<28I", *w))
    if log2:
        b[64] = len(log2)
        b[65:65 + len(log2)] = bytes(log2)
    struct.pack_into("<3I", b, 100, 0x05, 0x01, 0x01)   # RDSR, WRSR, WIP mask
    return bytes(b)


# the entry that gets replaced, exactly as the standard list has it (Altera EPCS1: id command ABh, 1 byte, 10h)
def _epcs1():
    w = [0] * 28
    w[0], w[1], w[2], w[3], w[4] = 1, 256, 512, 3, 8
    return struct.pack("<5I", *w[:5]) + bytes([0xAB, 3, 1, 0]) + struct.pack("<I", 0x10)


EPCS1_HEAD = _epcs1()                              # first 28 bytes identify the entry
ATMEL_HEAD = struct.pack("<5I", 2, 256, 2048, 3, 8) + bytes([0x9F, 0, 3, 0]) + struct.pack("<I", 0x1F4401)
# Macronix MX25L8006E: 1 MiB, id 9Fh -> C2 20 14, regular 4 KiB sectors (erase 20h), protection through the status
# register (protect 1Ch, unprotect 00h), page program 02h, fast read 0Bh + 1 dummy, RDSR 05h, WRSR 01h, WIP bit 0.
MACRONIX = _entry(98, 4096, 0x9F, 3, 0xC22014, 0, 1, 0x1C, 0, 4096)


def _plain(b): return bytes(REV[x] for x in b)


def _crc_step(c, x):                               # xcore crc32 instruction, polynomial 0xEDB88320
    for i in range(32):
        bit = c & 1
        c = (c >> 1) | (((x >> i) & 1) << 31)
        if bit: c ^= 0xEDB88320
    return c


def _solve_final(c):
    """x with ~crc_step(c, x) == 0. crc_step is linear over GF(2): step(c, x) = step(c, 0) ^ step(0, x)."""
    target = _crc_step(c, 0) ^ 0xFFFFFFFF
    basis = []                                     # (value, x) pairs, reduced
    for i in range(32):
        v, x = _crc_step(0, 1 << i), 1 << i
        for bv, bx in basis:
            if v ^ bv < v: v, x = v ^ bv, x ^ bx
        if v:
            basis.append((v, x)); basis.sort(reverse=True)
    x = 0
    for bv, bx in basis:
        if target ^ bv < target: target, x = target ^ bv, x ^ bx
    if target: raise ValueError("checksum not solvable")
    return x


def body_crc_ok(plain):
    w5 = struct.unpack_from("<I", plain, 20)[0]
    c = 0xFFFFFFFF
    for i in range((w5 >> 2) - 4): c = _crc_step(c, struct.unpack_from("<I", plain, 0x10 + 4 * i)[0])
    return not (~_crc_step(c, struct.unpack_from("<I", plain, 8)[0]) & 0xFFFFFFFF)


def has_macronix(image):
    return MACRONIX[4:28] in _plain(image)        # page size .. id value (without the flash id word)


def macronix_variant(image):
    """Returns (new image, info text). Raises ValueError if the image is not what this was made for."""
    plain = bytearray(_plain(image))
    if struct.unpack_from("<I", plain, 0)[0] != TAG: raise ValueError("no image tag")
    w5 = struct.unpack_from("<I", plain, 20)[0]
    if not 0x1000 <= w5 <= len(plain) or w5 % 4: raise ValueError("image size field implausible")
    if not body_crc_ok(plain): raise ValueError("image checksum wrong before the change")
    if has_macronix(image): raise ValueError("image already lists the Macronix chip")
    hits = [i for i in range(0x100, w5 - 2 * ENTRY, 4) if plain[i:i + 28] == EPCS1_HEAD]
    if len(hits) != 1: raise ValueError("chip list not found exactly once (%d)" % len(hits))
    at = hits[0]
    if plain[at + ENTRY:at + ENTRY + 28] != ATMEL_HEAD: raise ValueError("chip list has an unexpected order")
    if at + ENTRY > w5: raise ValueError("chip list outside the image")
    plain[at:at + ENTRY] = MACRONIX
    c = 0xFFFFFFFF
    for i in range((w5 >> 2) - 4):
        c = _crc_step(c, struct.unpack_from("<I", plain, 0x10 + 4 * i)[0])
    struct.pack_into("<I", plain, 8, _solve_final(c))
    if not body_crc_ok(plain): raise ValueError("checksum repair failed")
    out = _plain(plain)
    diff = [i for i in range(len(image)) if image[i] != out[i]]
    if len(out) != len(image) or not all(8 <= i < 12 or at <= i < at + ENTRY for i in diff):
        raise ValueError("internal check: bytes outside the chip entry changed")
    return out, "chip entry at +0x%x replaced (Altera EPCS1 -> Macronix MX25L8006E), checksum repaired, %d bytes differ" % (at, len(diff))

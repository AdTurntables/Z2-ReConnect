"""Stand-ins for the tests of the factory-firmware-51 route: a made-up 'factory image', a made-up target image and
a real patch file between them, plus the hook that makes the installer use them. Nothing of NI is in here.
Own code."""
import hashlib, os, random, struct, tempfile, zlib, json
import make_patch

REV = bytes(int("{:08b}".format(b)[::-1], 2) for b in range(256))
rev = lambda b: bytes(REV[x] for x in b)


def _image(seed, size, version):
    r = random.Random(seed)
    body = bytearray(r.getrandbits(8) | 1 for _ in range(size))          # never 0x00 runs / never an all-FF page
    struct.pack_into("<6I", body, 0, 0x01A551E5, 0x11111111, 0x22222222, size, version, size)
    return rev(bytes(body))


FACTORY = _image(51, 0x3004, 0)            # like the real one: not a multiple of 64, version 0
TARGET = _image(52, 0x3400, 2)
FACTORY_ADDR = 0xb60
FLASH_HEAD = rev(struct.pack("<4I", 0x2d6, 0x90007327, 0, 0x70000))   # like the dump: loader length, -, search start, limit
# a settings record as the firmware stores it (plain bytes): magic, then words; word 8 bit 0 = network mode
def settings_record(net=0):
    return struct.pack("<9I", 0x11300001, 0x7f, *([0xffffffff] * 6), net) + bytes(range(1, 101))
SLOT_ADDR = (FACTORY_ADDR + len(FACTORY) + 0xfff) & ~0xfff     # first 4-KiB sector behind the factory image


def patch_bytes(src=FACTORY, dst=TARGET):
    ops = make_patch.make_ops(src, dst)
    body = bytearray()
    for op in ops:
        if op[0] == "copy": body += struct.pack("<BII", 0, op[1], op[2])
        else: body += struct.pack("<BI", 1, len(op[1])) + op[1]
    head = json.dumps({"name": "test", "source_sha256": hashlib.sha256(src).hexdigest(), "source_size": len(src),
                       "target_sha256": hashlib.sha256(dst).hexdigest(), "target_size": len(dst)}).encode()
    return b"Z2PATCH1" + struct.pack("<I", len(head)) + head + zlib.compress(bytes(body), 9)


def install(zi, present=True):
    """Point the installer at the made-up firmware 51. present=False: the patch file is 'missing'."""
    zi.FW51_FACTORY_SHA256 = hashlib.sha256(FACTORY).hexdigest()
    zi.FW51_FACTORY_SIZE = len(FACTORY)
    zi.FW51_TARGET_SHA256 = hashlib.sha256(TARGET).hexdigest()
    d = tempfile.mkdtemp()
    if present: open(os.path.join(d, "test" + zi.FW51_PATCH_EXT), "wb").write(patch_bytes())
    if not hasattr(zi, "_here_orig"): zi._here_orig = zi._here
    orig = zi._here_orig
    find_patches_dir = [x for x in orig()]
    zi._here = lambda: list(find_patches_dir) + [d]

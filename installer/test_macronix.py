"""Offline test: firmware 42 from the user's own Device Updater -> Z2 Re:Connect -> Macronix variant. No hardware.
  py test_macronix.py <DeviceUpdater_120_PC.zip> [<DeviceUpdater_120_Mac.zip>]
Without an updater file the tests that need NI's firmware are skipped (it is never stored in the project).
"""
import hashlib, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import z2_installer as zi, z2_macronix as zm, z2_updater_fw as zu
import z2_spi_rescue as rescue

fails = 0
def check(name, cond):
    global fails
    print("%-86s %s" % (name, "ok" if cond else "FAIL"))
    if not cond: fails += 1

# --- the entry itself
p = zm.MACRONIX
w = struct.unpack("<28I", p)
check("Macronix entry: 112 bytes, 256-byte pages, 4096 pages, 3 address bytes, divider 8", len(p) == 112 and w[1:5] == (256, 4096, 3, 8))
check("  id 9Fh x3 -> C22014, erase 20h whole 4 KiB sector, WREN 06 WRDI 04", w[5] == 0x0003009F and w[6] == 0xC22014 and w[7] == 0x20 and w[8] == 0 and w[9] == 0x0406)
check("  status-register protection, unprotect value 00, PP 02, read 0B + 1 dummy", w[10] == 1 and (w[11] >> 8) & 0xFF == 0 and w[12] == 2 and w[13] == 0x010B)
check("  regular 4 KiB sectors, RDSR 05, WRSR 01, WIP 01", w[14] == 0 and w[15] == 4096 and w[25:28] == (5, 1, 1))
check("checksum solver: random states", all(not (~zm._crc_step(c, zm._solve_final(c)) & 0xFFFFFFFF) for c in (0, 1, 0xFFFFFFFF, 0x12345678, 0xEDB88320, 0xCAFEBABE)))

if len(sys.argv) < 2:
    print("no Device Updater file given: firmware tests skipped"); sys.exit(1 if fails else 0)

imgs = []
for path in sys.argv[1:]:
    img, why = zu.from_path(path)
    check("firmware 42 found in %s" % os.path.basename(path), img is not None and hashlib.sha256(img).hexdigest() == zi.NI42_SHA256)
    if img: imgs.append(img)
check("both files give the identical image", len(set(imgs)) == 1)
ni42 = imgs[0]
junk, why = zu.from_path(os.path.abspath(__file__))
check("another file: not found, no crash", junk is None)

pats = zi.find_patches()
target = None
for h, body in pats:
    if h["source_sha256"] == zi.NI42_SHA256: target = zi.apply_patch(h, body, ni42)
check("Z2 Re:Connect built from the updater's firmware 42 = the installer's target", target is not None and hashlib.sha256(target).hexdigest() == pats[0][0]["target_sha256"])

for name, base in (("NI firmware 42", ni42), ("Z2 Re:Connect", target)):
    check("%s: loader-valid before, no Macronix entry" % name, rescue.loader_valid(base, 0) is not None and not zm.has_macronix(base))
    var, info = zm.macronix_variant(base)
    print("   " + info)
    diff = [i for i in range(len(base)) if base[i] != var[i]]
    check("%s variant: same size, loader-valid (header + body CRC), lists the Macronix chip" % name,
          len(var) == len(base) and rescue.loader_valid(var, 0) == rescue.loader_valid(base, 0) and zm.has_macronix(var))
    check("%s variant: only the checksum word and one 112-byte entry differ" % name,
          all(8 <= i < 12 for i in diff[:4] if i < 12) and len({i for i in diff if i >= 12}) <= 112 and max(diff) - min(i for i in diff if i >= 12) < 112)
    check("%s variant: installer's own image check passes" % name, zi.image_problems(var) is None)
    plain = bytes(zm.REV[b] for b in var)
    n = sum(plain.count(struct.pack("<I", v)) for v in (0x1F4401, 0xEF3013, 0x208011, 0x208012, 0x1F6601))
    check("%s variant: the five other chips are still listed, EPCS1 is gone" % name, n >= 5 and zm.EPCS1_HEAD not in plain)
    try: zm.macronix_variant(var); again = False
    except ValueError: again = True
    check("%s variant: applying it twice is refused" % name, again)
    bad = bytearray(base); bad[0x5000] ^= 1
    try: zm.macronix_variant(bytes(bad)); r = False
    except ValueError: r = True
    check("%s with one flipped bit: refused (checksum wrong before the change)" % name, r)
    print("   variant sha256 %s" % hashlib.sha256(var).hexdigest())
print("macronix tests: %d failed" % fails)
sys.exit(1 if fails else 0)

"""Z2 Re:Connect: find NI firmware 42 for the Traktor Kontrol Z2 inside the user's OWN copy of NI's Device Updater.

  py z2_fw42_from_updater.py <DeviceUpdater.exe | DeviceUpdater (Mac binary) | DeviceUpdater_120_PC.zip>   -> report only

Why: units with factory firmware 51 never had firmware 42 in their update slot, so the installer cannot read it
from the device. NI's Device Updater 1.2.0 (a free download from NI) contains it. This module only LOCATES the image
in a file the user downloaded themselves and checks it against the known checksum of firmware 42; it runs locally,
nothing is sent anywhere, and no NI firmware is ever shipped with Z2 Re:Connect.
Own code (Z2-Re:Connect).
"""
import hashlib, io, os, struct, sys, zipfile

NI42_SHA256 = "208c0767c06baa0b99bd0600ced536dbef336b0218af885cd58f71e228198b16"   # as the installer reads it from a Z2
TAG = 0x01A551E5
REV = bytes(int("{:08b}".format(b)[::-1], 2) for b in range(256))
TAG_FLASH = bytes(REV[b] for b in struct.pack("<I", TAG))
MAX_FILE = 64 * 1024 * 1024


def _word(d, a):
    return struct.unpack("<I", bytes(REV[b] for b in d[a:a + 4]))[0]


def candidates(blob):
    """Every place that looks like an XMOS image header with a sane size. Yields (offset, size)."""
    a = blob.find(TAG_FLASH)
    while a >= 0:
        if a + 24 <= len(blob):
            w5 = _word(blob, a + 20)
            if 0x1000 <= w5 <= 0x20000 and a + w5 <= len(blob) and w5 % 4 == 0:
                yield a, w5
        a = blob.find(TAG_FLASH, a + 1)


def device_form(blob, a, w5):
    """The image as a Z2 returns it on UPLOAD: whole 256-byte pages, the rest of the last page as the updater sent it
    (64-byte blocks, last block zero-padded) and erased flash (0xFF) behind that. Several paddings are tried by the
    caller; this returns them in order of likelihood."""
    n = (w5 + 255) & ~255
    body = blob[a:a + w5]
    n64 = (w5 + 63) & ~63
    out = [body + bytes(n64 - w5) + b"\xff" * (n - n64),          # zero-padded to 64, then erased flash
           body + b"\xff" * (n - w5),                              # erased flash only
           body + bytes(n - w5),                                   # zeros only
           blob[a:a + n]]                                          # whatever follows in the file
    return out


def find_fw42(blob):
    """Returns (image bytes, offset in blob) of NI firmware 42 exactly as the installer expects it, or (None, None)."""
    for a, w5 in candidates(blob):
        for img in device_form(blob, a, w5):
            if hashlib.sha256(img).hexdigest() == NI42_SHA256:
                return img, a
    return None, None


def load_file(path):
    """Bytes to search: the file itself, or - for a zip - every member that is big enough to hold the image."""
    if os.path.getsize(path) > MAX_FILE:
        raise ValueError("file too big to be NI's Device Updater")
    data = open(path, "rb").read()
    if data[:2] == b"PK":
        blobs = []
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for i in z.infolist():
                if 0x10000 < i.file_size <= MAX_FILE and not i.filename.lower().endswith((".ttf", ".png", ".icns", ".rsrc")):
                    blobs.append((i.filename, z.read(i)))
        return blobs
    return [(os.path.basename(path), data)]


def from_path(path):
    """(image, description) or (None, reason)."""
    try:
        blobs = load_file(path)
    except (OSError, ValueError, zipfile.BadZipFile) as e:
        return None, str(e)
    for name, blob in blobs:
        img, a = find_fw42(blob)
        if img is not None:
            return img, "%s at 0x%x" % (name, a)
    return None, "firmware 42 for the Z2 not found in this file (expected NI Device Updater 1.2.0)"


if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    img, why = from_path(sys.argv[1])
    if img is None: sys.exit("NOT found: " + why)
    print("found NI firmware 42 for the Z2: %s, %d bytes, sha256 %s (matches the installer's checksum)"
          % (why, len(img), hashlib.sha256(img).hexdigest()))

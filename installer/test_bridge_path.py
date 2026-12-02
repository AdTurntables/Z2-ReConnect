"""Tests of the installer's bridge path (intermediate step, tester function) against a simulated Z2.
No hardware. Own code.

  python test_bridge_path.py <bridge.bin (sha256 = BRIDGE_SHA256)> <nifw42_dump> <expected beta2 image>

The simulated device ("World") models what was observed on the owner's Z2 on 25./26.11.2026:
  - factory firmware (bcdDevice 0x001E) with an empty slot: UPLOAD returns 0 bytes; DNLOAD from appIDLE
    goes to dfuERROR with status 0 and writes NOTHING (NI quirk), after CLRSTATUS it works;
  - the bridge (bcdDevice 0x0001): UPLOAD block 0xC7A0 = 16-byte trial report "Z2PB"; DNLOAD from appIDLE works;
    every start of an uncommitted bridge counts, the 4th deletes it (factory again) - the self-erase on the 4th
    start is proven in host tests and xsim, NOT yet observed on the device (ANNAHME);
  - an incomplete slot (power loss while writing) is not bootable: the factory firmware runs and its UPLOAD
    returns the incomplete bytes (derived from research/usb_dfu.md 6.3, ANNAHME);
  - NI Device Updater (simulated): installs firmware 42 over the bridge;
  - firmware 42 / Beta 2 (bcdDevice 0x002A): like the existing installer tests.
"""
import hashlib, os, random, struct, sys, tempfile
import z2_installer as zi, z2_macronix as zm
import test_fw51_fake as fk
fk.install(zi)                                    # factory firmware 51: made-up image + real patch mechanism

BRIDGE, NI42, BETA2 = (open(p, "rb").read() for p in sys.argv[1:4])
assert hashlib.sha256(BRIDGE).hexdigest() == zi.BRIDGE_SHA256, "wrong bridge file for this installer"
TMP = tempfile.mkdtemp()
BRIDGE_PATH = os.path.join(TMP, zi.BRIDGE_FILE)
open(BRIDGE_PATH, "wb").write(BRIDGE)
_orig_find = zi.find_file
USE_BRIDGE = {"on": True}
zi.find_file = lambda name: (BRIDGE_PATH if USE_BRIDGE["on"] else None) if name == zi.BRIDGE_FILE else _orig_find(name)
zi.time.sleep = lambda s: None
zi.default_updater_places = lambda: []            # tests: no search on this computer, only --updater
VARIANT = zm.macronix_variant(BETA2)[0]
assert hashlib.sha256(VARIANT).hexdigest() == zi.VARIANT_SHA256, "variant of this Beta 2 != installer's VARIANT_SHA256"
UPDATER = os.path.join(TMP, "DeviceUpdater.exe")   # stand-in for the user's own NI file: something + firmware 42 + something
open(UPDATER, "wb").write(b"MZ" + bytes(5000) + NI42 + bytes(3000))
NOT_UPDATER = os.path.join(TMP, "other.zip"); open(NOT_UPDATER, "wb").write(b"PK\x05\x06" + bytes(18))


class Inst(zi.Installer):
    def __init__(self, b, d, ask): super().__init__(b, d, ask, sleep=lambda s: None)
zi.Installer = Inst


class World:
    """Simulated Z2. Bridge = v2 (bcdDevice 0x0002) with the raw access of rawcmd.h. jedec/size: the flash chip."""
    def __init__(self, factory_bcd=0x001E, slot=None, quirk_twice=False, die_after_reset=False, trial_state=1,
                 junk=False, busy=False, jedec=0x1F4401, size=0x80000, die_on_reset=0, protected=False,
                 factory_img=None, slot_addr=0x20000, netmode=None):
        self.netmode = netmode                        # None: no settings record; 0/1: record with that bit
        # a factory-51 unit carries the (made-up) factory image; its slot is the first 4-KiB sector behind it
        if factory_bcd == 0x0033 and factory_img is None: factory_img, slot_addr = fk.FACTORY, fk.SLOT_ADDR
        self.factory_img, self.slot_addr = factory_img, slot_addr
        self.factory_bcd, self.slot = factory_bcd, slot
        self.trial_state, self.junk, self.busy, self.clr_count = trial_state, junk, busy, 0
        self.quirk_twice, self.die = quirk_twice, die_after_reset
        self.jedec, self.size, self.die_on_reset, self.resets, self.protected = jedec, size, die_on_reset, 0, protected
        self.starts, self.writes, self.present, self.pending, self.fresh = 0, 0, True, None, False
        self.bank = self.armed = 0
        self.kills = []
        rnd = random.Random(11)
        self.sector0 = bytes(rnd.getrandbits(8) for _ in range(0x1000))
        self.boot()

    def slot_kind(self):
        """what the boot loader would start"""
        if self.slot is None or self.junk or self.slot[:4] == bytes(4): return "factory"
        if self.slot == BRIDGE: return "bridge"
        return "ni"

    def running(self): return self.run          # latched at boot: writing the slot does not change what runs

    def boot(self):
        if self.slot_kind() == "bridge":
            self.starts += 1
            if self.starts > 3: self.slot, self.starts = None, 0          # trial limit: bridge deletes itself
        self.run = self.slot_kind()
        self.state = 5 if getattr(self, "busy", False) else 0   # busy: another program is downloading
        self.fresh = False
        self.quirk_seen = 0
        self.bank = self.armed = 0

    def bcd(self):
        return {"factory": self.factory_bcd, "bridge": 0x0002, "ni": 0x002A}[self.run]

    def flash(self):
        f = bytearray(self.sector0 + b"\xff" * (self.size - 0x1000))
        f[0:16] = fk.FLASH_HEAD                       # loader words as on a real unit (search limit 0x70000)
        if self.factory_img:
            f[fk.FACTORY_ADDR:fk.FACTORY_ADDR + len(self.factory_img)] = self.factory_img
        if self.slot: f[self.slot_addr:self.slot_addr + len(self.slot)] = self.slot
        if self.netmode is not None:
            for i, n in enumerate((0, self.netmode)):  # an older record and the current one
                rec = fk.settings_record(n); f[0x72000 + 256 * i:0x72000 + 256 * i + len(rec)] = rec
        return f

    def raw(self, block, n):
        was, self.armed, res = self.armed, 0, 0
        if 0xD000 <= block <= 0xDFFF:
            a = (self.bank * 0x40000 + (block - 0xD000) * 64) % self.size
            return bytes(self.flash()[a:a + 64])
        if 0xE000 <= block <= 0xE3FF:
            a = self.bank * 0x40000 + (block - 0xE000) * 256
            if not was: res = 3
            elif a != self.slot_addr or self.slot != BRIDGE: res = 4
            elif self.protected: res = 5
            else: self.slot = bytes(4) + self.slot[4:]; self.kills.append(a)
        elif 0xC7C0 <= block <= 0xC7FF: self.bank = block - 0xC7C0
        elif block == 0xC7B8: self.armed = 1
        r = bytearray(32); r[0:4] = b"Z2RW"; r[4] = 1; r[5] = 1 if self.jedec == 0x1F4401 else 1; r[6] = res; r[7] = self.armed
        r[8:12] = struct.pack("<I", self.jedec); r[12] = self.bank; r[21] = 2
        return bytes(r)

    # backend API used by the installer
    def count(self): return 1 if self.present else 0
    def open(self):
        if not self.present: raise zi.Z2Error("nodev")
        return {"vid": 0x17CC, "pid": 0x1130, "bcd": self.bcd()}
    def close(self): pass
    def get_state(self): return self.state
    def get_status(self): return bytes([0, 1, 0, 0, self.state, 0])
    def clr_status(self):
        self.clr_count += 1
        if self.state == 10: self.state = 2
        elif self.run != "bridge": self.state = 10                    # NI: CLRSTATUS elsewhere -> error
    def abort(self): self.state = 2 if self.state != 0 else 0
    def upload(self, block):
        if self.run == "bridge" and block == zi.TRIAL_QUERY:
            return b"Z2PB" + bytes([self.trial_state, self.starts, 3, 0, 0x00, 0x01, 0x01]) + bytes(5)
        if self.run == "bridge" and (0xC7B0 <= block <= 0xC7FF or 0xD000 <= block <= 0xE3FF):
            assert self.state in (0, 2), "raw request in state %d" % self.state
            return self.raw(block, 64)
        if self.run != "bridge" and self.state == 0:
            self.state = 10; return b""                 # NI: UPLOAD from appIDLE -> 0 bytes + dfuERROR (observed)
        assert self.state in ((0, 2, 9) if self.run == "bridge" else (2, 9)), "upload in state %d" % self.state
        if self.slot is None or (self.fresh and self.run != "bridge"): return b""   # the bridge shows a new image at once
        if self.slot[:4] == bytes(4) and self.run == "bridge": return b""            # switched off: no image any more
        return self.slot[block * 64:(block + 1) * 64]
    def dnload(self, block, data):
        if self.run != "bridge" and self.state == 0:
            self.state = 10; self.quirk_seen += 1; return                   # NI quirk, nothing written
        if self.run != "bridge" and block == 0 and self.quirk_twice and self.quirk_seen < 2:
            self.quirk_seen += 1; self.state = 10; return                   # quirk again on the retry
        assert self.state in ((0, 2, 5) if self.run == "bridge" else (2, 5)), "dnload in state %d" % self.state
        if block == 0: self.pending = bytearray(); self.writes += 1
        if not data:
            self.slot, self.pending, self.fresh, self.state = bytes(self.pending), None, True, 2
            self.junk = False
            if self.run == "bridge": self.starts = 0
            return
        self.pending += data; self.state = 5
    def reset(self):
        self.resets += 1
        if self.die or self.resets == self.die_on_reset: self.present = False; return
        self.boot()

    def ni_updater(self):
        """NI Device Updater 1.2.0 (simulated): bridge reports 2 < 42 -> installs firmware 42."""
        assert self.run == "bridge"
        self.slot, self.starts = NI42, 0; self.boot()


res = []


def run(name, world, args, answers, expect_rc, check=lambda w, d: True):
    d = tempfile.mkdtemp()
    it = iter(answers)
    rc = zi.main(args + ["--lang", "de", "--backup-dir", d], backend=world, ask=lambda p: next(it, "nein"))
    ok = rc == expect_rc and check(world, d)
    print("=== %-62s %s (rc %d, writes %d, slot %s)\n" % (name, "PASS" if ok else "FAIL", rc, world.writes,
                                                         world.running() if world.slot is not None else "empty"))
    res.append(ok)
    return d


def no_backup(d): return not [f for f in os.listdir(d) if f.endswith(".z2backup")]
def log_ok(d):
    p = os.path.join(d, zi.BRIDGE_LOG)
    return os.path.isfile(p) and "Z2RCBR" not in open(p, encoding="utf-8").read()


# 1. without the bridge file: factory unit refused as before, nothing written
USE_BRIDGE["on"] = False
run("no bridge file: factory 30 empty -> refused", World(), ["install"], ["I UNDERSTAND", "JA"], 1,
    lambda w, d: w.writes == 0 and w.slot is None)
USE_BRIDGE["on"] = True

# 2. check only: factory_empty recognised, no backup, nothing written
run("check: factory 30 empty -> intermediate step offered", World(), ["check"], [], 0,
    lambda w, d: w.writes == 0 and no_backup(d))

# 3. full chain on factory 30: bridge -> hand-off -> NI updater -> Beta 2
w = World()
d = run("install: factory 30 -> bridge written (quirk once), verified", w, ["install"], ["I UNDERSTAND", "JA"], 0,
        lambda w, d: w.slot == BRIDGE and w.writes == 1 and w.running() == "bridge" and w.starts == 1 and log_ok(d)
                 and "hand-off to NI Device Updater" in open(os.path.join(d, zi.BRIDGE_LOG), encoding="utf-8").read())
run("install again while the bridge runs: hand-off only, nothing written", w, ["install"], [], 0,
    lambda w, d: w.writes == 1 and w.slot == BRIDGE)
w.ni_updater()
run("after NI updater: firmware 42 -> Beta 2 installed", w, ["install"], ["I UNDERSTAND", "JA"], 0,
    lambda w, d: w.slot == BETA2 and w.writes == 2)

# 4. user declines at each prompt
for ans, what in ((["no"], "disclaimer"), (["I UNDERSTAND", "nein"], "final JA")):
    run("install: declined at %s -> nothing written" % what, World(), ["install"], ans, 1,
        lambda w, d: w.writes == 0 and w.slot is None)

# 5. factory 51 (own route since 02.12.2026: built from the unit's factory image): never without the patch file,
#    never without the tester word
fk.install(zi, present=False)
run("factory 51 without the fw51 patch file: refused even with the tester word", World(0x0033), ["install", "--updater", UPDATER],
    ["I UNDERSTAND", "TESTEN", "JA"], 1, lambda w, d: w.writes == 0 and w.slot is None)
fk.install(zi)
run("factory 51 without the tester word: cancelled", World(0x0033), ["install"],
    ["I UNDERSTAND", "JA", "JA"], 1, lambda w, d: w.writes == 0)
# a version on the blocked list is never written (the mechanism stays)
zi.FACTORY_BCD_BLOCKED, zi.FACTORY_BCD_TESTER = {0x0033: 51}, {}
run("a blocked factory version: refused even with file and word", World(0x0033), ["install", "--updater", UPDATER],
    ["I UNDERSTAND", "TESTEN", "JA"], 1,
    lambda w, d: w.writes == 0 and "BLOCKED" in open(os.path.join(d, zi.BRIDGE_LOG), encoding="utf-8").read())
zi.FACTORY_BCD_BLOCKED, zi.FACTORY_BCD_TESTER = {}, {0x0033: 51}

# 6. other factory version with an empty slot: refused, diagnosis file
run("factory 0x40 empty -> refused, nothing written", World(0x0040), ["install"], ["I UNDERSTAND", "TESTEN", "JA"], 1,
    lambda w, d: w.writes == 0 and os.path.isfile(os.path.join(d, "Z2-ReConnect-Diagnose.txt")))

# 7. quirk twice -> abort without a loop
run("quirk appears twice -> abort, nothing written", World(quirk_twice=True), ["install"], ["I UNDERSTAND", "JA"], 1,
    lambda w, d: w.writes == 0 and w.slot is None)

# 8. device gone after the restart -> fallback text, rc 1
run("device gone after restart -> fallback", World(die_after_reset=True), ["install"], ["I UNDERSTAND", "JA"], 1,
    lambda w, d: w.slot == BRIDGE and log_ok(d))

# 9. bridge with 2 of 3 starts used -> refresh offered; yes -> rewritten, counter reset
w = World(slot=BRIDGE); w.reset()                                       # second start
run("bridge 2/3: refresh offered and done", w, ["install"], ["JA"], 0,
    lambda w, d: w.writes == 1 and w.slot == BRIDGE and w.starts == 1)
w = World(slot=BRIDGE); w.reset()
run("bridge 2/3: refresh declined -> hand-off only", w, ["install"], ["nein"], 0, lambda w, d: w.writes == 0)

# 10. another bridge build running (header differs) -> never read further, advice, no write
other = bytes([BRIDGE[0] ^ 1]) + BRIDGE[1:]
class WorldOther(World):
    def slot_kind(self): return "bridge" if self.slot is not None else "factory"
w = WorldOther(slot=other)
d = run("other bridge build -> advice (power cycles), nothing written", w, ["install"], ["JA"], 1,
        lambda w, d: w.writes == 0)

# 11. manipulated bridge file -> path not offered at all
open(BRIDGE_PATH, "wb").write(BRIDGE[:-1] + bytes([BRIDGE[-1] ^ 1]))
w = World()
run("manipulated bridge file -> refused, nothing written", w, ["install"], ["I UNDERSTAND", "JA"], 1,
    lambda w, d: w.writes == 0)
open(BRIDGE_PATH, "wb").write(BRIDGE)


# 12. factory 30 that returns data in one pass only -> not "empty", error
class Flaky(World):
    def upload(self, block):
        self.calls = getattr(self, "calls", 0) + 1
        if self.calls == 1: return b"\x55" * 64 if block == 0 else b""
        return super().upload(block)
run("factory 30, inconsistent reads -> error, nothing written", Flaky(), ["install"], ["I UNDERSTAND", "JA"], 1,
    lambda w, d: w.writes == 0)

# 13. bridge running but this installer has no bridge file: recognised, hand-off, no write
USE_BRIDGE["on"] = False
w = World(slot=BRIDGE)
run("bridge running, no bridge file -> recognised, hand-off, nothing written", w, ["install"], [], 0,
    lambda w, d: w.writes == 0)
USE_BRIDGE["on"] = True

# 14. after writing the bridge the trial counter is not active -> failure path, fallback text
class WorldBadTrial(World):
    def upload(self, block):
        if self.running() == "bridge" and block == zi.TRIAL_QUERY:
            return b"Z2PB" + bytes([4, 0, 3, 0, 0, 1, 1]) + bytes(5)
        return super().upload(block)
def logtxt(d): return open(os.path.join(d, zi.BRIDGE_LOG), encoding="utf-8").read()
w = WorldBadTrial()
run("bridge written but trial counter inactive -> switched off over USB (v2)", w, ["install"], ["I UNDERSTAND", "JA"], 1,
    lambda w, d: w.kills == [0x20000] and w.slot[:4] == bytes(4) and w.slot[4:] == BRIDGE[4:] and "switch-off done" in logtxt(d))
w.reset()
res.append(w.running() == "factory" and w.bcd() == 0x001E); print("=== after power off/on the factory firmware runs:", res[-1], "\n")
run("... and the installer offers the intermediate step again (dead bridge = incomplete slot)", w, ["check"], [], 0,
    lambda w, d: w.writes == 1)
w = WorldBadTrial(protected=True)
run("trial inactive and switch-off refused by the chip -> old fallback text, nothing more written", w, ["install"], ["I UNDERSTAND", "JA"], 1,
    lambda w, d: w.kills == [] and w.slot == BRIDGE and "refused" in logtxt(d))

# 15. another program is downloading (state 5) -> refused, nothing sent (no CLRSTATUS)
w = World(busy=True)
run("another program writing (state 5) -> refused, no CLRSTATUS", w, ["install"], ["I UNDERSTAND", "JA"], 1,
    lambda w, d: w.writes == 0 and w.clr_count == 0)

# 16. incomplete slot on a factory unit (power loss) -> backup, junk confirmation, bridge written
junk = NI42[:40000]
w = World(slot=junk, junk=True)
run("incomplete slot: without junk word -> cancelled", w, ["install"], ["I UNDERSTAND", "JA", "JA"], 1,
    lambda w, d: w.writes == 0 and [f for f in os.listdir(d) if f.endswith(".z2backup")])
w = World(slot=junk, junk=True)
run("incomplete slot: with junk word -> bridge written, slot backed up", w, ["install"], ["I UNDERSTAND", "TESTEN", "JA"], 0,
    lambda w, d: w.slot == BRIDGE and len([f for f in os.listdir(d) if f.endswith(".z2backup")]) == 1)

# 17. the device changed between check and install (GUI case): expected kind differs -> nothing written
w = World()
inst = zi.Installer(w, tempfile.mkdtemp(), lambda p: "I UNDERSTAND" if "UNDERSTAND" in p else "JA")
res.append(inst.install(expect_kind="source") is False and w.writes == 0)
print("=== device changed since the check -> refused:", res[-1], "\n")

# 18. English run of the whole first step
w = World()
d = tempfile.mkdtemp(); it = iter(["I UNDERSTAND", "YES"])
rc = zi.main(["install", "--lang", "en", "--backup-dir", d], backend=w, ask=lambda p: next(it, "no"))
res.append(rc == 0 and w.slot == BRIDGE); print("=== English run: bridge written:", res[-1], "\n")

# 19. GUI answers by key only (z2_gui.make_gui_ask), never by text; unknown key -> cancel
import z2_gui
class H: pass
h = H(); h.gui_answers = {"disclaimer": True, "confirm": True, "tester": False, "junk": True, "refresh": False}
ask = z2_gui.make_gui_ask(zi, h)
zi.LANG = 0
ok = (ask("x", "disclaimer") == zi.DISCLAIMER_WORD and ask("x", "confirm") == "JA" and ask("x", "tester") == "-"
      and ask("x", "junk") == zi.t("tester_word") and ask("x", "refresh") == "-" and ask("x", None) == "-"
      and ask(zi.t("bridge_untested", 51, zi.BRIDGE_LOG, zi.t("tester_word")), "confirm") == "JA"
      and getattr(ask, "keyed", False))
h.gui_answers = {}
ok = ok and all(ask("x", k) == "-" for k in ("disclaimer", "confirm", "tester", "junk", "refresh"))
res.append(ok); print("=== GUI ask routing by key:", ok, "\n")
# and the GUI ask drives a real install: tester word only if the user agreed in the dialog
w = World(0x0033); h.gui_answers = {"disclaimer": True, "confirm": True, "tester": False}
inst = zi.Installer(w, tempfile.mkdtemp(), z2_gui.make_gui_ask(zi, h))
try: r51a = inst.install(expect_kind="factory_empty")
except zi.Z2Error: r51a = False
res.append(r51a is False and w.writes == 0)
w = World(0x0033); h.gui_answers = {"disclaimer": True, "confirm": True, "tester": True}
inst = zi.Installer(w, tempfile.mkdtemp(), z2_gui.make_gui_ask(zi, h))
try: r51 = inst.install(expect_kind="factory_empty")
except zi.Z2Error: r51 = False
res.append(r51 is True and w.slot == fk.TARGET)                # 51 with the tester OK: no updater file needed any more
w = World(0x0033, jedec=0xC22014, size=0x100000); h.gui_answers = {"disclaimer": True, "confirm": True, "tester": True}
inst = zi.Installer(w, tempfile.mkdtemp(), z2_gui.make_gui_ask(zi, h)); inst.updater_path = UPDATER
res.append(inst.install(expect_kind="factory_empty") is True and w.slot == fk.TARGET and inst.bridge_msg == "variant_done")
print("=== GUI-driven install (51, Macronix) with updater file and tester OK:", res[-1])
print("=== GUI-driven install (51): refused without / done with the tester OK:", res[-2], res[-1], "\n")

# 21. NEW WAY (01.12.2026): with the user's Device Updater file the finished firmware goes on through the bridge
w = World()
d = run("factory 30 + updater file: bridge, then Re:Connect (Macronix entry) through the bridge", w,
        ["install", "--updater", UPDATER], ["I UNDERSTAND", "JA"], 0,
        lambda w, d: w.slot == VARIANT and w.writes == 2 and w.running() == "ni" and "hand-off" not in logtxt(d))
run("... afterwards: recognised as installed, nothing to do", w, ["install"], [], 0, lambda w, d: w.writes == 2)
run("a file that is not the updater: treated as missing -> hand-off on the Atmel chip", World(),
    ["install", "--updater", NOT_UPDATER], ["I UNDERSTAND", "JA"], 0, lambda w, d: w.slot == BRIDGE and w.writes == 1)
w = World(slot=BRIDGE)
run("bridge already running + updater file, not confirmed: nothing written", w, ["install", "--updater", UPDATER], [], 1,
    lambda w, d: w.slot == BRIDGE and w.writes == 0)
run("bridge already running + updater file, confirmed: firmware written through the bridge", w,
    ["install", "--updater", UPDATER], ["I UNDERSTAND", "JA"], 0, lambda w, d: w.slot == VARIANT and w.writes == 1)
w = World(slot=BRIDGE, jedec=0xC22014, size=0x100000)
d = run("bridge running on a Macronix unit that has no factory firmware 51: nothing written, bridge switched off", w,
        ["install", "--updater", UPDATER], ["I UNDERSTAND", "JA"], 1,
        lambda w, d: w.writes == 0 and w.kills == [0x20000] and "nothing written" in logtxt(d))
w = World(die_on_reset=2)
run("unit does not come back after the firmware was written -> reported, rc 1", w, ["install", "--updater", UPDATER],
    ["I UNDERSTAND", "JA"], 1, lambda w, d: w.slot == VARIANT and "did not come back" in logtxt(d))

# 22. factory 51 (Macronix) as a TESTER version: only with the updater file and the tester word
zi.FACTORY_BCD_BLOCKED, zi.FACTORY_BCD_TESTER = {}, {0x0033: 51}
M = dict(factory_bcd=0x0033, jedec=0xC22014, size=0x100000)
fk.install(zi, present=False)
run("factory 51 without the fw51 patch file: refused at the check, nothing written", World(**M), ["install", "--updater", UPDATER],
    ["I UNDERSTAND", "TESTEN", "JA"], 1, lambda w, d: w.writes == 0)
fk.install(zi)
run("factory 51 without the tester word: cancelled", World(**M), ["install"],
    ["I UNDERSTAND", "JA", "JA"], 1, lambda w, d: w.writes == 0)
w = World(**M)
d = run("factory 51 + tester word, NO updater file: bridge v2, factory image read, port written at the unit's slot", w,
        ["install"], ["I UNDERSTAND", "TESTEN", "JA"], 0,
        lambda w, d: w.slot == fk.TARGET and w.writes == 2 and w.running() == "ni"
                 and bytes(w.flash()[fk.SLOT_ADDR:fk.SLOT_ADDR + len(fk.TARGET)]) == fk.TARGET
                 and bytes(w.flash()[fk.FACTORY_ADDR:fk.FACTORY_ADDR + len(fk.FACTORY)]) == fk.FACTORY
                 and "= factory firmware 51" in logtxt(d) and "port to factory firmware 51" in logtxt(d))
w = World(**M)
run("factory 51 + updater file present as well: still the 51 port, never the 42 variant", w,
    ["install", "--updater", UPDATER], ["I UNDERSTAND", "TESTEN", "JA"], 0, lambda w, d: w.slot == fk.TARGET)
run("the 51 port is recognised as installed afterwards", w, ["check"], [], 0, lambda w, d: w.writes == 2)
w = World(factory_img=fk.FACTORY[:-4] + bytes(4), **dict(M, factory_bcd=0x0033))
d = run("factory 51 whose image is NOT the known one: nothing but the bridge written, bridge switched off", w,
        ["install", "--updater", UPDATER], ["I UNDERSTAND", "TESTEN", "JA"], 1,
        lambda w, d: w.writes == 1 and w.kills == [0x20000] and w.slot[:4] == bytes(4) and "nothing written" in logtxt(d))
w = World(netmode=1, **M)
d = run("factory 51 with NI's network mode switched on: only the bridge written, then switched off", w,
        ["install"], ["I UNDERSTAND", "TESTEN", "JA"], 1,
        lambda w, d: w.writes == 1 and w.kills == [fk.SLOT_ADDR] and "network mode ON" in logtxt(d))
w = World(netmode=0, **M)
run("factory 51 with settings records, network mode off: port written", w, ["install"], ["I UNDERSTAND", "TESTEN", "JA"], 0,
    lambda w, d: w.slot == fk.TARGET and "network mode bit set in 0" in logtxt(d))
w = World(netmode=1)
run("factory 30 + updater file with the network mode on: only the bridge written, then switched off", w,
    ["install", "--updater", UPDATER], ["I UNDERSTAND", "JA"], 1,
    lambda w, d: w.writes == 1 and w.kills == [0x20000] and "network mode ON" in logtxt(d))
w = World(slot=BRIDGE, **M)
run("bridge already running on a factory-51 unit: asks, then writes the port", w, ["install"], ["I UNDERSTAND", "JA"], 0,
    lambda w, d: w.slot == fk.TARGET and w.writes == 1)
w = World(slot=BRIDGE, **M)
run("bridge already running on a factory-51 unit, declined: nothing written", w, ["install"], [], 1, lambda w, d: w.writes == 0)
w = World(die_on_reset=2, **M)
run("factory 51: unit does not come back after the port was written -> reported", w, ["install"],
    ["I UNDERSTAND", "TESTEN", "JA"], 1, lambda w, d: w.slot == fk.TARGET and "did not come back" in logtxt(d))
w = WorldBadTrial(**M)
run("factory 51: bridge cannot work (trial inactive) -> switched off over USB on the 1 MiB chip", w,
    ["install"], ["I UNDERSTAND", "TESTEN", "JA"], 1, lambda w, d: w.kills == [fk.SLOT_ADDR] and w.writes == 1)

# 23. bridge v1 (bcdDevice 0x0001) still on a unit: recognised as another bridge build, never written
class WorldV1(WorldOther):
    def bcd(self): return 0x0001 if self.run == "bridge" else World.bcd(self)
    def raw(self, block, n): return self.slot[:64]              # v1 answers raw blocks with image bytes
run("bridge v1 running -> advice, nothing written, not read completely", WorldV1(slot=other), ["install", "--updater", UPDATER],
    ["JA"], 1, lambda w, d: w.writes == 0)

# 20. English texts exist for every new key
missing = [k for k, v in zi.T.items() if not (isinstance(v, tuple) and len(v) == 2)]
res.append(not missing); print("=== all texts DE+EN:", not missing, missing)

print("\nALL PASS (%d)" % len(res) if all(res) else "FAILURES: %s" % res)
sys.exit(0 if all(res) else 1)

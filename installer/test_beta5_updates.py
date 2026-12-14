"""Beta 5: update paths from Beta 2, 3 and 4 against a simulated Z2 (normal DFU path, no hardware). Own code.

  python test_beta5_updates.py <b2_42> <b2_variant> <b2_fw51> <b3_42> <b3_variant> <b3_fw51> <b4_42> <b4_variant> <b4_fw51>
                               <b5_42> <b5_variant> <b5_fw51>

All images are Z2-Re:Connect builds (NI-based, local only, never published). Checks:
  * every Beta 2, 3 and 4 family updates to the Beta 5 image of the SAME family (42 -> 42, variant -> variant, 51 -> 51)
  * Beta 5 images are recognised as installed
  * a firmware-51 Beta 2/3 unit is never offered a 42-based image, and without the *.z2p51 update file nothing is written
"""
import hashlib, os, sys, tempfile
import z2_installer as zi

B2_42, B2_VAR, B2_51, B3_42, B3_VAR, B3_51, B4_42, B4_VAR, B4_51, B5_42, B5_VAR, B5_51 = (open(p, "rb").read() for p in sys.argv[1:13])
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha(B5_42) == zi.find_patches()[0][0]["target_sha256"]
assert sha(B5_VAR) == zi.VARIANT_SHA256 and sha(B5_51) == zi.FW51_TARGET_SHA256
assert all(sha(x) in zi.OLD_VARIANTS for x in (B2_VAR, B3_VAR, B4_VAR)) and all(sha(x) in zi.FW51_OLD_TARGETS for x in (B2_51, B3_51, B4_51))


class Fake:
    """DFU of a running Z2-Re:Connect (bcdDevice 42), like test_installer.Fake."""
    def __init__(self, flash):
        self.flash, self.state, self.pending, self.fresh, self.present, self.writes = flash, 10, None, False, True, 0
    def count(self): return 1
    def open(self): return {"vid": 0x17CC, "pid": 0x1130, "bcd": 0x002A}
    def close(self): pass
    def get_state(self): return self.state
    def get_status(self): return bytes([0, 1, 0, 0, self.state, 0])
    def clr_status(self): self.state = 2
    def upload(self, block):
        if self.fresh: return b""
        return self.flash[block * 64:(block + 1) * 64]
    def dnload(self, block, data):
        if block == 0: self.pending = bytearray(); self.writes += 1
        if not data:
            self.flash, self.pending, self.fresh, self.state = bytes(self.pending), None, True, 2; return
        self.pending += data; self.state = 5
    def reset(self): self.fresh, self.state = False, 10


class Inst(zi.Installer):
    def __init__(self, b, d, ask): super().__init__(b, d, ask, sleep=lambda s: None)
zi.Installer = Inst
zi.time.sleep = lambda s: None
res = []


def run(name, flash, args, answers, rc_want, flash_want, writes_want):
    d = tempfile.mkdtemp(); it = iter(answers); f = Fake(flash)
    rc = zi.main(args + ["--lang", "en", "--backup-dir", d], backend=f, ask=lambda p: next(it))
    ok = rc == rc_want and f.flash == flash_want and f.writes == writes_want
    print("=== %-70s %s (rc %d, writes %d)\n" % (name, "PASS" if ok else "FAIL", rc, f.writes))
    res.append(ok)


YES = ["I UNDERSTAND", "YES"]
for old, b42, bvar, b51 in (("Beta 2", B2_42, B2_VAR, B2_51), ("Beta 3", B3_42, B3_VAR, B3_51), ("Beta 4", B4_42, B4_VAR, B4_51)):
    run("%s (42) -> Beta 5 (42)" % old, b42, ["install"], YES, 0, B5_42, 1)
    run("%s variant (Macronix entry) -> Beta 5 variant" % old, bvar, ["install"], YES, 0, B5_VAR, 1)
    run("%s for factory 51 -> Beta 5 for factory 51 (never the 42 image)" % old, b51, ["install"], YES, 0, B5_51, 1)
for nm, img in (("42", B5_42), ("variant", B5_VAR), ("51", B5_51)):
    run("Beta 5 (%s) already installed -> nothing to do" % nm, img, ["install"], YES, 0, img, 0)
run("Beta 4 for 51, user says no -> nothing written", B4_51, ["install"], ["I UNDERSTAND", "NO"], 1, B4_51, 0)

# without the 51 update files: a 51 Beta 2/3/4 is not updatable, nothing written, never a 42 image
saved = zi.find_fw51_updates
zi.find_fw51_updates = lambda: []
for old, b51 in (("Beta 2", B2_51), ("Beta 3", B3_51), ("Beta 4", B4_51)):
    run("%s for 51 WITHOUT the update file -> refused, nothing written" % old, b51, ["install"], YES, 1, b51, 0)
zi.find_fw51_updates = saved

# family rules directly on build()
inst = zi.Installer.__new__(zi.Installer); inst.patches = zi.find_patches(); inst.target_sha = sha(B5_42)
ok = all(sha(inst.build(src) or b"") == sha(want) for src, want in
         ((B2_51, B5_51), (B3_51, B5_51), (B4_51, B5_51), (B2_VAR, B5_VAR), (B3_VAR, B5_VAR), (B4_VAR, B5_VAR),
          (B2_42, B5_42), (B3_42, B5_42), (B4_42, B5_42)))
ok = ok and all(inst.classify(x) == "older" for x in (B2_51, B3_51, B4_51))      and all(inst.classify(x) == "target" for x in (B5_42, B5_VAR, B5_51))
print("=== build()/classify() family rules:", ok); res.append(ok)
ok = all(h["source_sha256"] in zi.FW51_OLD_TARGETS for h, _ in zi.find_fw51_updates()) and      all(h["source_sha256"] not in zi.FW51_OLD_TARGETS for h, _ in zi.find_patches())
print("=== 51 and 42 patch sets are disjoint:", ok); res.append(ok)

print("\nALL PASS (%d)" % len(res) if all(res) else "FAILURES: %s" % res)
sys.exit(0 if all(res) else 1)

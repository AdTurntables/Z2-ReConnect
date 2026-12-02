"""Drives the installer WINDOW (z2_gui.App) through the intermediate step against the simulated Z2 of
test_bridge_path.py. No hardware; dialogs and the file picker are answered by the script. Own code.

  python test_gui_bridge.py <bridge.bin> <NI Device Updater zip/exe>

Firmware 42 is taken from the updater file in memory only (nothing of NI is stored in the project).
"""
import hashlib, os, random, struct, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import z2_installer as zi, z2_gui, z2_macronix as zm, z2_updater_fw as zu
import test_fw51_fake as fk
fk.install(zi)                                    # factory firmware 51: made-up image, real patch mechanism

BRIDGE = open(sys.argv[1], "rb").read()
assert hashlib.sha256(BRIDGE).hexdigest() == zi.BRIDGE_SHA256
NI42, _why = zu.from_path(sys.argv[2])
assert NI42 is not None, _why
BETA2 = [zi.apply_patch(h, b, NI42) for h, b in zi.find_patches() if h["source_sha256"] == zi.NI42_SHA256][0]
VARIANT = zm.macronix_variant(BETA2)[0]
TMP = tempfile.mkdtemp()
BRIDGE_PATH = os.path.join(TMP, zi.BRIDGE_FILE); open(BRIDGE_PATH, "wb").write(BRIDGE)
UPDATER = os.path.join(TMP, "DeviceUpdater.exe"); open(UPDATER, "wb").write(b"MZ" + bytes(5000) + NI42 + bytes(3000))
WRONG = os.path.join(TMP, "wrong.zip"); open(WRONG, "wb").write(b"PK\x05\x06" + bytes(18))

# the simulated device: class World from test_bridge_path.py (only the class is taken from that script)
src = open(os.path.join(HERE, "test_bridge_path.py"), encoding="utf-8").read()
ns = {"zi": zi, "BRIDGE": BRIDGE, "NI42": NI42, "random": random, "struct": struct, "fk": fk}
exec(src[src.index("class World:"):src.index("res = []\n")], ns)
World = ns["World"]


class BadTrial(World):
    def upload(self, block):
        if self.running() == "bridge" and block == zi.TRIAL_QUERY:
            return b"Z2PB" + bytes([4, 0, 3, 0, 0, 1, 1]) + bytes(5)
        return super().upload(block)


_find = zi.find_file
zi.find_file = lambda name: BRIDGE_PATH if name == zi.BRIDGE_FILE else _find(name)
zi.time.sleep = lambda s: None
_Inst = zi.Installer


class Inst(_Inst):
    def __init__(self, b, d, ask): super().__init__(b, d, ask, sleep=lambda s: None)
zi.Installer = Inst
PLACES = {"list": []}
zi.default_updater_places = lambda: list(PLACES["list"])

fails = 0
errors = []


def scenario(name, world, lang, places, answers, pick, expect):
    """answers: list of True/False for the yes/no dialogs in order (missing -> False). expect(app, world, dialogs) -> bool"""
    global fails
    zi.LANG = lang
    PLACES["list"] = places
    zi.make_backend = lambda: world
    z2_gui.filedialog.askopenfilename = lambda **kw: pick
    out = sys.stdout
    app = z2_gui.App(zi, tempfile.mkdtemp(), intro=False)
    sys.stdout = out
    app.root.withdraw()
    del errors[:]
    app.root.report_callback_exception = lambda *a: errors.append(repr(a[1]))
    dialogs, it = [], iter(answers)
    def dialog(text, question=True):
        dialogs.append((text, question))
        return next(it, False) if question else True
    app.dialog = dialog

    def pump(limit=120.0):
        t0 = time.time()
        while time.time() - t0 < limit:
            app.root.update()
            if not app.busy and app.q.empty(): app.root.update(); return True
            time.sleep(0.01)
        return False
    ok, why = True, ""
    try:
        app.accepted = True
        app.show(3)
        if not app.busy: app.run_check()
        if not pump(): ok, why = False, "check did not finish"
        if ok and getattr(app, "updater_path", None) and app.kind == "unknown":     # second check after the file was picked
            t0 = time.time()
            while app.kind in (None, "unknown") and time.time() - t0 < 60: app.root.update(); time.sleep(0.01)
            pump()
        kind = app.kind
        if ok and kind in ("factory_empty", "factory_junk", "bridge", "source", "older"):
            app.show(4)
            if not app.busy: app.run_install()
            if not pump(600): ok, why = False, "install did not finish"
        status = app.status.cget("text") if getattr(app, "status", None) is not None and app.page != 5 else ""
        if ok and errors: ok, why = False, "exception in the window: %s" % errors
        if ok and not expect(app, world, [d[0] for d in dialogs]): ok, why = False, "unexpected result"
    except Exception as e:
        ok, why = False, "exception %r" % e
        kind, status = None, ""
    try: app.root.after_cancel(app._after); app.root.destroy()
    except Exception: pass
    sys.stdout = out
    print("%-78s %s" % (name, "ok" if ok else "FAIL  " + why))
    if not ok:
        fails += 1
        print("     kind %s, page %s, writes %d, status %r" % (kind, getattr(app, "page", None), world.writes, status[:110]))
        for d in dialogs: print("     dialog:", d[0][:110].replace("\n", " "))


def has(dialogs, key, *a): return any(zi.t(key, *a).strip()[:60] in d for d in dialogs)

M = dict(factory_bcd=0x0033, jedec=0xC22014, size=0x100000)
for lang in (0, 1):
    L = "DE" if lang == 0 else "EN"
    scenario("%s factory 30, updater file found automatically -> finished page" % L, World(), lang, [UPDATER], [True], "",
             lambda a, w, d: w.slot == VARIANT and a.page == 5 and not has(d, "updater_pick_ask"))
    scenario("%s factory 30, file not found, picked in the dialog -> finished page" % L, World(), lang, [], [True, True], UPDATER,
             lambda a, w, d: w.slot == VARIANT and a.page == 5 and has(d, "updater_pick_ask"))
    scenario("%s factory 30, wrong file picked -> message, nothing written" % L, World(), lang, [], [True, True], WRONG,
             lambda a, w, d: w.writes == 0 and has(d, "updater_pick_bad"))
    scenario("%s factory 30, no file, pick declined -> bridge + hand-off to NI's updater" % L, World(), lang, [], [True, False], "",
             lambda a, w, d: w.slot == BRIDGE and w.writes == 1 and has(d, "bridge_handoff"))
    scenario("%s factory 30, file dialog cancelled -> bridge + hand-off" % L, World(), lang, [], [True, True], "",
             lambda a, w, d: w.slot == BRIDGE and has(d, "bridge_handoff"))
    scenario("%s factory 30, warning declined -> nothing written" % L, World(), lang, [UPDATER], [False], "",
             lambda a, w, d: w.writes == 0)
    scenario("%s factory 51 (Macronix), no updater file: tester warning accepted -> port written, finished page" % L, World(**M), lang, [],
             [True, True], "", lambda a, w, d: w.slot == fk.TARGET and a.page == 5 and not has(d, "updater_pick_ask"))
    scenario("%s factory 51 + updater file lying around: still the port, never the 42 variant" % L, World(**M), lang, [UPDATER],
             [True, True], "", lambda a, w, d: w.slot == fk.TARGET and a.page == 5)
    scenario("%s factory 51: tester warning declined -> nothing written" % L, World(**M), lang, [], [True, False], "",
             lambda a, w, d: w.writes == 0)
    fk.install(zi, present=False)
    scenario("%s factory 51 without the fw51 patch file -> not offered, nothing written" % L, World(**M), lang, [UPDATER], [True, True, True], "",
             lambda a, w, d: w.writes == 0 and a.kind == "unknown")
    fk.install(zi)
    scenario("%s factory 51 whose factory image is unknown -> only the bridge, switched off, message" % L,
             World(factory_img=fk.FACTORY[:-4] + bytes(4), **M), lang, [], [True, True], "",
             lambda a, w, d: w.writes == 1 and w.kills == [0x20000] and has(d, "bridge_no_fw_off"))
    scenario("%s bridge running on a factory-51 unit: asks, then writes the port -> finished page" % L, World(slot=BRIDGE, **M), lang, [],
             [True], "", lambda a, w, d: w.slot == fk.TARGET and a.page == 5 and not has(d, "updater_pick_ask"))
    scenario("%s bridge running on a factory-51 unit: declined -> nothing written" % L, World(slot=BRIDGE, **M), lang, [], [False], "",
             lambda a, w, d: w.writes == 0)
    scenario("%s bridge running + file: asks, then writes the firmware -> finished page" % L, World(slot=BRIDGE), lang, [UPDATER], [True], "",
             lambda a, w, d: w.slot == VARIANT and a.page == 5)
    scenario("%s bridge running + file: declined -> nothing written" % L, World(slot=BRIDGE), lang, [UPDATER], [False], "",
             lambda a, w, d: w.writes == 0)
    scenario("%s bridge on a Macronix unit without factory firmware 51 -> nothing written, switched off, no hand-off" % L,
             World(slot=BRIDGE, jedec=0xC22014, size=0x100000), lang, [UPDATER], [True], "",
             lambda a, w, d: w.writes == 0 and w.kills == [0x20000] and has(d, "bridge_no_fw_off") and not has(d, "bridge_handoff"))
    scenario("%s bridge does not work after writing -> switched off over USB, message" % L, BadTrial(), lang, [UPDATER], [True], "",
             lambda a, w, d: w.kills == [0x20000] and has(d, "bridge_off_ok"))
    scenario("%s unit gone after the firmware was written -> message" % L, World(die_on_reset=2), lang, [UPDATER], [True], "",
             lambda a, w, d: w.slot == VARIANT and has(d, "variant_noreturn"))
    scenario("%s new firmware already installed -> nothing to do" % L, World(slot=VARIANT), lang, [], [], "",
             lambda a, w, d: w.writes == 0 and a.kind == "target")
print("gui tests: %d failed" % fails)
sys.exit(1 if fails else 0)

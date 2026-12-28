"""Package 94, WALK B with the REAL mouse, 1366x768: the fullest heroes (p94_heroes.py) play one fight on the new main screen: start, stance
/ enemy, a boost, a technique, two attacks, a technique from the arrow, a reaction, a parry into the weapon, a status of 2 stacks, a
save by its card, zero initiative, the animal and its attack, the end; two techniques hidden, one brought back. Every step says how
many presses it took. Run (nobody touches the mouse): python Wp_claude/tests/live/p94_walk.py [--quiet] [hero ...]. ASCII only.
P94_DIR = a folder for the pictures."""
import os
import sys
import tempfile
import traceback

QUIET = "--quiet" in sys.argv
os.environ["QT_QPA_PLATFORM"] = "offscreen" if QUIET else "windows"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE] + [os.path.join(HERE, "..", p) for p in ("ui", "core", "model")] + [os.path.join(HERE, "..", "..", "..")]
from PySide6.QtCore import QPoint, Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication, QMenu  # noqa: E402

import p94_heroes  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

APP = QApplication.instance() or QApplication([])
if not QUIET:
    import ctypes
    import time
    U = ctypes.windll.user32
DIR = os.environ.get("P94_DIR", "")
FOUND, TABLE = [], []
PRESSES = {Qt.LeftButton: (2, 4), Qt.RightButton: (8, 16)}


def wait(seconds):
    if QUIET:
        for _i in range(6):
            APP.processEvents()
        return
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        APP.processEvents()
        time.sleep(0.005)


class Walk:
    def __init__(self, hid):
        folder = tempfile.mkdtemp(prefix="wp_p94_")
        self.hid = hid
        self.s = s = Session(os.path.join(folder, "characters"), os.path.join(folder, "settings"))
        for key, value in (("language", "ru"), ("screen", "new"), ("hints_off", True), ("ui_scale", 1.0)):
            s.settings("settings_set", key=key, value=value)
        s.new_player("hero")
        s.character = p94_heroes.build(hid)
        self.w = w = MainWindow(s, quiet=QUIET, system_dark=True)
        w.character_changed()
        w.resize(1366, 698 + w.menuBar().height())
        w.move(0, 0)
        w.show()
        if not QUIET:
            U.SetWindowPos(ctypes.c_void_p(int(w.winId())), ctypes.c_void_p(-1), 0, 0, 0, 0, 0x43)
            w.activateWindow()
        wait(0.6)
        self.n = 0

    @property
    def a(self):
        return self.w.blocks["combat"].attacks_block

    @property
    def main(self):
        return self.w.blocks["combat"].main_buttons

    def press(self, widget, button=Qt.LeftButton, at=None):
        self.n += 1
        at = at or QPoint(widget.width() // 2, widget.height() // 2)
        if QUIET:
            if not widget.isVisibleTo(widget.window()) or not widget.isEnabled():
                raise AssertionError("cannot be pressed: %s" % ascii(widget.text() if hasattr(widget, "text") else widget))
            QTest.mouseClick(widget, button, Qt.NoModifier, at)
            wait(0)
            return
        there = widget.mapToGlobal(at)
        over = APP.widgetAt(there)
        if over is not widget and not (over is not None and widget.isAncestorOf(over)):
            FOUND.append((self.hid, "covered", ascii(getattr(widget, "text", str)())[:50], type(over).__name__))
        r = widget.devicePixelRatioF()
        U.SetCursorPos(int(there.x() * r), int(there.y() * r))
        wait(0.06)
        for flag in PRESSES[button]:
            U.mouse_event(flag, 0, 0, 0, 0)
            wait(0.03)
        wait(0.15)

    def card(self):
        c = getattr(self.w, "card", None)
        if c is None or not (QUIET or c.isVisible()):
            raise AssertionError("no card")
        return c

    def in_card(self, start):
        c = self.card()
        key = next(k for k in c.buttons if k.startswith(start) and c.buttons[k].isEnabled())
        self.press(c.buttons[key])

    def away(self):
        """The card goes by Esc: no press of the mouse."""
        c = getattr(self.w, "card", None)
        if c is not None:
            QTest.keyClick(c, Qt.Key_Escape) if QUIET else c.close()
            wait(0.05)

    def step(self, name, do, check=None):
        was, steps, before = self.n, len(self.s._undo), self.s.character
        try:
            said = do()
        except Exception:                          # noqa: BLE001 - told, the walk goes on
            FOUND.append((self.hid, name, traceback.format_exc(limit=-2)[-400:]))
            self.away()
            return
        if said == "-":
            return
        if check is not None and not check():
            FOUND.append((self.hid, name, "nothing came of it"))
        TABLE.append((self.hid, name, self.n - was, len(self.s._undo) - steps, before != self.s.character))
        if DIR and not QUIET:
            APP.primaryScreen().grabWindow(0, 0, 0, 1366, 768).save(os.path.join(DIR, "%s_%02d.png" % (self.hid, len(TABLE))))
        self.away()

    # ------------------------------------------------------------ the steps
    def rid(self):
        return next(r["id"] for r in self.a.rows if r["kind"] == "attack" and r["available"])

    def strike(self):
        self.press(self.a.widgets[("attack", self.rid())]["button"])

    def choose(self, key):
        at = next((b for k, b in self.a.mechs.items() if k == key), None)
        if at is None:
            return "-"
        n = len(self.s._undo)
        self.press(at)
        if len(self.s._undo) != n:                 # one thing to choose from: the press was the choice
            return
        c = self.card()
        k = [x for x in c.buttons if c.buttons[x].isEnabled()]
        self.press(c.buttons[k[1] if len(k) > 1 else k[0]])

    def way(self):
        self.press(self.a.techniques["way:aimed"])
        self.strike()

    def own(self):
        d = next((x["drop"] for k, x in self.a.widgets.items() if "drop" in x), None)
        if d is None:
            return "-"
        self.press(d)
        if not any(k.startswith("throw:") and b.isEnabled() for k, b in self.card().buttons.items()):
            return "-"
        self.in_card("throw:")

    def boost(self):
        b = next((b for k, b in self.a.mechs.items() if b.isEnabled() and k not in ("stance", "foe", "land")), None)
        if b is None:
            return "-"
        self.press(b)

    def reaction(self):
        sq = self.w.blocks["combat"].reaction_squares
        if not sq:
            return "-"
        self.press(sq[0])
        acts = self.w.blocks["combat"].reaction_acts          # a menu: spend it, or a free attack
        self.n += 1
        if QUIET:
            acts["spend"].trigger()
            return
        menu = next(m for m in APP.topLevelWidgets() if isinstance(m, QMenu) and m.isVisible())
        self.n -= 1
        self.press(menu, at=menu.actionGeometry(acts["spend"]).center())

    def parry(self):
        self.press(self.w.blocks["resources"].take)
        win = next(x for x in APP.topLevelWidgets() if type(x).__name__ == "DamageWindow" and x.win is self.w and (QUIET or x.isVisible()))
        thing = next((p for k, p in win.places.items() if k not in ("", "balance")), None)
        if thing is None:                          # nothing in the hands and no armor
            win.close()
            return "-"
        self.press(thing)
        win.typed.setFocus() if hasattr(win, "typed") else None
        (win.typed if hasattr(win, "typed") else win.amount).setText("40")
        win.apply()
        win.close()
        wait(0.05)

    def stacks(self):
        b = self.w.blocks["statuses"]
        it = next((i for i in b.items if i.key in b.cells and i.what == "status" and not i.data.attacks), None)
        if it is None:
            return "-"
        self.press(b.cells[it.key])
        self.press(self.card().buttons["stack:2"])

    def save(self):
        self.press(self.w.blocks["parameters"].ns["ref"])

    def save_card(self):
        self.press(self.w.blocks["parameters"].ns["fort"], Qt.RightButton)
        self.in_card("when:" if any(k.startswith("when:") for k in self.card().buttons) else "throw")

    def animal(self):
        cells = [p for c, p in self.w.creatures.strip.portraits.items() if c and p.isVisible()]
        if not cells:
            return "-"
        self.press(cells[0])
        page = self.w.creatures.page.card
        key = next(k for k in page.buttons if k.startswith(("attack", "hit", "strike")) and page.buttons[k].isEnabled())
        self.press(page.buttons[key])

    def back(self):
        if not self.w.creatures.now:
            return "-"
        self.press(self.w.creatures.strip.portraits[""])

    def hide(self, key):
        self.press(self.a.techniques[key], Qt.RightButton)
        self.press(self.card().buttons["hide"])

    def bring(self):
        cell = self.a.techniques.get("hidden") or getattr(self.a, "hidden_button", None)
        self.press(cell)
        self.press(next(b for k, b in self.a.techniques.items() if k == "back:way:aimed"))

    def run(self):
        s = self.s
        fight = lambda: s.view("combat")["in_combat"]
        self.step("start of the fight", lambda: self.press(self.main["combat"]), fight)
        self.step("stance", lambda: self.choose("stance"))
        self.step("enemy", lambda: self.choose("foe"))
        self.step("terrain", lambda: self.choose("land"))
        self.step("boost", self.boost)
        self.step("attack", self.strike)
        self.step("aimed attack", self.way)
        self.step("technique of the weapon", self.own)
        self.step("reaction", self.reaction)
        self.step("a parry into the weapon", self.parry)
        self.step("2 stacks", self.stacks)
        self.step("save", self.save)
        self.step("save by its card", self.save_card)
        self.step("zero initiative", lambda: self.press(self.main["zero"]))
        self.step("the animal and its attack", self.animal)
        self.step("back to the hero", self.back, lambda: not self.w.creatures.now)
        self.step("hide a technique", lambda: self.hide("way:aimed"), lambda: "way:aimed" not in self.a.techniques)
        self.step("hide the second", lambda: self.hide("way:aggressive"), lambda: "way:aggressive" not in self.a.techniques)
        self.step("bring one back", self.bring, lambda: not self.a.hidden("way:aimed"))
        self.step("end of the fight", lambda: self.press(self.main["end"]), lambda: not fight())
        self.w.close()
        wait(0.1)


def main():
    names = [a for a in sys.argv[1:] if not a.startswith("--")] or list(p94_heroes.HEROES) + ["rn_warrior"]
    for hid in names:
        Walk(hid).run()
    print("hero | step | presses | undo steps | changed")
    for row in TABLE:
        print(" | ".join(str(x) for x in row))
    print("findings", len(FOUND))
    for f in FOUND:
        print("  ", f)
    sys.stdout.flush()
    os._exit(1 if FOUND else 0)


if __name__ == "__main__":
    main()

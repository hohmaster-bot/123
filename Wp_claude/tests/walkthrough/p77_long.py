"""Package 77 B: a long session: hundreds of mixed actions in a row on the heavy character (random clicks on everything that can be
pressed in the main window and in the windows it opens, the keys of the fight, tabs, rows), then undo to the start, redo, save, load. No
crash, no slowdown. The random numbers are fixed by the seed, a failure can be repeated.
Run: python Wp_claude/tests/walkthrough/p77_long.py [actions] [seed]"""
import os
import random
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from p77_kit import Player, QAPP, pump, ui_scan  # noqa: E402
from PySide6.QtCore import QPoint, Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QAbstractButton, QDialog, QFileDialog, QLabel, QMenu, QTableWidget  # noqa: E402
import shiboken6  # noqa: E402

ACTIONS = 600
PART = 100                             # the speed is compared by the hundred
NEVER = ("exit",)


class Hands(object):
    def __init__(self, p, seed):
        self.p, self.rnd, self.did, self.times, self.last = p, random.Random(seed), {}, [], []

    def answers(self):
        r = self.rnd
        self.p.answer(yes=r.random() < 0.7, text="\u041f\u0440\u043e\u0431\u0430 %d" % r.randrange(99), number=r.randrange(1, 6), path="", on_self=True)

    def pool(self):
        """What the player could press now: the buttons, the tables, the numbers of every open window."""
        roots = [self.p.win] + [x for x in QAPP.topLevelWidgets() if shiboken6.isValid(x) and isinstance(x, QDialog)
                                and not isinstance(x, QFileDialog) and getattr(x, "_p77", False)]
        out = []
        for root in roots:
            for w in ui_scan.controls(root):
                if w.isEnabled() and w.isVisibleTo(root) and isinstance(w, (QAbstractButton, QTableWidget, QLabel)):
                    out.append(w)
        return out

    def adopt(self):
        """A new window belongs to the player; more than three of them: the old ones are closed."""
        new = [x for x in QAPP.topLevelWidgets() if shiboken6.isValid(x) and isinstance(x, QDialog) and not getattr(x, "_p77", False)]
        for x in new:
            x._p77 = True
        mine = [x for x in QAPP.topLevelWidgets() if shiboken6.isValid(x) and getattr(x, "_p77", False)]
        for x in mine[:-3]:
            x.close()
            x._p77 = False

    def act(self):
        r, win = self.rnd, self.p.win
        self.answers()
        kind = r.random()
        if kind < 0.1:
            tabs = win.blocks["tabs"]
            tab = r.choice(list(tabs.tabs))
            tabs.select(tab)
            name = "tab " + tab
        elif kind < 0.15:
            QTest.keyClick(win, r.choice((Qt.Key_1, Qt.Key_2, Qt.Key_3)), r.choice((Qt.NoModifier, Qt.ControlModifier)))
            name = "key"
        elif kind < 0.2:
            keys = [k for k, a in win.actions.items() if a.isEnabled() and k not in NEVER and not k.startswith(("rule.", "new_", "open", "lite"))]
            name = r.choice(keys)
            win.actions[name].trigger()
        elif kind < 0.27:
            name = r.choice(("undo", "redo"))
            getattr(self.p.session, name)() if getattr(self.p.session, "can_" + name)() else None
        else:
            pool = self.pool()
            w = r.choice(pool)
            name = type(w).__name__ + " " + (w.text()[:20] if hasattr(w, "text") else "")
            if isinstance(w, QTableWidget):
                if w.rowCount():
                    w.setCurrentCell(r.randrange(w.rowCount()), 0)
            else:
                QTest.mouseClick(w, Qt.LeftButton, Qt.NoModifier, w.rect().center() if w.width() < 60 else QPoint(12, w.height() // 2))
        for m in [x for x in QAPP.topLevelWidgets() if shiboken6.isValid(x) and isinstance(x, QMenu) and x.isVisible()]:
            acts = [a for a in m.actions() if a.isEnabled() and not a.isSeparator() and a.menu() is None]
            if acts and r.random() < 0.8 and m not in win.menus.values():
                r.choice(acts).trigger()
            m.close()
        return name

    def run(self, n):
        from wp.ui import rule_links_ui as rlu
        rlu.open_url = lambda url: None
        errors = []

        def hook(t, v, tb):
            import traceback
            errors.append((self.last[-4:], "".join(traceback.format_exception(t, v, tb))[-900:]))
        sys.excepthook = hook
        for i in range(n):
            t = time.perf_counter()
            try:
                self.last.append(self.act())
                pump(1)
                self.adopt()
            except Exception as e:  # noqa: BLE001
                hook(type(e), e, e.__traceback__)
            self.times.append(time.perf_counter() - t)
            if self.p.session.character is None:
                errors.append((self.last[-4:], "no character any more"))
                break
        return errors


def main():
    n, seed = int(sys.argv[1]) if len(sys.argv) > 1 else ACTIONS, int(sys.argv[2]) if len(sys.argv) > 2 else 77
    sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
    import demo_characters as demo
    p = Player("long", tempfile.mkdtemp(prefix="wp_p77_long_"))
    p.step = "long"
    p.session.settings("settings_set", key="undo_depth", value=1000)       # as shipped: 50 steps back
    p.session.new("heavy", character=demo.heavy())
    p.win.files._done("heavy")
    pump()
    start = p.state()
    h = Hands(p, seed)
    lines = len(p.ch.log)
    errors = h.run(n)
    for last, text in errors[:12]:
        print("ERROR after", last, "\n", text)
    med = [sorted(h.times[i:i + PART])[PART // 2] for i in range(0, len(h.times) - PART + 1, PART)]
    print("median ms by hundred", [round(x * 1000) for x in med], "worst ms", round(max(h.times) * 1000), "journal", len(p.ch.log) - lines)
    p.check("%d mixed actions, seed %d: errors" % (n, seed), 0, len(errors))
    p.check("... the last hundred is not slower than twice the first", True, med[-1] < 2 * med[0] + 0.03)
    end = p.state()
    undo = 0
    while p.session.can_undo():
        p.session.undo()
        undo += 1
    back = p.state()
    left = [k for k in set(start) | set(back) if start.get(k) != back.get(k)]
    print("undo steps", undo, "differs from the start in", left[:8])
    p.check("undo to the start: the character is as it was", 0, len(left))
    for _ in range(undo):                 # not further: a random click can leave its own undone step after the end
        p.session.redo()
    p.check("redo to the end", True, p.state() == end)
    p.session.save()
    p.session.open("heavy")
    p.check("saved and loaded: the same character", True, p.state() == end)
    for r in Player.rows:
        print("%s %s | %s | expected %s | shown %s" % (("ok  " if r[4] else "DIFF",) + tuple(r[:4])))
    if os.environ.get("P77_JSON"):
        from p77_kit import export
        Player.errors += [("long", "clicks", str(e)) for e in errors]
        export(os.environ["P77_JSON"])


if __name__ == "__main__":
    main()

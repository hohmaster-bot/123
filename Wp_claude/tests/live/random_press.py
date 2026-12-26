"""Random presses (package 87A2 E3): visible buttons, tabs, lists, menus, wheels and undo of a window with a rich temporary
character, by a fixed seed, for a time. Prints every error once: how many times, its place in the code, the presses before it.
Nothing real is touched: the folders are temporary, windows are offscreen, no browser, no file window, no web page.
Run: python Wp_claude/tests/live/random_press.py [--mode full|lite|creation] [--seconds 180] [--seed 1]; exit 1 = errors.
Package 90: --hero renegade|wizard|witch|mechanic|empty|scout|ranger|order (p90_heroes.py) instead of the rich character: both windows, in and out
of combat, the editor mode on and off, all rule sets, creatures called and put away change by themselves."""
import argparse
import collections
import os
import random
import re
import sys
import time
import traceback

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..", "..")
for p in (os.path.join(HERE, "..", "..", "tools"), os.path.join(HERE, "..", "core"), ROOT):
    sys.path.insert(0, os.path.abspath(p))

from PySide6.QtCore import QEvent, QPoint, Qt  # noqa: E402
from PySide6.QtGui import QDesktopServices  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import (QAbstractButton, QAbstractItemView, QAbstractSpinBox, QApplication, QComboBox,  # noqa: E402
                               QDialog, QFileDialog, QHeaderView, QMenu, QTabBar, QWidget)
import shiboken6  # noqa: E402

KEEP = 6                               # the presses shown before an error
REOPEN = 400                           # after so many presses the character is opened again
WORLD, SLOW = 25, 3.0                  # package 90: another side of the hero after so many presses; longer = "it hangs"
WINDOWS = 3                            # more open windows than this: the last one is closed
CHANCE = ((0.60, "button"), (0.72, "list"), (0.80, "tab"), (0.86, "wheel"), (0.92, "undo"), (0.96, "choice"),
          (1.0, "close"))
NEVER = re.compile(r"exit|quit", re.I)


class Errors:
    def __init__(self):
        self.count, self.first, self.trail = collections.Counter(), {}, collections.deque(maxlen=KEEP)

    def __call__(self, kind, value, tb):
        frames = [f for f in traceback.extract_tb(tb)]
        mine = [f for f in frames if os.sep + "wp" + os.sep in f.filename] or frames
        at = "%s:%d in %s" % (os.path.relpath(mine[-1].filename, ROOT).replace(os.sep, "/"), mine[-1].lineno, mine[-1].name)
        key = (kind.__name__, at)
        self.count[key] += 1
        if key not in self.first:
            self.first[key] = (str(value)[:300], list(self.trail), ["%s:%d" % (os.path.basename(f.filename), f.lineno) for f in mine])


def quiet_world():
    """Nothing leaves the test: no web page, no file window, no browser, no sound."""
    QDesktopServices.openUrl = staticmethod(lambda *_a: True)
    QFileDialog.getOpenFileName = staticmethod(lambda *_a, **_k: ("", ""))
    QFileDialog.getSaveFileName = staticmethod(lambda *_a, **_k: ("", ""))
    QFileDialog.getExistingDirectory = staticmethod(lambda *_a, **_k: "")
    from wp.roll20 import browsers
    browsers.find = lambda own=None: []


def breathe():
    """Like the loop of the program: what was closed is really deleted (processEvents alone never does it)."""
    QApplication.processEvents()
    QApplication.sendPostedEvents(None, QEvent.DeferredDelete)


def name_of(w):
    text = w.text() if hasattr(w, "text") and callable(w.text) else ""
    return "%s %s %r" % (type(w.window()).__name__, type(w).__name__, (text or w.objectName() or w.toolTip())[:40])


class Presser:
    def __init__(self, mode, seed, hero=""):
        import ui_sweep
        self.hero, self.slow = hero, []
        self.mode, self.dice, self.errors, self.n = mode, random.Random(seed), Errors(), 0
        quiet_world()
        self.sweep = ui_sweep.Sweep()
        self.win, self.session = self.sweep.win, self.sweep.session
        sys.excepthook = self.errors
        self.name = "scan"
        if hero:
            import p90_heroes
            from wp.storage import character_io as cio
            self.name = hero
            for h in p90_heroes.HEROES:
                cio.save(p90_heroes.build(h), os.path.join(self.session.characters_dir, h + ".json"))
            self.win.files.open_name(hero)
        self.session.set_editor_mode(self.dice.random() < 0.5)
        if mode == "lite":
            from wp.ui import lite_mode
            self.win.actions["lite"].trigger()
            self.lite = lite_mode.of(self.win)
        if mode == "creation":
            self.creation()

    def creation(self):
        from wp.ui.creation_start import new_character
        dlg = new_character(self.win)
        dlg.show()

    def world(self):
        """Package 90: every so often another side of the same hero: combat, the editor mode, a rule set, Lite, another hero."""
        s, what = self.session, self.dice.choice(("combat", "editor", "module", "lite", "hero", "undo50", "creature"))
        self.errors.trail.append("world " + what)
        if s.character is None:
            return
        if what == "combat":
            s.dispatch("end_combat" if s.character.in_combat else "start_combat")
        elif what == "editor":
            s.set_editor_mode(not s.editor_mode)
        elif what == "module":
            from wp.catalog import store
            sets = store.load_shipped("mechanics").entries
            s.dispatch("catalog_add", kind="mechanics", entry=self.dice.choice(sets))
        elif what == "lite" and self.mode != "creation":
            from wp.ui import lite_mode
            m = lite_mode.of(self.win)
            m.leave() if m.on else m.enter()
        elif what == "hero":
            import p90_heroes
            self.win.files.open_name(self.dice.choice(p90_heroes.HEROES))
            QApplication.processEvents()
            self.win.files.open_name(self.name)
        elif what == "undo50":
            for go in (s.undo, s.redo):
                for _i in range(50):
                    go()
        elif s.character.creatures:
            s.dispatch("creature_dismiss", cid=self.dice.choice(s.character.creatures).cid)
        self.win.character_changed()

    # ------------------------------------------------------------ what can be pressed
    def tops(self):
        got = [w for w in QApplication.topLevelWidgets() if shiboken6.isValid(w) and w.isVisible() and not isinstance(w, QMenu)]
        if self.mode == "creation":
            mine = [w for w in got if w is not self.win]
            return mine or got
        return got

    def all(self, *kinds):
        out = []
        for t in self.tops():
            out += [w for w in t.findChildren(QWidget) if isinstance(w, kinds) and w.isVisible() and w.isEnabled()]
        return out

    def pick(self, *kinds):
        found = self.all(*kinds)
        return self.dice.choice(found) if found else None

    def menus(self):
        """An open menu: one of its lines (not the end of the program), then it is closed."""
        for m in [m for m in QApplication.topLevelWidgets() if isinstance(m, QMenu) and shiboken6.isValid(m) and m.isVisible()]:
            self.menu(m)
            if shiboken6.isValid(m):
                m.close()

    def menu(self, m):
        lines = [a for a in m.actions() if a.isEnabled() and not a.isSeparator() and a is not self.win.actions.get("exit")]
        if not lines:
            return
        a = self.dice.choice(lines)
        self.errors.trail.append("menu %r" % a.text()[:40])
        if a.menu() is not None:
            self.menu(a.menu())
        else:
            a.trigger()

    # ------------------------------------------------------------ one press
    def step(self):
        r, w = self.dice.random(), self.win
        way = next(k for p, k in CHANCE if r <= p)
        w.answer, w.answer_int = self.dice.random() < 0.7, self.dice.choice((0, 1, 2, 5, 30))
        w.answer_text, w.answer_path = self.dice.choice(("", "Proba", "Proba 2")), ""
        if way == "button":
            b = self.pick(QAbstractButton)
            if b is not None and not NEVER.search(b.objectName()):
                self.errors.trail.append(name_of(b))
                b.click()
        elif way == "list":
            v = self.pick(QAbstractItemView)
            v = None if isinstance(v, QHeaderView) else v
            if v is not None and v.model() is not None and v.model().rowCount():
                i = v.model().index(self.dice.randrange(v.model().rowCount()), 0)
                self.errors.trail.append("row %d of %s" % (i.row(), name_of(v)))
                v.scrollTo(i)
                v.setCurrentIndex(i)
                at = v.visualRect(i).center()
                click = QTest.mouseDClick if self.dice.random() < 0.3 else QTest.mouseClick
                click(v.viewport(), Qt.LeftButton, Qt.NoModifier, at)
        elif way == "tab":
            t = self.pick(QTabBar)
            if t is not None and t.count():
                self.errors.trail.append("tab of " + name_of(t))
                t.setCurrentIndex(self.dice.randrange(t.count()))
        elif way == "wheel" and self.mode != "creation":
            self.wheel()
        elif way == "undo":
            self.errors.trail.append("undo")
            (self.session.undo if self.dice.random() < 0.7 else self.session.redo)()
            w.character_changed()
        elif way == "choice":
            c = self.pick(QComboBox, QAbstractSpinBox)
            if isinstance(c, QComboBox) and c.count():
                self.errors.trail.append("choice of " + name_of(c))
                c.setCurrentIndex(self.dice.randrange(c.count()))
                c.activated.emit(c.currentIndex())
            elif c is not None and not isinstance(c, QComboBox):
                self.errors.trail.append("step of " + name_of(c))
                c.stepBy(self.dice.choice((-1, 1)))
        elif way == "close":
            self.close_one()

    def wheel(self):
        from wp.settings import radial_menus as rm
        from wp.settings import store as st
        from wp.ui import radial_window
        found = rm.kept(st.profile(self.session.app, "classic"))
        if not found:
            return
        m = self.dice.choice(found)
        self.errors.trail.append("wheel " + m["id"])
        radial_window.open_menu(self.win, m["id"], at=QPoint(683, 384))
        got = self.win.radial
        if got is not None:
            to = QPoint(self.dice.randrange(got.width()), self.dice.randrange(got.height()))
            QTest.mouseMove(got, to)
            QTest.mouseClick(got, Qt.LeftButton, Qt.NoModifier, to)
            if self.win.radial is not None:
                self.win.radial.close()

    def close_one(self):
        extra = [t for t in self.tops() if t is not self.win and isinstance(t, QDialog)]
        if extra and self.mode != "creation":
            self.errors.trail.append("close " + type(extra[-1]).__name__)
            extra[-1].close()

    def care(self):
        """The world stays usable: few windows, a character is there, the mode is the one of this run."""
        while len(self.tops()) > WINDOWS and any(isinstance(t, QDialog) for t in self.tops()):
            before = len(self.tops())
            self.close_one()
            breathe()
            if len(self.tops()) >= before:
                break
        if self.session.character is None or self.n % REOPEN == 0:
            self.win.files.open_name(self.name)
        if self.mode == "creation" and not [t for t in self.tops() if t is not self.win]:
            self.creation()
        if self.mode == "lite" and not self.lite.on:
            self.win.actions["lite"].trigger()
        if self.mode == "full" and not self.win.isVisible():
            from wp.ui import lite_mode
            if lite_mode.of(self.win).on:
                lite_mode.of(self.win).leave()
            self.win.show()

    def run(self, seconds):
        end = time.time() + seconds
        while time.time() < end:
            self.n += 1
            at, more = time.time(), (self.world,) if self.hero and self.n % WORLD == 0 else ()
            for part in (self.step, breathe, self.menus, self.care) + more:
                try:
                    part()
                except Exception:      # noqa: BLE001 - the finding; the next press goes on
                    self.errors(*sys.exc_info())
            many = 100 if more and "world undo50" in list(self.errors.trail)[-1:] else 1      # a hundred steps are not one press
            if time.time() - at > SLOW * many:
                self.slow.append((round(time.time() - at, 1), list(self.errors.trail)[-1:]))
        return self.n


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--mode", default="full", choices=("full", "lite", "creation"))
    a.add_argument("--seconds", type=float, default=180)
    a.add_argument("--seed", type=int, default=1)
    a.add_argument("--hero", default="")
    a = a.parse_args()
    p = Presser(a.mode, a.seed, a.hero)
    n = p.run(a.seconds)
    print("random_press %s %s seed %d: %d presses, %d kinds of errors, slower than %.0f s: %s"
          % (a.mode, a.hero, a.seed, n, len(p.errors.count), SLOW, ascii(p.slow[:5])))
    for (kind, at), times in p.errors.count.most_common():
        text, trail, frames = p.errors.first[(kind, at)]
        print("%dx %s at %s: %s\n   before: %s\n   way: %s"
              % (times, kind, at, ascii(text), ascii(trail), " > ".join(frames[-5:])))
    sys.stdout.flush()
    os._exit(1 if p.errors.count else 0)


if __name__ == "__main__":
    main()

"""Package 90, points 2 and 3 of the crash test, offscreen, for every hero: (a) fast series: each wheel opened, turned, let go 50 times;
hands, rule sets, heroes, undo 50 and redo 50, a creature away and back, the creation and its preview there and back; (b) every
thing, ability, status and creature is taken away while its windows are open and while it lies in a quick cell; then every
button of the windows left and the cell are pressed. Run: python Wp_claude/tests/live/fast_series.py [--part a|b] [--hero ID]; exit 1 = errors."""
import argparse
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import random_press as rp  # noqa: E402
from PySide6.QtCore import QPoint, QPointF, Qt  # noqa: E402
from PySide6.QtGui import QWheelEvent  # noqa: E402
from PySide6.QtWidgets import QAbstractButton, QApplication, QDialog  # noqa: E402
import shiboken6  # noqa: E402

import p90_heroes  # noqa: E402

TIMES, NOTCH = 50, 120
CELLS = {"items": "item", "feats": "ability", "statuses": "status", "creatures": "creature"}


class Series(rp.Presser):
    def __init__(self, hero):
        super().__init__("full", 90, hero)
        self.done, self.long = {}, []

    def do(self, what, act):
        self.errors.trail.append(what)
        at = time.time()
        try:
            act()
            QApplication.processEvents()
        except Exception:      # noqa: BLE001 - the finding; the next one goes on
            self.errors(*sys.exc_info())
        key = what.split(":")[0]
        self.done[key] = self.done.get(key, 0) + 1
        if time.time() - at > rp.SLOW:
            self.long.append((what, round(time.time() - at, 1)))

    def cmd(self, name, **params):
        self.do(name, lambda: (self.session.dispatch(name, **params), self.win.character_changed()))

    # ------------------------------------------------------------ (a)
    def wheels(self):
        from wp.settings import radial_menus as rm
        from wp.settings import store as st
        from wp.ui import radial_window
        for m in rm.kept(st.profile(self.session.app, "classic")):
            for i in range(TIMES):
                self.do("wheel", lambda m=m, i=i: self.one_wheel(radial_window, m["id"], i))

    def one_wheel(self, radial_window, mid, i):
        radial_window.open_menu(self.win, mid, at=QPoint(683, 384))
        got = self.win.radial
        if got is None:
            return
        for d in (NOTCH, -NOTCH, NOTCH):
            at = QPointF(got.width() / 2 + i, got.height() / 4)
            QApplication.sendEvent(got, QWheelEvent(at, got.mapToGlobal(at), QPoint(), QPoint(0, d), Qt.NoButton, Qt.NoModifier,
                                                    Qt.NoScrollPhase, False))
        if self.win.radial is not None:
            self.win.radial.close()

    def series(self):
        s = self.session
        self.wheels()
        for i in range(TIMES):
            self.cmd("start_combat" if i % 2 == 0 else "end_combat")
        hands = [it.iid for it in s.character.items]
        for i in range(TIMES if hands else 0):
            self.cmd("arm", iid=hands[i % len(hands)], side=("right", "left")[i % 3 == 0])
        for _i in range(TIMES):
            self.do("undo", s.undo)
        for _i in range(TIMES):
            self.do("redo", s.redo)
        from wp.catalog import store
        s.set_editor_mode(True)
        sets = store.load_shipped("mechanics").entries
        for i in range(TIMES):
            self.cmd("catalog_add", kind="mechanics", entry=sets[i % len(sets)])
        for i in range(TIMES):
            self.do("hero", lambda i=i: self.win.files.open_name(p90_heroes.HEROES[i % len(p90_heroes.HEROES)]))
        self.do("hero", lambda: self.win.files.open_name(self.name))
        for _i in range(TIMES if s.character.creatures else 0):
            self.cmd("creature_dismiss", cid=s.character.creatures[0].cid)
            self.do("undo", s.undo)
        self.preview()

    def preview(self):
        from wp.ui.creation_start import new_character
        dlg = new_character(self.win)
        dlg.show()
        tabs = [b for b in dlg.findChildren(QAbstractButton) if b.isVisible() and b.isCheckable()]
        for i in range(TIMES if tabs else 0):
            self.do("creation", tabs[i % len(tabs)].click)
        dlg.close()

    # ------------------------------------------------------------ (b)
    def close_all(self):
        for t in self.tops():
            if t is not self.win and shiboken6.isValid(t):
                t.close()
        QApplication.processEvents()

    def removals(self):
        self.session.set_editor_mode(True)
        for coll, ident in (("items", "iid"), ("feats", "fid"), ("statuses", "sid"), ("creatures", "cid")):
            for oid in [getattr(x, ident) for x in getattr(self.session.character, coll)]:
                self.do("open:%s %s" % (coll, oid), lambda c=coll, o=oid: self.show(c, o))
                self.do("remove:%s %s" % (coll, oid), lambda c=coll, o=oid: self.take_away(c, o))
                self.do("press after:%s %s" % (coll, oid), self.press_all)
                self.close_all()
                self.win.files.open_name(self.name)

    def show(self, coll, oid):
        from wp.ui.effect_dialog import open_effects
        self.win.blocks["quick_access"].panel.put(0, {"kind": CELLS[coll], "id": oid, "name": oid})
        was, self.win.quiet = self.win.quiet, True
        if coll == "creatures":
            self.win.creatures.apart(oid)
        else:
            self.left = open_effects(self.win, None, coll, oid)
            self.left.show()
        self.win.quiet = was

    def take_away(self, coll, oid):
        if coll == "creatures":
            r = self.session.dispatch("remove_creature", cid=oid)
        else:
            r = self.session.dispatch("remove_taken", collection=coll, oid=oid)
        self.done["taken away" if r.ok else "refused"] = self.done.get("taken away" if r.ok else "refused", 0) + 1

    def press_all(self):
        self.do("cell", lambda: self.win.blocks["quick_access"].panel.press(0))
        for t in [t for t in self.tops() if isinstance(t, QDialog)]:
            for b in [b for b in t.findChildren(QAbstractButton) if shiboken6.isValid(b)]:
                if shiboken6.isValid(b) and b.isVisible() and b.isEnabled():
                    self.do("button:" + rp.name_of(b), b.click)
                self.menus()


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--part", default="ab")
    a.add_argument("--hero", default="")
    a = a.parse_args()
    s = Series(a.hero or "mechanic")
    at = time.time()
    if "a" in a.part:
        s.series()
    if "b" in a.part:
        s.removals()
    print("fast_series %s %s: %.0f s, %s; errors %d; slower than 3 s: %s"
          % (a.hero, a.part, time.time() - at, s.done, len(s.errors.count), ascii(s.long[:5])))
    for (kind, where), n in s.errors.count.most_common():
        text, trail, way = s.errors.first[(kind, where)]
        print("%dx %s at %s: %s\n   before: %s\n   way: %s" % (n, kind, where, ascii(text), ascii(trail[-3:]), " > ".join(way[-5:])))
    sys.stdout.flush()
    os._exit(1 if s.errors.count else 0)


if __name__ == "__main__":
    main()

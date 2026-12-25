"""Package 90: the whole creation window: every rule set, race, class, page, list of a page and row of a list, offscreen; prints
every error once. Run: python Wp_claude/tests/live/creation_sweep.py; exit 1 = errors."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "ui"))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
import random_press as rp  # noqa: E402
import _p74_kit as kit  # noqa: E402
from test_p79be import strong  # noqa: E402
from test_p82_ui import creation  # noqa: E402
from PySide6.QtWidgets import QComboBox  # noqa: E402

from wp.app import creation_view as cv  # noqa: E402
from wp.catalog import store as cs  # noqa: E402


def main():
    rp.quiet_world()
    errors, seen = rp.Errors(), 0
    sys.excepthook = errors
    _s, w = strong("sweep")
    win = creation(w, "Zed")

    def do(what, act):
        errors.trail.append(what)
        try:
            act()
            kit.settle()
        except Exception:      # noqa: BLE001 - the finding
            errors(*sys.exc_info())

    def pages(tag):
        nonlocal seen
        for n, step in enumerate(cv.STEPS):
            do("%s %s" % (tag, step), lambda n=n: win.go(n))
            names = [str(b.property("focus_key")) for b in win.pages[n].findChildren(QComboBox)]
            for name in names[:8]:
                box = next((b for b in win.pages[n].findChildren(QComboBox) if str(b.property("focus_key")) == name), None)
                for i in range(min(box.count(), 6) if box is not None else 0):
                    box = next((b for b in win.pages[n].findChildren(QComboBox) if str(b.property("focus_key")) == name), None)
                    if box is None or i >= box.count():
                        break
                    seen += 1
                    do("%s %s %s %d" % (tag, step, name, i), lambda b=box, i=i: (b.setCurrentIndex(i), b.activated.emit(i)))
    for m in cs.load_shipped("mechanics").entries:
        do("rules " + m["id"], lambda m=m: win.session.change(rules=m["id"]))
        for r in cv.races(win.session):
            do("race " + r[0], lambda r=r: win.session.set_race(r[0]))
            do("race page", lambda: win.go(cv.STEPS.index("race")))
        for c in cv.classes(win.session):
            do("class " + c[0], lambda c=c: win.session.set_class(c[0]))
            pages("%s %s" % (m["id"], c[0]))
    print("creation_sweep: %d choices, %d kinds of errors" % (seen, len(errors.count)))
    for (kind, at), n in errors.count.most_common():
        text, trail, way = errors.first[(kind, at)]
        print("%dx %s at %s: %s\n   before: %s\n   way: %s" % (n, kind, at, ascii(text), ascii(trail[-2:]), " > ".join(way[-5:])))
    sys.stdout.flush()
    os._exit(1 if errors.count else 0)


if __name__ == "__main__":
    main()

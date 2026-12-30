"""Package 102, A1: every window of the program, really shown, on several screens and scales: faults(scale) -> {window: [what is wrong]}. The walk is the
one of the inventory (tools/ui_sweep.py), so a new window comes here by itself. ASCII only."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for part in (os.path.join(HERE, "..", "..", "tools"), os.path.join(HERE, "..", "core")):
    if part not in sys.path:
        sys.path.insert(0, part)

import ui_sweep  # noqa: E402
from PySide6.QtCore import QPoint, QRect  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QAbstractScrollArea, QCheckBox, QDialog, QFileDialog, QLabel, QPushButton, QRadioButton, QScrollArea, QWidget  # noqa: E402
import shiboken6  # noqa: E402

from ds_look_shots import _name, _part  # noqa: E402
from wp.ui import dialog_size  # noqa: E402
from wp.ui.dialog_size import SizedDialog  # noqa: E402

SCREENS = ((1366, 768), (1920, 1080))
BAR = 40                               # px of the task bar of Windows: it is not room of the program
WAIT = 40                              # ms
NEAR = 1                               # px: a round-off


def bars(top):
    """What scrolls sideways, or would when its bar were not switched off."""
    out = []
    for a in top.findChildren(QAbstractScrollArea):
        if not a.isVisible() or a.width() < 2 or a.height() < 2:
            continue
        inner = a.widget() if isinstance(a, QScrollArea) else None
        if a.horizontalScrollBar().isVisible() or a.horizontalScrollBar().maximum() > NEAR and inner is not None:
            out.append("bar %s %s +%d" % (_name(a), type(a.parentWidget()).__name__, a.horizontalScrollBar().maximum()))
        elif inner is not None and inner.width() > a.viewport().width() + NEAR:
            out.append("wide %s +%d" % (type(inner).__name__, inner.width() - a.viewport().width()))
    return out


def cut(top):
    """Words with less room than they take, and controls that stand outside of their window."""
    out = []
    for w in top.findChildren(QWidget):
        if not isinstance(w, (QLabel, QPushButton, QCheckBox, QRadioButton)) or not w.isVisible() or not w.text() or _part(w):
            continue
        if isinstance(w, QLabel) and w.wordWrap():
            short = 0
        elif hasattr(w, "cut") or getattr(w, "elides", False):
            short = 0                  # it shortens itself and says the whole in its hover
        else:
            short = w.minimumSizeHint().width() - w.width()
        left = w.mapTo(top, QPoint(0, 0)).x()
        if short > NEAR:
            out.append("cut %s -%d" % (_name(w), short))
        elif left < 0 or left + w.width() > top.width() + NEAR:
            out.append("outside %s" % _name(w))
    return out


class Walk(ui_sweep.Sweep):
    def __init__(self, scale):
        self.scale, self.faults, self.done, self.not_sized = scale, {}, set(), set()
        super().__init__()

    def reload(self):
        self.win.set_setting("ui_scale", self.scale)
        super().reload()

    def read_window(self, dlg, depth):
        name = ui_sweep.window_name(dlg)
        if isinstance(dlg, QDialog) and not isinstance(dlg, QFileDialog) and name not in self.done:
            self.done.add(name)
            self.measure(dlg, name)
        try:
            super().read_window(dlg, depth)
        except RuntimeError:           # a press of the walk built the rows of the window anew
            if shiboken6.isValid(dlg):
                dlg.close()

    def measure(self, dlg, name):
        if not isinstance(dlg, SizedDialog):
            self.not_sized.add(name)
        room = dialog_size.room
        for size in SCREENS:
            dialog_size.room = lambda _d, s=size: QRect(0, 0, s[0], s[1] - BAR)
            try:
                if isinstance(dlg, SizedDialog):
                    dlg.fit()
                dlg.setModal(False)
                dlg.show()
                if isinstance(dlg, SizedDialog):
                    dlg.fit()
                ui_sweep.pump(2)
                QTest.qWait(WAIT)      # the measures that run on the next event are done, also on a busy computer
                if not shiboken6.isValid(dlg):
                    return
                found = bars(dlg) + cut(dlg)
                if dlg.width() > size[0] * 0.95 + NEAR or dlg.height() > (size[1] - BAR) * 0.95 + NEAR:
                    found.append("larger than the screen %dx%d" % (dlg.width(), dlg.height()))
                if found:
                    self.faults["%s %dx%d" % ((name,) + size)] = found
            finally:
                dialog_size.room = room
        dlg.hide()
        ui_sweep.pump(1)

    def creation(self):
        """The creation is read step by step by the walk: here every step is measured."""
        from wp.app import creation_view as cv
        from wp.ui import creation_start
        self.reload()
        win = creation_start.open_draft(self.win, None)
        win.session.change(name="scan new", level=2)
        win.session.set_race("ragmal")
        win.session.set_class("volshebnik")
        for step in range(len(cv.STEPS)):
            win.go(step)
            self.measure(win, "CreationWindow:" + cv.STEPS[step])
        win.close()
        super().creation()


def faults(scale):
    """({window and screen: faults}, windows that do not use the one base of the sizes, how many windows)."""
    s = Walk(scale)
    try:
        s.run()
        return s.faults, sorted(s.not_sized), len(s.done), list(s.errors)
    finally:
        s.close()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for scale in [float(x) for x in sys.argv[1:]] or (1.0, 1.15, 1.4):
        got, bare, n, errors = faults(scale)
        print("== scale", scale, "windows", n, "not sized", bare, "errors", errors)
        for k, v in sorted(got.items()):
            print(k, "|", "; ".join(v[:6]), "" if len(v) < 7 else "... %d" % len(v))

"""Package 87B B-1.1, 2, 3: the exchanges of the downtime are one row each, what he has stands large on top; experience for an
encounter without the editor mode, in the window, in Lite and from a cell. Run: python Wp_claude/tests/ui/test_p87b_ease.py"""
import sys
from dataclasses import replace

from _p87_kit import fighter, kit  # noqa: E402  (it puts the paths)
from _runner import Suite  # noqa: E402

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QAbstractScrollArea  # noqa: E402

from test_p86t import hero, page  # noqa: E402

from wp.ui import xp_window  # noqa: E402

S = Suite("test_p87b_ease")


def downtime(tag, width=1366, **fields):
    """The page of the tab in a window of its own, as wide as the opened large tab."""
    s, _w, block = hero(tag)
    s.character = replace(s.character, attention=2, comfort_current=3, training=500, **fields)
    p = page(block, "downtime")
    p.show_data(p._tr, s)
    area = p.parentWidget()
    while not isinstance(area, QAbstractScrollArea):
        area = area.parentWidget()
    area.setParent(None)
    area.resize(width, 768)
    area.show()
    kit.settle()
    return s, block, area, p


def rows_of(dlg):
    from wp.ui.action_rows import ActionRows
    return dlg.findChild(ActionRows)


@S.case("one-row", "at 1366 each exchange is one row: the explanation stands behind its button, on its middle line; narrow: "
        "under it, and nothing is cut; no vertical scrolling", (True, True, True, True, 0))
def _():
    _s, _b, dlg, _p = downtime("row")
    r = rows_of(dlg)

    def beside():
        out = []
        for key, b in r.buttons.items():
            t = r.texts[key.split(":")[0]]
            if t.text() and ":" not in key:
                out.append(t.geometry().top() < b.geometry().bottom() and t.x() > b.x())
        return out
    wide = beside()
    high = max(r.buttons[k.split(":")[0]].parentWidget().height() for k in r.buttons)
    scroll = dlg.verticalScrollBar().maximum()
    one = high <= 2 * max(b.height() for b in r.buttons.values()) - 1
    dlg.resize(560, 700)
    kit.settle()
    narrow = beside()
    whole = all(t.height() >= t.heightForWidth(t.width()) for t in r.texts.values() if t.text())
    return bool(wide) and all(wide), one, not all(narrow), whole, scroll


@S.case("top", "attention and comfort large above the rows, the comfort with its maximum and bar; a press changes them at once",
        ("2", True, 3, "1", 2))
def _():
    from wp.ui.downtime_top import DowntimeTop
    s, _b, dlg, _p = downtime("top")
    top, r = dlg.findChild(DowntimeTop), rows_of(dlg)
    t = top.tiles
    most = s.view("training")["comfort"]["max"]
    before = t["attention"].number.text(), t["comfort"].number.text() == "3 / %d" % most, t["comfort"].tube.current
    next(b for k, b in r.buttons.items() if "attention" in k and b.isEnabled()).click()
    kit.settle()
    after = t["attention"].number.text()
    next(b for k, b in r.buttons.items() if "comfort" in k and b.isEnabled()).click()
    kit.settle()
    return before + (after, t["comfort"].tube.current)


@S.case("xp", "+ experience beside the bar, without the editor mode: number, what for, Enter = done and closed; changed; taken "
        "away; each one undo", (True, 150, "encounter", True, 80, 0, 80, 150))
def _():
    s, w, _a, _b = fighter("xp", fight=False)
    start = s.view("training")["experience"]["total"]
    now = lambda: s.view("training")["experience"]["total"] - start          # noqa: E731
    button = w.blocks["experience_strip"].add_button
    button.click()
    d = w.xp_window
    QTest.keyClicks(d.amount.lineEdit(), "150")
    d.note.setText("encounter")
    QTest.keyClick(d.note, Qt.Key_Return)
    kit.settle()
    got, note = now(), s.character.xp_log[-1].note
    closed = not d.isVisible() and d.result() == 1
    d = xp_window.open_window(w)
    xid = s.character.xp_log[-1].xid
    d.rows[xid][1].click()
    d.amount.setValue(80)
    d.ok.click()
    changed = now()
    d.rows[xid][2].click()
    gone = now()
    s.undo()
    back = now()
    s.undo()
    return button.isEnabled() and not s.editor_mode, got, note, closed, changed, gone, back, now()


@S.case("xp-everywhere", "the same window from a cell of the quick panel and from the Lite plate", (True, True))
def _():
    s, w, _a, _b = fighter("xpcell", fight=False)
    w.xp_window = None
    p = w.blocks["quick_access"].panel
    p.put(0, {"kind": "command", "id": "xp_add", "name": "x"})
    p.press(0)
    cell = w.xp_window is not None
    w.xp_window = None
    from wp.ui.lite_blocks import LifeBlock, make
    from types import SimpleNamespace
    b = make(LifeBlock, SimpleNamespace(win=w, adapt_soon=lambda: None), "resources")
    b.retranslate(w.tr)
    b.set_colors(w.blocks["resources"].colors, s) if hasattr(b, "set_colors") else None
    b.refresh(s)
    b.xp_button.click()
    return cell, w.xp_window is not None and bool(b.xp_button.text())


if __name__ == "__main__":
    sys.exit(S.run())

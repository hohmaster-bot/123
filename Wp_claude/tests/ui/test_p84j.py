"""Package 84 part L2/L3 through the window: the button 'Combat log', the rows, "what comes back" and "Cancel" under a
row, the mark of a cancelled one, "Put back", roll back by the right button, the keyboard; Ctrl+Z; Lite; the journal
folds a fight into one line. Pictures: tests/ui_shots/p84_log_*.png. Run: python Wp_claude/tests/ui/test_p84j.py"""
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication
except ImportError:
    print("test_p84j (ui): SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui import lite_mode  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p84j_ui")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p84j_")
SHOTS = os.path.join(HERE, "..", "ui_shots")


def settle(n=8):
    for _ in range(n):
        QAPP.processEvents()


def hero(tag, width=1366, height=768):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    w.set_setting("hints_off", True)
    s.new("Hero", Character(hp_rolls=(20,), hit_die=20, hp_current=20))
    s.save()
    w.files.open_name("Hero")
    w.resize(width, height)
    w.show()
    settle()
    return s, w


def button(w):
    return w.blocks["combat"].buttons["log"]


def fight(s, w):
    s.dispatch("start_combat")
    s.dispatch("take_damage", amount=5)
    s.dispatch("tick")
    s.dispatch("spend_actions", n=1)
    settle()


def log(s, w):
    button(w).click()
    settle()
    return w.fight_log


@S.case("button", "off before a fight, on once something is done in it", (False, False, True))
def _():
    s, w = hero("button")
    a = button(w).isEnabled()
    w.blocks["combat"].buttons["combat"].click()
    settle()
    b = bool(s.fight_lines())
    s.dispatch("spend_actions", n=1)
    settle()
    c = button(w).isEnabled()
    w.close()
    return a, b, c


@S.case("window", "newest on top with a line between the rounds; a press opens what comes back; cancel marks it "
        "struck through with the word; put back takes the mark away", (["\u0420\u0430\u0443\u043d\u0434 2",
        "\u0420\u0430\u0443\u043d\u0434 1"], 3, False, True, True, (20, True), (15, False)))
def _():
    s, w = hero("window")
    fight(s, w)
    box = log(s, w)
    box.show()
    settle()
    from PySide6.QtWidgets import QLabel
    heads = [x.text() for x in box.scroll.widget().findChildren(QLabel) if x.objectName() == "block_title"]
    rows = len(box.rows)
    row = box.rows[-1]
    shut = not row.details.isHidden()
    QTest.mouseClick(row, Qt.LeftButton)
    opened = not row.details.isHidden()
    box.grab().save(os.path.join(SHOTS, "p84_log_open_dark.png"), "PNG")
    row.button.click()
    settle()
    row = box.rows[-1]
    struck = not row.mark.isHidden() and row.what.font().strikeOut()
    state = (s.character.hp_current, row.data["cancelled"])
    box.grab().save(os.path.join(SHOTS, "p84_log_cancelled_dark.png"), "PNG")
    row.button.click()
    settle()
    back = (s.character.hp_current, box.rows[-1].data["cancelled"])
    box.close()
    w.close()
    return heads, rows, shut, opened, struck, state, back


@S.case("keys", "arrows walk the rows, Enter opens one and goes to its button; the right button rolls back to here",
        (True, True, True, (20, 0, 1)))
def _():
    s, w = hero("keys")
    fight(s, w)
    box = log(s, w)
    box.show()
    box.activateWindow()
    settle()
    box.rows[0].setFocus()
    QTest.keyClick(box.rows[0], Qt.Key_Down)
    walked = box.rows[1].hasFocus()
    QTest.keyClick(box.rows[1], Qt.Key_Return)
    opened = not box.rows[1].details.isHidden()
    on_button = box.rows[1].button.hasFocus()
    box.rows[-1].menu_at()
    box.rollback_act.trigger()
    settle()
    ch = s.character
    out = walked, opened, on_button, (ch.hp_current, sum(not x.cancelled for x in s.fight_lines()),
                                      ch.combat_round)
    box.close()
    w.close()
    return out


@S.case("ctrl-z", "Ctrl+Z takes the last step back and Ctrl+Y does it again in the main window", (20, 15))
def _():
    s, w = hero("ctrlz")
    s.dispatch("take_damage", amount=5)
    settle()
    w.undo_keys["Ctrl+Z"].activated.emit()
    a = s.character.hp_current
    w.undo_keys["Ctrl+Y"].activated.emit()
    b = s.character.hp_current
    w.close()
    return a, b


@S.case("lite", "Lite: the button of the log on the combat page, 'Undo' names what it takes back, Ctrl+Z works",
        (True, True, True, 20))
def _():
    s, w = hero("lite")
    s.dispatch("start_combat")
    s.dispatch("take_damage", amount=5)
    m = lite_mode.of(w)
    m.enter()
    settle()
    fight_block = m.lite.plates["fight"].block
    shown = fight_block.buttons["log"].isVisible() and fight_block.buttons["log"].isEnabled()
    bar = m.lite.bar
    named = bar.undo.isEnabled() and len(bar.undo.toolTip()) > 10
    m.lite.undo_keys["Ctrl+Z"].activated.emit()
    settle()
    hp = s.character.hp_current
    fight_block.press("log")
    settle()
    box = w.fight_log
    ok = box is not None and box.parentWidget() is m.lite
    m.leave()
    w.close()
    return shown, named, ok, hp


@S.case("journal", "the journal folds a fight into one line with its rounds; a press opens it; a search looks inside",
        (True, True, True, True))
def _():
    s, w = hero("journal", 1920, 1080)
    fight(s, w)
    s.dispatch("end_combat")
    tabs = w.blocks["tabs"]
    tabs.show_tab("journal") if hasattr(tabs, "show_tab") else None
    settle()
    from wp.ui.tab_journal import JournalPage
    page = w.findChildren(JournalPage)
    if not page:
        from wp.ui.page_window import PageWindow
        page = [None]
    page = page[0] if page and page[0] is not None else JournalPage(tabs)
    page.retranslate(w.tr)
    page.refresh(s)
    head = next(page.list.item(i) for i in range(page.list.count()) if page.list.item(i).data(Qt.UserRole))
    folded = "2 \u0440\u0430\u0443\u043d\u0434\u0430" in head.text()
    short = page.list.count()
    page.toggle_fight(head)
    more = page.list.count() > short
    page.open_fights = set()
    page.text.setText("\u0443\u0440\u043e\u043d")
    found = any(page.list.item(i).text().startswith("    ") for i in range(page.list.count()))
    w.close()
    return folded, short < 6, more, found


@S.case("gone", "the window the log stood over is closed: nothing calls the dead log, the next press makes a new one",
        (True, True, True))
def _():
    from PySide6.QtCore import QEvent
    from PySide6.QtWidgets import QWidget
    from wp.ui import fight_log_window
    s, w = hero("gone")
    fight(s, w)
    over = QWidget()
    first = fight_log_window.open_log(w, over)
    over.deleteLater()
    QAPP.sendPostedEvents(None, QEvent.DeferredDelete)
    settle()
    forgot = w.fight_log is None
    said = s.dispatch("take_damage", amount=1).ok
    second = log(s, w)
    w.close()
    return forgot, said, second is not first and len(second.rows) > 0


if __name__ == "__main__":
    sys.exit(S.run())

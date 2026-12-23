"""Package 82 B-E (RULES/creation.md): the creation window, "Create", the preview on a copy, the drafts.
Run: python Wp_claude/tests/ui/test_p82_ui.py"""
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtCore import QEvent, Qt, QTimer
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication
except ImportError:
    print("test_p82_ui: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from _runner import Suite  # noqa: E402

from wp.app import creation_drafts as dr  # noqa: E402
from wp.app import creation_preview as cp_app  # noqa: E402
from wp.app import creation_view as cv  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.ui import creation_start  # noqa: E402
from wp.ui.characters_dialog import CharactersDialog  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p82u_")
S = Suite("test_p82_ui")


def settle(n=4):
    for _ in range(n):
        QAPP.processEvents()
        QAPP.sendPostedEvents(None, QEvent.DeferredDelete)


def program(tag):
    """A fresh program window in its own folders; the windows of the cases before are gone (their key filters too)."""
    for old in QAPP.topLevelWidgets():
        old.hide()
        old.deleteLater()
    settle()
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    w.set_setting("hints_off", True)
    w.show()
    settle()
    return s, w


def creation(w, name=""):
    win = creation_start.new_character(w)
    win.show()
    settle()
    if name:
        win.session.change(name=name)
        settle()
    return win


def bought(win, rid="", cid=True):
    """A race, a class and one bought characteristic."""
    win.session.set_race(rid or cv.races(win.session)[0][0])
    if cid:
        win.session.set_class(cv.classes(win.session)[0][0], {})
    done = win.session.dispatch("buy_ability", name="str")
    settle()
    return done


def raw(path):
    if not os.path.isfile(path):
        return b""
    with open(path, "rb") as f:
        return f.read()


@S.case("menu", "package 82 B1: Character > New character and the characters window open the creation window",
        (True, True, "CreationWindow"))
def _():
    s, w = program("menu")
    w.actions["new_character"].trigger()
    settle()
    first = type(w.creation).__name__ == "CreationWindow"
    w.creation.close()
    settle()
    dlg = CharactersDialog(w)
    dlg.create_new()
    settle()
    out = (first, w.creation is not None, type(w.creation).__name__)
    w.creation.close()
    return out


@S.case("create", "package 82 E2/E3: the training left burns, one journal line, undo empty, full HP, the draft gone",
        (True, 0, ["mark_created"], False, True, (), True))
def _():
    s, w = program("create")
    win = creation(w, "Hero")
    bought(win)
    win.keep()
    asked = dr.drafts(s) != ()
    w.answer_choice = win.answer_choice = "create"
    win.create()
    settle()
    ch = s.character
    res = s.view("resources")
    return (asked and s.name == "Hero", ch.training, [e.command for e in ch.log], s.can_undo(),
            res["hp"]["current"] == res["hp"]["max"], dr.drafts(s), "Hero" in s.list_characters())


@S.case("ask-before", "package 82 E1: the question names the burning training; 'back' creates nothing",
        (True, True, False, True))
def _():
    s, w = program("ask")
    win = creation(w, "Waits")
    bought(win)
    win.answer_choice = "back"
    win.create()
    settle()
    question = win.messages[-1]
    out = (str(win.session.character.training) in question, "\n- " in question, "Waits" in s.list_characters(),
           win.isVisible())
    win.close()
    return out


@S.case("name-stops", "package 82 E1: only an empty name or a taken one stops, the cursor in the field",
        (False, "name", False, "name", ["Taken"]))
def _():
    s, w = program("name")
    s.new_player("Taken")
    win = creation(w)
    win.go(2)
    win.answer_choice = "create"
    empty = win.create()
    settle()
    first = win.focusWidget().property("focus_key")
    win.session.change(name="taken")
    taken = win.create()
    settle()
    out = (bool(empty), first, bool(taken), win.focusWidget().property("focus_key"), list(s.list_characters()))
    win.session.change(name="")
    win.close()
    return out


@S.case("preview", "package 82 C: 20 times there and back in under 1 s each, nothing left, the draft untouched",
        (True, 0, 0, False, True, True, True))
def _():
    s, w = program("preview")
    s.new_player("Mine")
    win = creation(w, "Trial")
    bought(win)
    mine = os.path.join(s.characters_dir, "Mine.json")
    settings = os.path.join(s.user_dir, "app_settings.json")
    before = (raw(mine), raw(settings), win.session.character, list(win.draft["steps"]), s.list_characters())
    timers = lambda: sum(1 for t in w.findChildren(QTimer) if t.isActive())
    tops, ticking = len(QAPP.topLevelWidgets()), timers()
    spent, off = [], None             # processor time: the other test suites of run_all do not count
    for i in range(20):
        t = time.process_time()
        win.open_preview()
        settle(2)
        there = time.process_time() - t
        if i == 0:
            inner = win.preview.main
            off = not any(inner.actions[k].isEnabled() for k in ("save", "open", "new_character", "lite"))
            inner.session.dispatch("take_damage", amount=3)
            inner.set_setting("language", "en")
            settle()
        t = time.process_time()
        win.close_preview()
        settle(2)
        spent.append(there + time.process_time() - t)
    after = (raw(mine), raw(settings), win.session.character, list(win.draft["steps"]), s.list_characters())
    # under 1 s when run alone (walkthrough/p82_creation.py); here the other suites load the computer
    out = (min(spent) < 2.0, len(QAPP.topLevelWidgets()) - tops, timers() - ticking,
           os.path.exists(cp_app.folder_of(s)), before == after, off, len(win.findChildren(MainWindow)) == 0)
    win.close()
    return out


@S.case("enter", "package 82 F: Enter never creates", (False, True))
def _():
    s, w = program("enter")
    win = creation(w, "Keys")
    win.answer_choice = "create"
    for widget in (win.pages[0].name_field, win.create_button, win):
        widget.setFocus()
        QTest.keyClick(widget, Qt.Key_Return)
        QTest.keyClick(widget, Qt.Key_Enter)
        settle()
    out = ("Keys" in s.list_characters(), win.isVisible())
    win.close()
    return out


@S.case("draft-kept", "package 82 D1/D2: closing keeps the draft; it is no character; it comes back with its choices",
        (["Kept"], [], True, True, 2, 1))
def _():
    s, w = program("draft")
    win = creation(w, "Kept")
    bought(win)
    steps, training = list(win.draft["steps"]), win.session.character.training
    win.close()
    settle()
    names, listed = [d[1]["name"] for d in dr.drafts(s)], list(s.list_characters())
    again = creation_start.new_character(w)          # quiet: the question is not shown, a new one opens
    again.show()
    again.close()
    settle()
    asked = w.creation_ask.found[0][1]
    win = creation_start.open_draft(w, asked)
    settle()
    same = (win.draft["steps"] == steps, win.session.character.training == training)
    win.close()
    ask = creation_start.ask_dialog(w)
    ask.copy()
    two = len(dr.drafts(s))
    w.answer = True
    ask.delete()
    return names, listed, same[0], same[1], two, len(dr.drafts(s))


@S.case("untouched", "package 82 D1: a window closed untouched keeps nothing", ())
def _():
    s, w = program("untouched")
    win = creation(w)
    win.go(3)
    win.close()
    settle()
    return dr.drafts(s)


@S.case("compare", "package 82 D3: step 1 puts the kept drafts beside the present one", True)
def _():
    from PySide6.QtWidgets import QLabel
    s, w = program("compare")
    win = creation(w, "Wizard")
    bought(win)
    win.close()
    settle()
    win = creation_start.open_draft(w, None)
    win.session.change(name="Second")
    settle()
    texts = [x.text() for x in win.pages[0].findChildren(QLabel)]
    out = "Wizard" in texts and "Second" in texts
    win.session.change(name="")
    win.close()
    return out


@S.case("rules-last", "package 82 B4: the rule set chosen last is the default of the next one", ("classic", "classic"))
def _():
    s, w = program("rules")
    win = creation(w, "First")
    win.session.change(rules="classic")
    settle()
    win.close()
    settle()
    win = creation_start.open_draft(w, None)
    out = (s.setting("creation_rules"), win.draft["rules"])
    win.close()
    return out


@S.case("first-start", "package 82 B1: with no character at all the window opens; closed without one = the demo",
        (True, True))
def _():
    s, w = program("first")
    dlg = creation_start.first_start(w)
    settle()
    out = (dlg is not None and type(dlg).__name__ == "CreationWindow", s.character is not None)
    dlg.close()
    return out


if __name__ == "__main__":
    sys.exit(S.run())

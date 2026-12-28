"""Package 82: the player makes characters in the creation window with real clicks (QTest), at 1024 / 1366 / 1920,
dark and light; every step is checked (no small text, no small control, no cut word, no sideways scroll, no untranslated
key) and pictured. Not in run_all:

    python Wp_claude/tests/walkthrough/p82_creation.py [--shots]
"""
import os
import sys
import tempfile

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "core"))
import wp_tmp  # noqa: E402,F401  one place for the temporary folders

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
for p in (ROOT, os.path.join(ROOT, "Wp_claude", "tools"), os.path.join(ROOT, "Wp_claude", "tests", "characters")):
    sys.path.insert(0, p)
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)

from PySide6.QtCore import QEvent, Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QAbstractButton, QApplication, QLabel, QScrollArea  # noqa: E402

import ds_look_shots as look  # noqa: E402
from wp.app import creation_drafts as dr  # noqa: E402
from wp.app import creation_view as cv  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.ui import creation_start  # noqa: E402
from wp.ui import creation_widgets as cw  # noqa: E402
from wp.ui.shell_data import SHELL  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

QAPP = QApplication.instance() or QApplication([])
SHOTS = os.path.join(HERE, "..", "ui_shots")
SIZES = ((1024, 728), (1366, 728), (1920, 1040))
THEMES = ("dark", "light")
RULES = ("ranniag", "classic", "godbound")
ERRORS = []
FINDINGS = []


def _hook(kind, value, tb):
    import traceback
    traceback.print_exception(kind, value, tb)
    ERRORS.append(repr(value))


sys.excepthook = _hook


def settle(n=5):
    for _ in range(n):
        QAPP.processEvents()


class Player:
    def __init__(self, theme="dark", size=(1366, 728), scale=1.0, shots=False):
        for old in QAPP.topLevelWidgets():         # one program at a time: the windows of before (and their filters) go
            old.hide()
            old.deleteLater()
        QAPP.sendPostedEvents(None, QEvent.DeferredDelete)
        settle()
        self.tag = "%s_%d" % (theme, size[0])
        self.shots = shots
        base = tempfile.mkdtemp(prefix="wp_p82_")
        self.session = Session(os.path.join(base, "characters"), os.path.join(base, "settings"))
        self.main = MainWindow(self.session, quiet=True, system_dark=True)
        self.main.set_setting("language", "ru")
        self.main.set_setting("hints_off", True)
        self.main.set_setting("ui_scale", scale)
        self.main.choose_theme(theme)
        self.size = size
        self.win = None

    def open(self, draft=None):
        self.win = creation_start.new_character(self.main)
        self.win.resize(*self.size)
        self.win.show()
        self.win.activateWindow()
        settle()
        return self.win

    def button(self, focus, at=None):
        """The visible button with this focus key in the shown page."""
        root = at or self.win.pages[self.win.step]
        for b in root.findChildren(QAbstractButton):
            if b.isVisible() and b.property(cw.FOCUS) == focus:
                return b
        raise AssertionError("no button %r at step %d" % (focus, self.win.step))

    def click(self, widget):
        scroll = widget.parentWidget()
        while scroll is not None and not isinstance(scroll, QScrollArea):
            scroll = scroll.parentWidget()
        if scroll is not None:
            scroll.ensureWidgetVisible(widget)
            settle(2)
        assert widget.isEnabled(), "disabled: %r" % widget.text()
        QTest.mouseClick(widget, Qt.LeftButton)
        settle()

    def press(self, focus):
        self.click(self.button(focus))

    def step(self, n):
        self.click(self.win.buttons[n])

    def check(self, name):
        settle()
        root = self.win.preview.main if self.win.preview is not None else self.win
        found = {"small text": look.small_text(root), "small control": look.small_targets(root),
                 "cut": look.cut_texts(root)}
        if self.win.preview is None:
            page = self.win.pages[self.win.step]
            wide = [a for a in [page] + page.findChildren(QScrollArea)
                    if isinstance(a, QScrollArea) and a.horizontalScrollBar().maximum() > 0]
            nested = [a for a in page.findChildren(QScrollArea)
                      if a.isVisible() and a.verticalScrollBar().isVisible() and a is not getattr(page, "scroll", None)]
            found["sideways"] = [a.horizontalScrollBar().maximum() for a in wide]
            found["nested scroll"] = [type(a).__name__ for a in nested][1:]
        raw = [w.text() for w in root.findChildren(QLabel) + root.findChildren(QAbstractButton)
               if w.isVisible() and ("creation." in w.text() or "reason." in w.text() or "{" in w.text())]
        found["raw key"] = raw
        for key, items in found.items():
            if items:
                FINDINGS.append((self.tag, name, key, items[:4]))
        if self.shots:
            os.makedirs(SHOTS, exist_ok=True)
            self.win.grab().save(os.path.join(SHOTS, "p82_%s_%s.png" % (name, self.tag)))


def make_hero(p, rules, name):
    """A whole character: name, rule set, race (changed in the middle), class (changed), purchases, a refused one,
    preview and back, then "Create"."""
    win = p.open()
    page = win.pages[0]
    combo = next(c for c in page.findChildren(object) if getattr(c, "property", None) and c.property(cw.FOCUS) == "rules")
    combo.setCurrentIndex(combo.findData(rules))
    combo.activated.emit(combo.currentIndex())
    settle()
    field = win.pages[0].name_field
    field.setFocus()
    field.selectAll()
    QTest.keyClicks(field, name)
    QTest.keyClick(field, Qt.Key_Tab)
    settle()
    assert win.draft["name"] == name, win.draft["name"]
    p.check("1basics_" + rules)

    p.step(1)
    races = cv.races(p.win.session)
    mine = [r for r in races if r[2]] or list(races)
    p.press("race_" + mine[0][0])
    first_numbers = dict(p.win.seen)
    p.check("2race_" + rules)
    p.press("race_" + mine[-1][0])
    p.press("race_" + mine[0][0])
    assert p.win.seen == first_numbers, "the race changed and back gives other numbers"

    p.step(2)
    classes = cv.classes(p.win.session)
    p.press("class_" + classes[-1][0])
    p.press("class_" + classes[0][0])
    p.check("3class_" + rules)

    p.step(3)
    p.check("4training_" + rules)
    page = p.win.pages[3]
    p.press("add_body")
    p.check("4add_body_" + rules)
    p.press("offer0")
    assert p.win.session.character.training < p.win.draft["training"]
    p.press("ready")
    p.press("add_skills")
    p.check("4add_skills_" + rules)
    p.press("ready")
    p.check("4bought_" + rules)

    p.step(4)
    p.check("5history_" + rules)
    p.step(5)
    p.check("6things_" + rules)

    before = p.win.session.character
    p.click(p.win.preview_button)
    assert p.win.preview is not None
    p.check("7preview_" + rules)
    p.click(p.win.preview.back)
    assert p.win.preview is None and p.win.session.character is before

    p.main.answer_choice = p.win.answer_choice = "create"
    p.click(p.win.create_button)
    assert p.session.name == name, (p.session.name, p.win.messages[-2:])
    ch = p.session.character
    assert ch.training == 0 and [e.command for e in ch.log] == ["mark_created"], (ch.training, len(ch.log))
    assert not dr.drafts(p.session), "the draft stayed after Create"
    assert name in p.session.list_characters()


def drafts_story(p):
    """A draft is kept, listed, copied, deleted; it never shows among the characters."""
    win = p.open()
    win.session.change(name="Keeper")
    settle()
    win.close()
    settle()
    assert [d[1]["name"] for d in dr.drafts(p.session)] == ["Keeper"]
    assert "Keeper" not in p.session.list_characters()
    creation_start.new_character(p.main)
    ask = p.main.creation_ask
    ask.show()
    settle()
    if p.shots:
        ask.grab().save(os.path.join(SHOTS, "p82_drafts_%s.png" % p.tag))
    QTest.mouseClick(ask.copy_button, Qt.LeftButton)
    settle()
    assert len(dr.drafts(p.session)) == 2
    p.main.answer = True
    QTest.mouseClick(ask.delete_button, Qt.LeftButton)
    settle()
    assert len(dr.drafts(p.session)) == 1
    if p.main.creation is not None:
        p.main.creation.close()


def keyboard_story(p):
    """Ctrl+Up / Ctrl+Down walk the steps, Enter never creates, Esc leaves the preview."""
    win = p.open()
    win.session.change(name="Keys")
    settle()
    field = win.pages[0].name_field
    field.setFocus()
    QTest.keyClick(field, Qt.Key_Down, Qt.ControlModifier)
    settle()
    assert win.step == 1, "Ctrl+Down: step %d" % win.step
    QTest.keyClick(QAPP.focusWidget() or win, Qt.Key_Up, Qt.ControlModifier)
    settle()
    assert win.step == 0, "Ctrl+Up: step %d" % win.step
    field = win.pages[0].name_field
    field.setFocus()
    seen = []
    for _ in range(8):
        QTest.keyClick(QAPP.focusWidget() or win, Qt.Key_Tab)
        settle(2)
        seen.append(type(QAPP.focusWidget()).__name__)
    assert len(set(seen)) > 1, seen
    p.main.answer_choice = win.answer_choice = "create"
    for widget in (win.pages[0].name_field, win.create_button, win):
        widget.setFocus()
        QTest.keyClick(widget, Qt.Key_Return)
        QTest.keyClick(widget, Qt.Key_Enter)
        settle()
    assert "Keys" not in p.session.list_characters() and win.isVisible(), "Enter created the character"
    import time
    start = time.time()
    p.click(win.preview_button)
    spent = time.time() - start
    assert spent < 1.0, "the preview took %.2f s" % spent
    inside = QAPP.focusWidget()
    QTest.keyClick(inside or win.preview, Qt.Key_Escape)
    settle()
    assert win.preview is None and win.isVisible(), "Esc did not leave the preview"
    p.click(win.preview_button)
    tabs = win.preview.main
    tabs.setFocus()
    QTest.keyClick(tabs, Qt.Key_Escape)
    settle()
    assert win.preview is None and win.isVisible(), "Esc on the preview window did not leave it"
    win.session.change(name="")
    win.close()


def main(argv):
    shots = "--shots" in argv
    for theme in THEMES:
        for size in SIZES:
            for rules in (RULES if size[0] == 1366 else RULES[:1]):
                p = Player(theme, size, shots=shots)
                try:
                    make_hero(p, rules, "Hero %s %d" % (rules, size[0]))
                except Exception as e:             # noqa: BLE001 - reported, the walk goes on
                    import traceback
                    traceback.print_exc()
                    FINDINGS.append((p.tag, rules, "stopped", [repr(e)]))
                if p.main.creation is not None:
                    p.main.creation.close()
    drafts_story(Player("dark", (1366, 728), shots=shots))
    try:
        keyboard_story(Player("dark", (1366, 728)))
    except Exception as e:             # noqa: BLE001
        FINDINGS.append(("keyboard", "stopped", [repr(e)]))
    for scale in (s for s in SHELL["scales"] if float(s) != 1.0):
        for size in ((1024, 728), (1920, 1040)):
            p = Player("dark", size, scale=float(scale))
            p.tag = "scale%s_%d" % (scale, size[0])
            try:
                make_hero(p, RULES[0], "Scaled %d" % size[0])
            except Exception as e:         # noqa: BLE001
                FINDINGS.append((p.tag, "stopped", [repr(e)]))
            if p.main.creation is not None:
                p.main.creation.close()
    for line in FINDINGS:
        print(line)
    print("findings: %d, errors: %d" % (len(FINDINGS), len(ERRORS)))
    return 1 if FINDINGS or ERRORS else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

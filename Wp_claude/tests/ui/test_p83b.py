"""Package 83 A8: the abilities of a class written by hand in the creation window. The own class "Strazh" (d12, attack
1, Fortitude 2) with four abilities (a text; +1 AC; a resource 3 per long rest with a button; one from level 3): all
four stand on the tab "Class" of the made character; at level 2 the fourth does not count, at level 3 it does.
Run: python Wp_claude/tests/ui/test_p83b.py"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtCore import QEvent
    from PySide6.QtWidgets import QApplication, QPushButton
except ImportError:
    print("test_p83b: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from _runner import Suite  # noqa: E402

from wp.app import creation_view as cv  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.ui import creation_start  # noqa: E402
from wp.ui import creation_widgets as cw  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p83b")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p83b_")


def settle(n=4):
    for _ in range(n):
        QAPP.processEvents()
        QAPP.sendPostedEvents(None, QEvent.DeferredDelete)


def program(tag):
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


def button(win, focus):
    """The button of the creation window with this focus name."""
    found = [b for b in win.findChildren(QPushButton) if b.property(cw.FOCUS) == focus and not b.isHidden()]
    assert found, focus
    return found[-1]


def written(win, name, level=1, text="", more=None, focus="own_ability"):
    """The player's way: the button, the form, OK."""
    button(win, focus).click()
    settle()
    d = win.ability_dialog
    d.title.setText(name)
    d.level.setValue(level)
    d.text.setPlainText(text)
    if more is not None:
        d.more.button.setChecked(True)
        more(d)
    d.accept()
    settle()
    return d


def plus(target, value):
    def fill(d):
        dlg = d.effects.open()
        dlg.set_form(target=target, value=value)
        assert dlg.act("add").ok, dlg.message.text()
        dlg.accept()
    return fill


def spark(d):
    d.mode.setCurrentIndex(d.mode.findData("active"))
    d.resource_name.setText("Iskra")
    d.resource_max.setText("3")
    d.price.setCurrentIndex(d.price.findData("resource"))


def guard(tag, level=2):
    """The window with the class "Strazh" and its four abilities: (session, window, creation window)."""
    s, w = program(tag)
    win = creation_start.new_character(w)
    win.show()
    settle()
    win.session.change(name="Strazh " + tag, level=level)
    win.session.set_race(cv.races(win.session)[0][0])
    win.session.set_class("own_class", {"name": "Strazh", "hit_die": 12, "bab": 1, "fort": 2})
    win.go(2)
    settle()
    written(win, "Vow", text="Never steps back")
    written(win, "Shield", more=plus("ac", "1"))
    written(win, "Sparks", more=spark)
    written(win, "Wall", level=3, more=plus("ac", "2"))
    return s, w, win


def create(w, win):
    w.answer_choice = win.answer_choice = "create"
    win.create()
    settle()
    assert w.session.character is not None, win.messages


@S.case("rows", "A8: four rows on the card, the fourth says from level 3; the draft holds four choices of the class",
        (4, ["class:own_class"] * 4, True))
def _():
    s, w, win = guard("rows")
    steps = win.session.steps("add_own_ability")
    from wp.i18n import i18n
    late = i18n.t("creation.from_level", "ru", level=3)
    texts = [x.text() for x in win.findChildren(type(cw.label()))]
    return len(steps), [x["of"] for x in steps], any("Wall" in t and late in t for t in texts)


@S.case("made", "A8: the made character: four abilities, the resource Iskra 3, AC +1 at level 2, +3 at level 3",
        (["Vow", "Shield", "Sparks", "Wall"], (3, 3), 1, 3))
def _():
    s, w, win = guard("made")
    create(w, win)
    ch = s.character
    names = [f.title for f in ch.feats if f.source == "own"]
    pool = next(p for p in ch.pools if p.name == "Iskra")
    have = (pool.current, int(pool.max))
    ac = lambda: s.view("defense")["modes"]["front"]       # noqa: E731
    low = ac()
    assert s.dispatch("edit_sheet", level=3).ok
    high = ac()
    for f in [f for f in s.character.feats if f.title in ("Shield", "Wall")]:
        assert s.dispatch("remove_feat", fid=f.fid).ok
    return names, have, low - ac(), high - ac()


@S.case("button", "A8: the button of the ability pays 1 Iskra", (True, 2))
def _():
    s, w, win = guard("button")
    create(w, win)
    f = next(f for f in s.character.feats if f.title == "Sparks")
    r = s.dispatch("use_active", fid=f.fid, aid=f.fid)
    return r.ok, next(p for p in s.character.pools if p.name == "Iskra").current


@S.case("level_gate", "A8: below its level the button of an ability is refused, at the level it works",
        ("ability_level", True))
def _():
    s, w, win = guard("gate")

    def active(d):
        d.mode.setCurrentIndex(d.mode.findData("active"))

    written(win, "Late", level=3, more=active)
    create(w, win)
    f = next(f for f in s.character.feats if f.title == "Late")
    low = s.dispatch("use_active", fid=f.fid, aid=f.fid)
    s.dispatch("edit_sheet", level=3)
    return low.reason, s.dispatch("use_active", fid=f.fid, aid=f.fid).ok


@S.case("tab", "A8: the tab Class lists all four under their levels with the source of the class",
        (["1", "1", "1"], True, True))
def _():
    s, w, win = guard("tab")
    create(w, win)
    w.blocks["tabs"].show_tab("class")
    settle()
    page = w.blocks["tabs"].tab_page("class")
    t = page.table
    levels = [t.item(r, 1).text() for r in range(t.rowCount())]
    sources = {t.item(r, 2).text() for r in range(t.rowCount())}
    from wp.i18n import i18n
    return (levels[:3], levels[3] == i18n.t("class_tab.from_level", "ru", level=3),
            sources == {i18n.t("class_tab.from_class", "ru", name="Strazh")})


@S.case("class_change", "A8: after a change of the class the abilities stay in the draft, marked, and are not applied",
        (4, "creation_other_class", 0))
def _():
    s, w, win = guard("change")
    win.session.set_class(cv.classes(win.session)[0][0], {})
    settle()
    steps = win.session.steps("add_own_ability")
    return (len(steps), win.session.result(steps[0]["key"]).reason,
            len([f for f in win.session.character.feats if f.source == "own"]))


@S.case("tile", "A8: step 4, the abilities tile: Own entry writes an ability of the class", ("class:own_class", 5))
def _():
    s, w, win = guard("tile")
    win.go(3)
    settle()
    win.pages[3].open_add("abilities")
    settle()
    written(win, "Fifth", focus="own_entry")
    steps = win.session.steps("add_own_ability")
    from wp.app import creation_rows as rows
    listed = [r.name for r in rows.rows(win.tr, win.session, "abilities")]
    assert "Fifth" in listed and "Shield" in listed, listed
    return steps[-1]["of"], len(steps)


@S.case("edit", "A8: change and remove on the card", ("Oath", 3))
def _():
    s, w, win = guard("edit")
    steps = win.session.steps("add_own_ability")
    button(win, "own_change_%d" % steps[0]["key"]).click()
    settle()
    d = win.ability_dialog
    d.title.setText("Oath")
    d.accept()
    settle()
    first = win.session.steps("add_own_ability")[0]["params"]["title"]
    button(win, "own_remove_%d" % steps[3]["key"]).click()
    settle()
    return first, len(win.session.steps("add_own_ability"))


@S.case("literacy", "A11: Literacy is offered in Ranniag only (catalog list, step 4); who has it keeps it",
        ((True, True), (True, False), (False, False)))
def _():
    from wp.app import creation_rows as rows
    from wp.app import ui_data
    from wp.i18n import i18n

    def offered(win):
        listed = any(r.id == "gramotnost" for r in ui_data.catalog_index(win.session, kind="feats")["rows"])
        row = any(r.name == i18n.t("creation.literacy", "ru") for r in rows.rows(win.tr, win.session, "languages"))
        return listed, row

    def begin(rules):
        s, w = program("letters_" + rules)
        win = creation_start.new_character(w)
        win.show()
        settle()
        win.session.change(name="L", rules=rules)
        settle()
        return win

    win = begin("ranniag")
    there = offered(win)
    assert win.session.dispatch("catalog_add", **ui_data.take_params(win.session, "feats", "gramotnost")).ok
    win.session.change(rules="classic")
    settle()
    has = any(f.fid == "gramotnost" for f in win.session.character.feats)
    kept = (has, offered(win)[0])
    return there, kept, offered(begin("classic"))


if __name__ == "__main__":
    sys.exit(S.run())

"""Package 76 B: the editor of the Lite pages (wp/ui/lite_pages.py) and the panels the player can put on a page
(wp/ui/lite_panels.py), through the window (ARCH/surfaces.md "Lite")."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))

from _runner import Suite  # noqa: E402
from _p75_kit import SCREEN, SHOTS, click, drag, lite, press_key, ru, settle, shot  # noqa: E402

from PySide6.QtCore import QRect  # noqa: E402
from PySide6.QtWidgets import QLabel, QPushButton  # noqa: E402

from wp.app import lite_data as ld  # noqa: E402
from wp.ui import key_edit  # noqa: E402

S = Suite("test_p76b")


def editor(s, m, on=True):
    if on:
        s.set_editor_mode(True)
        settle()
    dlg = m.editor_pages()
    dlg.resize(900, 640)
    dlg.show()
    settle()
    return dlg


def panels(s, pid):
    return list(next(p for p in ld.pages(s) if p["id"] == pid)["panels"])


@S.case("locked", "outside the editor mode the page editor shows the pages and changes nothing; its button switches the mode on",
        (False, None, True))
def _():
    s, w, m = lite("locked")
    dlg = editor(s, m, on=False)
    can, r = dlg.buttons["add"].isEnabled(), dlg.press("remove")
    click(dlg.unlock)
    return can, r, dlg.buttons["add"].isEnabled()


@S.case("new-page", "\"Add\": a page with a name; attacks and the spells put on it; F6 becomes its key and opens it from any program; "
        "another start shows the same page", (("quick", "attacks", "spells"), "F6", True, True, True))
def _():
    s, w, m = lite("newpage")
    dlg = editor(s, m)
    w.answer_text = "Magic"
    click(dlg.buttons["add"])
    pid = dlg.pid
    for kind in ("attacks", "spells"):
        dlg.kinds.setCurrentIndex(dlg.kinds.findData(kind))
        click(dlg.put)
    row = dlg.key_row
    click(row.buttons["change"])
    row.edit.setKeySequence(key_edit.to_qt("F6"))
    row.edit.done()
    dlg.grab().save(os.path.join(SHOTS, "lite2_editor_dark.png"))
    s.set_editor_mode(False)
    works = press_key(m, "F6") and m.lite.now == pid
    names = "Magic" in m.lite.bar.pages[pid].text()
    shot(m.lite, "lite2_own_page_dark")
    m.leave()
    m.enter()
    return tuple(panels(s, pid)), row.key.text(), works, names, set(m.lite.shown()) == {"bar", "quick", "attacks", "spells"}


@S.case("order", "Up, Down, \"Take off\", the numbers of the place, \"By itself\"; the page to the left, renamed, removed", (
    ["fight", "life", "statuses", "attacks", "defense", "quick"], [500, 100, 320, 0], True, ["skills", "combat", "doll", "spells"], "Boj!",
    ["skills", "doll", "spells"]))
def _():
    s, w, m = lite("order")
    dlg = editor(s, m)
    dlg.panels.setCurrentRow(1)
    click(dlg.buttons["up"])
    order = panels(s, "combat")
    for k, v in zip("xywh", (500, 100, 320, 0)):
        dlg.boxes[k].setValue(v)
    dlg.boxes["h"].editingFinished.emit()
    at = list(s.profile("lite")["plates"]["combat/fight"])
    click(dlg.buttons["place_reset"])
    gone = "combat/fight" not in s.profile("lite")["plates"]
    click(dlg.buttons["right"])
    pages = [p["id"] for p in ld.pages(s)]
    w.answer_text = "Boj!"
    click(dlg.buttons["rename"])
    name = dlg.page()["name"]
    click(dlg.buttons["remove"])
    return order, at, gone, pages, name, [p["id"] for p in ld.pages(s)]


@S.case("on-the-plates", "the editor mode in Lite itself: \"+ Panel\" lists what is not on the page, a click puts it there, the cross of "
        "a plate takes it off; the page keeps it", (False, True, True, ["life", "fight", "statuses", "attacks", "quick", "reminders"]))
def _():
    s, w, m = lite("plates")
    lt = m.lite
    before = lt.bar.add.isVisible()
    s.set_editor_mode(True)
    settle()
    acts = lt.bar.open_kinds()
    offered = "reminders" in acts and "attacks" not in acts
    acts["reminders"].trigger()
    settle()
    shown = lt.plates["reminders"].isVisible()
    shot(lt, "lite2_editing_dark")
    click(lt.plates["defense"].cross)
    s.set_editor_mode(False)
    m.leave()
    m.enter()
    return before, offered, shown, panels(s, "combat")


@S.case("attacks", "the attacks of Lite are the rows of the combat block: the same names and numbers, the AC "
        "the same words; the round and the squares are not shown twice", (True, True, True, False))
def _():
    s, w, m = lite("attacks", enter=False)
    full, ac = w.blocks["combat"], w.blocks["ac_block"]
    settle()

    def words(b, *kinds):
        return [x.text() for k in kinds for x in b.findChildren(k) if x.isVisible() and x.text()]
    rows, acs = words(full.attack_list, QLabel, QPushButton), words(ac, QLabel, QPushButton)
    m.enter()
    m.lite.fixed = QRect(0, 0, *SCREEN)
    m.lite.place()
    settle()
    a, d = m.lite.plates["attacks"].block, m.lite.plates["defense"].block
    lite_ac = words(d, QLabel, QPushButton)
    return (len(rows) > 2 and words(a.attack_list, QLabel, QPushButton) == rows,
            any(c.isdigit() for x in acs for c in x) and all(x in lite_ac for x in acs), isinstance(a, type(full)), a.round.isVisible())


@S.case("attacks-height", "the editor mode on and off, a command: the plate of the attacks keeps the height of its rows (it fell to its "
        "title)", (True, True))
def _():
    s, w, m = lite("height")
    lt = m.lite
    before = lt.placed["attacks"].height()
    s.set_editor_mode(True)
    s.set_editor_mode(False)
    settle()
    edited = lt.placed["attacks"].height()
    s.dispatch("start_combat")
    return before > 60 and edited == before, lt.placed["attacks"].height() == before


@S.case("every-kind", "every kind of panel can stand on a page: it is built, has a name of its own and stays inside the screen",
        (len(ld.KINDS), len(ld.KINDS), []))
def _():
    s, w, m = lite("kinds")
    lt, names, out = m.lite, set(), []
    for kind in ld.KINDS:
        assert s.settings("lite_panels", pid="combat", panels=[kind]).ok
        settle()
        names.add(ld.kind_name(w.tr, kind))
        if not lt.plates[kind].isVisible() or not QRect(0, 0, *SCREEN).contains(lt.placed[kind]):
            out.append(kind)
    return len(ld.KINDS), len(names), out


@S.case("own-place", "the same panel on two pages has two places; the quick access panel one for all", ((700, 40), False, True))
def _():
    s, w, m = lite("ownplace")
    lt = m.lite
    s.settings("lite_panels", pid="skills", panels=["skills", "life", "quick"])
    s.set_editor_mode(True)
    settle()
    for kind in ("life", "quick"):
        p = lt.plates[kind]
        drag(p.head, 700 - p.x(), 40 - p.y() if kind == "life" else 0)
    moved = lt.plates["life"].pos().toTuple()
    quick = lt.plates["quick"].x()
    press_key(m, "F3")
    return moved, lt.plates["life"].pos().toTuple() == moved, lt.plates["quick"].x() == quick


@S.case("no-page", "something needs a panel that stands on no page: the message line names it", (False, True))
def _():
    s, w, m = lite("nopage")
    s.settings("lite_page_remove", pid="doll")
    return m.lite.show_kind("doll"), ru("tab.doll") in m.lite.bar.message.text()


sys.exit(S.run())

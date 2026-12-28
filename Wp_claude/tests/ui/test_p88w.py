"""Package 88 through the window: the pace beside the movements (window, Lite, a cell), the card with the modes, the button after an attack that
pays, the enemy by its chip, a word of the player as the enemy, the free choices on the class tab.
Run: python Wp_claude/tests/ui/test_p88w.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "core"), os.path.join(HERE, "..", "model")]
import _p74_kit as kit  # noqa: E402
from _runner import Suite  # noqa: E402
import old_rolls  # noqa: E402,F401  the exact lines of the old look
import test_p88c as c  # noqa: E402
from test_p79be import attack_list, strong, weapon, widgets  # noqa: E402

from wp.app import quick_cells as qc  # noqa: E402
from wp.app import strikes as st  # noqa: E402
from wp.ui import dialogs, lite_mode, quick_run  # noqa: E402
from wp.ui import run_action as act  # noqa: E402
from PySide6.QtWidgets import QWidget  # noqa: E402

S = Suite("test_p88w")


def skaut(level=5):
    return c.draft("skaut", level)


def ranger(level=1):
    d = c.draft("reindzher", level, training=1000)
    c.prof(d)
    return d


def world(tag, d, fight=True):
    s, w = strong(tag)
    s.new("Hero " + tag, c.replace(d.character, balance_bonus=20, balance_current=20))
    it = weapon(s, w, "Saw", damage_medium="2d6")
    w.set_setting("roll_damage_way", "apart")
    if fight:
        assert s.dispatch("start_combat").ok
    show(w)
    return s, w, it


def show(w):
    w.character_changed()
    kit.settle()


def pool(s, pid):
    return next((p.current for p in s.character.pools if p.pid == pid), None)


def tab(w):
    page = w.blocks["tabs"].tab_page("class")
    page.show_data(page._tr, page.session)
    kit.settle()
    return page


@S.case("gauge", "the pace beside the movements: a movement 1 / 6, its menu: +1, empty, the tick of a cause off: a movement adds nothing; no "
        "gauge for another hero", ("1 / 6", 2, 0, 0, True))
def _():
    s, w, _it = world("gauge", skaut())
    block = w.blocks["combat"]
    block.buttons["move"].click()
    kit.settle()
    words = block.gauge.text().split(": ")[1]
    acts = block.open_gauge()
    acts["skaut_pace:+"].trigger()
    two = pool(s, "skaut_pace")
    block.open_gauge()["skaut_pace:zero"].trigger()
    none = pool(s, "skaut_pace")
    block.open_gauge()["skaut_pace:rule:moved"].trigger()
    s.dispatch("move")
    off = pool(s, "skaut_pace")
    s2, w2, _i = world("gauge2", ranger())
    return words, two, none, off, w2.blocks["combat"].gauge.isHidden()


@S.case("spend row", "what is paid from the pace stands in a row: 5 of level 5 (the four of the pace, the haste), grey without points; "
        "the rush pays 1; another hero has no row", (5, False, True, False, 0, True, 0))
def _():
    s, w, _it = world("row", skaut())
    block = w.blocks["combat"]
    n, first = len(block.spenders), block.spenders["impulse"].isEnabled()
    s.dispatch("move")
    show(w)
    can, dear = block.spenders["impulse"].isEnabled(), block.spenders["haste"].isEnabled()
    block.spenders["impulse"].click()
    kit.settle()
    on = any(x.sid == "skaut_impulse" and x.active for x in s.character.statuses)
    left = pool(s, "skaut_pace")
    s2, w2, _i = world("row2", ranger())
    return n, first, can, dear, left, on, len(w2.blocks["combat"].spenders)


@S.case("free tick", "the right button on the extra damage of the scout: the tick \"free attacks\", on by default, off = remembered", (True, True, False))
def _():
    s, w, _it = world("tick", skaut())
    block = w.blocks["statuses"]
    acts = lambda: next(b for b in block.findChildren(QWidget) if getattr(getattr(b, "it", None), "key", "") == "skaut_pressing").menu().acts
    a = acts()["free"].isChecked()
    acts()["free"].trigger()
    kit.settle()
    st_ = next(x for x in s.character.statuses if x.sid == "skaut_pressing")
    return a, bool(st_.strike.get("not_free")), acts()["free"].isChecked()


@S.case("until", "a status of this round says so, not \"until the end of the combat\"", ("statuses.this_round", ()))
def _():
    from wp.app import status_end as se
    s, w, _it = world("until", skaut())
    s.dispatch("move")
    s.dispatch("use_active", fid="skaut_pace", aid="impulse")
    return se.entry_text(next(e for e in s.view("statuses")["container"].entries if e.eid == "skaut_impulse"))


@S.case("place", "a +1 low on the class tab: the page stays where it was scrolled to", (True, True))
def _():
    from PySide6.QtTest import QTest
    s, w, _it = world("place", ranger())
    w.blocks["tabs"].select("class")
    kit.settle()
    bar = w.blocks["tabs"].areas["class"].verticalScrollBar()
    bar.setValue(bar.maximum())
    was = bar.value()
    for _i in range(2):
        assert s.dispatch("adjust_value", resource="pool:reind_foe_narrow", delta=1).ok
        QTest.qWait(120)
    return was > 50, abs(bar.value() - was) < 5


@S.case("once", "what the pace pays stands in the reminders out of a combat; in a combat only in the combat block", (5, 0, 5))
def _():
    s, w, _it = world("once", skaut(), fight=False)
    paid = {("skaut_pace", x) for x in ("dash", "impulse", "reaction", "adapt")} | {("skaut_haste", "haste")}
    here = lambda: len(paid & set(w.blocks["reminders"].active_buttons))
    before = here()
    s.dispatch("start_combat")
    show(w)
    return before, here(), len(w.blocks["combat"].spenders)


@S.case("cell", "a cell of the pace: +1, then the number 1 in the corner, minus, the second minus is grey", (1, "1", 0, True))
def _():
    s, w, _it = world("cell", skaut())
    ids = [r[0] for r in qc.choices(s, w.tr, qc.POOL)]
    assert ids == ["skaut_pace:+", "skaut_pace:-", "skaut_pace:zero"], ids
    plus, minus = ({"kind": qc.POOL, "id": i, "name": ""} for i in ids[:2])
    host = w.blocks["quick_access"].panel
    quick_run.press(host, 0, plus)
    one, count = pool(s, "skaut_pace"), qc.state(s, w.tr, "ru", minus).count
    quick_run.press(host, 0, minus)
    return one, count, pool(s, "skaut_pace"), qc.state(s, w.tr, "ru", minus).dim


@S.case("lite", "the pace and the row of what it pays stand in Lite too, once", (1, 1))
def _():
    s, w, _it = world("lite", skaut())
    mode = lite_mode.of(w)
    mode.enter()
    kit.settle()
    from PySide6.QtWidgets import QPushButton
    word = w.blocks["combat"].spenders["dash"].text()
    seen = [b.text() for b in mode.lite.findChildren(QPushButton) if b.isVisible()]
    got = sum(x.endswith("0 / 6") for x in seen), seen.count(word)
    mode.leave()
    return got


@S.case("card", "the card: five modes; clash is chosen, its mark, one charge; the attack: the roll again pays 1 and throws the same roll; no charge = "
        "refused; without the mode no such button", (5, True, 1, 0, True, False, 0))
def _():
    s, w, it = world("card", ranger())
    page = tab(w)
    modes = [k for k in page.card.buttons if k.startswith("mode:")]
    page.card.buttons["mode:clash"].click()
    kit.settle()
    page = tab(w)
    marked, one = page.card.buttons["mode:clash"].text().startswith("\u2713"), pool(s, "reind_charges")
    widgets(w, it)["button"].click()
    kit.settle()
    first = w.clipboard.text.split("\n")[0]
    strip = attack_list(w).widgets[("strip", "")]
    key = next(k for k in strip if k.startswith("after:") and k.endswith("again"))
    strip[key].click()
    kit.settle()
    same = w.clipboard.text.split("\n")[0].split(" ")[1] == first.split(" ")[1]
    left = pool(s, "reind_charges")
    again = s.dispatch("after_attack", where="feat:reind_focus", aid="again", lid=st.last(w.tr, s).lid).ok
    s.dispatch("use_active", fid="reind_focus", aid="hold")
    return len(modes), marked, one, left, same, again, len([b for b in st.after_buttons(s, st.last(w.tr, s)) if b["where"] == "feat:reind_focus"])


@S.case("chip", "the enemy switched on in the list of statuses is the press of its button: +2 charges once a combat, one line each", (True, 3, False, 3))
def _():
    s, w, _it = world("chip", ranger())
    s.dispatch("use_active", fid="reind_focus", aid="clash")
    foe = lambda: next(x for x in s.character.statuses if x.sid == "reind_foe")
    flip = lambda: act.switch_status(w, w.blocks["combat"].run, "reind_foe", foe().name, foe().active, foe().duration, foe().full_ticks)
    flip()
    a, b = foe().active, pool(s, "reind_charges")
    flip()
    off = foe().active
    flip()
    return a, b, off, pool(s, "reind_charges")


@S.case("free rows", "the class tab of a hero without a family shows the three free choices of the professionalism; armor is chosen there", (True, 3, 2, "light"))
def _():
    from PySide6.QtWidgets import QComboBox
    from wp.app import template_data as td
    from wp.model import grades
    s, w, _it = world("rows", ranger(), fight=False)
    page = tab(w)
    before, seen = len(td.missing(s)), not page.templates.isHidden()
    box = next(b for b in page.templates.findChildren(QComboBox) if b.findData("armor") >= 0)
    box.setCurrentIndex(box.findData("armor"))
    box.activated.emit(box.currentIndex())
    kit.settle(8)
    return seen, before, len(td.missing(s)), grades.armor(s.character)


@S.case("bond", "the class tab: nobody; \"Make the bond\" offers the samples and an own animal; the wolf comes; its card is opened; the end", (
    True, True, "reind_bond", True, ""))
def _():
    s, w, _it = world("bond", ranger(), fight=False)
    page = tab(w)
    alone = list(page.bonds.buttons) == ["make"]
    acts = page.bonds.pick("reind_bond")
    offered = "own" in acts and "template:sample_wolf" in acts
    acts["template:sample_wolf"].trigger()
    kit.settle()
    page = tab(w)
    first = s.character.creatures[-1].bond
    page.bonds.buttons["open"].click()
    kit.settle()
    page = tab(w)
    whole = {"make", "open", "end"} == set(page.bonds.buttons)
    page.bonds.buttons["end"].click()
    kit.settle()
    return alone, offered, first, whole, s.character.creatures[-1].bond


@S.case("own word", "the enemy: a line of the list or the player's own word; its button carries the name", (True, "Cult", True))
def _():
    s, w, _it = world("own", ranger())
    dlg = dialogs.open_choices(w, "reind_foe")
    combo = dlg.combos["reind_foe"]
    free = combo.isEditable()
    combo.setEditText("Cult")
    dialogs.apply_choices(w, dlg)
    f = next(f for f in s.character.feats if f.fid == "reind_foe")
    return free, f.choice, f.actives[0].name.endswith(": Cult")


if __name__ == "__main__":
    sys.exit(S.run())

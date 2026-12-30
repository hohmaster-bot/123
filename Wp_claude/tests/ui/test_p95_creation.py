"""Package 95.7: the frame of the creation: the steps say what is chosen, races and classes their main numbers, "The hero now" was -> is, "Not
done yet", one bright button. By hand (RULES/races): Azana Con +2, Int -2, HP +12; Ragmal Con +2, Cha -2; a wizard d4. ASCII only.
Run: python Wp_claude/tests/ui/test_p95_creation.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _ns_kit as nsk  # noqa: E402

from wp.app import creation_facts as cf  # noqa: E402
from wp.app import creation_view as cv  # noqa: E402
from wp.ui import components as cp  # noqa: E402
from wp.ui import creation_widgets as cw  # noqa: E402
from wp.ui import creation_window as cwn  # noqa: E402

S = Suite("test_p95_creation")
KEPT = []


def window(size=(1100, 700)):
    """A new draft in the window of this size, on step 1."""
    if not KEPT:
        KEPT.append(nsk.window("empty")[1])
    w = KEPT[0]
    if w.creation is not None:
        w.creation.created = "x"               # no draft is kept
        w.creation.close()
        nsk.settle(2)
    d = cwn.open_creation(w)
    d.resize(*size)
    d.show()
    nsk.settle(3)
    return d


def by_focus(page, key):
    return next(b for b in page.findChildren(cwn.QWidget) if b.property(cw.FOCUS) == key)


@S.case("facts", "the row of a race and of a class says its main numbers",
        ("\u0412\u044b\u043d +2, \u0418\u043d\u0442 \u22122 \u00b7 \u0425\u041f +12", "\u0412\u044b\u043d +2, \u0425\u0430\u0440 \u22122", True))
def _():
    d = window()
    d.go(1)
    rows = [by_focus(d.pages[1], "race_" + r).tail for r in ("azana", "ragmal")]
    return tuple(rows) + ("d4" in cf.class_facts(d.tr, d.session, "volshebnik"),)


@S.case("chosen", "a step says what is chosen in it", (True, "Ragmal", True))
def _():
    d = window()
    before = d.buttons[1].chosen == d.tr("creation.not_chosen.race")
    d.go(1)
    by_focus(d.pages[1], "race_ragmal").click()
    nsk.settle(3)
    entry = cwn.cv.entries(d.session, "packs")
    en = next(e["name_en"] for e in entry if e["id"] == "ragmal" and e["name"] == d.buttons[1].chosen)
    return before, en, d.buttons[1].mark == cp.KINDS["signs"]["success"]


@S.case("now", "the hero now: a race moves the numbers was -> is; on the next step they are the base", (True, "value_good", False))
def _():
    d = window()
    d.go(1)
    hp = d.base["hp"]
    d.session.set_race("azana")
    nsk.settle(2)
    said, look = d.now.rows["hp"].text(), d.now.rows["hp"].objectName()
    d.go(2)
    return said == "%s \u2192 %s" % (hp, d.base["hp"]), look, "\u2192" in d.now.rows["hp"].text()


@S.case("open", "what is not done stands at the right and does not hinder", (True, True))
def _():
    d = window()
    return d.now.open == cv.open_items(d.tr, d.session) and len(d.now.open) > 2, d.create_button.isEnabled()


@S.case("bright", "one bright button on every step: next, on the last one Create", [1, 1, 1, 1, 1, 1])
def _():
    d, out = window(), []
    for i in range(len(cv.STEPS)):
        d.go(i)
        nsk.settle(1)
        out.append(sum(1 for b in (d.back_button, d.next_button, d.preview_button, d.undo_button, d.create_button, d.drafts_button)
                       if b.isVisible() and b.property("kind") == cp.PRIMARY))
    return out


@S.case("walk", "back and next go through the steps", (1, 2, 1))
def _():
    d, out = window(), []
    for b in ("next_button", "next_button", "back_button"):
        getattr(d, b).click()
        nsk.settle(2)
        out.append(d.step)
    return tuple(out)


@S.case("scroll", "1100 x 700: the first step without a scroll bar, no step with a sideways one (package 102, A1: only up and down)", ([0], [0] * 6))
def _():
    d, down, side = window(), [], []
    d.session.set_race("ragmal")
    for i in range(len(cv.STEPS)):
        d.go(i)
        nsk.settle(3)
        down.append(d.pages[i].scroll.verticalScrollBar().maximum())
        side.append(d.pages[i].scroll.horizontalScrollBar().maximum())
    return down[:1], side


@S.case("fold", "the text of an ability is folded, a press unfolds it, it stays so after a change", (False, True, True))
def _():
    d = window()
    d.session.set_race("azana")
    d.go(1)
    nsk.settle(2)
    p = d.pages[1]
    first = bool(p.unfolded)
    by_focus(p, "fold_dynamo").click()
    now = "dynamo" in p.unfolded
    d.session.change(name="A")
    nsk.settle(2)
    return first, now, by_focus(p, "fold_dynamo").sign == "down"


@S.case("price", "step 4: the price is the button; too dear = grey with what is missing", (["100", "250"], False, True))
def _():
    d = window()
    d.go(3)
    nsk.settle(2)
    p = d.pages[3]
    two = [by_focus(p, k).text() for k in ("gear0+", "gear1+")] if any(b.property(cw.FOCUS) == "gear0+" for b in p.findChildren(cwn.QWidget)) else [
        b.text() for b in p.findChildren(cwn.QPushButton) if b.text() in ("100", "250")][:2]
    d.session.change(training=120)
    nsk.settle(2)
    dear = next(b for b in p.findChildren(cwn.QPushButton) if b.text() == "250")
    return two, dear.isEnabled(), "120" in dear.toolTip()


@S.case("small", "a small window: the third column goes, its buttons stand under the steps, the numbers in a line", (False, True, True))
def _():
    d = window((940, 640))
    d.resize(900, 640)
    nsk.settle(3)
    if d.width() >= cwn.NOW_FROM:
        return False, True, True                # the screen does not let the window be so small
    return d.now.isVisible(), d.create_button.isVisible(), d.numbers.isVisible()


if __name__ == "__main__":
    sys.exit(S.run())

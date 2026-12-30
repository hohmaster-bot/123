"""Package 102 (queue task 84, A): the creation of a hero after the owner tried it. ASCII only.
Run: python Wp_claude/tests/ui/test_p102_creation.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import _ns_kit as nsk  # noqa: E402
from PySide6.QtWidgets import QLabel, QPushButton, QSpinBox, QWidget  # noqa: E402

from wp.app import creation_view as cv  # noqa: E402
from wp.ui import creation_choice as cc  # noqa: E402
from wp.ui import creation_start  # noqa: E402
from wp.ui import creation_widgets as cw  # noqa: E402

S = Suite("test_p102_creation")
KEPT = []


def window(race="ragmal", cls="volshebnik", size=(1920, 1080), scale=1.15):
    if KEPT:
        KEPT.pop().close()
    s, w = nsk.window("empty", size, scale)
    d = creation_start.open_draft(w, None)
    KEPT.append(d)
    d.session.change(name="Test")
    if race:
        d.session.set_race(race)
    if cls:
        d.session.set_class(cls)
    d.resize(int(size[0] * 0.9), int((size[1] - 40) * 0.9))
    d.show()
    nsk.settle(2)
    return d


def by(d, focus):
    return next((x for x in d.pages[d.step].findChildren(QWidget) if x.property(cw.FOCUS) == focus and not x.isHidden()), None)


def press(d, focus):
    by(d, focus).click()
    nsk.settle(3)


def texts(d):
    return [x.text() for x in d.pages[d.step].findChildren(QLabel) if x.isVisibleTo(d)]


def taken(d, group):
    return [o[0] for g in cv.class_groups(d.session, "volshebnik") if g[0] == group for o in g[2] if o[4]]


@S.case("one-of", "A5: one bond with a creature of three: another option takes its place, never '3 of 1'; all abilities of the option come at once; "
        "no gift button at a free choice; the way on is dark while something is open",
        (["volsh_familiar"], 4, ["volsh_muse"], 0, "", "primary"))
def _():
    d = window()
    d.go(2)
    nsk.settle(2)
    press(d, "open_volshebnik_bond_creature")
    press(d, "option_volsh_familiar")
    first = taken(d, "volshebnik_bond_creature")
    n = sum(1 for f in d.session.character.feats if f.group == "volshebnik_bond_creature")
    press(d, "option_volsh_muse")
    press(d, "option_volsh_muse")
    second = taken(d, "volshebnik_bond_creature")
    gifts = sum(1 for b in d.pages[2].findChildren(QPushButton) if b.property("gift"))
    dark = d.next_button.property("kind") or ""
    for g, _n, options in cv.class_groups(d.session, "volshebnik"):
        if not any(o[4] for o in options):
            d.pages[2].toggle("volshebnik", g, options[1][0], False, True)
    for fid, q in d.pages[2].questions().items():
        d.session.dispatch("set_ability_choice", fid=fid, value=q[4][0][0])
    nsk.settle(3)
    return first, n, second, gifts, dark, d.next_button.property("kind")


@S.case("full", "A5: three secrets of an Apostate at level 1: the fourth is not taken and the window says why", (3, True))
def _():
    d = window(cls="otstupnik")
    d.go(2)
    nsk.settle(2)
    group = next(g for g in cv.class_groups(d.session, "otstupnik") if g[0] == "otstupnik_secret")
    for o in [o for o in group[2] if not o[2]][:4]:
        press(d, "option_" + o[0])
    now = next(g for g in cv.class_groups(d.session, "otstupnik") if g[0] == "otstupnik_secret")
    return sum(1 for o in now[2] if o[4]), bool(d.messages)


@S.case("folded", "A4: the chosen class and race are one row with 'Change'; it opens the list, a press on a class folds it again",
        ((1, None), True, (1, "skaut")))
def _():
    d = window()
    d.go(2)
    nsk.settle(2)
    rows = lambda: len([x for x in d.pages[2].findChildren(cc.Folded) if x.what.full == d.tr("creation.steps.class") and not x.isHidden()])      # noqa: E731
    first = rows(), by(d, "class_skaut")
    press(d, "change")
    there = by(d, "class_skaut") is not None
    press(d, "class_skaut")
    return first, there, (rows(), d.draft["class"]["id"])


@S.case("numbers", "A3: a Ranger shows BAB +1, Fort +2, Ref +2, Will +0 as text: no field for a number on the step; an own class has words to choose from",
        (["+1", "+2", "+2", "+0"], 0, 0, (True, "good")))
def _():
    d = window(cls="reindzher")
    d.go(2)
    nsk.settle(2)
    page = d.pages[2]
    shown, fields = [v for _n, v in page.numbers({})][:4], len(page.findChildren(QSpinBox))
    d.session.set_class("own_class", {"name": "Mine", "hit_die": 8})
    nsk.settle(2)
    box = page.growth.boxes["fort"]
    box.setCurrentIndex(box.findData("good"))
    box.activated.emit(box.currentIndex())
    nsk.settle(2)
    ci = d.session.character.class_info
    return shown, fields, len(page.findChildren(QSpinBox)), (not ci.typed_numbers, ci.saves["fort"])


@S.case("race", "A7: the bonuses of the race stand without its name, each one readable; nothing is cut; a long text unfolds",
        ([], True, [], (False, True)))
def _():
    d = window()
    d.go(1)
    nsk.settle(2)
    page = d.pages[1]
    race = page.race_name()
    named = [t for t in texts(d) if t.startswith(race + ":") and len(t) < 40]
    heading = d.tr("creation.race_bonuses", name=race) in texts(d)
    long = by(d, "fold_ragmal_magic_body") or next(b for b in page.findChildren(QPushButton) if str(b.property(cw.FOCUS)).startswith("fold_"))
    key = str(long.property(cw.FOCUS))[5:]
    was = key in page.unfolded
    long.click()
    return named, heading, [x.text() for x in page.findChildren(QLabel) if x.isVisibleTo(d) and not x.wordWrap() and x.width() < x.sizeHint().width()], (
        was, key in page.unfolded)


@S.case("links", "A6: an address in a description can be pressed; the words in brackets are the link; a plain text stays plain", (True, True, False, "http://x.y"))
def _():
    from wp.ui import link_text as lt
    from wp.ui import ns_kit as nk
    lab = nk.label("see [the rule](http://x.y/z) and http://a.b/c.")
    got = lt.rich("go to http://x.y.")
    return '<a href="http://x.y/z">the rule</a>' in lab.text(), ">http://a.b/c</a>." in lab.text(), "<a" in nk.label("no link").text(), got.split('"')[1]


if __name__ == "__main__":
    sys.exit(S.run())

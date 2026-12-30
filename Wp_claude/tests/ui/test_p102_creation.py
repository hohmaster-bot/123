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


def card(d, key):
    return d.pages[3].list.open_card(key)


def line(d, key):
    return d.pages[3].list.shown_lines.get(key)


@S.case("training", "A8: the step is the page of the program: no HP, every weapon group as a row (a grade 90), the mana of the race (200) with the race, "
        "letters 100, the professionalism of the class 0 -> 1 for 300; nobody has a level of it at the start (A9)",
        (False, 90, 200, 100, ("0 \u2192 1", 300), 0))
def _():
    d = window()
    d.go(3)
    nsk.settle(2)
    p = line(d, "professionalism")
    d.session.change(level=2, hp_rolls=[1])                # a die that could be raised: still no HP here
    nsk.settle(2)
    return (line(d, "buy_hp") is not None, line(d, "buy_weapon_grade:rn_staves").price, line(d, "ragmal_mana").price, line(d, "literacy").price,
            (p.change, p.price), d.session.character.professionalism)


@S.case("clementine", "A12 by the buttons: 150 training: 'My weapon' > Fists > the style, basics 50; 'A kind' > Staff, basics 100: 0 left; the third is grey; "
        "'Take a step back' gives 50 back", (100, 0, True, 50))
def _():
    d = window()
    d.session.change(training=150)
    d.go(3)
    nsk.settle(2)
    lst = d.pages[3].list

    def learn(scale, name, way=""):
        c = lst.ask_choice("buy_combat_basics")
        c.buttons[scale].click()
        next(b for b in c.many if b.text() == name).click()
        if way:
            next(b for k, b in c.buttons.items() if k.endswith("@" + way)).click()
        nsk.settle(2)
        lst.buy_line("buy_combat_basics")
        nsk.settle(2)
        return d.session.character.training
    first = learn("named", d.tr("mastery.fists"), "me_liquescit")
    second = learn("kind", next(n for _k, n, g in __import__("wp.app.weapon_pick", fromlist=["x"]).things(d.session, "kind") if "rn_staves" in g), "rn_staves")
    grey = not lst.kept["buy_shield_grade"]["buy"].isEnabled()
    lst.picks.update({p: "named:fist@me_liquescit" for p in ("buy_weapon_grade", "buy_combat_basics")})
    lst._show()
    card(d, "buy_weapon_grade").buttons["back"].click()
    nsk.settle(2)
    return first, second, grey, d.session.character.training


@S.case("region", "A8: two languages of the region are free and written in by hand; then the row is gone; a race with its own languages has no such row",
        (2, 1000, True, True))
def _():
    d = window()
    d.go(3)
    nsk.settle(2)
    lst, was = d.pages[3].list, len(d.session.character.languages)
    for name in ("Alpha", "Beta"):
        lst.picks["race_language"] = name
        lst._show()
        lst.buy_line("race_language")
        nsk.settle(1)
    out = len(d.session.character.languages) - was, d.session.character.training, line(d, "race_language") is None
    d.session.set_race("ankalian_survivor")
    nsk.settle(1)
    return out + (line(d, "race_language") is None,)


@S.case("gift", "A8: the card gives a purchase as a gift of the GM: nothing is paid, it stands in the list of what was bought", (1000, 11, 1))
def _():
    from wp.app import creation_gifts as gifts
    d = window()
    d.go(3)
    nsk.settle(2)
    card(d, "buy_ability").buttons["gift"].click()
    nsk.settle(2)
    ch = d.session.character
    return ch.training, ch.ability("str").base, len(gifts.of_draft(d.session))


@S.case("calm", "A2: while a field has the cursor nothing is made anew: the same field, the number beside it follows; it is made when the cursor leaves; "
        "the page stays where it was scrolled to", (True, "18", True, True))
def _():
    from PySide6.QtWidgets import QApplication
    d = window()
    d.go(0)
    nsk.settle(3)
    d.activateWindow()
    page, field = d.pages[0], by(d, "score_str")
    field.setFocus()
    nsk.settle(1)
    assert QApplication.focusWidget() is field, "no focus in this window"
    field.setValue(18)
    nsk.settle(3)
    same = by(d, "score_str") is field
    words = page.live["str"][0].text()
    waits = page.stale
    d.next_button.setFocus()
    nsk.settle(4)
    return same, words, waits, not page.stale and by(d, "score_str") is not field


@S.case("scrolled", "A2: a press low on a long page leaves the page where it is", True)
def _():
    d = window(size=(1366, 768), scale=1.0)
    d.go(4)
    nsk.settle(3)
    page = d.pages[4]
    bar = page.scroll.verticalScrollBar()
    for _i in range(4):
        press(d, "add_story")
    bar.setValue(bar.maximum() // 2)
    at = bar.value()
    press(d, "add_story")
    nsk.settle(3)
    return at > 0 and abs(bar.value() - at) <= 2


@S.case("story", "A10: the drives are strips 0..5, free, 12 points; '+ Story' as often as he likes, they are stories of the hero; no brands here",
        (9, [("growth", 3)], 2, ["One", "Two"], False))
def _():
    d = window()
    d.go(4)
    nsk.settle(2)
    page = d.pages[4]
    page.to_level("growth", "", None, 3)
    nsk.settle(2)
    for i, name in enumerate(("One", "Two")):
        press(d, "add_story")
        page.set_story(i, name=name, text="was")
        nsk.settle(2)
    ch = d.session.character
    return (cv.drives_left(d.draft), [(x.dtype, x.level) for x in ch.drives], len(ch.stories) - sum(1 for x in ch.stories if x.name not in ("One", "Two")),
            [x.name for x in ch.stories if x.name in ("One", "Two")], by(d, "org_choice") is not None)


@S.case("look", "A11: after 'Create' the heroes that have a look are offered; the new hero gets a copy of the chosen one, 'As now' the one of now",
        (True, ["light", "dark"], True))
def _():
    from wp.ui import creation_finish
    s, w = nsk.window("empty", (1920, 1080), 1.15)
    s.new_player("Other")
    s.settings("settings_set", key="theme", value="light")
    s.open("hero")
    s.settings("settings_set", key="theme", value="dark")
    w.character_changed()
    names, got, made = [n for n, _d in creation_finish.heroes(s)], [], True
    for name, look in (("Fresh", "Other"), ("Next", "")):
        s.open("hero")
        d = creation_start.open_draft(w, None)
        d.show()                       # a window that was seen ends when it closes
        d.session.change(name=name)
        d.answer_look, d.answer_choice = look, "create"
        made = d.create() and made and s.name == name
        got.append(s.setting("theme"))
    return "Other" in names, got, made


if __name__ == "__main__":
    sys.exit(S.run())

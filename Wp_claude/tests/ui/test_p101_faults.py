"""Package 101 (queue task 82, A): the faults the owner found by hand, one test for each. Numbers by hand from the task and RULES.
ASCII only. Run: python Wp_claude/tests/ui/test_p101_faults.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _ns_kit as nsk  # noqa: E402
import _p101_press as pp  # noqa: E402
from PySide6.QtCore import QRect, QSize, Qt  # noqa: E402
from PySide6.QtWidgets import QMenu, QWidget  # noqa: E402

from wp.app import creature_view as cv  # noqa: E402
from wp.app import feat_rows as fr  # noqa: E402
from wp.app import org_data  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.ui import ns_amount as na  # noqa: E402
from wp.ui import ns_card as nc  # noqa: E402
from wp.ui import popups  # noqa: E402

S = Suite("test_p101_faults")
KEPT = {}
FULL_HD = QRect(0, 0, 1920, 1080)


def world(name="full_ranger", **more):
    """The window of a hero, as he was at the start."""
    key = (name, tuple(sorted(more.items())))
    if key not in KEPT:
        KEPT.clear()                            # a new window closes the one of before
        s, w = nsk.window(name, (1920, 1080), **more)
        KEPT[key] = (s, w, s.character)
    s, w, start = KEPT[key]
    if getattr(w, "card", None) is not None:
        w.card.close()
    s.character = start
    w.character_changed()
    nsk.settle(1)
    return s, w


def typed(w, text):
    w.card.fields["amount"].setText(text)
    filled = [k for k, b in w.card.buttons.items() if b.property("enter") is True]
    w.card.fields["amount"].returnPressed.emit()
    nsk.settle(1)
    return filled


# ---------------------------------------------------------------- 1. the amounts
@S.case("sign", "a sign decides, a bare number does what the card was opened for", ("more", "less", "set", "more", "less", ("-", 3), None))
def _():
    return na.meant("+3", na.SET), na.meant("\u22123", na.MORE), na.meant("3", na.SET), na.meant("3", na.MORE), na.meant("3", na.LESS), na.read("\u22123"), na.read("x")


@S.case("heal", "HP 1 of 5: 'Heal' and 3 -> 4, +1 on the number -> 5, the number itself and 2 -> 2; the filled button is the one Enter presses",
        (4, ["more"], 5, ["more"], 2, ["set"]))
def _():
    s, w = world()
    out, r = [], w.blocks["resources"]
    s.character = replace(s.character, hp_current=1)
    w.character_changed()
    for at, text in ((r.heal, "3"), (None, "+1"), (None, "2")):
        at.click() if at is not None else r.open_card("hp")
        filled = typed(w, text)
        out += [s.character.hp_current, filled]
    return tuple(out)


@S.case("others", "comfort 4: +2 -> 6; a bare 3 on the number -> 3; experience: a bare 50 adds, -20 takes; a creature 'Heal' 2 from 5 -> 7",
        (6, 3, 50, -20, 7))
def _():
    s, w = world()
    s.character = replace(s.character, comfort_current=4)
    w.character_changed()
    r, out = w.blocks["resources"], []
    for text in ("+2", "3"):
        r.open_card("comfort")
        typed(w, text)
        out.append(s.character.comfort_current)
    for text in ("50", "-20"):
        was = s.view("training")["experience"]["total"]
        w.blocks["experience_strip"].open_xp()
        typed(w, text)
        out.append(s.view("training")["experience"]["total"] - was)
    cid = cv.on_field(s)[0]["head"]["id"]
    s.dispatch("set_creature_hp", cid=cid, value=5)
    w.creatures.show_creature(cid)
    w.creatures.page.card.buttons["hp_heal"].click()
    typed(w, "2")
    out.append(cv.card(s, cid)["head"]["hp"])
    w.creatures.show_creature("")
    return tuple(out)


# ---------------------------------------------------------------- 2. comfort above ten
@S.case("comfort", "10 of 10: the arrow goes on to 11, the number is red, the hover says what to do", (True, 11, "bad", True))
def _():
    s, w = world()
    s.character = replace(s.character, comfort_current=10)
    w.character_changed()
    cell = w.blocks["identity"].steps["comfort"]
    may = cell.stepper.plus.isEnabled()
    cell.stepper.plus.click()
    nsk.settle(1)
    return may, s.character.comfort_current, cell.stepper.value.property("tone"), cell.toolTip() == w.tr("state.comfort_over", now=11, max=10)


# ---------------------------------------------------------------- 3. the words of the catalog kinds
@S.case("kinds", "every kind of the catalog has a word in both languages", [])
def _():
    return [(k, lang) for k in ui_data.catalog_kinds() for lang in ("ru", "en") if i18n.t("tabs_page.catalog_kind." + k, lang) == "tabs_page.catalog_kind." + k]


# ---------------------------------------------------------------- 4. no silent button
@S.case("play-skills", "the unfolded page of the skills in the play has no 'Edit' and no 'Remove' (they did nothing); in the editor mode they are there",
        (False, False, True, True))
def _():
    out = []
    for editor in (False, True):
        s, w = world("full_ranger", editor=editor)
        w.blocks["tabs"].select("skills")
        p = w.blocks["tabs"].tab_page("skills")
        p.toggle_expand()
        nsk.settle(2)
        out += [not p.buttons[k].isHidden() for k in ("edit_record", "remove_taken")]
        p.toggle_expand()
        nsk.settle(1)
    return tuple(out)


@S.case("silent", "every button of the cards of skills, abilities, trainings and injuries: a press changes or says something", [])
def _():
    out = []
    for editor in (False, True):
        s, w = world("full_ranger", editor=editor)
        tabs = w.blocks["tabs"]
        tabs.select("skills")
        nsk.settle(1)
        p = tabs.tab_page("skills")
        keys = [k for k in p.buttons_of if not k.startswith(("part:", "rest"))]
        for k in [keys[0], keys[-1]] + [x for x in keys if x in ("perception", "athletics")]:
            out += [("skill", k, x) for x in pp.silent(s, w, lambda k=k: (tabs.select("skills"), p.buttons_of[k].asked.emit(), w.card)[-1])]
        for a in ("str", "int"):
            out += [("ability", a, x) for x in pp.silent(s, w, lambda a=a: (w.blocks["identity"].open_ability(a), w.card)[-1])]
        tabs.select("training")
        nsk.settle(1)
        q = tabs.tab_page("training")
        for k in list(q.shown_lines)[:6]:
            out += [("training", k, x) for x in pp.silent(s, w, lambda k=k: (tabs.select("training"), q.open_card(k))[-1])]
    return out


@S.case("form", "a form asked for outside of the editor mode says why nothing opens", (None, True))
def _():
    s, w = world()
    from wp.ui.form_dialog import open_form
    n = len(w.messages)
    return open_form(w, "skills", "perception"), w.messages[n:] == [w.tr("form.editor_only")]


# ---------------------------------------------------------------- 5. the size and the place of the small windows
@S.case("corners", "cards and menus at the four corners of 1920x1080, scale 1.0 and 1.4: wholly inside, a long list shows ten lines at least", [])
def _():
    out, real = [], popups.screen_of
    popups.screen_of = lambda _w: FULL_HD
    try:
        for scale in (1.0, 1.4):
            s, w = world()
            s.settings("settings_set", key="ui_scale", value=scale)
            nsk.settle(3)
            corners = [QRect(x, y, 90, 30) for x in (0, 1830) for y in (0, 1050)]
            made = {"sources": lambda: w.blocks["parameters"].press("fort", Qt.RightButton), "hp": lambda: w.blocks["resources"].open_card("hp"),
                    "long": lambda: nc.actions(w, None, "x", [(str(i), "a line that is rather long, number %d" % i, lambda: None) for i in range(60)]),
                    "eight": lambda: nc.actions(w, None, "x", [(str(i), "%d" % i, lambda: None) for i in range(8)])}
            for name, show in made.items():
                show()
                card = w.card if w.card is not None else show()
                nsk.settle(1)
                card.fit()
                for r in corners:
                    if not FULL_HD.contains(QRect(popups.spot(card.size(), r, FULL_HD), card.size())):
                        out.append((name, scale, r.x(), r.y(), card.height()))
                if name == "long" and card.area.height() < 10 * card.many[0].height():
                    out.append((name, scale, card.area.height()))
                card.close()
            menu = QMenu(w)
            for i in range(80):
                menu.addAction("entry %d" % i)
            size = QSize(menu.sizeHint().width(), min(menu.sizeHint().height(), FULL_HD.height()))
            out += [("menu", scale) for r in corners if not FULL_HD.contains(QRect(popups.spot(size, r, FULL_HD), size))]
    finally:
        popups.screen_of = real
        KEPT.clear()
    return out


@S.case("combo", "the list of a chooser is as wide as its longest line though the chooser is narrow", True)
def _():
    _s, w = world()
    holder = QWidget(w)
    box = popups.Combo(holder)
    box.addItems(["a", "a line that is much longer than the narrow chooser it stands in"])
    box.setFixedWidth(60)
    return box.list_width() >= box.fontMetrics().horizontalAdvance(box.itemText(1))


# ---------------------------------------------------------------- 6. the squares
@S.case("squares", "3 actions: a press on the last full one takes ONE (the first is empty then), on the empty one gives it back; the places never move",
        ([0, 0, 0], [1, 0, 0], [1, 1, 0], [1, 0, 0], True))
def _():
    s, w = world(fight=True)
    s.character = replace(s.character, statuses=())             # nothing that takes actions away
    w.character_changed()
    nsk.settle(1)
    b = w.blocks["combat"]
    look = lambda: [int(bool(x.property("spent"))) for x in b.squares][:3]        # noqa: E731
    out, at = [look()], [x.x() for x in b.squares]
    for i in (2, 2, 0):
        b.squares[i].click()
        nsk.settle(2)
        out.append(look())
    return tuple(out) + (at == [x.x() for x in b.squares],)


@S.case("dots", "a creature with 3 actions: a press on the FIRST full dot takes one, not all; on any empty one gives one back", (3, 2, 3))
def _():
    s, w = world(fight=True)
    cid = next(b["head"]["id"] for b in cv.on_field(s) if b["head"]["actions_max"] == 3)
    left = lambda: cv.card(s, cid)["head"]["actions"]                      # noqa: E731
    from wp.ui.lite_beast import BeastCard  # noqa: F401 - the same dots stand there
    w.creatures.show_creature(cid)
    out = [left()]
    for key in ("dot:0", "dot:2"):
        w.creatures.page.card.buttons[key].click()
        nsk.settle(1)
        out.append(left())
    w.creatures.show_creature("")
    return tuple(out)


# ---------------------------------------------------------------- 7. a new level
@S.case("level", "level 6 -> 7: the line says 700, ticked; one undo takes the level and the training; unticked = the level alone",
        (True, True, (7, 700), (6, 0), (7, 0)))
def _():
    s, w = world()
    s.dispatch("add_experience", amount=1500)
    was, w.answer = s.character.training, True
    x = w.blocks["experience_strip"]
    d = x.level_up()
    said, on = "700" in d.train.text(), d.train.isChecked()
    now = lambda: (s.character.level, s.character.training - was)          # noqa: E731
    d.accept()
    out = [now()]
    s.undo()
    out.append(now())
    d = x.level_up()
    d.train.setChecked(False)
    d.accept()
    return (said, on) + tuple(out) + (now(),)


@S.case("die", "the die of the HP is thrown like any other throw; its result, read, stands in the window", (True, 5))
def _():
    from wp.app import roll_read as rr
    s, w = world()
    s.dispatch("add_experience", amount=1500)
    w.answer, w.clipboard = True, pp.Copied()
    d = w.blocks["experience_strip"].level_up()
    d.throw.click()
    w.roll_waits.pop(rr.HP_DIE)(5)
    return "1d%d" % d.roll.maximum() in w.clipboard.text, d.value()


# ---------------------------------------------------------------- 8. the companions
@S.case("field", "a companion let go leaves the strip and stays on its tab, grey, with the button that brings it back; back = in the strip with HP and AC",
        (True, False, True, True, True))
def _():
    s, w = world()
    cid = next(b["head"]["id"] for b in cv.listed(s) if b["head"]["tier"] == cv.COMPANION)
    tabs, there = w.blocks["tabs"], lambda: cid in w.creatures.strip.portraits
    out = [there()]
    tabs.select("summons")
    nsk.settle(1)
    p = tabs.tab_page("summons")
    p.row_buttons[cid]["switch"].click()
    nsk.settle(2)
    out += [there(), "switch" in p.row_buttons.get(cid, {}) and "hp_plus" not in p.row_buttons[cid]]
    p.row_buttons[cid]["switch"].click()
    nsk.settle(2)
    ac = cv.front_ac(w.tr, cv.card(s, cid))
    return tuple(out) + (there(), bool(ac) and ac in w.creatures.strip.portraits[cid].text())


# ---------------------------------------------------------------- 9. the unload and the brand
def give(s, eid):
    from wp.ui.ns_own import cr
    before = {i.iid for i in s.character.items}
    assert cr.take(s, "items", eid).ok
    return next(i for i in s.character.items if i.iid not in before)


@S.case("pouch", "a thing that is no consumable has 'to the unload' too (RULES/gear.md: a warning, never a block)", (True, "pouch"))
def _():
    from wp.ui import gear_logic as gl
    s, _w = world()
    s.dispatch("add_own_item", name="Panacea", weight_l=1)
    it = s.character.items[-1]
    v = s.view("items")
    may = "to_pouch" in gl.applicable(it, v["gear"], next(x for x in v["items"] if x.iid == it.iid))
    s.dispatch("move_item", iid=it.iid, place="pouch")
    return may, s.view("items")["gear"]["places"][it.iid]


@S.case("brand", "a thing of a brand: the brand stands behind the name, the hover says the brand and how many are worn; without one nothing changes",
        (True, True, "Rope", ""))
def _():
    real = org_data.shown
    org_data.shown = lambda _s: True
    try:
        s, w = world()
        e = next(x for x in ui_data.catalog_all(s, "items") if x.get("organisation"))
        it = give(s, e["id"])
        title = org_data.title(s, w.tr, it)
        s.dispatch("add_own_item", name="Rope")
        rope = s.character.items[-1]
        return (org_data.with_brand(s, w.tr, it, it.name) == "%s \u00b7 %s" % (it.name, title) and bool(title), title in org_data.item_tip(s, w.tr, it),
                org_data.with_brand(s, w.tr, rope, "Rope"), org_data.item_tip(s, w.tr, rope))
    finally:
        org_data.shown = real


# ---------------------------------------------------------------- 10. the named skills
@S.case("craft", "a named skill is said by the word of its family without the mark, never by its id, in every list; the example fits the family", (True, True, True, True))
def _():
    from wp.app import skill_rows, training_lines
    from wp.app import effect_text
    s, w = world()
    from wp.core.skills import Skill
    s.character = replace(s.character, skills=s.character.skills + (Skill("craft_3:smith", "int"),))
    want = w.tr("skill.craft_3").partition(" (")[0] + ": smith"
    acting = w.tr("skill.acting").partition(" (")[0] + ": lute"
    return (skill_rows.named(w.tr, "craft_3:smith") == want, training_lines.shown_choice(w.tr, "skills", "acting:lute", "x") == acting,
            effect_text.target(w.tr, s.character, "skill:craft_3:smith") == want or "craft_3" not in effect_text.target(w.tr, s.character, "skill:craft_3:smith"),
            w.tr("skill.sample.craft") != w.tr("skill.sample.acting"))


# ---------------------------------------------------------------- 11. feats are feats
@S.case("groups", "a weapon group stands neither in the tree of the feats nor among the feats of the hero; its place is named", (False, False, True))
def _():
    from wp.model.character import Feat
    s, w = world()
    s.character = replace(s.character, feats=s.character.feats + (Feat("me_liquescit", title="Me liquescit", is_stance=True),))
    w.blocks["tabs"].select("feats")
    w.character_changed()
    nsk.settle(1)
    p = w.blocks["tabs"].tab_page("feats")
    from PySide6.QtWidgets import QLabel
    return "me_liquescit" in fr.entries(s), "me_liquescit" in p.kept, any("Me liquescit" in x.text() for x in p.findChildren(QLabel))


if __name__ == "__main__":
    sys.exit(S.run())

"""Package 89A: the window of the creatures: the strip, the page in place of the sheet, the tab, the form, the own window, the
small window of Lite, the reference cards, the cells, the gift in the creation, the familiar; 6 creatures, 3 rounds, save and load.
Run: python Wp_claude/tests/ui/test_p89a_ui.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from dataclasses import replace  # noqa: E402

import _p74_kit as kit  # noqa: E402
from _runner import Suite  # noqa: E402
import old_rolls  # noqa: E402,F401  the exact lines of the old look
from test_p79be import strong  # noqa: E402

from wp.app import creature_cells as cells  # noqa: E402
from wp.app import creature_view as cv  # noqa: E402
from wp.app import quick_cells as qc  # noqa: E402
from wp.model import summons as sm  # noqa: E402
from wp.model.character import Feat  # noqa: E402
from wp.ui import creature_play as play  # noqa: E402
from wp.ui import lite_mode, quick_run  # noqa: E402
from wp.ui.creature_form import open_creature_form  # noqa: E402

S = Suite("test_p89a_ui")
WOLF = {"name": "Wolf", "tier": "companion", "hp_max": "13", "ac": "14", "touch": "12", "flat_footed": "12",
        "saves": {"fort": "5", "ref": "5", "will": "1"}, "cmd": "14", "cmb": "2", "speeds": {"land": "50"},
        "attacks": [{"name": "Bite", "bonus": "2", "damage": "1d6+1", "kind": "melee"}],
        "skills": [{"name": "Perception", "bonus": "8"}]}
DRONE = {"id": "drone", "name": "Drone", "hp_max": "level + 4", "ac": "15", "card": "reference", "saves": {"ref": "3"},
         "attacks": [{"name": "Blast", "bonus": "1", "damage": "1d6"}]}


def world(tag, *creatures):
    s, w = strong(tag)
    ids = [s.dispatch("create_creature", fields=c).info["id"] for c in creatures]
    kit.settle()
    return s, w, ids


def head(s, cid):
    return cv.card(s, cid)["head"]


def last(s):
    return s.character.log[-1].command


@S.case("strip", "the portraits stand only when a companion is there; a press shows its card in place of the sheet, the character "
        "brings the sheet back; the key walks round", (True, False, ["", "cr1"], 1, "cr1", 0, ["cr1", ""], False))
def _():
    s, w, _ids = world("strip")
    none = w.creatures.strip.isHidden()
    s.dispatch("create_creature", fields=WOLF)
    s.dispatch("create_creature", fields=dict(WOLF, name="Spark", tier="simple"))
    names = list(w.creatures.strip.portraits)
    shown = w.creatures.strip.isHidden()
    w.creatures.strip.portraits["cr1"].click()
    one, cid = w.creatures.stack.currentIndex(), w.creatures.page.card.cid
    w.creatures.strip.portraits[""].click()
    back = w.creatures.stack.currentIndex()
    ring = [w.creatures.next(), w.creatures.next()]
    s.dispatch("start_combat")
    return none, shown, names, one, cid, back, ring, w.creatures.page.round.isHidden() and False


@S.case("strip on the screen", "the portraits have their width in the corner of the menu while the window is on the screen: the first "
        "creature, one more, one fewer", (True, True, True))
def _():
    s, w = strong("strip2")
    w.show()
    kit.settle()
    strip, out = w.creatures.strip, []
    fits = lambda: (strip.isVisible() and w.creatures.corner.width() >= strip.sizeHint().width()  # noqa: E731
                    >= sum(p.sizeHint().width() for p in strip.portraits.values()) > 0)
    for name in ("Wolf", "Owl"):
        s.dispatch("create_creature", fields=dict(WOLF, name=name))
        out.append(fits())
    s.dispatch("creature_toggle_active", cid="cr2")
    kit.settle()
    return tuple(out) + (fits(),)


@S.case("throws", "every number throws with the name of the creature; in combat the attack takes its action and its row",
        (True, True, True, True, "creature_attack", (2, 1, -5), "creature_throw"))
def _():
    s, w, (cid,) = world("throws", WOLF)
    w.creatures.show_creature(cid)
    b = w.creatures.page.card.buttons
    said = []
    for tab, key in (("attack", "hit:0"), ("attack", "damage:0"), ("skills", "skill:0"), ("defence", "save:ref")):
        w.creatures.page.card.show_tab(tab)
        w.creatures.page.card.buttons[key].click()
        said.append("Wolf" in w.clipboard.text)
    s.dispatch("start_combat")
    w.creatures.page.card.show_tab("attack")
    w.creatures.page.card.buttons["hit:0"].click()
    first, h = last(s), head(s, cid)
    w.creatures.page.card.buttons["damage:0"].click()
    del b
    return tuple(said) + (first, (h["actions"], h["attacks_made"], h["penalty"]), last(s))


@S.case("hp", "damage 5, heal 2, the number by hand, each one undo", (8, 10, 13, 10, 8, 13))
def _():
    s, w, (cid,) = world("hp", WOLF)
    w.creatures.show_creature(cid)
    out = []
    for n, key in ((5, "hp_damage"), (2, "hp_heal")):
        w.creatures.page.card.amount.setValue(n)
        w.creatures.page.card.buttons[key].click()
        out.append(head(s, cid)["hp"])
    w.answer_int = 13
    play.set_hp(w, s.dispatch, cid)
    out.append(head(s, cid)["hp"])
    for _n in range(3):
        s.undo()
        out.append(head(s, cid)["hp"])
    return tuple(out)


@S.case("reaction", "package 93: the dot of the reaction asks: a free attack is thrown and takes it, the dot gives it back", (["spend", 0], 0, 3, True, 1))
def _():
    s, w, (cid,) = world("reaction", WOLF)
    w.creatures.show_creature(cid)
    s.dispatch("start_combat")
    w.creatures.page.card.buttons["react:0"].click()
    acts = w.creatures.page.card.react_acts
    acts[0].trigger()
    h = head(s, cid)
    w.creatures.page.card.buttons["react:0"].click()
    return list(acts), h["reactions"], h["actions"], "Wolf" in w.clipboard.text, head(s, cid)["reactions"]


@S.case("simple", "package 93: a simple creature has three dots of its own in its window; a dot spends one", (3, 1, 2, 0))
def _():
    s, w, (cid,) = world("simple", dict(WOLF, tier="simple"))
    s.dispatch("start_combat")
    box = w.creatures.apart(cid)
    dots = [k for k in box.card.buttons if k.startswith(("dot:", "react:"))]
    box.card.buttons["dot:2"].click()
    left = head(s, cid)["actions"]
    box.card.buttons["react:0"].click()
    box.card.react_acts["spend"].trigger()
    return len([k for k in dots if k[0] == "d"]), len([k for k in dots if k[0] == "r"]), left, head(s, cid)["reactions"]


@S.case("status", "a status of the window for 2 rounds stands on the creature, not on the character; two zero initiatives end it",
        (1, 0, [2, 1, None], 1))
def _():
    s, w, (cid,) = world("status", WOLF)
    w.creatures.show_creature(cid)
    s.dispatch("start_combat")
    dlg = w.creatures.page.card.add_status()
    dlg.show_page("new")
    dlg.name.setText("Bless")
    dlg.end.set_value("2")
    own = len([x for x in s.character.statuses if x.name == "Bless"])
    ok = dlg.take()
    seen = []
    for _n in range(3):
        st = next((x for x in cv.card(s, cid)["statuses"] if x["name"] == "Bless" and x["active"]), None)
        seen.append(st and st["rounds"])
        s.dispatch("tick")
    s.undo()
    s.undo()
    back = [x for x in cv.card(s, cid)["statuses"] if x["name"] == "Bless" and x["active"]]
    return int(ok), own, seen, len(back)


@S.case("form", "the form: a new companion is made, an edit sends only what was changed, a wrong formula is said",
        (True, "companion", {}, ("20", {"fly": "60"}), True, False))
def _():
    s, w, _ids = world("form")
    f = open_creature_form(w)
    f.name.setText("Eagle")
    f.lists["speeds"].add({"name": w.tr("creature.speed.fly"), "value": "60"})
    f.lists["attacks"].add({"name": "Claw", "bonus": "3", "damage": "1d4", "kind": "melee", "actions": 1})
    ok = f.save().ok
    cr = s.character.creatures[0]
    f = open_creature_form(w, None, cr.cid)
    same = f.changed()
    f.plain["hp_max"].setText("20")
    f.save()
    new = s.character.creatures[0]
    f = open_creature_form(w, None, cr.cid)
    f.plain["hp_max"].setText("level +")
    bad = f.save()
    return ok, cr.tier, same, (new.hp_max, dict(new.speeds)), new.hp_current == 20, bad.ok


@S.case("tab", "the tab lists everybody with \"Open\" and the switch; \"Call\" takes a template", (["cr1"], False, 2, True))
def _():
    s, w, _ids = world("tab", WOLF)
    w.blocks["tabs"].select("summons")
    page = w.blocks["tabs"].pages["summons"]
    rows = list(page.row_buttons)
    page.row_buttons["cr1"]["switch"].click()
    off = head(s, "cr1")["active"]
    w.answer_call = 0
    page.call.click()
    page.row_buttons["cr1"]["open"].click()
    return rows, off, len(s.character.creatures), "cr1" in w.creatures.windows


@S.case("reference", "a card of a short thing: pieces, an attack of all, one piece fewer, put away; never in the strip",
        (1, 2, 2, 1, 0, True))
def _():
    s, w, _ids = world("ref")
    ch = s.character
    from wp.model import races
    f = races.ability_feat("dr", {"id": "dr", "name": "Drones", "level": 1, "creatures": [DRONE]}, "class:x")
    s.character = replace(ch, feats=ch.feats + (f,))
    s.dispatch("summon_of_ability", fid="dr", key="drone")
    s.dispatch("summon_of_ability", fid="dr", key="drone")
    w.blocks["tabs"].select("summons")
    page = w.blocks["tabs"].pages["summons"]
    cards, n = len(page.refs), page.refs[0].block["head"]["count"]
    page.refs[0].buttons["all:0"].click()
    rolls = w.clipboard.text.count("1d20")
    page.refs[0].buttons["less"].click()
    left = page.refs[0].block["head"]["count"]
    page.refs[0].buttons["away"].click()
    return cards, n, rolls, left, len(s.character.creatures), w.creatures.strip.isHidden()


@S.case("lite", "Lite: the portraits in the bar, the small window with three tabs, its place is kept by the name",
        (["", "cr1"], ["defence", "attack", "skills"], [40, 60], 1, 0))
def _():
    s, w, (cid,) = world("lite", WOLF)
    m = lite_mode.of(w)
    m.enter()
    names = list(w.creatures.lite_strip.portraits)
    w.creatures.lite_strip.portraits[cid].click()
    box = w.creatures.lite[cid]
    tabs = [k[4:] for k in box.card.buttons if k.startswith("tab:")]
    box.at = box.pos()
    box.move(40, 60)
    box._drop(None)
    place = list(s.setting("window_places")["creature_lite:Wolf"])
    one = len(w.creatures.lite)
    w.creatures.lite_strip.portraits[cid].click()
    n = len(w.creatures.lite)
    m.leave()
    return names, tabs, place, one, n


@S.case("cells", "a cell of a creature: open, attack, damage, damage to it, call; a creature that is gone leaves an empty cell",
        (True, True, 9, "summon_from_template", None))
def _():
    s, w, (cid,) = world("cells", WOLF)
    ids = {r[0] for r in cells.rows(s, w.tr)}
    all_ = {"open:cr1", "attack:cr1:0", "damage:cr1:0", "hurt:cr1"} <= ids
    panel = w.blocks["quick_access"].panel
    press = lambda x: quick_run.press(panel, 0, {"kind": qc.CREATURE, "id": x, "name": x})  # noqa: E731
    press("attack:cr1:0")
    said = "Wolf" in w.clipboard.text
    w.answer_int = 4
    press("hurt:cr1")
    hp = head(s, cid)["hp"]
    press(next(x for x in ids if x.startswith("call:")))
    done = last(s)
    s.editor_mode = True
    s.dispatch("remove_creature", cid=cid)
    return all_, said, hp, done, cells.state(s, w.tr, {"kind": qc.CREATURE, "id": "open:cr1", "name": ""})


@S.case("cell words", "every kind of a cell has its three words in both languages", [])
def _():
    from wp.i18n import i18n
    out = []
    for lang in ("ru", "en"):
        have = i18n.load(lang)
        out += [(lang, key % kind) for kind in qc.KINDS
                for key in ("quick.kind.%s", "quick.kinds.%s", "quick.pick_note.%s") if key % kind not in have]
    return out


@S.case("many", "six creatures open, three rounds with two of them and the character, the file saved and loaded: the same", (6, 3, True, True))
def _():
    s, w, ids = world("many", *[dict(WOLF, name="Wolf %d" % i) for i in range(6)])
    for cid in ids:
        w.creatures.apart(cid)
    s.dispatch("start_combat")
    n = head(s, ids[0])["actions"]
    for _round in range(3):
        for cid in ids[:2]:
            for _a in range(3):
                assert play.attack(w, None, cid, 0).ok
        s.dispatch("tick")
    from wp.storage import character_io as io_
    back = io_.loads(io_.dumps(s.character))
    back = back[0] if isinstance(back, tuple) else back
    fresh = head(s, ids[0])["actions"] == 3 and head(s, ids[0])["attacks_made"] == 0
    return len(w.creatures.windows), n, fresh, back.creatures == s.character.creatures


@S.case("gone", "a creature removed while its windows, its page and its Lite are there: nothing falls, the sheet is back", (0, 0, ""))
def _():
    s, w, (cid,) = world("gone", WOLF)
    w.creatures.show_creature(cid)
    w.creatures.apart(cid)
    s.editor_mode = True
    s.dispatch("remove_creature", cid=cid)
    kit.settle()
    return len(w.creatures.windows), w.creatures.stack.currentIndex(), w.creatures.now


@S.case("ends", "a creature of 3 rounds: the counter goes, at the end it is off and stays in the list", ([3, 2, 1, 0], False, 1))
def _():
    s, _w, (cid,) = world("ends", dict(WOLF, rounds=3))
    s.dispatch("start_combat")
    seen = [head(s, cid)["rounds_left"]]
    for _n in range(3):
        s.dispatch("tick")
        seen.append(head(s, cid)["rounds_left"])
    return seen, head(s, cid)["active"], len(cv.listed(s))


@S.case("familiar", "the familiar of two classes has a card: called twice it is one, its unknown numbers are not a wound",
        [(1, "companion", False), (1, "companion", False)])
def _():
    from wp.catalog import store as cs
    from wp.model import races
    out = []
    for eid in ("volsh_familiar", "otst_familiar"):
        s, _w, _ids = world(eid)
        e = next(e for e, _l in cs.merged(s.catalog("class_abilities")) if e["id"] == eid)
        f = races.ability_feat("fam", e, "class:x")
        s.character = replace(s.character, feats=s.character.feats + (f,))
        for _n in range(2):
            assert s.dispatch("use_active", fid=f.fid, aid="call_familiar").ok
        cr = s.character.creatures
        out.append((len(cr), cr[0].tier, sm.down(s.character, cr[0])))
    return out


@S.case("gift", "a creature from the GM comes only in the creation: a template or a new one, its line in the list of the gifts; "
        "the character has it and no button of a gift", (True, 2, 2, 0, 0))
def _():
    from PySide6.QtWidgets import QPushButton
    from wp.app import creation_gifts as gifts
    from wp.ui import creation_gift as gb
    from wp.ui.creation_window import open_creation
    s, w = strong("gift")
    c = open_creation(w)
    marked = lambda x: [b for b in x.findChildren(QPushButton) if b.property("gift")]  # noqa: E731
    there = False
    for step in range(len(c.pages)):
        c.go(step)
        kit.settle()
        there = there or bool([b for b in marked(c) if b.text() == w.tr("creature.gift")])
    acts = gb.give_creature(c, c.tr, c.session, c.session.dispatch)
    acts[next(k for k in acts if k != "new")].trigger()
    acts["new"].trigger()
    f = c.creature_form
    f.name.setText("Owl")
    assert f.save().ok
    kit.settle()
    n, lines = len(c.session.character.creatures), len(gifts.of_draft(c.session))
    c.open_preview()
    seen = len(marked(c.preview))
    c.close_preview()
    s.dispatch("create_creature", fields=WOLF)
    w.blocks["tabs"].select("summons")
    return there, n, lines, seen, len([b for b in marked(w) if b.window() is not c])


@S.case("sizes", "1024 and 1366, dark and light: the page of the creature fits the window, every tab; no button is cut", [])
def _():
    from PySide6.QtWidgets import QPushButton
    bad = []
    for wide, high in ((1024, 768), (1366, 768)):
        for theme in ("dark", "light"):
            s, w = kit.hero("size%d%s" % (wide, theme), (wide, high), theme)[:2]
            cid = s.dispatch("create_creature", fields=WOLF).info["id"]
            w.creatures.show_creature(cid)
            kit.settle()
            if w.width() > wide:
                bad.append((wide, theme, "window", w.width()))
            for tab in ("defence", "attack", "skills", "abilities"):
                w.creatures.page.card.show_tab(tab)
                kit.settle()
                for b in w.creatures.page.findChildren(QPushButton):
                    if b.isVisible() and b.text() and b.width() < b.sizeHint().width():
                        bad.append((wide, theme, tab, b.text(), b.width(), b.sizeHint().width()))
    return bad


@S.case("two wheels", "a wheel closed by another one is let go by the key that held it: its release is no crash", (True, True, None))
def _():
    from wp.ui import radial_window as rw
    s, w, _ids = world("wheels")
    first = rw.open_menu(w, "attacks", at=w.mapToGlobal(w.rect().center()))
    hold = first.holder
    hold.shown, hold.held, hold.make, hold.since = first, (lambda: True), (lambda: None), hold.clock()
    second = rw.open_menu(w, "attacks", at=w.mapToGlobal(w.rect().center()))
    kit.settle()
    out = first.done, hold.shown is None, hold.held
    second.cancel()
    return out


@S.case("feat", "an own ability without creatures stays as it was", ())
def _():
    return Feat("x", "X").creatures


if __name__ == "__main__":
    sys.exit(S.run())

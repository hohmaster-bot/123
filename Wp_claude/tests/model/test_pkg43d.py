"""Package 43 P4 (owner decision 3): weapon qualification = "qualification abilities" of an item (en: qualification
ability; NOT hidden properties, NOT specialization). An item may hold abilities with LEVELS; a level acts once the
item's qualification of that level is bought for THIS item (training, 50 per level, gear.md "Qualification"); the
text is ALWAYS visible; a level not reached is inactive ("needs qualification N"); it acts ONLY while the item is in a
slot (worn or held); it is independent of the item's magic (activation) tabs. Old files load: a stored hidden
property is read as a qualification ability of its level (read compatibility, no migration step).
Hand numbers: a sword held in the hands, qualification abilities level 1 = +1 attack (the bonus of a feat with this
weapon, e.g. Weapon Focus) and level 2 = +2 damage; the sword has no weapon group, so its effects count for every
roll (sheet targets attack / damage). Training 1000: level 1 = 50 -> 950, level 2 = 50 more -> 900 (50 x 2 = 100 in
all, as package 15). A magic ring: activated tab deflection +1 (AC 10 -> 11, D17) and a level 1 ability +1 attack.
Run: python Wp_claude/tests/model/test_pkg43d.py"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import forms  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.commands import CommandError, dispatch  # noqa: E402
from wp.core import ac as acm  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import sheet_targets as stg  # noqa: E402
from wp.model.character import Character, Item  # noqa: E402
from wp.model.class_types import QualificationAbility  # noqa: E402
from wp.rules_data import rules as rd  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402
from wp.ui import tab_logic as tl  # noqa: E402

S = Suite("test_pkg43d")
TMP = tempfile.mkdtemp(prefix="wp_p43d_")
FEAT = QualificationAbility("feat", "Feat bonuses with this sword +1", (Effect("attack", 1),), 1)
DMG = QualificationAbility("dmg", "Damage +2", (Effect("damage", 2),), 2)
SWORD = Item("sw", "sword", hands=1, in_hands=True, qualification_abilities=(FEAT, DMG))


def run(ch, *steps):
    for name, params in steps:
        ch = dispatch(ch, name, **params).state
    return ch


def refusal(ch, name, **kw):
    try:
        dispatch(ch, name, **kw)
    except CommandError as e:
        return e.reason
    return "allowed"


def numbers(ch, iid="sw"):
    """(attack, damage, ((text, active), ...) of the item, training)."""
    with rd.using(ch):
        v = dv.item_view(ch, iid)
        lines = tl.qualification_lines(v.qualification, v.qualification_level, lambda k, **kw: "%s %s" % (k, kw))
        return stg.value(ch, "attack"), stg.value(ch, "damage"), tuple(on for _t, on in lines), ch.training


def hero(item=SWORD):
    return Character(training=1000, items=(item,))


def _level0():
    c = hero()
    with rd.using(c):
        v = dv.item_view(c, "sw")
    return numbers(c), tuple((a[1], a[3]) for a in v.qualification), v.qualification_top


S.case("q0", "decision 3: qualification 0 -> nothing acts; both texts visible, both inactive; the top is 2",
       ((0, 0, (False, False), 1000), (("Feat bonuses with this sword +1", 1), ("Damage +2", 2)), 2))(_level0)
S.case("q1", "qualification 1 bought (50: 1000 -> 950) -> only level 1: attack +1, damage 0",
       (1, 0, (True, False), 950))(lambda: numbers(run(hero(), ("buy_item_qualification", {"iid": "sw", "to_level": 1}))))
S.case("q2", "qualification 2 bought next (50 more: 950 -> 900) -> both: attack +1, damage +2",
       (1, 2, (True, True), 900))(lambda: numbers(run(hero(), ("buy_item_qualification", {"iid": "sw", "to_level": 1}),
                                                     ("buy_item_qualification", {"iid": "sw", "to_level": 2}))))
S.case("q-unequip", "decision 3: only in a slot: the sword put away (not in the hands) -> nothing, both inactive",
       (0, 0, (False, False), 900))(lambda: numbers(run(hero(), ("buy_item_qualification", {"iid": "sw"}),
                                                       ("unequip_hands", {"iid": "sw"}))))


def _lines():
    """The UI lines: level not reached -> "needs qualification N"; reached but not in a slot -> "not in a slot"."""
    tr = lambda k, **kw: k if not kw else "%s:%s" % (k, kw.get("level", ""))   # noqa: E731
    c = run(hero(), ("buy_item_qualification", {"iid": "sw", "to_level": 1}), ("unequip_hands", {"iid": "sw"}))
    with rd.using(c):
        v = dv.item_view(c, "sw")
    return [t for t, _on in tl.qualification_lines(v.qualification, v.qualification_level, tr)]


S.case("q-lines", "the text always shown; why inactive: not in a slot (level 1 bought) / needs qualification 2",
       ["qualification.ability:1 (qualification.not_worn)",
        "qualification.ability:2 (qualification.need:2)"])(_lines)

RING = Item("rg", "ring", slot="fingers", equipped=True, activation_day=1, effects_on=(Effect("ac", 1, "deflection"),),
            qualification_abilities=(QualificationAbility("focus", "Focus", (Effect("attack", 1),), 1),))


def _magic():
    c = Character(training=1000, spirit_current=1, items=(RING,))
    out = []
    for steps in ((), (("buy_item_qualification", {"iid": "rg"}),),
                  (("buy_item_qualification", {"iid": "rg"}), ("activate_item", {"iid": "rg"})),
                  (("activate_item", {"iid": "rg"}),)):
        x = run(c, *steps)
        with rd.using(x):
            out.append((acm.ac(dv.ac_input(x)), stg.value(x, "attack")))
    return out


S.case("q-magic", "independent: magic tab off / qualification 0 -> AC 10, attack 0; qualification 1 -> attack 1 "
       "(not activated); activated + qualification -> AC 11, attack 1; activated alone -> AC 11, attack 0",
       [(10, 0), (10, 1), (11, 1), (11, 0)])(_magic)


def _undo():
    s = Session(os.path.join(TMP, "u", "characters"), os.path.join(TMP, "u", "settings"))
    s.new("Hero", hero())
    r = s.dispatch("buy_item_qualification", iid="sw", to_level=1)
    after = (s.character.training, s.character.items[0].qualification_bought)
    s.undo()
    return r.ok, after, (s.character.training, s.character.items[0].qualification_bought), numbers(s.character)[:2]


S.case("q-undo", "undo of the purchase: 950 / level 1 -> back to 1000 / level 0, nothing acts",
       (True, (950, 1), (1000, 0), (0, 0)))(_undo)
S.case("q-refuse", "refused: above the top (3 of 2), twice the same level, an item with no qualification",
       ("qualification_above_top", "already_qualified", "needs_no_qualification"))(
    lambda: (refusal(hero(), "buy_item_qualification", iid="sw", to_level=3),
             refusal(run(hero(), ("buy_item_qualification", {"iid": "sw", "to_level": 1})), "buy_item_qualification",
                     iid="sw", to_level=1),
             refusal(Character(items=(Item("rope", "rope"),)), "buy_item_qualification", iid="rope")))
S.case("q-rest-at-once", "level 1 bought, then the rest at once (to_level 0 = the top): 50 more -> 900, level 2",
       (900, 2))(lambda: (lambda c: (c.training, c.items[0].qualification_bought))(
           run(hero(), ("buy_item_qualification", {"iid": "sw", "to_level": 1}), ("buy_item_qualification", {"iid": "sw"}))))

OLD = {"format": "wipefinder.character", "version": 1, "character": {
    "_t": "Character", "training": 1000, "items": [{
        "_t": "Item", "iid": "rg", "name": "ring", "slot": "fingers", "equipped": True, "qualification_n": 2, "qualified": True,
        "hidden_properties": [
            {"_t": "HiddenProperty", "hid": "glow", "text": "glow", "effects": [], "min_qualification": 1, "tab": "base"},
            {"_t": "HiddenProperty", "hid": "ward", "text": "ward", "min_qualification": 2, "tab": "activated",
             "effects": [{"_t": "Effect", "target": "ac", "value": 1, "bonus_type": "deflection"}]}]}]}}


def _old_file():
    c = cio.loads(json.dumps(OLD))
    it = c.items[0]
    with rd.using(c):
        ac = acm.ac(dv.ac_input(c))
    return tuple((a.aid, a.text, a.level) for a in it.qualification_abilities), ac


S.case("q-old-file", "an old file with hidden properties (qualified at N 2) loads: two qualification abilities of levels "
       "1, 2; the ward acts although the ring is not activated (the tab is dropped): AC 10 -> 11",
       ((("glow", "glow", 1), ("ward", "ward", 2)), 11))(_old_file)
S.case("q-roundtrip", "a qualification ability survives save / load", True)(
    lambda: (lambda c: cio.loads(cio.dumps(c)) == c)(run(hero(), ("buy_item_qualification", {"iid": "sw", "to_level": 1}))))


def _form():
    s = Session(os.path.join(TMP, "f", "characters"), os.path.join(TMP, "f", "settings"))
    s.new("Hero", Character(items=(Item("sw", "sword"),)))
    s.set_editor_mode(True)
    forms.apply(s, "items", {"qualification_abilities": [{"_id": "", "text": "Sings at night", "level": "2"}]}, "sw")
    bad = None
    try:
        forms.plan(s, "items", {"qualification_abilities": [{"_id": "", "text": "x", "level": "0"}]}, "sw")
    except forms.FormError as e:
        bad = e.key
    return [(a.aid, a.text, a.level) for a in s.character.items[0].qualification_abilities], bad


S.case("q-form", "the item form table: text + level 2 (id from the text); level 0 refused (levels start at 1)",
       ([("sings_at_night", "Sings at night", 2)], "form.bad_row"))(_form)

if __name__ == "__main__":
    sys.exit(S.run())

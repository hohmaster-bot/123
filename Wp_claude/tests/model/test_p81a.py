"""Package 81 part A (owner 2026-12-23): the small rule corrections. Numbers by hand from the package and RULES
(modules.md "Rannniag", races.md, defense.md "Positioning", spells.md "Metamagic").
  A1 end of mission: a thing with charges / a quantity loses 1 of them INSTEAD of HP; at 0 nothing changes.
  A2 only Banner of Blood touches the comfort per fight.
  A3 flanked = the dodge is lost (Dex bonus and dodge bonuses), unless cannot_be_flanked.
  A4 item HP is "HP" (ru: the two Cyrillic letters), hardness is "Prochnost'".
  A5 metamagic +1 circle = +2 mana, the mana level limit counts the raised cost.
Run: python Wp_claude/tests/model/test_p81a.py"""
import io
import json
import os
import re
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import ROOT, Suite  # noqa: E402

from wp.app import status_list as sl  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.catalog import convert  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.commands import CommandError, dispatch  # noqa: E402
from wp.i18n import names  # noqa: E402
from wp.core import bonuses as bo  # noqa: E402
from wp.core.damage import Pool  # noqa: E402
from wp.core.effects import Effect, Status  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model import ac_zones_view as zv  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model.character import Ability, Character, Item, Usage  # noqa: E402

S = Suite("test_p81a")
TMP = tempfile.mkdtemp(prefix="wp_p81a_")
CAT = {k: {e["id"]: e for e in cs.load_shipped(k).entries} for k in ("mechanics", "statuses", "feats")}


def session(tag, ch):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    s.new("Hero", ch)
    return s


def ranniag(items):
    return dispatch(Character(items=items), "catalog_add", kind="mechanics", entry=CAT["mechanics"]["ranniag"]).state


# ---------------------------------------------------------------- A1 wear
def gear():
    return (Item("wand", "Wand", hp=5, usage=Usage(charges_max=3, charges_current=3)),
            Item("potion", "Potion", consumable=True, quantity=3, hp=2),
            Item("sword", "Sword", kind="weapon", hands=1, in_hands=True, hp=5),
            Item("dry", "Dry wand", hp=5, usage=Usage(charges_max=3, charges_current=0)),
            Item("last", "Last", consumable=True, quantity=1, delete_when_empty=True))


def _numbers(ch):
    by = {it.iid: it for it in ch.items}
    hp = {k: dv.itm.hp_current(by[k]) for k in ("wand", "potion", "sword", "dry")}
    return (hp["wand"], by["wand"].usage.charges_current, hp["potion"], by["potion"].quantity, hp["sword"],
            hp["dry"], by["dry"].usage.charges_current, "last" in by)


def _wear():
    s = session("wear", ranniag(gear()))
    before = _numbers(s.character)
    s.dispatch("end_mission")
    after = _numbers(s.character)
    s.undo()
    return before, after, _numbers(s.character) == before


S.case("wear", "A1: wand 5 HP 3 charges -> 5 HP 2; potion x3 -> x2, HP 2 same; sword 5 -> 4; a wand at 0 charges: "
       "nothing; the last piece marked to be deleted goes; one undo brings all back",
       ((5, 3, 2, 3, 5, 5, 0, True), (5, 2, 2, 2, 4, 5, 0, False), True))(_wear)


# ---------------------------------------------------------------- A3 flanked
DODGE1 = Status("Dodge", sid="dodge1", effects=(Effect(bo.AC, 1, bo.DODGE),))


def flanked():
    return convert.status_from_entry(CAT["statuses"]["flanked"], sid="flanked")


def hero(dex, extra=(), feats=(), stance=None):
    return Character(abilities=dict({a: Ability(base=10) for a in ("str", "con", "int", "wis", "cha")}, dex=Ability(base=dex)),
                     statuses=tuple(extra), items=(Item("a", "Armor", slot="armor", equipped=True, armor=4, hp=10),),
                     feats=feats, active_stance=stance)


def on(ch):
    return dispatch(ch, "add_status", status=flanked(), active=True).state


def cells(ch, but=()):
    return sorted({v["full"] for c, v in zv.cells(ch).items() if c not in but})


def _flank(dex, extra=(), free=False):
    if free:
        extra = extra + (Status("Free", sid="free", effects=(Effect(bo.NO_FLANK),)),)
    ch = hero(dex, extra)
    f = on(ch)
    return cells(ch, ("8",)), cells(f, ("8",) if free else ())


S.case("flank-14", "A3: Dex 14, dodge +1, armor 4: all cells 17 -> 14", ([17], [14]))(lambda: _flank(14, (DODGE1,)))
S.case("flank-8", "A3: Dex 8, armor 4: 13 -> 13 (a Dex penalty stays)", ([13], [13]))(lambda: _flank(8))
S.case("flank-free", "A3: cannot_be_flanked: 17 -> 17, the status stays", ([17], [17]))(
    lambda: _flank(14, (DODGE1,), free=True))


def _hover(free):
    extra = (DODGE1,) + ((Status("Free", sid="free", effects=(Effect(bo.NO_FLANK),)),) if free else ())
    s = session("hover%d" % free, on(hero(14, extra)))
    def tr(key, **params):
        return i18n.t(key, "ru", **params)
    it = next(x for x in sl.items(s) if x.key == "flanked")
    words = tr("statuses.tip.cannot_be_flanked")
    text = sl.tip(tr, s, it)
    return words in text, "can_be_flanked" in text


S.case("flank-hover", "A3: the hover says why only with cannot_be_flanked; the id of the condition is never shown",
       ((False, False), (True, False)))(lambda: (_hover(False), _hover(True)))


def _end():
    ch = dispatch(hero(14), "start_combat").state
    ch = dispatch(on(ch), "end_combat").state
    st = next(x for x in ch.statuses if x.sid == "flanked")
    ticked = dispatch(on(dispatch(hero(14), "start_combat").state), "tick").state
    return st.active, next(x for x in ticked.statuses if x.sid == "flanked").active


S.case("flank-end", "A3: it ends with the combat, not by rounds", (False, True))(_end)


def _mode():
    ch = hero(14, (DODGE1,))
    free = hero(14, (DODGE1, Status("Free", sid="free", effects=(Effect(bo.NO_FLANK),))))
    return (dv.ac(ch), dv.ac(ch, "flank"), zv.modes(ch)["flank"], dv.ac(free, "flank"), zv.modes(free)["flank"])


S.case("flank-mode", "A3: the FLANK mode loses the dodge too: front 17, flank 14; cannot_be_flanked: 17",
       (17, 14, 14, 17, 17))(_mode)


# ---------------------------------------------------------------- A4 words
def _words():
    with io.open(os.path.join(ROOT, "wp", "i18n", "ru.json"), encoding="utf-8") as f:
        texts = {k: names.fill(v, "ru", "classic") for k, v in json.load(f).items()}
    hard = "\u0442\u0432[\u0435\u0451]\u0440\u0434\u043e\u0441\u0442"        # the old word for hardness
    durable = "\u043f\u0440\u043e\u0447\u043d\u043e\u0441\u0442"             # now hardness only
    old = sorted(k for k, v in texts.items() if re.search(hard, v, re.I))
    # an HP number beside the word: "Prochnost' {cur} / {max}", "Prochnost' 7"
    beside = sorted(k for k, v in texts.items() if re.search(durable + r"\w*\s*(\{(cur|max)\}|\d)", v, re.I))
    return old, beside, texts["tabs_page.col.durability"], texts["form.field.durability"]


S.case("words", "A4: no old word for hardness; no HP number beside the durability word; the column of item HP and the "
       "field of hardness", ([], [], "\u0425\u041f", "\u041f\u0440\u043e\u0447\u043d\u043e\u0441\u0442\u044c"))(_words)


# ---------------------------------------------------------------- A5 metamagic (already right: confirmed)
def reason(ch, **kw):
    try:
        r = dispatch(ch, "cast_spell", **kw)
    except CommandError as e:
        return e.reason
    return ch.mana.current - r.state.mana.current


def arcane(level):
    ch = Character(caster="mana", level=level, mana=Pool(20, 20), balance_current=20, balance_bonus=20)
    return dispatch(ch, "catalog_add", kind="feats", entry=CAT["feats"]["extend_spell"]).state


S.case("meta-mana", "A5: a spell of 3 mana (circle 2) with +1 circle costs 5: cast at level 5, refused at level 4",
       (5, "over_mana_level"))(lambda: tuple(reason(arcane(n), circle=2, metamagic="extend_spell") for n in (5, 4)))


def slots(have):
    ch = Character(caster="slots", level=9, slots=have)
    return dispatch(ch, "catalog_add", kind="feats", entry=CAT["feats"]["extend_spell"]).state


def _meta_slots():
    low = reason(slots({2: Pool(1, 1)}), circle=2, metamagic="extend_spell")
    ch = slots({2: Pool(1, 1), 3: Pool(1, 1)})
    r = dispatch(ch, "cast_spell", circle=2, metamagic="extend_spell").state
    return low, r.slots[2].current, r.slots[3].current


S.case("meta-slot", "A5: a slot spell of circle 2 with +1 circle needs and spends a slot of circle 3",
       ("no_slot_circle", 1, 0))(_meta_slots)

if __name__ == "__main__":
    sys.exit(S.run())

"""Package 73 C: the parts of the weapon damage are shown (RULES/weapons.md "Damage parts"): the card of the weapon and any
source. Expected values by hand from the package text. Run: python Wp_claude/tests/model/test_pkg73c.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import attack_rows as ar  # noqa: E402
from wp.catalog import convert  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.core.effects import Effect, Status  # noqa: E402
from wp.model import damage_parts as dp  # noqa: E402
from wp.model import effect_form as ef  # noqa: E402
from wp.model.character import Ability, AttackRecord, Character, Feat, Item  # noqa: E402
from wp.model.class_types import SpellDamage  # noqa: E402
from wp.storage import character_io  # noqa: E402

S = Suite("test_pkg73c")
FIRE = (SpellDamage("1", 6, "0", "fire"),)


def sword(iid="sword", **kw):
    kw = dict(dict(kind="weapon", hands=1, in_hands=True, groups=("one_handed",), damage_small="1d4", damage_medium="1d6",
                   dmg_type="S", damage_parts=FIRE), **kw)
    return Item(iid, iid.capitalize(), **kw)


def hero(*items, **kw):
    """Strength 16: +3 to the damage of one hand."""
    items = items or (sword(),)
    ab = dict(Character().abilities, str=Ability(16))
    return Character(abilities=ab, items=items, attacks=tuple(AttackRecord("r_" + i.iid, i.iid, "one_handed") for i in items), **kw)


def row(ch, rid="r_sword"):
    class Sess:
        character = ch
    return next(r for r in ar.rows(Sess) if r["id"] == rid)


def line(ch, rid="r_sword"):
    r = row(ch, rid)
    return r["dice"], r["damage"], r["types"], r["parts"]


S.case("owner", "the owner's sword: 1d6+3 slashing + 1d6 fire, the source of the fire is the sword",
       ("1d6", 3, ("slashing",), (("1d6", 0, "fire", "", "Sword"),)))(lambda: line(hero()))
S.case("not-summed", "shown only: the total of the damage is the same with and without the part", True)(
    lambda: row(hero())["damage"] == row(hero(sword(damage_parts=())))["damage"])
S.case("types", "the letters of the card: P/S = piercing and slashing; a word of the player that is no type is not guessed",
       (("piercing", "slashing"), ("bludgeoning",), ()))(
    lambda: tuple(dp.own_types(sword(dmg_type=t)) for t in ("P/S", "B", "magic")))


def sources():
    return dict(
        feats=(Feat("holy", "Holy hand", effects=(Effect("damage_part:positive", 2),)),),
        statuses=(Status("Frost", sid="frost", effects=(Effect("damage_part:cold", 1, dice="1d4"),)),
                  Status("Off", sid="off", active=False, effects=(Effect("damage_part:acid", 9),))))


S.case("any-source", "an ability gives 2 positive, a status 1d4+1 cold; an inactive status nothing; each names its source",
       (("1d6", 0, "fire", "", "Sword"), ("1d4", 1, "cold", "", "Frost"), ("", 2, "positive", "", "Holy hand")))(
    lambda: line(hero(**sources()))[3])
S.case("unarmed", "the parts of a status stand at the unarmed attack too", (("1d4", 1, "cold", "", "Frost"),))(
    lambda: row(hero(statuses=sources()["statuses"]), "unarmed")["parts"])


@S.case("other-weapon", "the enchantment of the sword is not at the axe; the ring (no weapon) is at both", ((2, 1), ("Sword", "Ring"), ("Ring",)))
def _other():
    on = (Effect("damage_part:acid", 0, dice="1d6"),)
    s = sword(damage_parts=(), effects_off=on)
    axe = sword("axe", damage_parts=())
    ring = Item("ring", "Ring", equipped=True, slot="fingers", effects_off=(Effect("damage_part:force", 1),))
    ch = hero(s, axe, ring)
    a, b = line(ch)[3], line(ch, "r_axe")[3]
    return (len(a), len(b)), tuple(p[-1] for p in a), tuple(p[-1] for p in b)


S.case("bound", "an effect bound to the sword by its id counts for the sword only", (2, 1))(
    lambda: (lambda ch: (len(line(ch)[3]), len(line(ch, "r_axe")[3])))(
        hero(sword(damage_parts=()), sword("axe", damage_parts=()), feats=(
            Feat("a", "A", effects=(Effect("damage_part:fire", 1), Effect("damage_part:cold", 1, weapon="sword"))),))))
S.case("old-dice", "the dice of an effect on 'damage' (packages before): the note that names a type is the type; its number is in "
       "the total already", (5, (("1d6", 0, "fire", "", "F"), ("1d8", 0, "", "holy", "F"))))(
    lambda: line(hero(sword(damage_parts=()), feats=(Feat("f", "F", effects=(
        Effect("damage", 2, dice="1d6", note="fire"), Effect("damage", 0, dice="1d8", note="holy"))),)))[1::2])
S.case("level", "the count may be a formula of the level: level / 2 at level 5 = 2d6", "2d6")(
    lambda: line(hero(sword(damage_parts=(SpellDamage("level / 2", 6, "0", "fire"),)), level=5))[3][0][0])
S.case("broken-off", "a destroyed weapon shows no parts of its card", ())(
    lambda: line(hero(sword(destroyed=True)))[3])


@S.case("form", "the effect form: 1d6 and 1d6+2 as the value; read back the same; elsewhere dice are refused; a change keeps the "
        "weapon of the effect", (("1d6", 0), ("1d6", 2), "1d6+2", "bad_effect_formula", ("sword", "1d8")))
def _form():
    e1 = ef.build({"target": "damage_part:fire", "value": "1d6"})
    e2 = ef.build({"target": "damage_part:fire", "value": "1d6+2"})
    try:
        ef.build({"target": "ac", "value": "1d6"})
        why = "ok"
    except ef.EffectFormError as e:
        why = e.reason
    old = Effect("damage_part:fire", 0, dice="1d6", weapon="sword")
    new = ef.build(dict(ef.form_of(old), value="1d8"), old)
    return (e1.dice, e1.value), (e2.dice, e2.value), ef.form_of(e2)["value"], why, (new.weapon, new.dice)


@S.case("command", "the effect is added and changed by the commands of the effect editor", ("1d6", "1d8"))
def _command():
    ch = hero(feats=(Feat("f", "F"),))
    ch = dispatch(ch, "effect_add", collection="feats", oid="f", form={"target": "damage_part:fire", "value": "1d6"}).state
    a = ch.feats[0].effects[0].dice
    ch = dispatch(ch, "effect_change", collection="feats", oid="f", index=0,
                  form={"target": "damage_part:fire", "value": "1d8"}).state
    return a, ch.feats[0].effects[0].dice


@S.case("stored", "the parts live in a catalog entry and in the file of the character", (FIRE, True))
def _stored():
    it = convert.item_from_entry({"id": "s", "name": "S", "damage_parts": [
        {"dice_count": 1, "die_size": 6, "flat": 0, "damage_type": "fire"}]}, "s")
    ch = hero()
    return it.damage_parts, character_io.loads(character_io.dumps(ch)) == ch


if __name__ == "__main__":
    sys.exit(S.run())

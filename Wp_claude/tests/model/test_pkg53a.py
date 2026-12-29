"""Package 53 (core): spells: the database, the cast, the edit, the upgrades; Q383 and Q382 fixed.
Numbers by hand (RULES/classes_magic.md "Spell cost", training.md, progression.md "Spell mastery"):
- Klementin (mage, level 1): circle 0 = no mana, overload 2 * 2 = 4; circle 1 = mana 1, balance 1, overload 2;
  new spell prices: circle 0 = (20 + 0) / 2 = 10 - 2 (familiar, 2 x level) = 8; circle 1 = (20 + 10) / 2 = 15 - 2 = 13.
- Magiya v dospekhah (owner, package 53): armor spell penalty 2: outside the focus armor circle 1 costs mana 1 + 2 = 3,
  balance 1; in the focus armor (the condition ticked) mana 1, balance 1 (the NORMAL cost, no double charge).
- Not enough mana: package 54 (owner decision 2) the cast is refused, nothing spent (the package 53 warning reverted).
- Upgrade: 25 * (1 + 0) = 25 for a circle 0 spell, 25 * (1 + 1) = 50 for circle 1; one upgrade takes 1 slot of 3.
- Mordon: Int -2 always; +2 to the picked stat (Str 10 -> 12), nothing before the pick.
- Import: 2905 classic spells + 2 samples = 2907 shipped spell entries.
Run: python Wp_claude/tests/model/test_pkg53a.py"""
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402
import race_packs as rp  # noqa: E402

from wp.catalog import store as cs  # noqa: E402
from wp.commands import CommandError, dispatch  # noqa: E402
from wp.commands.spell_cmds import new_spell_price  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model.character import Character, Item  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg53a")
ROOT = os.path.join(HERE, "..", "..", "..")
KLEM = os.path.join(HERE, "..", "characters", "clementine.json")
SPELLS = {e["id"]: e for e in cs.load_shipped("spells").entries}


def klem():
    return cio.load(KLEM)


def cast(ch, **kw):
    r = dispatch(ch, "cast_spell", **kw)
    return r.state, r.info


def _klem_cast():
    ch = replace(klem(), in_combat=True)
    c0, i0 = cast(ch, spid="daze")
    c1, i1 = cast(ch, spid="sleep")
    return ((ch.mana.current - c0.mana.current, ch.balance_current - c0.balance_current, i0["cost"].overload),
            (ch.mana.current - c1.mana.current, ch.balance_current - c1.balance_current, i1["cost"].overload),
            new_spell_price(ch, 0), new_spell_price(ch, 1))


S.case("klem-cast", "Klementin: circle 0 (Daze) mana 0 balance 0 overload 4; circle 1 (Sleep) 1 / 1 / 2; prices 8 / 13",
       ((0, 0, 4), (1, 1, 2), 8, 13))(_klem_cast)

ARMOR = Item("robe", "Robe", equipped=True, slot="body", spell_penalty_mana=2)


def mage():
    ch = ck.packed(ck.pack(ck.hero(stats={"int": 14}), "volshebnik_1").state, "volsh_bond_armor")
    ch = dispatch(ch, "set_class_numbers", caster="mana", mana=6).state
    ch = replace(ch, level=3, balance_current=5, mana=replace(ch.mana, current=6), items=(ARMOR,))
    return ch


def _focus_armor():
    ch = mage()
    off, i_off = cast(ch, circle=1)
    text = next(e.condition for f in ch.feats if f.fid == "volsh_bond_armor_2" for e in f.effects)
    on = dispatch(ch, "set_manual_condition", text=text[len("manual:"):], on=True).state
    cast_on, i_on = cast(on, circle=1)
    return ((ch.mana.current - off.mana.current, ch.balance_current - off.balance_current, i_off["penalty"]),
            (on.mana.current - cast_on.mana.current, on.balance_current - cast_on.balance_current, i_on["penalty"]))


S.case("focus-armor", "owner decision 4: armor penalty 2: off 3 mana / 1 balance; in the focus armor the normal 1 / 1",
       ((3, 1, 2), (1, 1, 0)))(_focus_armor)


def _no_double():
    ch = replace(klem(), in_combat=True)
    a, _ = cast(ch, spid="sleep")
    b, _ = cast(a, spid="sleep")
    return ch.mana.current - a.mana.current, a.mana.current - b.mana.current, ch.overload, b.overload - ch.overload


S.case("no-double", "two casts of Sleep: 1 mana each (no double charge), overload 2 + 2", (1, 1, 0, 4))(_no_double)


def _short():
    ch = klem()
    ch = replace(ch, mana=replace(ch.mana, current=0))
    try:
        cast(ch, spid="sleep")
    except CommandError as e:
        return e.reason, tuple(e.params.get("values", ())), ch.mana.current
    return "allowed", (), ch.mana.current


# package 54 (owner decision 2, Q392 closed): the package 53 "warn and spend to 0" is reverted: the cast is refused
S.case("short", "no mana: the cast is refused not_enough_mana (1 needed, 0 there), nothing spent",
       ("not_enough_mana", (1, 0), 0))(_short)


def _catalog_card():
    ch = Character(training=2000)
    e = SPELLS["acid_arrow"]
    after = dispatch(ch, "catalog_buy", kind="spells", entry=e).state
    sp = after.spells[-1]
    return (sp.circle, sp.school, sp.range, sp.duration, sp.save, sp.sr, sp.book, sp.source, sp.cost,
            2000 - after.training)


# circle 2 (sorcerer/wizard 2); price 20 + 10 * 4 = 60, no book class here -> full price 60
S.case("catalog-buy", "Buy Acid Arrow: the card is copied, the price 60 (circle 2) is paid",
       (2, "conjuration (creation)", "long (400 ft. + 40 ft./level)", "1 round + 1 round per three levels", "none", "no",
        "PFRPG Core", "catalog:acid_arrow", 60, 60))(_catalog_card)


def _edit_reload():
    ch = replace(klem(), training=200, level=2)       # the mana level 2 allows an own cost of 2 (Q49)
    ch = dispatch(ch, "edit_entry", collection="spells", oid="sleep", range="30 ft.", mana_cost=2).state
    ch = dispatch(ch, "buy_spell_upgrade", spid="sleep", name="Range").state
    after, _ = cast(ch, spid="sleep")
    path = os.path.join(tempfile.mkdtemp(), "klem.json")
    cio.save(ch, path)
    back = next(s for s in cio.load(path).spells if s.spid == "sleep")
    return (back.range, back.mana_cost, [(u.name, u.slots) for u in back.upgrades], ch.mana.current - after.mana.current)


S.case("edit-upgrade-reload", "Edit Sleep (range, own cost 2), upgrade Range (1 slot): saved and reloaded; cast costs 2",
       ("30 ft.", 2, [("Range", 1)], 2))(_edit_reload)


def _upgrade_price():
    ch = replace(klem(), training=200)
    a = dispatch(ch, "buy_spell_upgrade", spid="daze", name="Range")
    b = dispatch(ch, "buy_spell_upgrade", spid="sleep", name="Range")
    return a.info["cost"], b.info["cost"], a.info["slots"]


S.case("upgrade-price", "upgrade: circle 0 = 25, circle 1 = 50, 1 slot", (25, 50, 1))(_upgrade_price)


def _mordon():
    ch = dispatch(Character(training=2000), *rp.pack("mordon")[:1], **rp.pack("mordon")[1]).state
    fid = "mordon_stats"
    before = (dv.ability_current(ch, "str"), dv.ability_current(ch, "int"))
    after = dispatch(ch, "set_ability_choice", fid=fid, value="str").state
    feat = next(f for f in after.feats if f.fid == fid)
    return before, (dv.ability_current(after, "str"), dv.ability_current(after, "int")), feat.choice_kind, feat.source


S.case("mordon", "Mordon: Int -2 always; +2 Str only after the pick; the race is the source",
       ((10, 8), (12, 8), "stat", "race:mordon"))(_mordon)


def _import():
    classic = [e for e in SPELLS.values() if e.get("module") == "classic"]
    circles = sorted({int(e["circle"]) for e in classic})
    return len(SPELLS), len(classic), circles, SPELLS["fireball"]["circle"], SPELLS["wish"]["circle"]


S.case("import", "the spell catalog: 2907 entries, 2905 classic, circles 0-9; Fireball 3, Wish 9; package 57: + 287 psionic powers = 3194",
       (3194, 2905, list(range(10)), 3, 9))(_import)

if __name__ == "__main__":
    sys.exit(S.run())

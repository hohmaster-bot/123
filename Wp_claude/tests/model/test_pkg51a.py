"""Package 51 P1 / P2 (core): the owner answers of 2026-12-08.
- Q380 (owner: "Mana - eto istochnik iz klassa. Kak i BBA, kak i bazovye spasbroski (ot klassa + modifikatory statov +
  ostal'noe)"): BAB, base saves, caster type and class mana are numbers of the CLASS RECORD (set_class_numbers);
  Sources name the class; Klementin keeps mana 8 = 6 race (Magicheskoe telo) + 2 class, Will +2.
- G2: set_hp_roll is capped by the class die (Volshebnik d4).
- G3: a choice ability may ask a stat ("+2 to a stat of the player's choice": target stat:@choice).
- Q377 (owner: "Klem poluchaet v svoyu knigu ODNO zaklinanie maks. kruga za to, chto vzyal sebe professionalizm. Ono
  nichego ne stoilo"): learn_spell source professionalism is free, one per purchase, warned when none is left.
- G4 / Q381: cast_spell of a spell id; the cantrip spends the class cantrip charge (5 a day); Magiya v dospehah
  (manual condition ticked) makes the cast cost no balance; the spell DC = 10 + Int mod + circle (class number).
Numbers by hand: RULES/classes_magic.md "Spell cost": circle 1 = 1 mana, balance = mana cost, overload = actions (2);
cantrip overload 2 x 2 = 4, 0 mana; balance short -> OT = missing, pain +1, DC 10 + 2 * OT; training.md new spell
20 + 10 * circle^2 = 30 at circle 1. Klementin: Int 14 (+2) -> spell DC 12 + circle.
Run: python Wp_claude/tests/model/test_pkg51a.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402
import make_clementine as mk  # noqa: E402

from wp.commands import dispatch  # noqa: E402
from wp.model import class_view as cv  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import rule_set  # noqa: E402
from wp.model import sources  # noqa: E402
from wp.model import stats_view as sv  # noqa: E402
from wp.model import usage as us  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg51a")
CLEM = cio.load(mk.PATH)
VOLSH = "\u0412\u043e\u043b\u0448\u0435\u0431\u043d\u0438\u043a"


def mage(**numbers):
    ch = ck.pack(ck.hero(stats={"int": 14}), "volshebnik_1").state
    return dispatch(ch, "set_class_numbers", **numbers).state if numbers else ch


def _numbers():
    ch = mage(bab=1, fort=0, ref=0, will=2, caster="mana", mana=2)
    return (sv.save(ch, "will").total, sv.save(ch, "fort").total, ch.bab, dv.mana_pool(ch).max,
            rule_set.caster(ch), ch.save_base["will"])


# class will 2 + Wis 10 (0) = 2; fort 0; the sheet BAB stays 0 (the class holds 1); mana 0 + 2; caster from the class
S.case("class-numbers", "BAB / saves / mana / caster come from the class record, the sheet keeps none",
       (2, 0, 0, 2, "mana", 0))(_numbers)


def _bab():
    from wp.model import classes as klass
    return klass.bab(mage(bab=1)), klass.bab(mage())


S.case("class-bab", "BAB = the class bab (1), 0 when not typed", (1, 0))(_bab)


def _sources():
    ch = mage(will=2, mana=2)
    will = [(r["name"], r["value"]) for r in sources.view(ch, "will")["rows"] if r["id"] == "class"]
    mana = [(r["name"], r["value"]) for r in sources.view(ch, "mana_max")["rows"] if r["id"] == "class"]
    return will, mana


S.case("sources-class", "Sources name the class: Will 2 and mana 2 rows 'Volshebnik'",
       ([(VOLSH, 2)], [(VOLSH, 2)]))(_sources)


def _klem():
    rows = sources.view(CLEM, "mana_max")["rows"]
    counted = sum(r["value"] for r in rows if r["counted"])
    cls = [r["value"] for r in rows if r["id"] == "class"]
    return dv.mana_pool(CLEM).max, counted, cls, CLEM.mana.max, sv.save(CLEM, "will").total, CLEM.caster
    

# owner: mana 8 = 6 race + 2 class; Will +2; nothing stored in the sheet (mana base 0, caster None)
S.case("klementin", "Klementin: mana 8 (rows add up), class row 2, sheet mana 0, Will 2, no sheet caster",
       (8, 8, [2], 0, 2, None))(_klem)


def _no_class():
    return ck.refused(ck.hero(), "set_class_numbers", mana=2)


S.case("no-class", "set_class_numbers without a class is refused", "no_class")(_no_class)


def _keep():
    ch = mage(mana=2, will=2)
    ch = dispatch(ch, "set_class", class_id="volshebnik").state
    return ch.class_info.mana, ch.class_info.will


S.case("same-class-keeps", "set_class of the same class keeps the typed numbers", (2, 2))(_keep)


def _bad_caster():
    return ck.refused(mage(), "set_class_numbers", caster="wizard"), ck.refused(mage(), "set_class_numbers", mana=-1)


S.case("bad-values", "an unknown caster type and a negative mana are refused", ("invalid_value", "out_of_range"))(
    _bad_caster)


def _hp_roll():
    ch = mage()
    ok = dispatch(ch, "set_hp_roll", level=1, value=4).state.hp_rolls
    return ok, ck.refused(ch, "set_hp_roll", level=1, value=5), ck.refused(ch, "set_hp_roll", level=2, value=1)


# Volshebnik d4: 4 is allowed, 5 is above the die, level 2 has no roll yet
S.case("hp-roll-die", "set_hp_roll is capped by the class die (d4)", ((4,), "hit_die_hp_must", "no_hit_die_roll"))(
    _hp_roll)

STAT_ENTRY = {"id": "t_stat_choice", "race": "t_race", "name": "+2 to a stat", "choice": "stat",
              "effects": [{"target": "stat:@choice", "value": 2}]}


def _stat_choice():
    ch = dispatch(ck.hero(), "catalog_add", kind="race_abilities", entry=STAT_ENTRY).state
    fid = next(f.fid for f in ch.feats if f.choice_kind == "stat")
    before = dv.ability_current(ch, "con")
    after = dispatch(ch, "set_ability_choice", fid=fid, value="con").state
    view = dispatch(ch, "set_ability_choice", fid=fid, value="con").state
    from wp.model import ability_choice as ac
    return (before, dv.ability_current(after, "con"), ck.refused(ch, "set_ability_choice", fid=fid, value="luck"),
            [k for _f, _t, k, _c, _o in ac.view(view)], len(ac.view(ch)[0][4]))


# Con 10 -> 12 after the pick; an unknown stat is refused; the view lists the six stats
S.case("stat-choice", "a race ability with a stat choice: +2 Con after the pick",
       (10, 12, "not_found", ["stat"], 6))(_stat_choice)


def _prof_spell():
    ch = replace(mage(), professionalism=1)
    a = dispatch(ch, "learn_spell", name="Shield", circle=1, source="professionalism")
    b = dispatch(a.state, "learn_spell", name="Mage Armor", circle=1, source="professionalism")
    c = dispatch(ch, "learn_spell", name="Grease", circle=1, discount=False)
    return (ch.training - a.state.training, a.state.spells[-1].cost, a.state.spells[-1].source,
            a.info.get("warnings", ()),
            a.state.training - b.state.training, b.info.get("warnings"), ch.training - c.state.training)


# free (paid 0, the record cost 0), no warning; the 2nd with 1 purchase: free + warning; the training source pays
# 20 + 10 = 30
S.case("prof-spell", "the professionalism spell is free, 1 per purchase, then a warning",
       (0, 0, "professionalism", (), 0, ("prof_spell_none_left",), 30))(_prof_spell)


def _cast():
    ch = replace(CLEM, overload=0, in_combat=True)
    r = dispatch(ch, "cast_spell", spid="expeditious_retreat")
    n = r.state
    return (CLEM.mana.current - n.mana.current, ch.balance_current - n.balance_current, n.overload,
            cv.spell_dc(CLEM, 1), r.info["result"].concentration_dc)


# circle 1: mana -1, balance -1, overload +2; DC 10 + Int 2 + circle 1 = 13; enough balance: no concentration
S.case("cast", "Klementin casts Expeditious Retreat: mana -1, balance -1, overload 2, spell DC 13",
       (1, 1, 2, 13, None))(_cast)


def _short():
    ch = replace(CLEM, balance_current=0, overload=0)
    res = dispatch(ch, "cast_spell", spid="expeditious_retreat").info["result"]
    return res.ot_gained, res.pain_gained, res.concentration_dc


# balance 0, cost 1: OT 1, pain 1, DC 10 + 2 * 1 = 12
S.case("cast-short", "too little balance: OT 1, pain 1, concentration DC 12", (1, 1, 12))(_short)


def _cantrip():
    ch = replace(CLEM, overload=0, in_combat=True)
    feat = next(f for f in ch.feats if f.fid == "volsh_spellcasting")
    r = dispatch(ch, "cast_spell", circle=0)
    left = us.charges("feat", next(f for f in r.state.feats if f.fid == "volsh_spellcasting"))
    empty = ch
    for _ in range(us.charges("feat", feat)[0]):
        empty = dispatch(empty, "cast_spell", circle=0).state
    return (us.charges("feat", feat), left, r.state.overload, CLEM.mana.current - r.state.mana.current,
            ck.refused(empty, "cast_spell", circle=0))


# 5 a day -> 4; overload 2 x 2 = 4; no mana; the 6th cantrip is refused
S.case("cantrip", "a cantrip spends 1 of 5 cantrip charges, overload 4, no mana; refused at 0",
       ((5, 5), (4, 5), 4, 0, "not_enough_charges_have"))(_cantrip)


def _armor():
    ch = ck.packed(mage(caster="mana", mana=2), "volsh_bond_armor")
    ch = replace(ch, balance_current=3, mana=replace(ch.mana, current=2))
    off = dispatch(ch, "cast_spell", circle=1).state
    text = next(e.condition for f in ch.feats if f.fid == "volsh_bond_armor_2" for e in f.effects)
    on = dispatch(ch, "set_manual_condition", text=text[len("manual:"):], on=True).state
    cast = dispatch(on, "cast_spell", circle=1).state
    return ch.balance_current - off.balance_current, on.balance_current - cast.balance_current, \
        on.mana.current - cast.mana.current


# Package 53 (owner, Q383): the focus armor removes only the armor extra cost; the normal cost is paid:
# off -> balance -1; ticked ("v svoyom dospehe-fokuse") -> balance -1 too, mana -1 (no armor penalty here)
S.case("armor-magic", "Magiya v dospehah (package 53, Q383): the normal circle cost is paid in the focus armor",
       (1, 1, 1))(_armor)

if __name__ == "__main__":
    sys.exit(S.run())

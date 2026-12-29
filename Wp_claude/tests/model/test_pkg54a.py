"""Package 54 (core): class progression and manual class setup, max circle, cast refused when short, metamagic feats,
armor and magic, the circle of a database spell, spell damage with level scaling, the armor AC variable.
Numbers by hand (the class texts RULES/classes_src, RULES/classes_magic.md "Spell cost", spells.md "Metamagic",
gear.md "Armor", training.md):
- the class tables (column "Krug zaklinanij" / "Magicheskaya energiya"): Volshebnik level 1 = circle 1, mana 2;
  level 5 = 3 / 16; level 17 = 9 / 184. Koldun level 5 = circle 2, mana 19. Otstupnik level 5 = circle 2, mana 6.
- Klementin (Volshebnik 1): max circle 1, class mana 2 + Ragmal 6 = mana max 8.
- the manual setup: own class, progression Otstupnik, mana by hand 7: level 5 = circle 2, mana 7 ("vruchnuyu");
  own progression 1, 1, 2 ...: level 3 = circle 2.
- a wizard school "udvoennyj maksimal'nyj krug": level 5 (circle 3): overload 5 < 6 warns, 6 does not;
  Vzryv bar'era 3 * circle = 9; Magicheskij klinok min(overload 5, circle 3) = 3;
  Neostanovimoe chudovishche: +2 * 3 = +6 to every stat (Str 10 -> 16).
- not enough mana (Sleep circle 1 = 1 mana, mana 0): refused "not_enough_mana" (1 needed, 0 there), nothing spent;
  a slot caster without a circle 1 slot: refused "no_slot_circle".
- metamagic: Empower (+2 circles) on Sleep (circle 1, mana 1) at level 5: circle 3, mana 1 + 2 * 2 = 5, balance 5,
  overload 2 (mage, standard action); Heighten (+1..+8 on circle 1) = 8 options; Maximize Fireball at level 5:
  5d6 max = 30.
- a learned metamagic upgrade (2 slots) changes no cost: Sleep stays mana 1.
- armor (penalty 2, failure 20%): a mana caster pays 1 + 2 = 3 mana, no failure chance; a slot caster: chance 20%.
- Fireball bought as circle 3: price 20 + 10 * 9 = 110, cast 5 mana; as circle 4: 20 + 160 = 180, cast 7 mana.
- Fireball damage 1d6 per level, max 10: level 5 = 5d6, level 12 = 10d6; Magic Missile level 9 = 5d4 + 5.
- Bunkernaya zashchita cap = 2 x armor AC bonus 4 = 8.
Run: python Wp_claude/tests/model/test_pkg54a.py"""
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.catalog import store as cs  # noqa: E402
from wp.commands import CommandError, dispatch  # noqa: E402
from wp.core.damage import Pool  # noqa: E402
from wp.model import classes as klass  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import spell_damage as sdm  # noqa: E402
from wp.model import spell_view as sv  # noqa: E402
from wp.model.character import Character, Item  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg54a")
KLEM = os.path.join(HERE, "..", "characters", "clementine.json")
SPELLS = {e["id"]: e for e in cs.load_shipped("spells").entries}
FEATS = {e["id"]: e for e in cs.load_shipped("feats").entries}


def klem(**kw):
    return replace(cio.load(KLEM), **kw)


def classed(cid, level):
    ch = dispatch(ck.hero(), "set_class", class_id=cid).state
    return replace(ch, level=level)


def reason(ch, name, **kw):
    try:
        dispatch(ch, name, **kw)
    except CommandError as e:
        v = e.params.get("values", ())
        return e.reason, tuple(v) if isinstance(v, (list, tuple)) else v
    return "allowed", ()


def _klem():
    ch = klem()
    return klass.max_circle(ch), klass.mana(ch), dv.mana_pool(ch).max


S.case("klem", "Klementin (Volshebnik 1): max circle 1, class mana 2, mana max 2 + 6 = 8", (1, 2, 8))(_klem)


def _tables():
    out = []
    for cid, lvl in (("volshebnik", 1), ("volshebnik", 5), ("volshebnik", 17), ("koldun", 5), ("otstupnik", 5)):
        ch = classed(cid, lvl)
        out.append((cid, lvl, klass.max_circle(ch), klass.mana(ch)))
    return out


S.case("tables", "each class its OWN table: wizard 1 = 1/2, 5 = 3/16, 17 = 9/184; Koldun 5 = 2/19; Otstupnik 5 = 2/6",
       [("volshebnik", 1, 1, 2), ("volshebnik", 5, 3, 16), ("volshebnik", 17, 9, 184), ("koldun", 5, 2, 19),
        ("otstupnik", 5, 2, 6)])(_tables)


def _manual():
    ch = dispatch(ck.hero(), "set_own_class", name="Moj otstupnik").state
    before = klass.max_circle(ch)
    ch = dispatch(ch, "set_class_magic", progression="otstupnik", mana_mode="manual", mana=7).state
    ch = replace(ch, level=5)
    path = os.path.join(tempfile.mkdtemp(), "own.json")
    cio.save(ch, path)
    back = cio.load(path)
    own = dispatch(back, "set_class_magic", progression="own", circle_table=[1, 1, 2, 2, 3]).state
    return (before, klass.max_circle(back), klass.mana(back), klass.mana_mode(back), klass.max_circle_source(back),
            klass.max_circle(replace(own, level=3)), klass.max_circle_source(own)[0])


S.case("manual", "own class: no table -> None; progression Otstupnik + mana by hand 7, saved and reloaded: level 5 "
       "circle 2, mana 7 (manual); own table 1, 1, 2: level 3 = 2", (None, 2, 7, "manual", ("progression", "\u041e\u0442\u0441\u0442\u0443\u043f\u043d\u0438\u043a"),
                                                                      2, "own"))(_manual)


def _manual_refused():
    ch = dispatch(ck.hero(), "set_own_class", name="X").state
    return (reason(ck.hero(), "set_class_magic", mana=3)[0], reason(ch, "set_class_magic", progression="nope")[0],
            reason(ch, "set_class_magic", progression="own", circle_table=[1, 10])[0],
            reason(ch, "set_class_magic", mana_mode="dice")[0])


S.case("manual-refused", "no class / no such table / circle 10 / a bad mana mode are refused",
       ("no_class", "not_found", "circle_out_of_range", "invalid_value"))(_manual_refused)


def wizard5(**kw):
    ch = ck.taken(classed("volshebnik", 5), "volsh_school_abjuration_2", "volsh_bond_weapon_2",
                  "volsh_school_transmutation_2")
    return replace(ch, **kw)


def _school():
    low = dispatch(wizard5(overload=5), "use_active", fid="volsh_school_abjuration_2", aid="drop_mark")
    ok = dispatch(wizard5(overload=6), "use_active", fid="volsh_school_abjuration_2", aid="drop_mark")
    ch = wizard5(overload=5)
    return (low.info.get("warnings"), low.info.get("overload_needed"), ok.info.get("warnings"),
            ck.number(ch, "barrier_cut"), ck.number(ch, "blade_melee"))


S.case("school", "level 5 (circle 3): overload 5 < 6 warns, 6 not; 3 x circle = 9; blade min(5, 3) = 3",
       (("active_overload_low",), 6, None, 9, 3))(_school)


def _unstoppable():
    ch = wizard5()
    on = dispatch(ch, "activate_status", sid="volsh_unstoppable").state
    return dv.ability_current(ch, "str"), dv.ability_current(on, "str"), dv.ability_current(on, "cha")


S.case("unstoppable", "Neostanovimoe chudovishche: +2 x circle 3 = +6 to the stats (10 -> 16)", (10, 16, 16))(_unstoppable)


def _short():
    ch = klem(mana=Pool(current=0, max=0))
    slots = Character(caster="slots", level=3)
    return reason(ch, "cast_spell", spid="sleep"), reason(slots, "cast_spell", circle=1)


S.case("short-refused", "no mana: refused not_enough_mana (1 needed, 0 there), nothing spent; no slot: no_slot_circle",
       (("not_enough_mana", (1, 0)), ("no_slot_circle", (1,))))(_short)


class Stub:
    """The session part spell_data reads (the open character)."""

    def __init__(self, ch):
        self.character = ch


def with_feat(ch, fid):
    return dispatch(ch, "catalog_add", kind="feats", entry=FEATS[fid]).state


def _metamagic():
    from wp.app import spell_data as sd
    ch = klem(level=5, balance_current=10, in_combat=True)
    s0 = Stub(ch)
    none = sd.metamagic_options(s0, "sleep")
    ch = with_feat(with_feat(ch, "empower_spell"), "heighten_spell")
    s0.character = ch
    opts = sd.metamagic_options(s0, "sleep")
    o = sd.metamagic_offer(s0, "sleep", "empower_spell", 2)
    r = dispatch(ch, "cast_spell", spid="sleep", metamagic="empower_spell")
    heighten = [x for x in opts if x[0] == "heighten_spell"]
    return (len(none), (o["circle"], o["mana"], o["balance"], o["overload"]),
            (ch.mana.current - r.state.mana.current, r.info["circle"]), len(heighten),
            reason(ch, "cast_spell", spid="sleep", metamagic="nope")[0])


S.case("metamagic", "no feat: no option; Empower on Sleep: circle 3, mana 5, balance 5, overload 2; the cast spends 5; "
       "Heighten +1..+8 = 8 options; an unknown feat is refused",
       (0, (3, 5, 5, 2), (5, 3), 8, "no_metamagic"))(_metamagic)


def _maximize():
    from wp.app import spell_data as sd
    ch = dispatch(Character(training=2000, level=5), "catalog_add", kind="spells", entry=SPELLS["fireball"]).state
    ch = with_feat(ch, "maximize_spell")
    s0 = Stub(ch)
    f = next(x for x in ch.feats if x.fid == "maximize_spell")
    return sd.damage(s0, ch.spells[-1], f.metamagic)


S.case("maximize", "Maximize Fireball at level 5: 5d6 at the maximum 30", ((5, 6, 0, "fire", 100, True, 30),))(_maximize)


def _upgrade_no_cost():
    ch = klem(training=500, level=3)
    up = dispatch(ch, "buy_spell_upgrade", spid="sleep", name="Empower", metamagic=2).state
    a = dispatch(ch, "cast_spell", spid="sleep")
    b = dispatch(up, "cast_spell", spid="sleep")
    return a.info["cost"].mana, b.info["cost"].mana, [u.slots for s in up.spells if s.spid == "sleep" for u in s.upgrades]


S.case("upgrade-no-cost", "a learned metamagic upgrade (2 slots) is part of the spell: Sleep stays 1 mana", (1, 1, [2]))(
    _upgrade_no_cost)


ARMOR = Item("plate", "Plate", equipped=True, slot="body", armor=4, spell_penalty_mana=2, spell_failure_pct=20)


def _armor():
    ch = klem(level=5, items=(ARMOR,))
    r = dispatch(ch, "cast_spell", spid="sleep")
    divine = Character(caster="slots", level=5, items=(ARMOR,))
    return (ch.mana.current - r.state.mana.current, sv.view(ch).failure_applies, sv.view(ch).failure_pct,
            sv.view(divine).failure_applies, sv.view(divine).failure_pct)


S.case("armor", "mana caster in armor: 1 + 2 = 3 mana, no failure chance; slot caster: chance 20%",
       (3, False, 0, True, 20))(_armor)


def _buy_circle():
    out = []
    for c in (3, 4):
        ch = Character(training=2000, caster="mana", level=9, mana=Pool(current=20, max=20), balance_current=20)
        r = dispatch(ch, "catalog_buy", kind="spells", entry=SPELLS["fireball"], circle=c)
        sp = r.state.spells[-1]
        cast = dispatch(r.state, "cast_spell", spid=sp.spid)
        out.append((sp.circle, r.info["cost"], cast.info["cost"].mana, "wizard 3" in sp.levels))
    return out


S.case("buy-circle", "Fireball as circle 3: price 110, cast 5; as circle 4: price 180, cast 7; the class levels kept",
       [(3, 110, 5, True), (4, 180, 7, True)])(_buy_circle)


def _above_max():
    ch = klem(training=2000)
    r = dispatch(ch, "catalog_add", kind="spells", entry=SPELLS["fireball"])
    lr = dispatch(ch, "learn_spell", name="Own", circle=1)
    return r.info.get("warnings"), lr.info.get("warnings")


S.case("above-max", "Klementin (max circle 1): Fireball (3) is taken with a warning; a circle 1 spell without",
       (("spell_above_max_circle",), None))(_above_max)


def _damage():
    fire = cio_spell("fireball")
    mm = cio_spell("magic_missile")
    return ([(sdm.component(d, lvl)["dice_count"], d.die_size) for lvl in (5, 12) for d in fire.damage],
            [(c["dice_count"], c["die_size"], c["flat"]) for c in (sdm.component(d, 9) for d in mm.damage)])


def cio_spell(eid):
    ch = dispatch(Character(training=2000), "catalog_add", kind="spells", entry=SPELLS[eid]).state
    return ch.spells[-1]


S.case("damage", "Fireball 1d6 per level, max 10: level 5 = 5d6, level 12 = 10d6; Magic Missile level 9 = 5d4+5",
       ([(5, 6), (10, 6)], [(5, 4, 5)]))(_damage)


def _bunker():
    ch = ck.taken(classed("volshebnik", 5), "volsh_bond_armor_3")
    worn = replace(ch, items=(ARMOR,), overload=3)
    return ck.number(ch, "bunker_cap"), ck.number(worn, "bunker_cap"), ck.number(worn, "bunker")


S.case("bunker", "Bunkernaya zashchita cap = 2 x armor AC bonus: no armor 0, armor 4 -> 8; per turn = overload 3",
       (0, 8, 3))(_bunker)

if __name__ == "__main__":
    sys.exit(S.run())

"""Package 55 (core): the item qualification level, the training catalog, the feat Gramotnost', the class mana without
a table, the metamagic cost, Dozhd' magii, fast healing / regeneration at zero initiative.
Numbers by hand (RULES/training.md, gear.md "Qualification", classes.md, spells.md "Metamagic", resources.md "Zero
initiative phase", the class tables of RULES/classes.md "Owner decisions package 54"):
- qualification of THIS item, 50 per level: level 1 = 50 (1000 -> 950), level 3 at once from 0 = 150 (1000 -> 850);
  N 3 bought 1 = "missing" (warn), bought 3 = not missing; the sample entry "Kvalifikaciya (obrazec)" is gone.
- the training catalog runs the purchase commands: +1 reaction (1 -> 2) = 200 x 2 = 400; Str 10 -> 11 (mod 0) =
  150 x max(1, 0) = 150; a language 3 projects = 30 x 3 = 90; armor none -> light 250; shield 100; base point 100;
  seed 200; attention course 200; maneuver 250; a spell of circle 2 = 20 + 10 x 4 = 60; comfort 2 at level 1 =
  2 x (1 + 1) x 5 = +20 training; Add of a purchase is refused (purchase_entry).
- Gramotnost': a catalog feat, price 100; Klementin owns it (cost 100) and no training "gramotnost"; his steps still
  pay 100 once ("Osoboe Gramotnost' 100").
- class mana (owner, Q393 changed): an own class has none (0, mode none); the circle progression Otstupnik does NOT
  bring a mana table (level 5: circle 2, mana 0); by hand 7 -> 7; table / mana progression on an own class refused;
  a catalog class without a table (sample_mage) has 0 by default; the mana table of Koldun chosen: level 5 = 19.
- metamagic (owner Q395): +2 mana per raised circle, any spell: cantrip +1 = circle 1, 2 mana; +3 = circle 3, 6
  mana (level 7, mana level 7); Sleep (1 mana) Empower +2 = 5 mana; the spell DC stays the spell's own; a slot
  caster spends a slot of the raised circle (Sleep +2 -> slot 3).
- Dozhd' magii: wizard 5 (circle 3): vulnerabilities 2 -> 3 + 2 = 5 missiles; none typed -> 3; -1 refused.
- zero initiative (owner: fast healing / regeneration in the order best for the player with respect to OT):
  HP 10/20, balance 0, bleed 3, fast healing 5: OT 3, pain 1, HP 12 (both orders the same, heals after);
  HP 20/20: after = 20, first would be 17 -> after (HP 20);
  dying HP -4 (loss 2), bleed 3, fast healing 5: after = OT 5, pain 2; first = heal to 1 (no longer dying),
  bleed -> -2, OT 3, pain 1 -> first wins;
  balance 0/10, regen 1, bleed 3, fast healing 5, HP 10: regen first -> balance 1, overflow 2: OT 2, HP 12;
  regeneration 2 + fast healing 3 = 5 HP; Neostanovimoe chudovishche (circle 3): fast healing 2 x 3 = 6.
Run: python Wp_claude/tests/model/test_pkg55a.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.catalog import store as cs  # noqa: E402
from wp.commands import CommandError, REGISTRY, dispatch  # noqa: E402
from wp.core import effects as ef  # noqa: E402
from wp.core import statuses as stt  # noqa: E402
from wp.core.damage import Pool, Vitals  # noqa: E402
from wp.core.effects import Status  # noqa: E402
from wp.core.tick import TickState, zero_initiative  # noqa: E402
from wp.model import classes as klass  # noqa: E402
from wp.model import class_view  # noqa: E402
from wp.model import gear_view as gv  # noqa: E402
from wp.model import items as itm  # noqa: E402
from wp.model import stats_view as stv  # noqa: E402
from wp.model.character import Character, Item  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg55a")
KLEM = os.path.join(HERE, "..", "characters", "clementine.json")
TRAININGS = {e["id"]: e for e in cs.load_shipped("trainings").entries}
FEATS = {e["id"]: e for e in cs.load_shipped("feats").entries}


def reason(ch, name, **kw):
    try:
        dispatch(ch, name, **kw)
    except CommandError as e:
        return e.reason
    return "allowed"


# ------------------------------------------------------------------ Part 1: the qualification of THIS item
RING = Item("ring", "Kol'co", qualification_n=3)


def _qual():
    ch = Character(training=1000, items=(RING,))
    one = dispatch(ch, "buy_item_qualification", iid="ring", to_level=1).state
    three = dispatch(ch, "buy_item_qualification", iid="ring", to_level=3).state
    full = dispatch(one, "buy_item_qualification", iid="ring", to_level=3).state
    return (one.training, itm.qualification_level(one.item("ring")), three.training,
            gv.requirement_marks(one, one.item("ring")), gv.requirement_marks(full, full.item("ring")))


S.case("qual-price", "50 per level of THIS item: level 1 = 50 (950); level 3 from 0 = 150 (850); N 3 bought 1 warns, "
       "bought 3 not", (950, 1, 850, (False, True), (False, False)))(_qual)
S.case("qual-sample-gone", "Q385: the duplicate entry 'Kvalifikaciya (obrazec)' is removed", False)(
    lambda: "qualification_sample" in TRAININGS)


def _item_field():
    return ("needs_qualification" in Item.__dataclass_fields__, "qualification_n" in Item.__dataclass_fields__)


S.case("qual-field", "the item field 'Kvalifikaciya' is the level (qualification_n); the name field is gone",
       (False, True))(_item_field)


# ------------------------------------------------------------------ Part 2: the training catalog
def hero(**kw):
    return ck.hero(**dict({"training": 2000}, **kw))


def bought(tid, ch=None, **params):
    ch = ch or hero()
    r = dispatch(ch, "catalog_buy", kind="trainings", entry=TRAININGS[tid], params=params)
    return ch.training - r.state.training


def _catalog_prices():
    return (bought("tr_reaction"), bought("tr_ability", name="str"), bought("tr_language", title="Elf", projects=3),
            bought("tr_armor_grade"), bought("tr_shield_grade"), bought("tr_base_point"), bought("tr_seed", name="A"),
            bought("tr_attention_course"), bought("tr_maneuver", name="Zahvat"), bought("tr_spell", name="X", circle=2),
            bought("tr_comfort", ch=hero(comfort_current=2), n=2))


S.case("catalog-prices", "reaction 400, Str 150, language x3 90, armor 250, shield 100, base 100, seed 200, "
       "attention 200, maneuver 250, spell circle 2 60, comfort 2 -> +20",
       (400, 150, 90, 250, 100, 100, 200, 200, 250, 60, -20))(_catalog_prices)


def _catalog_all():
    core = [e for e in TRAININGS.values() if e.get("module") == "core"]
    return (len(core), all(e.get("purchase") in REGISTRY for e in core), all(e.get("price_text") for e in core),
            all(e.get("text") for e in core))


S.case("catalog-entries", "23 core purchase trainings, each runs a registered command, each has the rule formula "
       "and a text", (23, True, True, True))(_catalog_all)


def _same_path():
    ch = hero()
    a = dispatch(ch, "buy_reaction").state
    b = dispatch(ch, "buy_training", training=TRAININGS["tr_reaction"]).state
    return (a.reactions, a.training, b.reactions, b.training,
            reason(ch, "catalog_add", kind="trainings", entry=TRAININGS["tr_reaction"]))


S.case("catalog-same-command", "DESIGN 7: the catalog training = the same command (2 reactions, 1600 both); Add of a "
       "purchase refused", (2, 1600, 2, 1600, "purchase_entry"))(_same_path)


def _fixed():
    """The window of a catalog purchase merges the entry's fixed parameters (tr_language_native: native = True)."""
    import tempfile
    from wp.app import purchase_forms as pf
    from wp.app.session import Session
    s = Session(tempfile.mkdtemp(), tempfile.mkdtemp())
    s.new("F", hero())
    (c1, p1), = pf.plan(s, pf.CATALOG + "tr_language_native", {"title": "Elf"})
    (c2, p2), = pf.plan(s, pf.CATALOG + "tr_language", {"title": "Elf", "projects": "3"})
    return c1, p1.get("native"), c2, p2.get("native")


def _no_price():
    """A catalog training that is not a purchase and has no price is refused, never bought for 0."""
    return reason(hero(), "buy_training", training={"id": "x", "name": "X", "module": "core", "price": ""})


S.case("no-price", "a catalog training without a price and without a purchase: refused no_price", "no_price")(_no_price)


S.case("catalog-fixed", "the purchase window of 'Novyj rodnoj yazyk' sends native = True; 'Novyj yazyk' native = False",
       ("buy_language", True, "buy_language", False))(_fixed)


# ------------------------------------------------------------------ Part 3: Gramotnost'
def _literacy():
    import make_clementine as mk
    k = cio.load(KLEM)
    f = next((x for x in k.feats if x.fid == "gramotnost"), None)
    _ch, steps = mk.build()
    paid = [c for _g, w, c in steps if w == "\u0413\u0440\u0430\u043c\u043e\u0442\u043d\u043e\u0441\u0442\u044c"]
    return (FEATS["gramotnost"]["cost"], FEATS["gramotnost"]["name"] == "\u0413\u0440\u0430\u043c\u043e\u0442\u043d\u043e\u0441\u0442\u044c",
            f is not None and f.cost, [t.tid for t in k.trainings if t.tid == "gramotnost"], paid, k.training)


S.case("literacy", "the feat Gramotnost' 100; Klementin has it (100), no training entry, paid once 100, 0 left",
       (100, True, 100, [], [100], 0))(_literacy)


# ------------------------------------------------------------------ Part 4: class mana without a table
def _own_mana():
    ch = dispatch(ck.hero(), "set_own_class", name="Moj").state
    none = (klass.mana(ch), klass.mana_mode(ch))
    prog = replace(dispatch(ch, "set_class_magic", progression="otstupnik").state, level=5)
    hand = dispatch(prog, "set_class_magic", mana_mode="manual", mana=7).state
    return (none, klass.max_circle(prog), klass.mana(prog), klass.mana(hand),
            reason(ch, "set_class_magic", mana_mode="table"), reason(ch, "set_class_magic", mana_progression="koldun"))


S.case("own-mana", "own class: none (0); progression Otstupnik level 5 = circle 2, mana STILL 0; by hand 7; table / "
       "mana progression refused", ((0, "none"), 2, 0, 7, "own_class_mana", "own_class_mana"))(_own_mana)


def _sample_mana():
    ch = replace(dispatch(ck.hero(), "set_class", class_id="sample_mage").state, level=5)
    circle = dispatch(ch, "set_class_magic", progression="volshebnik").state
    no_table = reason(circle, "set_class_magic", mana_mode="progression")   # the circles chose no mana table
    kol = dispatch(ch, "set_class_magic", mana_progression="koldun").state
    typed = dispatch(ch, "set_class_numbers", mana=4).state
    return (klass.mana(ch), klass.mana_mode(ch), klass.mana(circle), klass.mana(kol), klass.mana_source(kol),
            klass.mana(typed), klass.mana_mode(typed), no_table)


S.case("sample-mana", "a class without a table: 0 (none); the Volshebnik circles bring no mana (0); the Koldun mana "
       "table chosen: level 5 = 19; typed 4 = by hand; the mana by progression without a chosen mana table refused",
       (0, "none", 0, 19, ("progression", "\u041a\u043e\u043b\u0434\u0443\u043d"), 4,
                                                          "manual", "mana_progression_missing"))(_sample_mana)


# ------------------------------------------------------------------ Part 5: metamagic cost
def wizard(level, *feats):
    ch = replace(dispatch(ck.hero(), "set_class", class_id="volshebnik").state, level=level)
    for f in feats:
        ch = dispatch(ch, "catalog_add", kind="feats", entry=FEATS[f]).state
    ch = dispatch(ch, "learn_spell", name="Daze", circle=0).state
    ch = dispatch(ch, "learn_spell", name="Sleep", circle=1).state
    return dispatch(ch, "long_rest").state


def cast(ch, name, fid, up):
    sp = next(s for s in ch.spells if s.name == name)
    r = dispatch(ch, "cast_spell", spid=sp.spid, metamagic=fid, metamagic_up=up)
    return r.info["circle"], r.info["cost"].mana


class Stub:
    def __init__(self, ch):
        self.character = ch


def _metamagic():
    from wp.app import ui_data
    ch = wizard(7, "heighten_spell", "empower_spell")
    daze = next(s for s in ch.spells if s.name == "Daze")
    o = ui_data.cast_offer(Stub(ch), spid=daze.spid, metamagic="heighten_spell", metamagic_up=3)
    return (cast(ch, "Daze", "heighten_spell", 1), cast(ch, "Daze", "heighten_spell", 3),
            cast(ch, "Sleep", "empower_spell", 2), o["spell_dc"] == class_view.spell_dc(ch, 0), o["mana"])


S.case("metamagic", "cantrip +1 = circle 1, 2 mana; +3 = circle 3, 6 mana; Sleep +2 = circle 3, 5 mana; the DC stays "
       "the cantrip's own; the hover shows 6", ((1, 2), (3, 6), (3, 5), True, 6))(_metamagic)


def _slot_meta():
    ch = Character(caster="slots", level=5, slots={1: Pool(1, 1), 3: Pool(1, 1)})
    ch = dispatch(ch, "catalog_add", kind="feats", entry=FEATS["empower_spell"]).state
    r = dispatch(ch, "cast_spell", circle=1, metamagic="empower_spell")
    return r.info["cost"].slot_circle, r.state.slots[3].current, r.state.slots[1].current


S.case("metamagic-slots", "a slot caster: Sleep (circle 1) +2 uses a slot of circle 3 (3: 1 -> 0, 1 stays 1)",
       (3, 0, 1))(_slot_meta)


# ------------------------------------------------------------------ Part 6: Dozhd' magii
def _rain():
    ch = ck.taken(replace(dispatch(ck.hero(), "set_class", class_id="volshebnik").state, level=5, overload=6),
                  "volsh_school_evocation_2")
    from wp.model import actives as ac
    f = next(x for x in ch.feats if x.fid == "volsh_school_evocation_2")
    h = ac.hover(ch, f, f.actives[0])
    a = dispatch(ch, "use_active", fid=f.fid, aid="drop_mark", asked=2).info["asked"]
    b = dispatch(ch, "use_active", fid=f.fid, aid="drop_mark").info["asked"]
    return (h["ask"], h["ask_number"][1], a, b, reason(ch, "use_active", fid=f.fid, aid="drop_mark", asked=-1),
            tuple(v for _n, v in h["numbers"]))


S.case("rain", "circle 3: hover asks 'vulnerabilities' over 3; 2 vulnerabilities -> 3 + 2 = 5; none -> 3; -1 refused",
       ("vulnerabilities", 3, (3, 2, 5), (3, 0, 3), "out_of_range", (3,)))(_rain)


# ------------------------------------------------------------------ Part 7: zero initiative heals
def bleed(n=3):
    return Status("bleed", per_tick_hp=-n, duration=ef.TICKS, remaining=3)


def tick(hp=10, balance=0, regen=0, fh=0, rg=0, neg=None, blocked=True):
    t = TickState(vitals=Vitals(hp=Pool(hp, 20), balance=Pool(balance, 10)), statuses=(bleed(),), overload=0,
                  balance_regen=regen, negative_state=neg, regen_blocked=blocked and regen == 0,
                  fast_healing=fh, regeneration=rg)
    s, rep = zero_initiative(t)
    v = s.vitals
    return v.hp.current, v.balance.current, v.trauma, v.pain, rep.heal_first


S.case("fh-basic", "HP 10, balance 0, bleed 3, fast healing 5: HP 12, OT 3, pain 1 (heals after)",
       (12, 0, 3, 1, False))(lambda: tick(fh=5))
S.case("fh-full", "HP 20/20: after = 20 (first would waste it: 17)", (20, 0, 3, 1, False))(lambda: tick(hp=20, fh=5))
S.case("fh-dying", "dying HP -4: after = OT 5, pain 2; first: healed to 1 (not dying), bleed -> -2, OT 3, pain 1",
       (-2, 0, 3, 1, True))(lambda: tick(hp=-4, fh=5, neg=stt.DYING))
S.case("fh-regen", "balance 0/10, regen 1, bleed 3, fast healing 5: regen first, overflow 2: HP 12, OT 2, pain 1",
       (12, 0, 2, 1, False))(lambda: tick(regen=1, fh=5, blocked=False))
S.case("fh-both", "regeneration 2 + fast healing 3 = 5: HP 10 - 3 + 5 = 12", (12, 0, 3, 1, False))(
    lambda: tick(fh=3, rg=2))
S.case("fh-zero", "no fast healing: HP 10 - 3 = 7, OT 3", (7, 0, 3, 1, False))(lambda: tick(fh=0))
# the same case through the window numbers: tick(fh=5) is "fh-basic" above


def _monster():
    ch = ck.taken(replace(dispatch(ck.hero(), "set_class", class_id="volshebnik").state, level=5),
                  "volsh_school_transmutation_2")
    on = dispatch(ch, "activate_status", sid="volsh_unstoppable").state
    from wp.model import derived_view as dv
    low = replace(on, hp_current=dv.hp_max(on) - 10)
    r = dispatch(low, "tick")
    return stv.view(ch)["fast_healing"].total, stv.view(on)["fast_healing"].total, r.info["report"].healed


S.case("monster", "Neostanovimoe chudovishche (circle 3): fast healing 0 -> 2 x 3 = 6; the tick heals 6",
       (0, 6, 6))(_monster)

if __name__ == "__main__":
    sys.exit(S.run())

"""Package 59 (Sources and hovers, roadmap P54): the Sources data, numbers by hand from RULES.
- GP43 (source_names): an effect names its RECORD and its kind: a race ability (Feat.source race:<id>), a class
  ability (class:<id>), a feat, an item, a status, an injury, a training, the rule set; the Sources row carries it.
- GP31 base slots (gear.md "Base", training.md "Base points", modules.md Ranniag): stored 5; base points 2.0 (20
  tenths) -> +2 = 7 (training.md: "5 attention at the minimum -> 2.0 -> base slots 5 -> 7"); a race ability
  base_slots +3 -> 10, the row names the ability as a race ability; an item at the base (3 slots) -> used 3 of 10;
  the tower part 0 of 0 without the tower.
- GP28 comfort max (resources.md "Comfort": 5 + 5 x level): level 1 -> 10; level 3 -> 20; stored bonus 2 -> 22.
- GP41 load (gear.md "Bag": bag 30 + sword 20 + armor 50 + axe 15 = 115 L; the bag dropped -> 85 L; "Load display":
  Str 14 (+2) -> light 79 L, maximum 129 L): the load detail names every item with its L and its place; the dropped
  bag is marked "dropped"; the unload (gear.md "Belt (unload)": base 10 L): potions 3 x 2 L in it -> 6 of 10.
- GP42 CMB with the Finesse feat (combat.md "CMB = BAB + Str mod (with the Finesse feat: the better of Str / Dex)"):
  BAB 3, Str 10, Dex 18: CMB 3 + 4 = 7; the Dex row names the feat; without the feat the Str row (+0), CMB 3, no feat.
- the pain entries the engine writes ("balance damage overflow" ...) are named by i18n keys (GP43: no English text).
- every row of every number of a sample character adds up to the total (the Sources contract of package 34).
Run: python Wp_claude/tests/model/test_pkg59a.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
from _runner import Suite  # noqa: E402

from wp.core.effects import Effect, Status  # noqa: E402
from wp.core.injuries import Injury  # noqa: E402
from wp.core.pain import PainEntry  # noqa: E402
from wp.model import source_names as sn  # noqa: E402
from wp.model import sources as so  # noqa: E402
from wp.model.character import Ability, Character, Feat, Item  # noqa: E402
from wp.model.training_taken import TrainingTaken  # noqa: E402

S = Suite("test_pkg59a")
FINESSE_TITLE = "Fehtovanie"


def abilities(**scores):
    ab = dict(Character().abilities)
    for k, v in scores.items():
        ab[k] = Ability(v)
    return ab


def rows_of(ch, number):
    return {r["name"]: r for r in so.view(ch, number)["rows"]}


# ------------------------------------------------------------------ GP43: the record behind a source
RECORDS = Character(
    feats=(Feat("r1", "Race thing", source="race:human", effects=(Effect("save:fort", 2),)),
           Feat("c1", "Class thing", source="class:volsh", effects=(Effect("save:will", 1),)),
           Feat("f1", "Iron Will", effects=(Effect("save:will", 2),))),
    statuses=(Status("Bless", sid="st1"),), items=(Item("it1", "Ring"),),
    injuries=(Injury("Broken arm", "light", 5, jid="j1"),),
    trainings=(TrainingTaken("ragmal_mana", "Ragmal mana", 1),))

S.case("records", "a race ability, a class ability, a feat, a status, an item, an injury, a training by id and name",
       [("Race thing", "race"), ("Race thing", "race"), ("Class thing", "class"), ("Iron Will", "feat"),
        ("Bless", "status"), ("Ring", "item"), ("Broken arm", "injury"), ("Ragmal mana", "training"), None])(
    lambda: [sn.record(RECORDS, s) for s in ("r1", "Race thing", "c1", "Iron Will", "st1", "Ring", "j1",
                                             "training:ragmal_mana", "morale")])

S.case("records-rows", "the Sources rows of a save name the record kind: race ability +2 on Fort; class +1 and feat +2 "
       "on Will", ("race", 2, "class", 1, "feat", 2))(
    lambda: (rows_of(RECORDS, "fort")["Race thing"]["record"], rows_of(RECORDS, "fort")["Race thing"]["value"],
             rows_of(RECORDS, "will")["Class thing"]["record"], rows_of(RECORDS, "will")["Class thing"]["value"],
             rows_of(RECORDS, "will")["Iron Will"]["record"], rows_of(RECORDS, "will")["Iron Will"]["value"]))

# ------------------------------------------------------------------ GP31: base slots
BASE_FEAT = Feat("wide", "Wide base", source="race:ranniag", effects=(Effect("base_slots", 3),))
STRONG = Item("str", "Strong", carried=False, base_slot_cost=3)


def base_total(ch):
    v = so.view(ch, "base_slots")
    return v["total"], sum(r["value"] for r in v["rows"] if r["counted"])


S.case("base-start", "stored 5 -> 5 (rows add up)", (5, 5))(lambda: base_total(Character()))
S.case("base-points", "20 tenths = 2.0 base points -> 7", (7, 7))(lambda: base_total(Character(base_points_tenths=20)))
S.case("base-race", "+ a race ability base_slots +3 -> 10; the row is the ability, kind race",
       ((10, 10), 3, "race"))(
    lambda: (base_total(Character(base_points_tenths=20, feats=(BASE_FEAT,))),
             rows_of(Character(feats=(BASE_FEAT,)), "base_slots")["Wide base"]["value"],
             rows_of(Character(feats=(BASE_FEAT,)), "base_slots")["Wide base"]["record"]))
S.case("base-detail", "Strong at the base takes 3 of 10; the item named; no tower",
       (3, 10, False, (("Strong", 3, False),), (0, 0, False)))(
    lambda: (lambda d: (d["used"], d["max"], d["over"], d["items"], d["tower"]))(
        so.view(Character(base_points_tenths=20, feats=(BASE_FEAT,), items=(STRONG,)), "base_slots")["base"]))

# ------------------------------------------------------------------ GP28: comfort max
S.case("comfort", "package 61 (owner 2026-12-10): max 10: level 1 -> 10, level 3 -> 10, stored bonus 2 -> 12",
       (10, 10, 12))(lambda: tuple(so.view(c, "comfort_max")["total"] for c in (
           Character(level=1), Character(level=3), Character(level=3, comfort_bonus=2))))

S.case("comfort-rows", "level 3, bonus 2: the rule row 10 and the stored bonus 2, no floor row (package 61)",
       [("source.comfort_level", 10), ("source.comfort_bonus", 2)])(
    lambda: [(r["name"], r["value"]) for r in so.view(Character(level=3, comfort_bonus=2), "comfort_max")["rows"]
             if r["counted"]])
S.case("base-rows", "20 tenths: the stored row 5 and the base points row 2", [("source.base_bought", 5),
                                                                          ("source.base_points", 2)])(
    lambda: [(r["name"], r["value"]) for r in so.view(Character(base_points_tenths=20), "base_slots")["rows"]
             if r["counted"]])


# ------------------------------------------------------------------ GP41: load
GEAR = (Item("bag", "Bag", slot="back", weight_l=30), Item("sw", "Sword", kind="weapon", in_hands=True, weight_l=20),
        Item("ar", "Armor", slot="armor", equipped=True, weight_l=50), Item("ax", "Axe", kind="weapon", weight_l=15))


def load(ch):
    d = so.view(ch, "load")["load"]
    return d["carried"], d["light"], d["heavy"], sorted(d["items"])


S.case("load", "115 L: every item with its L and place; Str 14 -> light 79, maximum 129",
       (115, 79, 129, [("Armor", 50, "doll"), ("Axe", 15, "bag"), ("Bag", 30, "bag"), ("Sword", 20, "hands")]))(
    lambda: load(Character(abilities=abilities(str=14), items=GEAR)))
S.case("load-dropped", "the bag dropped: 85 L, the bag marked dropped (the axe is a weapon: counted)",
       (85, ("Bag", 30, "dropped")))(
    lambda: (lambda c: (load(c)[0], [x for x in load(c)[3] if x[0] == "Bag"][0]))(
        Character(abilities=abilities(str=14), items=GEAR, ignore_bag_weight=True)))
S.case("load-pouch", "3 potions x 2 L in the unload: 6 of 10", (6, 10, False))(
    lambda: so.view(Character(items=(Item("p", "Potion", weight_l=2, quantity=3, pouch=True, consumable=True),)),
                    "load")["load"]["pouch"])

# ------------------------------------------------------------------ GP42: Finesse
FIN = Feat("fin", FINESSE_TITLE, flags=("finesse",))


def cmb(ch):
    v = so.view(ch, "cmb")
    dex = next((r for r in v["rows"] if r["name"] == "source.stat_dex"), None)
    st = next(r for r in v["rows"] if r["name"] in ("source.stat_dex", "source.stat_str"))
    return v["total"], st["name"], st["value"], dex["via"] if dex is not None else ()


S.case("finesse", "BAB 3, Str 10, Dex 18 with Finesse: CMB 7, the Dex row names the feat",
       (7, "source.stat_dex", 4, (FINESSE_TITLE,)))(
    lambda: cmb(Character(bab=3, abilities=abilities(str=10, dex=18), feats=(FIN,))))
S.case("no-finesse", "without the feat: the Str row +0, CMB 3, no feat named",
       (3, "source.stat_str", 0, ()))(lambda: cmb(Character(bab=3, abilities=abilities(str=10, dex=18))))


S.case("pain-names", "pain entries written by the engine are named by i18n keys, a typed one as typed",
       ["source.pain_overflow", "source.pain_spell_balance", "wound"])(
    lambda: [r["name"] for r in so.view(Character(pain=(PainEntry(1, "balance damage overflow"),
                                                         PainEntry(1, "spell: balance short"),
                                                         PainEntry(1, "wound"))), "pain")["rows"]][:3])


# ------------------------------------------------------------------ the rows add up
def _all_add_up():
    bad = []
    for ch in (RECORDS, Character(base_points_tenths=20, feats=(BASE_FEAT, FIN), items=GEAR + (STRONG,))):
        for n in so.NUMBERS:
            v = so.view(ch, n)
            if n not in ("ot", "pain") and v["total"] != sum(r["value"] for r in v["rows"] if r["counted"]):
                bad.append(n)
    return bad


S.case("add-up", "every number: the counted rows add up to the total", [])(_all_add_up)

if __name__ == "__main__":
    sys.exit(S.run())

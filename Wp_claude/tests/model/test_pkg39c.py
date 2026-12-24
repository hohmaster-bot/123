"""Package 39 P3 (owner decisions 4, 5; D38): race abilities as catalog entries and Buy / Add of any entry a character
can hold. Numbers by hand from the data (race_abilities/ranniag.json: Mordon type 5 Goddess of Humanity, no price, 5
charges of -4, 1 reroll; its buy-out 500 training; feats.json Toughness cost 200, HP + max(3, level)).
Hero: every stat 10, training 2000.
Run: python Wp_claude/tests/model/test_pkg39c.py"""
import io
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import race_packs as rp  # noqa: E402

from wp.app import session as sm  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.catalog import race_catalog as rcat  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.commands import CommandError, dispatch  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import races  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.rules_data import rules as rd  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg39c")
TMP = tempfile.mkdtemp(prefix="wp39c_")
DATA = os.path.join(HERE, "data", "saved_p38_mordon.json")      # saved with the package 38 data (P3 start)


def entries(kind):
    return {e["id"]: json.loads(json.dumps(e)) for e in cs.load_shipped(kind).entries}


AB, FEATS, ITEMS, STATUSES, TRN = (entries(k) for k in ("race_abilities", "feats", "items", "statuses", "trainings"))
RACES = rcat.shipped()
M5, M5_OUT = "goddess_of_humanity", "goddess_of_humanity_buyout"


def hero(**kw):
    return Character(**dict(dict(training=2000), **kw))


def run(ch, name, **p):
    return dispatch(ch, name, **p).state


def ref(fn):
    try:
        fn()
    except CommandError as e:
        return e.reason
    return "no refusal"


def hp_max(ch):
    with rd.using(ch):
        return dv.hp_pool(ch).max


def add(ch, kind, eid, **kw):
    src = {"race_abilities": AB, "feats": FEATS, "items": ITEMS, "statuses": STATUSES, "trainings": TRN}[kind]
    return run(ch, "catalog_add", kind=kind, entry=src[eid], **kw)


def buy(ch, kind, eid, **kw):
    src = {"race_abilities": AB, "feats": FEATS, "items": ITEMS, "trainings": TRN}[kind]
    return run(ch, "catalog_buy", kind=kind, entry=src[eid], **kw)


# ---------------------------------------------------------------- decision 4: the data move
PACK = rp.params("mordon")["pack"]
# package 40 P3: the races kind is retired; the Mordon pack lists the 5 base parts and the 6 free abilities = 11
# (the histories and the buy-outs stay single entries)
S.case("refs", "decision 4 / package 40: the Mordon pack lists 11 abilities by reference (5 base parts first, no "
       "history)", (11, "race_abilities:mordon_stats", False, True))(
    lambda: (len(PACK["entries"]), PACK["entries"][0], "race_abilities:" + M5 in PACK["entries"],
             all(AB[r.split(":")[1]]["race"] == "mordon" for r in PACK["entries"])))
S.case("race-field", "decision 4: every race ability names its race; 65 Ranniag + 12 Godbound = 77; package 40: + 44 + 15 base "
       "parts = 136", (136, True, "mordon"))(lambda: (len(AB), all(e.get("race") for e in AB.values()), AB[M5]["race"]))
S.case("shared-id", "an ability id of two races keeps the id the character gets (silver elf vanguard -> vanguard)",
       ("silver_elf", "vanguard"))(
    lambda: (AB["vanguard_silver_elf"]["race"], rcat.ability(AB["vanguard_silver_elf"])["id"]))


# ---------------------------------------------------------------- decision 5: Add / Buy a race ability
def _add_m5():
    c = hero()
    a = add(c, "race_abilities", M5)
    f = a.feats[0]
    return [x.fid for x in a.feats], f.source, a.training, a.race_id, a.statuses, f.usage.charges_max, len(f.rerolls)


# Add type 5 only: one feat, source race:mordon, training 2000, no race, no race statuses; 5 charges, 1 reroll
S.case("add-m5", "decision 4: Add Mordon type 5 only -> that ability, nothing else of the race, training unchanged",
       (["goddess_of_humanity"], "race:mordon", 2000, "", (), 5, 1))(_add_m5)
# buy-out 500: 2000 -> 1500
S.case("buy", "decision 5: Buy the type 5 buy-out (500 training) after Add type 5: training 2000 -> 1500",
       (1500, 500))(lambda: (lambda b: (b.training, next(f for f in b.feats if f.fid == M5_OUT).cost))(
    buy(add(hero(), "race_abilities", M5), "race_abilities", M5_OUT)))
S.case("buy-poor", "decision 5: Buy without enough training (400 < 500) is refused with the reason", "not_enough_training")(
    lambda: ref(lambda: buy(add(hero(training=400), "race_abilities", M5), "race_abilities", M5_OUT)))
S.case("buy-no-price", "decision 5: type 5 has no price: Buy is refused (no_price), Add works", "no_price")(
    lambda: ref(lambda: buy(hero(), "race_abilities", M5)))
S.case("buy-needs", "decision 5: Buy checks the conditions (the buy-out needs type 5); Add has none: free, training "
       "2000", ("needs_ability", 2000))(
    lambda: (ref(lambda: buy(hero(), "race_abilities", M5_OUT)), add(hero(), "race_abilities", M5_OUT).training))


def _other_race():
    c = run(hero(), "pack_add", **rp.params("azana"))
    a = add(c, "race_abilities", M5)
    named = dispatch(a, "set_race_name", name="Moon").state
    changed = run(named, "pack_add", **rp.params("moon_elf"))
    return any(f.fid == M5 for f in changed.feats), next(f.source for f in changed.feats if f.fid == M5)


S.case("other-race", "decision 4: an ability of another race may be taken (Copying / Universality); package 40: "
       "renaming the race and adding another race pack keep it", (True, "race:mordon"))(_other_race)


def _wall():
    a = add(hero(), "race_abilities", "wall_of_bones", grants=[FEATS["toughness"]])
    t = next(f for f in a.feats if f.fid == "toughness")
    return t.held_by, t.cost, a.training


S.case("wall-grants", "the granted Toughness comes with Wall of Bones (held by it, cost 0)",
       ("feat:wall_of_bones", 0, 2000))(_wall)


# ---------------------------------------------------------------- other kinds
def _tough(level):
    c = hero(level=level)
    a = add(c, "feats", "toughness")
    return hp_max(a) - hp_max(c), a.training, a.feats[0].source


# HP + max(3, level): level 1 -> 3, level 7 -> 7; free
S.case("feat-add", "decision 5: Add the feat Toughness -> HP + max(3, level): level 1 +3, level 7 +7; training 2000",
       ((3, 2000, "catalog:toughness"), (7, 2000, "catalog:toughness")))(lambda: (_tough(1), _tough(7)))
S.case("feat-buy", "decision 5: Buy Toughness pays its price 200: 2000 -> 1800", 1800)(
    lambda: buy(hero(), "feats", "toughness").training)
S.case("item-add", "decision 5: Add an item -> in the inventory (source catalog:rope); items have no price: Buy is "
       "refused", (["rope"], "catalog:rope", "no_money_price"))(   # package 85: things take money
    lambda: (lambda a: ([i.iid for i in a.items], a.items[0].source, ref(lambda: buy(hero(), "items", "rope"))))(
        add(hero(), "items", "rope")))
S.case("status-add", "Add a status: inactive, source catalog:bleeding", (False, "catalog:bleeding"))(
    lambda: (lambda s: (s.active, s.source))(add(hero(), "statuses", "bleeding").statuses[0]))
S.case("training", "trainings: Buy checks the unlock (Ragmal mana needs magic_body); Add is free: 1 unit, training "
       "2000", ("training_locked", 1, 2000))(
    lambda: (ref(lambda: buy(hero(), "trainings", "ragmal_mana")),
             add(hero(), "trainings", "ragmal_mana").trainings[0].units, add(hero(), "trainings", "ragmal_mana")
             .training))
S.case("race-add", "package 40: the kind races is retired and a pack is not taken by catalog_add / catalog_buy "
       "(pack_add / pack_buy)", ("kind_not_taken", "kind_not_taken", "kind_not_taken"))(
    lambda: (ref(lambda: run(hero(), "catalog_add", kind="races", entry={"id": "mordon", "name": "M"})),
             ref(lambda: run(hero(), "catalog_add", kind="packs", entry=PACK)),
             ref(lambda: run(hero(), "catalog_buy", kind="packs", entry=PACK))))
S.case("not-taken", "a kind a character does not hold (damage types) is refused", "kind_not_taken")(
    lambda: ref(lambda: run(hero(), "catalog_add", kind="damage_types", entry={"id": "x", "name": "x"})))


# ---------------------------------------------------------------- undo and the journal (Session)
def _undo():
    s = sm.Session(os.path.join(TMP, "u", "characters"), os.path.join(TMP, "u", "settings"))
    s.new("Hero", hero())
    out = []
    for name, kind, eid in (("catalog_add", "race_abilities", M5), ("catalog_buy", "feats", "toughness"),
                            ("catalog_add", "items", "rope")):
        p = ui_data.take_params(s, kind, eid)
        r = s.dispatch(name, **p)
        line = s.character.log[-1]
        after = (len(s.character.feats), len(s.character.items), s.character.training)
        s.undo()
        out.append((r.ok, line.command, dict(line.result).get("added", ""), after,
                    (len(s.character.feats), len(s.character.items), s.character.training)))
    return out


S.case("undo", "decision 5: both are commands: a journal line (Add says added=free), undo puts everything back",
       [(True, "catalog_add", "free", (1, 0, 2000), (0, 0, 2000)),
        (True, "catalog_buy", "", (1, 0, 1800), (0, 0, 2000)),
        (True, "catalog_add", "free", (0, 1, 2000), (0, 0, 2000))])(_undo)


def _offer():
    s = sm.Session(os.path.join(TMP, "o", "characters"), os.path.join(TMP, "o", "settings"))
    s.new("Hero", hero())
    o5, out = ui_data.catalog_offer(s, "race_abilities", M5), ui_data.catalog_offer(s, "race_abilities", M5_OUT)
    og = ui_data.catalog_offer(s, "weapon_groups", "light_blades")
    return (o5["buy"].reason, o5["add"], out["buy"].reason, out["add"], og["buy"].reason, og["add"].reason)


S.case("offer", "decision 5: the dry run gives the reasons for the greyed buttons (no price; needs type 5; a kind not "
       "held)", ("no_price", None, "needs_ability", None, "kind_not_taken", "kind_not_taken"))(_offer)


def _race_tab():
    s = sm.Session(os.path.join(TMP, "r", "characters"), os.path.join(TMP, "r", "settings"))
    s.new("Hero", hero())
    p = ui_data.take_params(s, "packs", "mordon")
    r = s.dispatch(ui_data.take_command("packs", "add"), **p)
    v = s.view("race")
    return p["pack"]["id"], r.ok, [(rid, len(rows)) for rid, rows in v["groups"]], v["name"] == PACK["name"]


S.case("race-tab", "package 40: the Session resolves the Mordon pack (11 abilities) and the race view groups them "
       "under mordon; the race name = the pack name", ("mordon", True, [("mordon", 11)], True))(_race_tab)


# ---------------------------------------------------------------- old characters
def _old():
    with io.open(DATA, encoding="utf-8") as f:
        ch = cio.loads(f.read())
    v = races.view(ch)
    b = run(ch, rp.cmd("wall_of_bones_buyout"), **rp.ability("wall_of_bones_buyout"))
    return ([f.fid for f in ch.feats][-3:], ch.training, [(rid, len(rows)) for rid, rows in v["groups"]],
            hp_max(ch), b.training)


# saved in P3 before the move: Mordon (Con +2 -> 12, mod 1), Wall of Bones + Toughness + type 5; HP 8 + ... as the
# sheet computes it. Package 40: the race view groups the 10 race records of the old take (the race feat race_mordon,
# the 6 free abilities, Wall of Bones, Toughness, type 5); the buy-out (300) is bought from the catalog: 2000 -> 1700
S.case("old-save", "decision 4: a character saved before the move loads and keeps its abilities (no migration)",
       (["wall_of_bones", "toughness", "goddess_of_humanity"], 2000, [("mordon", 10)], True, 1700))(
    lambda: (lambda r: r[:3] + (r[3] == hp_max(_fresh_wall()),) + r[4:])(_old()))


def _fresh_wall():
    c = run(hero(), "pack_add", **rp.params("mordon"))
    c = run(c, rp.cmd("wall_of_bones"), **rp.ability("wall_of_bones"))
    return run(c, rp.cmd(M5), **rp.ability(M5))


if __name__ == "__main__":
    sys.exit(S.run())

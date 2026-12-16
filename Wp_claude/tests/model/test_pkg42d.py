"""Package 42 P4 (Q304): weapons, armor, shields and spells are taken from the catalog (catalog_add / catalog_buy):
weapons / armor / shields into the inventory as items with their stored fields (no weapon group mechanics; no
training price; package 69: Buy takes the money price, no_money_price without one), spells into the spell list (Spell: name, circle, classes, text,
source; Buy pays the new spell price). Weapon groups stay not taken (classes: package 45).
Hand numbers: a test Longsword (a user entry: 1d6 / 1d8, crit 19, 40 L); AC 10 + leather armor 2 = 12 (defense.md;
Dex 10 -> 0), max Dex 6, penalty -1; a light wooden shield +1 in the hands -> 13; training.md: a new spell
20 + 10 * circle^2: Light (circle 0) 20, Fire dart (circle 2) 60.
Run: python Wp_claude/tests/model/test_pkg42d.py"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model.character import Character  # noqa: E402

S = Suite("test_pkg42d")
TMP = tempfile.mkdtemp(prefix="wp_p42d_")
LONGSWORD = {"name": "Longsword", "kind": "weapon", "groups": ["basic_simple"], "damage_small": "1d6",
             "damage_medium": "1d8", "crit_range": 19, "crit_mult": 2, "dmg_type": "S", "hands": 1, "weight_l": 40}


def session(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    s.new("Hero", Character(training=2000))
    return s


def add(s, kind, eid, key="add"):
    return s.dispatch("catalog_" + key, **ui_data.take_params(s, kind, eid))


def _longsword():
    s = session("sword")
    r0 = s.catalog_command("weapons", "catalog_add_entry", fields=LONGSWORD)
    eid = r0.info.get("id", "longsword")
    load = s.view("items")["load"]["carried_l"]
    r = add(s, "weapons", eid)
    it = s.character.items[-1]
    got = (r.ok, it.name, it.kind, it.weight_l, it.damage_small, it.damage_medium, it.crit_range, it.groups,
           it.source, s.view("items")["load"]["carried_l"] - load)
    buy = ui_data.catalog_offer(s, "weapons", eid)["buy"].reason
    s.undo()
    return got, buy, [i.name for i in s.character.items if i.name == "Longsword"]


S.case("longsword", "Add a Longsword -> an inventory item: weapon, 40 L, 1d6 / 1d8 (text), crit 19, its group as a "
       "stored field, source catalog:<id>, load +40 L; Buy refused (no price in money: package 69); undo -> gone",
       ((True, "Longsword", "weapon", 40, "1d6", "1d8", 19, ("basic_simple",), "catalog:longsword", 40), "no_money_price",
        []))(_longsword)


def _armor():
    s = session("armor")
    before = dv.ac(s.character)
    add(s, "armor_shields", "leather_armor")
    it = s.character.items[-1]
    s.dispatch("equip_item", iid=it.iid)
    worn = dv.ac(s.character)
    add(s, "armor_shields", "light_wooden_shield")
    sh = s.character.items[-1]
    s.dispatch("equip_hands", iid=sh.iid)
    shield = dv.ac(s.character)
    return before, (it.armor, it.max_dex, it.skill_penalty, it.armor_type), worn, (sh.kind, sh.shield, sh.hands), \
        shield


S.case("armor", "leather armor: armor 2, max Dex 6, penalty -1, light; worn: AC 10 -> 12; a light wooden shield "
       "+1 in the hands -> 13", (10, (2, 6, -1, "light"), 12, ("shield", 1, 1), 13))(_armor)


def _spells():
    s = session("spells")
    r1 = add(s, "spells", "fire_dart")
    sp = s.character.spells[-1]
    again = add(s, "spells", "fire_dart")
    r2 = add(s, "spells", "light", "buy")
    t = s.character.training
    s.undo()
    return (r1.ok, sp.name, sp.circle, sp.source, sp.text.startswith("Test sample"), sp.cost), again.reason, \
        (r2.ok, t), (s.character.training, [x.spid for x in s.character.spells])


S.case("spells", "Add Fire dart -> the spell list (circle 2, the catalog text, cost 0); again -> refused; Buy Light "
       "(circle 0) -> 20: 2000 -> 1980; undo -> 2000, Fire dart only",
       ((True, "Fire dart", 2, "catalog:fire_dart", True, 0), "spell_already_taken", (True, 1980),
        (2000, ["fire_dart"])))(_spells)


def _spell_price():
    s = session("price")
    r = add(s, "spells", "fire_dart", "buy")
    return r.ok, s.character.training, s.character.spells[-1].cost


S.case("spell-price", "Buy Fire dart (circle 2): 20 + 10 * 4 = 60: 2000 -> 1940, cost 60", (True, 1940, 60))(
    _spell_price)


def _greyed():
    s = session("grey")
    offer = ui_data.catalog_offer(s, "classes", "sample_fighter")
    return [offer["add"], offer["buy"].reason, ui_data.catalog_offer(s, "weapon_groups", "contact")["add"].reason]


S.case("greyed", "weapon groups stay not taken; package 45: a class is taken by Add (free), Buy has no price",
       [None, "no_price", "kind_not_taken"])(_greyed)

if __name__ == "__main__":
    sys.exit(S.run())

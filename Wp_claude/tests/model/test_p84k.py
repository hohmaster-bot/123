"""Package 84 part A6: organisations (brands) of Ranniag - which one is active and what it gives, by the hand examples
of the package; the five shipped ones; take / tick / remove / press. Run: python Wp_claude/tests/model/test_p84k.py"""
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import ui_data  # noqa: E402
from wp.core import skills as sk  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import organisations as og  # noqa: E402
from wp.model.character import Character, Item  # noqa: E402

S = Suite("test_p84k")
TMP = tempfile.mkdtemp(prefix="wp_p84k_")
GACHA, KASHIT = "gacha", "kashit"


def entry(s, eid):
    return ui_data.catalog_entry(s, "organizations", eid)


def hero(tag):
    s = Session(os.path.join(TMP, tag, "c"), os.path.join(TMP, tag, "s"))
    s.character = Character(name="B", skills=(sk.Skill("survival", "wis"),), items=(
        Item("boots", "Boots", equipped=True), Item("cloak", "Cloak", equipped=True), Item("ring", "Ring", equipped=True),
        Item("potion", "Potion", pouch=True, quantity=1, consumable=True),
        Item("buff", "Buff", base_buff=True), Item("chest", "Chest"),
        Item("flask", "Flask", quantity=1, consumable=True)))
    s.dispatch("catalog_add", kind="mechanics", entry=ui_data.catalog_entry(s, "mechanics", "ranniag"))
    return s


def brand(s, iid, eid):
    s.dispatch("set_item_org", iid=iid, entry=entry(s, eid))


def oid(s, eid):
    return next(o.oid for o in s.character.organisations if o.source == "catalog:" + eid)


def survival(s):
    return dv.skill_bonus(s.character, "survival")


def hp(s):
    return dv.hp_max(s.character)


def active(s):
    org = og.active(s.character)
    return None if org is None else org.source.split(":")[1]


def change(s, iid, **fields):
    ch = s.character
    s.character = replace(ch, items=tuple(replace(i, **fields) if i.iid == iid else i for i in ch.items))


def _a1():
    s = hero("a1")
    base = survival(s), dv.bp_max(s.character)
    brand(s, "boots", GACHA)
    brand(s, "cloak", GACHA)
    one = active(s), survival(s) - base[0]
    s.dispatch("tick_org_line", oid=oid(s, GACHA), lid="monsters", on=True)
    two = dv.bp_max(s.character) - base[1]
    brand(s, "potion", KASHIT)
    three = (active(s), survival(s) - base[0], dv.bp_max(s.character) - base[1], len(og.marked(s.character)),
             tuple(s.character.organisations[0].ticked))
    change(s, "potion", pouch=False)                  # into the bag
    four = active(s)
    change(s, "potion", pouch=True, quantity=0)      # used up in the load bearing
    five = active(s)
    return one, two, three, four, five


S.case("a1", "A6: boots and cloak of Gacha worn, a ring without brand: active, Survival +2; tick 'Monsters 1+': BP max +1; "
       "a potion of Kashit in the load bearing: off, three stamps, Survival back, the tick stays; potion to the bag: still "
       "off (package 86: everything owned counts); used up: on",
       ((GACHA, 2), 1, (None, 0, 0, 3, ("monsters",)), None, GACHA))(_a1)


def _a2():
    """Package 86 (owner 2026-12-24): the place says nothing. A ring of Gacha worn; the foreign thing of Kashit."""
    s = hero("a2")
    brand(s, "ring", GACHA)
    brand(s, "chest", KASHIT)                      # the chest lies in the bag / at the base
    change(s, "chest", carried=True)
    bag = active(s)
    change(s, "chest", carried=False)
    base = active(s)
    s.dispatch("remove_item", iid="chest")          # sold / given away
    sold = active(s)
    s.undo()
    undone = active(s)
    change(s, "chest", destroyed=True)
    broken = active(s)
    change(s, "chest", destroyed=False)
    s.dispatch("remove_item", iid="chest")
    change(s, "ring", equipped=False, carried=True)  # the only thing of Gacha, in the bag
    alone = active(s)
    s.dispatch("set_item_org", iid="ring")
    off = active(s)
    s.undo()
    return bag, base, sold, undone, broken, alone, off, active(s)


S.case("a2", "package 86: a ring of Gacha worn and a foreign thing in the bag or at the base: off; sold: on; undone: off; "
       "destroyed: on; only one thing of Gacha, in the bag: on; its brand taken off: nothing; undone: on",
       (None, None, GACHA, None, GACHA, GACHA, None, GACHA))(_a2)


def _a3():
    s = hero("a3")
    base = hp(s)
    brand(s, "ring", KASHIT)
    on = hp(s) - base
    s.dispatch("set_item_org", iid="ring")
    off = hp(s) - base
    brand(s, "ring", KASHIT)
    change(s, "ring", equipped=False)
    bag = hp(s) - base
    change(s, "ring", equipped=True, destroyed=True)
    broken = hp(s) - base
    return on, off, bag, broken


S.case("a3", "A6: Kashit on: HP max +4; brand off: nothing; in the bag: still on (package 86); destroyed: nothing", (4, 0, 4, 0))(_a3)


def _a4():
    s = hero("a4")
    base = survival(s)
    brand(s, "boots", GACHA)
    before = s.character.organisations, s.character.items
    s.set_editor_mode(True)                       # the rule set is changed only there
    s.dispatch("catalog_add", kind="mechanics", entry=ui_data.catalog_entry(s, "mechanics", "classic"))
    classic = active(s), survival(s) - base, og.marked(s.character)
    s.dispatch("catalog_add", kind="mechanics", entry=ui_data.catalog_entry(s, "mechanics", "ranniag"))
    return classic, (s.character.organisations, s.character.items) == before, survival(s) - base


S.case("a4", "A6: Classic and back: nothing lost, nothing counted in between", ((None, 0, []), True, 2))(_a4)


def _a5():
    s = hero("a5")
    s.character = replace(s.character, items=(Item("old", "Old boots", equipped=True, brand="Gacha"),))
    path = os.path.join(TMP, "a5", "old.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    from wp.storage import character_io as cio
    cio.save(s.character, path)
    s.character = cio.load(path)
    it = s.character.item("old")
    return it.brand, it.org, og.marked(s.character)


S.case("a5", "A1: a file with a brand written as text: opens, the word stands, no stamp", ("Gacha", "", []))(_a5)


def _a6():
    s = hero("a6")
    brand(s, "boots", GACHA)
    brand(s, "cloak", GACHA)
    s.dispatch("remove_org", oid=oid(s, GACHA))
    one = [(i.iid, i.org, i.brand) for i in s.character.items if i.brand]
    s.undo()
    return one, active(s)


S.case("a6", "A1: an organisation removed while things have it: they keep its name as plain text; undone like every record",
       ([("boots", "", "\u041a\u043e\u0440\u043f\u0443\u0441 \u0413\u0430\u0447\u0430"),
         ("cloak", "", "\u041a\u043e\u0440\u043f\u0443\u0441 \u0413\u0430\u0447\u0430")], GACHA))(_a6)


def _a7():
    s = hero("a7")
    rows = [entry(s, e) for e in ("gacha", "iron_fist", "mordo", "nikola", "kashit")]
    for e in rows:
        s.dispatch("take_org", entry=e)
    stamps = [(o.form, o.color) for o in s.character.organisations]
    s.dispatch("take_org", entry=rows[0])
    return (stamps, len(s.character.organisations), [len(o.lines) for o in s.character.organisations])


S.case("a7", "A4 / A5: the five shipped ones with their stamps and lines; taken twice = one card",
       ([("triangle", "green"), ("square", "yellow"), ("circle", "violet"), ("star", "blue"), ("rhombus", "red")], 5,
        [3, 1, 4, 4, 3]))(_a7)


def _a8():
    s = hero("a8")
    brand(s, "boots", "nikola")
    o = oid(s, "nikola")
    base = s.character.xp_log
    refused = s.dispatch("org_press", lid="stories").ok
    s.dispatch("tick_org_line", oid=o, lid="stories", on=True)
    pressed = s.dispatch("org_press", lid="stories").ok, len(s.character.xp_log) - len(base)
    s.undo()
    brand(s, "cloak", KASHIT)                      # two brands: the button does nothing
    off = s.dispatch("org_press", lid="stories").ok
    return refused, pressed, len(s.character.xp_log) - len(base), off


S.case("a8", "A5: a button works only while its organisation is active and the line is ticked; undone",
       (False, (True, 1), 0, False))(_a8)


def _a9():
    s = hero("a9")
    brand(s, "boots", "mordo")
    s.dispatch("tick_org_line", oid=oid(s, "mordo"), lid="oath", on=True)
    s.character = replace(s.character, hp_current=1, bp_current=0)
    s.dispatch("start_combat")
    s.dispatch("end_combat")
    note = [n for n in s.character.trigger_notes if not n.handled and n.source.startswith("org:")]
    hp0 = s.character.hp_current
    s.dispatch("run_trigger_action", nid=note[0].nid) if note else None
    healed = s.character.hp_current - hp0
    s.character = replace(s.character, hp_current=dv.hp_max(s.character))
    bp0 = s.character.bp_current
    s.dispatch("org_press", lid="oath")
    return len(note), healed, s.character.bp_current - bp0


S.case("a9", "A5 'oath keeper': at the end of a fight a reminder with one button: 2 HP, or 1 BP when HP are full",
       (1, 2, 1))(_a9)


def _a10():
    s = hero("a10")
    brand(s, "boots", "iron_fist")
    s.dispatch("tick_org_line", oid=oid(s, "iron_fist"), lid="materialism", on=True)
    one = og.chance(s.character)
    brand(s, "cloak", KASHIT)
    return one, og.chance(s.character)


S.case("a10", "A5 / B: the chance of the ticked line of the active organisation: 70; two brands: none", (70, 0))(_a10)

sys.exit(S.run())

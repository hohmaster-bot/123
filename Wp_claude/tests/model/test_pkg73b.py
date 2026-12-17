"""Package 73 B: any source changes any counter of the sheet, up or down (RULES/buffs.md "One-time changes", L2).
Expected numbers by hand from the rules. Run: python Wp_claude/tests/model/test_pkg73b.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.catalog import convert  # noqa: E402
from wp.commands import CommandError, changes, dispatch  # noqa: E402
from wp.core.damage import Pool  # noqa: E402
from wp.core.effects import Effect, OneShot, Status  # noqa: E402
from wp.core.pain import PainEntry  # noqa: E402
from wp.core.triggers import Trigger  # noqa: E402
from wp.model.character import Character, Feat, Item, ResourcePool  # noqa: E402
from wp.storage import character_io  # noqa: E402

S = Suite("test_pkg73b")
POTION = Item("potion", "Potion", consumable=True, quantity=2, on_use=(OneShot("hp", 0, "1d8"), OneShot("ot", 3)))


def hero(**kw):
    """HP 10 of 58 (hit die 8 + 50); balance 5; OT 1."""
    kw = dict(dict(hit_die=8, hp_bonus=50, hp_current=10, balance_current=5, balance_bonus=30, trauma=1), **kw)
    return Character(**kw)


def typed(ch, n, i=-1):
    return dispatch(ch, "run_trigger_action", nid=ch.trigger_notes[i].nid, typed=n)


def _potion():
    ch = hero(items=(POTION,))
    used = dispatch(ch, "use_consumable", iid="potion")
    at_once = used.state.hp_current, used.state.trauma, used.state.item("potion").quantity
    done = typed(used.state, 6)
    return at_once, done.state.hp_current, done.state.trauma, done.state.trigger_notes[-1].handled, dict(done.info["changes"])


S.case("potion", "a consumable heals the typed 6 and gives +3 OT: 10 -> 16 HP, OT 1 -> 4, one used; the note is done",
       ((10, 4, 1), 16, 4, True, {"hp": 6}))(_potion)


def _refuse(fn):
    try:
        fn()
    except CommandError as e:
        return e.reason
    return "ok"


S.case("typed-needed", "without the number the typed row does nothing and says so", "number_needed")(
    lambda: _refuse(lambda: dispatch(dispatch(hero(items=(POTION,)), "use_consumable", iid="potion").state,
                                     "run_trigger_action", nid="tn1")))
S.case("typed-math", "the fixed part is added (1d8+2, rolled 5 -> 7); a minus before the die takes away (-1d6, rolled 4 -> -4); "
       "a negative typed number counts as 0", (7, -4, 2))(
    lambda: (changes.typed_total(2, "1d8", 5), changes.typed_total(0, "-1d6", 4), changes.typed_total(2, "1d8", -3)))


def both(target, up, down, **kw):
    ch = hero(**kw)
    was = changes.value(ch, target)
    return changes.value(changes.apply(ch, target, up, "x"), target) - was, changes.value(
        changes.apply(ch, target, -down, "x"), target) - was


POOL = {"pools": (ResourcePool("ki", "Ki", 10, 3),)}
PLAIN = {"hp": {}, "temp_hp": {"temp_hp": 5}, "balance": {}, "spirit": {"spirit_current": 5, "spirit_bonuses": (("x", 50),)}, "ot": {"trauma": 5},
         "pain": {"pain": (PainEntry(5, "x"),)}, "overload": {"overload": 5}, "attention": {"attention": 5}, "training": {},
         "ov": {"ov": 5}, "experience": {}, "money": {"coins": 5}, "morale": {"in_combat": True}, "pool:ki": POOL,
         "slots:1": {"slots": {1: Pool(3, 9)}}}
WANT = {t: (2, -2) for t in PLAIN}
WANT["temp_hp"] = (0, -2)              # 2 temporary HP do not add to 5: the bigger stays


@S.case("both-ways", "every counter goes up by 2 and down by 2 (temporary HP: the bigger of 5 and 2 stays)", WANT)
def _both():
    return {t: both(t, 2, 2, **kw) for t, kw in PLAIN.items()}


@S.case("floors", "-50: nothing below 0, only HP and money may; a permanent pain stays",
        {"ot": 0, "overload": 0, "attention": 0, "pool:ki": 0, "pain": 3, "hp": -40, "money": -45})
def _floors():
    kw = {t: PLAIN[t] for t in ("ot", "overload", "attention", "pool:ki", "hp", "money")}
    kw["pain"] = {"pain": (PainEntry(3, "wound", True), PainEntry(5, "x"))}
    return {t: changes.value(changes.apply(hero(**k), t, -50), t) for t, k in kw.items()}


S.case("ceiling", "up to the maximum, not above: HP 58, the pool 10", (58, 10))(
    lambda: (changes.apply(hero(), "hp", 500).hp_current, changes.value(changes.apply(hero(**POOL), "pool:ki", 500), "pool:ki")))
S.case("no-counter", "a counter the character does not have: nothing", True)(
    lambda: changes.apply(hero(), "pool:rage", 5) == hero() and changes.apply(hero(), "slots:9", 5) == hero())


@S.case("plain-change", "a lowered value is a change, not a hit (Q507): HP -4 takes no balance, no pain; DR does not help",
        (6, 5, 1, 0))
def _plain():
    ch = changes.apply(hero(feats=(Feat("g", "G", effects=(Effect("dr", 3),)),)), "hp", -4)
    return ch.hp_current, ch.balance_current, ch.trauma, changes.value(ch, "pain")


@S.case("stat", "3 damage of Strength as a one-time part: the way of every stat damage: 3 x 2 = 6 balance, 5 there: 1 into "
        "OT (1 + 1 = 2), 1 pain", (3, 0, 2, 1))
def _stat():
    ch = changes.apply(hero(), "damage:str", 3)
    return ch.abilities["str"].damage, ch.balance_current, ch.trauma, changes.value(ch, "pain")


BLOCK = Feat("curse", "Curse", effects=(Effect("block_restore", block_resources=("any",)),))


@S.case("blocked", "the restoring of anything is blocked: the typed 6 does not heal, the +3 OT still come; a loss is not blocked; nor the comfort comes",
        (10, 4, 8, 0))
def _blocked():
    ch = dispatch(hero(items=(POTION,), feats=(BLOCK,)), "use_consumable", iid="potion").state
    return typed(ch, 6).state.hp_current, ch.trauma, changes.apply(ch, "hp", -2).hp_current, changes.apply(
        ch, "comfort", 2).comfort_current


def status(sid, **kw):
    return Status(sid, sid=sid, active=False, **kw)


@S.case("status", "a status that starts takes 5 balance and gives 3 OT and 2 pain once; a tick changes nothing more",
        ((0, 4, 2), (4, 2), {"balance": -5, "ot": 3, "pain": 2}))
def _status():
    st = status("curse", one_shot=(OneShot("balance", -5), OneShot("ot", 3), OneShot("pain", 2)))
    r = dispatch(hero(statuses=(st,)), "activate_status", sid="curse")
    a = r.state
    b = dispatch(a, "tick").state
    return (a.balance_current, a.trauma, changes.value(a, "pain")), (b.trauma, changes.value(b, "pain")), dict(r.info["changes"])


@S.case("chain", "the owner's debuff: it lasts 2 rounds, then another status starts by itself: -4 HP once and Str -2",
        ((True, False, 10), (False, True, 6, 8)))
def _chain():
    one = status("first", duration="ticks", full_ticks=2, aftermath="second")
    two = status("second", one_shot=(OneShot("hp", -4),), effects=(Effect("stat:str", -2),))
    ch = dispatch(hero(statuses=(one, two)), "activate_status", sid="first").state
    ch = dispatch(ch, "tick").state
    on = lambda c: tuple(s.active for s in c.statuses)           # noqa: E731
    mid = on(ch) + (ch.hp_current,)
    ch = dispatch(ch, "tick").state
    from wp.model import derived_view as dv
    return mid, on(ch) + (ch.hp_current, dv.ability_current(ch, "str"))


def fired(*trigs, **kw):
    ch = hero(feats=(Feat("f", "F", triggers=tuple(trigs)),), **kw)
    for t in trigs:
        ch = dispatch(ch, "fire_trigger", source="feat:f", tid=t.tid).state
    return ch


@S.case("triggers", "the actions of a trigger: +2 OT by each of the two ways, attention -3, a typed 4 of 1d6 to the balance",
        (5, 2, 9))
def _triggers():
    ch = fired(Trigger("a", "manual", "", "add_injury_points", "", 2), Trigger("b", "manual", "", "change_resource", "ot", 2),
               Trigger("c", "manual", "", "change_resource", "attention", -3),
               Trigger("d", "manual", "", "change_typed", "balance"), attention=5)
    for i in range(3):
        ch = dispatch(ch, "run_trigger_action", nid=ch.trigger_notes[i].nid).state
    ch = typed(ch, 4).state
    return ch.trauma, ch.attention, ch.balance_current


@S.case("catalog", "the rows live in a catalog entry and in the file of the character", (POTION.on_use, True, True))
def _catalog():
    rows = [{"resource": "hp", "amount": 0, "dice": "1d8"}, {"resource": "ot", "amount": 3}]
    it = convert.item_from_entry({"id": "p", "name": "P", "on_use": rows}, "p")
    st = status("s", one_shot=POTION.on_use)
    entry = convert.entry_from_status(st)
    ch = hero(items=(POTION,), statuses=(replace(st, source="x"),))
    return it.on_use, entry["one_shot"] == rows, character_io.loads(character_io.dumps(ch)) == ch


@S.case("old-saves", "both saved files of Clementine open; their items have no one-time part and no extra damage; a hit of two "
        "parts and a new consumable work on them", [(True, (0, 0), (True, 3))] * 2)
def _old():
    out = []
    folder = os.path.join(HERE, "..", "characters")
    for name in ("clementine_before_68.json", "clementine.json"):
        ch = character_io.load(os.path.join(folder, name))
        plain = sum(len(i.on_use) for i in ch.items), sum(len(i.damage_parts) for i in ch.items)
        low = dispatch(ch, "take_hit", rows=((2, "fire"), (1,))).state
        used = dispatch(dispatch(low, "add_entry", collection="items", record=POTION).state, "use_consumable", iid="potion").state
        out.append((bool(ch.items), plain, (low != ch, used.trauma - low.trauma)))
    return out


if __name__ == "__main__":
    sys.exit(S.run())

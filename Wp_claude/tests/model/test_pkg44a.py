"""Package 44 P2 (owner decisions 2, 3): the base buff flag (Q117) and the Heavy swing / Dragon tail duration with the
refresh on reuse (Q286). Numbers by hand from RULES/gear.md "Base contents" and RULES/races.md (package 44).
Hero: every stat 10 (Str mod 0), level 1, hit die roll 8.
Run: python Wp_claude/tests/model/test_pkg44a.py"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import race_packs as rp  # noqa: E402

from wp.app import session as sm  # noqa: E402
from wp.catalog import convert  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.core import bonuses as bo  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model.character import Character, Item  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg44a")
TMP = tempfile.mkdtemp(prefix="wp_p44a_")
ITEMS = {e["id"]: e for e in cs.load_shipped("items").entries}


def hero(*items, **kw):
    base = dict(hp_rolls=(8,), hp_current=8, spirit_current=5, items=tuple(items))
    base.update(kw)
    return Character(**base)


def run(ch, *steps):
    for n, p in steps:
        ch = dispatch(ch, n, **p).state
    return ch


def strength(ch):
    return dv.ability_current(ch, "str")


def attack(ch):
    return dv.total(ch, bo.ATTACK)


# ---------------------------------------------------------------- decision 3: base buffs (Q117)
def _strong():
    it = convert.item_from_entry({"id": "strong", "name": "Strong", "base_slot_cost": 10, "base_buff": True,
                                  "effects_off": [{"target": "stat:str", "value": 2}]}, "strong")
    at_base = hero(it)
    return it.base_buff, it.carried, strength(at_base), dv.base_view(at_base), "strong" in ITEMS


# the owner example Strong (package 45, Q330: not a catalog item, built here): a base buff taken straight to the base,
# +2 Str at the base: 10 + 2 = 12; 10 base slots of 5 -> red
S.case("strong-base", "gear.md / decision 3: the example Strong is a base buff: at the base Str 10 -> 12, "
       "10 of 5 slots (red); not in the shipped items (Q330)", (True, False, 12, (10, 5, True), False))(_strong)

SWORD = dict(iid="ls", name="Longsword", kind="weapon", hands=1, effects_off=(Effect("attack", 1),))


def _sword():
    base = hero(Item(**dict(SWORD, carried=False)))
    held = hero(Item(**dict(SWORD, in_hands=True)))
    return attack(hero()), attack(base), attack(held)


# a longsword with +1 attack: at the base nothing (0), held +1
S.case("sword-base", "decision 3: a longsword with +1 attack at the base -> attack 0 (unchanged); held -> +1",
       (0, 0, 1))(_sword)

AMULET = dict(iid="am", name="Amulet", slot="neck", activation_day=1, effects_off=(Effect("stat:str", 1),),
              effects_on=(Effect("stat:str", 3),))


def _activated():
    worn = hero(Item(**dict(AMULET, equipped=True)))
    on = run(worn, ("activate_item", {"iid": "am", "kind": "day"}))
    base_on = hero(Item(**dict(AMULET, carried=False, activated=True)))
    buff_on = hero(Item(**dict(AMULET, carried=False, activated=True, base_buff=True)))
    return strength(worn), strength(on), strength(base_on), strength(buff_on)


# worn: the normal tab +1 -> 11; activated: the activated tab only +3 -> 13 (not 14); an activated ordinary item at
# the base -> 10; the same item flagged as a base buff at the base -> its activated tab 13
S.case("activated-tab", "decision 3: an item gives either its normal tab (Str 11) or, activated, its activated tab "
       "(13); an activated item at the base gives nothing (10) unless it is a base buff (13)", (11, 13, 10, 13))(_activated)


def _slot_item():
    ring = dict(iid="r", name="Ring", slot="fingers", effects_off=(Effect("stat:str", 2),))
    return strength(hero(Item(**dict(ring, carried=False)))), strength(hero(Item(**dict(ring, equipped=True))))


S.case("slot-item-base", "decision 3: a slot item (ring +2 Str) at the base gives nothing (10); worn 12", (10, 12))(
    _slot_item)


def _old_file():
    ch = hero(Item(**dict(SWORD, carried=False, base_buff=True)))
    data = json.loads(cio.dumps(ch))
    for it in data["character"]["items"]:
        it.pop("base_buff", None)                     # a file saved before package 44
    old = cio.loads(json.dumps(data))
    return ch.items[0].base_buff, old.items[0].base_buff, attack(ch), attack(old)


# saved with the flag: +1 at the base; an old file without the flag loads as not a base buff: 0
S.case("old-file", "decision 3: an item without the flag (old file) is not a base buff: True / False, attack 1 / 0",
       (True, False, 1, 0))(_old_file)


def _edit_flag():
    ch = hero(Item(**dict(SWORD, carried=False)))
    on = run(ch, ("edit_entry", {"collection": "items", "oid": "ls", "base_buff": True}))
    return attack(ch), attack(on)


S.case("edit-flag", "decision 3: the flag is editable (edit_entry of the item form): 0 -> 1 at the base", (0, 1))(
    _edit_flag)


# ---------------------------------------------------------------- decision 2: Heavy swing / Dragon tail (Q286)
def took(rid):
    return dispatch(Character(training=2000), "pack_add", **rp.params(rid)).state


def pressed(ch, aid, tid):
    ch = run(ch, ("fire_trigger", {"source": "feat:" + aid, "tid": tid}))
    return run(ch, ("run_trigger_action", {"nid": ch.trigger_notes[-1].nid}))


def status(ch, sid):
    return next(s for s in ch.statuses if s.sid == sid)


def state(ch, sid="heavy_swing"):
    s = status(ch, sid)
    return s.active, s.remaining, dv.temp_hp_total(ch)


def _swing():
    c = run(took("ragmal"), ("start_combat", {}))
    on = pressed(c, "heavy_swing", "swing")
    one = run(on, ("tick", {}))
    two = run(one, ("tick", {}))
    again = pressed(one, "heavy_swing", "swing")
    return state(c), state(on), state(one), state(two), state(again)


# off (0 temp HP); on: 2 ticks, 2 temp HP; one tick: still on, 1 left, 2 temp HP; the second tick: gone, 0; pressed
# again after one tick: the duration back to 2, temp HP 2 (not 4)
S.case("swing-ticks", "decision 2: Heavy swing on -> 2 temp HP for 2 ticks; one tick -> still on; two -> gone; "
       "on again after one tick -> 2 ticks again, 2 temp HP (not 4)",
       ((False, 0, 0), (True, 2, 2), (True, 1, 2), (False, 0, 0), (True, 2, 2)))(_swing)


def _swing_spent():
    c = run(took("ragmal"), ("start_combat", {}))
    on = pressed(c, "heavy_swing", "swing")
    hit = run(on, ("take_damage", {"amount": 1}))
    again = pressed(hit, "heavy_swing", "swing")
    return dv.temp_hp_total(hit), dv.temp_hp_total(again), status(again, "heavy_swing").stacks


# 2 temp HP, a hit of 1 takes 1 of them -> 1; used again: up to 2 (not 1 + 2 = 3), no stack
S.case("swing-no-stack", "decision 2: a second use while active does not stack: temp HP 1 -> 2 (not 3), stacks 0",
       (1, 2, 0))(_swing_spent)


def _remove():
    c = run(took("ragmal"), ("start_combat", {}))
    on = pressed(c, "heavy_swing", "swing")
    off = run(on, ("remove_status", {"sid": "heavy_swing"}))
    return state(on), state(off)


S.case("swing-remove", "decision 2: the remove button (remove_status) ends it at once: 2 temp HP -> 0",
       ((True, 2, 2), (False, 0, 0)))(_remove)


def _tail():
    c = run(took("rahim"), ("start_combat", {}))
    on = pressed(c, "dragon_tail", "tail")
    one = run(on, ("tick", {}))
    again = pressed(one, "dragon_tail", "tail")
    two = run(again, ("tick", {}))
    return (dv.total(on, bo.AC), status(on, "dragon_tail").remaining, status(one, "dragon_tail").remaining,
            status(again, "dragon_tail").remaining, dv.total(again, bo.AC), dv.total(two, bo.AC),
            status(two, "dragon_tail").remaining)


# -2 AC, 2 ticks; one tick -> 1; used again -> 2 (AC still -2, not -4); one more tick -> still -2 (1 left)
S.case("tail-refresh", "decision 2: Dragon tail -2 AC for 2 ticks; reuse refreshes to 2 (AC -2, not -4); a tick "
       "after the refresh -> still on (1 left)", (-2, 2, 1, 2, -2, -2, 1))(_tail)


def _undo():
    d = tempfile.mkdtemp(dir=TMP)
    s = sm.Session(os.path.join(d, "c"), os.path.join(d, "u"), lambda: 1000.0)
    s.new("hero", run(took("ragmal"), ("start_combat", {})))
    s.dispatch("fire_trigger", source="feat:heavy_swing", tid="swing")
    s.dispatch("run_trigger_action", nid=s.character.trigger_notes[-1].nid)
    on = state(s.character)
    s.dispatch("tick")
    s.dispatch("fire_trigger", source="feat:heavy_swing", tid="swing")
    s.dispatch("run_trigger_action", nid=s.character.trigger_notes[-1].nid)
    again = state(s.character)
    s.undo()
    back = state(s.character)
    s.dispatch("remove_status", sid="heavy_swing")
    off = state(s.character)
    s.undo()
    return on, again, back, off, state(s.character)


# undo of the refresh -> 1 tick left (the state after the first tick); undo of the remove -> on again
S.case("undo", "decision 2: undo restores: refresh (2) undone -> 1 left; remove undone -> on again",
       ((True, 2, 2), (True, 2, 2), (True, 1, 2), (False, 0, 0), (True, 1, 2)))(_undo)


def _data():
    from wp.catalog import race_catalog as rcat
    out = []
    for rid, sid in (("ragmal", "heavy_swing"), ("rahim", "dragon_tail")):
        c = took(rid)
        st = status(c, sid)
        out.append((st.full_ticks, st.refresh_on_reuse))
    return tuple(out), bool(rcat.shipped())


S.case("data", "decision 2: data-driven: both statuses carry full_ticks 2 and refresh_on_reuse", (((2, True), (2, True)),
                                                                                                    True))(_data)

if __name__ == "__main__":
    sys.exit(S.run())

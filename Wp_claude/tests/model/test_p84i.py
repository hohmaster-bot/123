"""Package 84 part L4: every command that can stand in a fight - do it, cancel at once = the character before it (the
strongest test of the combat log); 200 lines are cancelled without a felt wait.
Run: python Wp_claude/tests/model/test_p84i.py"""
import os
import sys
import tempfile
import time
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)

from _runner import Suite  # noqa: E402

from wp.app.session import Session  # noqa: E402
from wp.model import records as rec  # noqa: E402
from wp.model.character import Item  # noqa: E402
from wp.model.maneuver_records import Maneuver, Usage  # noqa: E402

S = Suite("test_p84i")
TMP = tempfile.mkdtemp(prefix="wp_p84i_")
KEPT = dict(log=(), log_seq=0, journal_notes=0, injury_counter=0, trigger_counter=0, creature_counter=0, xp_counter=0)


def run(s, command, **params):
    r = s.dispatch(command, **params)
    assert r.ok, (command, r.reason, r.params)
    return r


def hero(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    s.editor_mode = True
    s.new("Actor")
    items = (Item("sw", "Sword", kind="weapon", equipped=True, weight_l=3, durability=10, hp=10, damage_medium="1d8"),
             Item("po", "Potion", consumable=True, quantity=3),
             Item("wd", "Wand", usage=Usage(charges_max=5, charges_current=5)),
             Item("ar", "Coat", slot="armor", armor=4, hp=10))
    jab = Maneuver("jab", "Jab", required_tags=("unarmed",), cost_balance=2, cost_spirit=0)
    s.character = replace(s.character, items=items, maneuvers=s.character.maneuvers + (jab,), balance_bonus=20,
                          hp_rolls=(30,), hit_die=30, reactions=3, mana_enabled=True)
    run(s, "set_value", resource="balance", value=15)
    run(s, "set_value", resource="hp", value=25)
    run(s, "apply_status", entry={"name": "Haste", "effects": [{"target": "attack", "value": 1}]}, ticks=3)
    run(s, "apply_status", entry={"name": "Three", "effects": [], "attacks": 3}, ticks=9)
    run(s, "add_counter", name="Arrows", value=10)
    run(s, "add_pool", name="Ki", max=4)
    s.character = replace(s.character, trauma=10)
    run(s, "add_injury", severity="light", name="Cut")
    run(s, "start_combat")
    run(s, "spend_actions", n=1)
    run(s, "set_iterative_count", n=1)
    return s


def table(s):
    ch = s.character
    rid = rec.visible(ch)[-1].rid
    haste = next(x.sid for x in ch.statuses if x.name == "Haste")
    three = next(x.sid for x in ch.statuses if x.name == "Three")
    pid = next(p.pid for p in ch.pools if p.name == "Ki")
    cid = ch.counters[0].cid
    jid = ch.injuries[0].jid
    return [("use_attack", dict(rid=rid)), ("free_attack", dict(rid=rid)), ("use_maneuver", dict(mid="jab")),
            ("spend_actions", dict(n=1)), ("return_action", dict(n=1)), ("restore_actions", {}),
            ("spend_reaction", dict(n=1)), ("take_damage", dict(amount=7)), ("take_damage", dict(amount=40)),
            ("take_hit", dict(rows=((9, "physical"),))), ("damage_to_balance", dict(amount=20)),
            ("spend_balance", dict(n=3)), ("restore", dict(resource="hp", amount=3)),
            ("set_value", dict(resource="hp", value=-3)), ("set_temp_hp", dict(value=6)),
            ("pay_hp_cost", dict(amount=2)), ("spend_bp", dict(n=0)),
            ("apply_status", dict(entry={"name": "New", "effects": []}, ticks=2)),
            ("remove_status", dict(sid=haste)), ("delete_status", dict(sid=haste)),
            ("set_status_duration", dict(sid=haste, remaining=8)), ("set_status_stacks", dict(sid=haste, stacks=3)),
            ("set_status_attacks", dict(sid=three, left=1)), ("set_status_attacks", dict(sid=three, left=0)),
            ("set_negative_state", dict(state="dying")), ("set_iterative_count", dict(n=3)), ("tick", {}),
            ("end_combat", {}), ("add_injury", dict(severity="light", name="Bruise")),
            ("remove_injury", dict(injury_id=jid)), ("cast_spell", dict(circle=0)),
            ("use_consumable", dict(iid="po")), ("spend_pool", dict(pid=pid, n=2)),
            ("spend_charge", dict(owner_kind="item", owner_id="wd", n=2)), ("equip_item", dict(iid="ar")),
            ("unequip_item", dict(iid="sw")), ("equip_hands", dict(iid="sw")), ("remove_item", dict(iid="po")),
            ("damage_item", dict(iid="sw", amount=12)), ("set_item_hp", dict(iid="sw", value=2)),
            ("change_item_charges", dict(iid="wd", delta=-1)), ("set_money", dict(value=12.5)),
            ("set_food", dict(count=3, weight_l=1.0)), ("change_counter", dict(cid=cid, delta=-4)),
            ("add_counter", dict(name="Stones", value=1)), ("edit_sheet", dict(level=3)),
            ("journal_note", dict(text="x")), ("set_manual_condition", dict(text="dark", on=True)),
            ("short_rest", {}), ("long_rest", {}), ("gain_fight_comfort", {}),
            ("add_drive", dict(name="Hunt", level=1))]


@S.case("table", "each of them done and cancelled at once leaves the character as before (the journal aside)",
        ([], True))
def _():
    s = hero("table")
    base, rows = s.character, table(s)
    bad, done = [], 0
    for command, params in rows:
        s.character = base
        s._forget_steps()
        r = s.dispatch(command, **params)
        if not r.ok or s.character == base or not s.fight_lines():
            continue
        done += 1
        assert s.fight_turn_line(s.fight_lines()[-1].lid).ok
        back, was = replace(s.character, **KEPT), replace(base, **KEPT)
        if back != was:
            bad.append((command, [f for f in was.__dataclass_fields__ if getattr(was, f) != getattr(back, f)]))
    return bad, done >= 40 or ("done", done, len(rows))


@S.case("many", "200 lines: the list of the window and one cancel in the middle in under a second each", (200, True, True))
def _():
    s = hero("many")
    for i in range(200):
        run(s, "set_temp_hp", value=i + 1)
    from wp.app import fight_text as ft
    from wp.i18n import i18n
    lines = len(s.fight_lines()) - 2                      # the two presses of the setting up
    t = time.time()
    ft.view(s, lambda key, **p: i18n.t(key, "en", **p))
    listed = time.time() - t
    t = time.time()
    s.fight_turn_line(s.fight_lines()[100].lid)
    return lines, listed < 1.0 or listed, time.time() - t < 1.0


if __name__ == "__main__":
    sys.exit(S.run())

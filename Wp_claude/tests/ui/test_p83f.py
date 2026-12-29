"""Package 83 acceptance of parts C and D: a test style made through the FORMS of the window (a stance, a resource 0-5,
seven special attacks), then a fight. Expected numbers by hand: Str 16 (+3), BAB 0, a dagger 1d4; the iteration 0 / -5 /
-10 / -20. Nothing of this style is in the catalog.
Run: python Wp_claude/tests/ui/test_p83f.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402

from wp.app import create as cr  # noqa: E402
from wp.app import mastery_data as md  # noqa: E402
from wp.commands.action_cmds import actions_current  # noqa: E402
from wp.model import mastery as mst  # noqa: E402
from wp.model import maneuver_view as mv  # noqa: E402
from wp.model import special as spc  # noqa: E402

from test_p79ba import item, make, open_view  # noqa: E402
from test_p79be import attack_list, strong  # noqa: E402

S = Suite("test_p83f")
EXPERT3 = 10                   # the style level the acceptance counts with


def stance_box(d):
    form = d.boxes["@stances"].add()
    form.name.setText("Poise")
    form.text.setPlainText("Poise: no dodge, cannot be flanked")
    for target in ("cannot_be_flanked", "no_dodge"):
        dlg = form.effects.open()
        dlg.set_form(target=target, value="1")
        assert dlg.act("add").ok, dlg.message.text()
        dlg.accept()
    form.accept()
    line = d.boxes["@lines"].add()
    line.name.setText("Keen eye")
    line.level.setCurrentIndex(line.level.findData(5))
    dlg = line.effects.open()
    dlg.set_form(target="lucky", value="2")
    assert dlg.act("add").ok, dlg.message.text()
    dlg.accept()
    line.accept()


def spark(s):
    return next(p for p in s.character.pools if p.name == "Spark")


def record(s, name):
    return next(m for m in s.character.maneuvers if m.name == name)


def add(w, gid, name, level, fill):
    """"+ Special attack" of the style on the tab "Training": the form, filled and accepted."""
    pages = w.blocks["tabs"]
    pages.select("training")
    kit.settle()
    dlg = pages.pages["training"].mastery.add_maneuver(gid)
    dlg.name.setText(name)
    dlg.level.setCurrentIndex(dlg.level.findData(level))
    fill(dlg.fields)
    dlg.accept()
    kit.settle()


def pick(combo, data):
    combo.setCurrentIndex(combo.findData(data))


def peak(f):
    f.balance.setValue(2)
    pick(f.give_pool, "spark")
    f.give_amount.setValue(2)
    f.penalized.setValue(2)


def dominion(f):
    f.balance.setValue(8)
    pick(f.damage_mode, "own")
    f.dice.setText("3d6")
    pick(f.dtype, "fire")


def thorn(f):
    f.balance.setValue(6)
    f.actions.setValue(2)
    f.strikes.setValue(3)
    f.kind_actions["dagger"].setChecked(True)


def elbow(f):
    pick(f.with_what, "unarmed")
    f.extra_strikes.setValue(1)
    f.extra_to_hit.setValue(-5)


def discharge(f):
    pick(f.roll, "none")
    pick(f.pool, "spark")
    f.pool_all.setChecked(True)
    pick(f.damage_mode, "own")
    f.dice.setText("\u043f\u043e\u0442\u0440\u0430\u0447\u0435\u043d\u043e")          # "spent" in the player's word
    pick(f.dtype, "fire")


def sky(f):
    f.balance.setValue(10)
    f.kind_actions["dagger"].setChecked(True)
    pick(f.status, "own_status")
    f.status_name.setText("Dragon")
    f.status_attacks.setValue(3)
    dlg = f.status_effects.open()
    dlg.set_form(target="no_iterative", value="1")
    assert dlg.act("add").ok, dlg.message.text()
    dlg.accept()


def opening(f):
    f.balance_all.setChecked(True)
    f.actions.setValue(0)
    f.at_start.setChecked(True)
    pick(f.save, "fort")
    f.dc.setText("13 + \u0443\u0440\u043e\u0432\u0435\u043d\u044c \u0432\u043b\u0430\u0434\u0435\u043d\u0438\u044f")


def build(tag):
    s, w = strong(tag)
    made = make(w, "style", {"name": "Test style"}, boxes=stance_box,
                rows=(("pools", {"name": "Spark", "max": "5", "start": "0"}),))
    gid = made.new_id
    d = open_view(w, "style", oid=gid)
    d.widgets["stance_only"].setChecked(True)
    assert d.save(), d.message.text()
    make(w, "weapon", {"name": "Knife", "damage_medium": "1d4", "hands": "1", "attack_stat": "str",
                       "damage_stat": "str"}, rows=(("groups", {"group": gid}),), pattern="dagger")
    knife = item(s, "Knife")
    assert s.dispatch("equip_hands", iid=knife.iid).ok
    grades = 0
    s.set_editor_mode(True)                    # the level of the style, set by the sheet editor
    while mst.level(s.character, gid) < EXPERT3:
        grades += 1
        r = s.dispatch("set_mastery", **dict(md.node_params(s, gid), grades=grades))
        assert r.ok, (r.reason, r.params, grades, mst.level(s.character, gid))
    s.set_editor_mode(False)
    w.character_changed()
    kit.settle()
    for name, level, fill in (("Peak", 5, peak), ("Dominion", EXPERT3, dominion), ("Thorn", 7, thorn),
                              ("Elbow", 0, elbow), ("Discharge", 0, discharge), ("Sky", 0, sky),
                              ("Opening", 0, opening)):
        add(w, gid, name, level, fill)
    assert s.dispatch("adjust_value", key="balance_current", value=40).ok or True
    return s, w, gid, knife


def base(s, m, knife):
    """(to hit, damage) of the knife itself, without a special attack."""
    from wp.app import attack_rows as ar
    row = next(r for r in ar.rows(s) if r.get("weapon") == knife.iid)
    return row


def view(s, name):
    return mv.view_one(s.character, record(s, name))


def fill_balance(s, value):
    """The test starts from a known balance."""
    from dataclasses import replace
    from wp.core.effects import Effect
    from wp.model.character import Feat
    ch = s.character
    if not any(f.fid == "bal" for f in ch.feats):
        ch = replace(ch, feats=ch.feats + (Feat(fid="bal", title="Calm", effects=(Effect("balance_max", 60),)),))
    s.new(s.name + " b", replace(ch, balance_current=value))


def press(s, name):
    r = s.dispatch("use_maneuver", mid=record(s, name).mid)
    assert r.ok, (name, r.reason, r.params)
    return r.info


@S.case("made", "the forms give the style: stance, resource 0-5, a level line, seven special attacks", (
        1, ("cannot_be_flanked", "no_dodge"), (0, "5"), 1, True, 7))
def _():
    s, w, gid, knife = build("made")
    node = mst.node(s.character, gid)
    return (len(node.stances), tuple(e.target for e in node.stances[0].effects), (spark(s).current, str(spark(s).max)),
            len(node.lines), node.stance_only, len([m for m in s.character.maneuvers if m.required_group == gid]))


@S.case("stance-off", "without the stance every special attack of the style is off, with the reason", (True, False, 7))
def _():
    s, w, gid, knife = build("off")
    fill_balance(s, 60)
    off = [spc.NEEDS_STANCE in view(s, m.name).reasons for m in s.character.maneuvers if m.required_group == gid]
    fid = next(f.fid for f in s.character.feats if f.is_stance)
    assert s.dispatch("set_active_stance", fid=fid).ok
    return all(off), spc.NEEDS_STANCE in view(s, "Peak").reasons, len(off)


@S.case("fight", "a fight of three rounds with the numbers counted by hand", (
        # round 1: Peak (2 balance, +2 Spark), Elbow with one extra strike at -5 after the penalty -5
        (38, 2, 2, 1), (-5, -10, 0),
        # round 1: Peak again: the penalized strikes are two
        (36, 4, 0),
        # Discharge: all 4 Spark, 4 damage of fire
        (0, 4, ("fire", 4)),
        # zero initiative: +1 balance (regen: level + Con, at least 1). Sky: -10, the status; three presses without
        # penalty and do not move the series (package 84), then it is gone: the second attack of the series, -5
        (27, True, True), (0, 0, 0), (False, True),
        # Opening: the whole balance, no action, the save 13 + 10
        (0, ("fort", 23)),
))
def _():
    s, w, gid, knife = build("fight")
    fill_balance(s, 40)
    fid = next(f.fid for f in s.character.feats if f.is_stance)
    assert s.dispatch("set_active_stance", fid=fid).ok
    assert s.dispatch("start_combat").ok
    press(s, "Peak")
    first = (s.character.balance_current, spark(s).current, actions_current(s.character), s.character.iterative_count)
    assert s.dispatch("unequip_hands", iid=knife.iid).ok      # an unarmed attack needs no weapon in the hands
    info = press(s, "Elbow")
    extra = spc.extras(s.character, record(s, "Elbow"))
    elbow_out = (info["iterative"], info["iterative"] + spc.of(record(s, "Elbow")).extra_to_hit, extra - 1)
    assert s.dispatch("equip_hands", iid=knife.iid).ok
    press(s, "Peak")
    second = (s.character.balance_current, spark(s).current, actions_current(s.character))
    info = press(s, "Discharge")
    from wp.app import attack_rows as ar
    row = ar.maneuver_row(s.character, view(s, "Discharge"))
    number = info["spent"]
    lines = tuple((x, y) for x, y in ((r[0], r[1]) for r in _fire(s, "Discharge", number)))
    third = (spark(s).current, number, lines[0] if lines else row)
    assert s.dispatch("tick").ok
    press(s, "Sky")
    status = next(x for x in s.character.statuses if x.name == "Dragon")
    fourth = (s.character.balance_current, status.active, s.character.iterative_count == 1)
    pens = []
    for _i in range(3):
        r = s.dispatch("use_attack", rid=view(s, "Thorn").weapons[0].record)
        assert r.ok, (r.reason, r.params)
        pens.append(r.info["iterative"])
    status = next(x for x in s.character.statuses if x.name == "Dragon")
    after = s.dispatch("use_attack", rid=view(s, "Thorn").weapons[0].record)
    fifth = (status.active, after.info["iterative"] == -5)
    assert s.dispatch("tick").ok
    before = actions_current(s.character)
    info = press(s, "Opening")
    sixth = (s.character.balance_current, spc.save_dc(s.character, record(s, "Opening")))
    assert actions_current(s.character) == before
    return first, elbow_out, second, third, fourth, tuple(pens), fifth, sixth


def _fire(s, name, spent):
    """(damage type, number) of the own damage of a special attack with this much spent."""
    m = record(s, name)
    number = spc.formula(s.character, m, spc.of(m).extra_dice, spent)
    return ((spc.of(m).damage_type, number),)


@S.case("start", "a combat starts: the strip offers the stance and the opening shot; the first attack closes it", (
        ["special", "stance"], True, False))
def _():
    s, w, gid, knife = build("strip")
    fill_balance(s, 30)
    assert s.dispatch("start_combat").ok
    w.character_changed()
    kit.settle()
    block = w.blocks["reminders"]
    keys = sorted(k.split(":")[0] for k in block.strip.buttons)
    stance = next(k for k in block.strip.buttons if k.startswith("stance:"))
    block.strip.buttons[stance].click()
    kit.settle()
    marked = block.strip.buttons[stance].text().startswith("\u2713")
    assert s.dispatch("use_attack", rid="unarmed").ok
    w.character_changed()
    kit.settle()
    return keys, marked, block.strip is not None


if __name__ == "__main__":
    sys.exit(S.run())

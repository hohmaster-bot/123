"""Package 95R B3, B4, C1-C3 through the window: the browser is a fake that gives back the numbers the test says (the real page:
tests/app/test_p95r_read.py). Hero: Str 16 (+3), BAB 0; Saw 2d6, crit 19-20 x2, Axe x3. By hand: die 18 and +3 = 21; the confirmation of x3 =
+3 and +4. Run: python Wp_claude/tests/ui/test_p95r_read.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, "..", "core"), os.path.join(HERE, "..", "model")):
    sys.path.insert(0, p)
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402

from wp.app import fight_text  # noqa: E402
from wp.app import roll_read as rr  # noqa: E402
from wp.app import strikes as st  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.core.damage import Pool  # noqa: E402
from wp.roll20 import client as cl  # noqa: E402
from wp.roll20 import worker as wk  # noqa: E402
from wp.ui import ns_number  # noqa: E402
from wp.ui import roll_copy as rc  # noqa: E402
from wp.ui import run_action  # noqa: E402

from test_p79be import weapon  # noqa: E402
from test_p86r import window  # noqa: E402

S = Suite("test_p95r_read")
KEPT = []
HIT, MISS = "\u041f\u043e\u043f\u0430\u043b", "\u041c\u0438\u043c\u043e"
LUCKY = "\u0421\u0447\u0430\u0441\u0442\u043b\u0438\u0432\u0430\u044f!"
UNREAD = "\u0420\u0435\u0437\u0443\u043b\u044c\u0442\u0430\u0442 \u043d\u0435 \u043f\u0440\u043e\u0447\u0438\u0442\u0430\u043d"


def ready(read=True, combat=True, lucky=False):
    """One window for all cases; in combat with many actions, nothing on the way to the browser."""
    if not KEPT:
        s, w = window("p95r-read")
        for key, value in (("language", "ru"), ("roll_format", "labels"), ("roll_damage_way", "apart")):
            w.set_setting(key, value)
        saw = weapon(s, w, "Saw", damage_medium="2d6", crit_range="19")
        axe = weapon(s, w, "Axe", damage_medium="1d8", crit_mult="3")
        KEPT.append((s, w, saw, axe))
    s, w, saw, axe = KEPT[0]
    w.set_setting("roll_lucky_apart", lucky)
    w.set_setting("roll_read", read)
    if s.character.in_combat:
        s.dispatch("end_combat")
    s.roll_state = None
    if combat:
        assert s.dispatch("start_combat").ok
        s.character = replace(s.character, actions_current=9)
    w.character_changed()
    kit.settle()
    w.roll20.worker.jobs.clear()
    w.roll20.worker.state = cl.READY
    return s, w, saw, axe


def rid_of(s, it):
    from wp.app import attack_rows as ar
    return next(r["id"] for r in ar.rows(s) if r["kind"] == "attack" and r["weapon"] == it.iid)


def came(w, *rolls, kind=cl.OK, why=""):
    """The browser answers the oldest line on the way: rolls = (total, (faces)) of each box."""
    job, lines, tag = w.roll20.worker.jobs.pop(0)
    w.roll20.worker.results.append((job, tag, cl.Result(kind, {}, tuple(rolls), why)))
    w.roll20.tick()
    return job, lines


def lines_of(s, w):
    return [fight_text.title(w.tr, x, "ru", s.character) for x in s.fight_lines()]


@S.case("read", "the die 10 and +3: the number in the message, in the log and beside the weapon; one press = one step", ("read", True, True, "10 + 3 = 13", 1))
def _():
    s, w, saw, _axe = ready()
    n = len(s.fight_lines())
    rc.copy_attack(w, rc._run(w), rid_of(s, saw))
    job, _lines = came(w, (13, (10,)))
    m = rr.mark(s, ("attack", rid_of(s, saw)))
    return job, w.messages[-1].endswith("10 + 3 = 13"), lines_of(s, w)[-1].endswith("10 + 3 = 13"), m.strikes[0].said, len(s.fight_lines()) - n


@S.case("off", "the setting off: the line goes as before, nothing waits for a number, no mark, the AC is not shown", ("throw", None, False))
def _():
    s, w, saw, _axe = ready(read=False)
    rc.copy_attack(w, rc._run(w), rid_of(s, saw))
    job, _lines = came(w)
    return job, rr.mark(s, ("attack", rid_of(s, saw))), rr.on(s)


@S.case("not read", "no number came: one message, no mark, nothing is thrown by itself", (UNREAD, None, 0))
def _():
    s, w, saw, _axe = ready()
    rc.copy_attack(w, rc._run(w), rid_of(s, saw))
    came(w, why="late")
    return w.messages[-1], rr.mark(s, ("attack", rid_of(s, saw))), len(w.roll20.worker.jobs)


@S.case("crit x2", "die 19 in the range 19-20: the confirmation goes out at once with the same +3; no action, no place in the row of attacks, no command, the clipboard stays",
        (1, True, True, True, True))
def _():
    s, w, saw, _axe = ready()
    rc.copy_attack(w, rc._run(w), rid_of(s, saw))
    before, text = s.character, w.clipboard.text
    came(w, (22, (19,)))
    job, lines, _tag = w.roll20.worker.jobs[0]
    return len(w.roll20.worker.jobs), "Saw [[1d20cs>19+3[\u0421\u0438\u043b] ]]" in lines[0], s.character is before, w.clipboard.text == text, lines[0].startswith("**Strong** ")


@S.case("crit x3", "x3: +4 to the confirmation, by its name; die 18 is no crit", (True, 0))
def _():
    s, w, _saw, axe = ready()
    rc.copy_attack(w, rc._run(w), rid_of(s, axe))
    came(w, (23, (20,)))
    text = w.roll20.worker.jobs.pop(0)[1][0]
    rc.copy_attack(w, rc._run(w), rid_of(s, axe))
    came(w, (16, (18,)))
    return "[[1d20+3[\u0421\u0438\u043b]" in text and "+4[\u043a\u0440\u0438\u0442 \u00d73] ]]" in text, len(w.roll20.worker.jobs)


@S.case("ac", "AC 21: 22 hits, the confirmation 21 is enough, 20 is not; a new fight has no AC", (HIT, True, True, None))
def _():
    s, w, saw, _axe = ready()
    rr.set_ac(s, 21)
    out = []
    for total in (21, 20):
        rc.copy_attack(w, rc._run(w), rid_of(s, saw))
        came(w, (22, (19,)))
        came(w, (total, (total - 3,)))
        out.append(rr.text_of(w.tr, rr.mark(s, ("attack", rid_of(s, saw)))))
    s.dispatch("end_combat")
    rr.of(s)
    s.dispatch("start_combat")
    yes, no = "\u041a\u0440\u0438\u0442 \u043f\u043e\u0434\u0442\u0432\u0435\u0440\u0436\u0434\u0451\u043d", "\u041a\u0440\u0438\u0442 \u043d\u0435 \u043f\u043e\u0434\u0442\u0432\u0435\u0440\u0436\u0434\u0451\u043d"
    return HIT if HIT in out[0] else out[0], yes in out[0], no in out[1], rr.of(s).ac


@S.case("miss", "AC 30: 13 misses; no damage and no HP is changed by it", (True, True))
def _():
    s, w, saw, _axe = ready()
    rr.set_ac(s, 30)
    rc.copy_attack(w, rc._run(w), rid_of(s, saw))
    before = s.character
    came(w, (13, (10,)))
    return MISS in w.messages[-1], s.character is before


@S.case("buttons", "the AC is empty: two small buttons beside the number; a press writes the word there and into the log, the buttons go", (True, True, True, False))
def _():
    s, w, saw, _axe = ready()
    rid = rid_of(s, saw)
    rc.copy_attack(w, rc._run(w), rid)
    came(w, (13, (10,)))
    block = w.blocks["combat"].attack_list
    asked = rr.asks(s, rr.mark(s, ("attack", rid)))
    m = rr.say_hit(s, ("attack", rid), rr.HIT)
    s.note_line(m.lid, rr.text_of(w.tr, m))
    return asked, HIT in rr.short(w.tr, m), HIT in lines_of(s, w)[-1], rr.asks(s, m) or block is None


@S.case("lucky", "the lucky die at its number: the word; below it: nothing", (True, False))
def _():
    s, w, saw, _axe = ready(lucky=True)
    out = []
    for face in (20, 19):
        rc.copy_attack(w, rc._run(w), rid_of(s, saw))
        came(w, (13, (10,)), (face, (face,)))
        out.append(LUCKY in w.messages[-1])
    return tuple(out)


@S.case("round", "a new round takes the number away; an undo of the attack too", (True, None, None))
def _():
    s, w, saw, _axe = ready()
    key = ("attack", rid_of(s, saw))
    rc.copy_attack(w, rc._run(w), key[1])
    came(w, (13, (10,)))
    there = rr.mark(s, key) is not None
    assert s.undo().ok
    undone = rr.mark(s, key)
    rc.copy_attack(w, rc._run(w), key[1])
    came(w, (13, (10,)))
    assert s.dispatch("tick").ok
    return there, undone, rr.mark(s, key)


@S.case("skill", "a save has no line in the log: the message only, the line before it is not touched", (True, True))
def _():
    s, w, saw, _axe = ready()
    rc.copy_attack(w, rc._run(w), rid_of(s, saw))
    came(w, (13, (10,)))
    line = lines_of(s, w)[-1]
    ns_number.throw(w, "fort", "Fort")
    came(w, (4, (4,)))
    return w.messages[-1] == "Fort 4", lines_of(s, w)[-1] == line


@S.case("again", "'the same roll to hit again' after an attack is judged as an attack too: die 19 asks for its confirmation", (1, 1))
def _():
    s, w, saw, _axe = ready()
    rc.copy_attack(w, rc._run(w), rid_of(s, saw))
    came(w, (13, (10,)))
    done = type("R", (), {"ok": True})
    rc.after_press(w, lambda *_a, **_k: done, st.last(w.tr, s), {"formula": "", "name": "Again", "where": "", "aid": "", "iid": "", "again": True, "says": ""})
    n = len(w.roll20.worker.jobs)
    came(w, (22, (19,)))
    return n, len(w.roll20.worker.jobs)


@S.case("next round", "the answer comes after a new round: the log and the message have it, the weapon of the new round not", (None, True))
def _():
    s, w, saw, _axe = ready()
    rc.copy_attack(w, rc._run(w), rid_of(s, saw))
    assert s.dispatch("tick").ok
    came(w, (13, (10,)))
    return rr.mark(s, ("attack", rid_of(s, saw))), any(x.note.endswith("= 13") for x in s.fight_lines())


@S.case("later undo", "the undo of a later step keeps the number of the attack in the log; a resource that moved by itself does not get it", (True, "use_attack"))
def _():
    s, w, saw, _axe = ready()
    rc.copy_attack(w, rc._run(w), rid_of(s, saw))
    s.dispatch("spend_reaction", n=1)
    came(w, (13, (10,)))
    s.undo()
    from wp.app.steps import GAUGE_LINE
    kept = s.fight_lines()[-1].note.endswith("= 13")
    s._fight += (replace(s._fight[-1], lid=999, command=GAUGE_LINE),)
    return kept, s.command_line().command


def spell(s, w, eid, circle=1):
    if not any(x.spid == eid for x in s.character.spells):
        assert s.dispatch("catalog_add", **ui_data.take_params(s, "spells", eid)).ok
        assert s.character.spells[-1].spid == eid
    s.character = replace(s.character, mana=Pool(99, 99))
    return eid


@S.case("temporary HP", "False Life (on oneself only): the 7 that was read is written in, one undo takes the throw and the HP back", (7, 0, True))
def _():
    s, w, _saw, _axe = ready()
    sp = spell(s, w, "false_life")
    n = len(s.fight_lines())
    rc.throw_damage(w, rc._run(w), st.spell_now(w.tr, s, sp))
    came(w, (7, (6,)))
    have, rows = s.character.temp_hp, len(s.fight_lines()) - n
    assert s.undo().ok
    return have, s.character.temp_hp, rows == 1 and len(s.fight_lines()) == n


@S.case("temporary HP of a cast", "queue task 40: the 9 that was read after the cast (1d10 + the fixed part) stands at the status, nobody asks beside it, "
        "no reminder is left; one undo takes all of it", (9, 0, [], 0))
def _():
    from wp.model import derived_view as dv
    from wp.ui import cast_ui
    s, w, _saw, _axe = ready()
    s.character = replace(s.character, caster="mana", class_id="", class_info=None, level=5)
    sp = spell(s, w, "false_life")
    r = cast_ui.cast(w, rc._run(w), sp)
    assert r is not None and r.ok, r
    if not w.roll20.worker.jobs:                   # the damage is thrown apart: its button
        rc.throw_damage(w, rc._run(w), st.last(w.tr, s))
    came(w, (9, (4,)))
    ch = s.character
    got = sum(x.temp_hp_left for x in ch.statuses if x.active), ch.temp_hp, [n.nid for n in ch.trigger_notes if not n.handled and n.target == "temp_hp"]
    assert s.undo().ok
    return got + (dv.temp_hp_total(s.character),)


@S.case("undone", "the throw was undone, or its line cancelled, before the answer: nothing is written", (0, 0))
def _():
    s, w, _saw, _axe = ready()
    sp, out = spell(s, w, "false_life"), []
    for back in (lambda: s.undo(), lambda: s.fight_turn_line(s.fight_lines()[-1].lid)):
        rc.throw_damage(w, rc._run(w), st.spell_now(w.tr, s, sp))
        back()
        came(w, (7, (6,)))
        out.append(s.character.temp_hp)
    return tuple(out)


@S.case("another hero", "another hero is open when the answer comes: nothing is his", (0, 0, 0))
def _():
    s, w, saw, _axe = ready()
    sp = spell(s, w, "false_life")
    kept, name = s.character, s.name
    rc.copy_attack(w, rc._run(w), rid_of(s, saw))
    rc.throw_damage(w, rc._run(w), st.spell_now(w.tr, s, sp))
    s.save()
    s.new("Other%d" % len(w.messages))
    came(w, (22, (19,)))
    came(w, (7, (6,)))
    out = (s.character.temp_hp, len(w.roll20.worker.jobs), len(rr.of(s).marks))
    s.close(save=False)
    s.open(name)
    s.character = kept
    w.character_changed()
    return out


@S.case("healing", "Cure Light Wounds: the last cast was on himself: HP go up by the 5 read; it was for another alone: nothing; something else done in between = a step of its own, both undos right", (5, 0, (5, 0)))
def _():
    s, w, saw, _axe = ready()
    sp = spell(s, w, "cure_light_wounds")
    top = s.view("sheet")["hp"]["max"] if "hp" in s.view("sheet") else None
    s.character = replace(s.character, hp_current=(top or 30) - 20 if top and top > 25 else -10)
    base, out = s.character.hp_current, []
    for mine in (True, False):
        s.cast_for = (sp, ("@hero",) if mine else ("",))
        rc.throw_damage(w, rc._run(w), st.spell_now(w.tr, s, sp))
        came(w, (5, (4,)))
        out.append(s.character.hp_current - base)
        s.undo()
    s.cast_for = (sp, ("@hero",))
    rc.throw_damage(w, rc._run(w), st.spell_now(w.tr, s, sp))
    s.dispatch("spend_reaction", n=1)
    came(w, (5, (4,)))
    after = s.character.hp_current - base
    s.undo()
    return out[0], out[1], (after, s.character.hp_current - base)


@S.case("check", "the button: closed, no game, not read = words, the setting stays off, a file with counts and no chat; read = 'Read: 17', the setting goes on",
        (True, True, True, False, True, True, True))
def _():
    s, w, _saw, _axe = ready(read=False, combat=False)
    from wp.ui import read_ui
    said = []
    for kind in (cl.SHUT, cl.NO_TAB, cl.OK):
        assert w.roll20.try_reading()
        came(w, kind=kind, why="late")
        said.append(w.roll20.facts)
    off = s.setting("roll_read")
    path = os.path.join(os.path.dirname(s.user_dir), read_ui.CHECK_FILE)
    with open(path, encoding="utf-8") as f:
        text = f.read()
    w.roll20.try_reading()
    job, lines = came(w, (17, (12,)))
    return ("\u0437\u0430\u043a\u0440\u044b\u0442\u043e" in said[0], "\u0438\u0433\u0440" in said[1], read_ui.CHECK_FILE in said[2], off, '"why": "late"' in text and "WipeFinder" not in text,
            job == wk.TRY and lines == ("\u200b\n\u041f\u0440\u043e\u0432\u0435\u0440\u043a\u0430 WipeFinder - [[1d20+5 ]]",), "17" in w.roll20.facts and s.setting("roll_read"))


@S.case("potion asks", "the old look, or no game open: the number cannot be read, so the potion asks as before", (False, False, True))
def _():
    from wp.ui import read_ui
    s, w, _saw, _axe = ready()
    w.set_setting("roll_format", "rolls")
    old = read_ui.possible(w)
    w.set_setting("roll_format", "labels")
    w.roll20.worker.state = cl.CLOSED
    shut = read_ui.possible(w)
    w.roll20.worker.state = cl.READY
    return old, shut, read_ui.possible(w)


@S.case("potion", "a thing that heals 1d8+2 is not asked for: the die that was read is typed in, one undo", (True, 9, 0))
def _():
    from wp.model.character import Item
    from wp.core.effects import OneShot
    s, w, _saw, _axe = ready()
    if not any(i.iid == "p95pot" for i in s.character.items):
        assert s.dispatch("add_entry", collection="items", record=Item("p95pot", "Potion", quantity=9, consumable=True, on_use=(OneShot("hp", 2, "1d8"),))).ok
    s.character = replace(s.character, hp_current=-10)
    asked, base = len(w.messages), s.character.hp_current
    it = next(i for i in s.character.items if i.iid == "p95pot")
    run_action.use_item(rc._run(w), it, w)
    quiet = not any("1d8" in m and "?" in m for m in w.messages[asked:])
    came(w, (9, (7,)))
    have = s.character.hp_current - base
    s.undo()
    return quiet, have, s.character.hp_current - base


if __name__ == "__main__":
    sys.exit(S.run())

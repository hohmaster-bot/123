"""Package 95, 0b: a roll in the chat = ONE message of several lines without the name of the hero. The lines are written by hand from the
words of the owner (28 Dec 23:38-23:42). Str 16 (+3), BAB 0; Saw 2d6, crit from 19. Run: python Wp_claude/tests/ui/test_p95_lines.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, "..", "core"), os.path.join(HERE, "..", "model")):
    sys.path.insert(0, p)
from _runner import Suite  # noqa: E402

from wp.app import creature_view as cv  # noqa: E402
from wp.app import roll_lines as rls  # noqa: E402
from wp.app import roll_line as rl  # noqa: E402
from wp.app import roll_read as rr  # noqa: E402
from wp.app import roll_text as rt  # noqa: E402
from wp.roll20 import page  # noqa: E402
from wp.ui import creature_play, ns_number, run_action  # noqa: E402
from wp.ui import roll_copy as rc  # noqa: E402

import test_p95r_look as look  # noqa: E402

S = Suite("test_p95_lines")
STR = "\u0421\u0438\u043b"
HIT, HURT, LUCKY = "\u041f\u043e\u043f\u0430\u0434\u0430\u043d\u0438\u0435", "\u0423\u0440\u043e\u043d", "\u0421\u0447\u0430\u0441\u0442\u043b\u0438\u0432\u0430\u044f"
CRIT = "*\u043a\u0440\u0438\u0442 19-20 \u00d72, \u043f\u043e\u0434\u0442\u0432\u0435\u0440\u0436\u0434\u0435\u043d\u0438\u0435 +0*"
EVERY = []


def window(**settings):
    s, w, saw = look.window()
    for key, value in dict({"roll_format": "lines", "roll_target": "copy", "roll_read": False, "roll_lucky_apart": False}, **settings).items():
        w.set_setting(key, value)
    return s, w, saw


def lines(w):
    text = w.clipboard.text
    assert text.startswith("\u200b\n") and page.lines_of(text) == [text], text
    return text.split("\n")[1:]


@S.case("attack", "the name, the hit, the crit in words as the last line; the damage apart says it in the head and its kind on the line", (
        ["**Saw**", HIT + " - [[1d20cs>19+3[" + STR + "] ]]", CRIT],
        ["**Saw, \u0443\u0440\u043e\u043d**", "\u0420\u0443\u0431\u044f\u0449\u0438\u0439 - [[2d6+3[" + STR + "] ]]"]))
def _():
    s, w, saw = window()
    rid = look.rid_of(w, saw)
    rc.copy_attack(w, None, rid)
    first = lines(w)
    rc.throw_damage(w, None, look.st.of_row(w.tr, s, "attack", rid))
    return first, lines(w)


@S.case("together", "one macro: hit, damage, lucky in this order; the way of the press stands in the name", (
        ["**Saw, \u0430\u0433\u0440\u0435\u0441\u0441\u0438\u0432\u043d\u0430\u044f**", HIT, HURT, LUCKY + " 20+"], "**Saw, \u043c\u0435\u0442\u043a\u0430\u044f**"))
def _():
    _s, w, saw = window(roll_lucky_apart=True)
    rc.copy_attack(w, None, look.rid_of(w, saw), "aggressive", both=True)
    first = [x.split(" - ")[0] for x in lines(w)[:4]]
    rc.copy_attack(w, None, look.rid_of(w, saw), "aimed")
    return first, lines(w)[0]


@S.case("reading", "while the result is read the crit is not written: the program throws the confirmation itself", (False, ["**Saw**", "\u041f\u043e\u0434\u0442\u0432\u0435\u0440\u0436\u0434\u0435\u043d\u0438\u0435 \u043a\u0440\u0438\u0442\u0430 - [[1d20cs>19+3[" + STR + "] ]]"]))
def _():
    s, w, saw = window(roll_target="roll20", roll_read=True)
    row = look.st.of_row(w.tr, s, "attack", look.rid_of(w, saw)).hits[0].row
    text = rc.message(w, rt.attack(w.tr, [row], "lines", (rt.ATTACK,)))
    sure = rc.message(w, rr.confirm_text(w.tr, row, fmt="lines"))
    window()
    return CRIT in text, sure.split("\n")[1:]


def row(**more):
    return dict({"kind": "attack", "name": "Bow", "type": "ranged", "to_hit": 5, "damage": 2, "dice": "1d8", "types": ("piercing",), "parts": (("1d6", 0, "fire", "", ""),),
                 "crit_range": 20, "crit_mult": 3, "lucky": 18, "crit_hint": 4, "hit_lines": (), "damage_lines": ()}, **more)


@S.case("kinds", "piercing 1d8+2 and fire 1d6: a box each; doubled each; half of it (rounded once) stays one box", (
        ["**Bow, \u0443\u0440\u043e\u043d**", "\u041a\u043e\u043b\u044e\u0449\u0438\u0439 - [[1d8+2 ]]", "\u041e\u0433\u043e\u043d\u044c - [[1d6 ]]"], 2, 1))
def _():
    _s, w, _saw = window()

    def made(mods=rt.PLAIN, **more):
        return rls.finish(w.tr, rt.damage(w.tr, row(**more), mods, (), "lines")).split("\n")[1:]
    return made(), sum(")*2 ]]" in x for x in made(rt.Mods(double=True))), sum("[[" in x for x in made(halved=True))


@S.case("two strikes", "the first strike with its damage, then the second", [HIT + " 1", "\u041a\u043e\u043b\u044e\u0449\u0438\u0439 \u0443\u0440\u043e\u043d 1", "\u0423\u0440\u043e\u043d \u043e\u0433\u043d\u0451\u043c 1",
                                                                          HIT + " 2", "\u041a\u043e\u043b\u044e\u0449\u0438\u0439 \u0443\u0440\u043e\u043d 2", "\u0423\u0440\u043e\u043d \u043e\u0433\u043d\u0451\u043c 2"])
def _():
    _s, w, _saw = window()
    rows = [row(name="Bow %d/2" % n) for n in (1, 2)]
    text = rt.NL.join([rt.attack(w.tr, rows, "lines", (rt.ATTACK,))] + [rt.damage(w.tr, r, rt.PLAIN, (), "lines") for r in rows])
    return [x.split(" - ")[0] for x in rls.finish(w.tr, text).split("\n")[2:] if "[[" in x]


@S.case("odd names", "a name with * and [ in it, empty lines and a line of spaces break nothing", (["**Bow of A**", HIT + " - [[1d20 ]]", "words"], 1))
def _():
    _s, w, _saw = window()
    text = rt.attack(w.tr, [row(name="*Bow* of [A]", to_hit=0)], "lines", (rt.ATTACK,)) + "\n\n   \nwords"
    got = rls.finish(w.tr, text, reading=True)
    return got.split("\n")[1:], rl.boxes(got)


@S.case("save words", "the save of a spell in short words; no save = None; one the program cannot read = no words", ("\u0412\u043e\u043b\u044f \u043f\u043e\u043b\u043e\u0432\u0438\u043d\u0430", "\u0420\u0435\u0444\u043b\u0435\u043a\u0441 \u043f\u043e\u043b\u043e\u0432\u0438\u043d\u0430", None, None, "",
        "\u0412\u043e\u043b\u044f \u043e\u0442\u043c\u0435\u043d\u044f\u0435\u0442"))
def _():
    _s, w, _saw = window()
    return tuple(rls.save_words(w.tr, x) for x in ("Will half (harmless); see text", "Reflex half", "none (harmless)", "", "see text", "none or Will negates; see text"))


def every():
    if not EVERY:
        EVERY.append(look.every())
        EVERY[0][1].set_setting("roll_format", "lines")
    return EVERY[0]


@S.case("spells", "wizard 1: DC = 10 + circle + Int; the caster level always; a buff without a throw is said too", (True, True, True, ["CL 1"]))
def _():
    from wp.model import class_view
    s, w, _places = every()
    look.spells(w, "shield", "charm_person")
    out = []
    for name in ("Cure Light Wounds", "Charm Person", "Shield"):
        w.clipboard.text = ""
        run_action.cast(w, s, w.tr, rc._run(w), spid=look.spid(s, name), both=True)
        out.append(lines(w))
    dc = class_view.spell_dc(s.character, 1)
    return out[0][1] == "\u041a\u0421 %d (\u0412\u043e\u043b\u044f \u043f\u043e\u043b\u043e\u0432\u0438\u043d\u0430), CL 1" % dc, out[1] == ["**Charm Person**", "\u041a\u0421 %d (\u0412\u043e\u043b\u044f \u043e\u0442\u043c\u0435\u043d\u044f\u0435\u0442), CL 1" % dc], out[2][0] == "**Shield**", [x for x in out[2][1:] if x.startswith("CL")]


@S.case("every", "every place that throws: one message, never the name of the hero, a dash before each box, no raw key, no sign of the inside", ([], True))
def _():
    import re
    s, w, places = every()
    wrong = []
    for name, press in places.items():
        w.clipboard.text = ""
        press()
        t = w.clipboard.text
        fine = page.lines_of(t) == [t] and t.startswith("\u200b\n") and "Hero" not in t and "/r" not in t and t.count("[[") == rl.boxes(t) == t.count(" - [[") and "\x01" not in t and "\x02" not in t
        if not fine or "\n\n" in t or re.search(r"(source|roll|attack|btype|stat|damage_type|save_how)\.[a-z]", t):
            wrong.append((name, t))
    return wrong, len(places) > 40


@S.case("creature", "a creature says its own name with what it does", (True, True))
def _():
    s, w, _saw = window()
    if not s.character.creatures:
        creature_play.call_row(w, rc._run(w), cv.templates(s)[0][0])
    b = cv.card(s, s.character.creatures[0].cid)
    name = rls.plain(b["head"]["name"])
    creature_play.attack(w, None, b["head"]["id"], 0)
    first = lines(w)
    creature_play.save(w, None, b["head"]["id"], "will")
    return first[0].startswith("**%s: " % name) and first[1].startswith(HIT + " - "), lines(w)[0] == "**%s**" % name


@S.case("sender", "the sender gives the whole message as one; the old look a line a message", (1, 2))
def _():
    s, w, saw = window()
    rc.copy_attack(w, None, look.rid_of(w, saw), both=True)
    one = len(page.lines_of(w.clipboard.text))
    w.set_setting("roll_format", "rolls")
    rc.copy_attack(w, None, look.rid_of(w, saw), both=True)
    return one, len(page.lines_of(w.clipboard.text))


@S.case("words of a read damage", "piercing 7 and fire 4 read: each by its name", "\u041a\u043e\u043b\u044e\u0449\u0438\u0439 7 \u00b7 \u041e\u0433\u043e\u043d\u044c 4")
def _():
    s, w, _saw = window(roll_target="roll20", roll_read=True)
    with rl.noted() as notes:
        text = rt.damage(w.tr, row(), rt.PLAIN, (), "lines")
    m, _threats = rr.arrived(w.tr, s, rr.Press(notes=rl.plan(rc.message(w, text), notes)), ((7, (5,)), (4, (4,))))
    window()
    return rr.text_of(w.tr, m)


if __name__ == "__main__":
    sys.exit(S.run())

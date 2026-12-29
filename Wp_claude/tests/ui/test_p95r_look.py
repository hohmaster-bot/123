"""Package 95R A: ONE look for every roll ("**Name** what I do [[the throw]]") through the window, a line a press. Numbers by hand: Str 16
(+3), Dex 14 (+2), no class (BAB 0). The list EVERY = all places that throw something; no "/r" and no line break in any of them, and a box
is closed after a space. Run: python Wp_claude/tests/ui/test_p95r_look.py"""
import os
import re
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, "..", "core"), os.path.join(HERE, "..", "model")):
    sys.path.insert(0, p)
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402

from wp.settings import store  # noqa: E402

DEFAULT = store.default_of("roll_format")

from wp.app import creature_view as cv  # noqa: E402
from wp.app import roll_line as rl  # noqa: E402
from wp.app import standard_rows as sdr  # noqa: E402
from wp.app import strikes as st  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.core.damage import Pool  # noqa: E402
from wp.ui import creature_play, ns_number, press_ask, run_action  # noqa: E402
from wp.ui import roll_copy as rc  # noqa: E402

from test_p79ba import hero  # noqa: E402
from test_p79be import Box, strong, weapon  # noqa: E402

S = Suite("test_p95r_look")
KEPT = []


def window():
    """One hero for the texts of an attack: Saw 2d6, crit from 19, a bow 60 ft x3."""
    if not KEPT:
        s, w = strong("p95r-look")
        for key, value in (("language", "ru"), ("roll_format", "labels"), ("roll_damage_way", "apart"), ("roll_lucky_apart", False)):
            w.set_setting(key, value)
        saw = weapon(s, w, "Saw", damage_medium="2d6", crit_range="19")
        KEPT.append((s, w, saw))
    s, w, saw = KEPT[0]
    w.clipboard.text = ""
    return s, w, saw


def rid_of(w, it):
    return next(r["id"] for r in w.blocks["combat"].attack_list.rows if r["kind"] == "attack" and r.get("weapon") == it.iid)


@S.case("default", "who never chose has the look with lines (package 95); the old look stays a choice and gives '/r'", ("lines", True))
def _():
    s, w, saw = window()
    w.set_setting("roll_format", "rolls")
    rc.copy_attack(w, None, rid_of(w, saw))
    old = w.clipboard.text
    w.set_setting("roll_format", "labels")
    return DEFAULT, old.startswith("/r 1d20cs>19+3 \\ Saw")


@S.case("attack", "whose, with what, the throw with its sources, the crit and the confirmation in words", "**Strong** Saw [[1d20cs>19+3[\u0421\u0438\u043b] ]], \u043a\u0440\u0438\u0442 19-20 \u00d72, \u043f\u043e\u0434\u0442\u0432\u0435\u0440\u0436\u0434\u0435\u043d\u0438\u0435 +0")
def _():
    s, w, saw = window()
    rc.copy_attack(w, None, rid_of(w, saw))
    return w.clipboard.text


@S.case("no empty source", "nothing to add: only the die; a part of 0 is not said", ("[[1d20 ]]", "[[1d20-2[x] ]]", "[[1d20+3 ]]"))
def _():
    from wp.app import roll_text as rt
    return rt.number_box(0, (("x", 0),)), rt.number_box(-2, (("x", -2), ("y", 0))), rt.number_box(3)


@S.case("second", "the second attack of a round names its penalty: 3 - 5", "[[1d20cs>19+3[\u0421\u0438\u043b]-5[\u0441\u043b\u0435\u0434. \u0430\u0442\u0430\u043a\u0430] ]]")
def _():
    s, w, saw = window()
    assert s.dispatch("set_iterative_count", n=1).ok
    rc.copy_attack(w, None, rid_of(w, saw))
    s.dispatch("set_iterative_count", n=0)
    return re.search(r"\[\[.*? \]\]", w.clipboard.text).group(0)


@S.case("abbreviations", "the setting of the abbreviations holds in the throw: CMB becomes the word of the third set", (True, True))
def _():
    s, w, _saw = window()
    ns_number.throw(w, "cmb", "CMB")
    first = w.clipboard.text
    w.set_setting("abbreviations", "cyrillic")
    ns_number.throw(w, "cmb", "CMB")
    second = w.clipboard.text
    w.set_setting("abbreviations", "mixed")
    return "CMB [[1d20+3[" in first, "\u0411\u041c [[1d20+3[" in second


def spells(w, *ids):
    for eid in ids:
        assert w.session.dispatch("catalog_add", **ui_data.take_params(w.session, "spells", eid)).ok


def spid(s, name):
    return next(x.spid for x in s.character.spells if x.name == name)


def every():
    """{the place: a press of it}: attack, damage, lucky, both at once, aimed, free, save, skill, ability, initiative, CMB, a condition, common
    maneuvers with and without a weapon, a technique and its CMB, concentration, spell (ray, damage, healing, temporary HP), a creature."""
    from test_p90_play import made
    _ok, _d, _s, w = made("ragmal", "volshebnik")
    s = w.session
    w.clipboard = Box()
    for key, value in (("language", "ru"), ("roll_format", "labels"), ("roll_damage_way", "apart"), ("roll_lucky_apart", True)):
        w.set_setting(key, value)
    spells(w, "ray_of_frost", "scorching_ray", "cure_light_wounds", "aid", "shocking_grasp")
    for name, more in (("Bash", {}), ("Trip it", {"special": {"roll": "cmb"}}), ("Twice", {"special": {"strikes": 2}})):
        assert s.dispatch("add_maneuver", name=name, required_tags=(), **more).ok
    s.character = replace(s.character, name="Hero", mana=Pool(99, 99))
    w.answer_choice = press_ask.COPY
    w.character_changed()
    from wp.app import attack_rows as ar
    rid = next(r["id"] for r in ar.rows(s) if r["kind"] == "attack" and r["available"])
    out = {"attack": lambda: rc.copy_attack(w, None, rid), "aimed": lambda: rc.copy_attack(w, None, rid, "aimed"),
           "aggressive": lambda: rc.copy_attack(w, None, rid, "aggressive"), "both": lambda: rc.copy_attack(w, None, rid, both=True),
           "damage": lambda: rc.row_damage(w, None, "attack", rid), "focus": lambda: press_ask.focus(w, "X", 15)}
    for n in ("fort", "ref", "will", "initiative", "cmb", "ability:str", "skill:" + s.character.skills[0].sid if hasattr(s.character.skills, "__getitem__") and s.character.skills and hasattr(s.character.skills[0], "sid") else "ref"):
        out["number " + n] = lambda n=n: ns_number.throw(w, n, n)
    out["condition"] = lambda: ns_number.throw(w, "fort", "Fort", 2, "poison")
    for r in sdr.rows(s, w.tr):
        out["standard " + r["id"]] = lambda m=r["id"]: rc.copy_standard(w, m)
        for rec, _name, _n in r["with"][:1]:
            out["standard with " + r["id"]] = lambda m=r["id"], x=rec: rc.copy_standard(w, m, x)
    for r in [x for x in ar.rows(s) if x["kind"] == "maneuver" and x["rows"]][:12]:
        out["technique " + r["id"]] = lambda m=r["id"]: rc.copy_maneuver(w, m, both=True)
        out["technique cmb " + r["id"]] = lambda m=r["id"]: rc.copy_maneuver(w, m, cmb=True)
    for name in ("Ray of Frost", "Scorching Ray", "Cure Light Wounds", "Aid", "Shocking Grasp"):
        out["damage of " + name] = lambda n=name: rc.throw_damage(w, None, st.spell_now(w.tr, s, spid(s, n)))
        if name in ("Scorching Ray", "Aid"):       # circle 2: above the mana of level 1
            continue
        out["cast " + name] = lambda n=name: run_action.cast(w, s, w.tr, rc._run(w), spid=spid(s, n), both=True)
    return s, w, out


@S.case("every", "every place that throws something: one line, the name of the hero in bold, a box after a space, no '/r'", ([], True, True))
def _():
    s, w, places = every()
    wrong = []
    for name, press in places.items():
        w.clipboard.text = ""
        press()
        t = w.clipboard.text
        fine = t.startswith("**Hero** ") and "\n" not in t and "/r" not in t and t.count("[[") == rl.boxes(t) and (rl.boxes(t) or "technique" in name) and "+-" not in t
        if not fine or re.search(r"(source|roll|attack|btype|stat)\.[a-z]", t):
            wrong.append((name, t))
    return wrong, len(places) > 40, any(n.startswith("technique") for n in places)


@S.case("creature", "a creature: its own name in bold, not the hero's: attack, damage, save, skill, CMB", [])
def _():
    s, w, _saw = window()
    e = cv.templates(s)[0][0]
    assert s.dispatch("add_creature", entry=e).ok if "add_creature" in __import__("wp.commands.base", fromlist=["x"]).REGISTRY else creature_play.call_row(w, rc._run(w), e).ok
    b = cv.cards(s)[0] if hasattr(cv, "cards") else cv.card(s, s.character.creatures[0].cid)
    cid, name, out = b["head"]["id"], b["head"]["name"], []
    presses = [lambda: creature_play.attack(w, None, cid, 0), lambda: creature_play.damage(w, None, cid, 0), lambda: creature_play.cmb(w, None, cid)]
    presses += [lambda k=k: creature_play.save(w, None, cid, k) for k in ("fort", "ref", "will")]
    presses += [lambda: creature_play.skill(w, None, cid, 0)] if b["skills"] else []
    for do in presses:
        do()
        t = w.clipboard.text
        if not t.startswith("**%s** " % name) or "/r" in t or "\n" in t or "Strong" in t or t.count(name) != 1 or not rl.boxes(t):
            out.append(t)
    return out


@S.case("creature reads", "two pieces of a creature = two strikes of one press, and its confirmation says its own name", (2, True))
def _():
    from wp.app import creature_rolls as cr
    from wp.app import roll_read as rr
    s, w, _saw = window()
    if not s.character.creatures:
        creature_play.call_row(w, rc._run(w), cv.templates(s)[0][0])
    b = cv.card(s, s.character.creatures[0].cid)
    with rl.noted() as notes:
        made = cr.strike(w.tr, b, 0, "labels", pieces=2)
    press = creature_play._pressed(w, made, notes)
    return sum(1 for n in rl.plan(made.text, press.notes) if n.kind == rl.HIT), press.who == b["head"]["name"] and press.kind == rr.ATTACK


if __name__ == "__main__":
    sys.exit(S.run())

"""Package 86 F1 / F2 (owner 2026-12-24; RULES/combat.md "Styles of Ranniag"): the dragon tail is a buff of no action
whose +1d6 is only for knuckles used in the style while its stance is on; concentration only for bows; "integrity"
gives back 2 of the lost maximum of the balance. Numbers by hand.
Run: python Wp_claude/tests/model/test_p86f.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))

from _runner import Suite  # noqa: E402

from test_p85b import ME, SEMPER, STANCE, hero, run  # noqa: E402

from wp.model import attack_view as av  # noqa: E402
from wp.model import records as rec  # noqa: E402

S = Suite("test_p86f")
TAIL = "me_liquescit.tail"


def dice(s, kind):
    """The extra dice of the damage of the attack with this kind of weapon."""
    ch = s.character
    iid = next(i.iid for i in ch.items if i.wkind == kind)
    record = next(r for r in rec.visible(ch) if r.item == iid)
    return [p.dice for p in av.attack(ch, record).parts if p.dice]


def damage(s, kind):
    ch = s.character
    iid = next(i.iid for i in ch.items if i.wkind == kind)
    return av.attack(ch, next(r for r in rec.visible(ch) if r.item == iid)).damage


def state(s):
    ch = s.character
    from wp.commands import action_cmds as act
    return ch.balance_current, act.actions_current(ch), sum(1 for x in ch.statuses if x.active and x.name.startswith("\u0425\u0432"))


@S.case("tail-knuckles", "the tail: 10 balance, no action, one status; +1d6 for the knuckles of the style; a second press "
        "takes the price only", ([], (20, 0, 1), ["1d6"], (10, 0, 1), ["1d6"]))
def _():
    s = hero(ME, 8, ("me_knuckles",))
    run(s, "start_combat")
    run(s, "set_active_stance", fid=STANCE[ME])
    s.character = replace(s.character, balance_current=30)
    before, actions = dice(s, "me_knuckles"), state(s)[1]
    run(s, "use_maneuver", mid=TAIL)
    first = state(s)
    one = dice(s, "me_knuckles")
    run(s, "use_maneuver", mid=TAIL)
    second = state(s)
    return (before, (first[0], actions - first[1], first[2]), one, (second[0], actions - second[1], second[2]),
            dice(s, "me_knuckles"))


@S.case("tail-narrow", "not for the dagger of the style; not without the stance; back with the stance", ([], ["1d6"], [], ["1d6"]))
def _():
    s = hero(ME, 8, ("me_knuckles", "me_dagger"))
    run(s, "start_combat")
    run(s, "set_active_stance", fid=STANCE[ME])
    s.character = replace(s.character, balance_current=30)
    run(s, "use_maneuver", mid=TAIL)
    dagger, knuckles = dice(s, "me_dagger"), dice(s, "me_knuckles")
    on = s.character.active_stance
    s.character = replace(s.character, active_stance=None)
    off = dice(s, "me_knuckles")
    s.character = replace(s.character, active_stance=on)
    return dagger, knuckles, off, dice(s, "me_knuckles")


@S.case("concentration", "two presses: +2 damage of the long bow; nothing for CQB of the same style", (2, 0))
def _():
    s = hero(SEMPER, 6, ("longbow",))
    bow = damage(s, "longbow")
    run(s, "use_maneuver", mid="semper_eligit.concentration")
    run(s, "use_maneuver", mid="semper_eligit.concentration")
    got = damage(s, "longbow") - bow
    t = hero(SEMPER, 6, ("longbow",))
    from test_p85b import take
    take(t, "weapons", "cqb")
    run(t, "equip_hands", iid=t.character.items[-1].iid)
    cqb = damage(t, "cqb")
    t.character = replace(t.character, statuses=s.character.statuses)
    return got, damage(t, "cqb") - cqb


@S.case("lost-maximum", "integrity: 2 of the lost maximum come back, not above the natural one", ((5, 3), (1, 0), (0, 0)))
def _():
    out = []
    for lost in (5, 1, 0):
        s = hero(ME, 8, ("me_knuckles",))
        run(s, "start_combat")
        run(s, "set_active_stance", fid=STANCE[ME])
        s.character = replace(s.character, energy_lost=lost, balance_current=10)
        run(s, "use_maneuver", mid="me_liquescit.integrity")
        out.append((lost, s.character.energy_lost))
    return tuple(out)


@S.case("does-line", "what a thing does: the use, the status it gives with its effects, the constant effect, the charges; "
        "nothing countable = the text", ("\u0425\u041f +1d8 +2; Spirits: A +4; A +1; does.charges:3", "Just a thing."))
def _():
    from wp.app import does

    def tr(key, **kw):
        return {"resource.hp": "\u0425\u041f", "number.attack": "A", "effect_target.attack": "A"}.get(
            key, "%s:%s" % (key, kw.get("n")) if kw else key)
    known = {"spirits": ("Spirits", does.cv.status_from_entry(
        {"id": "spirits", "name": "Spirits", "effects": [{"target": "attack", "value": 4}]}).effects)}
    entry = {"id": "t", "name": "T", "on_use": [{"resource": "hp", "amount": 2, "dice": "1d8"}],
             "on_use_status": "spirits", "effects_off": [{"target": "attack", "value": 1}],
             "usage": {"charges": 3}}
    return does.of_entry(tr, None, entry, known), does.of_entry(tr, None, {"id": "u", "text": "Just a\nthing."}, {})


@S.case("module-start", "the lists start with the present rule set and the common things; 'all' and one module by "
        "choice; another rule set starts over", ((True, True, True, False), (True, False), (True, True), False))
def _():
    from wp.app import module_view as mv
    mv.reset()
    here = tuple(mv.shows(e, "classic") for e in ({}, {"module": "core"}, {"module": "classic"}, {"module": "ranniag"}))
    under = mv.shows({"module": "ranniag"}, "ranniag"), mv.shows({"module": "godbound"}, "ranniag")
    mv.put("classic", mv.ALL)
    all_ = mv.shows({"module": "ranniag"}, "classic"), mv.choice("classic") == mv.ALL
    mv.choice("ranniag")
    out = mv.shows({"module": "godbound"}, "classic")
    mv.reset()
    return here, under, all_, out


@S.case("module-catalog", "the catalog of a Classic character hides the things of Ranniag, of a Ranniag one shows them",
        (False, True, True))
def _():
    from wp.app import module_view as mv
    from wp.app import ui_data
    mv.reset()
    s = hero(ME, 8, ())
    now = s.character
    ids = lambda: {r.id for r in ui_data.catalog_index(s, "", "weapon_groups", fields={"module": mv.HERE})["rows"]}
    s.character = replace(now, mechanics=replace(now.mechanics, mid="classic", effects=()))
    classic = ids()
    s.character = now
    ran = ids()
    everything = {r.id for r in ui_data.catalog_index(s, "", "weapon_groups", fields={"module": mv.ALL})["rows"]}
    return "me_liquescit" in classic, "me_liquescit" in ran, classic < everything

if __name__ == "__main__":
    sys.exit(S.run())

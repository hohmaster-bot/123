"""Queue task 70, stage 2: a copy on the hero follows its own entry and keeps its state; the mark "from a friend" (RULES/catalog.md "Own
things"). Run: python Wp_claude/tests/model/test_p99_follow.py"""
import os
import sys
import tempfile
from dataclasses import replace

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import create as cr  # noqa: E402
from wp.app import own_things as ot  # noqa: E402
from wp.app import sharing  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402

S = Suite("test_p99_follow")
AC = {"target": "ac", "value": 1}


def session():
    d = tempfile.mkdtemp()
    s = Session(os.path.join(d, "c"), os.path.join(d, "s"))
    s.new_player("hero")
    return s


def tr(key, **params):
    from wp.i18n import i18n
    return i18n.t(key, "ru", **params)


def add(s, kind, /, **fields):
    r = s.catalog_command(kind, "catalog_add_entry", fields=fields)
    assert r.ok, (r.reason, r.params)
    return r.info["id"]


def take(s, kind, eid):
    r = s.dispatch("catalog_add", **ui_data.take_params(s, kind, eid))
    assert r.ok, (r.reason, r.params)
    return s


def edit(s, kind, eid, **fields):
    r = s.catalog_command(kind, "catalog_edit_entry", eid=eid, **fields)
    assert r.ok, (r.reason, r.params)


ENTRIES = (("weapons", {"name": "Blade", "groups": ["basic_simple"], "damage_medium": "1d8", "hands": 1, "enchant": 1, "activation_day": 1}),
           ("armor_shields", {"name": "Plate", "kind": "armor", "category": "medium", "ac_bonus": 5}),
           ("items", {"name": "Ring", "slot": "ring", "effects_off": [AC], "usage": {"charges": 3, "recharge": "long_rest"}}),
           ("spells", {"name": "Spark", "circle": 1, "casting_time": "1 round"}), ("statuses", {"name": "Mood", "effects": [AC], "duration": "infinite"}),
           ("feats", {"name": "Knack", "effects": [AC], "statuses": [{"id": "knack_on", "name": "Knack on", "effects": [AC]}]}),
           ("trainings", {"name": "Drill", "price": 5, "effects": [AC], "module": "classic"}))


@S.case("fresh", "a thing just taken is what its entry says, for every kind; the entry changed on the sheet of another hero: it is not, and one press "
        "brings it up to date", ([], [], []))
def _():
    s = session()
    made = [(k, add(s, k, **f)) for k, f in ENTRIES]
    for k, i in made:
        take(s, k, i)
    fresh = [r.name for r in ot.rows(s, tr) if r.stale or not r.on_hero]
    other = s.character
    for k, i in made:
        edit(s, k, i, name="New " + i)
    s.character = other                        # as a hero that was not open then
    still = [r.name for r in ot.rows(s, tr) if not r.stale]
    for k, i in made:
        assert ot.bring(s, k, i).ok
    return fresh, still, [k for k, _e in ot.stale(s)]


@S.case("state", "a ring with one of three charges spent, worn, two of them: the bonus 1 -> 2 and 3 -> 5 charges: 2 left, worn, two; one undo", (
        (2, 5, 2, True, 2), (1, 3, 2, True, 2)))
def _():
    s = session()
    eid = add(s, "items", **ENTRIES[2][1])
    take(s, "items", eid)
    it = s.character.items[-1]
    s.character = replace(s.character, items=s.character.items[:-1] + (replace(it, equipped=True, quantity=2, usage=replace(it.usage, charges_current=2)),))

    def now():
        x = s.character.items[-1]
        return int(x.effects_off[0].value), x.usage.charges_max, x.usage.charges_current, x.equipped, x.quantity
    edit(s, "items", eid, effects_off=[dict(AC, value=2)], usage={"charges": 5, "recharge": "long_rest"})
    a = now()
    s.undo()
    return a, now()


@S.case("full", "a full thing stays full: 3 of 3 -> 5 of 5; fewer uses than are left: 3 of 3 -> 1 of 1", ((5, 5), (1, 1)))
def _():
    s = session()
    eid = add(s, "items", **ENTRIES[2][1])
    take(s, "items", eid)
    out = []
    for n in (5, 1):
        edit(s, "items", eid, usage={"charges": n, "recharge": "long_rest"})
        u = s.character.items[-1].usage
        out.append((u.charges_current, u.charges_max))
    return tuple(out)


@S.case("hand", "what the player changed by hand on the sheet stays (the name), the rest follows (the damage)", ("My own", "2d6"))
def _():
    s = session()
    eid = add(s, "weapons", **ENTRIES[0][1])
    take(s, "weapons", eid)
    s.character = replace(s.character, items=s.character.items[:-1] + (replace(s.character.items[-1], name="My own"),))
    edit(s, "weapons", eid, name="Entry", damage_medium="2d6")
    return s.character.items[-1].name, s.character.items[-1].damage_medium


@S.case("brought", "a feat: its status follows, a new one comes, one that is gone goes, the switched on one stays on",
        ({"knack_on": (True, 3), "second": (False, 1)}, {"second": (False, 1)}))
def _():
    s = session()
    row = dict(ENTRIES[5][1]["statuses"][0])
    eid = add(s, "feats", **ENTRIES[5][1])
    take(s, "feats", eid)
    s.dispatch("activate_status", sid="knack_on")

    def now():
        return {x.sid: (x.active, int(x.effects[0].value)) for x in s.character.statuses}
    second = {"id": "second", "name": "Second", "effects": [AC]}
    edit(s, "feats", eid, statuses=[dict(row, effects=[dict(AC, value=3)]), second])
    a = now()
    edit(s, "feats", eid, statuses=[second])
    return a, now()


@S.case("untouched", "a change of an entry the hero does not have makes no step on the sheet", (0, 0))
def _():
    s = session()
    eid = add(s, "items", **ENTRIES[2][1])
    before = s.character
    edit(s, "items", eid, name="X")
    return s.character.log_seq - before.log_seq, len(s.character.items) - len(before.items)


@S.case("friend", "an entry that came by a code has the mark, one's own has none; the mark does not travel on and is not in an entry made after it",
        (False, True, False, False))
def _():
    a, b = session(), session()
    eid = add(a, "items", **ENTRIES[2][1])
    code = sharing.entry_code(a, "items", eid)
    r = sharing.import_code(b, code)
    assert r.ok, r.reason
    got = cr._entry(b, "items", r.info["id"])
    again = session()
    n = sharing.import_code(again, sharing.entry_code(b, "items", r.info["id"]))
    main, _along = sharing.linked_of(b, "items", got)
    assert n.ok
    return "from_friend" in cr._entry(a, "items", eid), bool(got.get("from_friend")), "from_friend" in main, "from_friend" in cr.seed(b, "worn", r.info["id"])


@S.case("mine", "an own ability of the sheet and a special attack made for the hero go into the catalog and come to another hero with everything they do", (
        ("Fury", ("feat:fury",), 3, 1, ((-2, "ac"),), "2 + level"), ("Kick", 6, 1, 2, "own", "3d6", 7, ("unarmed",)), (True, "attack")))
def _():
    from wp.app import to_mine as tm
    s = session()
    r = s.dispatch("add_own_ability", title="Fury", text="t", mode="active", charges_max=3, recharge="long_rest", number_name="DC",
                   number_formula="2 + level", effects=[{"target": "ac", "value": -2}], price="uses")
    assert r.ok, (r.reason, r.params)
    r = s.dispatch("add_maneuver", name="Kick", required_tags=("unarmed",), actions=2, cost_balance=6, cost_reactions=1, damage=7,
                   special={"damage_mode": "own", "extra_dice": "3d6"})
    assert r.ok, (r.reason, r.params)
    mid = s.character.maneuvers[-1].mid
    own = ot.is_sheet_attack(s, mid)
    a, m = tm.ability(s, "fury"), tm.technique(s, mid)
    assert a.ok and m.ok, (a.reason, a.params, m.reason, m.params)
    kind = cr.view_of("feats", cr._entry(s, "feats", m.info["id"]))
    s.new_player("other")
    for eid in (a.info["id"], m.info["id"]):
        take(s, "feats", eid)
    f = next(x for x in s.character.feats if x.title == "Fury")
    k = next(x for x in s.character.maneuvers if x.name == "Kick")
    assert not ot.stale(s), ot.stale(s)
    return ((f.title, tuple(x.spend for x in f.actives), f.usage.charges_max, len(f.numbers), tuple((e.value, e.target) for e in f.effects),
             f.numbers[0].formula), (k.name, k.cost_balance, k.cost_reactions, k.actions, k.special.damage_mode, k.special.extra_dice, k.damage,
                                     k.required_tags), (own, kind))


@S.case("groups", "the kinds of the page: by what the entry is", ("weapon", "worn", "worn", "spell", "status", "feat", "other", "consumable", "ability", "attack"))
def _():
    more = (("items", {"consumable": True}), ("feats", {"use_cost": {"resource": "mana"}}), ("feats", {"maneuvers": [{"id": "m"}]}))
    return tuple(ot.group_of(k, e) for k, e in ENTRIES + more)


if __name__ == "__main__":
    sys.exit(S.run())

"""Package 87A M6: the damage as a throw of its own, letter by letter (RULES/combat.md "Damage as a throw of its own"): x2,
the maximum, both, an add-on, the confirmation of a crit (x2 +0, x3 +4, x4 +8, the damage never multiplied); the numbers are
those of the attack, not of the press; prices, uses, undo, the lines of the combat log.
By hand: Str 16 (+3); the blade 3d6 with +6 = 3d6+9, maximum 18. Run: python Wp_claude/tests/app/test_p87d.py"""
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

os.environ["WIPEFINDER_DATA"] = tempfile.mkdtemp(prefix="wp87d")

from wp.app import roll_text as rt  # noqa: E402
from wp.app import strikes as st  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.core.effects import Effect, Status  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model.character import Character, Feat, Item, Maneuver, Special  # noqa: E402
from wp.core.damage import Pool  # noqa: E402

BALANCE = 8
S = Suite("test_p87d")
RID = "weapon:blade"


def tr(key, **p):
    return i18n.t(key, "en", **p)


def blade(mult=2, wkind="longsword"):
    return Item(iid="blade", name="Blade", kind="weapon", groups=("blades",), hands=1, damage_medium="3d6",
                damage_small="3d6", in_hands=True, carried=True, wkind=wkind, crit_range=20, crit_mult=mult)


def strike(sid, active=True, **data):
    return Status(sid.upper(), sid=sid, active=active, strike=data)


def session(*statuses, fight=True, item=None, **changes):
    ch = Character()
    ch = replace(ch, abilities=dict(ch.abilities, str=replace(ch.abilities["str"], base=16)), items=(item or blade(),),
                 statuses=tuple(statuses), **changes)
    s = Session(*(tempfile.mkdtemp(prefix="wp87d") for _n in range(2)))
    s.new("Hero", ch)
    s.character = replace(ch, statuses=ch.statuses + (Status("Plus", sid="plus", effects=(Effect("damage", 6),)),),
                          feats=(Feat(fid="bal", title="Poise", cost=0, effects=(Effect("balance_max", 10),)),))
    if fight:
        assert s.dispatch("start_combat").ok
        s.character = replace(s.character, balance_current=BALANCE)
    return s


def attack(s, rid=RID, **more):
    r = s.dispatch("use_attack", rid=rid, **more)
    assert r.ok, r
    return st.last(tr, s)


def formula(s, moment=None, extra=()):
    return st.button_text(tr, s, moment or st.last(tr, s), extra)


@S.case("macros", "the four forms of the owner", ("3d6+9", "(3d6+9)*2", "18+9", "(18+9)*2"))
def _():
    out = []
    for given in ({}, {"double": True}, {"max": True}, {"max": True, "double": True}):
        s = session(*((strike("a", **given),) if given else ()))
        attack(s)
        out.append(formula(s))
    return tuple(out)


@S.case("add-on", "the x2 of an ability doubles the add-ons too: (3d6+9+1d8)*2", ("3d6+9+1d8", "(3d6+9+1d8)*2"))
def _():
    s = session(strike("a", dice="1d8"), strike("b", False, double=True))
    attack(s)
    one = formula(s)
    s.dispatch("activate_status", sid="b")
    return one, formula(s)


@S.case("crit", "the confirmation: the attack once more, +0 / +4 / +8 for x2 / x3 / x4; the damage is as usual",
        (("1d20+3", "3d6+9"), ("1d20+3+4", "3d6+9"), ("1d20+3+8", "3d6+9")))
def _():
    out = []
    for mult in (2, 3, 4):
        s = session(item=blade(mult))
        s.settings("settings_set", key="roll_format", value="rolls")
        text, _sids = st.damage(tr, s, attack(s), crit=True)
        lines = text.split(rt.NL)
        out.append(tuple(x.split(" ")[1].replace("cs>20", "") for x in lines))
    return tuple(out)


@S.case("then", "a status that ends between the attack and the damage still counts: +5 then, 3d6+14", ("3d6+14", "3d6+9"))
def _():
    s = session(Status("Rage", sid="rage", effects=(Effect("damage", 5),)))
    attack(s)
    s.dispatch("remove_status", sid="rage")
    now = st.of_row(tr, s, "attack", RID)
    return formula(s), formula(s, now)


@S.case("price", "a switch with a price: the attack pays nothing, the damage pays, it goes off; a miss = nothing paid; undo "
                 "gives all back", (0, 3, False, 0, True))
def _():
    s = session(strike("a", max=True, cost_balance=3))
    full = s.character.balance_current
    m = attack(s)
    first = full - s.character.balance_current
    _text, sids = st.damage(tr, s, m)
    assert s.dispatch("throw_damage", name=m.name, sids=sids).ok
    after = full - s.character.balance_current, s.character.statuses[0].active
    s.undo()
    return (first,) + after + (full - s.character.balance_current, s.character.statuses[0].active)


@S.case("short", "a price that cannot be paid stops the throw and changes nothing", (False, True))
def _():
    s = session(strike("a", max=True, cost_balance=9999))
    attack(s)
    r = s.dispatch("throw_damage", name="x", sids=("a",))
    return r.ok, s.character.statuses[0].active


@S.case("free-stays", "a free switch stays on after the throw; an ordinary attack without switches changes nothing but its "
                      "line", (True, 2))
def _():
    s = session(strike("a", dice="1d8"))
    attack(s)
    s.dispatch("throw_damage", name="x", sids=("a",))
    return s.character.statuses[0].active, len(s.fight_lines())


@S.case("line", "the damage is a line that is cancelled alone: the attack stays, the price comes back", (True, 0, True))
def _():
    s = session(strike("a", max=True, cost_balance=3))
    full = s.character.balance_current
    m = attack(s)
    s.dispatch("throw_damage", name=m.name, sids=("a",))
    line = s.fight_lines()[-1]
    r = s.fight_turn_line(line.lid, True)
    return r.ok, full - s.character.balance_current, st.last(tr, s) is not None


@S.case("condition", "an add-on with moved_ge:2: grey before two movements, in the macro after them; moving after the attack "
                     "is too late", ("3d6+9", "3d6+9", "3d6+9+1d8"))
def _():
    s = session(strike("a", dice="1d8", condition="moved_ge:2"))
    attack(s)
    one = formula(s)
    s.dispatch("move"), s.dispatch("move")
    late = formula(s)
    attack(s)
    return one, late, formula(s)


@S.case("itself", "a technique with the mark: the add-on with moved_ge:1 is not in its own damage, only in the next one",
        ("3d6+9", "3d6+9+1d8"))
def _():
    m = Maneuver("t", "Dash", moves=True, special=Special(with_what="any"))
    s = session(strike("a", dice="1d8", condition="moved_ge:1"), maneuvers=(m,))
    out = []
    for _n in range(2):
        assert s.dispatch("use_maneuver", mid="t", record=RID).ok
        out.append(formula(s))
    return tuple(out)


@S.case("kinds", "a switch for ranged attacks does nothing with a blade and is not offered", ("3d6+9", 0))
def _():
    s = session(strike("a", double=True, kinds=("ranged",)))
    m = attack(s)
    return formula(s), len(st.ticks(tr, s, m))


@S.case("two", "two attacks one after another: the damage is of the second; its undo brings the first back; a new round: none",
        (-2, 3, True))
def _():
    s = session()
    attack(s), attack(s)
    second = st.last(tr, s).hits[0].row["to_hit"]
    s.undo()
    first = st.last(tr, s).hits[0].row["to_hit"]
    s.dispatch("tick")
    return second, first, st.last(tr, s) is None


@S.case("targets", "3 targets: three damages in one text; the second did not hit: two; none hit: nothing", (3, 2, ""))
def _():
    m = Maneuver("t", "Sweep", special=Special(with_what="any", targets=True))
    s = session(maneuvers=(m,))
    assert s.dispatch("use_maneuver", mid="t", record=RID, targets=3).ok
    moment = st.last(tr, s)
    s.settings("settings_set", key="roll_format", value="rolls")
    count = lambda: st.damage(tr, s, moment)[0].count("3d6")
    out = [count()]
    st.tick(s, moment, missed=(1,))
    out.append(count())
    st.tick(s, moment, missed=(0, 1, 2))
    return tuple(out) + (st.damage(tr, s, moment)[0],)


@S.case("max-technique", "a technique that is always at the maximum: 18+9; with x2 (18+9)*2", ("18+9", "(18+9)*2"))
def _():
    m = Maneuver("t", "Crush", special=Special(with_what="any", max_damage=True))
    s = session(strike("a", False, double=True), maneuvers=(m,))
    assert s.dispatch("use_maneuver", mid="t", record=RID).ok
    one = formula(s)
    s.dispatch("activate_status", sid="a")
    return one, formula(s)


@S.case("cancel", "a marked technique cancelled alone, with an ordinary attack after it: the action, the movement and the status "
                  "that ended by the movement come back; the attack after it stays", ((2, 1, False), (1, 0, True), 1))
def _():
    from wp.commands.action_cmds import actions_current, actions_max
    m = Maneuver("t", "Dash", moves=True, special=Special(with_what="any"))
    s = session(Status("Mark", sid="m", ends_on_move=True), maneuvers=(m,))
    facts = lambda: (actions_max(s.character) - actions_current(s.character), s.character.moves_round,
                     next(x.active for x in s.character.statuses if x.sid == "m"))
    assert s.dispatch("use_maneuver", mid="t", record=RID).ok
    attack(s)
    before = facts()
    lid = next(x.lid for x in s.fight_lines() if x.command == "use_maneuver")
    assert s.fight_turn_line(lid).ok
    return before, facts(), sum(1 for x in s.fight_lines() if x.command == "use_attack" and not x.cancelled)


@S.case("free", "a free attack has its damage as every other: no action, a reaction, 3d6+9", (0, "3d6+9"))
def _():
    from wp.commands.action_cmds import actions_current, actions_max
    s = session()
    r = s.dispatch("free_attack", rid=RID)
    assert r.ok, r
    return actions_max(s.character) - actions_current(s.character), formula(s)


@S.case("uses", "a switch with 2 uses: each throw takes one, the third has it no more", (1, 0, "3d6+9"))
def _():
    s = session(replace(strike("a", double=True), charges=Pool(2, 2)))
    out = []
    for _n in range(2):
        m = attack(s)
        if not s.character.statuses[0].active:
            assert s.dispatch("activate_status", sid="a").ok
        _t, sids = st.damage(tr, s, m)
        assert s.dispatch("throw_damage", name="x", sids=sids).ok
        out.append(s.character.statuses[0].charges.current)
    attack(s)
    return tuple(out) + (formula(s),)


@S.case("peace", "out of combat: the attack copied last; a plain damage changes nothing and is no line",
        ("3d6+9", False))
def _():
    s = session(fight=False)
    s.plain_attack = ("use_attack", {"rid": RID}, s.character)
    text = formula(s)
    return text, st.pay(s, ())


if __name__ == "__main__":
    sys.exit(S.run())

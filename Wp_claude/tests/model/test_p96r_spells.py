"""Queue task 40, points 3, 6, 8 (owner 28 Dec 2026): the statuses of the spells of circles 0-3 and the large sizes above. Numbers by hand from the
spell texts and RULES/spells.md "The statuses of the spells". Run: python Wp_claude/tests/model/test_p96r_spells.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.app import spell_self as sps  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.catalog.item_fields import effect  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.core import bonuses as bo  # noqa: E402
from wp.core import formula as fm  # noqa: E402
from wp.model import classes as klass  # noqa: E402
from wp.model import defense_view as dfv  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import effect_form as ff  # noqa: E402
from wp.model import size_view as sv  # noqa: E402
from wp.model import spell_blocks as sb  # noqa: E402

S = Suite("test_p96r_spells")
SPELLS = {e["id"]: e for e in cs.load_shipped("spells").entries}
CLASSES = {e["id"]: e for e in cs.load_shipped("classes").entries}
STATUSES = {e["id"]: e for e in cs.load_shipped("statuses").entries}


def hero(level=6, *ids, **more):
    ch = replace(ck.hero(), level=level, **more)
    for i in ids:
        ch = dispatch(ch, "catalog_add", kind="spells", entry=SPELLS[i]).state
    return ch


def put(ch, n=0, index=0):
    """The status of the n-th learned spell on himself."""
    return dispatch(ch, "spell_status", spid=ch.spells[n].spid, index=index).state


def all_of(level, *ids):
    ch = hero(level, *ids)
    for i in range(len(ids)):
        ch = put(ch, i)
    return ch


def plus(ch, target):
    return dv.total(ch, target)


@S.case("bless", "Bless: +1 morale to hit, no damage; with Aid no more (both morale); with the morale scale 4 (+2) the larger, 2", (1, 0, 1, 2))
def _():
    ch = all_of(6, "bless")
    both = all_of(6, "bless", "aid")
    fight = replace(ch, in_combat=True, morale_scale=4)
    return plus(ch, bo.ATTACK), plus(ch, bo.DAMAGE), plus(both, bo.ATTACK), plus(fight, bo.ATTACK)


@S.case("divine favor", "luck +1 at 1-5, +2 at 6-8, +3 from 9 on (at 20 too), to hit and damage; 10 rounds; added to Bless (another kind): 3",
        ((1, 1), (2, 2), (3, 3), (3, 3), 10, 3))
def _():
    at = [all_of(n, "divine_favor") for n in (3, 6, 9, 20)]
    return tuple((plus(c, bo.ATTACK), plus(c, bo.DAMAGE)) for c in at) + (at[0].statuses[-1].remaining, plus(all_of(6, "bless", "divine_favor"), bo.ATTACK))


@S.case("events", "what a status counts has not happened when it starts: Blood Armor 0, after 3 blows +3, at most 5; Anticipate Thoughts 2, then 3; "
        "a stack of Unravel Destiny counts from the start (-2)", (0, 3, 5, "min(5,2+events)", -2))
def _():
    ch = hero(6, "blood_armor")
    base, ch = dv.ac(ch), put(ch)
    sid = ch.statuses[-1].sid
    at = lambda n: dv.ac(dispatch(ch, "set_status_stacks", sid=sid, stacks=n).state) - base      # noqa: E731
    destiny = STATUSES[SPELLS["unravel_destiny"]["status_block"][0]["status"]]["effects"]
    from wp.core import effects as ef
    st = ef.Status("a", sid="a", effects=tuple(effect(e) for e in destiny))
    hit = next(b.value for b in ef.bonuses_from((st,)) if b.target == "attack")
    return (dv.ac(ch) - base, at(3), at(7), next(e["value"] for e in STATUSES[SPELLS["anticipate_thoughts"]["status_block"][0]["status"]]["effects"]), hit)


@S.case("events back", "the number of events goes back to 0; a status that counts stacks begins with 1 and refuses 0", (0, "status_stacks_range"))
def _():
    from wp.commands import CommandError
    from wp.core import effects as ef
    ch = put(hero(6, "blood_armor"))
    sid, base = ch.statuses[-1].sid, dv.ac(hero(6))
    ch = dispatch(dispatch(ch, "set_status_stacks", sid=sid, stacks=4).state, "set_status_stacks", sid=sid, stacks=0).state
    other = dispatch(hero(), "add_status", status=ef.Status("x", sid="x", effects=(ef.Effect("attack", "stacks"),)), active=True).state
    try:
        dispatch(other, "set_status_stacks", sid="x", stacks=0)
        return dv.ac(ch) - base, "allowed"
    except CommandError as e:
        return dv.ac(ch) - base, e.reason


@S.case("ranger", "a Ranger of level 6 casts at 3: Barkskin +2 (a mage of level 6: 2 + 3 / 3 = 3), 100 x 3 rounds (600)", ((3, 2, 300), (6, 3, 600)))
def _():
    out = []
    for cid in ("reindzher", ""):
        ch = hero(6, "barkskin")
        ch = dispatch(ch, "set_class", class_id=cid, catalog={cid: CLASSES[cid]}).state if cid else ch
        got = put(ch)
        out.append((klass.caster_level(ch), dv.ac(got) - dv.ac(ch), got.statuses[-1].nominal_rounds))       # long: until ended, the rounds are kept beside
    return tuple(out)


@S.case("energy", "Resist Energy: five rows, the cast starts ONE; fire at level 6: 10, at 7: 20, at 11: 30, at 20: 30; the other kinds nothing",
        (5, (), 10, 20, 30, 30, 0))
def _():
    ch = hero(6, "resist_energy")
    got = [dfv.resist(put(replace(ch, level=n)), "fire") for n in (6, 7, 11, 20)]
    return (len(sps.picks(ch.spells[0])), sps.on_cast(ch.spells[0])) + tuple(got) + (dfv.resist(put(ch), "cold"),)


@S.case("energy learned before", "a hero who learned Resist Energy when it was only words has the five rows too", 5)
def _():
    from wp.model.class_types import SpellStatus
    ch = hero(6, "resist_energy")
    old = replace(ch.spells[0], status_block=(SpellStatus("\u0421", "words", "buff", "100 * level"),))
    return len(sps.picks(old))


@S.case("quick", "a quick button asks which energy: the answer goes into the cast; nobody asks = only the price", ((1,), None))
def _():
    ch = hero(6, "resist_energy")
    step = {"command": "cast_spell", "params": {"spid": ch.spells[0].spid}}
    return sps.quick_params(ch, step, None, lambda name, found: found[1][0]).get("on_self"), sps.quick_params(ch, step).get("on_self")


@S.case("large", "Str, Con, Dex, AC, DR, size, SR of a medium hero 10 / 10 / 10 at level 14: Animal Growth 18, 14, 8: AC 10 + 2 - 1 - 1 = 10; Righteous Might "
        "14, 14, 8: 10 + 2 - 1 - 1, DR 5; Legendary Proportions 16, 14, 10: 10 + 6 - 1 = 15, DR 10; Frightful Aspect the same, SR 10 + 7 = 17",
        ((18, 14, 8, 10, 0, "large", 0), (14, 14, 8, 10, 5, "large", 0), (16, 14, 10, 15, 10, "large", 0), (16, 14, 10, 15, 10, "large", 17)))
def _():
    out = []
    for i in ("animal_growth", "righteous_might", "legendary_proportions", "frightful_aspect"):
        ch = put(hero(14, i))
        out.append(tuple(dv.ability_current(ch, s) for s in ("str", "con", "dex")) + (dv.ac(ch), dfv.dr(ch), sv.size(ch), dfv.spell_resistance(ch)))
    return tuple(out)


@S.case("might at 15", "Righteous Might from level 15 on: DR 10; Enlarge and Legendary Proportions together: still large", (10, "large"))
def _():
    return dfv.dr(all_of(15, "righteous_might")), sv.size(all_of(14, "enlarge_person", "legendary_proportions"))


@S.case("again", "Aid cast again while it lasts: 5 + 6 = 11 thrown, 8 damage, then 2 + 6: 8, held by the status; it ends: 0", (11, 3, 8, 0, 0))
def _():
    from wp.commands import dispatch as d
    def thrown(ch, n):
        return d(ch, "run_trigger_action", nid=[x for x in ch.trigger_notes if not x.handled][-1].nid, typed=n).state
    a = thrown(put(hero(6, "aid")), 5)
    hit = d(a, "take_damage", amount=8).state
    b = thrown(put(hit), 2)
    return dv.temp_hp_total(a), dv.temp_hp_total(hit), dv.temp_hp_total(b), b.temp_hp, dv.temp_hp_total(d(b, "remove_status", sid=b.statuses[-1].sid).state)


@S.case("saved before", "a hero of version .29.3 with Enlarge Person learned and on: opened now his copy is a buff of size: large; a row he changed stays", (0, "large", ()))
def _():
    import json
    from wp.model.class_types import SpellStatus
    from wp.storage import entry_fill
    from wp.core import effects as ef
    with open(entry_fill.PATH, encoding="utf-8") as f:
        data = json.load(f)
    row = data["spells"]["2026.12.29.4"]["enlarge_person"]["status_block"][0]
    was = data["statuses"]["2026.12.29.4"]["spellauto_enlarge_person"]
    ch = hero(6, "enlarge_person")
    old = SpellStatus(**dict(row, text="words"))
    on = ef.Status(was["name"], sid="e", source="spell:enlarge_person", effects=tuple(effect(e) for e in was["effects"]))
    ch = replace(ch, spells=(replace(ch.spells[0], status_block=(old,)),), statuses=(on,))
    got = entry_fill._filled_all(ch, "2026.12.29.3")
    mine = entry_fill._filled_all(replace(ch, spells=(replace(ch.spells[0], status_block=(replace(old, rounds="7"),)),)), "2026.12.29.3")
    return sps.on_cast(got.spells[0])[0], sv.size(got), sps.on_cast(mine.spells[0])


@S.case("melee only", "a status with a bonus to melee attacks alone (Deadly Juggernaut) reaches the blow: 3 events = +3, a bow nothing", (3, 0))
def _():
    from wp.model.attack_view import drum
    from wp.model.character import AttackRecord
    ch = put(hero(6, "deadly_juggernaut"))
    ch = dispatch(ch, "set_status_stacks", sid=ch.statuses[-1].sid, stacks=3).state
    return tuple(bo.total(drum(ch, AttackRecord("r", "unarmed", "unarmed", kind=k), None), bo.ATTACK) for k in ("melee", "ranged"))


@S.case("becomes large", "Frightful Aspect and Enlarge Person: two enlargements, the largest counts: large", "large")
def _():
    return sv.size(all_of(14, "frightful_aspect", "enlarge_person"))


@S.case("no -1", "no status with a step of size writes the -1 to hit or the AC of the size beside it", [])
def _():
    return [e["id"] for e in STATUSES.values() if any(x["target"] == "size_step" for x in e.get("effects", ()))
            and any(x["target"] == "attack" or x["target"] == "ac" and x.get("btype") in ("size", "flat") for x in e["effects"])]


@S.case("whole catalog", "every row of every spell: its status exists, every target is known, every formula is right, the rounds are a number at level 1", [])
def _():
    bad, ch = [], hero(1)
    for e in SPELLS.values():
        for row in sb.from_entry(e):
            st = STATUSES.get(row.status) if row.status else {}
            if st is None or not row.name:
                bad.append((e["id"], "status"))
                continue
            for x in st.get("effects", ()):
                one = effect(x)
                try:
                    if isinstance(one.value, str):
                        fm.validate(one.value)
                except fm.FormulaError:
                    bad.append((e["id"], one.value))
                if not ff.target_ok(one.target):
                    bad.append((e["id"], one.target))
                if one.target.startswith("resist:") and one.target[7:] not in dfv.TYPES:
                    bad.append((e["id"], one.target))
            if row.rounds:
                from wp.commands.status_cmds import rounds
                if rounds(ch, row) is None:
                    bad.append((e["id"], row.rounds))
    return bad


if __name__ == "__main__":
    sys.exit(S.run())

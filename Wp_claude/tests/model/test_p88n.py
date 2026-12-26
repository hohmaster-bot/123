"""Package 88 C2: the animal of the Rejndzher. Numbers by hand: a hero of level 6 with BAB 6, Fortitude 5, Reflex 5, Will 2 and 48 HP (6 x 8)
typed in the test; the sample wolf of the catalog: HP 13, AC 14, touch 12, flat-footed 12, saves 5 / 5 / 1, CMB 2, CMD 14, bite +2 1d6+1.
Run: python Wp_claude/tests/model/test_p88n.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "core")]
from _runner import Suite  # noqa: E402
from test_p88c import draft, go, played  # noqa: E402

from wp.catalog import store  # noqa: E402
from wp.model import classes as klass  # noqa: E402
from wp.model import creature_bond as cb  # noqa: E402
from wp.model import summons as sm  # noqa: E402

S = Suite("test_p88n")
BOND = "reind_bond"


def sample(eid):
    return dict(next(e for e in store.load_shipped("summon_templates").entries if e["id"] == eid))


def hero(level=6, **numbers):
    s = played(draft("reindzher", level))
    go(s, "edit_sheet", hp_rolls=(8,) * level)
    go(s, "set_class_numbers", bab=numbers.get("bab", 6), fort=numbers.get("fort", 5), ref=5, will=2)
    return s


def wolf(s, **more):
    go(s, "summon_from_template", entry=dict(sample("sample_wolf"), **more), bond=BOND)
    return s.character.creatures[-1]


def now(s, cr=None):
    return sm.numbers(s.character, sm.find(s.character, (cr or s.character.creatures[-1]).cid))


@S.case("numbers", "half of the hero: BAB 3, Fort 2, Ref 2, Will 1, HP 24; the wolf is better in all but the HP; armor +3 (level 6 / 2), not at the touch",
        (3, {"fort": 5, "ref": 5, "will": 1}, True, 17, 12, 15))
def _():
    s = hero()
    n = now(s, wolf(s))
    return n["bab"], n["saves"], n["hp_max"] == 24, n["ac_cells"]["2"], n["touch"], n["flat_footed"]


@S.case("weak", "a weak animal is lifted: saves 0 -> 2 / 2 / 1; its BAB 1 -> 3: the bite +2 -> +4, CMB 2 -> 4, CMD 14 -> 16",
        ({"fort": 2, "ref": 2, "will": 1}, 3, 4, 4, 16))
def _():
    s = hero()
    n = now(s, wolf(s, saves={"fort": "0", "ref": "0", "will": "0"}, bab="1", tier="companion"))
    return n["saves"], n["bab"], n["attacks"][0]["bonus"], n["cmb"], n["cmd"]


@S.case("hp", "HP: the animal of 5 HP has half of the hero's and is whole; the bond ends: 5 again; bound again: whole again", (True, True, 5, True))
def _():
    s = hero()
    cr = wolf(s, hp_max="5")
    half = 24
    a = sm.hp_max(s.character, cr) == half, cr.hp_current == half
    go(s, "bond_creature", cid=cr.cid, fid="")
    off = sm.hp_max(s.character, s.character.creatures[-1])
    go(s, "set_creature_hp", cid=cr.cid, value=5)
    go(s, "bond_creature", cid=cr.cid, fid=BOND)
    return a + (off, s.character.creatures[-1].hp_current == half)


@S.case("enemy", "the enemy of the hero switched on: +4 at level 6 (2, and 2 more from level 5): the bite +2 -> +6, its damage +4, Fort 5 -> 9, not twice through the half; off: as before", (
    (2, 0, 5), (6, 4, 9), 2, (2, 0, 5)))
def _():
    s = hero()
    cr = wolf(s)

    def seen():
        n = now(s, cr)
        return n["attacks"][0]["bonus"], n["attacks"][0]["damage_more"], n["saves"]["fort"]
    first = seen()
    go(s, "use_active", fid="reind_foe", aid="foe")
    second, low = seen(), cb.floor(s.character, sm.find(s.character, cr.cid), "fort")
    go(s, "use_active", fid="reind_foe", aid="foe")
    return first, second, low, seen()


@S.case("one", "one animal at a time: a new bond frees the old one; one undo takes the animal and the bond back", (["", BOND], [BOND]))
def _():
    s = hero()
    wolf(s)
    wolf(s)
    two = [c.bond for c in s.character.creatures]
    s.undo()
    return two, [c.bond for c in s.character.creatures]


@S.case("cr", "the CR has to be below the level: at level 1 a CR 1 is warned (limit 1), 1/2 is fine, no CR = no word", (1, None, None))
def _():
    s = hero(1)
    return tuple(cb.warned(s.character, wolf(s, cr=x)) for x in ("1", "1/2", ""))


@S.case("own", "an own animal by the form: typed numbers, barding +4 over the natural armor; edited: the bond stays", (10 + 3 + 4, BOND, "2"))
def _():
    s = hero()
    go(s, "create_creature", fields={"name": "Bear", "tier": "companion", "hp_max": "19", "ac": "10", "cr": "2", "inventory": [
        {"id": "bard", "name": "Barding", "armor": 4, "equipped": True}]}, bond=BOND)
    cid = s.character.creatures[-1].cid
    ac = now(s)["ac_cells"]["2"]
    go(s, "edit_creature", cid=cid, fields={"notes": "x"})
    cr = s.character.creatures[-1]
    return ac, cr.bond, cr.cr


@S.case("stays", "the sample is a summoning of 5 rounds, a bound animal is not: a companion with 3 actions of its own, there after 6 rounds",
        ("companion", 3, True))
def _():
    s = hero()
    cr = wolf(s)
    go(s, "start_combat")
    for _i in range(6):
        go(s, "tick")
    cr = sm.find(s.character, cr.cid)
    return cr.tier, sm.actions_max(s.character, cr), cr.active


@S.case("free", "a creature without a bond: nothing of it (the wolf as it stands in the catalog)", (None, 14, 13, 2))
def _():
    s = hero()
    go(s, "summon_from_template", entry=sample("sample_wolf"))
    n = now(s)
    assert klass.bab(s.character) == 6
    return n["bab"], n["ac_cells"]["2"], n["hp_max"], n["attacks"][0]["bonus"]


if __name__ == "__main__":
    sys.exit(S.run())

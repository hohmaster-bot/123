"""Package 94B, the rules of the owner (2026-12-28): the enchantment in trip / disarm / sunder; the unarmed strike is a natural attack; the
beast of the eldrimancer. Expected numbers by hand from RULES/combat.md, classes_src/koldun.txt 331-340. ASCII only.
Run: python Wp_claude/tests/model/test_p94b_rules.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for p in ("core", "live", "characters", "ui"):
    sys.path.insert(0, os.path.join(HERE, "..", p))
from _runner import Suite  # noqa: E402
import _ns_kit as nsk  # noqa: E402

from wp.core import dice  # noqa: E402
from wp.model import attack_view as av  # noqa: E402
from wp.model import records as rec  # noqa: E402
from wp.model import standard as std  # noqa: E402
from wp.model import touch_first as tf  # noqa: E402
from wp.rules_data import rules as rd  # noqa: E402

S = Suite("test_p94b_rules")
MARK = "volsh_field_mark_transmutation"
HATE, BEAST = "koldun_eldri_hate", "koldun_eldri_beast"


class Fixed:
    """Every die shows the same side."""

    def __init__(self, n):
        self.n = n

    def randint(self, _a, b):
        return min(self.n, b)


def numbers(s, item_word):
    """(to hit, damage bonus) of the first attack whose record is the bare hand / is not."""
    ch = s.character
    with rd.using(ch):
        r = next(r for r in rec.visible(ch) if (r.item == rec.UNARMED) == (item_word == "bare") and rec.attack_available(ch, r)[0])
        a = av.attack(ch, r)
    return a.to_hit, a.damage


@S.case("natural", "combat.md [OWNER 28 Dec 16:27]: Klementina with the mark: overload 3 -> 4 = the unarmed strike +1 / +1, the stick +1 / 0; without the mark nothing",
        ((1, 1), (1, 0), (0, 0)))
def _():
    s, _w = nsk.window("clementine", fight=True)
    assert s.dispatch("adjust_value", resource="overload", delta=3).ok
    assert s.dispatch("activate_status", sid=MARK).ok
    bare, stick = numbers(s, "bare"), numbers(s, "stick")
    s.dispatch("adjust_value", resource="overload", delta=1)
    now = numbers(s, "bare"), numbers(s, "stick")
    s.dispatch("remove_status", sid=MARK)
    off = numbers(s, "bare")
    s.dispatch("adjust_value", resource="overload", delta=-1)
    low = numbers(s, "bare")
    d = lambda x, y: (x[0] - y[0], x[1] - y[1])
    return d(now[0], bare), d(now[1], stick), d(off, low)


@S.case("old-file", "ARCH/compat.md: a file of 2026.12.28.3 has the situational bonus; read now it is counted", ("natural", ""))
def _():
    s, _w = nsk.window("clementine")
    e = next(e for x in s.character.statuses if x.sid == MARK for e in x.effects if e.target == "damage")
    return e.weapon, getattr(e, "situational", "")


@S.case("touch", "volshebnik.txt: the first natural attack of a round goes against the touch AC; a stick before it takes nothing; the next round again",
        (True, True, False, True))
def _():
    s, _w = nsk.window("clementine", fight=True)
    s.dispatch("adjust_value", resource="overload", delta=5)
    s.dispatch("activate_status", sid=MARK)
    stick = next(r.rid for r in rec.visible(s.character) if r.item != rec.UNARMED and rec.attack_available(s.character, r)[0])
    out = [tf.now(s.character, rec.UNARMED)]
    s.dispatch("use_attack", rid=stick)
    out.append(tf.now(s.character, rec.UNARMED))
    s.dispatch("use_attack", rid=rec.UNARMED)
    out.append(tf.now(s.character, rec.UNARMED))
    s.dispatch("tick")
    return tuple(out + [tf.now(s.character, rec.UNARMED)])


@S.case("enchant", "combat.md [OWNER 28 Dec 13:08]: +2 activated: trip, disarm, sunder +2, bull rush +0; not activated: 0", (2, 2, 2, 0, 0))
def _():
    s, _w = nsk.window("rn_warrior")
    ch = s.character
    arm = next(r for r in std.armed(ch) if r.item != rec.UNARMED)

    def of(c, mid):
        with rd.using(c):
            return std.number(c, mid, arm)

    def with_(**f):
        return replace(ch, items=tuple(replace(i, **f) if i.iid == arm.item else i for i in ch.items))
    on, off = with_(enchant=2, activated=True, activation_day=1), with_(enchant=2, activated=False, activation_day=1)
    return tuple(of(on, m) - of(ch, m) for m in ("trip", "disarm", "sunder", "bull_rush")) + (of(off, "trip") - of(ch, "trip"),)


@S.case("base-id", "every entry of the class abilities keeps its own id; only a repeated copy loses its number", ([], "koldun_direct_contact"))
def _():
    from wp.catalog import store
    from wp.model import class_view as cv
    from wp.model.character import Feat
    f = lambda i: Feat(i, source="class:x")
    return ([e["id"] for e in store.load_shipped("class_abilities").entries if cv.base_id(f(e["id"])) != e["id"]],
            cv.base_id(f("koldun_direct_contact_2")))


# ---------------------------------------------------------------- the beast
def eldrimancer(tokens, pressure, level=3):
    import test_p88c as c
    d = c.draft("koldun", level, training=3000, scores=dict(str=10, dex=14, con=14, int=12, cha=16), rules="classic")
    s = c.played(d)
    have = {f.fid for f in s.character.feats}
    from wp.catalog import store
    for e in store.load_shipped("class_abilities").entries:
        if e["id"] in (HATE, BEAST) and e["id"] not in have:
            assert s.dispatch("catalog_add", kind="class_abilities", entry=e).ok, e["id"]
    assert s.dispatch("start_combat").ok
    if pressure:
        assert s.dispatch("set_morale", value=pressure).ok
    if tokens:
        assert s.dispatch("adjust_value", resource="pool:eldri_hate", delta=tokens).ok
    return s


def tokens_of(s):
    return next(p.current for p in s.character.pools if p.pid == "eldri_hate")


WOLF = {"id": "x", "name": "W", "hit_dice": "4d8", "stats": {"con": "14"}, "hp_max": "1"}


@S.case("call", "koldun.txt 338: 4d8, con 14 (+2): dice all 3 = 8+3+3+3 + 2x4 = 25; tokens 0, pressure -2 -> -3, 10 rounds; one undo takes everything back",
        (25, 0, -3, 10, True, (4, -2, 0)))
def _():
    s = eldrimancer(4, -2)
    with dice.using(Fixed(3)):
        r = s.dispatch("call_beast", entry=WOLF)
    assert r.ok, (r.reason, r.params, r.info)
    ch, cr = s.character, s.character.creatures[-1]
    st = next(x for x in ch.statuses if x.sid == "eldri_beast")
    got = int(cr.hp_max), tokens_of(s), ch.morale_scale, cr.rounds, st.active
    s.undo()
    return got + ((tokens_of(s), s.character.morale_scale, len(s.character.creatures)),)


@S.case("bonus", "koldun.txt 340: AC, attack and damage + the circle of the beast (max circle + 1), speed +5; two beasts do not add up", True)
def _():
    from wp.model import classes
    s = eldrimancer(0, -2)
    s.dispatch("call_beast", entry=WOLF)
    s.dispatch("call_beast", entry=WOLF)
    circle = int(classes.max_circle(s.character) or 0) + 1
    st = [x for x in s.character.statuses if x.sid == "eldri_beast" and x.active]
    got = {e.target: int(e.value) for e in st[0].effects}
    names = [c.name for c in s.character.creatures]
    return len(st) == 1 and got == {"speed": 5, "ac": circle, "attack": circle, "damage": circle} and len(set(names)) == 2


@S.case("turn", "koldun.txt 335: the round gives 1 token, 2 with a pressure below 0; more than the level (3) and below 0 = the beast comes by itself",
        ((1, 0), (2, 0), (0, 1), (4, 0)))
def _():
    out = []
    for have, pressure in ((0, 0), (0, -2), (2, -2), (3, 0)):
        s = eldrimancer(have, pressure)
        assert s.dispatch("tick").ok
        out.append((tokens_of(s), len(s.character.creatures)))
    return tuple(out)


if __name__ == "__main__":
    sys.exit(S.run())

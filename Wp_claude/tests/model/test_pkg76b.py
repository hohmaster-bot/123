"""Package 76 (owner, Q515: "the rounds do not add up, they are renewed by the level of the caster / the length of the effect"):
the same spell cast again while its status runs (RULES/buffs.md "How a status starts"). Numbers by hand: Haste = 1 round per
level, more than 20 rounds = until ended.
Run: python Wp_claude/tests/model/test_pkg76b.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.core.damage import Pool  # noqa: E402

S = Suite("test_pkg76b")
HASTE = next(e for e in cs.load_shipped("spells").entries if e["name"] == "Haste")


def do(ch, command, **params):
    return dispatch(ch, command, **params).state


def caster(level):
    ch = do(replace(ck.hero(), level=level, caster="mana", mana=Pool(current=90, max=90), balance_current=20), "catalog_add", kind="spells", entry=HASTE)
    return ch, ch.spells[-1].spid


def left(ch):
    """The rounds left of every status that is on."""
    return [s.remaining for s in ch.statuses if s.active]


def cast(ch, spid):
    return do(ch, "cast_spell", spid=spid, on_self=[0])


def after(ch, rounds):
    for _ in range(rounds):
        ch = do(ch, "tick")
    return ch


@S.case("renewed", "level 6: 6 rounds; 4 rounds later 2 are left; cast again: 6, not 8, and one status", ([6], [2], [6]))
def _():
    ch, spid = caster(6)
    one = cast(ch, spid)
    later = after(one, 4)
    return left(one), left(later), left(cast(later, spid))


@S.case("new-level", "cast at level 6, then again at level 9: 9 rounds; again at level 5: 5 rounds, the length of the last cast",
        ([6], [9], [5]))
def _():
    ch, spid = caster(6)
    one = cast(ch, spid)
    two = cast(replace(one, level=9), spid)
    return left(one), left(two), left(cast(replace(two, level=5), spid))


@S.case("effect-only", "\"Effect only\" of the same spell renews the rounds the same way", [6])
def _():
    ch, spid = caster(6)
    return left(do(after(cast(ch, spid), 4), "spell_status", spid=spid, index=0))


sys.exit(S.run())

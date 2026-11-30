"""Package 39 P1 (owner decision 7): the Mordon type 3 Banner of Blood has the comfort per fight drawback exactly like
Wall of Bones (1 more off, at most 3); its buy-out gives the normal rule back. Numbers by hand from RULES/resources.md
"Comfort per fight" (|morale| capped at 5, minus 1, at most 4) and RULES/races.md "Package 39".
Hero: every stat 10, training 2000.
Run: python Wp_claude/tests/model/test_pkg39a.py"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.catalog import race_catalog as rcat  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.model import fight_comfort as fc  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.rules_data import rules as rd  # noqa: E402

S = Suite("test_pkg39a")
RACES = rcat.shipped()    # package 39: abilities resolved from race_abilities


def run(ch, *steps):
    for n, p in steps:
        ch = dispatch(ch, n, **p).state
    return ch


def banner():
    c = run(Character(training=2000), ("take_race", {"race": RACES["mordon"]}))
    return run(c, ("buy_race_ability", {"aid": "banner_of_blood"}))


def gains(ch):
    with rd.using(ch):
        return tuple(fc.gain(ch, m) for m in (2, 5))


# Banner: minus 1 + 1 = 2, at most 4 - 1 = 3: |morale| 2 -> max(0, 2 - 2) = 0; 5 -> min(3, 5 - 2) = 3
S.case("banner", "decision 7: Banner of Blood: |morale| 2 -> 0, 5 -> 3", (0, 3))(lambda: gains(banner()))
# bought out: minus 1, at most 4: 2 -> 1, 5 -> 4
S.case("banner-buyout", "decision 7: the buy-out (400 training) gives the normal rule: 2 -> 1, 5 -> 4; training "
       "2000 -> 1600", ((2, 1), (5, 4), 1600))(
    lambda: (lambda b: ((2, gains(b)[0]), (5, gains(b)[1]), b.training))(
        run(banner(), ("buy_race_ability", {"aid": "banner_of_blood_buyout"}))))
# "at most 3" binds only above the cap: cap 10 (a rule override), |morale| 8 -> 8 - 2 = 6 -> at most 3 -> 3
S.case("banner-max", "decision 7: Banner of Blood at most 3: with the cap raised to 10, |morale| 8 -> 3 (not 4)", 3)(
    lambda: _with(run(banner(), ("edit_rules", {"constants": {"comfort.fight_cap": 10}}))))


def _with(ch):
    with rd.using(ch):
        return fc.gain(ch, 8)


# without the history: the general rule 2 -> 1, 5 -> 4
S.case("no-banner", "a Mordon without Banner of Blood keeps the general rule: 2 -> 1, 5 -> 4", (1, 4))(
    lambda: gains(run(Character(training=2000), ("take_race", {"race": RACES["mordon"]}))))

if __name__ == "__main__":
    sys.exit(S.run())

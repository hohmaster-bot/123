"""Package 23 B, 75 C: the read cache: cached results equal uncached ones for random commands of the heavy character, and
no cache survives a command or another rule scope. Every step is compared in its own process (core/_pool.py): without the
cache one step takes many seconds. Run: python Wp_claude/tests/app/test_cache_equal.py"""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _pool import spread  # noqa: E402
from _runner import Suite  # noqa: E402

sys.path.insert(0, os.path.join(HERE, "..", "perf"))
import heavy  # noqa: E402

from wp.app import views as vw  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.model import cache  # noqa: E402
from wp.rules_data import rules as rd  # noqa: E402

S = Suite("test_cache_equal")
STEPS = (("take_damage", {"amount": 3}), ("tick", {}), ("start_combat", {}), ("restore", {"resource": "hp", "amount": 2}),
         ("activate_status", {"sid": "s5"}), ("set_rule_setting", {"key": "training.ability_step", "value": 100}),
         ("end_combat", {}), ("spend_bp", {"n": 1}), ("use_attack", {"rid": "r0"}), ("delete_status", {"sid": "s7"}))
ROUNDS = 12


def _views(ch):
    with rd.using(ch):
        return {name: repr(fn(ch)) for name, fn in vw.VIEWS.items()}


def _at(step):
    """(the command, the heavy character) after the first `step` + 1 random commands; None = the last one was refused."""
    rng, ch, name = random.Random(23), heavy.heavy(), ""
    for i in range(step + 1):
        name, params = STEPS[rng.randrange(len(STEPS))]
        try:
            ch, done = dispatch(ch, name, **params).state, True
        except Exception:                  # noqa: BLE001 - a refused random command is not compared
            done = False
    return (name, ch) if done else None


def compare(step):
    """(compared or not, the views that differ) of one step."""
    got = _at(step)
    if got is None:
        return False, []
    cached = _views(got[1])
    with cache.disabled():
        plain = _views(got[1])
    return True, ["%d %s %s" % (step, got[0], v) for v in cached if cached[v] != plain[v]]


def _property():
    out = spread(compare, range(ROUNDS))
    return sum(1 for done, _b in out if done) > ROUNDS // 2, [x for _d, bad in out for x in bad]


S.case("c-equal", "pkg 23: cached views equal uncached views after random commands", (True, []))(_property)


def _override_not_mixed():
    ch = heavy.heavy()
    c2 = dispatch(ch, "set_rule_setting", key="ac.base", value=12).state
    with rd.using(c2):
        a = vw.VIEWS["defense"](c2)["modes"]["front"]
    b = vw.VIEWS["defense"](c2)["modes"]["front"]     # outside its scope: the table defaults
    return a - b


S.case("c-scope", "pkg 23: a value computed under other rule constants is never reused (AC base 12 vs 10)", 2)(_override_not_mixed)


def _mod_scope():
    from wp.model import derived_view as dv
    from wp.model.character import ABILITIES, Ability, Character
    ch = Character(abilities={a: Ability(base=14 if a == "dex" else 10) for a in ABILITIES})
    c2 = dispatch(ch, "set_rule_setting", key="ability.mod_base", value=12).state
    with rd.using(c2):
        a = dv.ability_mod(c2, "dex")                 # (14 - 12) // 2 = 1
    return a, dv.ability_mod(c2, "dex")               # outside the scope: (14 - 10) // 2 = 2


S.case("c-scope-cached", "pkg 23: a cached function (ability_mod) keyed by the rule scope: Dex 14 with base 12 -> 1, "
       "with the default 10 -> 2", (1, 2))(_mod_scope)


if __name__ == "__main__":
    sys.exit(S.run())

"""Package 27 D (review 5 F2, F16): the declared topics of every command cover every panel view that really changed;
every change of the character is visible in some panel view other than the log.
Same method as tests/review5/topics_probe.py (kept): random parameters (tests/review5/common.py) on a rich character,
25 tries per command, seeds 5 and 6 (package 70: a random row of its own for every command, so the commands run in
parallel and a new command does not move the others); on each success all views are compared before / after.
Run: python Wp_claude/tests/app/test_topics.py"""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "review5"))
from _pool import spread  # noqa: E402
from _runner import Suite  # noqa: E402

from common import REGISTRY, all_views, drop, rand_params, temp_session, sess  # noqa: E402

S = Suite("test_topics")
TRIES = 25
_RUNS = {}


def _command(part):
    """(panels missing in the topics, True = a change only the log shows) of one command and one seed."""
    seed, cmd = part
    r = random.Random("%d %s" % (seed, cmd))
    topics = sess.topics_of(cmd)
    s = temp_session()
    missing, blind = set(), []
    for _ in range(TRIES):
        before_views, before_ch = all_views(s), s.character
        res = s.dispatch(cmd, **rand_params(r, cmd, s.character))
        if not res.ok:
            continue
        after = all_views(s)
        changed = {k for k in after if after[k] != before_views[k]}
        if before_ch != s.character:
            blind.append(changed <= {"log"})
        if "all" not in topics:
            missing |= changed - set(topics) - set(sess.ANY_TOPIC_VIEWS)      # package 34: sources
        s.dispatch("tick")
    drop(s)
    return sorted(missing), bool(blind) and all(blind)


def probe(seed):
    if seed not in _RUNS:
        cmds = [c for c in sorted(REGISTRY) if not c.startswith("p27_test_")]
        got = dict(zip(cmds, spread(_command, [(seed, c) for c in cmds])))
        _RUNS[seed] = ({c: m for c, (m, _) in got.items() if m}, sorted(c for c, (_, b) in got.items() if b))
    return _RUNS[seed]


for _seed in (5, 6):
    S.case("t-cover-%d" % _seed, "F2: every changed panel is in the command's topics (seed %d)" % _seed, {})(
        lambda sd=_seed: probe(sd)[0])
    S.case("t-visible-%d" % _seed, "F16: no command changes the character with only the log showing it (seed %d)" % _seed,
           [])(lambda sd=_seed: probe(sd)[1])

def _damage():
    """A deterministic case (package 30): take_damage 12 on the rich character (pain changes the rolls)."""
    s = temp_session()
    before = all_views(s)
    s.dispatch("take_damage", amount=12)
    after = all_views(s)
    changed = {k for k in after if after[k] != before[k]}
    drop(s)
    return sorted(changed - set(sess.topics_of("take_damage")))


S.case("t-damage", "F2: take_damage 12: every changed panel is in its topics", [])(_damage)


def _heal_rating():
    """Package 68: the random parameters seldom name a real injury, so this command has its own case."""
    s = temp_session()
    s.dispatch("edit_sheet", attention=3, trauma=10)
    s.dispatch("add_injury")
    before, jid = all_views(s), s.character.injuries[-1].jid
    ok = s.dispatch("raise_heal_rating", injury_id=jid).ok
    after = all_views(s)
    changed = {k for k in after if after[k] != before[k]}
    drop(s)
    return ok, "resources" in changed, sorted(changed - set(sess.topics_of("raise_heal_rating")))


S.case("t-heal-rating", "F2: raise_heal_rating pays 1 attention (the group Uchyot shows it): every changed panel is in "
       "its topics", (True, True, []))(_heal_rating)

if __name__ == "__main__":
    sys.exit(S.run())

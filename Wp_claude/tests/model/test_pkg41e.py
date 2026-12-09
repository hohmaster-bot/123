"""Package 41 P5 (owner decision 1): the training purchase buttons (wp/app/purchases.py over the existing purchase
commands; normal play). The price shown is what a dry run of the command spends; prices by hand from RULES/training.md:
stat +1 = 150 * max(1, new modifier) (10 -> 11: 150); a reaction = 200 * the new number (1 -> 2: 400); a shield
grade 100; a language 30 * projects (1: 30); a seed 200. Hero: every stat 10, training 2000.
Run: python Wp_claude/tests/model/test_pkg41e.py"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import purchases as pu  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model.character import Character  # noqa: E402

S = Suite("test_pkg41e")
TMP = tempfile.mkdtemp(prefix="wp_p41e_")


def session(tag, training=2000):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    s.new("Hero", Character(training=training))
    return s


def _prices():
    s = session("prices")
    return tuple(pu.offer(s, pid, v)[0] for pid, v in (("buy_ability", "str"), ("buy_reaction", ""),
                                                        ("buy_shield_grade", ""), ("buy_language", "Elvish"),
                                                        ("buy_seed", "Hope")))


S.case("prices", "decision 1: the shown prices = the hand prices of training.md: stat 150, reaction 400, shield "
       "grade 100, language 30, seed 200", (150, 400, 100, 30, 200))(_prices)


def _buy():
    s = session("buy")
    pu.buy(s, "buy_ability", "str")
    after_stat = s.character.training, s.character.abilities["str"].base
    pu.buy(s, "buy_reaction")
    after_reaction = s.character.training, s.character.reactions
    s.undo()
    return after_stat, after_reaction, (s.character.training, s.character.reactions)


# 2000 - 150 = 1850, Str 11; - 400 = 1450, reactions 2; undo -> 1850, 1
S.case("buy-undo", "decision 1: Buy stat +1: 2000 -> 1850, Str 11; Buy a reaction: 1450, reactions 2; undo -> 1850, 1",
       ((1850, 11), (1450, 2), (1850, 1)))(_buy)


def _poor():
    s = session("poor", training=100)
    price, refusal = pu.offer(s, "buy_ability", "str")
    r = pu.buy(s, "buy_ability", "str")
    return price, refusal.reason, r.ok, s.character.training, s.character.abilities["str"].base


S.case("poor", "decision 1: 100 < 150 -> refused (the reason on hover), nothing bought", (None, "not_enough_training", False,
                                                                                         100, 10))(_poor)


def _choose():
    s = session("choose")
    return pu.offer(s, "buy_skill_rank", "")[1].reason, pu.choices(s, "buy_ability")[0], pu.choices(s, "buy_seed")


S.case("choose", "a purchase with a choice is greyed until one is chosen; stats are the six; a seed name is typed",
       ("choose_first", ("str", "str"), None))(_choose)


def _every():
    s = session("every")
    return [x["id"] for x in pu.items() if not hasattr(__import__("wp.commands", fromlist=["REGISTRY"]).REGISTRY.get(
        x["id"]), "__call__")]


S.case("commands-exist", "every purchase of the data is an existing command", [])(_every)

if __name__ == "__main__":
    sys.exit(S.run())

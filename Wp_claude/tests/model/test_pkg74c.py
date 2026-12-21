"""Package 74 C: DR bypassed by a physical damage type (RULES/resources.md "Damage", Q504). Expected numbers by hand.
Run: python Wp_claude/tests/model/test_pkg74c.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import hit_data as hd  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model import defense_view as dfv  # noqa: E402
from wp.model import effect_form as ef  # noqa: E402
from wp.model import hit_parts as hp  # noqa: E402
from wp.model.character import Character, Feat  # noqa: E402

S = Suite("test_pkg74c")
RU = "\u0434\u0440\u043e\u0431\u044f\u0449\u0435\u0435"          # drobyashchee
WORDS = {"drob": RU, "drob2": "\u0414\u0440\u043e\u0431\u044f\u0449\u0438\u0439", "rub": "\u0440\u0443\u0431\u044f\u0449\u0435\u0435",
         "kol": "\u043a\u043e\u043b\u044e\u0449\u0435\u0435", "silver": "\u0441\u0435\u0440\u0435\u0431\u0440\u043e"}


def hero(*effects):
    return Character(feats=(Feat("guard", "guard", effects=tuple(effects)),), hp_current=50, balance_current=50)


def loss(ch, *rows, **kw):
    return ch.hp_current - dispatch(ch, "take_hit", rows=rows, **kw).state.hp_current


ONE = hero(Effect("dr", 5, note=RU))
S.case("owner", "Q504: DR 5/bludgeoning: 12 bludgeoning -> 12, 12 slashing -> 7, 12 piercing -> 7", (12, 7, 7))(
    lambda: tuple(loss(ONE, (12, t)) for t in ("bludgeoning", "slashing", "piercing")))
TWO = hero(Effect("dr", 1, stacks=True, note="-"), Effect("dr", 10, note="piercing"))
S.case("two", "resources.md: 1/- stacking + 10/piercing: 15 slashing -> 15 - 11 = 4, 15 piercing -> 15 - 1 = 14", (4, 14))(
    lambda: (loss(TWO, (15, "slashing")), loss(TWO, (15, "piercing"))))
S.case("total", "the number of the sheet stays 11", 11)(lambda: dfv.dr(TWO))
S.case("next-best", "DR 10/piercing and DR 4/magic, no stacking: 15 piercing - 4 = 11, 15 slashing - 10 = 5", (11, 5))(
    lambda: (lambda c: (loss(c, (15, "piercing")), loss(c, (15, "slashing"))))(
        hero(Effect("dr", 10, note="piercing"), Effect("dr", 4, note="magic"))))
S.case("one-of-two", "a part with two types (a dagger): one named type goes through; the other pair does not", (12, 7))(
    lambda: (loss(ONE, (12, "slashing", "bludgeoning")), loss(ONE, (12, "slashing", "piercing"))))
S.case("no-type", "a part without a type gets no DR: 12 -> 12; fire -> 12", (12, 12))(
    lambda: (loss(ONE, (12,)), loss(ONE, (12, "fire"))))
S.case("narrative", "silver, magic, cold iron stay narrative: 12 bludgeoning - 5 = 7", (7, 7, 7))(
    lambda: tuple(loss(hero(Effect("dr", 5, note=n)), (12, "bludgeoning")) for n in (WORDS["silver"], "magic", "cold iron")))
S.case("words", "the type in its Russian forms and in English",
       (("bludgeoning",), ("bludgeoning",), ("slashing",), ("piercing",), ("slashing",), (), ()))(
    lambda: tuple(dfv.bypass_types(t) for t in (RU, WORDS["drob2"], WORDS["rub"], WORDS["kol"], "Slashing", "-", "magic")))
S.case("resist-stays", "the flat resistance to the type still works: resist bludgeoning 2, DR bypassed: 12 -> 10", 10)(
    lambda: loss(hero(Effect("dr", 5, note=RU), Effect("resist:bludgeoning", 2)), (12, "bludgeoning")))


def fates(ch, *rows, **kw):
    return tuple(tuple((v, f) for v, _n, f, _t in r.dr) for r in hp.reduced(ch, hp.parse(rows), **kw))


S.case("fates", "what became of every DR and why",
       (((1, "works"), (10, "bypassed")), ((1, "works"), (10, "works")), ((1, "no_type"), (10, "no_type")),
        ((1, "other_type"), (10, "other_type"))))(
    lambda: fates(TWO, (15, "piercing"), (15, "slashing"), (15,), (15, "fire")))
S.case("fates-more", "a smaller one, one switched off, a bigger resistance",
       ((((5, "works"), (3, "smaller")),), (((5, "off"), (3, "off")),), (((5, "resisted"), (3, "smaller")),)))(
    lambda: (fates(hero(Effect("dr", 5), Effect("dr", 3)), (9, "slashing")),
             fates(hero(Effect("dr", 5), Effect("dr", 3)), (9, "slashing"), skip=("dr",)),
             fates(hero(Effect("dr", 5), Effect("dr", 3), Effect("resist:slashing", 8)), (9, "slashing"))))
S.case("gear", "the gear offers the DR that can work: slashing 11, piercing 1; DR 5/bludgeoning alone: nothing",
       ((("dr", 11),), (("dr", 1),), ()))(
    lambda: (hp.relevant(TWO, hp.parse(((1, "slashing"),))), hp.relevant(TWO, hp.parse(((1, "piercing"),))),
             hp.relevant(ONE, hp.parse(((1, "bludgeoning"),)))))


def tr(key, **kw):
    return i18n.t(key, "en", **kw)


S.case("text", "the dry run names the DR that worked and the ignored one with its reason",
       ("14: DR 1/-\nDR 10/piercing: does not work, piercing damage goes through it",
        "4: DR 1/- + DR 10/piercing"))(
    lambda: tuple(hd._row_text(tr, r).replace("Left ", "").replace(" left", "") for r in hp.reduced(TWO, hp.parse(((15, "piercing"), (15, "slashing"))))))
S.case("form", "the editor: \"5/bludgeoning\" = the number and its bypass, the tick adds up; back the same text",
       (5, "bludgeoning", True, "5/bludgeoning", 3, "", "3"))(
    lambda: (lambda a, b: (a.value, a.note, a.stacks, ef.form_of(a)["value"], b.value, b.note, ef.form_of(b)["value"]))(
        ef.build({"target": "dr", "value": "5/bludgeoning", "stacks": True}),
        ef.build({"target": "dr", "value": "3"}, Effect("dr", 5, note="magic"))))
S.case("form-other", "a division in another target stays a formula", ("level/2", ""))(
    lambda: (lambda e: (e.value, e.note))(ef.build({"target": "stat:str", "value": "level/2"})))

if __name__ == "__main__":
    sys.exit(S.run())

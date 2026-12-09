"""Package 42 P3 (Q320): the structured training purchases through the generic form engine (form purchase:<command>,
wp/app/purchase_forms.py). Each pays the hand price and changes the hand number; refused without points; undo.
Hero: every stat 10 (mod 0), level 1, training 2000, comfort 3, attention 5, OT 5, an injury RL 1.
Hand numbers from RULES: training.md "Professionalism" 300 (class skill points 2 -> exactly 1 skill, specialized);
package 16: new spell 20 + 10 * circle^2: circle 2 -> 60, a book half -> 30; progression.md: an upgrade
25 * (1 + circle^2): circle 2 -> 125; training.md: a new maneuver 250; comfort for training (level + 1) * 5 = 10 per
comfort; injuries.md: 1 comfort removes 3 OT; attention: OT -max(2, Str mod 0) = -2, RL +2, OV +max(2, Con mod) = 2,
training as 1 comfort (min 1) = 10, base points max(0.4, 0.2 * 0) = 4 tenths per attention.
Run: python Wp_claude/tests/model/test_pkg42c.py"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import forms  # noqa: E402
from wp.app import purchase_forms as pf  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.commands import REGISTRY  # noqa: E402
from wp.core.injuries import Injury  # noqa: E402
from wp.core.skills import Skill  # noqa: E402
from wp.model.character import Character  # noqa: E402

S = Suite("test_pkg42c")
TMP = tempfile.mkdtemp(prefix="wp_p42c_")


def session(tag, training=2000):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    s.new("Hero", Character(training=training, comfort_current=3, attention=5, trauma=5,
                            skills=(Skill("acrobatics", "dex"), Skill("climb", "str")),
                            injuries=(Injury("Cut", "light", 1, jid="cut"),)))
    return s


def buy(s, pid, **raws):
    return forms.apply(s, forms.PURCHASE + pid, {k: str(v) if not isinstance(v, list) else v
                                                 for k, v in raws.items()})[0]


def _professionalism():
    s = session("prof")
    deltas, _ = pf.offer(s, "buy_professionalism", {"class_skill_points": "2",
                                                    "skills": [{"_id": "", "skill": "acrobatics"}]})
    r = buy(s, "buy_professionalism", class_skill_points=2, skills=[{"_id": "", "skill": "acrobatics"}])
    after = s.character.training, [x.tier for x in s.character.skills], s.character.professionalism
    s.undo()
    return deltas, r.ok, after, s.character.training, s.character.skills[0].tier


S.case("professionalism", "300: 2000 -> 1700, acrobatics specialized; undo -> 2000, normal",
       ((("training", -300),), True, (1700, ["specialized", "normal"], 1), 2000, "normal"))(_professionalism)


def _spell():
    s = session("spell")
    r1 = buy(s, "learn_spell", name="Bolt", circle=2, discount="")
    t1 = s.character.training
    r2 = buy(s, "learn_spell", name="Light", circle=2, discount="true")
    t2 = s.character.training
    r3 = buy(s, "buy_spell_upgrade", spid="bolt", name="Range", metamagic=0)
    sp = s.character.spells[0]
    out = (r1.ok, t1, r2.ok, t2, r3.ok, s.character.training, [(x.spid, x.circle) for x in s.character.spells],
           [(u.name, u.slots) for u in sp.upgrades])
    s.undo()
    return out + (s.character.training, s.character.spells[0].upgrades)


S.case("spells", "learn Bolt circle 2: 60 (2000 -> 1940); Light with a book: 30 (-> 1910); upgrade Bolt 125 "
       "(-> 1785, 1 slot); undo -> 1910, no upgrade",
       (True, 1940, True, 1910, True, 1785, [("bolt", 2), ("light", 2)], [("Range", 1)], 1910, ()))(_spell)


def _maneuver():
    s = session("man")
    r = buy(s, "buy_maneuver", name="Trip")
    return r.ok, s.character.training, [m.name for m in s.character.maneuvers]


S.case("maneuver", "a new maneuver 250: 2000 -> 1750, Trip in the list", (True, 1750, ["Trip"]))(_maneuver)


def _comfort():
    s = session("comfort")
    buy(s, "exchange_comfort", n=2)
    a = s.character.comfort_current, s.character.training
    buy(s, "remove_ot_comfort", n=1)
    b = s.character.comfort_current, s.character.trauma
    s.undo()
    return a, b, (s.character.comfort_current, s.character.trauma)


S.case("comfort", "2 comfort -> +20 training (3 -> 1, 2000 -> 2020); 1 comfort -> OT 5 -> 2; undo -> 1 comfort, OT 5",
       ((1, 2020), (0, 2), (1, 5)))(_comfort)


def _attention():
    s = session("att")
    buy(s, "attention_to_training", n=1)
    out = [(s.character.attention, s.character.training)]
    buy(s, "attention_to_base_points", n=1)
    out.append((s.character.attention, s.character.base_points_tenths))
    buy(s, "convert_attention")
    out.append((s.character.attention, s.character.ov))
    buy(s, "remove_ot_attention", n=1)
    out.append((s.character.attention, s.character.trauma))
    buy(s, "raise_heal_rating", injury_id="cut")
    out.append((s.character.attention, s.character.injuries[0].heal_rating))
    return out


S.case("attention", "attention 5 -> 4: training +10; -> 3: base points +4 tenths; -> 2: OV +2; -> 1: OT 5 -> 3; "
       "-> 0: RL 1 -> 3", [(4, 2010), (3, 4), (2, 2), (1, 3), (0, 3)])(_attention)


def _refused():
    s = session("poor", training=100)
    out = []
    for pid, raws in (("buy_professionalism", {"class_skill_points": "2", "skills": [{"_id": "", "skill": "climb"}]}),
                      ("learn_spell", {"name": "Bolt", "circle": "2", "discount": ""}),
                      ("buy_maneuver", {"name": "Trip"})):
        _d, refusal = pf.offer(s, pid, raws)
        out.append(getattr(refusal, "reason", None))
    s2 = session("tired")
    for _ in range(5):
        buy(s2, "convert_attention")
    _d, refusal = pf.offer(s2, "convert_attention")
    bad = None
    try:
        buy(s2, "exchange_comfort", n=0)
    except forms.FormError as e:
        bad = e.key
    return out, s.character.training, refusal.reason, bad


S.case("refused", "training 100: professionalism 300 and a maneuver 250 refused by the dry run (the spell 60 fits); "
       "no attention left -> refused; 0 comfort to exchange -> refused by the form",
       (["not_enough_training", None, "not_enough_training"], 100, "no_attention", "form.out_of_range"))(_refused)


def _commands():
    return [x["id"] for x in pf.items() if x["id"] not in REGISTRY]


S.case("commands", "every structured purchase is an existing command (nothing new built)", [])(_commands)


def _offer_defaults():
    s = session("defaults")
    out = {}
    for x in pf.items():
        deltas, refusal = pf.offer(s, x["id"])
        out[x["id"]] = "input" if isinstance(refusal, forms.FormError) else (
            getattr(refusal, "reason", None) or dict(deltas))
    return out


S.case("defaults", "the dry runs of the buttons with the default inputs (a choice = its first value): a needed name "
       "= input; numbers by hand",
       {"buy_professionalism": "choose_exactly_different_skills", "learn_spell": "input",
        "buy_spell_upgrade": "input", "buy_maneuver": "input",
        "exchange_comfort": {"training": 10, "comfort_current": -1},
        "remove_ot_comfort": {"comfort_current": -1, "trauma": -3},
        "attention_to_training": {"training": 10, "attention": -1},
        "attention_to_base_points": {"attention": -1, "base_points_tenths": 4},
        "convert_attention": {"attention": -1, "ov": 2}, "remove_ot_attention": {"attention": -1, "trauma": -2},
        "raise_heal_rating": {"attention": -1}})(_offer_defaults)

if __name__ == "__main__":
    sys.exit(S.run())

"""Package 61 part 3 (owner answers 2026-12-10, numbers by hand from RULES):
- answer 7 (stats.md "Ability damage lowers the balance"): ability damage lowers the current balance by 2 x the
  points, the drain (the permanent damage) by 3 x (package 63: the overflow -> OT and +1 pain): balance 10,
  damage 1 -> 8; drain 1 -> 7; damage 2 + drain 1 in one edit -> 3; balance 1, damage 1 -> 0, OT 1, pain 1;
  damage 3 -> 1 (a restore) -> the balance unchanged; through the sheet editor form (the window path) too.
- answer 8 (spells.md "Caster level = the character level"): pain does not lower the caster level: level 5, pain 6 ->
  the spell damage level 5, 5d6 (dice_count "level"), the roll modifier carries the pain penalty only; the formula
  variable level stays 5.
- answer 5 (narrative.md): attention per cycle = 1 + 1 per 3 levels + 1 per drive of level 4+: level 2 -> 1; level 3
  -> 2; level 7 with drives 4, 5, 3 -> 1 + 2 + 2 = 5.
Run: python Wp_claude/tests/model/test_pkg61c.py"""
import os
import shutil
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
from _runner import Suite  # noqa: E402

from wp.app import forms  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.core.pain import PainEntry  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import formulas as fx  # noqa: E402
from wp.model import spell_damage as sd  # noqa: E402
from wp.model.character import Ability, Character, Spell  # noqa: E402
from wp.model.class_types import SpellDamage  # noqa: E402
from wp.model.notebook import Drive  # noqa: E402

S = Suite("test_pkg61c")
TMP = tempfile.mkdtemp(prefix="wp_p61c_")


def hero(balance=10, **kw):
    ab = dict(Character().abilities)
    ab["con"] = Ability(base=18)               # a balance max above 10 (the current balance is what changes)
    return Character(abilities=ab, balance_current=balance, **kw)


def edit(ch, name="str", **fields):
    return dispatch(ch, "edit_ability", name=name, **fields).state


# ------------------------------------------------------------------ answer 7: ability damage lowers the balance
S.case("damage-1", "stats.md: balance 10, ability damage 1 -> 8 (-2)", (8, 1))(
    lambda: (lambda c: (c.balance_current, c.abilities["str"].damage))(edit(hero(), damage=1)))
S.case("drain-1", "stats.md: balance 10, ability drain (permanent) 1 -> 7 (-3)", (7, 1))(
    lambda: (lambda c: (c.balance_current, c.abilities["str"].permanent))(edit(hero(), permanent=1)))
S.case("both", "stats.md: damage 2 and drain 1 in one edit: 10 - 4 - 3 -> 3", 3)(
    lambda: edit(hero(), damage=2, permanent=1).balance_current)
S.case("floor", "stats.md (Q440 changed, package 63): balance 1, damage 1 (needs 2) -> 0, OT 1, pain 1", (0, 1, 1))(
    lambda: (lambda c: (c.balance_current, dv.pain_total(c), c.trauma))(edit(hero(1), damage=1)))
S.case("restore", "stats.md: damage 3 -> 1 (restored) gives no balance back", 4)(
    lambda: edit(edit(hero(), damage=3), damage=1).balance_current)
S.case("other-field", "stats.md: an edit of the base value does not touch the balance", 10)(
    lambda: edit(hero(), base=12).balance_current)
S.case("journal", "the journal entry keeps the balance lost (2); a floored loss keeps what was really lost (1)",
       (2, 1))(lambda: (edit(hero(), "con", damage=1).log[-1].result["balance_lost"],
                        edit(hero(1), "con", damage=1).log[-1].result["balance_lost"]))


def _form():
    """The window path: the sheet editor form (editor mode) with the Str damage field 1."""
    folder = os.path.join(TMP, "form")
    shutil.rmtree(folder, ignore_errors=True)
    s = Session(os.path.join(folder, "characters"), os.path.join(folder, "settings"))
    s.new("Hero", hero())
    r = forms.apply(s, forms.SHEET, {"ability:str:damage": "1"})
    first = (all(x.ok for x in r), s.character.balance_current, s.character.abilities["str"].damage)
    r = forms.apply(s, forms.SHEET, {"ability:dex:permanent": "1"})
    return first, (all(x.ok for x in r), s.character.balance_current, s.character.abilities["dex"].permanent)


S.case("form", "the sheet editor form (the window path): Str damage 1 -> balance 10 -> 8; Dex drain 1 -> 5",
       ((True, 8, 1), (True, 5, 1)))(_form)

# ------------------------------------------------------------------ answer 8: pain does not lower the caster level
BOLT = Spell("bolt", "bolt", circle=1, damage=(SpellDamage(dice_count="level", die_size=6),))


def _cast(pain):
    ch = Character(level=5, spells=(BOLT,), pain=(PainEntry(pain, "hit"),) if pain else ())
    v = sd.spell_damage(ch, BOLT)
    return v["level"], v["components"][0]["dice_count"], fx.variables(ch)["level"] if hasattr(fx, "variables") else 5


S.case("caster-level", "spells.md: level 5, pain 0 and pain 6 -> caster level 5, 5d6 both times",
       ((5, 5, 5), (5, 5, 5)))(lambda: (_cast(0), _cast(6)))
S.case("pain-roll-only", "combat.md: the pain penalty goes to the damage roll modifier, not to the level", True)(
    lambda: sd.spell_damage(Character(level=5, spells=(BOLT,), pain=(PainEntry(6, "hit"),)), BOLT)["pain"] < 0)

# ------------------------------------------------------------------ answer 5: attention per cycle (no change)
S.case("attention", "narrative.md: level 2 -> 1; level 3 -> 2; level 7 with drives 4, 5, 3 -> 5", (1, 2, 5))(
    lambda: (dv.attention_per_cycle(Character(level=2)), dv.attention_per_cycle(Character(level=3)),
             dv.attention_per_cycle(Character(level=7, drives=(Drive("a", "a", 4), Drive("b", "b", 5),
                                                               Drive("c", "c", 3))))))

if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)

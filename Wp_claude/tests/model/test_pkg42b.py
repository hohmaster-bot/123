"""Package 42 P2: the skill record form (tier, ranks by hand, the armor penalty flag; editor mode) and the character
name apart from the file name (owner decision 3: set_character_name, journal, undo; the file keeps its name; an old
file without a stored name shows its file name). Numbers by hand (RULES/skills.md: bonus = ranks + key stat mod +
3 if advanced + the armor penalty if it applies; stats.md: mod = (score - 10) // 2): Dex 14 -> +2; ranks 2 -> 4;
4 + 2 = 6; advanced -> 9; worn armor penalty -2 with the flag -> 7.
Run: python Wp_claude/tests/model/test_pkg42b.py"""
import io
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import forms  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.core.skills import Skill  # noqa: E402
from wp.model.character import Ability, Character, Item  # noqa: E402

S = Suite("test_pkg42b")
TMP = tempfile.mkdtemp(prefix="wp_p42b_")


def session(tag, **kw):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    s.new("Hero", Character(**kw))
    return s


def hero(tag):
    abil = dict(Character().abilities)
    abil["dex"] = Ability(base=14)
    return session(tag, abilities=abil, skills=(Skill("acrobatics", "dex", ranks=2),),
                   items=(Item(iid="mail", name="Mail", armor=4, skill_penalty=-2, equipped=True),))


def bonus(s):
    return dict((n, b) for n, _t, _r, b in s.view("skills"))["acrobatics"]


def _ranks():
    s = hero("ranks")
    before = bonus(s)
    r = forms.apply(s, "skills", {"ranks": "4"}, "acrobatics")
    after = bonus(s)
    s.undo()
    return before, r[0].ok, after, bonus(s), s.character.skills[0].ranks


S.case("ranks", "the skill form: ranks 2 -> 4 by hand: bonus 2 + 2 = 4 -> 4 + 2 = 6; undo -> 4, ranks 2",
       (4, True, 6, 4, 2))(_ranks)


def _tier_flag():
    s = hero("tier")
    forms.apply(s, "skills", {"ranks": "4", "tier": "advanced"}, "acrobatics")
    adv = bonus(s)
    forms.apply(s, "skills", {"armor_penalty_applies": True}, "acrobatics")
    flagged = bonus(s)
    bad = None
    try:
        forms.apply(s, "skills", {"tier": "legendary"}, "acrobatics")
    except forms.FormError as e:
        bad = e.key
    return adv, flagged, bad, len(s.character.log)


S.case("tier-flag", "advanced: 4 + 2 + 3 = 9; the armor penalty flag with the worn -2 -> 7; an unknown tier refused; "
       "two journal lines", (9, 7, "form.not_allowed", 2))(_tier_flag)


def _name():
    s = session("name")
    shown = forms.character_name(s)
    r = forms.apply(s, "sheet", {"name": "Hilda"})
    after = (s.character.name, s.name, s.view("sheet")["name"], s.character.log[-1].command)
    s.undo()
    undone = (s.character.name, forms.character_name(s))
    empty = s.dispatch("set_character_name", name="  ")
    return shown, r[0].ok, after, undone, (empty.ok, empty.reason), sorted(s.list_characters())


S.case("name", "decision 3: the sheet form renames the character: name Hilda, the file stays Hero, a journal line; "
       "undo -> the file name shown again; an empty name refused",
       ("Hero", True, ("Hilda", "Hero", "Hilda", "set_character_name"), ("", "Hero"),
        (False, "character_name_needed"), ["Hero"]))(_name)


def _saved():
    s = session("saved")
    s.dispatch("set_character_name", name="Hilda")
    s.save()
    s.close()
    s.open("Hero")
    return s.character.name, s.name


S.case("saved", "the name is stored: save, close, open -> Hilda; the file Hero", ("Hilda", "Hero"))(_saved)


def _old_file():
    s = session("old")
    s.save()
    path = os.path.join(s.characters_dir, "Hero.json")
    with io.open(path, encoding="utf-8") as f:
        data = json.load(f)
    data["character"].pop("name", None)            # a file saved before package 42 has no name field
    with io.open(path, "w", encoding="utf-8") as f:
        json.dump(data, f)
    s.close()
    s.open("Hero")
    return "name" in data["character"], s.character.name, forms.character_name(s), s.view("sheet")["name"]


S.case("old-file", "decision 3: an old file without a name loads; the name shown = the file name",
       (False, "", "Hero", "Hero"))(_old_file)

if __name__ == "__main__":
    sys.exit(S.run())

"""Package 41 P1 (owner decisions 1-3, D40): the generic form model (wp/app/forms.py) and the sheet editor. Every
field kind is checked with good and bad input; the sheet editor changes stored base values only, by commands
(journal, undo). Numbers by hand from RULES (stats.md: modifier = floor((score - 10) / 2); resources.md: HP at level 1
= hit die 8 + Con modifier). Hero: every stat 10, level 1.
Run: python Wp_claude/tests/model/test_pkg41a.py"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import forms  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.rules_data import rules as rd  # noqa: E402

S = Suite("test_pkg41a")
TMP = tempfile.mkdtemp(prefix="wp_p41a_")
F = forms.Field


def session(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    s.new("Hero", Character())
    return s


def check(field, raw):
    try:
        return forms.parse(field, raw)
    except forms.FormError as e:
        return e.key


INT = F("level", forms.INT, 1, None, 1, 100, False)
S.case("int", "int with limits: '7' -> 7, 'x' bad, 0 and 101 out of 1..100", (7, "form.bad_int", "form.out_of_range",
                                                                               "form.out_of_range"))(
    lambda: tuple(check(INT, r) for r in ("7", "x", "0", "101")))
FORM = F("max", forms.FORMULA, 0, None, None, None, False)
S.case("formula", "formula: '12' -> 12, '10 * level' kept, '10 *' refused (the formula checker)",
       (12, "10 * level", "form.bad_formula"))(lambda: tuple(check(FORM, r) for r in ("12", "10 * level", "10 *")))
ENUM = F("size", forms.ENUM, "medium", ("small", "medium", "large"), None, None, False)
S.case("enum", "enum: 'small' ok, 'huge' not in the list", ("small", "form.not_allowed"))(
    lambda: (check(ENUM, "small"), check(ENUM, "huge")))
S.case("bool", "bool: a check box value, 'yes', 'maybe' refused", (True, True, "form.bad_bool"))(
    lambda: (check(F("x", forms.BOOL, False, None, None, None, False), True),
             check(F("x", forms.BOOL, False, None, None, None, False), "yes"),
             check(F("x", forms.BOOL, False, None, None, None, False), "maybe")))
S.case("list", "list of texts: 'a, b,, c' -> (a, b, c)", ("a", "b", "c"))(
    lambda: check(F("tags", forms.LIST, (), None, None, None, False), "a, b,, c"))
S.case("text", "text: a name cannot be empty; longer than 100 refused", ("form.name_needed", "form.too_long", "Bob"))(
    lambda: (check(F("name", forms.TEXT, "", None, None, None, False), " "),
             check(F("name", forms.TEXT, "", None, None, None, False), "x" * 101),
             check(F("name", forms.TEXT, "", None, None, None, False), "Bob")))
S.case("empty", "an optional field left empty reads None", None)(
    lambda: check(F("max_dex", forms.INT, None, None, None, None, True), ""))


def _kinds():
    s = session("kinds")
    return {f.key: f.kind for f in forms.fields(s, "sheet")
            if f.key in ("level", "size", "languages", "xp_add", "ability:str:base")}


S.case("sheet-kinds", "the sheet fields take their kind from the stored types / data (no hand-written dialog)",
       {"ability:str:base": "int", "level": "int", "size": "enum", "xp_add": "int", "languages": "list"})(_kinds)


def _edit():
    s = session("edit")
    r = forms.apply(s, "sheet", {"ability:con:base": "14", "level": "2", "size": "small", "base_speed": "25",
                                  "languages": "Common, Elvish", "xp_add": "100"})
    ch = s.character
    with rd.using(ch):
        hp = dv.hp_pool(ch).max
    out = (all(x.ok for x in r), ch.abilities["con"].base, dv.ability_mod(ch, "con"), hp, ch.level, ch.size,
           ch.base_speed, [lg.name for lg in ch.languages])
    for _ in range(len(r)):
        s.undo()
    back = (s.character.abilities["con"].base, s.character.level, s.character.size, s.character.languages)
    return out, back


# Con 14 -> modifier +2 -> HP 8 + 2 = 10 (one hit die of the level-1 hero; level 2 has no second roll)
S.case("sheet-edit", "decision 1: the sheet editor: Con 14 -> mod +2 -> HP 10; level 2, small, 25 ft, languages; "
       "every step undone", ((True, 14, 2, 10, 2, "small", 25, ["Common", "Elvish"]), (10, 1, "medium", ())))(_edit)


def _bad():
    s = session("bad")
    try:
        forms.apply(s, "sheet", {"level": "2", "ability:str:base": "abc"})
        out = "applied"
    except forms.FormError as e:
        out = e.key
    return out, s.character.level, len(s.character.log)


S.case("invalid-nothing", "decision 2: one invalid field -> a message, nothing saved (level stays 1)",
       ("form.bad_int", 1, 0))(_bad)


def _rename():
    s = session("rename")
    r = forms.apply(s, "sheet", {"name": "Hilda"})
    return r[0].ok, s.character.name, s.name, "Hilda" in s.list_characters()


S.case("name", "package 42 decision 3 (was Q316: the name = the file name): the sheet form sets the character name; "
       "the file keeps its name", (True, "Hilda", "Hero", False))(_rename)


def _unchanged():
    s = session("same")
    return forms.plan(s, "sheet", {f.key: forms.text(f) for f in forms.fields(s, "sheet")})


S.case("no-change", "the form saved unchanged runs no command", [])(_unchanged)

if __name__ == "__main__":
    sys.exit(S.run())

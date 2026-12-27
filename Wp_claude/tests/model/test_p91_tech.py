"""Package 91 point 1(f): the techniques without a roll. By hand from the documents: 20 of them; four have dice of their own
(heal 1d4 twice, 2d6 pure, 1d6 of burning), the other 16 throw nothing: before the press copied the damage of the weapon.
Run: python Wp_claude/tests/model/test_p91_tech.py"""
import json
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from test_p85b import NINIA, ROOT, hero  # noqa: E402

from _runner import Suite  # noqa: E402

from wp.app import attack_rows as ar  # noqa: E402
from wp.app import roll_text as rt  # noqa: E402
from wp.core.effects import Effect, Status  # noqa: E402

S = Suite("test_p91_tech")
OWN = {"holy": ("1d4", "", True), "holy_old": ("1d4", "", True), "amplify": ("2d6", "pure", False), "bones": ("1d6", "fire", False)}


def shipped():
    path = os.path.join(ROOT, "wp", "catalog", "data", "weapon_groups__ranniag.json")
    with open(path, encoding="utf-8") as f:
        return [m for e in json.load(f)["entries"] for m in e.get("granted_maneuvers") or () if (m.get("special") or {}).get("roll") == "none"]


@S.case("catalog", "every shipped technique without a roll says what it throws: its own dice or nothing (package 93: + 2 of the common shop)", (22, [], 4))
def _():
    rows = shipped()
    bad = []
    for m in rows:
        sp, want = m["special"], OWN.get(m["id"])
        got = (sp.get("extra_dice", ""), sp.get("damage_type", ""), bool(sp.get("heals")))
        if sp.get("damage_mode") != ("own" if want else "none") or want and got != want:
            bad.append(m["id"])
    return len(rows), bad, sum(1 for m in rows if m["id"] in OWN)


def copied(level, wid, key):
    s = hero(NINIA, level, (wid,))
    s.character = replace(s.character, statuses=s.character.statuses + (
        Status("strong", "Strong", effects=(Effect("damage", 3),)),))
    rows = ar.rows(s, s.character)
    row = next(r for r in rows if r["kind"] == "maneuver" and r["id"].split(".")[1] == key)
    return rt.special(lambda k, **kw: k, dict(row, name=key, weapon_names=("W",) * len(row["rows"])), 0)


@S.case("press", "the wand at style 4: 'holy' copies its healing alone, a buff +3 to the damage is not in it; the violin's 'maj' no dice at all",
        (True, False, False))
def _():
    heal, song = copied(4, "verdante_wand", "holy"), copied(4, "string_instrument", "maj")
    return "1d4" in heal and "spell_what.heal" in heal, "+3" in heal, "[[" in song or "/r " in song


if __name__ == "__main__":
    sys.exit(S.run())

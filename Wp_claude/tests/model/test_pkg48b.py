"""Package 48 P3: the summons core (RULES/summons.md [OWNER] 2026-11-26). Owner lines quoted in transliteration:
- "Otdel'naya vkladka 'Prizyvy' so spiskom sushchestv": a creature from a source (a LINK LABEL) or an own one.
- Light card: name, picture, HP, AC, saves, speed, attacks, special abilities, lifetime, origin label; no training,
  XP or levels; numbers are a plain number or a formula of the owner's level (computed on read, never stored).
- A saved card is a TEMPLATE called with "Prizvat'"; templates are data and may carry a module.
- Statuses block: a creature with rounds shows "Prizyv X (N raundov)" and ticks at zero initiative; at the end of its
  term it becomes INACTIVE, a reminder appears, nothing is deleted; at HP 0 it is only highlighted red.
- Companion: the same card + inventory (barding gives AC through sources), attack numbers from BAB.
Numbers by hand from the card data below (no rule formulas: the card numbers are the owner's / the player's).
Run: python Wp_claude/tests/model/test_pkg48b.py"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from dataclasses import replace  # noqa: E402

from wp.app.session import Session  # noqa: E402
from wp.app import views  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.commands import CommandError, dispatch  # noqa: E402
from wp.model import summons as sm  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg48b")
TEMPLATES = {e["id"]: e for e in cs.load_shipped("summon_templates").entries}
TMP = tempfile.mkdtemp(prefix="wp_p48b_")
WOLF = "".join(map(chr, (0x412, 0x43E, 0x43B, 0x43A)))   # "Volk"
OWN = {"name": WOLF, "hp_max": "13", "ac": "14", "ac_cells": {"8": "12"}, "touch": "12", "flat_footed": "12",
       "saves": {"fort": "5", "ref": "5", "will": "1"}, "cmd": "14", "cmb": "2", "speeds": {"land": "50"},
       "attacks": [{"name": "bite", "text": "bite +2, 1d6+1", "kind": "melee", "bonus": "2", "damage": "1d6+1"}],
       "skills": [{"name": "perception", "bonus": "8"}], "origin_kind": "spell", "origin": "Summon I", "rounds": 3}


def refused(ch, cmd, **kw):
    try:
        dispatch(ch, cmd, **kw)
    except CommandError as e:
        return e.reason
    return None


def make(ch=None, fields=None):
    return dispatch(ch or Character(), "create_creature", fields=dict(fields or OWN)).state


def _create():
    ch = make()
    b = sm.view(ch)["creatures"][0]
    return (ch.creatures[0].cid, b["head"]["hp"], b["head"]["hp_max"], b["head"]["origin"],
            b["defence"]["ac_cells"]["2"], b["defence"]["ac_cells"]["8"], b["defence"]["saves"]["fort"],
            b["attack"]["melee"][0]["bonus"], b["skills"][0])


# the card numbers as typed: id cr1 (made by the program), HP 13/13 (a new card starts full), AC 14 (cell 2), its
# own cell 8 = 12, Fort 5, bite +2, perception 8
S.case("create", "own creature: cr1, HP 13/13, origin label, AC 14 / cell 8 12, Fort 5, bite +2, perception 8",
       ("cr1", 13, 13, "Summon I", 14, 12, 5, 2, ("perception", 8)))(_create)


def _summon():
    ch = dispatch(Character(), "summon_from_template", entry=TEMPLATES["sample_wolf"]).state
    again = dispatch(ch, "catalog_add", kind="summon_templates", entry=TEMPLATES["sample_wolf"]).state
    c = ch.creatures[0]
    return (c.cid, c.template, c.active, c.rounds_left, c.hp_current, [x.cid for x in again.creatures])


# the sample wolf: 13 HP, 5 rounds; called again (the catalog Add = "Prizvat'") -> a second card cr2
S.case("summon", "from the template: active, 5 rounds, HP 13; the catalog Add makes a second card",
       ("cr1", "sample_wolf", True, 5, 13, ["cr1", "cr2"]))(_summon)


def _hp():
    ch = make()
    hit = dispatch(ch, "creature_damage", cid="cr1", amount=20).state
    healed = dispatch(hit, "creature_heal", cid="cr1", amount=5).state
    full = dispatch(healed, "creature_heal", cid="cr1", amount=100).state
    zero = dispatch(full, "set_creature_hp", cid="cr1", value=0).state
    return (hit.creatures[0].hp_current, sm.view(hit)["creatures"][0]["head"]["down"], len(hit.creatures),
            healed.creatures[0].hp_current, full.creatures[0].hp_current,
            sm.view(zero)["creatures"][0]["head"]["down"], refused(ch, "creature_damage", cid="cr1", amount=-1))


# 13 - 20 = -7 (red, kept: still 1 card); +5 -> -2; +100 -> 13 (the heal stops at the max); set 0 -> red;
# a negative amount refused (the common parameter check: out_of_range)
S.case("hp", "13 - 20 = -7 red and kept; +5 = -2; heal stops at 13; set 0 red; -1 refused",
       (-7, True, 1, -2, 13, True, "out_of_range"))(_hp)


def _lifetime():
    ch = make()
    rows, notes = [], []
    for _ in range(3):
        ch = dispatch(ch, "tick").state
        rows.append(views.statuses(ch)["summons"])
    c = ch.creatures[0]
    ended = [n for n in ch.trigger_notes if n.tid == sm.ENDED]
    again = dispatch(ch, "creature_toggle_active", cid="cr1").state
    return (rows[0], rows[1], (c.active, c.rounds_left, len(ch.creatures)), [(n.source, n.target) for n in ended],
            (again.creatures[0].active, again.creatures[0].rounds_left), rows[2])


# rounds 3: tick -> 2, tick -> 1, tick -> 0: INACTIVE, a reminder "summon ended" (source creature:cr1, the name),
# the card kept; the row still shows (0 rounds, inactive); switched on again -> the full 3 rounds (Q362)
S.case("lifetime", "3 rounds: 2, 1, then inactive + reminder, card kept; on again -> 3",
       ((("cr1", WOLF, 2, True, False),), (("cr1", WOLF, 1, True, False),), (False, 0, 1),
        [("creature:cr1", WOLF)], (True, 3), (("cr1", WOLF, 0, False, False),)))(_lifetime)


def _no_rounds():
    ch = dispatch(Character(), "summon_from_template", entry=TEMPLATES["sample_elemental"]).state
    ticked = dispatch(ch, "tick").state
    off = dispatch(ticked, "creature_toggle_active", cid="cr1").state
    return views.statuses(ticked)["summons"], ticked.creatures[0].active, views.statuses(off)["summons"]


# no lifetime: shown while active (rounds None), a tick changes nothing; off -> not shown
S.case("no-rounds", "a creature without rounds: shown while active, ticks do nothing, off -> hidden",
       (((("cr1", TEMPLATES["sample_elemental"]["name"], None, True, False),), True, ())))(_no_rounds)


def _companion():
    out = []
    for level in (1, 4):
        ch = dispatch(Character(level=level), "summon_from_template", entry=TEMPLATES["sample_companion"]).state
        b = sm.view(ch)["creatures"][0]
        out.append((b["head"]["hp_max"], ch.creatures[0].hp_current, b["defence"]["ac_cells"]["2"],
                    b["defence"]["saves"]["fort"], b["defence"]["cmd"], b["attack"]["bab"],
                    b["attack"]["melee"][0]["bonus"], b["skills"][0][1]))
    lvl_up = replace(ch, level=6)
    return tuple(out), sm.view(lvl_up)["creatures"][0]["head"]["hp_max"]


# the sample companion: HP 6 + 2 x level (1: 8, 4: 14; level 6 read again: 18, never stored); AC 13 + barding armor
# 2 = 15; Fort 3 + level / 2 (1: 3, 4: 5); CMD 12 + level (13, 16); BAB = level; bite 1 + BAB (2, 5); perception
# 4 + level (5, 8)
S.case("companion-level", "formulas of the owner's level 1 / 4 (and 6 on read); barding AC through sources",
       (((8, 8, 15, 3, 13, 1, 2, 5), (14, 14, 15, 5, 16, 4, 5, 8)), 18))(_companion)


def _shape():
    b = sm.view(make())["creatures"][0]
    return (sorted(b), sorted(b["head"]), sorted(b["defence"]), sorted(b["attack"]),
            sorted(b["defence"]["ac_cells"]))


S.case("view-shape", "head + the 3 Lite tabs (defence / attack / skills) + abilities, statuses, companion, notes",
       (["abilities", "attack", "companion", "defence", "head", "notes", "skills", "statuses"],
        ["actions", "actions_max", "active", "acts", "attacks_made", "balance", "balance_max", "bond", "card", "changed", "count", "cr", "down", "gear", "hp",
         "hp_fraction", "hp_max", "id", "keeps", "link", "module", "morale", "morale_on", "most", "name", "origin", "origin_kind", "pain", "pain_on", "penalty", "picture", "presses", "reactions", "reactions_max",
         "rounds", "rounds_left", "stats", "temp_hp", "template", "things", "tier"],
        ["ac_cells", "cmd", "flat_footed", "flat_known", "flat_parts", "held", "ladders", "loses_dex", "other", "saves", "touch",
         "touch_parts"],
        ["attacks", "bab", "cmb", "melee", "other", "ranged", "speeds"],
        ["1", "2", "3", "4", "6", "7", "8", "9"]))(_shape)


def _edit():
    ch = dispatch(make(), "creature_damage", cid="cr1", amount=3).state
    ed = dispatch(ch, "edit_creature", cid="cr1", fields={"hp_max": "20", "name": "Big"}).state
    c = ed.creatures[0]
    return (c.name, sm.view(ed)["creatures"][0]["head"]["hp_max"], c.hp_current,
            refused(ch, "edit_creature", cid="cr1", fields={"ac": "level +"}),
            refused(ch, "create_creature", fields=dict(OWN, ac_cells={"5": "10"})),
            refused(ch, "create_creature", fields=dict(OWN, name="")), refused(ch, "edit_creature", cid="x"))


# edit keeps the current HP (10) and the id; a broken formula, cell 5 (the character itself), no name, a wrong id refused
S.case("edit", "edit: name, HP max 20, current 10 kept; refusals", ("Big", 20, 10, "bad_formula", "bad_cell",
                                                                     "creature_needs_name", "not_found"))(_edit)


def _session():
    s = Session(os.path.join(TMP, "s", "characters"), os.path.join(TMP, "s", "settings"))
    s.new("Hero", Character())
    s.dispatch("create_creature", fields=dict(OWN))
    s.dispatch("creature_damage", cid="cr1", amount=4)
    hp = s.character.creatures[0].hp_current
    s.undo()
    undone = s.character.creatures[0].hp_current
    locked = s.dispatch("remove_creature", cid="cr1").reason
    s.editor_mode = True
    removed = s.dispatch("remove_creature", cid="cr1").ok and not s.character.creatures
    s.undo()
    saved = s.save_as_template("cr1", name="Saved wolf")
    rows = [e for e, _ in cs.merged(s.catalog(sm.KIND)) if e.get("name") == "Saved wolf"]
    back = sm.from_entry(rows[0]) if rows else None
    journal = sorted({e.command for e in s.character.log} & {"create_creature", "creature_damage", "remove_creature"})
    return (hp, undone, locked, removed, saved.ok, bool(back and back.hp_max == "13" and back.attacks[0].bonus == "2"),
            journal)


# HP 13 - 4 = 9, undo -> 13; remove refused outside the editor mode, done inside (undo brings it back); saved as a
# template into the user catalog (the card fields: HP max 13, bite +2); journal lines for the commands
S.case("session", "undo, the editor gate of remove, save as template, journal",
       (9, 13, "editor_mode_needed", True, True, True, ["create_creature", "creature_damage", "remove_creature"]))(_session)


def _save_load():
    ch = dispatch(dispatch(make(), "summon_from_template", entry=TEMPLATES["sample_companion"]).state,
                  "creature_damage", cid="cr2", amount=2).state
    back = cio.loads(cio.dumps(ch))
    return back == ch, back.creature_counter, [c.cid for c in back.creatures]


S.case("save-load", "the cards (simple and companion) survive save / load", (True, 2, ["cr1", "cr2"]))(_save_load)


def _catalog():
    shapes = [e for e in TEMPLATES.values() if not e.get("called_by")]
    return (len(shapes), all(e.get("sample") for e in shapes), sorted({e["tier"] for e in shapes}), len(TEMPLATES) - len(shapes))


S.case("templates", "the template catalog: 3 SAMPLE entries, simple and companion; package 95: 19 real creatures of the summoning spells",
       (3, True, ["companion", "simple"], 19))(_catalog)

if __name__ == "__main__":
    sys.exit(S.run())

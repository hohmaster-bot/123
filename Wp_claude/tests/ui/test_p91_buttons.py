"""Package 91 point 1 in the window: the button of the damage / the healing of a spell wherever it is pressed. By hand: a
wizard of level 1, Int without a part in the dice. Run: python Wp_claude/tests/ui/test_p91_buttons.py"""
import sys
from dataclasses import replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
for p in (HERE, HERE.parent / "core", HERE.parent / "model", HERE.parents[2]):
    sys.path.insert(0, str(p))

import _p74_kit as kit  # noqa: E402
from _runner import Suite  # noqa: E402
import old_rolls  # noqa: E402,F401  the exact lines of the old look
from PySide6.QtWidgets import QPushButton  # noqa: E402
from test_p90_play import made  # noqa: E402

from wp.app import radial_ways as rw  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.commands.action_cmds import actions_current  # noqa: E402
from wp.core.damage import Pool  # noqa: E402
from wp.ui import radial_ring, run_action  # noqa: E402
from wp.ui import roll_copy as rc  # noqa: E402

S = Suite("test_p91_buttons")
TAKEN = ("cure_light_wounds", "ray_of_frost", "scorching_ray", "burning_hands", "wall_of_fire", "bless")
KEPT = []


def mage():
    """One window for all cases: spells of the catalog, much mana, in combat, an empty clipboard."""
    if not KEPT:
        _ok, _d, _s, w = made("ragmal", "volshebnik")
        w.set_setting("language", "ru")
        w.set_setting("roll_damage_way", "apart")
        for eid in TAKEN:
            assert w.session.dispatch("catalog_add", **ui_data.take_params(w.session, "spells", eid)).ok
        w.show()
        w.blocks["tabs"].select("spells")
        KEPT.append(w)
    w = KEPT[0]
    s = w.session
    if s.character.in_combat:
        s.dispatch("end_combat")
    s.character = replace(
        s.character, mana=Pool(99, 99), overload=0)
    assert s.dispatch("start_combat").ok
    s.character = replace(s.character, actions_current=9)
    s.strike_ticks = {}
    w.clipboard.text = ""
    w.character_changed()
    kit.settle()
    return s, w, w.blocks["tabs"].pages["spells"]


def sid(s, name):
    return next(x.spid for x in s.character.spells if x.name == name)


def buttons(page, spid):
    """The texts and the buttons of the row of a spell."""
    r = next(i for i, row in enumerate(page.rows) if row[0] == spid)
    return {b.text(): b for b in page.table.cellWidget(r, 1).findChildren(QPushButton)}


@S.case("row", "the list: Cure Light Wounds at level 1 'healing 1d8+1' and the others under the mark; Ray of Frost 'damage 1d3'; Bless none. The press "
        "throws: one text, no mana, no action, one line of the log", (True, True, 0, "1d8+1", True, True, "throw_damage"))
def _():
    s, w, page = mage()
    cure = buttons(page, sid(s, "Cure Light Wounds"))
    word = "\u041b\u0435\u0447\u0435\u043d\u0438\u0435 1d8+1"
    before = (s.character.mana, actions_current(s.character))
    cure[word].click()
    said = w.clipboard.text
    bless = [t for t in buttons(page, sid(s, "Bless")) if "\u0423\u0440\u043e\u043d" in t or "\u041b\u0435\u0447" in t]
    return ("\u25be" in cure, "\u0423\u0440\u043e\u043d 1d3" in buttons(page, sid(s, "Ray of Frost")), len(bless),
            said[3:].split(" ")[0], "\u043b\u0435\u0447\u0435\u043d\u0438\u0435" in said,
            before == (s.character.mana, actions_current(s.character)), s.fight_lines()[-1].command)


@S.case("menu", "the mark: every throw of the spell, the undead take 1d8+1", (2, True))
def _():
    s, w, page = mage()
    buttons(page, sid(s, "Cure Light Wounds"))["\u25be"].click()
    acts = w.spell_damage_acts
    n = len(acts)
    acts[1].trigger()
    return n, "\u043d\u0435\u0436\u0438\u0442\u044c" in w.clipboard.text


@S.case("cast", "after the cast without a roll to hit nothing is thrown yet: the line of the last spell has the healing and the undead; Wall of Fire "
        "('through the wall') is not the last throw, the healing stays; an undo of the cast takes the line away",
        ("", {"title", "damage", "case:1"}, True, True, True))
def _():
    s, w, page = mage()
    page.cast(sid(s, "Cure Light Wounds"))
    kit.settle()
    said = w.clipboard.text

    line = strip_of(w)
    line["damage"].click()
    healed = "1d8+1" in w.clipboard.text
    page.cast(sid(s, "Wall Of Fire"))
    kit.settle()
    stays = "Cure" in strip_of(w)["title"].text()
    s.undo()
    s.undo()
    s.undo()
    w.character_changed()
    return said, set(line), healed, stays, strip_of(w) is None


def strip_of(w):
    from wp.ui.attack_list import AttackList
    found = [x.widgets.get(("strip", "")) for x in w.findChildren(AttackList)]
    return next((x for x in found if x), None)


@S.case("wheel", "the parts behind a sector: a healing = Healing + The undead (package 96: before them 'To another'); a ray = its roll + Damage; Bless none; a press of the part throws only it; "
        "a press of the sector casts and throws at once", (["\u041b\u0435\u0447\u0435\u043d\u0438\u0435", "\u041d\u0435\u0436\u0438\u0442\u044c"], 2, 0, True, 0, True, True))
def _():
    s, w, _page = mage()

    def ways(name):
        return rw.of(s, w.tr, {"kind": "spell", "id": sid(s, name)})
    cure = ways("Cure Light Wounds")
    mana = s.character.mana
    cure = [x for x in cure if x.do[0] not in rw.WHOM]
    radial_ring.press(w, rc._run(w), cure[1])
    thrown = "1d8+1" in w.clipboard.text
    spent = mana.current - s.character.mana.current
    run_action.cast(w, s, w.tr, rc._run(w), sid(s, "Cure Light Wounds"), both=True)
    return ([x.number for x in cure], len(ways("Ray of Frost")), len([x for x in ways("Bless") if x.do[0] not in rw.WHOM]), thrown, spent,
            s.character.mana.current < mana.current, "1d8+1" in w.clipboard.text)


@S.case("cell", "the small menu of a quick cell: its throws; a spell without dice has none", (2, 0, True))
def _():
    s, w, _page = mage()
    got = rc.cell_extras(w, rc._run(w), {"kind": "spell", "id": sid(s, "Cure Light Wounds")})
    none = rc.cell_extras(w, rc._run(w), {"kind": "spell", "id": sid(s, "Bless")})
    got[0][2]()
    return len(got), len(none), "1d8+1" in w.clipboard.text


@S.case("tick off", "the card of a creature: the tick 'loses Dexterity' taken off in the form is saved, put back too; an untouched form changes nothing",
        ([False], [True], None))
def _():
    from wp.ui.creature_form import CreatureForm
    s, w, _page = mage()
    assert s.dispatch("create_creature", fields={"name": "Elemental", "hp_max": "5", "ac": "16", "stats": {"dex": "14"}}).ok
    cid, out = s.character.creatures[-1].cid, []
    for on in (False, True, None):
        form = CreatureForm(w, None, cid)
        if on is not None:
            form.loses.setChecked(on)
        r = form.save()
        out.append([s.character.creatures[-1].loses_dex] if r is not None else None)
    return tuple(out)


@S.case("rays", "Scorching Ray at level 7: two rays, two rolls to hit, two damages 4d6, a tick for each", (2, 2, True))
def _():
    s, w, page = mage()
    s.character = replace(s.character, level=7, balance_current=9)
    w.character_changed()
    page.cast(sid(s, "Scorching Ray"))
    kit.settle()
    hits = w.clipboard.text.count("1/2") // 2 + w.clipboard.text.count("2/2") // 2
    line = strip_of(w)
    line["damage"].click()
    return hits, w.clipboard.text.count("4d6"), "hit:1" in line


if __name__ == "__main__":
    sys.exit(S.run())

"""Queue task 40 through the window: the price of a cast by its time, the temporary HP of Aid that end with it, the kind of energy that is asked.
By hand: caster level 6: Aid 1d8 + 6. ASCII only. Run: python Wp_claude/tests/ui/test_p96r_cast.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
import _ns_kit as nsk  # noqa: E402
from _runner import Suite  # noqa: E402

from wp.app import creature_view as cv  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.commands.action_cmds import actions_current  # noqa: E402
from wp.commands.reaction_cmds import reactions_current  # noqa: E402
from wp.core.damage import Pool  # noqa: E402
from wp.model import defense_view as dfv  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.ui import cast_ui  # noqa: E402
from wp.ui import tab_logic as tl  # noqa: E402

S = Suite("test_p96r_cast")
KEPT = []


def wizard(beasts=1):
    if not KEPT:
        s, w = nsk.window("wizard20", fight=True)
        for eid in ("resist_energy", "feather_fall", "aid"):
            p = ui_data.take_params(s, "spells", eid)
            if p is not None and not any(x.name == p["entry"]["name"] for x in s.character.spells):
                assert s.dispatch("catalog_add", **p).ok
        KEPT.extend((s, w, s.character))
    s, w, start = KEPT
    s.character = replace(start, mana=Pool(24, 24), actions_current=3, statuses=())
    for e, _src in cv.templates(s, called=False)[:beasts]:
        assert s.dispatch("summon_from_template", entry=e).ok
    w.character_changed()
    return s, w


def spid(s, name):
    return next(x.spid for x in s.character.spells if x.name == name)


def cast(s, w, name, *who):
    return cast_ui.cast(w, w.blocks["combat"].run, spid(s, name), who or ("@hero",))


def typed(w, n):
    w.card.fields["n"].setText(str(n))
    w.card.buttons["put"].click()
    nsk.settle(1)


@S.case("aid", "Aid on himself: the small window asks once; 9 typed = 9, held by the status (nothing typed by hand); the status ends: 0; one undo takes "
        "the cast and the number", (9, 0, 0, 0, 24))
def _():
    s, w = wizard()
    assert cast(s, w, "Aid").ok
    typed(w, 9)
    ch = s.character
    sid = next(x.sid for x in ch.statuses if x.active and x.temp_hp_left)
    from wp.commands import dispatch
    ended = dispatch(ch, "remove_status", sid=sid).state
    s.undo()
    return dv.temp_hp_total(ch), ch.temp_hp, dv.temp_hp_total(ended), dv.temp_hp_total(s.character), s.character.mana.current


@S.case("aid creature", "Aid on a creature: 9 stand at it, held by its status, not at the hero; the status ends: 0", (9, 0, 0, 0))
def _():
    s, w = wizard()
    cid = cv.listed(s)[0]["head"]["id"]
    assert cast(s, w, "Aid", cid).ok
    typed(w, 9)
    shown = lambda: cv.card(s, cid)["head"]["temp_hp"]        # noqa: E731
    got, own = shown(), s.character.creatures[0].temp_hp
    assert s.dispatch("creature_end_status", cid=cid, sid=s.character.creatures[0].statuses[-1].sid).ok
    return got, own, dv.temp_hp_total(s.character), shown()


@S.case("energy", "Resist Energy asks which one; 'cold' = resistance to cold 10 at level 6 and nothing else; closed = nothing paid, no status",
        ((10, 0, True), (24, 0)))
def _():
    s, w = wizard()
    w.answer_choice = str(next(i for i, r in enumerate(ui_data.catalog_entry(s, "spells", "resist_energy")["status_block"]) if r["status"].endswith("_cold")))
    r = cast(s, w, "Resist Energy")
    ch = replace(s.character, level=6)
    got = dfv.resist(ch, "cold"), dfv.resist(ch, "fire"), r.ok
    s, w = wizard()
    w.answer_choice = ""
    cast(s, w, "Resist Energy")
    return got, (s.character.mana.current, len([x for x in s.character.statuses if x.active]))


@S.case("price", "Feather Fall (immediate): no action, one reaction; its hover says so", (0, 1, True))
def _():
    s, w = wizard()
    a, r = actions_current(s.character), reactions_current(s.character)
    lines = tl.cast_lines(w.tr, ui_data.cast_offer(s, spid=spid(s, "Feather Fall")))
    assert cast(s, w, "Feather Fall").ok
    return a - actions_current(s.character), r - reactions_current(s.character), w.tr("cast.time_reactions", n=1) in lines


if __name__ == "__main__":
    sys.exit(S.run())

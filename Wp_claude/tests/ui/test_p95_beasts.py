"""Package 95.4 and point 4: the tab "Creatures" of the new screen: groups, the chosen number, the statuses of a creature as those of the hero.
Eagle: HP 5, claw +3 1d4. Haste: +1 to hit, so 4. ASCII only. Run: python Wp_claude/tests/ui/test_p95_beasts.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _ns_kit as nsk  # noqa: E402

from wp.app import creature_view as cv  # noqa: E402
from wp.model import summons as sm  # noqa: E402
from wp.ui import ns_beasts as nb  # noqa: E402

import test_p95_cast as base  # noqa: E402

S = Suite("test_p95_beasts")


def eagles(n=3):
    """A wizard with n eagles and the dog of the samples (a companion); the tab Creatures is open."""
    s, w, _p = base.wizard(beasts=1)
    eagle = next(e for e, _src in cv.templates(s) if e.get("id") == "sm_eagle")
    for _i in range(n):
        assert s.dispatch("summon_from_template", entry=dict(eagle, rounds=6)).ok
    w.blocks["tabs"].select("summons")
    page = w.blocks["tabs"].pages["summons"]
    page.chosen, page.open_off = {}, False
    w.character_changed()
    nsk.settle(3)
    return s, w, page


def ids(s):
    return [c.cid for c in s.character.creatures if c.template == "sm_eagle"]


@S.case("group", "three equal eagles = one card with a number for each, the companion alone", (2, ["number:1", "number:2", "number:3"], []))
def _():
    s, _w, p = eagles()
    kept = p.cards[ids(s)[0]]
    dog = next(v for k, v in p.cards.items() if k != ids(s)[0])
    return len(p.cards), [k for k in kept if k.startswith("number")], [k for k in dog if k.startswith("number")]


@S.case("chosen", "the numbers are those of the chosen one: No 2 hurt by 3 = 2 / 5; its attack is its own", (True, "\u21162: 2 / 5", [0, 1, 0]))
def _():
    s, w, p = eagles()
    two = ids(s)[1]
    p.cards[ids(s)[0]]["number:2"].click()
    nsk.settle(1)
    for _i in range(3):
        p.cards[ids(s)[0]]["hp_minus"].click()
        nsk.settle(1)
    text = p.cards[ids(s)[0]]["number:2"].text()
    p.cards[ids(s)[0]]["hit:0"].click()
    nsk.settle(1)
    return p.chosen[ids(s)[0]] == two, text, [c.attacks_made for c in s.character.creatures if c.template == "sm_eagle"]


@S.case("status", "a status on No 2: its number carries the mark; the card: x3, one round less, taken off", (["number:2"], 3, (6, 5), 0))
def _():
    s, w, p = eagles()
    two, kept = ids(s)[1], None
    from wp.ui import cast_ui
    assert cast_ui.cast(w, p.run, base.spid(s, "Haste"), (two,)).ok
    nsk.settle(2)
    kept = p.cards[ids(s)[0]]
    marked = [k for k, b in kept.items() if k.startswith("number") and nb.MARK in b.text()]
    kept["number:2"].click()
    nsk.settle(1)
    kept = p.cards[ids(s)[0]]
    key = next(k for k in kept if k.startswith("status:"))
    kept[key].click()
    find = lambda: next(c for c in s.character.creatures if c.cid == two).statuses
    w.card.buttons["stack:3"].click()
    stacks, was = find()[0].stacks, find()[0].remaining
    assert p.run("creature_status_rounds", cid=two, sid=find()[0].sid, rounds=was - 1).ok
    now = find()[0].remaining
    nb.status_card(w, p.run, two, find()[0].sid, None).buttons["drop"].click()
    return marked, stacks, (was, now), len(find())


@S.case("counted", "Haste on the eagle: +1 to hit is counted at once; its rounds run out as for the hero", (3, 4, 3))
def _():
    s, w, p = eagles(1)
    one = ids(s)[0]
    hit = lambda: cv.card(s, one)["attack"]["attacks"][0]["bonus"]
    first = hit()
    from wp.ui import cast_ui
    assert cast_ui.cast(w, p.run, base.spid(s, "Haste"), (one,)).ok
    hasted = hit()
    n = next(c for c in s.character.creatures if c.cid == one).statuses[0].remaining
    assert s.dispatch("creature_status_rounds", cid=one, sid=next(c for c in s.character.creatures if c.cid == one).statuses[0].sid, rounds=1).ok
    assert n > 1 and s.dispatch("tick").ok
    return first, hasted, hit()


@S.case("off", "a dead one goes under 'Switched off - 1' and is not deleted", (3, 1, True))
def _():
    s, w, p = eagles()
    assert p.run("creature_damage", cid=ids(s)[2], amount=9).ok
    nsk.settle(1)
    seen = [k for k in p.cards[ids(s)[0]] if k.startswith("number")]
    p.off_button.click()
    nsk.settle(1)
    return len(ids(s)), 3 - len(seen), ids(s)[2] in p.row_buttons


@S.case("page", "the page of a creature: the row is called 'On it' and a press opens the same card", True)
def _():
    s, w, p = eagles(1)
    from wp.ui import cast_ui
    one = ids(s)[0]
    assert cast_ui.cast(w, p.run, base.spid(s, "Haste"), (one,)).ok
    from wp.ui.ns_creature import NewCreature
    page = NewCreature(w.creatures.host, one)
    page.refresh()
    key = next(k for k in page.buttons if k.startswith("status:"))
    page.buttons[key].click()
    return "stack:9" in w.card.buttons


@S.case("mind", "95.4: two lamps on the page, off at first; the pain between arrows shows only while it acts and lowers the attack", ([False, False], False, True, -1))
def _():
    s, w, _p = eagles(1)
    cid = ids(s)[0]
    from wp.ui.ns_creature import NewCreature
    page = NewCreature(w.creatures.host, cid)
    page.refresh()
    first = [page.buttons[k].isChecked() for k in ("morale_on", "pain_on")]
    before, hit = "pain" in page.buttons, lambda: sm.numbers(s.character, sm.find(s.character, cid))["attacks"][0]["bonus"]      # noqa: E731
    was = hit()
    page.buttons["pain_on"].click()
    page.refresh()
    page.buttons["pain"].plus.click()
    page.refresh()
    return first, before, "pain" in page.buttons, hit() - was


@S.case("sample", "a new creature begins with a sample: its card has the numbers of the sample and opens; 'empty card' is there too", (True, "Rex", True))
def _():
    s, w, p = eagles(1)
    w.answer_text = "Rex"
    p.new.click()
    empty = "empty" in w.card.buttons
    key = next(k for k in w.card.buttons if k.startswith("like:"))
    sample = next(e for e in cv.animals(s) if "like:" + e["id"] == key)
    w.card.buttons[key].click()
    c = s.character.creatures[-1]
    return empty, c.name, c.hp_max == str(sample["hp_max"]) and c.origin_kind == "own"


if __name__ == "__main__":
    sys.exit(S.run())

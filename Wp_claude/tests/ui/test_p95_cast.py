"""Package 95 N1, N3, N4, 95.2: the tabs in two rows, the book of spells, one cast for the hero, another and the creatures. By hand: caster
level 5: close 25 + 5 x 2 = 35, medium 100 + 50 = 150, long 400 + 200 = 600. ASCII only. Run: python Wp_claude/tests/ui/test_p95_cast.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
import _ns_kit as nsk  # noqa: E402
from _runner import Suite  # noqa: E402

from wp.app import creature_view as cv  # noqa: E402
from wp.app import spell_distance as sdi  # noqa: E402
from wp.app import spell_reach as sreach  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.core.damage import Pool  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.ui import cast_ui  # noqa: E402
from wp.ui import ns_kit as nk  # noqa: E402

S = Suite("test_p95_cast")
KEPT = []


def wizard(beasts=2):
    """Wizard 6 with full mana, two creatures (a dog, a wolf), Mage Armor, Haste, Shield, Aid; the tab Magic is open."""
    if not KEPT:
        s, w = nsk.window("wizard20", fight=True)
        for eid in ("mage_armor", "haste", "shield", "cure_light_wounds"):
            assert s.dispatch("catalog_add", **ui_data.take_params(s, "spells", eid)).ok
        KEPT.extend((s, w, s.character))
    s, w, start = KEPT
    s.character = replace(start, mana=Pool(24, 24), actions_current=9)
    for e, _src in cv.templates(s, called=False)[:beasts]:
        assert s.dispatch("summon_from_template", entry=e).ok
    w.blocks["tabs"].select("spells")
    w.character_changed()
    nsk.settle(3)
    return s, w, w.blocks["tabs"].pages["spells"]


def spid(s, name):
    return next(x.spid for x in s.character.spells if x.name == name)


def on(s):
    return tuple(tuple(x.name for x in c.statuses if x.active) for c in s.character.creatures), tuple(x.name for x in s.character.statuses if x.active and x.source.startswith("spell"))


@S.case("tabs", "N1: two rows of four equal columns, no 'More'; the hero's six pages in one row; an unknown group is not there", (8, 2, 1, 6, True))
def _():
    _s, w, _p = wizard()
    t = w.blocks["tabs"]
    seen = [b for b in t.group_buttons.values() if not b.isHidden()]
    tops, wide = {b.y() for b in seen}, {b.width() for b in seen}
    t.select("class")
    nsk.settle(2)
    pages = list(t.page_buttons.values())
    got = len(seen), len(tops), len({b.y() for b in pages}), len(pages), max(wide) - min(wide) <= 1
    t.select("spells")
    return got


@S.case("self", "'Cast' is on the hero: mana -1, the status on him, one line of the log, one undo; nothing is asked", (1, ((), ()), 1, 1, 24))
def _():
    s, w, p = wizard()
    n, k = len(s.fight_lines()), len(w.messages)
    p.rows_of[spid(s, "Mage Armor")]["cast"].click()
    nsk.settle(2)
    paid, (beasts, mine), lines = 24 - s.character.mana.current, on(s), len(s.fight_lines()) - n
    assert not any("?" in t for t in w.messages[k:])
    s.undo()
    return paid, beasts, len(mine), lines, s.character.mana.current


@S.case("creature", "the small button: 'To another' first, then the creatures with their HP; the wolf gets it, the hero does not, one price", (["other", "cr1", "cr2"], (0, 1), 0, 1, (0, 0)))
def _():
    s, w, p = wizard()
    p.rows_of[spid(s, "Mage Armor")]["other"].click()
    nsk.settle(2)
    keys = list(w.card.buttons)
    w.card.buttons["cr2"].click()
    nsk.settle(2)
    beasts, mine = on(s)
    paid = 24 - s.character.mana.current
    s.undo()
    return keys, tuple(len(x) for x in beasts), len(mine), paid, tuple(len(x) for x in on(s)[0])


@S.case("another", "'To another': the price is paid, nothing on anybody, the message says so; closed without a press = nothing paid", (0, 1, ((), ()), 0, True))
def _():
    s, w, p = wizard()
    b = p.rows_of[spid(s, "Mage Armor")]["other"]
    b.click()
    w.card.close()
    free = 24 - s.character.mana.current
    b = p.rows_of[spid(s, "Mage Armor")]["other"]
    b.click()
    w.card.buttons["other"].click()
    nsk.settle(2)
    beasts, mine = on(s)
    return free, 24 - s.character.mana.current, beasts, len(mine), any("Mage Armor" in t and "\u041d\u0430 \u0432\u0430\u0441" in t for t in w.messages[-3:])


@S.case("nobody", "no creatures: no list, the press is 'To another' at once", (None, 1, 0))
def _():
    s, w, p = wizard(beasts=0)
    w.card = None
    p.rows_of[spid(s, "Mage Armor")]["other"].click()
    nsk.settle(2)
    return w.card, 24 - s.character.mana.current, len(on(s)[1])


@S.case("many", "Haste: ticks on everybody, one price 5; the hero's tick off = only the two; nobody ticked = others only", (["cast", "@hero", "cr1", "cr2"], "3", 0, (1, 1), 5))
def _():
    s, w, p = wizard()
    p.rows_of[spid(s, "Haste")]["other"].click()
    nsk.settle(1)
    c = w.card
    keys, words = list(c.buttons), c.buttons["cast"].text()
    c.buttons["@hero"].click()
    c.enter()
    nsk.settle(2)
    beasts, mine = on(s)
    return keys, words[-1], len(mine), tuple(len(x) for x in beasts), 24 - s.character.mana.current


@S.case("who has it", "the button stands where the spell gives something and may touch others: Shield (you) and Acid Arrow no, Mage Armor, Aid, Cure yes", (False, False, True, True, True))
def _():
    s, _w, p = wizard()
    return tuple("other" in p.rows_of[spid(s, n)] for n in ("Shield", "Acid Arrow", "Mage Armor", "Aid", "Cure Light Wounds"))


@S.case("temp hp", "Aid on himself: a small window asks for the number; 9 typed = 9 temporary HP, the same undo as the cast", (9, 0, 24))
def _():
    s, w, p = wizard()
    p.rows_of[spid(s, "Aid")]["cast"].click()
    nsk.settle(1)
    w.card.fields["n"].setText("9")
    w.card.buttons["put"].click()
    nsk.settle(1)
    got = dv.temp_hp_total(s.character)            # queue task 40: held by the status of the spell
    s.undo()
    return got, dv.temp_hp_total(s.character), s.character.mana.current


@S.case("no mana", "no mana: 'Cast' is grey and says why; the cost still stands in its column", (False, True))
def _():
    s, w, p = wizard()
    s.character = replace(s.character, mana=Pool(0, 24))
    w.character_changed()
    nsk.settle(2)
    b = p.rows_of[spid(s, "Mage Armor")]["cast"]
    return b.isEnabled(), bool(b.toolTip())


@S.case("columns", "the columns of all rows stand in the same places; nothing is wider than the page; the names are at least 100 wide", (1, 0, True))
def _():
    s, _w, p = wizard()
    rows = [v for k, v in p.rows_of.items() if isinstance(v, dict)]
    left = {nsk.rect_in(r["cast"], p).x() for r in rows}
    return len(left), p.area.horizontalScrollBar().maximum(), min(r["name"].width() for r in rows) >= 100


@S.case("loved and hidden", "a favourite stands in the group above and not twice; a hidden one goes under 'Hidden' and comes back", (True, True, False, True))
def _():
    s, w, p = wizard()
    one, two = spid(s, "Mage Armor"), spid(s, "Haste")
    p.turned("screen_spells_loved", one, True)
    p.turned("screen_spells_hidden", two, True)
    got = "group:star" in p.rows_of, one in p.rows_of, two in p.rows_of
    p._turn_hidden()
    back = two in p.rows_of
    p._turn_hidden()
    p.turned("screen_spells_hidden", two, False)
    p.turned("screen_spells_loved", one, False)
    return got + (back,)


@S.case("card", "the card of a spell: the whole text, the caster level, 'Cast' and 'To another' side by side", (True, True, True))
def _():
    s, w, p = wizard()
    sp = next(x for x in s.character.spells if x.name == "Mage Armor")
    p.card(sp, p.rows_of[sp.spid]["name"])
    return sp.text in w.card.notes, any("CL 6" in t for t in w.card.notes), {"cast", "other"} <= set(w.card.buttons)


@S.case("distance", "caster level 5, always the numbers of the entry", [("feet", 35), ("feet", 150), ("feet", 600), ("feet", 30), ("self", 0), ("touch", 0), ("touch", 0), ("any", 0), ("miles", 2), ("text", 0), ("none", 0), ("feet", 50)])
def _():
    return [sdi.read(t, 5) for t in ("close (25 ft. + 5 ft./2 levels)", "medium (100 ft. + 10 ft./level)", "long (400 ft. + 40 ft./level)", "30 ft.", "personal", "touch",
                                     "personal or touch", "unlimited", "2 miles", "see text", "", "close (25 ft. + 5 ft./level)")]


@S.case("every distance", "every form of `range` of the catalog gives a short word without English", [])
def _():
    import re
    s, w, _p = wizard()
    forms = {str(r.entry.get("range") or "") for r in ui_data.catalog_index(s, ui_data.ALL, "spells")["rows"]}
    assert len(forms) > 80, len(forms)
    return sorted(f for f in forms if re.search("[A-Za-z]", sdi.words(w.tr, sdi.read(f, 5))))


@S.case("many by words", "the first guess from the words of the card", (True, True, False, False))
def _():
    from wp.model.character import Spell
    return tuple(sreach.many(Spell(spid="x", name="x", **k)) for k in (
        {"target": "one creature/level, no two of which can be more than 30 ft. apart"}, {"target": "creatures touched"}, {"target": "creature touched"}, {"target": "you"}))


@S.case("double click", "a press in the first 250 ms after the opening does not count", (None, 1))
def _():
    import time
    done = []
    do = cast_ui._deaf(lambda: done.append(1))
    first = do()
    time.sleep(cast_ui.DEAF_S + 0.05)
    do()
    return first, len(done)


@S.case("no OK", "point 8: a button names its action: no text of the program is only 'OK', in Cyrillic or Latin letters; the only maker of such buttons is ok_box.py", ([], []))
def _():
    import glob
    import json
    root = os.path.join(HERE, "..", "..", "..", "wp")
    words = []
    for lang in ("ru", "en"):
        with open(os.path.join(root, "i18n", lang + ".json"), encoding="utf-8") as f:
            words += [k for k, v in json.load(f).items() if str(v).strip(" .").lower() in ("ok", "\u043e\u043a")]
    makers = []
    for p in glob.glob(os.path.join(root, "ui", "*.py")):
        with open(p, encoding="utf-8") as f:
            text = f.read()
        if any(x in text for x in ("QDialogButtonBox.Ok", "QInputDialog.get", "QMessageBox.information", "QMessageBox.warning")):
            makers.append(os.path.basename(p))
    return words, [m for m in makers if m != "ok_box.py"]


@S.case("log", "point 10: the narrow log says what was done in few words, the hover the whole line", (["Haste", "Haste", True]))
def _():
    from wp.app import fight_text
    s, w, p = wizard()
    p.rows_of[spid(s, "Haste")]["cast"].click()
    nsk.settle(2)
    line = s.fight_lines()[-1]
    short, whole = fight_text.brief(w.tr, line, "ru", s.character), fight_text.title(w.tr, line, "ru", s.character)
    lines = w.blocks["resources"].log.lines if hasattr(w.blocks["resources"], "log") else None
    return [short, lines.rows[0][1] if lines is not None else short, len(whole) > 3 * len(short)]


@S.case("page-buttons", "package 96 (the random mouse): the buttons of the former page still work on the new one: 'Change' of the editor mode opens, nothing falls",
        (True, []))
def _():
    s, w, p = wizard()
    s.set_editor_mode(True)
    nsk.settle(2)
    said = []
    for key in list(p.buttons):
        try:
            p.press(key)
        except (AttributeError, TypeError) as e:
            said.append((key, str(e)))
    s.set_editor_mode(False)
    return any(k.startswith("edit") for k in p.buttons), said


if __name__ == "__main__":
    assert nk
    sys.exit(S.run())

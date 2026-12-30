"""Package 100 (queue task 80, C): the pages "Drives" (all types, the strip 0-5, a press goes to the level) and "Narrative" (one list with
headings). The drawing: ergo/ux11_drives.html. ASCII only.
Run: python Wp_claude/tests/ui/test_p100_life.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _ns_kit as nsk  # noqa: E402
from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

from wp.ui import ns_card as nc  # noqa: E402

S = Suite("test_p100_life")
KEPT = []
GROWTH, KNOW = "type:growth", "type:knowledge"


def page(tab, comfort=0, editor=False, make=()):
    """The page of a hero without records; make = ((command, params), ...) are done first."""
    if not KEPT:
        s, w = nsk.window("full_ranger")
        KEPT.extend((s, w, replace(s.character, drives=(), quests=(), courts=(), stories=(), quirks=(), lenses=())))
    s, w, start = KEPT
    s.character = replace(start, comfort_current=comfort)
    for command, params in make:
        assert s.dispatch(command, **params).ok, command
    s.set_editor_mode(editor)
    p = w.blocks["tabs"].tab_page(tab)
    p.unfolded = set()
    w.blocks["tabs"].select(tab)
    w.character_changed()
    nsk.settle(2)
    return s, w, p


def state(s, i=0):
    return s.character.drives[i].level, s.character.comfort_current


@S.case("ten", "a hero without drives shows ten rows at 0 without the editor mode, the points and the comfort", (10, {0}, 0, True))
def _():
    s, w, p = page("drives", 7)
    rows = [k for k in p.kept if k.startswith("type:")]
    return len(rows), {p.kept[k]["levels"].now for k in rows}, len(s.character.drives), not s.editor_mode


@S.case("press", "0 to 2 with 6 comfort: level 2, comfort 0; ONE undo gives both back", ((2, 0), 0, 6))
def _():
    s, _w, p = page("drives", 6)
    p.kept[GROWTH]["levels"].parts[2].click()
    got = state(s)
    s.undo()
    return got, len(s.character.drives), s.character.comfort_current


@S.case("grey", "with 5 comfort the digit 2 is grey with the price in its hover, 1 is not; a press spends nothing", (True, False, True, 5, 0))
def _():
    s, w, p = page("drives", 5)
    parts = p.kept[GROWTH]["levels"].parts
    tip = parts[2].toolTip() == w.tr("ns.drive.short", n=6, have=5)
    parts[2].click()
    return parts[1].isEnabled(), parts[2].isEnabled(), tip, s.character.comfort_current, len(s.character.drives)


@S.case("same", "a press on the level the hero has does nothing (no line of the log) and it stays marked", ((2, 9), True, 0))
def _():
    s, _w, p = page("drives", 9, make=[("add_drive", {"dtype": "growth", "level": 2})])
    was = s.character.log_seq
    p.kept[GROWTH]["levels"].parts[2].click()
    return state(s), p.kept[GROWTH]["levels"].parts[2].isChecked(), s.character.log_seq - was


@S.case("editor", "the editor mode costs nothing", (5, 0))
def _():
    s, _w, p = page("drives", 0, editor=True)
    p.kept[GROWTH]["levels"].parts[5].click()
    got = state(s)
    s.set_editor_mode(False)
    return got


@S.case("keys", "the arrows of the keyboard move over the digits and spend nothing", 0)
def _():
    s, _w, p = page("drives", 9)
    parts = p.kept[GROWTH]["levels"].parts
    parts[0].setFocus()
    QTest.keyClick(parts[0], Qt.Key_Right)
    return len(s.character.drives)


@S.case("words", "the first missing thing wins: the taboo, the quest, taken, obsessed", ["", "taboo", "", "quest", "taken", "obsessed"])
def _():
    out = []
    for level, principle, quest in ((1, "", "none"), (4, "", "none"), (3, "x", "none"), (4, "x", "none"), (5, "x", "taken"), (5, "x", "closed")):
        s, w, p = page("drives", make=[("add_drive", {"dtype": "growth", "level": level, "principle": principle})])
        s.dispatch("set_drive_quest", did=s.character.drives[0].did, state=quest)
        w.character_changed()
        said = p.kept[GROWTH]["word"].full
        out.append(next((k for k in ("taboo", "quest", "taken", "obsessed") if w.tr("ns.drive.word." + k) == said), said))
    return out


@S.case("taboo", "the taboo is kept at Enter and when the focus leaves, also for a type without a record", ("never", "ever", "first", 0))
def _():
    s, _w, p = page("drives", make=[("add_drive", {"dtype": "growth", "level": 2})])
    p.kept[GROWTH]["name"].click()
    p.kept[GROWTH]["taboo"].setText("never")
    QTest.keyClick(p.kept[GROWTH]["taboo"], Qt.Key_Return)
    one = s.character.drives[0].principle
    p.kept[GROWTH]["taboo"].setText("ever")
    p.kept[GROWTH]["taboo"].editingFinished.emit()
    nsk.settle(3)
    two = s.character.drives[0].principle
    p.kept[KNOW]["name"].click()
    p.kept[KNOW]["taboo"].setText("first")
    QTest.keyClick(p.kept[KNOW]["taboo"], Qt.Key_Return)
    d = next(d for d in s.character.drives if d.dtype == "knowledge")
    return one, two, d.principle, d.level


@S.case("other", "words left in a field do not go to another hero", "")
def _():
    s, _w, p = page("drives", make=[("add_drive", {"dtype": "growth", "level": 2})])
    p.kept[GROWTH]["name"].click()
    name = s.name
    p.kept[GROWTH]["taboo"].setText("mine")
    p.kept[GROWTH]["taboo"].editingFinished.emit()
    s.name = name + "2"
    nsk.settle(3)
    s.name = name
    return s.character.drives[0].principle


@S.case("one", "one row is unfolded at a time", (False, True))
def _():
    _s, _w, p = page("drives")
    p.kept[GROWTH]["name"].click()
    p.kept[KNOW]["name"].click()
    return "taboo" in p.kept[GROWTH], "taboo" in p.kept[KNOW]


@S.case("quest", "one main button by the state; it takes the words with it: one undo; after closing the comfort is ticked by hand",
        (("find", "taken"), "none", "closed", True, ("", "none", False)))
def _():
    s, _w, p = page("drives", make=[("add_drive", {"dtype": "growth", "level": 3, "principle": "x"})])
    drive = lambda: s.character.drives[0]     # noqa: E731
    p.kept[GROWTH]["name"].click()
    p.kept[GROWTH]["quest"].setText("find")
    p.kept[GROWTH]["take"].click()
    first = drive().quest, drive().quest_state
    s.undo()
    back = drive().quest_state
    s.redo()
    p.block.win.character_changed()
    p.kept[GROWTH]["close"].click()
    closed = drive().quest_state
    p.kept[GROWTH]["got"].click()
    got = drive().comfort_received
    p.kept[GROWTH]["again"].click()
    return first, back, closed, got, (drive().quest, drive().quest_state, drive().comfort_received)


@S.case("own", "an own drive: made without the editor mode, stands after the types, is deleted in its row", (True, 11, 0))
def _():
    s, w, p = page("drives")
    p.low_buttons["own"].click()
    w.card.fields["name"].setText("Revenge")
    w.card.buttons["save"].click()
    key = "own:" + s.character.drives[0].did
    rows = [k for k in p.kept if ":" in k]
    last, many = rows[-1] == key, len(rows)
    p.kept[key]["delete"].click()
    return last, many, len(s.character.drives)


@S.case("old", "an old hero: two records of one type and an own drive are all there, unchanged", (["type:growth", "own:growth_2", "own:terror"], True))
def _():
    s, _w, p = page("drives", make=[("add_drive", {"dtype": "growth", "level": 1}), ("add_drive", {"dtype": "growth", "level": 3}), ("add_drive", {"name": "Terror", "level": 5})])
    was = s.character.drives
    p.block.win.character_changed()
    return [r.key for r in p.drives.values() if r.did], s.character.drives == was


@S.case("both", "a quest of a drive closed in Narrative is closed in Drives and leaves the list, no 'Closed' row; undo brings it back (package 102, C3)", ("closed", True, True, "taken"))
def _():
    s, _w, p = page("narrative", make=[("add_drive", {"dtype": "growth", "level": 3}), ("set_drive_quest", {"did": "growth", "quest": "find", "state": "taken"})])
    p.kept["drive:growth"]["close"].click()
    now, folded = s.character.drives[0].quest_state, "drive:growth" not in p.kept
    none = "closed" not in p.kept
    s.undo()
    return now, folded, none, s.character.drives[0].quest_state


@S.case("under", "package 102, C3: the description of a quest and of a lens stands under its name and is written there", ("was", "new", "far"))
def _():
    s, _w, p = page("narrative", make=[("add_note", {"kind": "quest", "name": "Q", "text": "was"}), ("add_note", {"kind": "lens", "name": "L", "max": 3})])
    q, x = s.character.quests[0], s.character.lenses[0]
    first = p.kept[q.qid]["text"].text()
    for key, words in ((q.qid, "new"), (x.lid, "far")):
        f = p.kept[key]["text"]
        f.setText(words)
        f.returnPressed.emit()
        nsk.settle(2)
    return first, s.character.quests[0].text, s.character.lenses[0].text


@S.case("lens", "a lens stops at 0 and at X: that arrow is grey", ((3, True, False), (0, False, True)))
def _():
    s, w, p = page("narrative", make=[("add_note", {"kind": "lens", "name": "L", "max": 3})])
    lid, out = s.character.lenses[0].lid, []
    for side, times in (("plus", 2), ("minus", 3)):
        for _i in range(times):
            getattr(p.kept[lid]["count"], side).click()
        c = p.kept[lid]["count"]
        out.append((s.character.lenses[0].value, c.minus.isEnabled(), c.plus.isEnabled()))
    return tuple(out)


@S.case("court", "the level and the tier of a court by their arrows, never under 0", (2, 0, False))
def _():
    s, _w, p = page("narrative", make=[("add_note", {"kind": "court", "name": "Skull", "level": 1})])
    cid = s.character.courts[0].cid
    p.kept[cid]["level"].plus.click()
    return s.character.courts[0].level, s.character.courts[0].tier, p.kept[cid]["tier"].minus.isEnabled()


@S.case("add", "every heading adds its kind in a small card; without a name it stays open", (True, [1, 1, 1, 1, 1], 7, 4, "me"))
def _():
    s, w, p = page("narrative")
    p.kept["head:quest"]["add"].click()
    w.card.buttons["save"].click()
    stays = isinstance(w.card, nc.Card) and not w.card.closed and not s.character.quests
    for kind in p.ORDER:
        p.kept["head:" + kind]["add"].click()
        w.card.fields["name"].setText("N")
        if kind == "quest":
            w.card.fields["giver"].setText("me")
        for key, n in (("max", 7), ("level", 4)):
            if key in w.card.numbers:
                w.card.numbers[key].setValue(n)
        w.card.buttons["save"].click()
    ch = s.character
    return stays, [len(x) for x in (ch.quests, ch.lenses, ch.courts, ch.quirks, ch.stories)], ch.lenses[0].max, ch.courts[0].level, ch.quests[0].giver


@S.case("fold", "a folded heading is remembered with the hero", (True, False, ["story"]))
def _():
    s, w, p = page("narrative", make=[("add_note", {"kind": "story", "name": "S"})])
    sid = s.character.stories[0].stid
    there = sid in p.kept
    p.kept["head:story"]["name"].click()
    w.character_changed()
    return there, sid in p.kept, list(s.character.char_settings["screen_narrative_folded"])


@S.case("text", "the text, Edit, Card and the red Delete stand in the unfolded row; a quirk burns and comes back", ("new", 0, [True, False]))
def _():
    s, w, p = page("narrative", make=[("add_note", {"kind": "story", "name": "S", "text": "old"}), ("add_note", {"kind": "quirk", "name": "K"})])
    sid, kid, burned = s.character.stories[0].stid, s.character.quirks[-1].kid, []
    p.kept[sid]["name"].click()
    p.kept[sid]["write"].click()
    w.card.fields["text"].setText("new")
    w.card.buttons["save"].click()
    text = s.character.stories[0].text
    assert "card" in p.kept[sid]
    p.kept[sid]["remove"].click()
    for _i in range(2):
        p.kept[kid]["close"].click()
        burned.append(s.character.quirks[-1].burned)
    return text, len(s.character.stories), burned


@S.case("wide", "nothing runs sideways and no word lies on the strip, at 1366 and at the scale of 125 %", [])
def _():
    out, make = [], [("add_drive", {"dtype": "growth", "level": 4}), ("add_note", {"kind": "court", "name": "Skull " * 6, "note": "n " * 60}),
                     ("add_note", {"kind": "lens", "name": "L " * 40, "max": 10000}), ("add_note", {"kind": "quest", "name": "Q " * 60, "giver": "g"})]
    for scale in (1.0, 1.25):
        s, w = nsk.window("empty", scale=scale)
        for command, params in make:
            assert s.dispatch(command, **params).ok, command
        for tab in ("drives", "narrative"):
            w.blocks["tabs"].select(tab)
            w.character_changed()
            nsk.settle(3)
            p = w.blocks["tabs"].pages[tab]
            if p.area.widget().width() > p.area.viewport().width() or p.area.widget().minimumSizeHint().width() > p.area.viewport().width():
                out.append((tab, scale))
            if tab == "drives":
                a, b = p.kept[GROWTH]["levels"], p.kept[GROWTH]["word"]
                if b.x() < a.x() + a.width() or b.cut():
                    out.append(("word", scale))
    return out


if __name__ == "__main__":
    sys.exit(S.run())

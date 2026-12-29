"""Package 96.1: Lite as small parts at the edges of the screen (wp/ui/lite_corner.py): the places of the drawing at 1366x768, under 10 % of
the screen, every press the command of the full window, one card at a time, the window with the tabs closed only by its cross, its button or
its key, the clicks through, the places per monitor, the two arrangements, a changed lite profile that keeps its panels. By hand: 1366 - 248 =
1118 is the right edge of the parts. ASCII only. Run: python Wp_claude/tests/ui/test_p96_lite.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
os.environ.setdefault("WP_SCREEN", "new")
os.environ["WP_LITE"] = "corners"
import _ns_kit as nsk  # noqa: E402
from _p75_kit import drag, press_key  # noqa: E402
from _p96_kit import SCREEN, apart, click, lite, rects  # noqa: E402
from _runner import Suite  # noqa: E402
from PySide6.QtCore import QPoint, QRect, Qt  # noqa: E402

from wp.app import creature_view as cv  # noqa: E402
from wp.app import lite_data as ld  # noqa: E402
from wp.app import roll_read as rr  # noqa: E402
from wp.core.effects import Status  # noqa: E402
from wp.ui import lite_pick  # noqa: E402
from wp.ui import ns_kit as nk  # noqa: E402

S = Suite("test_p96_lite")


@S.case("places", "1366x768: the resources at 8, 8 in one row; the actions end at 1118; at least 8 px between the two; the AC and the saves at the lower "
        "right, the keys and over them the creatures at the lower left; nothing over anything; under 10 % of the screen",
        ((8, 8), 1118, True, (1118, 760), (8, 760), True, [], True))
def _():
    _s, _w, m = lite()
    r = rects(m.lite)
    return ((r["resources"].x(), r["resources"].y()), r["actions"].right() + 1, r["actions"].x() - r["resources"].right() - 1 >= 8,
            (r["defense"].right() + 1, r["defense"].bottom() + 1), (r["keys"].x(), r["keys"].bottom() + 1), r["beasts"].bottom() < r["keys"].y(),
            apart(m.lite), m.lite.covered() < 0.10)


@S.case("resource", "an arrow = one point and one undo; a press on the name = the card: 3, 'Damage' -> HP minus 3; the card closes", (9, 10, 7, True))
def _():
    s, w, m = lite()
    hp = m.lite.parts["resources"].items["hp"]
    first = s.character.hp_current
    hp.minus.click()
    nsk.settle(2)
    one = 10 - (first - s.character.hp_current)
    s.undo()
    nsk.settle(2)
    back = 10 - (first - s.character.hp_current)
    m.lite.parts["resources"].items["hp"].head.press()
    card = w.card
    card.fields["amount"].setText("3")
    card.buttons["less"].click()
    nsk.settle(2)
    return one, back, 10 - (first - s.character.hp_current), w.card is None


@S.case("one-card", "one small card at a time: the AC (3 x 3) goes when the card of a save comes; its button throws", (9, True, True, True))
def _():
    s, w, m = lite()
    d = m.lite.parts["defense"]
    ac = d.ac_card()
    cells = len([k for k in ac.buttons if k.startswith("ac:")])
    click(d.saves["will"], Qt.RightButton)
    will = w.card
    will.buttons["throw"].click()
    nsk.settle(2)
    return cells, ac.closed, will is not ac, "1d20" in w.clipboard.said


@S.case("save", "a press on a save throws and Lite says it; the number that was read stands in the button and in the message", (True, True, True))
def _():
    s, w, m = lite()
    d = m.lite.parts["defense"]
    d.saves["ref"].click()
    nsk.settle(2)
    said = w.tr("number.ref") in m.lite.message.text() and "1d20" in w.clipboard.said
    s.settings("settings_set", key="roll_read", value=True)
    s.settings("settings_set", key="roll_target", value="roll20")
    rr.of(s).marks[("ref",)] = rr.Mark((rr.Strike("12 + 3 = 15", 15),))
    m.lite.say("15")
    w.character_changed()
    m.lite.refresh_all()
    tail = m.lite.parts["defense"].saves["ref"].tail
    shown = "message" in rects(m.lite)
    s.settings("settings_set", key="roll_read", value=False)
    s.settings("settings_set", key="roll_target", value="copy")
    return said, tail.endswith("= 15"), shown


@S.case("round", "a square spends an action; 'Round 1' = the zero initiative: round 2; the right button = the end of the fight; outside a fight 'Start the fight'",
        (2, 2, True, True, True))
def _():
    s, w, m = lite()
    a = m.lite.parts["actions"]
    a.squares[0].click()
    nsk.settle(2)
    left = sum(1 for _n, spent in s.view("combat")["action_squares"] if not spent)
    a.buttons["round"].click()
    nsk.settle(2)
    n = s.view("combat")["round"]
    click(a.buttons["round"], Qt.RightButton)
    w.card.buttons["end"].click()
    nsk.settle(2)
    over = not s.view("combat")["in_combat"]
    start = "start" in a.buttons
    a.buttons["start"].click()
    nsk.settle(2)
    return left, n, over, start, s.view("combat")["in_combat"]


@S.case("morale", "morale and pain with their arrows: the same commands as in the header", (1, 1))
def _():
    s, _w, m = lite()
    a = m.lite.parts["actions"]
    scale, pain = s.view("combat")["morale"]["scale"], int(a.steps["pain"].value.text())
    a.steps["morale"].plus.click()
    nsk.settle(2)
    a.steps["pain"].plus.click()
    nsk.settle(2)
    return s.view("combat")["morale"]["scale"] - scale, int(a.steps["pain"].value.text()) - pain


@S.case("rest", "'The rest': all the tabs of the full window; a card opened and closed inside it does not close it (point 6); it is closed by the cross, by the button and by the "
        "key; the tab of last time is there again", (True, True, True, False, True, False, True, False, "summons"))
def _():
    s, w, m = lite()
    lt = m.lite
    lt.parts["menu"].buttons["rest"].click()
    nsk.settle(2)
    tabs = lt.engine["tabs"]
    every = set(tabs.open_tabs()) >= {"skills", "summons", "class", "training", "downtime", "journal", "doll"}
    opened = lt.rest_open and lt.plates["corner:rest"].isVisible()
    tabs.select("summons")
    lt.parts["resources"].items["hp"].head.press()
    w.card.close()
    nsk.settle(2)
    stays = lt.rest_open
    lt.parts["rest"].cross.click()
    a = lt.rest_open
    lt.parts["menu"].buttons["rest"].click()
    b = lt.rest_open
    lt.parts["menu"].buttons["rest"].click()
    c = lt.rest_open
    press_key(m, "Ctrl+Alt+B")
    d = lt.rest_open
    press_key(m, "Ctrl+Alt+B")
    return every, opened, stays, a, b, c, d, lt.rest_open, tabs.tab


@S.case("targets", "point 6: the list of the targets of a spell in 'The rest' leaves the window open, after a press beside it and after a cast", (True, True, True))
def _():
    from wp.app import ui_data
    from wp.ui import cast_ui
    s, w, m = lite("clementine")
    assert s.dispatch("catalog_add", **ui_data.take_params(s, "spells", "mage_armor")).ok
    found = cv.templates(s, called=False)
    assert s.dispatch("summon_from_template", entry=found[0][0]).ok
    lt = m.lite
    lt.show_kind("spells")
    spid = next(x.spid for x in s.character.spells if x.name == "Mage Armor")
    page = lt.engine["tabs"].pages["spells"]
    cast_ui.others(w, page.block.run, spid, page.rows_of[spid]["other"])
    there = w.card is not None and not w.card.closed
    w.card.close()
    first = lt.rest_open
    cast_ui.others(w, page.block.run, spid, page.rows_of[spid]["other"])
    w.card.buttons["other"].click()
    nsk.settle(2)
    return there, first, lt.rest_open


@S.case("beast", "point 4: the card of a creature: its attack is thrown from it and it stays; 'On it' shows a status, its card takes it off; the HP by an arrow",
        (True, True, True, 1))
def _():
    s, w, m = lite()
    lt = m.lite
    cid = cv.listed(s)[0]["head"]["id"]
    lt.parts["beasts"].cell(cid).press()
    card = w.card
    card.buttons["hit:0"].click()
    nsk.settle(2)
    thrown = "1d20" in w.clipboard.said and w.card is card and not card.closed
    assert s.dispatch("creature_add_status", cid=cid, status=Status("x", "Bless")).ok
    lt.parts["beasts"].cell(cid).press()
    sid = cv.card(s, cid)["statuses"][0]["id"]
    seen = "status:" + sid in w.card.buttons
    w.card.buttons["status:" + sid].click()
    w.card.buttons["drop"].click()
    nsk.settle(2)
    gone = not cv.card(s, cid)["statuses"]
    hp = cv.card(s, cid)["head"]["hp"]
    lt.parts["beasts"].cell(cid).press()
    w.card.buttons["creature_damage"].click()
    nsk.settle(2)
    return thrown, seen, gone, hp - cv.card(s, cid)["head"]["hp"]


@S.case("through", "'Through' = its button and its key: the plates get paler (62 -> 35 %), the mark stands on the button, the keys work on; again = back",
        (True, True, True, True, False))
def _():
    s, w, m = lite()
    lt = m.lite

    def ground():
        r = rects(lt)["keys"]
        return lt.grab().toImage().pixelColor(r.x() + 3, r.center().y()).alphaF()
    was = ground()
    lt.parts["menu"].buttons["through"].click()
    nsk.settle(2)
    on, pale = m.passing, ground()
    mark = lt.parts["menu"].buttons["through"].property("chosen") is True
    keys = press_key(m, "Ctrl+Alt+B")
    lt.open_rest(False)
    press_key(m, "Ctrl+Alt+O")
    return on, abs(was - 0.62) < 0.03 and abs(pale - 0.35) < 0.03, mark, keys, m.passing


@S.case("mask", "between the parts everything belongs to the game: also between two buttons of a row", (True, False, False))
def _():
    _s, _w, m = lite()
    mask, r = m.lite.mask(), rects(m.lite)["menu"]
    b = m.lite.parts["menu"].buttons["rest"]
    return mask.contains(QPoint(r.x() + 10, r.y() + 10)), mask.contains(QPoint(r.x() + b.width() + 3, r.y() + 10)), mask.contains(QPoint(600, 400))


@S.case("move", "the editor mode: a part is dragged by its head and sticks to the edge; its place is kept for this monitor alone; the other arrangement does not know it; "
        "'Put back' = the place of the program", (True, True, False, True))
def _():
    s, _w, m = lite()
    lt = m.lite
    s.set_editor_mode(True)
    nsk.settle(2)
    plate = lt.plates["corner:keys"]
    drag(plate.head, 300, -200)
    moved = rects(lt)["keys"].topLeft()
    s.set_editor_mode(False)
    nsk.settle(2)
    stays = rects(lt)["keys"].x() == moved.x() and moved.x() > 250
    lt.fixed = QRect(0, 0, 1920, 1009)
    lt.place()
    other = rects(lt)["keys"].x() == 8
    lt.fixed = QRect(0, 0, *SCREEN)
    s.settings("settings_set", key="lite_look", value="left")
    m.relook()
    nsk.settle(2)
    left = rects(m.lite)["keys"].x() == moved.x()              # the arrangement at the left has places of its own
    s.settings("settings_set", key="lite_look", value="")
    m.relook()
    s.settings("lite_place_reset")
    nsk.settle(2)
    return stays, other, left, rects(m.lite)["keys"].x() == 8


@S.case("look", "a lite profile the player never changed gets the corners, a changed one keeps its panels; the setting turns it at once and back, nothing is lost",
        (True, False, "panels", "corners", 2))
def _():
    s, w, m = lite()
    clean = ld.untouched(s)
    s.settings("lite_page_add", name="mine")
    touched = ld.untouched(s)
    s.settings("settings_set", key="lite_look", value="panels")
    m.relook()
    nsk.settle(2)
    first = m.lite.look
    pages = len([p for p in m.lite.pages() if p["name"] == "mine"]) + 1
    s.settings("settings_set", key="lite_look", value="corners")
    m.relook()
    nsk.settle(2)
    second = m.lite.look
    s.settings("lite_page_remove", pid=next(p["id"] for p in ld.pages(s) if p["name"] == "mine"))
    return clean, touched, first, second, pages


@S.case("auto", "the check of 29 December: a part moved by hand is no change of the panels: 'by itself' still means the corners; the look taken off for good: "
        "the former window is deleted and listens no more", (True, True, 0))
def _():
    s, w, m = lite()
    s.settings("lite_place", plate=m.lite.place_id("corner:keys"), rect=[300, 300, 100, 0])
    mine = ld.untouched(s)
    s.settings("lite_place", plate="combat/life", rect=[1, 1, 100, 0])
    other = not ld.untouched(s)
    s.settings("lite_place_reset")
    n = len(s._subscribers)
    for look in ("panels", "corners") * 3:
        s.settings("settings_set", key="lite_look", value=look)
        m.relook()
        nsk.settle(1)
    return mine, other, len(s._subscribers) - n


@S.case("wheel-goes", "a wheel opened by a press on its name goes when Lite is left or folded", (True, None, None))
def _():
    _s, w, m = lite()
    m.open_wheel("skills")
    there = w.radial is not None
    m.fold()
    first = w.radial
    m.fold()
    m.open_wheel("attacks")
    m.leave()
    return there, first, w.radial


@S.case("quick", "the cells of the quick panel stand behind the button of the menu", (True, True))
def _():
    _s, w, m = lite()
    ok = m.lite.show_kind("quick")
    return ok, w.card is not None


@S.case("key-table", "the key of 'The rest' stands in the table before Lite was ever entered", (True, False))
def _():
    from wp.app import key_table as kt
    s, _w, m = lite()
    m.leave()
    acts = kt.actions(s)
    return kt.REST in acts, any(a.startswith(kt.PAGE) for a in acts)


@S.case("leave", "back in the full window its own blocks answer again; ten times there and back: the same", (True, True))
def _():
    s, w, m = lite()
    inside = w.blocks is m.lite.engine.blocks
    for _i in range(10):
        m.leave()
        m.enter()
    m.leave()
    return inside, w.blocks is w.board.blocks


@S.case("empty", "a new empty hero: no class row, no creatures, no overload; HP and the actions are there", (False, False, False, True))
def _():
    _s, _w, m = lite("empty")
    r = rects(m.lite)
    return "class" in r, "beasts" in r, "overload:" in m.lite.parts["resources"].items, "hp" in m.lite.parts["resources"].items and "actions" in r


@S.case("class", "the class row of Lite: the same cells as on the main screen; an arrow of 'Overload' counts", (True, 1))
def _():
    s, w, m = lite("clementine")
    cells = [x for x in m.lite.parts["class"].grid.things]
    was = s.character.overload
    next(x for x in cells if hasattr(x, "plus")).plus.click()
    nsk.settle(2)
    return len(cells) >= 3 and all(isinstance(x, nk.Button) or hasattr(x, "plus") for x in cells), s.character.overload - was


@S.case("fold", "folded = the pill of before; unfolded = the parts", (("pill",), True))
def _():
    _s, _w, m = lite()
    m.fold()
    nsk.settle(2)
    pill = m.lite.shown()
    m.fold()
    nsk.settle(2)
    return pill, "resources" in rects(m.lite)


if __name__ == "__main__":
    assert lite_pick.QUIET == "corners"
    sys.exit(S.run())

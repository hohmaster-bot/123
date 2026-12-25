"""Package 75 D: the plates of Lite: the pages, the same commands as in the main window, the quick panel, the places in the editor
mode, everything in the design profile."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))

from _runner import Suite  # noqa: E402
from _p75_kit import SCREEN, click, drag, hp, lite, press_key, settle, shot  # noqa: E402

from PySide6.QtCore import QRect  # noqa: E402
from PySide6.QtWidgets import QLabel, QPushButton  # noqa: E402

S = Suite("test_p75f")


@S.case("fight-page", "F2: the name, six abilities, HP, balance, mana with the overload, the pools; the round and the squares; the "
        "statuses; the attacks and the AC (package 76); the quick panel; every number is at least 16 px, HP 20, a caption 12, a button 28 (package 87B: the rows of the statuses are the rows of the full window, 24: the switchable ones stand there now)",
        (("bar", "quick", "life", "fight", "statuses", "attacks", "defense"), 6, True, [16, 20, 12], 28, []))
def _():
    s, w, m = lite("fight")
    lt = m.lite
    life = lt.life
    rows = {r for r, x in life.rows.items() if x.isVisibleTo(lt)}
    fonts = [life.rows[r].value.font().pixelSize() for r in ("balance", "hp")] + [life.rows["hp"].label.font().pixelSize()]
    buttons = [b for p in lt.shown() for b in lt.plates[p].findChildren(QPushButton)
               if b.isVisible() and not b.objectName().startswith("status_")]
    cut = [x.text() for p in lt.shown() for x in lt.plates[p].findChildren(QLabel)
           if x.isVisible() and x.text() and not x.wordWrap() and x.width() < x.sizeHint().width() - 1]
    return (lt.shown(), len(life.stats.cells), {"hp", "balance", "spirit", "mana"} < rows and not life.account.isVisible(),
            fonts, min(b.height() for b in buttons), cut)


@S.case("pages", "F2, F3, F4 anywhere on the computer show Boj, Navyki, Kukla; the quick panel stays at the bottom of each; the bar "
        "with the pages does the same by a click", ([["attacks", "defense", "fight", "life", "statuses"], ["skills"], ["doll"],
                                                     ["skills"]], [True] * 4, "SkillsPage"))
def _():
    s, w, m = lite("pages")
    lt, got, low = m.lite, [], []

    def look():
        got.append(sorted(p for p in lt.shown() if p not in ("bar", "quick")))
        r = lt.placed["quick"]
        low.append("quick" in lt.shown() and SCREEN[1] - r.bottom() < 16 and
                   not any(r.intersects(lt.placed[p]) for p in lt.shown() if p != "quick"))
    for key in ("F2", "F3", "F4"):
        press_key(m, key)
        look()
        shot(lt, "lite_%s_dark" % {"F2": "combat", "F3": "skills", "F4": "doll"}[key])
    click(lt.bar.pages["skills"])
    look()
    return got, low, type(lt.plates["skills"].block.page).__name__


@S.case("same-commands", "\"Uron\" of Lite is the damage window of the main one, \"Lechenie\" the click on HP: the same commands, the "
        "same records of the journal, one undo each", (True, [["take_hit", "adjust_value"]] * 2, "EditPopup", 4))
def _():
    def play(tag, on):
        s, w, m = lite(tag, enter=on)
        block = m.lite.life if on else w.blocks["resources"]
        seen, run = [], s.dispatch
        s.dispatch = lambda c, **p: (seen.append(c), run(c, **p))[1]
        click(block.rows["hp"].button_widgets["take_damage"])
        dlg = block.dialog
        kind = type(dlg).__name__ == "DamageWindow"
        dlg.amount.setText("2")
        dlg.apply_button.click()
        dlg.done_button.click()
        if on:
            click(block.rows["hp"].button_widgets["heal"])
        else:
            block.open_editor("hp")
        heal = type(block.dialog).__name__
        block.apply_edit("hp", "+1")
        names = [c for c in seen if c in ("take_hit", "adjust_value")]
        s.undo()
        s.undo()
        return kind, names, heal, hp(s)
    a, b = play("same1", True), play("same2", False)
    return a[0], [a[1], b[1]], a[2], a[3]


@S.case("fight-buttons", "the squares, the round and Zero initiative run the commands of the combat block; the quick cell too",
        (["start_combat", "spend_actions", "tick"], 1))
def _():
    s, w, m = lite("buttons")
    seen, run = [], s.dispatch
    s.dispatch = lambda c, **p: (seen.append(c), run(c, **p))[1]
    f = m.lite.plates["fight"].block
    click(f.buttons["combat"])
    click(f.squares[0])
    left = sum(1 for _n, spent in s.view("combat")["action_squares"] if spent)
    click(f.buttons["zero"])
    return seen, left


@S.case("quick-panel", "the panel of Lite is the same widget with the same cells: a cell filled in the full window works here, its "
        "result stands in the message line of Lite", ("QuickPanel", True, True))
def _():
    from wp.app import quick_cells as qc
    s, w, m = lite("quick", enter=False)
    s.settings("profile_set", mode="classic", pid=s.profile("classic")["id"],
               quick_layout=[{"at": 0, "kind": qc.COMMAND, "id": "take_damage"}])
    m.enter()
    m.lite.fixed = QRect(0, 0, *SCREEN)
    m.lite.place()
    settle()
    panel = m.lite.plates["quick"].block.panel
    full = bool(panel.cells[0].cell)
    m.lite.activateWindow()
    settle()
    panel.key("1")
    return type(panel).__name__, full, m.lite.life.dialog is not None


ROW = 24


@S.case("list-height", "a command rebuilds the list of the statuses: its block keeps the height of the text (it fell to one line "
        "after \"Start combat\"), in the full window and in Lite", (True, True))
def _():
    s, w, m = lite("height", enter=False)
    b = w.blocks["statuses"]
    before = b.height()
    s.dispatch("start_combat")
    full = b.height() > before - ROW                    # package 87B: a full column gives a few px to the fight, never a row
    m.enter()
    settle()
    b = m.lite.plates["statuses"].block
    before = b.height()
    s.dispatch("end_combat")
    return full, b.height() == before


@S.case("sleep", "while Lite is on the blocks of the full window are not refreshed; back in it they show what happened", (0, True))
def _():
    s, w, m = lite("sleep")
    b = w.blocks["resources"]
    n = b.refreshed
    m.lite.life.run("adjust_value", resource="hp", delta=-1)
    asleep = b.refreshed - n
    m.leave()
    return asleep, b.rows["hp"].data["current"] == hp(s) == 3


@S.case("places", "outside the editor mode nothing moves; in it the head moves a plate and the corner resizes it, near the edge of the "
        "screen it sticks to it; the design profile keeps it, another start shows it there",
        (True, True, (600, 200), 0, 1366, 340, True))
def _():
    s, w, m = lite("places")
    lt = m.lite
    plate = lt.plates["fight"]
    before = plate.geometry()
    hidden = not plate.head.isVisible()
    drag(plate.head, 300, 100)
    locked = plate.geometry() == before and not lt.places()
    s.set_editor_mode(True)
    settle()
    x, y = plate.x(), plate.y()
    drag(plate.head, 600 - x, 200 - y)
    at = tuple(lt.places()["combat/fight"][:2])
    drag(plate.head, 10 - plate.x(), 0)
    left = lt.places()["combat/fight"][0]
    drag(plate.corner, 340 - plate.width(), 0)
    wide = lt.places()["combat/fight"][2]
    q = lt.plates["quick"]
    drag(q.head, SCREEN[0] - q.x() - q.width() - 9, 0)
    right = lt.places()["quick"][0] + lt.places()["quick"][2]
    shot(lt, "lite_editor_dark")
    s.set_editor_mode(False)
    m.leave()
    m.enter()
    return hidden, locked, at, left, right, wide, plate.geometry().getRect()[:3] == tuple(lt.places()["combat/fight"][:3])


@S.case("design", "the places, the pages and the scale of Lite are the design profile, the keys are the same for everybody: another character has its own, "
        "\"Load the profile of a character\" copies them", (True, {}, 100, True, 120))
def _():
    s, w, m = lite("design")
    s.settings("lite_place", plate="combat/life", rect=[500, 90, 300, 0])
    s.settings("lite_page_remove", pid="doll")
    s.settings("key_set", action="page:skills", key="F6")
    s.settings("profile_set", mode="lite", pid="default", scale=120)
    first = s.name
    live = m.lite.scale == 1.2
    m.leave()
    s.settings("design_copy", did=s.app.design, name="second")
    other = next(d["id"] for d in s.app.designs if d["name"] == "second")
    w.files.new_demo()
    s.settings("design_choose", did=other)
    s.settings("lite_place_reset")
    s.settings("profile_set", mode="lite", pid="default", scale=100)
    clean = (dict(s.profile("lite")["plates"]), s.profile("lite")["scale"])
    w.files.open_name(first)
    kept = s.profile("lite")
    return (live,) + clean + (tuple(kept["plates"]["combat/life"]) == (500, 90, 300, 0) and len(kept["pages"]) == 3, kept["scale"])


@S.case("small-and-light", "1366 x 728, the light theme, a fight with statuses: every plate inside the screen, no two over one another",
        (True, True))
def _():
    s, w, m = lite("light", theme="light")
    m.lite.plates["fight"].block.press("combat")
    settle()
    m.lite.place()
    lt = m.lite
    shot(lt, "lite_combat_light")
    rects = [lt.placed[p] for p in lt.shown()]
    clear = not any(a.intersects(b) for i, a in enumerate(rects) for b in rects[i + 1:])
    m.fold()
    shot(lt, "lite_pill_light")
    return all(QRect(0, 0, *SCREEN).contains(r) for r in rects), clear


sys.exit(S.run())

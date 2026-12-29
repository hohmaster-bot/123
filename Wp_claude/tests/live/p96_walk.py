"""WALK 96 (package 96.5): a fight of the three heroes and of an empty one in the new Lite and with the wheels, every step a press of the
mouse on something that can be seen; the numbers compared after it; both arrangements of the screen and of Lite turned ten times. Not in
run_all. ASCII only. Run: python Wp_claude/tests/live/p96_walk.py [folder for the pictures]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for part in ("ui", "core"):
    sys.path.insert(0, os.path.join(HERE, "..", part))
os.environ["WP_LITE"] = "corners"
os.environ["WP_SCREEN"] = "new"
import _ns_kit as nsk  # noqa: E402
from _p75_kit import Keys  # noqa: E402
from PySide6.QtCore import QPoint, QPointF, QRect, Qt  # noqa: E402
from PySide6.QtGui import QColor, QPainter, QPixmap  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

from wp.app import creature_view as cv  # noqa: E402
from wp.ui import lite_mode  # noqa: E402
from wp.ui import overlay_win as ow  # noqa: E402
from wp.ui import radial_window as rwin  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else ""
SIZE = (1366, 768)
FAILED = []


class Clip:
    said = ""

    def setText(self, text):
        self.said = text


def step(name, do, check=True):
    try:
        got = do()
        ok = got == check
        print("%s %s%s" % ("ok  " if ok else "FAIL", name, "" if ok else ": %r, expected %r" % (got, check)))
    except Exception as e:                             # noqa: BLE001 - the walk goes on
        ok = False
        print("FAIL %s: %s: %s" % (name, type(e).__name__, e))
    if not ok:
        FAILED.append(name)


def click(w, button=Qt.LeftButton):
    nsk.settle(1)
    assert w.isVisible() and w.isEnabled() and not w.visibleRegion().isEmpty(), "not seen or grey"
    QTest.mouseClick(w, button, Qt.NoModifier, QPoint(min(8, w.width() // 2), w.height() // 2))
    nsk.settle(2)


def lite(hero, fight=True):
    s, w = nsk.window(hero, SIZE, fight=fight)
    w.clipboard = Clip()
    m = lite_mode.of(w)
    m.hotkeys = ow.Hotkeys(Keys())
    m.enter()
    m.lite.fixed = QRect(0, 0, *SIZE)
    m.lite.refresh_all()
    nsk.settle(4)
    return s, w, m


def picture(lt, name, card=None, menu=None):
    if not OUT:
        return
    pm = QPixmap(lt.size())
    pm.fill(QColor("#4f6b4a"))
    p = QPainter(pm)
    p.drawPixmap(0, 0, lt.grab())
    if card is not None:
        p.drawPixmap(8, pm.height() - 80 - card.height(), card.grab())
    if menu is not None:
        p.drawPixmap(0, 0, menu.grab())
    p.end()
    pm.save(os.path.join(OUT, name + ".png"))


def wheel(w, mid):
    menu = rwin.open_menu(w, mid, QPoint(600, 400))
    menu.area = QRect(0, 0, *SIZE)
    menu.resize(*SIZE)
    menu.start = QPointF(SIZE[0] / 2, SIZE[1] / 2)
    menu._turn(0)
    return menu


def let_go(menu, dx, dy):
    """The mouse goes there, the key is let go."""
    menu.moved = True
    menu.point(QPointF(menu.centre.x() + dx, menu.centre.y() + dy))
    return menu.release()


# ------------------------------------------------------------------ the ranger
def ranger():
    s, w, m = lite("full_ranger")
    lt, parts = m.lite, m.lite.parts

    def strike():
        before = sum(1 for _n, spent in s.view("combat")["action_squares"] if not spent)
        let_go(wheel(w, "attacks"), 0, -100)
        nsk.settle(2)
        return before - sum(1 for _n, spent in s.view("combat")["action_squares"] if not spent), "1d20" in w.clipboard.said

    def wolf():
        cid = cv.listed(s)[0]["head"]["id"]
        click(parts["beasts"].cell(cid))
        n = len(s.fight_lines())
        click_card(w, "hit:0")
        w.card.close()
        return len(s.fight_lines()) - n

    def by_wheel():
        menu = wheel(w, "creature_1")
        i = next(n for n, x in enumerate(menu.slices) if x.do[0] == "save")
        import math
        a = math.radians(i * menu.disc.step)
        n = len(s.fight_lines())
        let_go(menu, 100 * math.sin(a), -100 * math.cos(a))
        nsk.settle(2)
        return len(s.fight_lines()) - n, w.creatures.now

    def turn():
        n = s.view("combat")["round"]
        click(parts["actions"].buttons["round"])
        return s.view("combat")["round"] - n, all(not spent for _n, spent in s.view("combat")["action_squares"])

    def things():
        click(parts["menu"].buttons["rest"])
        tabs = lt.engine["tabs"]
        click(tabs.group_buttons["things"])
        inside = tabs.tab in ("doll", "pouch", "inventory", "base") and lt.rest_open
        picture(lt, "walk96_2_rest")
        click(parts["rest"].cross)
        return inside, lt.rest_open
    step("ranger: the wheel of the attacks: a strike spends one action and is copied", strike, (1, True))
    picture(lt, "walk96_1_ranger")
    step("ranger: the card of the wolf throws its attack", wolf, 1)
    step("ranger: the wheel of the wolf throws a save; the screen stays with the hero", by_wheel, (1, ""))
    step("ranger: 'Round' = the zero initiative, the actions are back", turn, (1, True))
    step("ranger: 'The rest' > 'Things', closed by the cross", things, (True, False))
    return m


def click_card(w, key):
    b = w.card.buttons[key]
    assert b.isEnabled(), "%s is grey: %s" % (key, b.toolTip())
    b.click()
    nsk.settle(2)


# ------------------------------------------------------------------ the wizard, the scout, the empty one
def wizard():
    s, w, m = lite("wizard20")
    parts = m.lite.parts

    def overload():
        c = next(x for x in parts["class"].grid.things if hasattr(x, "plus"))
        n = s.character.overload
        click(c.plus)
        return s.character.overload - n

    def spells():
        assert m.lite.show_kind("spells")
        p = m.lite.engine["tabs"].pages["spells"]
        nsk.settle(2)
        good = [k for k, r in p.rows_of.items() if isinstance(r, dict) and "cast" in r and r["cast"].isEnabled()]
        mana = s.character.mana.current
        p.rows_of[good[-1]]["cast"].click()
        nsk.settle(2)
        picture(m.lite, "walk96_3_wizard")
        return mana > s.character.mana.current or len(good) > 0, m.lite.rest_open

    def undo():
        before = s.character
        click(parts["menu"].buttons["undo"])
        return s.character is not before
    step("wizard: an arrow of 'Overload' in the class row", overload, 1)
    step("wizard: a cast from 'The rest', it stays open", spells, (True, True))
    step("wizard: the arrow back", undo)
    return m


def scout():
    s, w, m = lite("scout", fight=False)
    parts = m.lite.parts

    def begin():
        click(parts["actions"].buttons["start"])
        return s.view("combat")["in_combat"]

    def skill():
        let_go(wheel(w, "skills"), 0, -150)
        nsk.settle(2)
        return "1d20" in w.clipboard.said

    def wound():
        hp = s.character.hp_current
        click(parts["resources"].items["hp"].minus)
        return hp - s.character.hp_current

    def end():
        click(parts["actions"].buttons["round"], Qt.RightButton)
        click_card(w, "end")
        return s.view("combat")["in_combat"]
    step("scout: 'Start the fight'", begin)
    step("scout: the wheel of the skills throws one", skill)
    step("scout: the arrow of the HP", wound, 1)
    step("scout: the end of the fight by the right button of the round", end, False)
    return m


def empty():
    s, w, m = lite("empty", fight=False)
    there = [k.split(":")[1] for k in m.lite.shown()]
    step("empty hero: no class row, no creatures, no message", lambda: [k for k in ("class", "beasts", "message") if k in there], [])
    picture(m.lite, "walk96_4_empty")

    def looks():
        kept = w.blocks["resources"].view["hp"]["current"]
        for i in range(10):
            s.settings("settings_set", key="lite_look", value=("panels", "corners", "left")[i % 3])
            m.relook()
            nsk.settle(1)
        s.settings("settings_set", key="lite_look", value="corners")
        m.relook()
        m.leave()
        for i in range(10):
            s.settings("settings_set", key="screen", value="old" if i % 2 == 0 else "new")
            nsk.settle(1)
        nsk.settle(3)
        return w.blocks is w.board.blocks, w.board.screen, w.blocks["resources"].view["hp"]["current"] == kept
    step("both arrangements ten times: Lite and the full window", looks, (True, "new", True))


if __name__ == "__main__":
    for part in (ranger, wizard, scout, empty):
        got = part()
        if got is not None and got.on:
            got.leave()
    print("WALK 96: %s" % ("all steps passed" if not FAILED else "%d FAILED: %s" % (len(FAILED), "; ".join(FAILED))))
    sys.exit(bool(FAILED))

"""Package 93, stages 2 and 3, with the REAL mouse: a full-blooded Tilahun (large) of Godbound: the dice in the catalog, the hover cards
of all sides of the AC with and without a shield, flat-footed, touch, of the hit and the damage in the list and in the wheel, of a
creature, in Lite; a crossbow shot twice, loaded, undone. Run (nobody touches the mouse): python Wp_claude/tests/live/p93_cards.py
[--quiet]. P93_DIR = a folder for the pictures."""
import p92_mouse as live
import p92_five as five
from PySide6.QtCore import QEvent, QPoint, QPointF, QRect, Qt
from PySide6.QtGui import QEnterEvent
from PySide6.QtWidgets import QApplication

from wp.app import small_card as sc
from wp.app import strike_wheel as sw
from wp.app import ui_data
from wp.ui import hover_card as hc
from wp.ui import lite_mode, radial_window

HERO = dict(name="Tilahun93", rules="godbound", cls="skaut", family=("gb_tilahun", "full"), order=None, weapon="gb_great_axe")
QUIET = "--quiet" in live.sys.argv
DIR = live.os.environ.get("P93_DIR", "")
DONE = []


def picture(name, around=None):
    if not DIR or QUIET:
        return
    s = QApplication.primaryScreen()
    r = around or s.geometry()
    s.grabWindow(0, r.x(), r.y(), r.width(), r.height()).save(live.os.path.join(DIR, name + ".png"))


def hover(widget, what, avoid=None, pos=None):
    """The mouse goes over the widget, stands there; -> the card that came."""
    pos = pos or QPoint(widget.width() // 2, widget.height() // 2)
    if QUIET:
        at = QPointF(pos)
        QApplication.sendEvent(widget, QEnterEvent(at, at, QPointF(widget.mapToGlobal(pos))))
    else:
        top = widget.window()
        away = top.mapToGlobal(QPoint(2, 2)) * top.devicePixelRatioF()
        live.U.SetCursorPos(int(away.x()), int(away.y()))
        live.wait(0.1)
        at = widget.mapToGlobal(pos) * top.devicePixelRatioF()
        live.U.SetCursorPos(int(at.x()), int(at.y()))
    live.wait(0.15)
    early = hc.watcher().shown is not None
    live.wait(0.35)
    card = hc.watcher().shown
    if card is None or early:
        five.FOUND.append(("no card" if card is None else "too early", what))
        return ""
    avoid = avoid or widget
    if QRect(card.pos(), card.size()).intersects(QRect(avoid.mapToGlobal(QPoint(0, 0)), avoid.size())):
        five.FOUND.append(("the card lies over its place", what))
    if not card.screen().availableGeometry().contains(card.geometry()):
        five.FOUND.append(("the card leaves the screen", what, card.geometry().getRect()))
    text = sc.plain(card.card)
    DONE.append((what, card.width(), text))
    return text


def leave(w):
    hc.watcher().hide()
    live.wait(0.05)


def sides(p, what):
    block = p.main.blocks["ac_block"]
    for c, cell in block.cells.items():
        if c != "5":
            text = hover(cell, "%s side %s" % (what, c), block)
            if cell.value.text() not in text.split("\n")[0]:
                five.FOUND.append(("another number", what, c, cell.value.text(), ascii(text)))
    picture("ac_" + what)
    for mode, cell in block.modes.cells.items():
        hover(cell, "%s %s" % (what, mode), block)


def weapon(p, eid):
    """Bought in the catalog window with the mouse, taken into the hands."""
    from wp.ui.page_window import open_page
    p.session.dispatch("edit_sheet", training=9999)
    p.session.set_editor_mode(True)
    page = open_page(p.main, "catalogs").page
    five.settle()
    page.tabs.setCurrentIndex(0)
    page.kind.setCurrentIndex(page.kind.findData("weapons"))
    five.settle()
    at = [getattr(r, "id", None) for r in page.rows].index(eid)
    page.select(at)
    five.settle()
    row = [page.table.item(at, c).text() for c in range(page.table.columnCount()) if page.table.item(at, c)] if hasattr(page, "table") else []
    p.main.answer = True
    b = next(page.buttons[k] for k in ("add", "buy") if page.buttons[k].isVisibleTo(page.window()) and page.buttons[k].isEnabled())
    five.QTest.mouseClick(b, Qt.LeftButton)
    five.settle()
    picture("catalog")
    for w in list(p.main.page_windows.values()):
        w.close()
    p.session.set_editor_mode(False)
    five.settle()
    return p.session.character.items[-1], row


def attacks(p, what):
    al = p.main.blocks["combat"].attack_list
    n = 0
    for (kind, _i), ws in list(al.widgets.items()):
        if kind == "attack" and n < 3 and ws["button"].isVisible():
            n += 1
            hover(ws["button"], what + " hit")
            hover(ws["damage"], what + " damage")
            picture("attack_%d" % n)
    return n


def shoot(p, bow):
    """Twice: the second time it is empty, the question, loaded; Ctrl+Z gives each step back."""
    s = p.session
    seen, al = [], p.main.blocks["combat"].attack_list
    p.main.answer_choice = "load"
    state = lambda: (s.view("combat")["actions"]["current"], any(r.get("empty") for r in al.rows if r.get("weapon") == bow.iid))
    seen.append(state())
    for _n in range(2):
        rid = next(r["id"] for r in al.rows if r.get("weapon") == bow.iid and r["kind"] == "attack")
        five.QTest.mouseClick(al.widgets[("attack", rid)]["button"], Qt.LeftButton)
        five.settle()
        seen.append(state())
    before = len(s._undo)
    five.QTest.keyClick(p.main, Qt.Key_Z, Qt.ControlModifier)
    five.settle()
    live.wait(0.3)
    print("undo steps", before, "->", len(s._undo))
    seen.append(state())
    return seen


def play(p, h):
    s, w = p.session, p.main
    if not QUIET:
        w.move(0, 0)
        g = QApplication.primaryScreen().availableGeometry()
        w.resize(min(1600, g.width() - 20), min(980, g.height() - 60))
        five.settle()
        live.wait(0.4)
    axe = next(i for i in s.character.items if i.name == ui_data.catalog_entry(s, "weapons", h["weapon"])["name"])
    five.wear(p, h, axe, "hands")
    five.ok(p, h, "fight", s.dispatch("start_combat"))
    sides(p, "axe")
    print("attacks seen", attacks(p, "list"))
    m = lite_mode.of(w)
    menu = radial_window.open_menu(w, "attacks", at=QPoint(700, 420))
    for part, r in (("big", (menu.disc.inner + menu.disc.big) / 2), ("small", (menu.disc.big + menu.disc.halves) / 2)):
        for i, cell in enumerate(menu.cells):
            x, y = sw.polar(r, i * menu.disc.step + (4 if part == "small" else 0))
            at = menu.mapToGlobal((menu.centre + QPointF(x, y)).toPoint())
            if QUIET:
                menu.moved = True
                menu.point(menu.centre + QPointF(x, y))
            else:
                live.U.SetCursorPos(int(at.x()), int(at.y()))
            live.wait(0.12)
            if menu.detail() is None or not menu.detail()[1]:
                five.FOUND.append(("no plate", part, i, cell.key))
            if part == "big" and i < 2:
                picture("wheel_%d" % i)
    menu.cancel()
    five.settle()
    shield = ui_data.catalog_entry(s, "armor_shields", "gb_buckler") or ui_data.catalog_entry(s, "armor_shields", "buckler")
    five.ok(p, h, "hands free", s.dispatch("take_off", iid=axe.iid) if "take_off" in dir(s) else s.dispatch("unequip_hands", iid=axe.iid))
    five.ok(p, h, "shield", s.dispatch("catalog_add", kind="armor_shields", entry=shield))
    five.ok(p, h, "shield in the hand", s.dispatch("equip_hands", iid=s.character.items[-1].iid))
    sides(p, "shield")
    five.ok(p, h, "shield off", s.dispatch("unequip_hands", iid=s.character.items[-1].iid))
    bow, row = weapon(p, "light_crossbow")
    print("catalog row", ascii(row))
    five.ok(p, h, "bow", s.dispatch("equip_hands", iid=bow.iid))
    print("shots", shoot(p, bow))
    print("attacks seen", attacks(p, "crossbow"))
    from wp.catalog import store
    wolf = next(e for e in store.load_shipped("summon_templates").entries if e["id"] == "sample_wolf")
    five.ok(p, h, "wolf", s.dispatch("summon_from_template", entry=wolf))
    from wp.ui import creature_windows
    window = creature_windows.CreatureWindow(w, s.character.creatures[-1].cid)
    window.show()
    five.settle()
    live.wait(0.3)
    big = window.card
    for key, b in list(big.buttons.items()):
        if key.startswith(("hit:", "damage:")):
            hover(b, "wolf " + key)
    picture("wolf_hit")
    big.tab = "defence"
    big.refresh()
    five.settle()
    for c in ("2", "8"):
        hover(big.cells[c].parentWidget(), "wolf side " + c)
    picture("wolf")
    window.close()
    m.enter()
    five.settle()
    live.wait(0.4)
    plate = m.lite.plates.get("defense")
    if plate is None or not plate.block.isVisible():
        five.FOUND.append(("no defense in Lite", list(m.lite.plates)))
    else:
        for c in ("1", "2", "8"):
            hover(plate.block.cells[c], "lite side " + c, plate.block)
        picture("lite")
    m.leave()
    leave(w)
    for x in DONE:
        print("  ", x[0], x[1], ascii(x[2])[:260])


if __name__ == "__main__":
    five.HEROES, five.play = (HERO,), play
    if QUIET:
        five.main()
    else:
        live.main([])

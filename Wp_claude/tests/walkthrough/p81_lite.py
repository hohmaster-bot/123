"""Package 81 E: the controls of the Lite window and of the Settings that the walkthrough of package 80 did not reach.
1. reach: the robot of p77_rest.py (a real click / a typed text) on every shipped page of Lite (with the page of the
   spells), in and out of the editor mode, the pill, and on the Settings with the data their grey buttons need.
2. sizes: every page, folded and not, every scale Lite offers (80 - 150), two screens: no text under 12 px, no control
   under 24 px, no cut word, no plate outside the window.
Run: python Wp_claude/tests/walkthrough/p81_lite.py [rest] [sizes] [reach]   --json FILE saves what was used."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
for p in (HERE, os.path.join(ROOT, "Wp_claude", "tools")):
    if p not in sys.path:
        sys.path.insert(0, p)

import p77_rest as robot  # noqa: E402
from p77_kit import KNOWN, Player, export, pump  # noqa: E402
import ds_look_shots as look  # noqa: E402
from PySide6.QtCore import QRect  # noqa: E402
from wp.ui.lite_window import Plate  # noqa: E402
from wp.ui import lite_mode  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402

PAGES = ("combat", "skills", "doll", "spells")
SCALES = (80, 100, 125, 150)
SCREENS = ((1366, 768), (1920, 1080))


def settings(sid, prepare):
    """The section `sid` of the Settings after `prepare(window)`: what a grey button needs."""
    def fn(p):
        prepare(p.win)
        w = open_page(p.win, "settings")
        w.page.open_section(sid)
        pump()
        return w
    return fn


def with_list_menu(win):
    """An own wheel with a list of items: its item buttons live; one shipped wheel is gone: "add the standard ones"."""
    run = win.session.settings
    run("menu_delete", mid="stances")
    run("menu_add", name="p81")
    mid = win.session.profile("classic")["radial_menus"][-1]["id"]
    run("menu_items", mid=mid, items=[{"kind": "command", "id": "heal"}, {"kind": "command", "id": "rest"}])


def with_own_keys(win):
    run = win.session.settings
    run("key_set", action="fold", key="F9")
    run("key_set", action="menu:pages", key="F8")


def pill(p):
    mode = lite_mode.of(p.win)
    mode.enter()
    mode.fold(True)
    pump()
    return mode.lite


def areas():
    out = [("lite:window", robot.lite(page, editor)) for page in PAGES for editor in (False, True)]
    out += [("lite:window", pill)]
    for sid in ("quick", "lite", "look"):
        out.append(("window:PageWindow:settings", settings(sid, lambda w: None)))
    out.append(("window:PageWindow:settings", settings("quick", with_list_menu)))
    out.append(("window:PageWindow:settings", settings("quick", with_own_keys)))
    out.append(("window:PageWindow:settings", settings("lite", with_own_keys)))
    return out


def reach():
    walk = robot.Walk()
    walk.todo = areas()
    walk.run(("lite:", "window:PageWindow:settings"))
    for e in Player.errors:
        print("ERROR", e)
    print("reach: used %d controls, errors %d, of the inventory %d" % (
        len(walk.done), len(Player.errors), len(set(walk.done) & set(KNOWN))))
    return walk


def sizes():
    """[(where, what)]: what does not fit, on every page, scale, screen, folded and not."""
    p = robot.Robot()
    mode = lite_mode.of(p.win)
    found = []
    for screen in SCREENS:
        for scale in SCALES:
            p.session.settings("profile_set", mode="lite", pid=p.session.profile("lite")["id"], scale=scale)
            for editor in (False, True):
                p.session.set_editor_mode(editor)
                for page in PAGES + ("pill",):
                    mode.enter()
                    mode.lite.fixed = QRect(0, 0, *screen)
                    mode.lite.refresh_all()
                    mode.fold(page == "pill")
                    if page != "pill":
                        mode.page(page)
                    for _ in range(4):
                        pump()
                    where = "%dx%d %d%% %s %s" % (screen + (scale, "editor" if editor else "play", page))
                    lite = mode.lite
                    found += [(where, ("text",) + x) for x in look.small_text(lite)]
                    found += [(where, ("target",) + x) for x in look.small_targets(lite)]
                    found += [(where, ("cut",) + x) for x in look.cut_texts(lite)]
                    for plate in lite.findChildren(Plate):
                        if plate.isVisible():
                            r = plate.geometry()
                            if not lite.rect().contains(r):
                                found.append((where, ("outside", getattr(plate, "kind", "?"), r.x(), r.y(), r.width(), r.height(),
                                                      lite.width(), lite.height())))
    seen = {}
    for where, what in found:
        seen.setdefault(str(what), []).append(where)
    for what, places in sorted(seen.items()):
        print("SIZE %s | %d places, e.g. %s" % (what, len(places), places[0]))
    print("sizes: %d different findings" % len(seen))
    p.end()
    return seen


def page_of(p, sid):
    w = open_page(p.win, "settings")
    w.page.open_section(sid)
    pump()
    return w


def rest():
    """The controls that need a state of their own: one real click each, and what must have happened."""
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QColor, QImage
    from PySide6.QtTest import QTest
    from wp.settings import keys as ky
    from wp.ui.background_box import BackgroundBox
    from wp.ui.keys_box import KeysBox
    from wp.ui.lite_settings import LiteBox
    from wp.ui.radial_box import RadialBox
    from wp.ui.tab_spells import SpellsPage
    p = robot.Robot()
    bad = []

    def check(name, ok):
        print("%s %s" % ("ok  " if ok else "BAD ", name))
        bad.extend([] if ok else [name])

    def app(key):
        return p.session.profile("classic").get(key) or []

    # ------------------------------------------------------------ Settings > quick access: an own wheel with a list
    win = page_of(p, "quick")
    box = win.findChild(RadialBox)
    box.run("menu_delete", mid="stances")
    p.click(box.buttons["add_shipped"])
    check("add the standard wheels brings the deleted one back", any(m["id"] == "stances" for m in box.rows))
    p.click(box.buttons["add"])
    mid = box.mid
    out = p.click(box.buttons["item_add"])
    check("add an item opens the chooser", getattr(box, "chooser", None) is not None and bool(out))
    box.run("menu_items", mid=mid, items=[{"kind": "command", "id": "heal"}, {"kind": "command", "id": "rest"}])

    def items():
        return [c["id"] for c in box.chosen()["items"]]
    box.items.setCurrentRow(1)
    p.click(box.buttons["item_up"])
    check("item up", items() == ["rest", "heal"])
    box.items.setCurrentRow(0)
    p.click(box.buttons["item_down"])
    check("item down", items() == ["heal", "rest"])
    box.items.setCurrentRow(0)
    p.click(box.buttons["item_remove"])
    check("item removed", items() == ["rest"])
    at = [m["id"] for m in box.rows].index(mid)
    p.click(box.buttons["up"])
    check("a wheel up", [m["id"] for m in box.rows].index(mid) == at - 1)
    # ------------------------------------------------------------ the keys and their "Reset"
    win = page_of(p, "keys")
    keys = win.findChild(KeysBox)
    standard = ky.key_of(p.session.app, "fold")
    p.session.settings("key_set", action="fold", key="F9")
    pump()
    p.click(keys.rows["fold"].buttons["reset"])
    check("Reset of one key", ky.key_of(p.session.app, "fold") == standard)
    p.session.settings("key_set", action="fold", key="F9")
    pump()
    p.click(keys.all)
    check("Reset all the keys", ky.key_of(p.session.app, "fold") == standard)
    # ------------------------------------------------------------ Settings > Lite
    win = page_of(p, "lite")
    lbox = win.findChild(LiteBox)
    p.session.settings("lite_place", plate="bar", rect=[10, 10, 300, 40])
    pump()
    p.click(lbox.reset)
    check("Lite: the places go back", not p.session.profile("lite").get("plates"))
    action, row = next(iter(lbox.pages.items()))[0], next(iter(lbox.pages.values()))       # the keys of the pages
    before = ky.key_of(p.session.app, row.action)
    p.session.settings("key_set", action=row.action, key="F9")
    pump()
    p.click(lbox.pages[action].buttons["reset"])
    check("Lite: Reset of a page key", ky.key_of(p.session.app, row.action) == before)
    # ------------------------------------------------------------ Settings > look: a picture of the player
    picture = os.path.join(p.tmp, "p81.png")
    img = QImage(64, 64, QImage.Format_RGB32)
    img.fill(QColor("#336699"))
    img.save(picture)
    p.win.answer_path = picture
    from PySide6.QtWidgets import QFileDialog
    QFileDialog.getOpenFileName = staticmethod(lambda *a, **k: (picture, ""))
    win = page_of(p, "look")
    bg = win.findChild(BackgroundBox)
    n = bg.image.count()
    p.win.quiet = False                              # a quiet window opens no file question at all
    p.click(bg.add_image)
    p.win.quiet = True
    check("a picture of the player is added", bg.image.count() == n + 1)
    p.choose(bg.image, index=0)
    check("the picture can be taken off", bg.image.currentIndex() == 0)
    # ------------------------------------------------------------ Lite: the page of the spells, the menu button
    mode = lite_mode.of(p.win)
    p.session.set_editor_mode(True)
    mode.enter()
    mode.page("spells")
    for _ in range(4):
        pump()

    def spells():
        return next(x for x in mode.lite.findChildren(SpellsPage) if x.isVisible())

    def listed(data):
        """The page in this mode, the first row of a spell chosen."""
        page = spells()
        if page.mode.currentIndex() != page.mode.findData(data):
            p.choose(page.mode, index=page.mode.findData(data))
        page = spells()
        for r in range(page.table.rowCount()):
            page.table.selectRow(r)
            pump(1)
            row = page.selected()
            if row and row[0]:
                break
        return page

    def catalog():
        return listed("all")

    def known():
        return listed("known")

    for key in ("copy", "buy", "to_self", "add"):
        page = catalog()
        b = page.buttons[key]
        check("spells, catalog: %s is there" % key, b.isVisibleTo(mode.lite))
        if b.isVisibleTo(mode.lite) and b.isEnabled():
            out = p.click(b)
            check("spells, catalog: %s answers" % key, bool(out) and not any(x.startswith("ERROR") for x in out))
    for key in ("copy", "upgrades", "edit_record", "remove_taken"):
        page = known()
        b = page.buttons.get(key)
        if b is None:
            check("spells, known: %s exists" % key, False)
            continue
        print("     %s visible %s enabled %s" % (key, b.isVisibleTo(mode.lite), b.isEnabled()))
        if b.isVisibleTo(mode.lite) and b.isEnabled():
            out = p.click(b)
            check("spells, known: %s answers" % key, bool(out) and not any(x.startswith("ERROR") for x in out))
    bar = mode.lite.plate("bar").block
    menu = bar.open_menu()
    p.click(bar.more)
    check("the menu button of Lite has its entries", len([a for a in menu.actions() if not a.isSeparator()]) > 3)
    for e in Player.errors:
        check("no error of the program: %s" % str(e)[-300:], False)
    print("rest: %d bad" % len(bad))
    p.end()
    return bad


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    target = ""
    if "--json" in sys.argv:
        target = sys.argv[sys.argv.index("--json") + 1]
        args.remove(target)
    if not args or "rest" in args:
        rest()
    if not args or "sizes" in args:
        sizes()
    if not args or "reach" in args:
        reach()
    if target:
        export(target)
    return 0


if __name__ == "__main__":
    sys.exit(main())

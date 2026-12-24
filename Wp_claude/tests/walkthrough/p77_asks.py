"""Package 77 B: the questions of the program that need a state of their own, and the catalog shared by two players: one makes an entry,
copies its code and saves the file; the other one (an empty folder) pastes the code, reads the file and takes the entry to the sheet.
Run: python Wp_claude/tests/walkthrough/p77_asks.py [part ...] [--seen FOLDER] [--json FILE]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import p77_more as pm  # noqa: E402
import p77_rest as pr  # noqa: E402
from p77_kit import pump  # noqa: E402
from p77_last import edit, save  # noqa: E402
from p77_more import change, page, tab  # noqa: E402
from p77_single import proved  # noqa: E402

pm.PARTS.clear()
part = pm.part


@part
def asks(m):
    """The questions of the program that need a state, and the forms of a quirk, an injury and the quest of a drive."""
    from wp.ui.form_dialog import open_form

    def step(name, fn):
        m.fresh()
        m.p.step = name
        try:
            why = fn(m.p)
            if isinstance(why, str):
                print("WHY", name, "|", why)
        except Exception as e:  # noqa: BLE001
            print("CANNOT", name, "|", repr(e)[:300])

    def armor(p):
        from wp.model import classes as klass
        ci = klass.info(p.session.character)
        field = next(k for k, v in vars(p.session.character).items() if v is ci)
        change(p, caster="slots", **{field: pm.replace(ci, caster="slots")}, items=tuple(pm.replace(i, spell_failure_pct=20) for i in p.session.character.items))
        print(p.session.dispatch("set_value", resource="balance", value=9))
        pg = tab("spells")(p)
        for r in range(len(pg.rows)):
            pg.table.selectRow(r)
            pump()
            for yes in (True, False):
                p.win.answer = yes
                p.click(pg.buttons["cast"], force=True)
            if any("failure" in str(x) or "cast:ask" in str(x) for x in p.cover):
                return None
        from wp.app import ui_data
        return "not asked: %s" % ui_data.cast_offer(p.session, spid=p.session.character.spells[1].spid)
    step("a caster by slots in armor", armor)

    def active(p):
        from wp.app import ui_data
        r = p.session.dispatch("catalog_add", kind="class_abilities",
                               entry=ui_data.catalog_entry(p.session, "class_abilities", "koldun_cerano_cloud"))
        pump()
        if not r.ok:
            return str(r.reason)
        block = next(b for b in p.win.blocks.values() if hasattr(b, "press_active"))
        p.win.answer_int = 6
        b = next((x for x in block.findChildren(object) if type(x).__name__ == "QPushButton" and "\u0443\u0434\u0430\u0440 \u043c\u043e\u043b\u043d\u0438\u0435\u0439" in x.text()), None)
        if b is None:
            return "no button %s" % [x.text() for x in block.findChildren(object) if type(x).__name__ == "QPushButton"]
        p.click(b, force=True)
        print("answer", block.message.text())
    step("an active that asks a number", active)

    def form(name, coll, oid):
        def fn(p):
            edit(p)
            if coll == "quirks":
                from wp.model.character import Quirk
                change(p, quirks=(Quirk("q77", "Quirk 77"),))
            rows = getattr(p.session.character, coll)
            if not rows:
                return "no records"
            d = open_form(p.win, name, getattr(rows[0], oid))
            save(p, d)
        return fn
    step("the form of a quirk", form("quirks", "quirks", "kid"))
    step("the form of an injury", form("injuries", "injuries", "jid"))
    step("the form of the quest of a drive", form("drives_quest", "drives", "did"))

    def off(p):
        b = p.win.blocks["statuses"]
        for mode in b.filters:
            b.set_mode(mode)
            pump()
            box = next((x for x in b.boxes if x.it.what == "status" and not x.it.active), None)
            if box is not None:
                menu = box.menu()
                return p.popup(menu, act=menu.acts["switch"], area="statuses") and None
        return "no box of a status that is off, filters %s" % list(b.filters)
    step("a status that is off, its menu", off)

    def table(name):
        def fn(p):
            pg = page(name)(p).page
            if not pg.table.rowCount():
                return "empty"
            p.use(p.cid(pg.table), lambda: pg.table.selectRow(0))
            proved(p, pg.table, pg.selected() is not None, "a row is taken")
        return fn
    step("the table of the injuries", table("injuries"))
    step("the table of the rest", table("rest"))

    def bar_menu(p):
        from wp.ui import lite_mode
        mode = lite_mode.of(p.win)
        mode.enter()
        pump()
        bar = next(x for x in mode.lite.findChildren(object) if type(x).__name__ == "BarBlock" and x.isVisible())
        menu = bar.open_menu()
        proved(p, bar.more, bool(menu) and len(menu.actions()) > 3, "a menu of %d" % (len(menu.actions()) if menu else 0))
    step("the menu of Lite", bar_menu)

    def counter(p):
        block = next(b for b in p.win.blocks.values() for x in vars(b).values() if type(x).__name__.startswith("Account"))
        acc = next(x for x in vars(block).values() if type(x).__name__.startswith("Account"))
        d = pr.opened(p, acc.new_counter)
        no = next(b for b in d.findChildren(object) if type(b).__name__ == "QPushButton" and b.text() == "\u041e\u0442\u043c\u0435\u043d\u0430")
        p.click(no, force=True)
    step("no new counter", counter)


def catalog(p, kind):
    """The catalog window on the own entries of a kind."""
    w = page("catalogs")(p)
    for i in range(w.page.types.count()):
        w.page.types.setCurrentIndex(i)
        k = w.page.kind.findData(kind)
        if k >= 0:
            w.page.kind.setCurrentIndex(k)
            break
    pump()
    return w.page


def pick(p, pg, name):
    pg.source.setCurrentIndex(0)
    pump()
    at = next((i for i, r in enumerate(pg.rows) if r is not None and getattr(r, "name", "") == name), None)
    if at is not None:
        pg.table.selectRow(at)
        pump()
    return at


def press(p, b):
    """A button of the catalog window; the file actions stand under "More" as menu actions."""
    if hasattr(b, "window"):
        p.click(b, force=True)
    else:
        b.trigger()
        pump()


def told(pg, how):
    """What the report names: the button, or the id of a menu action (it has no window of its own)."""
    b = pg.buttons[how]
    return b if hasattr(b, "window") else "window:PageWindow:catalogs/CatalogsPage.more." + how


@part
def share(m):
    from PySide6.QtGui import QGuiApplication
    m.fresh()
    p = m.p
    p.step = "player 1: an own spell, its code, its file"
    edit(p)
    p.win.answer_text = "Shared 77"
    pg = catalog(p, "spells")
    from wp.app import catalog_files as cf
    pg.press("new_file")
    pg.source.setCurrentIndex(pg.source.count() - 1)
    pump()
    d = pr.opened(p, lambda: pg.press("new_entry"))
    if hasattr(d, "pick"):                                     # package 79b: a chooser stands before the form
        p.click(d.buttons["spell"], force=True)
        d = p.win.form_dialog
    d.set_text("name", "Spark 77")
    d.set_text("description", "a small spark")
    d.set_text("duration", "3 rounds")
    d.save()
    pump()
    print("made", pick(p, pg, "Spark 77"), cf.__name__)
    p.click(pg.buttons["copy_code"], force=True)
    code = QGuiApplication.clipboard().text()
    pg.source.setCurrentIndex(pg.source.count() - 1)
    pump()
    out = os.path.join(p.tmp, "shared77.json")
    p.win.answer_path = out
    press(p, pg.buttons["export_file"])
    with open(out, encoding="utf-8") as f:
        data = f.read()
    print("code", len(code), "file", len(data))
    for how in ("paste_code", "import_file"):
        m.fresh(hard=True)                                     # another player: an empty folder of settings
        p = m.p
        p.step = "player 2: " + how
        edit(p)
        path = os.path.join(p.tmp, "got.json")
        with open(path, "w", encoding="utf-8") as f:
            f.write(data)
        p.win.answer_text, p.win.answer_path = code, path
        pg = catalog(p, "spells")
        proved(p, told(pg, how), pick(p, pg, "Spark 77") is None, "the second player does not have it yet")
        press(p, pg.buttons[how])
        pg = catalog(p, "spells")
        at = pick(p, pg, "Spark 77")
        proved(p, told(pg, how), at is not None and pg.selected().entry.get("duration") == "3 rounds", "the spell is in the catalog with its texts")
        if at is not None:
            p.click(pg.buttons["add"], force=True)
            print("on the sheet", [x.name for x in p.session.character.spells if x.name == "Spark 77"],
                  [t for t in p.tops()][:4])


@part
def settings(m):
    """The background picture, the reset of all keys and of the plates of Lite."""
    from PySide6.QtGui import QColor, QImage
    from wp.ui import lite_mode
    m.fresh()
    p = m.p
    p.step = "the picture behind the window"
    path = os.path.join(p.tmp, "back.png")
    img = QImage(32, 32, QImage.Format_RGB32)
    img.fill(QColor("navy"))
    img.save(path)
    p.win.answer_path = path
    w = pr.settings("look")(p)
    box = next(x for x in w.findChildren(object) if type(x).__name__ == "BackgroundBox")
    p.use("window:PageWindow:settings/BackgroundBox.add_image", lambda: box.add_picture(path))      # the file window itself is of Windows
    p.choose(box.image, index=0)
    p.step = "all keys back"
    from wp.settings import keys as ks
    print("key set", p.win.session_settings("key_set", action=ks.PLAIN[0], key="F9"), ks.own(p.session.app))
    w = pr.settings("keys")(p)
    box = next(x for x in w.findChildren(object) if type(x).__name__ == "KeysBox")
    p.click(box.all, force=True)
    p.step = "the plates of Lite back"
    p.win.session_settings("lite_place", plate="p1/hp", rect=(5, 5, 200, 100))
    w = pr.settings("lite")(p)
    box = next((x for x in w.findChildren(object) if type(x).__name__ == "LiteBox"), None)
    if box is not None:
        p.click(box.reset, force=True)


if __name__ == "__main__":
    pm.main()

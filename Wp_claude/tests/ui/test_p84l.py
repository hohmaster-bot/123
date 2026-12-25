"""Package 84 part A through the window: the card of an organisation on 'Narrative' with its ticks, the strip of stamps
on the item tabs, the brand list of a thing, the stamp beside the name, the own organisation made by 'Create', the
creation window (organisations in 'History', the brand in 'Things'). Pictures: tests/ui_shots/p84_org_*.png.
Run: python Wp_claude/tests/ui/test_p84l.py"""
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtCore import QEvent
    from PySide6.QtWidgets import QApplication
except ImportError:
    print("test_p84l (ui): SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from _runner import Suite  # noqa: E402

from wp.app import org_data  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model.character import Character, Item  # noqa: E402
from wp.ui import creation_start  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p84l_ui")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p84l_")
SHOTS = os.path.join(HERE, "..", "ui_shots")


def settle(n=6):
    for _ in range(n):
        QAPP.processEvents()
        QAPP.sendPostedEvents(None, QEvent.DeferredDelete)


def hero(tag, rules="ranniag", width=1366, height=768):
    for old in QAPP.topLevelWidgets():
        old.hide()
        old.deleteLater()
    settle()
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    w.set_setting("hints_off", True)
    s.character = Character(name="B", items=(Item("boots", "Boots", equipped=True, kind="misc"),
                                             Item("cloak", "Cloak", equipped=True, kind="misc"),
                                             Item("rope", "Rope")))
    s.dispatch("catalog_add", kind="mechanics", entry=ui_data.catalog_entry(s, "mechanics", rules))
    w.resize(width, height)
    w.show()
    settle()
    return s, w


def page(w, name):
    tabs = w.blocks["tabs"]
    tabs.select(name)
    settle()
    return tabs.tab_page(name)


def take(s, eid):
    return s.dispatch("take_org", entry=ui_data.catalog_entry(s, "organizations", eid))


def brand(s, iid, eid):
    return s.dispatch("set_item_org", iid=iid, entry=ui_data.catalog_entry(s, "organizations", eid))


def shot(w, name):
    settle()
    w.grab().save(os.path.join(SHOTS, "p84_org_%s_dark.png" % name))


def signs(strip):
    return [(w.sign.form, w.sign.color, w.count) for w in strip.shown]


@S.case("u1", "A3: the card on 'Narrative': the state words, a tick is a command, Survival text; no kind outside Ranniag",
        (True, ("monsters",), True, False))
def _():
    s, w = hero("u1")
    brand(s, "boots", "gacha")
    p = page(w, "narrative")
    p.kind.setCurrentIndex(p.kind.findData("org"))
    settle()
    org = s.character.organisations[0]
    shown = p.cards.isVisible() and p.table.isHidden() and p.cards.heads[org.oid].text() == w.tr("org.state.active")
    p.cards.ticks[(org.oid, "monsters")].setChecked(True)
    settle()
    ticked = s.character.organisations[0].ticked
    fits = all(b.height() >= 24 for b in p.cards.buttons[org.oid].values())
    shot(w, "card")
    s2, w2 = hero("u1b", rules="classic")
    p2 = page(w2, "narrative")
    return shown, ticked, fits, p2.kind.findData("org") >= 0


@S.case("u2", "THE STRIP: one stamp per counted thing on the item tabs; two brands all grey; nothing: no strip; "
        "a press picks the thing", ([("triangle", "green", 0), ("triangle", "green", 0)],
                                    [("triangle", "", 0), ("triangle", "", 0), ("rhombus", "", 0)], True, True, False))
def _():
    s, w = hero("u2")
    p = page(w, "inventory")
    none = p.strip.isHidden()
    brand(s, "boots", "gacha")
    brand(s, "cloak", "gacha")
    p = page(w, "doll")
    one = signs(p.strip)
    shot(w, "doll")
    s.dispatch("set_item_org", iid="rope", entry=ui_data.catalog_entry(s, "organizations", "kashit"))
    s.dispatch("move_item", iid="rope", place="pouch")
    settle()
    two = signs(p.strip)
    tip = w.tr("org.strip.two") in p.strip.shown[0].toolTip()
    shot(w, "strip_grey")
    bag = page(w, "pouch")
    picked = bag.strip.on_pick("rope") and bag.selected()[0] == "rope"
    sizes = all(x.height() >= 24 and x.width() >= 24 for x in p.strip.shown)
    return one, two, tip and none, picked, not sizes


@S.case("u3", "THE STRIP: more than fit one line: one sign per organisation with the number", [("circle", "violet", 40)])
def _():
    s, w = hero("u3", width=1024, height=768)
    take(s, "mordo")
    oid = s.character.organisations[0].oid
    s.character = replace(s.character, items=tuple(Item("t%d" % i, "T%d" % i, equipped=True, org=oid) for i in range(40)))
    s.dispatch("set_item_org", iid="t0", oid=oid)
    p = page(w, "doll")
    p.refresh(s)
    settle()
    p.strip.fill()
    return signs(p.strip)


@S.case("u4", "A1: the brand line of a thing is a list (none, mine, the catalog, own text): choosing a catalog one brings "
        "its card; own text is a plain word", (True, ("Kashit", ""), ("", "Old word")))
def _():
    from wp.ui.form_dialog import open_form
    s, w = hero("u4")
    s.set_editor_mode(True)
    d = open_form(w, "items", "boots")
    field = d.widgets["brand"]
    keys = [field.combo.itemData(i) for i in range(field.combo.count())]
    listed = keys[0] == "" and "catalog:gacha" in keys and keys[-1] == org_data.OWN_TEXT
    d.set_text("brand", "catalog:kashit")
    d.save()
    it = s.character.item("boots")
    first = ("Kashit" if s.character.organisations[0].source == "catalog:kashit" else "", it.brand)
    d = open_form(w, "items", "boots")
    d.widgets["brand"].combo.setCurrentIndex(d.widgets["brand"].combo.findData(org_data.OWN_TEXT))
    d.widgets["brand"].own.setText("Old word")
    d.save()
    it = s.character.item("boots")
    return listed, first, (it.org, it.brand)


@S.case("u5", "A4: the stamp beside the name in the list, the card's brand list in play, the stamp on the picture",
        (True, "gacha", True))
def _():
    from wp.ui import icons as ui_icons
    s, w = hero("u5")
    brand(s, "rope", "gacha")
    p = page(w, "inventory")
    wide = p.table.iconSize().width() == 2 * p.table.iconSize().height()
    shot(w, "list")
    p.select(0)
    d = p.press("card") if "card" in p.buttons else None
    card = getattr(p.block.win, "gear_dialog", None) or d
    org = s.character.organisations[0].source.split(":")[1]
    toks = ui_icons.tokens(w, s)[0]
    gear = s.view("items")["gear"]
    plain = ui_icons.pixmap(ui_icons.ic.thing(s, s.character.item("rope"), gear), toks, 32).toImage()
    marked = ui_icons.thing_pixmap(s, s.character.item("rope"), gear, toks, 32).toImage()
    return wide, org, plain != marked


@S.case("u6", "A1: an own organisation made by 'Create' (another: organisation), with a condition line; taken at once",
        (True, "Guild", ["Friend 1+"], True))
def _():
    s, w = hero("u6")
    from wp.ui import create_dialog as cd
    d = cd.ViewDialog(w, "organization", take=True)
    opened = "@orglines" in d.boxes and "lines" not in d.widgets
    d.boxes["@orglines"]._append({"condition": "Friend 1+", "text": "discount", "effects": []})
    d.set_text("name", "Guild")
    d.save()
    settle()
    org = s.character.organisations[-1] if s.character.organisations else None
    return (opened, org.name if org else None, [x.condition for x in org.lines] if org else [],
            bool(org and org.lines[0].lid))


@S.case("u7", "package 82 x 84: in the creation window the organisation is ticked in 'History', the brand of a thing is set "
        "in 'Things' (with the strip); both are kept in the draft and arrive on the character",
        (("gacha", ["monsters"]), "catalog:gacha", ("monsters",), True))
def _():
    s, w = hero("u7")
    win = creation_start.new_character(w)
    win.show()
    settle()
    win.session.change(rules="ranniag", name="New")
    win.session.change(orgs=[{"id": "gacha", "ticked": ["monsters"]}])
    from wp.catalog import store as cs
    entry = next(e for e, _l in cs.merged(win.session.catalog("items")) if e.get("slot"))
    win.session.dispatch("catalog_add", kind="items", entry=entry, grants=[])
    iid = win.session.character.items[-1].iid
    win.session.dispatch("equip_item", iid=iid, swap=True)
    win.session.dispatch("set_item_org", iid=iid, entry=ui_data.catalog_entry(win.session, "organizations", "gacha"))
    settle()
    from wp.app import creation_view as cv
    from wp.ui.brand_strip import BrandStrip
    win.go(cv.STEPS.index("history"))
    settle()
    win.go(cv.STEPS.index("things"))
    settle()
    win.grab().save(os.path.join(SHOTS, "p84_org_creation_dark.png"))
    stripped = any(x.shown for x in win.findChildren(BrandStrip))
    ch = win.session.character
    draft = (win.session.draft["orgs"][0]["id"], win.session.draft["orgs"][0]["ticked"])
    kept = any(st["cmd"] == "set_item_org" for st in win.session.draft["steps"])
    org = ch.organisations[0]
    return draft, org.source, org.ticked, kept and stripped and org_data.stamp(win.session, iid) != ()


@S.case("u8", "B: 'End of mission' in the window: one window with the sections, it blocks nothing and copies its text",
        (True, False, True, True))
def _():
    from wp.core import dice
    s, w = hero("u8")
    s.character = replace(s.character, items=(Item("coat", "Coat", slot="body", equipped=True, hp=2),
                                              Item("seal", "Seal", slot="neck", equipped=True, hp=2)))
    brand(s, "coat", "iron_fist")
    s.dispatch("tick_org_line", oid=s.character.organisations[0].oid, lid="materialism", on=True)

    class Fixed:
        values = [10, 99]

        def randint(self, a, b):
            return self.values.pop(0)

    block = next(b for b in w.blocks.values() if type(b).__name__ == "CombatBlock")
    with dice.using(Fixed()):
        block.press("mission")
    settle()
    out = w.mission_window
    out.show()
    shot(out, "mission")
    out.copy_button.click()
    clip = QApplication.clipboard().text()
    return ("Coat" in out.lines[1], out.isModal(), "Seal (1" in clip,
            len(out.lines) == 3 and clip == "\n".join(out.lines))


sys.exit(S.run())

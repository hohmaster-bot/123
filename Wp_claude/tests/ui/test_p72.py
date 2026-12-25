"""Package 72 A-D through the WINDOW (owner 2026-12-17, RULES/buffs.md "Filters and colours", "How a status starts",
"When a status ends"); expected values from the package text. Screenshots statuses_<wide|narrow>_<dark|light>.png.
Run: python Wp_claude/tests/ui/test_p72.py"""
import json
import os
import shutil
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
from _runner import Suite  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtWidgets import QApplication, QPushButton
except ImportError:
    print("test_p72: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

import make_clementine as mk  # noqa: E402

from wp.app.session import Session  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.ui.form_dialog import open_form  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p72")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p72_")
SHOTS = os.path.join(HERE, "..", "ui_shots")
STATUSES = {e["id"]: e for e in cs.load_shipped("statuses").entries}
SPELLS = {e["id"]: e for e in cs.load_shipped("spells").entries}
with open(os.path.join(HERE, "..", "..", "..", "wp", "theme", "data", "themes.json"), encoding="utf-8") as _f:
    THEMES = {t["id"]: t for t in json.load(_f)["entries"]}
MINE = "\u041c\u043e\u0439 \u0431\u0430\u0444"
PICTURE = os.path.join(SHOTS, "dark.png")


def hero(tag, size=(1440, 900)):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    w.set_setting("hints_off", True)
    os.makedirs(s.characters_dir, exist_ok=True)
    shutil.copy(mk.PATH, os.path.join(s.characters_dir, "clementine.json"))
    w.files.open_name("clementine")
    s.character = replace(s.character, statuses=tuple(replace(x, standing="no") for x in s.character.statuses))
    w.character_changed()                      # package 87B: her four own statuses would stand in the list, off
    w.resize(*size)
    w.show()
    settle()
    return s, w, w.blocks["statuses"]


def settle(n=4):
    for _ in range(n):
        QAPP.processEvents()


def put(s, eid, **kw):
    kw = kw or {"end": "infinite"}
    r = s.dispatch("apply_status", entry=STATUSES[eid], **kw)
    settle()
    return r.info["sid"]


def own(s, name=MINE, **kw):
    r = s.dispatch("apply_status", entry={"name": name, "source_kind": "own"}, source="own", **kw)
    settle()
    return r.info["sid"]


def texts(b, keys):
    return sorted(b.rows[k]["name"].text() for k in keys)


# ------------------------------------------------------------------ A: the filters
def _filters():
    s, w, b = hero("filters")
    ids = dict(basic=put(s, "flanked"), spells=put(s, "haste", ticks=5), **{"class": put(s, "rage_example")})
    ids["own"] = own(s)
    keys = list(b.filters)
    only = {}
    for k in ids:
        b.filters[k].click()
        only[k] = b.shown() == [ids[k]]
    b.filters["all"].click()
    every = sorted(b.shown()) == sorted(ids.values())
    w.close()
    return keys, only, every


S.case("a-filter", "72 A: the filters are All, the kinds that are there (class, race, spells), Own and Basic; a click shows "
       "only that kind, Own only the player's", (["all", "class", "race", "spells", "own", "basic"],
                                                 dict.fromkeys(("basic", "spells", "class", "own"), True), True))(_filters)


def _basic():
    s, w, b = hero("basic")
    b.filters["basic"].click()
    ready = len(b.off())
    key = next(k for k in b.off() if b.rows[k]["name"].text() == STATUSES["flanked"]["name"])
    seen = b.rows[key]["box"].isVisible()
    b.rows[key]["name"].click()
    d = w.status_add
    page, chosen = d.page, d.rows[d.list.currentRow()][1]
    d.ok.click()
    settle()
    on = texts(b, b.shown())
    b.filters["basic"].click()
    b.add.click()
    made = w.status_add
    made.make.click()
    made.name.setText(MINE)
    marked = made.basic.isChecked()
    made.ok.click()
    settle()
    got = texts(b, b.shown())
    w.close()
    return ready, seen, page, chosen == STATUSES["flanked"]["name"], on == [chosen], marked, sorted(got) == sorted([chosen, MINE])


S.case("a-basic", "72 A: the tab Basic shows the 32 conditions of the catalog (13 + the 18 of package 74 D + Vulnerability of package 81) ready to put on; a click and Put on: Flanked is "
       "on; + Add there makes an own basic status", (32, True, "basic", True, True, True, True))(_basic)


# ------------------------------------------------------------------ B: the look
def pixel(box):
    return box.grab().toImage().pixelColor(box.width() // 2, box.height() - 3).name()


def _colours():
    out = {}
    s, w, b = hero("colours")
    ids = [put(s, "flanked"), put(s, "haste"), put(s, "rage_example"), own(s)]
    for theme in ("dark", "light"):
        w.set_setting("theme", theme)
        settle()
        got = [pixel(b.rows[i]["box"]) for i in ids]
        want = [THEMES[theme]["colors"]["status_" + k] for k in ("basic", "spells", "class", "own")]
        out[theme] = len(set(got)), got == [c.lower() for c in want]
    w.close()
    return out


S.case("b-colours", "72 B: the boxes of a basic, a spell, a class and an own status have four colours in both themes",
       {"dark": (4, True), "light": (4, True)})(_colours)


def _narrow():
    s, w, b = hero("narrow", (1280, 720))
    sid = put(s, "haste", ticks=5)
    row = b.rows[sid]
    wide = b.full, row["info"].text(), row["info"].isVisible(), row["box"].icon.isVisible()
    for k in ("flanked", "shaken", "rage_example", "mage_armor", "entangled", "sickened", "dazed", "stunned",
              "blinded", "dazzled", "invisible"):
        put(s, k)                              # 12 statuses in 1280 x 720: no room for the full boxes
    row = b.rows[sid]
    narrow = b.full, row["name"].isVisible(), row["info"].isVisible(), row["box"].icon.isVisible(), row["on"].isVisible()
    tip = row["name"].toolTip()
    w.close()
    return wide, narrow, "5" in tip


S.case("b-narrow", "72 B: with room: picture + name + rounds left; 12 statuses at 1280 x 720: the name alone, the rounds stay in the hover",
       ((True, "\u0440\u0430\u0443\u043d\u0434\u043e\u0432: 5", True, True), (False, True, False, False, False),
        True))(_narrow)


def _hover():
    s, w, b = hero("hover")
    other = put(s, "flanked")
    sid = put(s, "shaken", end="short_rest")
    tip = b.rows[sid]["name"].toolTip()
    opened = []
    for i in (sid, other):
        b.rows[i]["name"].click()
        settle()
        page = w.page_windows["statuses"].page
        opened.append(page.shown[page.table.currentRow()].name)
    w.close()
    return ("\u041e\u0442\u043a\u0443\u0434\u0430: \u0411\u0430\u0437\u043e\u0432\u044b\u0435" in tip,
            "\u0434\u043e \u043a\u043e\u0440\u043e\u0442\u043a\u043e\u0433\u043e \u043e\u0442\u0434\u044b\u0445\u0430" in tip,
            "\u22122" in tip or "-2" in tip, opened == [STATUSES[k]["name"] for k in ("shaken", "flanked")])


S.case("b-hover", "72 B: the hover names the source, the end and the effects (-2); a click opens the status window on it",
       (True, True, True, True))(_hover)


# ------------------------------------------------------------------ C: how a status starts
def _make():
    s, w, b = hero("make")
    after = put(s, "fatigued")
    s.dispatch("remove_status", sid=after)
    b.add.click()
    d = w.status_add
    d.show_page("new")
    d.ok.click()                               # no name: refused with words
    refused = bool(d.message.text()), w.status_add is d and d.result_ is None
    d.name.setText(MINE)
    w.answer_path = PICTURE
    d.picture.click()
    d.effect.target.setCurrentIndex(d.effect.target.findData("ac"))
    d.effect.value.setText("2")
    d.effect.plus.click()
    d.after.setCurrentIndex(d.after.findData(after))
    d.end.set_value("3")
    d.ok.click()
    settle()
    st = next(x for x in s.character.statuses if x.name == MINE)
    from wp.app import status_list as sl
    pic = sl.picture(s, next(i for i in sl.items(s) if i.key == st.sid))
    for _ in range(3):
        s.dispatch("tick")
    settle()
    on = [x.sid for x in s.character.statuses if x.active]
    w.close()
    return refused, [(e.target, e.value) for e in st.effects], st.remaining, bool(pic and os.path.isfile(pic)), on == [after]


S.case("c-make", "72 C: + Status, an own one: name, picture, +2 to AC, 3 rounds, the aftermath Fatigued: on at once; after the "
       "3rd tick it is gone and the aftermath is on; without a name refused in words",
       ((True, True), [("ac", 2)], 3, True, True))(_make)


def _ready():
    s, w, b = hero("ready")
    b.add.click()
    d = w.status_add
    first = d.page
    d.show_page("catalog")
    d.search.setText(STATUSES["haste"]["name"])
    d.choose(d.rows[0][0])
    empty = d.end.value()                      # Haste names no rounds: by hand
    d.search.setText(STATUSES["rage"]["name"])
    d.choose("catalog:rage")
    three = d.end.value()                      # the rage names 3 rounds
    d.search.setText(STATUSES["haste"]["name"])
    d.choose("catalog:haste")
    d.end.set_value("4")
    d.ok.click()
    settle()
    st = s.character.statuses[-1]
    w.close()
    return first, empty, three, st.name == STATUSES["haste"]["name"], st.active, st.remaining


S.case("c-ready", "72 C: + Status, a ready one of the catalog: the field takes its own end (Haste none = by hand, the rage 3); 4 "
       "typed = 4 rounds", ("basic", "infinite", "3", True, True, 4))(_ready)


def catalog_page(w, spell):
    p = open_page(w, "catalogs").page
    settle()
    p.kind.setCurrentIndex(p.kind.findData("spells"))
    p.search.setText(spell["name"])
    settle()
    p.select([getattr(r, "id", None) for r in p.rows].index(spell["id"]))
    settle()
    return p


def _to_self():
    s, w, b = hero("toself")
    p = catalog_page(w, SPELLS["doom"])
    visible = not p.buttons["to_self"].isHidden()
    w.answer_end = "5"
    p.buttons["to_self"].click()
    settle()
    st = s.character.statuses[-1]
    plain = next(e for e in SPELLS.values() if not e.get("status_block") and len(e["name"]) > 14)
    p = catalog_page(w, plain)
    p.buttons["to_self"].click()
    settle()
    two = s.character.statuses[-1]
    b.filters["spells"].click()
    shown = len(b.shown())
    w.close()
    return (visible, st.active, st.remaining, sorted((e.target, e.value) for e in st.effects),
            two.name == plain["name"], two.remaining, shown)


S.case("c-to-self", "72 C: Apply to myself in the catalog: Doom = Shaken (attack, save, skill -2) for 5 rounds; a spell "
       "without a status block = a plain status with its name; both under Spells",
       (True, True, 5, [("attack", -2), ("save", -2), ("skill", -2)], True, 5, 2))(_to_self)


def _cast():
    s, w, b = hero("cast")
    s.dispatch("catalog_add", kind="spells", entry=SPELLS["doom"])
    w.blocks["tabs"].select("spells")
    settle()
    p = w.blocks["tabs"].pages["spells"]
    out = []
    for name in ("mage_armor", "doom"):
        spid = next(x.spid for x in s.character.spells if x.name == SPELLS[name]["name"])
        r = p.cast(spid)
        settle()
        out.append((bool(r is not None and r.ok), len(b.shown())))
    w.close()
    return out


S.case("c-cast", "72 C: a cast of Mage Armor (Clementine learned it by name: the block of the catalog) puts its status on the caster by itself; Doom (on an enemy) puts nothing",
       [(True, 1), (True, 1)])(_cast)


def _quick():
    s, w, b = hero("quick")
    r = s.run_quick({"id": "q", "action": {"command": "cast_spell", "params": {"spid": "mage_armor", "circle": 1}}})
    settle()
    on = len(b.shown())
    s.undo()
    settle()
    out = r.ok, on, len(b.shown())
    w.close()
    return out


S.case("c-quick", "72 C: the same cast from a quick button starts the status too, in one undo step", (True, 1, 0))(_quick)


# ------------------------------------------------------------------ D: how a status ends
def _ends():
    s, w, b = hero("ends")
    s.dispatch("start_combat")
    left = []
    for e in ("end_of_combat", "short_rest", "long_rest", "infinite"):
        own(s, e, end=e)
    put(s, "haste", ticks=3)
    for cmd in ("tick", "tick", "tick", "end_combat", "short_rest", "long_rest"):
        s.dispatch(cmd)
        settle()
        left.append(len(b.shown()))
    last = texts(b, b.shown())
    w.close()
    return left, last


S.case("d-ends", "72 D: 5 statuses; the 3rd tick ends the one of 3 rounds, then the end of combat, the short and the long rest "
       "one each; By hand stays", ([5, 5, 4, 3, 2, 1], ["infinite"]))(_ends)


def _by_hand():
    s, w, b = hero("byhand")
    b.add.click()
    d = w.status_add
    d.choose("catalog:entangled")
    default = d.end.currentText()
    d.ok.click()
    settle()
    sid = b.shown()[0]
    asked = len(w.messages)
    b.rows[sid]["on"].click()
    settle()
    gone = b.shown(), len(w.messages) - asked
    s.undo()
    settle()
    back, duration = b.shown() == [sid], s.character.statuses[-1].duration
    w.close()
    return default, duration, gone, back


S.case("d-by-hand", "72 D: nothing chosen = by hand; the cross removes at once without a question; undo brings it back",
       ("\u0412\u0440\u0443\u0447\u043d\u0443\u044e", "infinite", ([], 0), True))(_by_hand)


def _form():
    s, w, b = hero("form")
    sid = own(s)
    b.edit(sid)
    dlg = w.form_dialog
    dlg.set_text("duration", "6")
    ok = dlg.save()
    settle()
    st = s.character.statuses[-1]
    b.edit(sid)
    w.form_dialog.set_text("duration", "soon")
    bad = w.form_dialog.save()
    w.close()
    return ok, st.duration, st.full_ticks, st.remaining, bad


S.case("d-form", "72 D: the end is ONE field of the status form: 6 = six rounds from now; a word is refused",
       (True, "ticks", 6, 6, False))(_form)


# ------------------------------------------------------------------ E: the weight in balks
def _weight():
    """Through the window: 20 arrows of 0.15 by the short form (+3), 0,2 typed in the form of the item (+4), food 5 x 0.1."""
    s, w, _b = hero("weight")
    w.blocks["tabs"].select("inventory")
    settle()
    p = w.blocks["tabs"].pages["inventory"]
    start = s.view("items")["load"]["carried_l"]
    p.quick_item("bag")
    d = w.item_dialog
    d.name.setText("arrows")
    step = d.weight.singleStep(), d.weight.suffix()
    d.weight.setValue(d.weight.valueFromText("0,15"))
    d.quantity.setValue(20)
    d.accept()
    settle()
    it = s.character.items[-1]
    loads = [s.view("items")["load"]["carried_l"] - start]
    head = p.table.horizontalHeaderItem(p.COLS.index("weight")).text()
    open_form(w, "items_own", it.iid)
    w.form_dialog.set_text("weight_l", "0,2")
    saved = w.form_dialog.save()
    settle()
    loads.append(s.view("items")["load"]["carried_l"] - start)
    p.wealth.count.setValue(5)
    p.wealth.weight.setValue(0.1)
    loads.append(round(s.view("items")["load"]["carried_l"] - start, 2))
    said = p.wealth.food_total.text()
    w.close()
    return step, it.weight_l, loads, head, saved, said


S.case("e-weight", "72 E: step 0.1, the unit b; 20 x 0.15 = +3; 0,2 typed in the form = +4; food 5 x 0.1 = +0.5; the column says b",
       ((0.1, " \u0431"), 0.15, [3, 4, 4.5], "\u0412\u0435\u0441, \u0431", True,
        "= 0.5 \u0431 \u0432 \u043d\u0430\u0433\u0440\u0443\u0437\u043a\u0435"))(_weight)


def _shots():
    ok = []
    for tag, size in (("wide", (1920, 1080)), ("narrow", (1024, 768))):
        s, w, b = hero("shot_" + tag, size)
        for k, kw in (("flanked", {}), ("haste", {"ticks": 5}), ("rage_example", {"end": "end_of_combat"}),
                      ("shaken", {"end": "short_rest"})):
            put(s, k, **kw)
        own(s, end="long_rest")
        for theme in ("dark", "light"):
            w.set_setting("theme", theme)
            settle()
            ok.append(w.grab().save(os.path.join(SHOTS, "statuses_%s_%s.png" % (tag, theme))))
        w.close()
    return ok


S.case("shots", "the pictures: wide and narrow, dark and light", [True] * 4)(_shots)

if __name__ == "__main__":
    for b in QAPP.topLevelWidgets():
        assert not isinstance(b, QPushButton)
    sys.exit(S.run())

"""Package 70 D, E in the window (offscreen; without PySide6 SKIPPED): OT by click, the new main window (stage 4). EXPECTED
from the owner's text of the package, UI/WIREFRAMES.md and the RULES (combat.md: 3 actions; defense.md: the morale scale is
used only in combat). Every step goes through the window. Run: python Wp_claude/tests/ui/test_p70e.py"""
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtWidgets import QApplication
except ImportError:
    print("test_p70e: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)
from PySide6.QtCore import QPoint, QRect, Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import demo_characters  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model.character import Character, Item  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p70e")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p70e_")
N, ACTIONS = [0], 3
SIZES = ((1024, 768), (1366, 768), (1920, 1080), (2560, 1440))
HERO = dict(training=5000, trauma=7, hit_die=8, hp_rolls=(8,), hp_current=8)


def ru(key, **p):
    return i18n.t(key, "ru", **p)


def pump(n=4):
    for _ in range(n):
        QAPP.processEvents()


def started(ch=None, size=(1366, 768), **kw):
    N[0] += 1
    s = Session(os.path.join(TMP, str(N[0]), "c"), os.path.join(TMP, str(N[0]), "s"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    w.set_setting("hints_off", True)
    s.new("Hero", ch if ch is not None else Character(**dict(HERO, **kw)))
    w.resize(*size)
    w.show()
    w.character_changed()
    pump()
    return s, w


def click(widget):
    QTest.mouseClick(widget, Qt.LeftButton, Qt.NoModifier, widget.rect().center())
    pump()


# ------------------------------------------------------------------ D: OT by click
def _ot(w):
    """(is the window "Injuries" made, is its OT field focused, what it says, what is chosen in it); forgets it. The quiet
    window of the tests makes a window without showing it."""
    pw = w.page_windows.pop("injuries", None)
    if pw is None:
        return None
    e = pw.page.ot_edit
    return pw.page_id == "injuries", pw.focusWidget() is e, e.text(), e.selectedText()


def _ot_click():
    s, w = started()
    click(w.blocks["identity"].state.cells["ot"])                    # the header
    out = [_ot(w)]
    strip = w.blocks["bottom_strip"]
    strip.set_main(True)                                              # a header without room: the strip
    strip.show()
    click(strip.cells[(0, "ot")])
    out.append(_ot(w))
    w.actions["character_sheet"].trigger()                            # the sheet (F2)
    sheet = w.page_windows["character_sheet"]
    row = next(r for r in sheet.findChildren(object) if type(r).__name__ == "SheetRow" and r.row.number == "ot")
    click(row.value)
    out.append(_ot(w))
    tips = [ru("tip.click_ot") in x.toolTip() for x in (w.blocks["identity"].state.cells["ot"], strip.cells[(0, "ot")])]
    return out, tips


S.case("ot-click", "owner, part D: wherever OT is shown (header, strip, sheet) a click opens 'Travmy' with the OT field "
       "focused; the hover says so", ([(True, True, "7", "7")] * 3, [True, True]))(_ot_click)


def _ot_save():
    s, w = started()
    got = []
    for typed in ("5", "+2", "-10"):
        click(w.blocks["identity"].state.cells["ot"])
        p = w.page_windows["injuries"].page
        p.ot_edit.clear()
        QTest.keyClicks(p.ot_edit, typed)
        QTest.keyClick(p.ot_edit, Qt.Key_Return)
        pump()
        got.append((s.character.trauma, w.blocks["identity"].state.cells["ot"].text()))
    s.undo()
    return got, s.character.trauma


S.case("ot-save", "part D: the field sets OT: 5; +2 = 7; -10 = 0 (never below 0); one undo step back = 7",
       ([(5, "\u041e\u0422 5"), (7, "\u041e\u0422 7"), (0, "\u041e\u0422 0")], 7))(_ot_save)


# ------------------------------------------------------------------ E: the header
def _header():
    s, w = started()
    idb, head = w.blocks["identity"], w.board.header
    name, stats = idb.name, idb.ability
    nx = name.mapTo(head, QPoint(0, 0)).x() + name.width()
    sx = stats.mapTo(head, QPoint(0, 0)).x()
    xx = w.blocks["experience_strip"].mapTo(head, QPoint(0, 0)).x()
    under = idb.state.mapTo(head, QPoint(0, 0)).y() >= name.mapTo(head, QPoint(0, 0)).y() + name.height()
    texts = [idb.state.cells[k].text() for k in ("ot", "pain", "morale", "load")]
    return 0 <= sx - nx <= head.width() // 4, sx < xx, under, w.blocks["bottom_strip"].isHidden(), texts


S.case("header", "owner, part E: the 6 stats stand beside the name block, the experience after them; OT, pain, morale and the "
       "weight under the name, and then no bottom strip (Str 10: 109 L at most, gear.md)",
       (True, True, True, True, ["\u041e\u0422 7", "\u25bc \u0411\u043e\u043b\u044c 0", "\u041c\u043e\u0440\u0430\u043b\u044c 0",
                                 "\u0412\u0435\u0441 0 / 109"]))(_header)


def _morale():
    s, w = started()
    cell = w.blocks["identity"].state.cells["morale"]
    click(cell)
    out = w.sources.number, s.character.morale_scale
    w.blocks["combat"].buttons["combat"].click()
    w.answer_int = 7
    click(cell)
    stored = s.character.morale_scale
    s.set_editor_mode(True)
    s.dispatch("source_add", number="morale", name="Banner", value=1)
    s.set_editor_mode(False)
    pump()
    tip = cell.toolTip()
    w.sources.close()
    w.sources = None
    QTest.mouseClick(cell, Qt.RightButton)
    pump()
    m = s.view("combat")["morale"]
    return out, stored, cell.text(), (ru("tip.click") in tip, "+%d" % m["bonus"] in tip, m["bonus"]), w.sources.number


S.case("morale", "owner: morale = the FINAL number, a click changes it: in combat the scale 7 and a "
       "banner +1 = +8, the hover names the bonus to the rolls (8 / 2 = 4, defense.md), the right button the "
       "sources; out of combat the scale is not used: the click shows the sources",
       (("morale", 0), 7, "\u041c\u043e\u0440\u0430\u043b\u044c +8", (False, True, 4), "morale"))(_morale)


def _speed():
    s, w = started()
    par = w.blocks["parameters"]
    before = par.cells["speed"].value.text(), "load" in par.cells
    s.set_editor_mode(True)
    s.dispatch("add_entry", collection="items", record=Item("boots", "Boots", slot="feet", equipped=True,
                                                           effects_off=(Effect("speed", 10, "enhancement"),)))
    s.set_editor_mode(False)
    pump()
    return before, par.cells["speed"].value.text()


S.case("speed", "owner: the load left the Parameters, the speed took its place: 20 ft, with the boots +10 = 30 (the number of "
       "now)", (("20", False), "30"))(_speed)


# ------------------------------------------------------------------ E: the actions panel
def _squares():
    s, w = started()
    c = w.blocks["combat"]
    first = len(c.squares), len(c.reaction_squares)
    w.blocks["tabs"].select("training")
    pump()
    bar = w.blocks["tabs"].pages["training"].purchases
    bar.choose("buy_reaction")
    bar.buy()
    pump()
    w.blocks["tabs"].select("skills")         # package 79: the training tab may take the whole window
    pump()
    bought = len(c.reaction_squares) - first[1]
    s.set_editor_mode(True)
    s.dispatch("add_entry", collection="items", record=Item("ring", "Ring", slot="fingers", equipped=True, effects_off=(
        Effect("actions_max", 2), Effect("reactions", 3))))
    s.set_editor_mode(False)
    pump()
    more = len(c.squares), len(c.reaction_squares) - first[1]
    cut = [b.text() for b in c.squares + c.reaction_squares if not b.isVisible() or b.width() < 24 or b.height() < 24]
    c.squares[4].click()
    pump()
    return first[0], bought, more, cut, s.view("combat")["actions"]["current"]


S.case("squares", "owner: the action squares = 3 + effects (+2 = 5), the reaction squares = the bought ones + effects (+1, then +3 "
       "more); all of them are on the screen and work (5 - 1 = 4 actions left)",
       (ACTIONS, 1, (5, 4), [], 4))(_squares)


def _rare():
    s, w = started()
    c = w.blocks["combat"]
    texts = [b.text() for b in c.buttons.values()]
    acts = c.open_rare()
    s.dispatch("set_value", resource="hp", value=1)
    level = s.character.attention
    acts["cycle"].trigger()
    pump()
    c.buttons["rest"].click()
    return (any(ru("tab.skills") in t for t in texts), [k for k in acts if not k.startswith("http")],
            sum(k.startswith("http") for k in acts) >= 1, s.character.log[-1].command, s.character.attention - level,
            "rest" in w.page_windows)


S.case("rare", "owner: no button 'Navyki' in the panel; the end of the cycle and the rules under ONE button (the end of the "
       "mission only where the rule set has it); the cycle works from there: attention +1 (narrative.md, level 1); 'Otdyh' "
       "opens its window", (False, ["cycle"], True, "end_cycle", 1, True))(_rare)


# ------------------------------------------------------------------ E: the tabs
def _more():
    out = []
    for size in SIZES:
        s, w = started(demo_characters.clementine(), size)
        t = w.blocks["tabs"]
        row = [t.tabs[i] for i in t.bar.row_list[0]]
        ids = row + [t.tabs[i] for i in t.bar.over]
        out.append((len(ids), bool(t.bar.over) == t.bar.more.isVisible(), row[:2],
                    (t.bar.more if t.bar.over else t.bar.buttons[t.bar.row_list[0][-1]]).geometry().right() < t.bar.width()))
        last = not t.bar.over
    acts = t.open_more()
    w.resize(1024, 768)
    pump()
    acts = t.open_more()
    acts["training"].trigger()                  # a tab from the menu: it is open and its button stands in the row
    pump()
    shown = t.tab, t.tabs.index("training") in t.bar.row_list[0], "catalogs" in acts and "settings" in acts
    acts["settings"].trigger()
    return out, last, shown, "settings" in w.page_windows


S.case("more", "owner: 'Esche' only when the tabs do not fit (at 2560 all 15 stand in the row, no 'Esche'); nothing is cut; a tab "
       "chosen there comes into the row; the catalog and the settings are there too",
       ([(15, True, ["skills", "spells"], True)] * 4, True, ("training", True, True), True))(_more)


# ------------------------------------------------------------------ E: the sizes
def _rects(w):
    shown = [(k, QRect(b.geometry())) for k, b in w.board.parts.items() if b.isVisible()]
    return shown + [("header", QRect(w.board.header.geometry()))]


def _sizes():
    bad = []
    for cid in ("clementine", "warrior", "heavy"):
        s, w = started(dict(demo_characters.CASES)[cid]())
        for size in SIZES:
            w.resize(*size)
            pump()
            side, down = w.scroll.horizontalScrollBar().maximum(), w.scroll.verticalScrollBar().maximum()
            if side or (down and size[0] > 1024):
                bad.append((cid, size, "scroll", side, down))
            got = _rects(w)
            bad += [(cid, size, a, b) for i, (a, ra) in enumerate(got) for b, rb in got[i + 1:] if ra.intersects(rb)]
            right = max(r.right() for _k, r in got)
            if w.board.width() - 1 - right > 24:
                bad.append((cid, size, "gap on the right", right))
            tabs, ac = w.blocks["tabs"].geometry(), w.blocks["ac_block"].geometry()
            if tabs.right() != right or tabs.x() < ac.right() or w.blocks["resources"].geometry().right() > ac.x():
                bad.append((cid, size, "order"))
        w.close()
    return bad


S.case("sizes", "owner: 1024 never scrolls sideways, 1366x768 not down either, at 1920 no empty gap on the right; the "
       "resources left, the tabs top right, the AC between; no block on another", [])(_sizes)


def _switch():
    s, w = started(size=(1024, 768))
    ac, par = w.blocks["ac_block"], w.blocks["parameters"]
    first = ac.isVisible(), par.isVisible()
    ac.switch["params"].click()
    pump()
    second = ac.isVisible(), par.isVisible()
    w.resize(1366, 768)
    pump()
    return first, second, (ac.isVisible(), par.isVisible())


S.case("switch", "owner: a small window shows the AC OR the parameters, switched like tabs; from 1366 both",
       ((True, False), (False, True), (True, True)))(_switch)


def _fold():
    """The heavy character: what folds in a low window, and that the texts and the buttons keep their size."""
    s, w = started(demo_characters.heavy())
    out = []
    c, quick = w.blocks["combat"], w.blocks["quick_access"]
    for size in ((1920, 1080), (1024, 600)):
        w.resize(*size)
        pump()
        fold = w.board.spec["squeeze"][w.board.level]["fold"]
        out.append((bool(fold), c.folded, quick.one_row, c.buttons["combat"].height(), w.fontMetrics().height()))
    return out[0][:3], out[1][:3], out[0][3:] == out[1][3:]


S.case("fold", "UI/DESIGN_SYSTEM.md section 4 principle 3: in a low window the secondary things fold (the attacks into one button, the quick "
       "access into one row), no text and no button gets smaller", ((False, False, False), (True, True, True), True))(_fold)


def _remeasure():
    """After a change of the font and the scale the blocks stand where a new measuring of everything would put them."""
    out = []
    for size in ((1366, 768), (2560, 1440)):
        s, w = started(size=size)
        for key, value in (("font_size", 16), ("ui_scale", 1.2), ("font_size", 12)):
            w.set_setting(key, value)
            pump()
            now = dict(w.board.done["rects"])
            for b in w.board.parts.values():
                b.stale = True
            w.board.squeezed = None
            w.adapt()
            out.append(now == dict(w.board.done["rects"]))
    return out


S.case("remeasure", "owner P1.5 (package 36): after a change of the font or the scale every block fits its content at once",
       [True] * 6)(_remeasure)


def _table():
    """The table of an open tab: (the empty width on the right, the sideways scroll)."""
    out = []
    for size in SIZES:
        s, w = started(demo_characters.clementine(), size)
        t = w.blocks["tabs"].pages["skills"].table
        head = t.horizontalHeader()
        out.append((0 <= t.viewport().width() - head.length() < 8, t.horizontalScrollBar().maximum()))
        w.resize(size[0] + 200, size[1])
        pump()
        out.append((0 <= t.viewport().width() - head.length() < 8, t.horizontalScrollBar().maximum()))
    return set(out)


S.case("table", "owner: at 1920 no big empty gap on the right, 1024 does not scroll sideways: the columns of a tab take its whole "
       "width and follow the window", {(True, 0)})(_table)


def _wrap():
    """One column a few px too narrow for its name: the row gets two lines, nothing is cut to "..."."""
    from PySide6.QtWidgets import QTableWidget, QTableWidgetItem
    from wp.ui.flow_layout import fill_width, fit_columns
    out = []
    for less in (1, 2, 3, 6, 20):
        t = QTableWidget(1, 2)
        for c, x in enumerate(("Handle: long name", "5")):
            t.setItem(0, c, QTableWidgetItem(x))
        t.show()
        fit_columns(t)
        line = t.rowHeight(0)
        t.setFixedWidth(t.horizontalHeader().length() - less + t.width() - t.viewport().width())
        fill_width(t)
        pump()
        out.append(t.rowHeight(0) >= line + t.fontMetrics().height() - 6)
    return out


S.case("wrap", "design principle 10: a name that does not fit goes to a second line, never '...' (also when a few px are missing)",
       [True] * 5)(_wrap)


def _long_load():
    s, w = started(size=(1366, 768))
    s.set_editor_mode(True)
    s.dispatch("add_entry", collection="items", record=Item("rock", "Rock", slot="back", weight_l=130))
    s.set_editor_mode(False)
    strip = w.blocks["bottom_strip"]
    strip.set_main(True)
    strip.setFixedWidth(1350)
    strip.show()
    pump()
    cells = [c for c in strip.cells.values() if c.isVisible()]
    note = strip.cells[(0, "load")].note
    return len({c.y() for c in cells}), note.width() >= note.fontMetrics().horizontalAdvance(note.text()), \
        ru("load.drag") in note.text() if "load.drag" in i18n.load("ru") else len(note.text()) > 20


S.case("long-load", "owner: the long phrase of the overload stands whole on one line of the strip at 1366", (1, True, True))(_long_load)


def _hint():
    s, w = started()
    w.set_setting("hints_off", False)
    w.actions["second_strip"].trigger()
    pump()
    hint, strip, cols = w.hint.geometry(), w.blocks["bottom_strip"].geometry(), w.blocks["tabs"].geometry()
    above = cols.bottom() < hint.y() and hint.bottom() < strip.y(), hint.width() == strip.width()
    w.hint.button.click()
    pump()
    return above, w.hint.isVisible(), w.blocks["tabs"].geometry().bottom() > cols.bottom()


S.case("hint", "owner: 'Ponyatno!' is a line above the bottom strip; after the click it goes away and the blocks take its place",
       ((True, True), False, True))(_hint)


# ------------------------------------------------------------------ E: the menu, the resources, the saved layout
def _menu():
    s, w = started()
    texts = [a.text() for m in w.menus.values() for a in m.actions()]
    return ru("menu.sheet_editor"), any("\u0416\u0443\u0440\u043d\u0430\u043b \u043e\u043f\u044b\u0442\u0430" in t for t in texts), \
        len(w.menuBar().actions()) >= 5


S.case("menu", "owner: the top menu stays, the item is called 'Redaktor lista...', 'Zhurnal opyta' is gone",
       ("\u0420\u0435\u0434\u0430\u043a\u0442\u043e\u0440 \u043b\u0438\u0441\u0442\u0430...", False, True))(_menu)


def _colour():
    s, w = started()
    out = []
    for theme in ("dark", "light"):
        w.set_setting("theme", theme)
        pump()
        r = w.blocks["resources"].rows["balance"]
        from wp.theme import themes
        want = w.tokens["tube_balance"] if "tube_balance" in w.tokens else None
        out.append((r.marker.isVisible(), want is None or want in r.marker.styleSheet(), r.label.font().bold() or
                    r.label.objectName() == "row_label", r.value.fontMetrics().height()))
    big = out[0][3] > out[1][3]
    return [x[:2] for x in out[:1]] + [out[1][0]], out[0][2], big


S.case("colour", "owner: in the dark theme a marker in the colour of the flask before the name, a bold name, a larger number; "
       "the light theme as before", ([(True, True), False], True, True))(_colour)


def _profile():
    s, w = started()
    def panels(**change):
        old = [dict(i) for i in s.profile("classic")["panels"]]
        return [dict(i, **change.get(i["id"], {})) for i in old if i["id"] not in change.get("drop", ())]
    s.settings("profile_set", mode="classic", pid="default", panels=panels(drop=("quick_access",)))
    w.character_changed()
    pump()
    added = "quick_access" in w.blocks                       # an old saved layout does not know the new block: it is there
    s.settings("profile_set", mode="classic", pid="default", panels=panels(statuses={"visible": False}))
    w.character_changed()
    w.rebuild()
    pump()
    before = json.dumps(s.profile("classic"), sort_keys=True)
    for size in SIZES[:2]:
        w.resize(*size)
        pump()
    return added, "statuses" in w.blocks, before == json.dumps(s.profile("classic"), sort_keys=True), \
        w.scroll.horizontalScrollBar().maximum()


S.case("profile", "a layout saved before package 70 opens (the new quick block is added); a block hidden by the player stays hidden; "
       "nothing is written back by a resize", (True, False, True, 0))(_profile)


if __name__ == "__main__":
    try:
        code = S.run()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)

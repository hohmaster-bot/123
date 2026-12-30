"""Package 69 in the window (offscreen; without PySide6 SKIPPED): the tabs Inventory, Unload, Doll, Base, the lines "Den'gi"
and "Eda", comfort above the maximum, the names of the favourites. EXPECTED from RULES/items_tabs.md and the owner's
text of package 69; every step goes through a button, a click or a typed field, never through a command.
Writes tab_<tab>_<dark|light>.png to Wp_claude/tests/ui_shots/. Run: python Wp_claude/tests/ui/test_p69.py"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QApplication
except ImportError:
    print("test_p69: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model.character import Character, Feat, Item, Usage  # noqa: E402
from wp.ui import slot_icons as si  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402
from wp.ui.tab_doll import PIC_PX  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p69")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p69_")
SHOTS = os.path.join(HERE, "..", "ui_shots")
AC1 = (Effect("ac", 1, "deflection"),)
N = [0]


def ru(key, **p):
    return i18n.t(key, "ru", **p)


def arrows(n=20, **kw):
    return Item("arrows", "Arrows", consumable=True, quantity=n, weight_l=1, pouch=True, **kw)


AXE = Item("axe", "Axe", kind="weapon", hands=1, weight_l=10, hp=8, durability=10, source="own")
RING = Item("ring", "Ring", slot="fingers", effects_off=AC1)
UNARMED = Item("unarmed", "Unarmed", kind="weapon", wkind="unarmed_combat", groups=("contact",), damage_medium="1d3")


def started(*items, **kw):
    N[0] += 1
    s = Session(os.path.join(TMP, str(N[0]), "c"), os.path.join(TMP, str(N[0]), "s"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    s.new("Hero", Character(items=items, **kw))
    w.resize(1280, 800)
    w.show()
    w.character_changed()
    QAPP.processEvents()
    return s, w


def page(w, tab):
    w.blocks["tabs"].select(tab)
    QAPP.processEvents()
    return w.blocks["tabs"].pages[tab]


def pick(p, iid):
    p.select([r[0] for r in p.rows].index(iid))
    return p


def ids(p):
    return [r[0] for r in p.rows]


def cell(p, iid, col):
    return p.table.item(ids(p).index(iid), p.COLS.index(col)).text()


def shown(p):
    return {k for k, b in p.buttons.items() if b.isVisibleTo(p)}


# ---------------------------------------------------------------- A: the bag
@S.case("bag-rows", "part A: the bag shows what is not worn: not the ring on the finger, not the arrows of the unload, not the base "
        "buff, not unarmed combat; the effects in Russian words, no ids", (["axe", "cloak"], True, True))
def _():
    cloak = Item("cloak", "Cloak", slot="back", effects_off=(Effect("save", 1, "resistance"),))
    _s, w = started(UNARMED, AXE, cloak, Item("ring", "Ring", slot="fingers", equipped=True), arrows(), Item("lab", "Lab", base_buff=True))
    p = page(w, "inventory")
    text = cell(p, "cloak", "effects")
    return ids(p), not p.table.item(0, 0).icon().isNull(), "+1" in text and "save" not in text and "resistance" not in text


@S.case("bag-buttons", "part A: only the buttons that fit: an axe goes to the hands, a ring is worn, a potion goes to the unload",
        ((["hands", "to_pouch"], False), (["equip", "to_pouch"], False), ("to_pouch", True)))      # package 101, A9: any thing may go to the unload
def _():
    _s, w = started(AXE, RING, Item("p", "Potion", consumable=True))
    p, out = page(w, "inventory"), []
    for iid, key in (("axe", "hands"), ("ring", "equip"), ("p", "to_pouch")):
        have = shown(pick(p, iid)) & {"hands", "equip", "to_pouch"}
        out.append((sorted(have)[0] if len(have) == 1 else sorted(have), "use" in shown(p)))
    return tuple(out)


@S.case("wear", "part A: Equip puts the ring on the doll: the bag is empty, the AC is 11", ([], 11))
def _():
    s, w = started(RING)
    pick(page(w, "inventory"), "ring").press("equip")
    return ids(page(w, "inventory")), s.view("defense")["modes"]["front"]


@S.case("money-line", "part A: typed 12 -> 12; typed -3: a warning, not a block; 'abc' is not a number: the old value stays",
        (12, -3, True, (-3, "-3", True)))
def _():
    s, w = started()
    line = page(w, "inventory").wealth

    def typed(text):
        line.money.setText(text)
        line.money.editingFinished.emit()
        return s.character.coins
    a, b = typed("12"), typed("-3")
    warned = ru("warning.money_negative") in w.blocks["tabs"].message.text()
    c = typed("abc")
    return a, b, warned, (c, line.money.text(), w.blocks["tabs"].message.text() == ru("gear.money_bad"))


@S.case("money-catalog", "part A: 25; the catalog, a dagger for 1 (package 72), Buy -> 24 on the line", ("24", 24))
def _():
    s, w = started(coins=25)
    cp = open_page(w, "catalogs").page
    cp.kind.setCurrentIndex(cp.kind.findData("weapons"))
    QAPP.processEvents()
    cp.select([getattr(r, "id", None) for r in cp.rows].index("dagger"))
    cp.buttons["buy"].click()
    return page(w, "inventory").wealth.money.text(), s.character.coins


@S.case("food-line", "part A: 6 pieces of 2 L: the line says 12, the load 12; Drop the bag -> 0 and the button says Pick up", (True, 12, 0, True))
def _():
    s, w = started()
    p = page(w, "inventory")
    p.wealth.count.setValue(6)
    p.wealth.weight.setValue(2)
    said, load = "12" in p.wealth.food_total.text(), s.view("items")["load"]["carried_l"]
    p.press("drop_bag")
    return said, load, s.view("items")["load"]["carried_l"], p.buttons["drop_bag"].text() == ru("gear.pick_bag")


@S.case("durability", "part A: the axe 8 of 8, hardness 10: the window hits it for 25 (floor 25 / 10 = 2 notches) -> 6; takes off 1 -> 5; "
        "typed 8 -> 8", ("8 / 8", "6 / 8", "5 / 8", "8 / 8"))
def _():
    _s, w = started(AXE)
    p = page(w, "inventory")
    out = [cell(p, "axe", "durability")]
    for button, number in (("hit", 25), ("harm", 1), (None, 8)):
        pick(p, "axe").press("durability")
        d = w.item_dialog
        if button:
            d.damage.setValue(number)
            getattr(d, button).click()
        else:
            d.value.setValue(number)
            d.accept()
        out.append(cell(p, "axe", "durability"))
    return tuple(out)


# ---------------------------------------------------------------- B: the unload
@S.case("charges", "part B: arrows 20: -1 -> 19; +1 -> 20; Set 5 -> 5", ("19", "20", "5"))
def _():
    _s, w = started(arrows())
    p, out = page(w, "pouch"), []
    for key in ("minus", "plus", "set_charges"):
        pick(p, "arrows").press(key)
        if key == "set_charges":
            w.item_dialog.number.setValue(5)
            w.item_dialog.accept()
        out.append(cell(p, "arrows", "charges"))
    return tuple(out)


@S.case("zero-grey", "part B: at 0 the row is grey and stays until Drop", (["arrows"], True, []))
def _():
    s, w = started(arrows(1))
    p = page(w, "pouch")
    pick(p, "arrows").press("minus")
    grey = p.table.item(0, 0).foreground().color().name() == w.theme()["colors"]["muted"].lower()
    left = ids(p)
    w.answer = True
    pick(p, "arrows").press("drop")
    return left, grey, ids(p)


@S.case("zero-gone", "part B: the checkbox ticked in the row: at 0 the item is gone, one click on undo of the "
        "Journal tab brings it back with its piece",
        (False, True, [], ["arrows"], "1"))
def _():
    s, w = started(arrows(1))
    p = page(w, "pouch")
    box = p.table.item(0, p.COLS.index("delete_empty"))
    off = box.checkState() == Qt.Checked
    box.setCheckState(Qt.Checked)
    on = s.character.items[0].delete_when_empty
    pick(p, "arrows").press("minus")
    gone = ids(p)
    page(w, "journal").undo_button.click()
    p = page(w, "pouch")
    QAPP.processEvents()
    return off, on, gone, ids(p), cell(p, "arrows", "charges")


@S.case("to-unload", "part B: from the bag to the unload and back", ("pouch", "bag"))
def _():
    s, w = started(Item("p", "Potion", consumable=True, weight_l=1))
    out = []
    for tab, key in (("inventory", "to_pouch"), ("pouch", "to_bag")):
        pick(page(w, tab), "p").press(key)
        out.append(s.view("items")["gear"]["places"]["p"])
    return tuple(out)


# ---------------------------------------------------------------- C: the doll
@S.case("doll-pictures", "part C: every slot has a picture of its type; a worn item with its own picture shows that one", (23, True, True))
def _():
    s, w = started(RING)
    d = page(w, "doll")
    ok = sum(1 for t in d.tiles.values() if not t.picture.pixmap().isNull())
    pick(page(w, "inventory"), "ring").press("equip")
    w.answer_path = os.path.join(ROOT, "Wp_claude", "tests", "ui_shots", "dark.png")
    d = page(w, "doll")
    d.click("fingers")
    d.choices[ru("gear.menu.card")].trigger()
    w.item_dialog.press("picture")
    page(w, "doll")
    own = si.own_pixmap(s, "ring", PIC_PX)
    return ok, own is not None, d.tiles["fingers"].picture.pixmap().toImage() == own.toImage()


@S.case("doll-click", "part C: a click on the empty slot lists the ring, a choice puts it on; a click on the filled slot takes it off",
        ("ring", "", "bag"))
def _():
    s, w = started(RING)
    d = page(w, "doll")
    d.tiles["fingers"].click()
    d.choices["Ring"].trigger()
    on = d.held["fingers"]
    d.tiles["fingers"].click()
    d.choices[ru("gear.menu.take_off", name="Ring")].trigger()
    return on, d.held["fingers"], s.view("items")["gear"]["places"]["ring"]


@S.case("doll-no-base-item", "an immaterial item (the base) and a slotless thing (the bag) are not offered for any slot of the doll", [])
def _():
    _s, w = started(Item("lab", "Lab", base_buff=True), Item("book", "Lab book"))
    d = page(w, "doll")
    out = []
    for e in d.tiles:
        if e != "belt_pouch":
            d.click(e)
            out += [(e, t) for t in d.choices if "Lab" in t]
    return out


@S.case("doll-layout", "part C: the wide tab has the figure, the narrow one the grid without it; nothing sticks out sideways",
        ((False, True), (True, True)))
def _():
    _s, w = started(RING)
    d = page(w, "doll")
    out = []
    for big in (False, True):
        if big:
            w.resize(1920, 1080)
            QAPP.processEvents()
            d = page(w, "doll")
            d.toggle_expand()
            QAPP.processEvents()
            QAPP.processEvents()
        wide = d.scroll.viewport().width()
        out.append((d.figure.isVisibleTo(d), all(t.geometry().right() <= wide for t in d.tiles.values())))
    return tuple(out)


@S.case("unarmed", "part C: unarmed combat is ready with both hands busy, is no bag item; Edit makes a version beside it, the base card stays; "
        "the version is deleted",
        (["unarmed"], [], ["unarmed", "unarmed_2"], "items_unarmed", ["unarmed"]))
def _():
    big = Item("big", "Big", kind="weapon", hands=2, in_hands=True, hand="right")
    _s, w = started(UNARMED, big)
    d = page(w, "doll")
    first, bag = list(d.ready_tiles), ids(page(w, "inventory"))
    d = page(w, "doll")
    d.ready_tiles["unarmed"].click()
    form = d.copy_ready()
    both = list(d.ready_tiles)
    w.answer = True
    d.click_ready("unarmed_2")
    d.choices[ru("gear.menu.delete_copy")].trigger()
    return first, bag, both, getattr(form, "form", form), list(d.ready_tiles)


# ---------------------------------------------------------------- D: the base
@S.case("base-item", "an immaterial ring is on the Base tab with 'gives a bonus'; no Equip, no Take to bag; AC 11",
        (["r"], True, set(), 11))
def _():
    s, w = started(Item("r", "Ring", base_buff=True, effects_off=AC1))
    p = pick(page(w, "base"), "r")
    return ids(p), cell(p, "r", "base_buff") == ru("gear.base_bonus"), shown(p) & {"equip", "hands", "take"}, s.view("defense")["modes"]["front"]


@S.case("base-store", "part D: a chest 100 L, 2 slots: To base -> load 0, the counter 2 / 5, 'stored'; Take -> load 100, 0 / 5",
        ((0, True, True), (100, True)))
def _():
    s, w = started(Item("chest", "Chest", slot="back", weight_l=100, base_slot_cost=2))
    pick(page(w, "inventory"), "chest").press("to_base")
    p = page(w, "base")
    a = (s.view("items")["load"]["carried_l"], "2 / 5" in p.buy_slots.text(), cell(p, "chest", "base_buff") == ru("gear.base_stored"))
    pick(p, "chest").press("take")
    return a, (s.view("items")["load"]["carried_l"], "0 / 5" in p.buy_slots.text())


@S.case("base-over", "part D: 6 slots of 5: the mark on the counter and a warning line, not a block", (True, True))
def _():
    _s, w = started(Item("big", "Big", slot="back", base_slot_cost=6))
    pick(page(w, "inventory"), "big").press("to_base")
    said = w.blocks["tabs"].message.text()
    return bool(said), chr(0x26a0) in page(w, "base").buy_slots.text()


@S.case("base-buy", "part D: a click on the counter opens the purchase window of the base slot, the same as on Training", ("PurchaseDialog", True))
def _():
    _s, w = started(training=5000)
    p = page(w, "base")
    p.buy_slots.click()
    d = getattr(w, "purchase_dialog", None) or next((x for x in QAPP.topLevelWidgets() if type(x).__name__ == "PurchaseDialog"), None)
    return type(d).__name__, "tr_base_point" in str(getattr(d, "pid", ""))


# ---------------------------------------------------------------- E, Q485, Q486
@S.case("favourites", "part E: the favourites show the names of the records, a nameless one the name of the catalog entry; never an id",
        ["Iron Will", "Arrow Trick", "\u041f\u044b\u043b\u0430\u044e\u0449\u0438\u0439 \u0432\u0437\u0433\u043b\u044f\u0434"])
def _():
    burning = Feat(fid="burning_gaze")
    s, w = started(feats=(Feat(fid="iron_will", title="Iron Will"), Feat(fid="x_1", title="Arrow Trick"), burning),
                   favorites=("feat:iron_will", "feat:x_1", "feat:burning_gaze"))
    return list(w.blocks["favorites"].chips)


@S.case("comfort-over", "Q485: comfort 13 of 10: the strip of the temporary HP shows 3; 10 of 10: none; HP keeps its own temporary 4",
        ((3, 0), 4))
def _():
    s, w = started(comfort_current=13, hp_current=1, temp_hp=4)
    res = w.blocks["resources"]
    over = res.rows["comfort"].tube.temp
    s.dispatch("set_value", resource="comfort", value=10)
    w.character_changed()
    return (over, res.rows["comfort"].tube.temp), res.rows["hp"].tube.temp


@S.case("comfort-pixels", "Q485: the strip is really drawn with the colour of the temporary HP", (True, False))
def _():
    s, w = started(comfort_current=13)
    out = []
    for value in (13, 10):
        s.dispatch("set_value", resource="comfort", value=value)
        w.character_changed()
        QAPP.processEvents()
        tube = w.blocks["resources"].rows["comfort"].tube
        img = tube.grab().toImage()
        want = w.theme()["colors"]["temp_hp"].lower()
        out.append(any(img.pixelColor(x, y).name() == want for x in range(img.width()) for y in range(img.height())))
    return tuple(out)


@S.case("attention-word", "Q486: the attention is called Vnimanie, without OV; OV = ochki vremeni", (False, False, True))
def _():
    ov = chr(0x41e) + chr(0x412)
    return ov in ru("account.attention", n=1), ov in ru("account.attention_name"), ru("resource.ov").startswith(ov)


# ---------------------------------------------------------------- the pictures of the tabs
def sample():
    tower = Item("lab", ru("gear.new_base_title"), base_buff=True, effects_off=(Effect("skill:magic_art", 2, "circumstance"),), base_slot_cost=2)
    return (UNARMED, Item("sword", "Longsword", kind="weapon", hands=1, weight_l=20, in_hands=True, hand="right", hp=10, hp_current=7,
                          durability=10),
            Item("helm", "Helm of focus", slot="head", equipped=True, weight_l=5, effects_off=(Effect("skill:perception", 2, "competence"),)),
            Item("mail", "Chain mail", armor=4, weight_l=80, equipped=True, hp=20, durability=10),
            Item("ring", "Ring of guard", slot="fingers", activation_day=2, effects_off=AC1),
            Item("cloak", "Cloak", slot="back", weight_l=5, effects_off=(Effect("save", 1, "resistance"),), requirements="Int 13"),
            Item("axe", "Axe", kind="weapon", hands=1, weight_l=10, hp=8, hp_current=3, durability=10, source="own"), arrows(14),
            Item("scroll", "Scroll of Burning Gaze", consumable=True, quantity=0, pouch=True),
            Item("potion", "Potion", consumable=True, quantity=3, weight_l=1, pouch=True, delete_when_empty=True), tower,
            Item("chest", "Chest", slot="back", carried=False, weight_l=100))


@S.case("shots", "the screenshots of the four tabs, dark and light, normal and expanded doll", 10)
def _():
    _s, w = started(*sample(), coins=125, food_count=6, food_weight_l=2)
    w.resize(1920, 1080)
    ok = 0
    for theme in ("dark", "light"):
        w.choose_theme(theme)
        for tab in ("inventory", "pouch", "doll", "base"):
            p = page(w, tab)
            p.toggle_expand()
            QAPP.processEvents()
            QAPP.processEvents()
            path = os.path.join(SHOTS, "tab_%s_%s.png" % (tab, theme))
            ok += bool(w.blocks["tabs"].grab().save(path, "PNG"))
            p.toggle_expand()
            QAPP.processEvents()
        page(w, "doll")
        ok += bool(w.blocks["tabs"].grab().save(os.path.join(SHOTS, "tab_doll_narrow_%s.png" % theme), "PNG"))
    return ok


if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)

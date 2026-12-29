"""WALK 95 (package 95), short: three heroes and a new one through the window, every step a press of the mouse on a widget that can be seen, the
numbers compared after it. Not in run_all. ASCII only. Run: python Wp_claude/tests/live/p95_walk.py [folder for the pictures]"""
import os
import sys
import traceback
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
for part in ("ui", "core"):
    sys.path.insert(0, os.path.join(HERE, "..", part))
import _ns_kit as nsk  # noqa: E402
from PySide6.QtCore import QPoint, Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

from wp.app import gear_data as gd  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.core.damage import Pool  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else ""
FAILED = []


class Unseen(Exception):
    pass


def click(b, button=Qt.LeftButton):
    """Only what a player can see and press."""
    nsk.settle(1)
    if not b.isVisible() or not b.isEnabled():
        raise Unseen("%s: visible %s, enabled %s" % (nsk.text(b), b.isVisible(), b.isEnabled()))
    p = b.parentWidget()
    while p is not None and not hasattr(p, "ensureWidgetVisible"):
        p = p.parentWidget()
    if p is not None:
        p.ensureWidgetVisible(b)
        nsk.settle(1)
    if b.visibleRegion().isEmpty():
        raise Unseen("%s lies outside of its place" % nsk.text(b))
    QTest.mouseClick(b, button, Qt.NoModifier, QPoint(min(12, b.width() // 2), b.height() // 2))
    nsk.settle(2)


def in_card(w, key):
    """A button of the small card (a quiet window makes it without showing it)."""
    b = w.card.buttons[key]
    if not b.isEnabled():
        raise Unseen("%s is grey: %s" % (key, b.toolTip()))
    b.click()
    nsk.settle(2)


def step(name, do, check=True):
    try:
        got = do()
        ok = got == check
        print("%s %s%s" % ("ok  " if ok else "FAIL", name, "" if ok else ": %r, expected %r" % (got, check)))
    except Exception as e:                             # noqa: BLE001 - the walk goes on
        ok = False
        print("FAIL %s: %s: %s" % (name, type(e).__name__, e))
        if os.environ.get("WALK_TRACE"):
            traceback.print_exc()
    if not ok:
        FAILED.append(name)


def tab(w, name):
    t = w.blocks["tabs"]
    group = t.group_of(name)
    click(t.group_buttons[group])
    if name in t.page_buttons and t.tab != name:
        click(t.page_buttons[name])
    return t.pages[name]


def picture(w, name):
    if OUT:
        nsk.settle(3)
        w.grab().save(os.path.join(OUT, name + ".png"))


# ------------------------------------------------------------------ the wizard
def wizard():
    s, w = nsk.window("wizard20")
    s.character = replace(s.character, mana=Pool(24, 24))
    w.character_changed()
    a = lambda: s.character          # noqa: E731

    def learn():
        assert s.dispatch("edit_sheet", training=500).ok
        entry = next(e for e in ui_data.catalog_all(s, "spells") if e["id"] == "scorching_ray")
        r = s.dispatch("catalog_buy", **ui_data.take_params(s, "spells", entry["id"]))
        w.character_changed()
        return r.ok and a().training < 500

    def ray():
        p, sp = tab(w, "spells"), next(x for x in a().spells if x.name == "Scorching Ray")
        mana = a().mana.current
        click(p.rows_of[sp.spid]["hit"])
        free = a().mana.current == mana
        click(p.rows_of[sp.spid]["cast"])
        return free, mana - a().mana.current > 0

    def dry():
        s.character = replace(a(), mana=Pool(0, 24))
        w.character_changed()
        nsk.settle(1)
        p, sp = tab(w, "spells"), next(x for x in a().spells if x.name == "Scorching Ray")
        b = p.rows_of[sp.spid]["cast"]
        return b.isEnabled(), bool(b.toolTip())
    step("wizard: learns a spell for training", learn)
    step("wizard: the ray: the throw is free, the cast pays", ray, (True, True))
    step("wizard: no mana: 'Cast' is grey and says why", dry, (False, True))
    picture(w, "walk95_1_wizard")


# ------------------------------------------------------------------ the ranger
def ranger():
    s, w = nsk.window("full_ranger")
    a = lambda: s.character          # noqa: E731
    s.character = replace(a(), training=1000, coins=100, attention=3, trauma=9, ov=2)
    w.character_changed()

    def wound():
        p = tab(w, "summons")
        kept = next(iter(p.cards.values())) if p.cards else {}
        minus = kept.get("hp_minus") or kept.get("minus")
        before = sum(c.hp_current for c in a().creatures)
        click(minus)
        return before - sum(c.hp_current for c in a().creatures)

    def wear():
        p = tab(w, "inventory")
        armor = next(i for i in a().items if i.armor)
        click(p.kept[armor.iid]["main"])
        d = tab(w, "doll")
        return d.held.get("armor") == armor.iid

    def drink():
        potion = next(e for e in ui_data.catalog_all(s, "items") if e.get("consumable") and (e.get("on_use") or e.get("on_use_status")))
        assert s.dispatch("catalog_add", **ui_data.take_params(s, "items", potion["id"])).ok
        w.character_changed()
        it = next(i for i in a().items if i.name == potion["name"])
        p = tab(w, "pouch" if s.view("items")["gear"]["places"][it.iid] == gd.POUCH else "inventory")       # a potion goes to the unload by itself
        words, was = p.kept[it.iid]["main"].text() == w.tr("ns.things.do.use"), it.quantity
        click(p.kept[it.iid]["main"])
        return words, was - next((i.quantity for i in a().items if i.iid == it.iid), 0) == 1

    def train():
        p, was = tab(w, "training"), a().training
        prices = []
        for key in ("buy_armor_grade", "buy_shield_grade", "buy_skill_rank"):
            prices.append(int(p.kept[key]["buy"].text()))
            click(p.kept[key]["buy"])
        return was - a().training == sum(prices), len(prices)

    def undo():
        s.undo(3)
        w.character_changed()
        return a().training

    def cycle():
        p = tab(w, "downtime")
        click(p.kept["attention_str_ot"]["do"])
        spent = a().attention
        click(p.ends["end_cycle"])
        asked = a().ov
        click(p.ends["end_cycle"])
        return spent, asked, a().ov, a().attention > spent

    def hero():
        p = tab(w, "class")
        fid = next(f.fid for f in a().feats if f.source.startswith("class:"))
        click(p.kept[fid]["name"])
        on = "text" in p.kept[fid]
        click(p.kept[fid]["name"])
        tab(w, "injuries")
        q = w.blocks["tabs"].pages["injuries"]
        click(q.kept["take"]["light"])
        return on, len(a().injuries)
    step("ranger: one creature is wounded by the arrow of its card", wound, 1)
    step("ranger: puts the armor on, it stands on the doll", wear)
    step("ranger: drinks a potion", drink, (True, True))
    step("ranger: trains three things by their prices", train, (True, 3))
    step("ranger: three undos give the training back", undo, 1000)
    picture(w, "walk95_2_training")
    step("ranger: attention for pain, the end of the cycle asks once", cycle, (2, 2, 0, True))
    step("ranger: an ability unfolds; a light injury for pain", hero, (True, 1))
    picture(w, "walk95_3_injuries")


# ------------------------------------------------------------------ a new hero, the scout, the sheet
def new_hero():
    s, w = nsk.window("empty")
    from wp.ui import creation_window as cwn
    from wp.ui import creation_widgets as cw
    d = cwn.open_creation(w)
    d.resize(1100, 700)
    d.show()
    nsk.settle(3)
    find = lambda key: next(b for b in d.pages[d.step].findChildren(cwn.QWidget) if b.property(cw.FOCUS) == key)       # noqa: E731

    def basics():
        d.pages[0].name_field.setText("Walker")
        d.pages[0].name_field.editingFinished.emit()
        nsk.settle(2)
        click(d.next_button)
        return d.buttons[0].chosen, d.step

    def race():
        click(find("race_azana"))
        nsk.settle(2)
        said = "\u2192" in d.now.rows["hp"].text()
        click(d.next_button)
        return said, d.step

    def cls():
        click(find("class_skaut"))
        nsk.settle(3)
        click(d.next_button)
        return d.session.character.class_info is not None, d.step

    def train():
        left = d.session.character.training
        b = next(b for b in d.pages[3].findChildren(cwn.QPushButton) if b.text() == "100" and b.isEnabled())
        click(b)
        nsk.settle(3)
        return left - d.session.character.training

    def create():
        for _i in range(2):
            click(d.next_button)
        d.answer_choice = "create"
        click(d.create_button)
        nsk.settle(3)
        return s.name, s.character is not None and s.character.race_id or s.character.race_name != ""

    def sheet():
        from wp.ui.sheet_window import open_sheet
        dlg = open_sheet(w)
        dlg.resize(1300, 720)
        dlg.show()
        nsk.settle(3)
        path = os.path.join(nsk.TMP, "walk.pdf")
        w.answer_path = path
        click(dlg.pdf)
        four = dlg.four
        if OUT:
            dlg.grab().save(os.path.join(OUT, "walk95_4_sheet.png"))
        dlg.close()
        return four, os.path.getsize(path) > 5000
    step("new hero: the name, next", basics, ("Walker", 1))
    step("new hero: the race moves the numbers at once", race, (True, 2))
    step("new hero: the class", cls, (True, 3))
    step("new hero: buys for the price on the button", train, 100)
    step("new hero: Create on the last step, the character is open", create, ("Walker", True))
    step("the sheet: four columns, the PDF is written", sheet, (True, True))
    picture(w, "walk95_5_new")


for part in (wizard, ranger, new_hero):
    try:
        part()
    except Exception as e:                             # noqa: BLE001
        FAILED.append(part.__name__)
        print("FAIL %s stopped: %s: %s" % (part.__name__, type(e).__name__, e))
print("p95_walk: failed %d %s" % (len(FAILED), FAILED))
sys.exit(1 if FAILED else 0)

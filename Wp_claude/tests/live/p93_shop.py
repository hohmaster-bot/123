"""Package 93 stage 5: two heroes of Ranniag from nothing with the REAL mouse. Archer: 20 mz, the common shop, "Crossbows" from the list of
the training to Experienced, shoots and loads. Warrior: the longsword of the shop, Pressing, a parry with the hardness +3, a thing of
a brand beside the shop. Run (nobody touches the mouse): python Wp_claude/tests/live/p93_shop.py [--quiet]. ASCII only."""
import p92_mouse as live
import p92_five as five
import p82_creation as p82
from PySide6.QtCore import Qt

from wp.app import strikes as st
from wp.app import ui_data
from wp.model import items as itm

SHOP = "rn_common"
ARCHER = dict(name="Archer", things=(("weapons", "rn_light_crossbow"), ("weapons", "rn_arrows"), ("armor_shields", "rn_padded")), group="rn_crossbows", iid="rn_light")
WARRIOR = dict(name="Warrior", things=(("weapons", "rn_longsword"),), group="rn_heavy_blades")
FOUND = five.FOUND


def check(name, what, got, want):
    print("   ", what, ascii(got))
    if got != want:
        FOUND.append((name, what, "got", got, "want", want))


def create(p, h):
    p.open()
    five.pick(p, "rules", "ranniag")
    p.win.session.change(name=h["name"], scores=dict(five.SCORES), money=20)
    five.settle()
    p.step(1)
    races = p82.cv.races(p.win.session)
    p.press("race_" + races[0][0])
    p.step(2)
    p.press("class_skaut")
    p.step(5)
    left = 20
    for kind, eid in h["things"]:
        five.pick(p, "kind", kind)
        five.pick(p, "seller", SHOP)
        page = p.win.pages[5]
        shown = [t for t in page.found if t.seller == SHOP]
        row = next(i for i, t in enumerate(shown) if t.eid == eid)
        left -= shown[row].price
        p.press("buy%d" % row)
        check(h["name"], "bought " + eid, round(p.win.session.character.coins, 2), round(left, 2))
    p.main.answer_choice = p.win.answer_choice = "create"
    p.click(p.win.create_button)
    p.main.show()
    p.main.resize(1366, 728)
    five.settle()
    assert p.session.name == h["name"], p.win.messages[-2:]


def train(p, h, level):
    """The group from the catalog into the sheet, its grades by the button of the weapon tab."""
    s = p.session
    five.ok(p, h, "training", s.dispatch("edit_sheet", training=5000))
    entry = ui_data.catalog_entry(s, "weapon_groups", h["group"])
    for _n in range(level):
        five.ok(p, h, "grade", s.dispatch("buy_weapon_grade", wid=h["group"], entry=entry))


def attack_rows(p):
    from wp.app import attack_rows as ar
    return {r["id"]: r for r in ar.rows(p.session)}


def play(p, h):
    s, w = p.session, p.main
    things = {i.source.split(":")[-1]: i for i in s.character.items}
    five.wear(p, h, things[h["things"][0][1]], "hands")
    train(p, h, 4)
    five.press_text(p, h, "combat", "combat")
    if h is ARCHER:
        archer(p, h, things["rn_light_crossbow"].iid)
    else:
        warrior(p, h, things["rn_longsword"].iid)


def archer(p, h, iid):
    s, w = p.session, p.main
    row = next(r for r in attack_rows(p).values() if r["weapon"] == iid)
    check(h["name"], "range at Experienced", row["range_ft"], 60)
    name = s.character.item(iid).name
    five.strike(p, h, name)
    first = st.damage(w.tr, s, st.last(w.tr, s))[0]
    check(h["name"], "the first shot is maximal", first.startswith("/r 8"), True)
    check(h["name"], "empty after the shot", attack_rows(p)[row["id"]]["empty"], True)
    five.ok(p, h, "load", s.dispatch("reload_weapon", iid=iid))
    five.strike(p, h, name)
    check(h["name"], "the second is thrown", "1d8" in st.damage(w.tr, s, st.last(w.tr, s))[0], True)


def warrior(p, h, iid):
    s, w = p.session, p.main
    r = attack_rows(p)["rn_heavy_blades.pressing"]
    check(h["name"], "Pressing is open", (bool(r["available"]), any(not n for n in r["needs"])), (True, True))
    for damage, left in ((12, 0), (13, 1)):          # hardness 10 + 3
        have = itm.hp_current(s.character.item(iid))
        from wp.ui import item_dialogs
        dlg = item_dialogs.parried(w, w.blocks["combat"].run, s.character.item(iid))
        dlg = dlg if dlg is not None and hasattr(dlg, "parry") else next(x for x in p82.QAPP.topLevelWidgets() if hasattr(x, "parry"))
        dlg.damage.setValue(damage)
        check(h["name"], "the tick of the parry", dlg.parry.isChecked(), True)
        hit = dlg.hit
        live.click(hit, Qt.LeftButton)
        five.settle()
        check(h["name"], "parried %d" % damage, have - itm.hp_current(s.character.item(iid)), left)
        dlg.close()


def one(p, h):
    create(p, h)
    play(p, h)


if __name__ == "__main__":
    five.HEROES, five.create, five.play = (ARCHER, WARRIOR), create, play
    if "--quiet" in live.sys.argv:
        live.click, live.key = five.QTest.mouseClick, five.QTest.keyClick
        five.main()
    else:
        live.main([])

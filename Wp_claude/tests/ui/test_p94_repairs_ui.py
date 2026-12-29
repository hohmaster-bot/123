"""Package 94 C5, C6, C8, C9 (the check of part A) in the window: one way of a parry into the weapon, a shown card follows its number,
the question of a bow names what is taken, the small card at every number of an attack. Numbers by hand from RULES.
Run: python Wp_claude/tests/ui/test_p94_repairs_ui.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "core")]
import _ns_kit as nsk  # noqa: E402
import _p74_kit as kit  # noqa: E402
from _runner import Suite  # noqa: E402
from _p75_kit import Keys  # noqa: E402
from PySide6.QtWidgets import QFrame, QWidget  # noqa: E402
from test_p79be import strong  # noqa: E402

from wp.app import quick_card, small_card  # noqa: E402
from wp.app import quick_cells as qc  # noqa: E402
from wp.model import items as itm  # noqa: E402
from wp.ui import hover_card as hc  # noqa: E402
from wp.ui import lite_mode  # noqa: E402
from wp.ui import overlay_win as ow  # noqa: E402
from wp.ui import roll_copy as rc  # noqa: E402
from wp.ui.lite_blocks import LifeBlock  # noqa: E402

S = Suite("test_p94_repairs_ui")
WORDS = "\u041a\u0443\u0434\u0430"      # "Kuda", the row of the damage window


def _parry(w, s, press):
    """hardness 10 + 3 in a parry, 1 HP a full hardness: 13 -> -1."""
    iid = next(i.iid for i in s.character.items if itm.in_hand(i) and i.groups)
    have = itm.hp_current(s.character.item(iid))
    dlg = press(iid)
    if dlg.where != iid:
        dlg.set_where(iid)
    hard = 1 + max(1, s.character.item(iid).durability + s.character.item(iid).parry_hardness)
    dlg.amount.setText(str(hard))
    dlg.apply()
    lost = have - itm.hp_current(s.character.item(iid))
    s.undo()
    dlg.close()
    return lost


@S.case("parry", "C5: the menu of the attack, the quick cell and the wheel, the damage window, the damage window of Lite: the weapon loses 1 HP", [1, 1, 1, 1])
def _():
    s, w = nsk.window("rn_warrior", fight=True)
    run = w.blocks["combat"].run
    bar = w.blocks["resources"]

    def ways(iid):
        next(do for key, do, _t in rc.thing_ways(w, run, iid) if key == "parried")()
        return bar.dialog

    def cell(iid):
        row = next(r for r in qm_attacks(s) if r["weapon"] == iid)
        next(do for key, _t, do, _may in rc.cell_extras(w, run, {"kind": qc.ATTACK, "id": row["id"]}) if key == "parried")()
        return bar.dialog
    out = [_parry(w, s, ways), _parry(w, s, cell), _parry(w, s, lambda _i: bar.open_damage())]
    m = lite_mode.of(w)
    m.hotkeys = ow.Hotkeys(Keys(()))
    w.actions["lite"].trigger()
    kit.settle()
    block = next(b for b in m.lite.findChildren(LifeBlock))
    block.press("hp", "take_damage")
    return out + [_parry(w, s, lambda _i: block.dialog)]


def qm_attacks(s):
    from wp.app import quick_more as qm
    return qm.attacks(s)


@S.case("hints", "C5: the hints name the row of the damage window, none a button that Lite has not", (True, True, False))
def _():
    _s, w = strong("hints")
    a, b = w.tr("resources.hint.damage_to_balance"), w.tr("combat.parried_tip")
    return WORDS in a, WORDS in b, w.tr("layout.act.rare").split()[0] in a


@S.case("follows", "C6: the mouse rests on a number, the number changes: the shown card says the new one; both arrangements", [])
def _():
    bad = []
    for screen in ("new", "old"):
        s, w = nsk.window("clementine", screen=screen, fight=True)
        w.show()
        kit.settle()
        found = [x for x in w.findChildren(QWidget) if x.property(hc.PROP) is not None and x.isVisible() and hc.card_of(x) is not None]
        assert found
        eye = hc.watcher()
        for x in found:
            if not hc.shiboken6.isValid(x) or not x.isVisible() or hc.card_of(x) is None:
                continue
            eye.hide()
            eye.over = x
            eye.show()
            old = eye.shown.card
            hc.attach(x, small_card.Card(("changed", "+1"), old.rows, old.notes, old.more), sides=hc.UNDER)
            if eye.shown is None or eye.shown.card.head != ("changed", "+1"):
                bad.append((screen, x.objectName()))
            hc.attach(x, None)
            if eye.shown is not None:
                bad.append((screen, "gone", x.objectName()))
        w.close()
    return bad


@S.case("ac", "C6: a real change: the card of a side of the AC while the mouse rests", (True, True))
def _():
    s, w = nsk.window("clementine", fight=True)
    w.show()
    kit.settle()
    s.editor_mode = True                   # a row by hand is a change of the editor mode
    cells = [x for x in w.findChildren(QFrame) if x.property(hc.PROP) is not None and x.isVisible() and hc.card_of(x) is not None]

    def change():
        assert s.dispatch("source_add", number="ac:2", name="test", value=3, btype="deflection").ok
        w.character_changed()
        kit.settle()
    old = [hc.card_of(x) for x in cells]
    change()
    cell = next(x for x, card in zip(cells, old) if hc.card_of(x) != card)
    s.undo()
    w.character_changed()
    kit.settle()
    eye = hc.watcher()
    eye.over = cell
    eye.show()
    before = eye.shown.card
    change()
    return eye.shown is not None and eye.shown.card == hc.card_of(cell), eye.shown.card != before


@S.case("cards", "C9: the ten maneuvers, a quick cell, the damage of the log and of the last attack have the card; no range in the card of the hit",
        (10, True, True, True, []))
def _():
    s, w = nsk.window("full_ranger", fight=True)
    tr = w.tr
    from wp.app import number_cards as nc
    from wp.app import standard_rows as sdr
    from wp.app import strikes as st
    rows = sdr.rows(s, tr)
    good = sum(nc.standard(tr, r).head == (r["name"], small_card.signed(r["number"])) for r in rows)
    r = qm_attacks(s)[0]
    cell = quick_card.of(s, tr, {"kind": qc.ATTACK, "id": r["id"]}, "1")
    rc.copy_attack(w, w.blocks["combat"].run, r["id"])
    moment = st.last(tr, s)
    log = nc.of_moment(tr, s, moment)
    far = tr("card.range")
    return (good, cell.head[-1] == small_card.signed(r["to_hit"]) and bool(cell.more), log is not None and bool(log.rows),
            log.head[-1] == st.button_text(tr, s, moment).lstrip("+").replace("-", small_card.MINUS),
            [x["name"] for x in qm_attacks(s) if far in small_card.plain(nc.hit(tr, x))])


@S.case("bow", "C8: without the check the question of a composite bow says 1.5 times the numbers of the card", True)
def _():
    from wp.ui import weapon_ask
    _s, w = strong("bow")
    said = []
    w.ask_int = lambda _t, text, *_a, **_k: said.append(text) or 0
    e = {"name": "Bow", "price_sp": 4, "price_per_str": 3, "shop": "rn_common"}
    weapon_ask.strength(w, {"entry": e, "unchecked": True})
    weapon_ask.strength(w, {"entry": e})
    return said == [w.tr("bow.ask", price=6, more=4.5), w.tr("bow.ask", price=4, more=3)]


if __name__ == "__main__":
    sys.exit(S.run())

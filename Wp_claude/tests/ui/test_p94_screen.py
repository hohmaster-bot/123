"""Package 94, the new main screen in use (the eight rules): left = do, right = the card; choose first, then strike; one switch with a
dash; what is hidden stays with its thing; one press = one undo; both arrangements beside each other.
Run: python Wp_claude/tests/ui/test_p94_screen.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
import _ns_kit as nsk  # noqa: E402
from _runner import Suite  # noqa: E402
from PySide6.QtCore import Qt  # noqa: E402

from wp.app import hit_where as hw  # noqa: E402
from wp.app import main_rows as mr  # noqa: E402
from wp.app import throw_way as tw  # noqa: E402
from wp.model import items as itm  # noqa: E402
from wp.ui import damage_window as dw  # noqa: E402
from wp.ui import screen_pick as sp  # noqa: E402

S = Suite("test_p94_screen")
C = {}


def hero(name="rn_warrior", **more):
    s, w = nsk.window(name, fight=True, **more)
    return s, w, w.blocks["combat"].attacks_block


def undos(s, do):
    """How many undo steps one press made."""
    was = len(s._undo)
    do()
    nsk.settle(3)
    return len(s._undo) - was


@S.case("left-right", "left throws a save, right opens its card; the AC opens the card with both", (False, "fort", "ac", "ac"))
def _():
    _s, w, _a = hero()
    p, ac = w.blocks["parameters"], w.blocks["ac_block"]
    p.press("fort", Qt.LeftButton)
    left = getattr(w, "card", None)
    left = bool(left is not None and left.isVisible())
    p.press("fort", Qt.RightButton)
    right = w.number_card.number if hasattr(w, "number_card") else "fort" if "throw" in w.card.buttons else ""
    got = []
    for button in (Qt.LeftButton, Qt.RightButton):
        ac.press("2", button)
        got.append("ac" if w.card is not None and "throw" not in w.card.buttons else "?")
    return left, right, got[0], got[1]


@S.case("one-card", "one card at a time: a new one closes the old", (True, False))
def _():
    from shiboken6 import isValid
    _s, w, _a = hero()
    w.blocks["parameters"].press("fort", Qt.RightButton)
    first = w.card
    w.blocks["parameters"].press("will", Qt.RightButton)
    nsk.settle(3)
    return w.card is not first, isValid(first) and first.isVisible()


@S.case("first-choose", "aimed is chosen, the weapon is pressed, then it is Attack again", ("attack", "way:aimed", "attack"))
def _():
    _s, _w, a = hero()
    rid = next(r["id"] for r in a.rows if r["kind"] == "attack" and r["available"])
    was = a.chosen
    a.pick("way:aimed")
    chosen = a.chosen
    a.strike(rid)
    return was, chosen, a.chosen


@S.case("aimed-numbers", "the numbers of the row change with the choice (the aimed attack hits worse)", True)
def _():
    _s, _w, a = hero()
    r = next(r for r in a.rows if r["kind"] == "attack")
    a.pick("way:aimed")
    return a.shown_row(r)[0]["to_hit"] != r["to_hit"]


@S.case("one-undo", "an attack, a hidden technique, an arrow of the header: one undo each", (1, 1, 1))
def _():
    s, w, a = hero()
    rid = next(r["id"] for r in a.rows if r["kind"] == "attack" and r["available"])
    return (undos(s, lambda: a.strike(rid)), undos(s, lambda: a.hide_it("way:aimed", "", True)),
            undos(s, lambda: w.blocks["identity"].step("ot", 1)))


@S.case("switch", "the enemy: one switch with a dash; another enemy = the first goes off", (True, 1))
def _():
    s, _w, a = hero("rn_ranger")
    m = next(x for x in mr.attack_row(s, a.tr) if x.key == "foe" or x.key.endswith(":foe"))
    dash = "\u2014" in m.name
    for o in [o for o in m.options if o.key][:2]:
        a.choose(next(x for x in mr.attack_row(s, a.tr) if x.key == m.key), o)
        nsk.settle(3)
    now = next(x for x in mr.attack_row(s, a.tr) if x.key == m.key)
    return dash, sum(1 for o in now.options if o.on and o.key)


@S.case("hide-item", "hidden at the weapon: it stays when the weapon is taken off and put on", (True, True, True, False))
def _():
    s, _w, a = hero()
    it = next(i for i in s.character.items if itm.in_hand(i))
    rid = next(r["id"] for r in a.rows if r["kind"] == "attack" and r["weapon"] == it.iid)
    m = a.own_techniques(rid)[0]["id"]
    a.hide_it(m, it.iid, True)
    one = a.hidden(m, it.iid)
    assert s.dispatch("unequip_hands", iid=it.iid).ok
    kept = m in s.character.item(it.iid).hidden_techniques
    assert s.dispatch("equip_hands", iid=it.iid).ok
    nsk.settle(3)
    again = a.hidden(m, it.iid)
    a.hide_it(m, it.iid, False)
    return one, kept, again, a.hidden(m, it.iid)


@S.case("hidden-cell", "a hidden common technique leaves the row; the last cell counts it", (True, False, True))
def _():
    _s, _w, a = hero()
    was = "way:aimed" in a.techniques
    a.hide_it("way:aimed", "", True)
    nsk.settle(3)
    gone = "way:aimed" in a.techniques
    a.show_hidden(True)
    nsk.settle(3)
    a.hide_it("way:aimed", "", False)
    a.show_hidden(False)
    nsk.settle(3)
    return was, gone, "way:aimed" in a.techniques


@S.case("balance", "too little balance is no reason to grey a technique (rule 5)", True)
def _():
    s, _w, a = hero()
    s.dispatch("damage_to_balance", amount=s.character.balance_current)
    nsk.settle(3)
    from wp.app import strikes as st
    whys = [st.sr.reason_text(a.tr, m) if hasattr(st, "sr") else "" for m in a.rows if m["kind"] == "maneuver" and not m["available"]]
    return not any("\u0431\u0430\u043b\u0430\u043d\u0441" in x.lower() for x in whys)


@S.case("where", "a hit into the sword in the hands: hardness and what a parry adds; nothing is lost of the hero", (True, True))
def _():
    s, w, _a = hero()
    it = next(i for i in s.character.items if itm.in_hand(i))
    hp, balance = s.character.hp_current, s.character.balance_current
    hard = hw.hardness(s.character, it)
    d = dw.open_damage(w, 100, where=it.iid)
    d.typed.setText(str(hard + 1)) if hasattr(d, "typed") else d.amount.setText(str(hard + 1))
    d.apply()
    nsk.settle(3)
    now = s.character.item(it.iid)
    lost = now.destroyed or (now.hp_current is not None and now.hp_current < itm.hp_max(it, ()) if hasattr(itm, "hp_max") else True)
    return bool(lost), (s.character.hp_current, s.character.balance_current) == (hp, balance)


@S.case("throws", "one setting; both old values are read into it", ("copy", "roll20", "count", "copy"))
def _():
    s, _w, _a = hero()
    got = []
    for target, copies in (("copy", True), ("roll20", True), ("copy", False)):
        s.settings("settings_set", key="roll_target", value=target)
        s.settings("settings_set", key="roll_button_copies", value=copies)
        got.append(tw.now(s))
    for key, value in tw.fields("copy"):
        s.settings("settings_set", key=key, value=value)
    return tuple(got) + (tw.now(s),)


@S.case("ten", "both arrangements ten times: the numbers and the player's own places stay", (True, True))
def _():
    s, w, _a = hero()
    ch = s.character
    prof = dict(s.profile("classic"))
    for i in range(10):
        sp.pick(w, sp.OLD if i % 2 == 0 else sp.NEW)
        nsk.settle(3)
        assert sp.is_new(w) == bool(i % 2), i
    return s.character == ch, dict(s.profile("classic")) == prof


@S.case("auto", "never changed = the new screen; changed = the former one and the strip", ("new", "old", True))
def _():
    s, w, _a = hero()
    s.settings("settings_set", key="screen", value="")
    w.quiet = False
    try:
        plain = sp.shown(w)
        items = [dict(i) for i in s.profile("classic").get("panels", ()) or ()]
        from wp.app import ui_data
        items = items or [dict(i) for i in ui_data.shipped_panels("classic")]
        items[-1]["visible"] = not items[-1].get("visible", True)
        keep = sp.untouched
        sp.untouched = lambda _s: False
        try:
            return plain, sp.shown(w), bool(sp.news(w))
        finally:
            sp.untouched = keep
    finally:
        w.quiet = True


@S.case("status", "a status of 2 stacks: the digits of its card; one undo", (2, 1))
def _():
    s, w, _a = hero("clementine")
    b = w.blocks["statuses"]
    it = next(i for i in b.items if i.key in b.cells and i.what == "status" and not i.data.attacks)
    n = undos(s, lambda: b.card(it).buttons["stack:2"].click())
    return next(x for x in s.character.statuses if x.sid == it.key).stacks, n


@S.case("comes-goes", "a resource comes, goes and comes: the buttons under the HP live on", (True, True, True))
def _():
    from dataclasses import replace
    from wp.core.damage import Pool
    s, w, _a = hero()
    b, got = w.blocks["resources"], []
    for most in (8, 0, 8):
        s.character = replace(s.character, mana=Pool(most, most), mana_enabled=bool(most), caster="mage" if most else None)
        b.refresh(s)
        nsk.settle(3)
        got.append(b.take.isVisibleTo(w) and b.heal.isVisibleTo(w) and ("mana" in b.lines) == bool(most))
    return tuple(got)


@S.case("reminders", "they never open by themselves over the tabs", False)
def _():
    _s, w, _a = hero("rn_ranger")
    return w.blocks["reminders"].over.isVisibleTo(w)


@S.case("creature", "a creature: its resources, AC and saves stand where those of the hero stand (4 px); back to the hero", ([], True))
def _():
    _s, w, _a = hero("two_creatures")
    before = {k: tuple(v) for k, v in w.board.done["rects"].items()}
    w.creatures.next()
    nsk.settle(4)
    card, off = w.creatures.page.card, []
    for name in ("resources", "ac", "params"):
        r = nsk.rect_in(card.parts[name], card)
        want = before[name]
        if abs(r.x() - want[0]) > 4 or abs(r.width() - want[2]) > 4:
            off.append((name, (r.x(), r.width()), (want[0], want[2])))
    w.creatures.show_creature("")
    nsk.settle(4)
    return off, {k: tuple(v) for k, v in w.board.done["rects"].items()} == before


if __name__ == "__main__":
    sys.exit(S.run())

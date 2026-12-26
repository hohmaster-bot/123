"""Package 92, point 2: five heroes from nothing through the creation window with clicks (QTest), then each plays: a combat of three
rounds, both rests, levels 2 and 3, a thing from the shop, a quick cell, the wheels, Lite, undo and redo, save, close and open.
Prints a line per hero and level with the numbers of the sheet (they are counted apart in PACKAGE92_REPORT.md).
Run: python Wp_claude/tests/walkthrough/p92_five.py; exit 1 = findings. ASCII only."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import p82_creation as p82  # noqa: E402
from p82_creation import Player, settle  # noqa: E402
from PySide6.QtCore import QPoint, Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QAbstractButton  # noqa: E402

from wp.app import ui_data  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import experience as xp  # noqa: E402
from wp.model import pool_view as pv  # noqa: E402
from wp.ui import creation_widgets as cw  # noqa: E402
from wp.ui import lite_mode, radial_window  # noqa: E402

HEROES = (
    dict(name="Skaut", rules="godbound", cls="skaut", family=("gb_alazar", "half"), order=None, weapon="gb_battle_axe"),
    dict(name="Ranger", rules="godbound", cls="reindzher", family=("gb_tilahun", "full"), order=("gb_vindicators", "knight"), weapon="gb_battle_axe"),
    dict(name="Mechanic", rules="godbound", cls="mekhanik", family=None, order=("gb_pavians", "squire"), weapon="gb_battle_axe"),
    dict(name="Renegade", rules="ranniag", cls="otstupnik", family=None, order=None, weapon="club"),
    dict(name="Witch", rules="ranniag", cls="koldun", family=None, order=None, weapon="dagger"),
)
SCORES = {"str": 16, "dex": 14, "con": 14, "int": 12, "wis": 10, "cha": 12}
FOUND = []


def find(p, focus):
    page = p.win.pages[p.win.step]
    return next((w for w in page.findChildren(object) if getattr(w, "property", None) and w.property(cw.FOCUS) == focus), None)


def pick(p, focus, value):
    box = find(p, focus)
    assert box is not None, "no list %s" % focus
    at = box.findData(value)
    assert at >= 0, "%s has no %s: %s" % (focus, value, [box.itemData(i) for i in range(box.count())])
    box.setCurrentIndex(at)
    box.activated.emit(at)
    settle()


def create(p, h):
    p.open()
    pick(p, "rules", h["rules"])
    p.win.session.change(name=h["name"], scores=dict(SCORES))
    settle()
    words = " ".join(w.text() for w in p.win.findChildren(QAbstractButton))
    lists = [w.itemText(i) for w in p.win.pages[0].findChildren(object) if hasattr(w, "itemText") for i in range(w.count())]
    if h["rules"] == "ranniag" and any("\u0412\u0438\u043d\u0434\u0438\u043a\u0430\u0442" in x or "\u0410\u043b\u0430\u0437\u0430\u0440" in x for x in lists + [words]):
        FOUND.append((h["name"], "Godbound is seen in Ranniag"))
    for group in ("family", "order"):
        if h[group]:
            pick(p, "template_" + group, h[group][0])
            pick(p, "tier_" + group, h[group][1])
    p.step(1)
    races = p82.cv.races(p.win.session)
    mine = [r for r in races if r[2]] or list(races)
    p.press("race_" + mine[0][0])
    print("   %s: race %s" % (h["name"], mine[0][0]))
    p.step(2)
    classes = [c[0] for c in p82.cv.classes(p.win.session)]
    if h["rules"] == "ranniag" and {"skaut", "reindzher", "mekhanik"} & set(classes):
        FOUND.append((h["name"], "classes of Godbound in the list of Ranniag", classes))
    p.press("class_" + h["cls"])
    p.step(3)
    p.press("add_body")
    p.press("offer0")
    p.press("ready")
    p.step(5)
    for eid in (h["weapon"], "leather"):
        kind = "weapons" if eid != "leather" else "armor_shields"
        r = p.win.session.dispatch("gift", do="catalog_add", params=dict(kind=kind, entry=ui_data.catalog_entry(p.win.session, kind, eid)))
        if not r.ok:
            r = p.win.session.dispatch("catalog_add", kind=kind, entry=ui_data.catalog_entry(p.win.session, kind, eid))
        assert r.ok, (eid, r.reason, r.params)
    settle()
    p.main.answer_choice = p.win.answer_choice = "create"
    p.click(p.win.create_button)
    assert p.session.name == h["name"], (p.session.name, p.win.messages[-2:])
    p.main.show()
    p.main.resize(1366, 728)
    settle()


def line(p, h):
    from wp.app.creation_session import numbers
    s = p.session
    n = numbers(s)
    stats = {k: v[0] if isinstance(v, (tuple, list)) else v for k, v in {k: dv.ability_current(s.character, k) for k in SCORES}.items()}
    print("%-9s %d" % (h["name"], s.character.level), n, stats, "XP", xp.total(s.character))
    rows = [{k: r.get(k) for k in ("name", "to_hit", "damage", "damage_text", "dice", "flat")} for r in s.view("attacks") if isinstance(r, dict)]
    more = {k: s.view("defense")["modes"].get(k) for k in s.view("defense")["modes"]}
    print("     ", ascii(rows[:1]), more, s.view("sheet").get("load", {}).get("text"),
          {p.pid: (p.current, pv.max_of(s.character, p)) for p in s.character.pools})


def ok(p, h, what, r):
    if r is None or not r.ok:
        FOUND.append((h["name"], what, getattr(r, "reason", None), ascii(getattr(r, "params", None))[:200]))
    p.main.character_changed()
    settle()
    return r


def press_text(p, h, block, key):
    b = p.main.blocks[block].buttons.get(key)
    if b is None or not b.isEnabled():
        FOUND.append((h["name"], "no button", block, key))
        return
    QTest.mouseClick(b, Qt.LeftButton)
    settle()


def play(p, h):
    s, w = p.session, p.main
    name = ui_data.catalog_entry(s, "weapons", h["weapon"])["name"]
    it = next(i for i in s.character.items if i.name == name)
    armor = next(i for i in s.character.items if i.name == ui_data.catalog_entry(s, "armor_shields", "leather")["name"])
    ok(p, h, "hands", s.dispatch("equip_hands", iid=it.iid))
    ok(p, h, "armor on", s.dispatch("equip_item", iid=armor.iid))
    ok(p, h, "long rest", s.dispatch("long_rest"))
    line(p, h)
    before = s.character
    press_text(p, h, "combat", "combat")
    for _r in range(3):
        press_text(p, h, "combat", "move")
        rows = [b for b in w.blocks["combat"].findChildren(QAbstractButton) if b.isVisible() and b.isEnabled() and "+" in b.text() and len(b.text()) < 40]
        if rows:
            QTest.mouseClick(rows[0], Qt.LeftButton)
            settle()
        press_text(p, h, "combat", "zero")
    ok(p, h, "damage", s.dispatch("take_damage", amount=3))
    press_text(p, h, "combat", "combat")
    ok(p, h, "short rest", s.dispatch("short_rest"))
    ok(p, h, "long rest", s.dispatch("long_rest"))
    done = len(s.character.log)
    now = s.character
    for _i in range(8):
        s.undo()
    for _i in range(8):
        s.redo()
    w.character_changed()
    other = [k for k in vars(now) if getattr(now, k) != getattr(s.character, k) and k not in ("log", "log_seq")]     # the journal goes on
    if other:
        FOUND.append((h["name"], "undo and redo give another hero", other))
    if before == now or not done:
        FOUND.append((h["name"], "nothing happened in the combat"))
    for level in (2, 3):
        ok(p, h, "experience", s.dispatch("add_experience", amount=20000 if s.character.level == 1 else 3000))
        ok(p, h, "level", s.dispatch("level_up", hp_roll=4))
        ok(p, h, "long rest", s.dispatch("long_rest"))
        line(p, h)
    for m in ("attacks", "main"):
        try:
            radial_window.open_menu(w, m, at=QPoint(683, 384))
            settle()
        except Exception as e:             # noqa: BLE001
            print("   wheel", m, repr(e)[:100])
        if w.radial is not None:
            w.radial.close()
            settle()
    m = lite_mode.of(w)
    m.enter()
    settle()
    text = [b.text() for b in m.lite.findChildren(QAbstractButton) if b.isVisible()]
    if len(text) < 10:
        FOUND.append((h["name"], "Lite is empty", text))
    m.leave()
    settle()
    s.save()
    kept = s.character
    s.open(h["name"])
    w.character_changed()
    settle()
    if s.character != kept:
        FOUND.append((h["name"], "opened differs"))


def main():
    for h in HEROES:
        p = Player("dark", (1366, 728))
        try:
            create(p, h)
            play(p, h)
        except Exception:                  # noqa: BLE001 - reported, the next hero goes on
            import traceback
            traceback.print_exc()
            FOUND.append((h["name"], "stopped"))
    for f in FOUND:
        print("FOUND", ascii(f))
    print("findings %d, errors %d" % (len(FOUND), len(p82.ERRORS)))
    sys.stdout.flush()
    os._exit(1 if FOUND or p82.ERRORS else 0)


if __name__ == "__main__":
    main()

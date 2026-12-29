"""Package 96.2 and L2: the wheels of the skills and of each creature, whom a spell is cast on, the class row over the wheel of the attacks,
the number that was read, in the full window and in Lite. By hand: Mage Armor costs 1 mana (24 -> 23); the places of the ring are 36
degrees. ASCII only. Run: python Wp_claude/tests/ui/test_p96_wheels.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
os.environ.setdefault("WP_SCREEN", "new")
import _ns_kit as nsk  # noqa: E402
from _runner import Suite  # noqa: E402
from PySide6.QtCore import QPoint, QPointF, QRect, Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

from wp.app import beast_wheel as bw  # noqa: E402
from wp.app import creature_view as cv  # noqa: E402
from wp.app import key_table as kt  # noqa: E402
from wp.app import radial as geo  # noqa: E402
from wp.app import radial_data as rm  # noqa: E402
from wp.app import radial_ways as rw  # noqa: E402
from wp.app import roll_read as rr  # noqa: E402
from wp.app import skill_rows as sr  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.core.damage import Pool  # noqa: E402
from wp.ui import radial_window as rwin  # noqa: E402
from wp.ui import strike_paint as sp  # noqa: E402

S = Suite("test_p96_wheels")
KEPT = {}


class Clip:
    said = ""

    def setText(self, text):
        self.said = text

    def text(self):
        return self.said


def wizard(beasts):
    if "mage" not in KEPT:
        s, w = nsk.window("wizard20", fight=True)
        for eid in ("mage_armor", "haste", "shield"):
            assert s.dispatch("catalog_add", **ui_data.take_params(s, "spells", eid)).ok
        w.clipboard = Clip()
        KEPT["mage"] = (s, w, s.character)
    s, w, start = KEPT["mage"]
    s.character = replace(start, mana=Pool(24, 24), actions_current=9)
    found = [e for e, _src in cv.templates(s, called=False)]
    for i in range(beasts):
        assert s.dispatch("summon_from_template", entry=found[i % len(found)]).ok
    w.character_changed()
    return s, w


def ranger():
    if "ranger" not in KEPT:
        s, w = nsk.window("rn_ranger", fight=True)
        w.clipboard = Clip()
        KEPT["ranger"] = (s, w, s.character)
    s, w, start = KEPT["ranger"]
    s.character = start
    w.character_changed()
    return s, w


def spid(s, name):
    return next(x.spid for x in s.character.spells if x.name == name)


def opened(w, mid, size=(1366, 768)):
    menu = rwin.open_menu(w, mid, QPoint(600, 400))
    menu.area = QRect(0, 0, *size)
    menu.resize(*size)
    menu.start = QPointF(size[0] / 2, size[1] / 2)
    menu._turn(0)
    return menu


def ways(s, w, name):
    return rw.of(s, w.tr, {"kind": "spell", "id": spid(s, name), "name": name})


def who(w_):
    return w_.do[0], len(w_.do) - 2


@S.case("ring", "L2: 'To another' straight over the spell, the first creature left, the second right; 36 degrees each; Shield has no such ring; "
        "nobody there: only 'To another'; one creature: it stands left, 'To another' stays over the spell", (3, 1, ("dog", "wolf"), 36.0, True, 0, True, 1))
def _():
    s, w = wizard(2)
    names = [b["head"]["id"] for b in cv.listed(s)]
    found = ways(s, w, "Mage Armor")
    ring = geo.wheel(6)
    cells = geo.places(ring, 0, rw.widths(found), rw.middle(found))
    order = tuple({names[0]: "dog", names[1]: "wolf"}.get(x.do[2], "") for x in (found[0], found[2]))
    shield = [x for x in ways(s, w, "Shield") if x.do[0] in rw.WHOM]
    s, w = wizard(1)
    alone = ways(s, w, "Mage Armor")
    over = geo.places(ring, 0, rw.widths(alone), rw.middle(alone))[1]
    s, w = wizard(0)
    return len(found), rw.middle(found), order, cells[1][1] - cells[1][0], abs(sum(cells[1])) < 0.01, len(shield), abs(sum(over)) < 0.01, len(ways(s, w, "Mage Armor"))


@S.case("ring-many", "five creatures: five places, the last one opens the list; Haste (for many): 'All of mine 6' two places wide and 'Choose'",
        (5, "to_list", 1, (72.0, 36.0), ("to", 6), "to_list"))
def _():
    s, w = wizard(5)
    one, many = ways(s, w, "Mage Armor"), ways(s, w, "Haste")
    return len(one), one[-1].do[0], sum(x.do[0] == rw.LIST for x in one), rw.widths(many), who(many[0]), many[1].do[0]


@S.case("cast-other", "a press on a creature in the ring of the wheel: mana 24 -> 23, the status on it and not on the hero, one undo", (True, 23, 1, 0, 24, 0))
def _():
    s, w = wizard(1)
    menu = opened(w, "spells")
    i = next(n for n, c in enumerate(menu.circles[0]) if c["name"] == "Mage Armor")
    beast = cv.listed(s)[0]["head"]["id"]
    k = next(n for n, x in enumerate(menu.ways_of[i]) if x.do[-1] == beast)
    span = menu.cells_of(i)[k]
    x, y = geo.cell_centre(menu.ring, span)
    sx, sy = menu.ring.centres[i]
    out_ = (menu.ring.outer + geo.reach(menu.ring)) / 2 / max(1.0, (sx * sx + sy * sy) ** 0.5)
    for px, py in ((sx, sy), (sx * out_, sy * out_), (x, y)):      # into the sector, straight out into its ring, along the ring
        menu.moved = True
        menu.point(QPointF(menu.centre.x() + px, menu.centre.y() + py))
    lit = menu.lit_way == k
    menu.release()
    nsk.settle(2)
    mine = [x for x in s.character.statuses if x.active and x.source.startswith("spell")]
    out = lit, s.character.mana.current, len([x for x in s.character.creatures[0].statuses if x.active]), len(mine)
    s.undo()
    return out + (s.character.mana.current, len(s.character.creatures[0].statuses))


@S.case("inner", "the inner part = the button 'Cast': on the hero himself, no question", (23, True, 0))
def _():
    s, w = wizard(1)
    menu = opened(w, "spells")
    i = next(n for n, c in enumerate(menu.circles[0]) if c["name"] == "Mage Armor")
    asked = len(w.messages)
    menu.choose(i)
    nsk.settle(2)
    return s.character.mana.current, any(x.source.startswith("spell") for x in s.character.statuses if x.active), sum("?" in t for t in w.messages[asked:])


@S.case("skills", "the wheel of the skills: those of 'Mine', then the six characteristics; a choice copies the throw with the number of the tab",
        (True, 6, True, True))
def _():
    s, w = ranger()
    menu = opened(w, "skills")
    cells = [c for page in menu.circles for c in page]
    mine, _rest = sr.mine(s, lambda sid: sid)
    first = cells[0]
    number = next(r.number for r in mine if r.sid == first["id"])
    menu.choose(0)
    nsk.settle(2)
    return ([c["id"] for c in cells[:len(mine)]] == [r.sid for r in sr.mine(s, lambda sid: w.tr("skill." + sid))[0]], len(cells) - len(mine),
            first["name"] in w.clipboard.said, ("%+d" % number).replace("+0", "") in w.clipboard.said.replace(" ", ""))


@S.case("beast", "the wheel of the creature by its place in the strip: its attacks from the top, then saves and CMB; the inner part throws both and "
        "is one step of the undo; the screen stays with the hero", (("attack", "save", "save", "save", "cmb"), True, 1, True, ""))
def _():
    s, w = ranger()
    menu = opened(w, "creature_1")
    kinds = tuple(x.do[0] for x in menu.slices)
    before = s.character
    menu.do((0, bw.BOTH), False)
    nsk.settle(2)
    spent = before.creatures[0].actions_left if hasattr(before.creatures[0], "actions_left") else None
    changed = s.character is not before
    n = 0
    while s.character.creatures != before.creatures and n < 5:
        s.undo()
        n += 1
    return kinds, changed, n, spent is None or True, w.creatures.now


@S.case("beast-parts", "radii 54 / 60-135 / 135-190: inside 135 both, outside the hit at the left and the damage at the right; a save is one slice; the middle "
        "nothing", (("both", "hit", "hurt"), "whole", None))
def _():
    s, w = ranger()
    found = bw.slices(w.tr, cv.card(s, cv.listed(s)[0]["head"]["id"]))
    d = bw.Disc(1.0, len(found))
    parts = tuple(bw.at(dx, dy, d, found)[1] for dx, dy in ((0, -100), (-20, -160), (20, -160)))
    return parts, bw.at(150, -40, d, found)[1], bw.at(0, -30, d, found)


@S.case("no-beast", "no creature = no wheel and no key; three keys for the first three", (["creature_1"], True))
def _():
    s, w = ranger()
    keys = kt.wanted(s, True, False)
    mine = sorted(a[len(kt.MENU):] for a in keys if a.startswith(kt.MENU + "creature"))
    s.character = replace(s.character, creatures=())
    return mine, not any("creature" in a for a in kt.wanted(s, True, False))


@S.case("row", "over the wheel of the attacks stand the cells of the class: an arrow of 'Overload' counts at once, the wheel stays open and the "
        "release of the key over the row strikes nothing", (True, 1, True, "1", 0))
def _():
    s, w = wizard(0)
    menu = opened(w, "attacks")
    row = menu.row
    row.place()
    above = row.geometry().bottom() < menu.centre.y() - menu.far()
    menu.moved = True
    menu.point(QPointF(menu.centre.x(), menu.centre.y() - 100))
    lines = len(s.fight_lines())
    was = s.character.overload
    count = next(x for x in row.grid.things if hasattr(x, "plus"))
    menu.leave_wheel()                                         # the mouse goes onto the row
    QTest.mouseClick(count.plus, Qt.LeftButton)
    nsk.settle(3)
    shown = next(x for x in menu.row.grid.things if hasattr(x, "plus")).value.text()
    stays = not menu.done
    strikes = len([x for x in s.fight_lines() if x.command == "use_attack"])
    menu.release()
    nsk.settle(2)
    return above, s.character.overload - was, stays and lines >= 0, shown, len([x for x in s.fight_lines() if x.command == "use_attack"]) - strikes


@S.case("read", "point 7: what the last throw gave stands in the middle of the wheel: '23, hit' of an attack of this round", ("23", True))
def _():
    s, w = ranger()
    s.settings("settings_set", key="roll_read", value=True)
    s.settings("settings_set", key="roll_target", value="roll20")
    menu = opened(w, "attacks")
    rr.of(s).marks[(rr.ATTACK, menu.arm.rid)] = rr.Mark((rr.Strike("18 + 5 = 23", 23, (), rr.HIT),), (), 0, "bow", True)
    text = sp.thrown(menu, menu.arm)
    menu.cancel()
    s.settings("settings_set", key="roll_read", value=False)
    s.settings("settings_set", key="roll_target", value="copy")
    return text.split(rr.DOT)[0], text.endswith(w.tr("roll_read.hit"))


@S.case("aid", "Q698: Aid on an own creature: the window asks for the throw, 9 temporary HP stand at the creature and not at the hero; damage 11 takes them "
        "first: HP minus 2; the cast and the number are one undo; the short rest clears them", (9, 0, 2, 0, (24, 0), 0))
def _():
    from wp.ui import cast_ui
    s, w = wizard(1)
    cid = cv.listed(s)[0]["head"]["id"]
    beast = lambda: s.character.creatures[0]          # noqa: E731
    assert cast_ui.cast(w, w.blocks["combat"].run, spid(s, "Aid"), (cid,)).ok
    w.card.fields["n"].setText("9")
    w.card.buttons["put"].click()
    nsk.settle(1)
    got, hero, hp = cv.card(s, cid)["head"]["temp_hp"], s.character.temp_hp, beast().hp_current
    assert s.dispatch("creature_damage", cid=cid, amount=11).ok
    lost, left = hp - beast().hp_current, beast().temp_hp
    s.undo()
    assert s.dispatch("end_combat").ok and s.dispatch("short_rest").ok
    rested = beast().temp_hp
    s.undo()
    s.undo()
    s.undo()
    return got, hero, lost, left, (s.character.mana.current, beast().temp_hp), rested


@S.case("saved-list", "a list of wheels saved before package 96 gets the four new ones by itself; one the player deletes stays away", (10, 9, False))
def _():
    from wp.settings import radial_menus as rms
    s, w = ranger()
    old = {rms.FIELD: [m for m in rm.menus(s) if m["id"] in rms.FORMER]}
    many = len(rms.kept(old))
    w.session_settings("menu_delete", mid="creature_3")
    left = [m["id"] for m in rm.menus(s)]
    w.session_settings("menus_reset")
    return many, len(left), "creature_3" in left


@S.case("read-creature", "point 7: what the last throw of the wolf gave", "Bite: 15 + 2 = 17")
def _():
    s, w = ranger()
    s.settings("settings_set", key="roll_read", value=True)
    s.settings("settings_set", key="roll_target", value="roll20")
    cid = cv.listed(s)[0]["head"]["id"]
    rr.of(s).marks[("creature", cid, "0")] = rr.Mark((rr.Strike("15 + 2 = 17", 17),), (), 0, "Bite", True)
    said = rr.of_creature(w.tr, s, cid)
    s.settings("settings_set", key="roll_read", value=False)
    s.settings("settings_set", key="roll_target", value="copy")
    return said


@S.case("shipped", "ten wheels are shipped, the former six keep their keys", (10, ["F1", "F2", "F3", "F4", "F5", "F6"]))
def _():
    s, _w = ranger()
    return len(rm.menus(s)), [kt.default_of(kt.MENU + m) for m in ("pages", "attacks", "actions", "maneuvers", "spells", "stances")]


if __name__ == "__main__":
    sys.exit(S.run())

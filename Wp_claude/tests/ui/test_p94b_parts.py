"""Package 94B, the second half: the header, the left column, the scale "auto", the abbreviations, the skills, the small windows. Expected
numbers by hand from ux2 / ux4 / ux5. ASCII only. Run: python Wp_claude/tests/ui/test_p94b_parts.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
import _ns_kit as nsk  # noqa: E402
from _runner import Suite  # noqa: E402

from wp.ui import auto_scale as asc  # noqa: E402
from wp.ui import ns_kit as nk  # noqa: E402

S = Suite("test_p94b_parts")


def clem(**more):
    s, w = nsk.window("clementine", fight=True, **more)
    return s, w, w.blocks["combat"].attacks_block


def option(s, fid, n):
    f = next(f for f in s.character.feats if f.fid == fid)
    return s.dispatch("set_ability_choice", fid=fid, value=f.choice_options[n])


def named_ranger(foes=2, **more):
    s, w = nsk.window("full_ranger", fight=True, **more)
    for i, fid in enumerate(("reind_foe", "reind_second_foe")[:foes] + ("reind_land",)):
        assert option(s, fid, i + 3).ok
    nsk.settle(3)
    return s, w, w.blocks["combat"].attacks_block


# ---------------------------------------------------------------- the header, the left column, the scale
@S.case("vulnerable", "ux2 R5: up = the status, twice = 2; down in a fight = 1 action, without actions free; not among the statuses", ((1, 2), (1, -1), (0, 0), False))
def _():
    from wp.commands import action_cmds as ac
    from wp.ui import vulnerable
    s, w, _a = clem()
    head = w.blocks["identity"]
    ups = []
    for _i in range(2):
        head.step("vulnerability", 1)
        ups.append(vulnerable.count(s))
    have = ac.actions_current(s.character)
    head.step("vulnerability", -1)
    paid = vulnerable.count(s), ac.actions_current(s.character) - have
    listed = any("vulnerability" in k for k in w.blocks["statuses"].cells)
    s.dispatch("spend_actions", n=ac.actions_current(s.character))
    head.step("vulnerability", -1)
    return tuple(ups), paid, (vulnerable.count(s), ac.actions_current(s.character)), listed


@S.case("steps", "ux2 R2: the step of the scale for the size of the window", (1.0, 1.0, 1.15, 1.15, 1.5))      # package 101, B5 (the owner: "too big on my screen")
def _():
    return tuple(asc.step(*x) for x in ((1366, 698), (1536, 800), (1920, 1009), (1920, 1080), (2560, 1400)))


@S.case("auto", "ux2 R2: never chosen = auto; a percent switches it off; 'auto' brings it back", (True, 1.15, False, 1.1, 1.15))
def _():
    s, w = nsk.window("empty", (1920, 1080))
    s.settings("settings_reset", key="ui_scale")
    w.rescale(first=True)
    one = asc.is_auto(s), asc.number(s)
    w.actions["scale.1.1"].trigger()
    two = asc.is_auto(s), asc.number(s)
    w.actions["scale.auto"].trigger()
    return one + two + (asc.number(s),)


@S.case("text", "ux2 R1: the size of the text: 14, the small one 13; nothing under 13 at 100 %", (14, []))
def _():
    from PySide6.QtWidgets import QLabel
    s, w = nsk.window("full_ranger", fight=True)
    left = [x.text() for bid, b in w.board.parts.items() if bid != "tabs" for x in nsk.shown(b, QLabel) if x.text().strip() and x.fontInfo().pixelSize() < 13]
    return s.setting("font_size"), left


@S.case("left", "ux4 V5: two pools = everything is seen; the log fills with the fight; the comfort stands in the header", (False, True, False))
def _():
    s, w, a = clem()
    a.mechs["overload"].plus.click()
    nsk.settle(3)
    r = w.blocks["resources"]
    return r.switch.isVisible(), r.log.isVisible() and bool(r.log.lines.rows), "comfort" in r.supply


@S.case("left-switch", "ux4 V5.3: seven counters more: the switch 'Resources / Log' is there, nothing lies over anything", (True, [], True))
def _():
    s, w, _a = clem()
    for i in range(7):
        assert s.dispatch("add_counter", name="C%d" % i, value=1).ok
    nsk.settle(4)
    r = w.blocks["resources"]
    there = r.switch.isVisible()
    over = nsk.grid(w)["resources"]["over"]
    r.pick_part("log")
    nsk.settle(3)
    return there, over, r.log.isVisible() and not r.area.isVisible() and r.lines["hp"].isVisible()


@S.case("folded-strip", "found by the random mouse: the list of 'Now possible' opened and folded at the start of a fight, then a change: nothing dead is read", True)
def _():
    s, w = nsk.window("scout", fight=True)
    r = w.blocks["reminders"]
    for _i in range(3):
        r.toggle()
        nsk.settle(2)
        for n in (1, -1):
            s.dispatch("change_state", resource="pain", delta=n)
            nsk.settle(2)
    return isinstance(r.entries(), list)


@S.case("names", "ux2 R12: the word of a sample and the bracket go; equal names get a number", ["\u0412\u043e\u043b\u043a", "\u0412\u043e\u043b\u043a 2", "Bear"])
def _():
    from wp.ui.ns_strip import short_names
    wolf = "\u041e\u0431\u0440\u0430\u0437\u0435\u0446: \u0432\u043e\u043b\u043a (x)"
    return short_names([wolf, wolf, "Bear"])


# ---------------------------------------------------------------- the abbreviations, the skills
@S.case("words", "[OWNER 28 Dec 12:38] three sets from one table: labels, cards, a copied throw", (("CMB", "CMD"), ("CMB", "CMD", "AC"), ("\u0411\u041c", "\u0411\u0417\u041c", "\u041a\u0414"), True))
def _():
    s, w, _a = clem()
    cells = w.blocks["parameters"].ns
    word = lambda: (cells["cmb"].word.full, cells["cmd"].word.full)
    one = word()
    out = []
    for name in ("latin", "cyrillic"):
        s.settings("settings_set", key="abbreviations", value=name)
        nsk.settle(3)
        out.append(word() + (w.blocks["ac_block"].words.text(),))
    w.blocks["parameters"].press("cmb", nsk.kit.Qt.LeftButton if hasattr(nsk.kit, "Qt") else __import__("PySide6.QtCore", fromlist=["Qt"]).Qt.LeftButton)
    from PySide6.QtWidgets import QApplication
    said = QApplication.clipboard().text() + w.blocks["combat"].message.text()
    return (one,) + tuple(out) + ("\u0411\u041c" in said and "CMB" not in said,)


@S.case("words-fit", "the longest set: no word of the header, the AC and the parameters is cut", [])
def _():
    s, w, _a = clem()
    out = []
    for name in ("latin", "cyrillic", "mixed"):
        s.settings("settings_set", key="abbreviations", value=name)
        nsk.settle(3)
        out += [(name, b, t) for b, t in nsk.cut(w) if b in ("ac", "params")]
    return out


@S.case("skills", "ux4 V3: Klementina: five trained of her seven, six rows of characteristics; an advanced one has corners, a specialised one a thick frame", (5, 6, {"", "advanced", "specialised"} - {""}))
def _():
    _s, w, _a = clem()
    b = w.blocks["tabs"].pages["skills"].buttons_of
    mine = [x for k, x in b.items() if not k.startswith(("stat:", "part:"))]
    return len(mine), sum(1 for k in b if k.startswith("stat:")), {x.rank for x in mine}


@S.case("no-jump", "ux4 V3.3: choosing an enemy changes no row of 'Mine'; the other knowledge is one row", (True, True))
def _():
    s, w, a = named_ranger()
    page = w.blocks["tabs"].pages["skills"]
    was = [k for k in page.buttons_of]
    a.mechs["foe"].click()
    nsk.settle(3)
    return [k for k in page.buttons_of] == was, "rest" in was and not any(k.startswith("know_") and k != "know_geo_econ" for k in was)


@S.case("untrained", "ux4 tests: a hero without ranks: six rows, 'My skills . 0' and the words", (True, True))
def _():
    _s, w = nsk.window("empty")
    page = w.blocks["tabs"].pages["skills"]
    from PySide6.QtWidgets import QLabel
    return page.mine_title.text().endswith("0"), any(x.text() == w.tr("ns.skills.none") for x in page.inner.findChildren(QLabel))


# ---------------------------------------------------------------- the small windows
@S.case("cards", "ux2 R13: no word is cut under the largest width, nothing is wider than its widest row + 24", [])
def _():
    from wp.ui import ns_width as nw
    bad = []
    for hero in ("full_ranger", "clementine", "scout"):
        s, w = nsk.window(hero, fight=True)
        a, res, st = w.blocks["combat"].attacks_block, w.blocks["resources"], w.blocks["statuses"]
        opens = [(k, b.click) for k, b in st.cells.items()] + [("foe", lambda: a.mechs["foe"].asked.emit())] * ("foe" in a.mechs)
        opens += [("res:" + r, lambda r=r: res.open_card(r)) for r in res.lines] + [("rare", w.blocks["combat"].other_card), ("moves", w.blocks["combat"].moves_card)]
        for name, do in opens:
            do()
            c = w.card
            c.resize(c.width(), c.height())
            c.layout().activate()
            need = nw.natural(c.outer, nw.WORDS)
            most = max(nw.LIST, nw.NUMBERS if c.rows else 0)
            if c.wide < most and [b.text() for b in c.findChildren(nk.Button) if not b.isHidden() and b.width() > 60 and b.cut()]:
                bad.append((hero, name, "cut", c.wide))
            if c.wide - need > nw.GAP and c.wide > max(nw.LEAST, c.least, nw.WORDS_LEAST):
                bad.append((hero, name, "empty", c.wide, need))
            c.close()
    return bad


if __name__ == "__main__":
    sys.exit(S.run())

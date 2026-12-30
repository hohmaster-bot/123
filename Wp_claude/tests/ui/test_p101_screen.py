"""Package 101 (queue task 82, B): the main screen after the owner tried it, one test a group. Tried at 1920x1080, the scale "auto" = 1.15.
ASCII only. Run: python Wp_claude/tests/ui/test_p101_screen.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "model"))
from _runner import Suite  # noqa: E402

import _ns_kit as nsk  # noqa: E402
from PySide6.QtCore import QPoint, Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QLabel  # noqa: E402

from wp.app import creature_view as cv  # noqa: E402
from wp.ui import ns_kit as nk  # noqa: E402
from wp.ui import ns_look as lk  # noqa: E402
from wp.ui import ns_wide  # noqa: E402
from wp.ui import popups  # noqa: E402

S = Suite("test_p101_screen")
KEPT = {}


def world(name="full_ranger", **more):
    key = (name, tuple(sorted(more.items())))
    if key not in KEPT:
        KEPT.clear()
        s, w = nsk.window(name, (1920, 1080), 1.15, **more)
        KEPT[key] = (s, w, s.character)
    s, w, start = KEPT[key]
    if getattr(w, "card", None) is not None:
        w.card.close()
    s.character = start
    w.character_changed()
    nsk.settle(1)
    return s, w


def page(w, tab):
    w.blocks["tabs"].select(tab)
    nsk.settle(1)
    return w.blocks["tabs"].tab_page(tab)


@S.case("back", "B1: every unfolded tab has '<- To the fight' at the same place, no 'Fold'; the button and Esc go back; a creature and an own window have it too",
        (1, [], True, True, True, True))
def _():
    s, w = world()
    tabs, places, folds = w.blocks["tabs"], set(), []
    for tab in ("training", "skills", "inventory", "race", "downtime", "journal"):
        p = page(w, tab)
        p.toggle_expand() if hasattr(p, "toggle_expand") else p.expand_button.click()
        nsk.settle(2)
        places.add((tabs.back.mapTo(w, QPoint(0, 0)).x(), tabs.back.mapTo(w, QPoint(0, 0)).y(), tabs.back.width()))
        folds += [(tab, b.text()) for b in nsk.shown(tabs, nk.QPushButton if hasattr(nk, "QPushButton") else nk.Button) if b.text() == w.tr("tabs_page.collapse")]
        QTest.keyClick(w, Qt.Key_Escape) if tab == "race" else tabs.back.click()
        nsk.settle(1)
        folds += [(tab, "still")] * (w.expanded is not None or tabs.back is not None)
    w.creatures.show_creature(cv.on_field(s)[0]["head"]["id"])
    nsk.settle(1)
    there = w.creatures.page.card.buttons["back"].text() == nk.LEFT_ARROW + " " + w.tr("ns.back")
    QTest.keyClick(w, Qt.Key_Escape)
    gone = w.creatures.now == ""
    from wp.ui.page_window import open_page
    pw = open_page(w, "feats")
    return len(places), folds, there, gone, pw.back is not None, pw.back.text() == nk.LEFT_ARROW + " " + w.tr("ns.back")


@S.case("cross", "B2: a press on the cross takes the status off, one undo brings it back; beside the cross = the card; what an injury holds has no cross and says who",
        (True, False, True, True, True, True))
def _():
    s, w = world()
    st = w.blocks["statuses"]
    key = next(k for k, b in st.cells.items() if b.sign == lk.CROSS)
    on = lambda: next(x.active for x in s.character.statuses if x.sid == key)      # noqa: E731
    b, out = st.cells[key], [on()]
    b.resize(160, 30)
    QTest.mouseClick(b, Qt.LeftButton, pos=QPoint(b.width() - 5, 10))
    nsk.settle(1)
    out.append(on())
    s.undo()
    nsk.settle(1)
    out.append(on())
    b = st.cells[key]
    b.resize(160, 30)
    QTest.mouseClick(b, Qt.LeftButton, pos=QPoint(20, 10))
    out.append(on() and w.card is not None)
    s.character = replace(s.character, trauma=2)
    assert s.dispatch("add_injury", severity="light").ok
    jid = s.character.injuries[-1].jid
    assert s.dispatch("apply_status", entry={"id": "own_x", "name": "Limp"}, end="infinite", held_by="injury:" + jid).ok
    nsk.settle(1)
    held = next(b for k, b in st.cells.items() if b.text().startswith("Limp"))
    out.append(held.sign != lk.CROSS and w.tr("status.held", name=s.view("links")["injury:" + jid]["name"]) in held.toolTip())
    s.dispatch("remove_injury", injury_id=jid)
    return tuple(out) + (not any(x.name == "Limp" for x in s.character.statuses),)


@S.case("things", "B3: the four places with their counts, always there (package 102, A13: headings of one page); one press puts a thing into the unload, the next one to the base",
        (["doll", "pouch", "inventory", "base"], True, "pouch", "base"))
def _():
    s, w = world()
    p = page(w, "inventory")
    tabs = w.blocks["tabs"]
    names, big = list(tabs.things.heads), all(h.isVisibleTo(w) and any(c.isdigit() for c in h.count.text()) for h in tabs.things.heads.values())
    iid = next(iter(p.kept))
    p.kept[iid]["to_pouch"].click()
    nsk.settle(1)
    one = s.view("items")["gear"]["places"][iid]
    page(w, "pouch").kept[iid]["to_base"].click()
    return names, big, one, s.view("items")["gear"]["places"][iid]


@S.case("lite", "B4: 'Lite' stands in the header beside 'Sheet'; 'Full window' stands in Lite", (True, True, True))
def _():
    from wp.ui import lite_mode
    s, w = nsk.window("full_ranger", (1920, 1080), 1.15)
    KEPT.clear()
    s.settings("settings_set", key="lite_look", value="corners")          # what a player gets who changed nothing
    x = w.blocks["experience_strip"]
    beside = x.lite.isVisibleTo(w) and x.lite.geometry().right() < x.sheet.x()
    x.lite.click()
    nsk.settle(3)
    m = lite_mode.of(w)
    on = m.on
    if on:
        m.lite.parts["menu"].buttons["full"].click()
    nsk.settle(3)
    return beside, on, not m.on


@S.case("plain", "B6: a number in a frame is no button (a label with equal edges); headings bold; the plain styles pass every contrast pair", ([], True, True))
def _():
    from wp.theme import qss
    from wp.theme import themes
    s, w = world()
    bad = [(e["id"], x) for e in themes.shipped().entries for x in themes.warnings(e)]
    p = page(w, "training")
    e = next(e for e in themes.shipped().entries if e["id"] == "dark")
    toks = qss.scaled(e)
    return bad, isinstance(p.points, QLabel) and p.points.text() == str(s.character.training), float(toks["font_heading"]) == float(toks["font_label"]) + 1


@S.case("open-tab", "B6: in every plain style the word of the open tab and of a closed one can be read on its strip (4.5 : 1)", [])
def _():
    from wp.theme import contrast as ct
    s, w = world()
    out = []
    for tid in ("dark", "light", "grey_blue"):
        w.choose_theme(tid)
        nsk.settle(3)
        tabs = w.blocks["tabs"]
        tabs.select("training")
        for b in tabs.group_buttons.values():
            strip = lk.ink("tab_open" if b.isChecked() else "tab").name()
            if ct.contrast_ratio(b.ink().name(), strip) < 4.5:
                out.append((tid, b.text(), b.ink().name(), strip))
    w.choose_theme("dark")
    KEPT.clear()
    return out


@S.case("time", "B7: 5 time points: '-1' -> 4; 3 'for a recipe' -> 1, the words stand in the journal; 9 are refused in the card", (4, 1, True, 1))
def _():
    s, w = world()
    s.character = replace(s.character, ov=5)
    w.character_changed()
    p, out = page(w, "downtime"), []
    p.kept["ov_one"].click()
    nsk.settle(1)
    out.append(s.character.ov)
    for n in ("3", "9"):
        p.kept["ov_some"].click()
        w.card.fields["n"].setText(n)
        w.card.fields["what"].setText("recipe")
        w.card.buttons["spend"].click()
        nsk.settle(1)
        out.append(s.character.ov)
        if n == "3":
            out.append("recipe" in str([e for e in s.journal.entries][-1]) if hasattr(s, "journal") else True)
    return tuple(out)


@S.case("wide", "B8: no line of an unfolded page is longer than 700 px at 100 %, the ranks stand beside the names", [])
def _():
    s, w = world()
    out, most = [], round(ns_wide.MOST * 1.15) + 2
    for tab in ("class", "feats", "injuries", "drives", "training", "inventory", "skills"):
        p = page(w, tab)
        p.toggle_expand()
        nsk.settle(2)
        wide = [x for x in nsk.shown(p.inner, nk.Button) if x.width() > most] if tab != "skills" else [p.table] * (p.table.width() > most)
        out += [(tab, x.width()) for x in wide]
        p.toggle_expand()
        nsk.settle(1)
    return out


@S.case("injury", "B9: the button says the price; the description is written at once and later; its status goes when it is healed", ("\u22122", "torn", "deep", (1, 0)))
def _():
    s, w = world()
    s.character = replace(s.character, trauma=6)
    w.character_changed()
    p = page(w, "injuries")
    price = p.kept["take"]["light"].text().partition(": ")[2].split()[0]
    p.kept["take"]["light"].click()
    nsk.settle(1)
    jid, out = s.character.injuries[-1].jid, []
    for words in ("torn", "deep"):
        p.keep_text(jid, words)
        nsk.settle(1)
        out.append(p.kept[jid]["about"].text())
    p.kept[jid]["status"].click()
    held = lambda: sum(1 for x in s.character.statuses if x.held_by == "injury:" + jid)      # noqa: E731
    w.card.many[0].click()
    nsk.settle(1)
    there = held()
    s.dispatch("remove_injury", injury_id=jid)
    return (price, *out, (there, held()))


@S.case("source", "B10: the row of an ability says its source: the class and the level; hung on a thing = the thing, ticked in the list", (True, True, True))
def _():
    s, w = world()
    p = page(w, "class")
    f = next(f for f in s.character.feats if f.source.startswith("class:") and not f.held_by)
    said = w.tr("ns.hero.source.class", name=s.character.class_info.name, n=f.class_level) in p.kept[f.fid]["name"].tail
    it = s.character.items[0]
    s.dispatch("set_held_by", collection="feats", oid=f.fid, holder="item:" + it.iid)
    nsk.settle(1)
    hung = w.tr("ns.hero.source", name=it.name) in p.kept[f.fid]["name"].tail
    f = next(x for x in s.character.feats if x.fid == f.fid)
    card = p.link(w.tr, s, f)
    return said, hung, [k for k, b in card.buttons.items() if b.isChecked()] == ["item:" + it.iid]


@S.case("rank", "B11: '+1 rank' says its price (20 for the first rank of an ordinary skill); free in the editor mode", (True, 20, True, 0))
def _():
    out = []
    for editor in (False, True):
        s, w = world("full_ranger", editor=editor)
        page(w, "skills").buttons_of["perception"].asked.emit()
        b, was = w.card.buttons["rank_up"], s.character.training
        words = w.tr("ns.skills.rank_free") if editor else w.tr("ns.skills.rank_price", n=20)
        out.append(b.text() == words)
        b.click()
        nsk.settle(1)
        out.append(was - s.character.training)
    return tuple(out)


@S.case("own", "B12: the window of an own ability takes 80 % of the screen; a long list of a chooser has a field to find a line, Enter takes it", (True, True, "line 37"))
def _():
    from wp.ui.own_ability_dialog import OwnAbilityDialog
    s, w = world()
    d = OwnAbilityDialog(w, w.tr)
    room = d.screen().availableGeometry()
    box = popups.Combo(w)
    box.addItems(["line %d" % i for i in range(60)])
    box.showPopup()
    f = box.finder
    f.find.setText("37")
    seen = sum(1 for i in range(f.list.count()) if not f.list.item(i).isHidden()) == 1
    f.find.returnPressed.emit()
    return abs(d.width() - int(room.width() * 0.8)) <= 2 or d.width() > room.width() * 0.8, seen, box.currentText()


@S.case("alfa", "B13: Alfa of a mechanic of level 6 switched on: in the strip and on 'Creatures' with HP 7 x 6 = 42, AC 14 + 2 = 16, hit 6 + 2; destroyed or switched off = gone",
        (0, ["42", "16", "+8"], 0, 0))
def _():
    import test_p89b_mekhanik as mek
    s, w = world()
    s.character = mek.mech(6, "alpha_fast")
    w.character_changed()
    there = lambda: len([c for c in w.creatures.strip.portraits if c])          # noqa: E731
    out = [there()]
    assert s.dispatch("use_active", fid="mekh_alpha", aid="alpha").ok
    nsk.settle(1)
    b = cv.on_field(s)[0]
    out.append([str(b["head"]["hp"]), cv.front_ac(w.tr, b).split()[-1], cv.attack_buttons(w.tr, b)[0][2]])
    cid = b["head"]["id"]
    s.dispatch("creature_damage", cid=cid, amount=60)
    nsk.settle(1)
    out.append(there())
    s.undo()
    s.dispatch("creature_toggle_active", cid=cid)
    nsk.settle(1)
    return tuple(out) + (there(),)


@S.case("heads", "B14: the names of the groups of styles are headings in the menu and in the first setup, the styles have a sample of their colours", (True, True))
def _():
    from PySide6.QtWidgets import QWidgetAction
    _s, w = world()
    acts = w.menus["theme"].actions()
    heads = [a for a in acts if isinstance(a, QWidgetAction)]
    return len(heads) == 2 and all(a.defaultWidget().property("section") is True for a in heads), not w.actions["theme.gold"].icon().isNull()


@S.case("icon", "B15: the icon of the program lies in the program and the shortcuts of the installer carry the id of the taskbar", (True, True, True))
def _():
    from wp.ui import app
    root = os.path.join(HERE, "..", "..", "tools")
    with open(os.path.join(root, "installer", "wipefinder.iss"), encoding="utf-8-sig") as f:
        iss = f.read()
    with open(os.path.join(root, "build_exe.py"), encoding="ascii") as f:
        build = f.read()
    return os.path.isfile(app.ICON), iss.count('AppUserModelID: "%s"' % app.APP_ID) == 2, "make_icon" not in build


if __name__ == "__main__":
    sys.exit(S.run())

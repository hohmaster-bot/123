"""Package 87C in the window: the block of the templates in the creation, the free choices, the card of the class tab, the hovers,
the catalog tab, the words of the reminders, and a rich hero carried to another rule set with everything opened (C5 b).
Run: python Wp_claude/tests/ui/test_p87c_ui.py"""
import sys
from dataclasses import replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
for p in (HERE, HERE.parent / "core", HERE.parent / "model", HERE.parents[2]):
    sys.path.insert(0, str(p))

import _p74_kit as kit  # noqa: E402
import test_p87c_templates as t  # noqa: E402
from _runner import Suite  # noqa: E402
from PySide6.QtWidgets import QComboBox, QLabel, QPushButton  # noqa: E402
from test_p79be import strong  # noqa: E402
from test_p82_ui import creation  # noqa: E402

from wp.app import number_tips, ui_data  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.ui import creation_widgets as cw  # noqa: E402
from wp.ui import lite_mode, radial_window, sheet_page, template_block  # noqa: E402
from wp.ui.status_blocks import RemindersBlock  # noqa: E402
from wp.ui.work_tabs import TabsBlock  # noqa: E402

S = Suite("test_p87c_ui")
tr = lambda key, **kw: i18n.t(key, "ru", **kw)


def words(top):
    return [x.text() for x in top.findChildren(QLabel)] + [x.text() for x in top.findChildren(QPushButton)]


def by_focus(top, name):
    return next((x for x in top.findChildren(QComboBox) if x.property(cw.FOCUS) == name), None)


def pick(box, value):
    box.setCurrentIndex(box.findData(value))
    box.activated.emit(box.currentIndex())
    kit.settle()


def window_of(draft, name):
    """The window with the hero of a draft."""
    s, w = strong(name)
    ch = t.play(draft).character
    s.new(name, replace(ch, spirit_current=20))
    w.character_changed()
    kit.settle()
    return s, w


@S.case("block", "the step Basics: nothing under Ranniag, the block under Godbound; the lists of the window: family full, order knight = -2200",
        (False, True, -2200, True))
def _():
    from wp.app import template_data as td
    _s, w = strong("block")
    c = creation(w, "Zed")
    c.session.change(rules="ranniag")
    kit.settle()
    before = by_focus(c, "template_family") is not None
    c.session.change(rules="godbound")
    kit.settle()
    after = by_focus(c, "template_family") is not None
    pick(by_focus(c, "template_family"), "gb_tilahun")
    pick(by_focus(c, "tier_family"), "full")
    pick(by_focus(c, "template_order"), "gb_vindicators")
    pick(by_focus(c, "tier_order"), "knight")
    n = td.experience(c.session)
    said = any("2200" in x for x in words(c.pages[0]))
    w.close()
    return before, after, n, said


@S.case("free", "the step Training: an Alazar and an Invidiant knight have 4 open choices (2 groups, 2 feats) on top; one picked in the list -> 3",
        (True, True))
def _():
    _s, w = strong("free")
    c = creation(w, "Zed")
    c.session.change(rules="godbound")
    c.session.set_template("family", "gb_alazar", "full")
    c.session.set_template("order", "gb_invidiants", "knight")
    c.go(3)
    kit.settle()
    page = c.pages[3]
    a = tr("template.free", n=4) in words(page)
    box = next(x for x in page.findChildren(QComboBox) if str(x.property(cw.FOCUS)).startswith("ask_gb_invidiants") and x.count() > 3)
    pick(box, box.itemData(1))
    b = tr("template.free", n=3) in words(c.pages[3])
    w.close()
    return a, b


@S.case("card", "the class tab of the played hero: two cards with their buttons, no button to remove without the editor mode; with it: two",
        (2, 0, 2))
def _():
    s, w = window_of(t.draft("tilahun", "full", "vindicators", "knight"), "card")
    tabs = w.findChild(TabsBlock)
    tabs.choose(tabs.tabs.index("class"))
    kit.settle()
    card = w.findChild(template_block.TemplateCard)
    card.show_data(tr, s)
    n = sum(1 for x in words(card) if x.startswith(tr("template.buttons", list="").strip()))
    none = words(card).count(tr("template.drop"))
    s.set_editor_mode(True)
    card.show_data(tr, s)
    kit.settle()
    two = words(card).count(tr("template.drop"))
    w.close()
    return n, none, two


@S.case("hover", "Henok Cha 15: the hover says the sum 15 and the limit 12; Tilahun Str: it was 10, the template 20", (True, True))
def _():
    s, w = window_of(t.draft("henok", "half", scores={"cha": 15}), "hov")
    a = number_tips.tip(tr, s, "ability:cha")
    s.character = t.play(t.draft("tilahun", "full")).character
    b = number_tips.tip(tr, s, "ability:str")
    w.close()
    return "15" in a and "12" in a, "10" in b and "20" in b


@S.case("tab", "the tab of the templates in the catalog: under Godbound, not under Ranniag and the classic rules", (True, False, False))
def _():
    s, w = strong("tab")
    out = []
    for mid in ("godbound", "ranniag", "classic"):
        s.character = replace(s.character, mechanics=replace(s.character.mechanics, mid=mid))
        out.append(ui_data.kind_shown(s, "templates"))
    w.close()
    return tuple(out)


@S.case("notes", "every one-shot reminder is words, never a key: the cycle without blood, a hit under the hymn", [])
def _():
    s = t.alazar()
    s.dispatch("end_cycle")
    out = list(s.notes)
    s = t.play(t.draft(order="glorificants", otier="knight"), hp_current=9)
    s.dispatch("start_combat")
    t.press(s, "glor_hymn", "sing")
    s.dispatch("take_hit", rows=((4,),))
    out += list(s.notes)
    assert len(out) >= 2, out
    return [k for k, v in out if tr(k, values=v) == k]


@S.case("buttons", "every button of the twelve families and orders at the highest tier pressed in the window, in a combat after a hit: no error; "
        "the number of buttons that did something", ([], True))
def _():
    bad, done = [], 0
    for e in t.DATA:
        kind = "family" if e["group"] == "family" else "order"
        args = {kind: e["id"][3:], ("ftier" if kind == "family" else "otier"): e["tiers"][-1]["id"]}
        s, w = window_of(t.draft(level=3, **args), "b" + e["id"][3:9])
        from wp.core.injuries import Injury
        s.character = replace(s.character, spirit_current=60, injuries=(Injury("leg", "light", 5, jid="j1"),))
        s.dispatch("start_combat")
        s.dispatch("take_hit", rows=((3,),))
        w.answer_choice, w.answer_int = "", 1
        w.character_changed()
        kit.settle()
        block = w.findChild(RemindersBlock)
        for fid, aid, name, _text, hover in tuple(block.data.get("actives", ())):
            for choice in [c for c, _n in hover.get("choices", ())][:1] or [""]:
                w.answer_choice = choice
                try:
                    r = block.press_active(fid, aid, hover, name)
                    done += r is not None and r.ok
                except Exception as err:       # noqa: BLE001 - the list of the buttons that fall
                    bad.append((fid, aid, repr(err)))
                kit.settle()
        w.close()
    return bad, done > 15


@S.case("switch", "a Tilahun, knight, axes, movements 2, a mark on -> Ranniag -> Godbound: every tab, Lite, the sheet and the wheel open in "
        "between; the hero comes back equal", (True, True))
def _():
    s, w = window_of(t.draft("tilahun", "full", "vindicators", "knight", [("vindicators", "group", "axes")]), "sw")
    s.set_editor_mode(True)
    s.dispatch("start_combat")
    s.dispatch("activate_status", sid="gb_tilahun_max")
    strip = lambda ch: replace(ch, log=(), log_seq=0)
    was = strip(s.character)
    seen = 0
    for mid in ("ranniag", "godbound"):
        assert s.dispatch("catalog_add", **ui_data.take_params(s, "mechanics", mid)).ok
        w.character_changed()
        kit.settle()
        tabs = w.findChild(TabsBlock)
        for i in range(len(tabs.tabs)):
            tabs.choose(i)
            kit.settle()
            seen += 1
        assert sheet_page.page(s, tr)
        menu = radial_window.open_menu(w, "attacks")
        kit.settle()
        if menu is not None:
            menu.close()
        m = lite_mode.of(w)
        w.actions["lite"].trigger()
        kit.settle()
        assert m.lite is not None
        w.actions["lite"].trigger()
        kit.settle()
    now = strip(s.character)
    w.close()
    return seen > 20, now == was


if __name__ == "__main__":
    sys.exit(S.run())

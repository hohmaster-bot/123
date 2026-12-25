"""Package 90: what the play of four heroes from zero found. Expected numbers by hand from RULES."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for p in (HERE, HERE.parent / "core", HERE.parent / "model", HERE.parents[2]):
    sys.path.insert(0, str(p))

import _p74_kit as kit  # noqa: E402
from _runner import Suite  # noqa: E402
from test_p79be import strong  # noqa: E402
from test_p82_ui import creation  # noqa: E402

S = Suite("test_p90_play")


def made(race, cls, picks=()):
    """The session of a draft and of the hero it gives (the window's own way)."""
    from wp.ui import creation_finish
    _s, w = strong("c" + cls[:3])
    c = creation(w, "Zed" + cls[:3])
    c.session.set_race(race)
    c.session.set_class(cls)
    for group, option in picks:
        c.session.set_option(group, option)
    kit.settle()
    from wp.app.creation_session import numbers
    draft = numbers(c.session)
    c.ask_choice = lambda *a, **k: "create"
    ok = creation_finish.create(c)
    kit.settle()
    return ok, draft, numbers(w.session), w


@S.case("energy of the draft", "Ragmal, Mekhanik, Con 10 + 2: HP d6 6 + 1 = 7, BP 2, balance 2 + 3 (race) = 5, on the line of the draft and on the sheet", (True, 5, 5, 2))
def _():
    ok, draft, sheet, w = made("ragmal", "mekhanik")
    w.close()
    return ok, draft["balance"], sheet["balance"], sheet["bp"]


@S.case("a pool button pays", "Otstupnik: mana into the unstable energy is one action (class text): in combat 3 -> 2, one undo gives it back; out of combat nothing",
        (3, 2, 3, 3))
def _():
    from wp.commands.action_cmds import actions_current
    _ok, _draft, _sheet, w = made("skerde", "otstupnik")
    s = w.session
    pid = next(p.pid for p in s.character.pools if any(a.kind == "transfer" for a in p.actions))
    act = next(a.aid for p in s.character.pools if p.pid == pid for a in p.actions if a.kind == "transfer")
    s.dispatch("pool_action", pid=pid, action=act, n=1)
    calm = actions_current(s.character)
    s.dispatch("long_rest")
    s.dispatch("start_combat")
    s.dispatch("pool_action", pid=pid, action=act, n=1)
    paid = actions_current(s.character)
    s.undo()
    back = actions_current(s.character)
    w.close()
    return calm, paid, back, 3


@S.case("cantrips left", "Int 14 + 2 = 16: the words after the cast name what is left after it, like the button of the tab", True)
def _():
    from wp.app import ui_data
    from wp.ui import run_action
    _ok, _draft, _sheet, w = made("skerde", "volshebnik")
    s, said = w.session, []
    before = ui_data.cast_offer(s, circle=0)["cantrips"]
    w.info = lambda title, text="": said.append(text)
    run_action.cast(w, s, w.tr, lambda cmd, **k: s.dispatch(cmd, **k), "", 0)
    after = ui_data.cast_offer(s, circle=0)["cantrips"]
    w.close()
    return after[0] == before[0] - 1 and w.tr("cast.cantrips", cur=after[0], max=after[1]) in said[0]


@S.case("one name of BP", "one number has one name: the old short word (O + B) stands in no Russian text", [])
def _():
    import json
    import re
    texts = json.loads((HERE.parents[2] / "wp/i18n/ru.json").read_text(encoding="utf-8"))
    old = "\u041e\u0411"
    return [k for k, v in texts.items() if isinstance(v, str) and re.search(r"(?<!\w)" + old + r"(?!\w)", v)]


@S.case("a line goes", "the words of a press stand till the next change of the hero: the damage in Resources, the refusal in Statuses", ((True, True), ("", "")))
def _():
    s, w = strong("line")
    res, st = w.blocks["resources"], w.blocks["statuses"]
    res.run("adjust_value", resource="spirit", delta=-1)
    res.say("damage 7")
    st.run("remove_status", sid="nobody")
    kit.settle()
    now = bool(res.message.text()), bool(st.message.text())
    s.dispatch("adjust_value", resource="spirit", delta=1)
    kit.settle()
    later = res.message.text(), st.message.text()
    w.close()
    return now, later


@S.case("an empty search", "a search with nothing found is not an empty catalog", (True, True))
def _():
    from wp.ui.page_window import open_page
    _s, w = strong("srch")
    page = open_page(w, "catalogs").page
    kit.settle()
    page.search.setText("qqqqq")
    kit.settle()
    said = page.empty.text() == w.tr("tabs_page.nothing_found"), w.tr("tabs_page.nothing_found") != w.tr("tabs_page.catalogs.empty")
    w.close()
    return said


@S.case("a way out", "every question with buttons has one more way: Esc and the cross close it, and that is no answer; a question with its own Cancel / Back gets no second one",
        ("", 3, "cancel", 2, "back", 2))
def _():
    _s, w = strong("out")
    got = []
    for choices in ((("a", "A"), ("b", "B")), (("save", "S"), ("cancel", "C")), (("back", "R"), ("create", "D"))):
        box = w.choice_box("q", choices)
        got += [box.keys.get(box.escapeButton(), ""), len(box.buttons())]
        box.deleteLater()
    w.close()
    return tuple(got)


@S.case("two of one name", "two daggers in the hands: the question numbers them, the ability keeps the plain name", ((("a", "D (1)"), ("b", "D (2)"), ("c", "E")), ("b", "D")))
def _():
    from types import SimpleNamespace
    from wp.ui import run_action
    _s, w = strong("two")
    asked = []
    w.ask_choice = lambda text, choices, default="": asked.append(choices) or "b"
    got = run_action.pick(w, SimpleNamespace(name="N", text="", choose="weapon"), (("a", "D"), ("b", "D"), ("c", "E")))
    w.close()
    return asked[0], got


@S.case("lists of two of one name", "every list of attacks to choose from takes the numbers: the helper; the rest of a row stays",
        (("a", "D (1)", 1), ("b", "D (2)", 2), ("c", "E", 3)))
def _():
    from wp.app import quick_more as qm
    return qm.numbered(lambda k, **kw: "%s (%d)" % (kw["name"], kw["n"]), (("a", "D", 1), ("b", "D", 2), ("c", "E", 3)))


@S.case("the menu grew", "the portraits of a companion make the menu higher: the board takes the new height, no scroll bars; the same with the line of words at the bottom",
        (True, False, False, True, False, False))
def _():
    from wp.catalog import store
    s, w = strong("grew")
    w.resize(1920, 1040)
    w.show()
    kit.settle()
    before = w.scroll.contentsRect().height()
    dog = next(e for e in store.load_shipped("summon_templates").entries if e["id"] == "sample_companion")
    s.dispatch("summon_from_template", entry=dog)
    kit.settle(8)
    out = (w.scroll.contentsRect().height() < before, w.scroll.verticalScrollBar().isVisible(), w.scroll.horizontalScrollBar().isVisible())
    after = w.scroll.contentsRect().height()
    w.status("Words")
    kit.settle(8)
    out += (w.scroll.contentsRect().height() < after, w.scroll.verticalScrollBar().isVisible(), w.scroll.horizontalScrollBar().isVisible())
    w.close()
    return out


@S.case("the crossbow shoots", "Dex 14 + 2 = 16, BAB 0, a simple weapon the wizard knows by its group: to hit from Dex; the copy of an older file learns it, a kind the player set stays",
        ("ranged", "ranged", "thrown", "melee"))
def _():
    from dataclasses import replace
    from wp.catalog import store
    from wp.storage import entry_fill
    now = next(e for e in store.load_shipped("weapons").entries if e["id"] == "light_crossbow")
    s, w = strong("bow")
    from wp.model.character import Item
    ch = s.character
    w.close()
    got = []
    for kind, app in (("melee", "2026.12.25.4"), ("thrown", "2026.12.25.4"), ("melee", "2026.12.25.5")):
        old = replace(ch, items=(Item("x", "X", kind="weapon", wkind="light_crossbow", attack_kind=kind),))
        got.append(entry_fill.fill(old, app).items[0].attack_kind)
    return (now["attack_kind"],) + tuple(got)


@S.case("ranks that count", "RULES/skills.md: a specialized skill has at least as many ranks as the level: the column says 3 at level 3, not 0; an ordinary one says what was bought", (3, 0))
def _():
    from dataclasses import replace
    from wp.app import views
    from wp.core.skills import SPECIALIZED
    s, w = strong("rank")
    ch = s.character
    w.close()
    one, two = ch.skills[0], ch.skills[1]
    ch = replace(ch, level=3, skills=(replace(one, tier=SPECIALIZED, ranks=0), replace(two, tier="normal", ranks=0)))
    return tuple(row[2] for row in views.skills(ch))


@S.case("the name first", "the list of spells of the creation, search sleep: the spell of that name is the first row, texts with the word stand after the names", ("Sleep", True))
def _():
    from wp.ui import creation_add
    s, w = strong("find")
    c = creation(w, "Zedfind")
    c.session.set_class("volshebnik")
    kit.settle()
    c.searches["magic"] = "sleep"
    view = creation_add.AddView(c, "magic", lambda: None)
    names = [o.name for o in view.shown()]
    w.close()
    named = ["sleep" in n.casefold() for n in names]
    return names[0], named == sorted(named, reverse=True)


@S.case("the start goes on", "stage 4 point 4: the last hero cannot be read for a reason nobody foresaw: the error is told once, the program opens with the demo hero, the file stays",
        (1, True, True))
def _():
    from wp.ui import app
    s, w = strong("start")
    s.save()
    w.set_setting("last_character", s.name)
    bad, real, told, hook = s.name, s.open, [], sys.excepthook

    def opened(name):
        if name == bad:
            raise KeyError("weapons")
        return real(name)
    s.open, sys.excepthook = opened, lambda *a: told.append(a[0])
    try:
        got = app.start_character(w)
    finally:
        sys.excepthook = hook
    out = (len(told), got != bad, bad in s.list_characters())
    w.close()
    return out


@S.case("the mark goes", "the school text: the mark falls when the overload comes to 0: end of combat, long rest, the button minus; at overload 1 it stays; one undo brings both back",
        ((False, 0), (False, 0), (False, 0), (True, 1), (True, 2)))
def _():
    out = []
    for steps in ((("end_combat", {}),), (("long_rest_end_combat", {}),), (("adjust_value", dict(resource="overload", delta=-2)),),
                  (("adjust_value", dict(resource="overload", delta=-1)),), (("end_combat", {}), "undo")):
        s, w = strong("mark%d" % len(out))
        from dataclasses import replace
        from wp.core import effects as ef
        s.dispatch("start_combat")
        s.dispatch("adjust_value", resource="overload", delta=2)
        s.character = replace(s.character, statuses=s.character.statuses + (ef.activate(ef.Status("Mark", "m", tags=("field_mark",))),))
        for step in steps:
            s.undo() if step == "undo" else s.dispatch(step[0], **step[1])
        out.append((any(x.active for x in s.character.statuses if x.sid == "m"), s.character.overload))
        w.close()
    return tuple(out)


@S.case("one Edit", "a selected spell and an own thing: in play one button Edit (the short form), in the editor mode one too (the full form), never two of one word",
        ((1, 1), (1, 1)))
def _():
    from dataclasses import replace
    from wp.app.gear_data import OWN
    from wp.model.character import Item, Spell
    s, w = strong("edit")
    s.character = replace(s.character, spells=(Spell("sp", "Sp", circle=1),), items=(Item("own", "Own", source=OWN),))
    w.show()
    out = []
    for on in (False, True):
        s.set_editor_mode(on)
        for tab in ("spells", "inventory"):
            w.blocks["tabs"].show_tab(tab)
            page = w.blocks["tabs"].pages[tab]
            page.refresh(s)
            page.table.setCurrentCell(-1, -1)
            page.select(next(i for i, r in enumerate(page.rows) if r is not None))
            kit.settle()
            word = w.tr("tabs_page.edit_record")
            out.append(sum(1 for b in page.buttons.values() if not b.isHidden() and b.text() == word))
    w.close()
    return tuple(out[:2]), tuple(out[2:])


@S.case("what is done first", "the cell chooser, a typed name: the attack stands before the thing of the same name; nothing typed: the commands first", ("attack", "item", "command"))
def _():
    from wp.app import quick_cells as qc
    from wp.app import quick_more as qm
    from test_p79be import weapon
    s, w = strong("seek")
    weapon(s, w, "Zubr")
    kit.settle()
    found = [r[3] for r in qm.everywhere(s, w.tr, "zubr")]
    first = qm.everywhere(s, w.tr, "")[0][3]
    w.close()
    return found[0], found[-1] if qc.ITEM in found else "", first


@S.case("the menu of Lite", "it wears the look of Lite (it was white over the dark theme); the empty page of the drives says where one is added", (True, True))
def _():
    from _p75_kit import lite
    _s, w, m = lite("p90menu")
    menu = m.lite.bar.open_menu()
    same = bool(menu.styleSheet()) and menu.styleSheet() == m.lite.styleSheet()
    told = w.tr("menu.editor") in w.tr("tabs_page.drives.empty") and w.tr("tabs_page.drives.add_drive") in w.tr("tabs_page.drives.empty")
    w.close()
    return same, told


@S.case("a creature says", "the card of a companion stands in place of the sheet: its copied throw is told on the line of the window; on the sheet by the actions", (True, True))
def _():
    from wp.ui import roll_copy
    s, w = strong("p90cre")
    cid = s.dispatch("create_creature", fields=dict(name="Spark", tier="companion", hp_max="10")).info["id"]
    w.creatures.show_creature(cid)
    roll_copy.put(w, "/r 1d20+5", "Spark 1d20+5")
    on_card = "Spark" in w.statusBar().currentMessage()
    w.creatures.show_creature("")
    roll_copy.put(w, "/r 1d20+6", "Zed 1d20+6")
    on_sheet = "Zed" in w.blocks["combat"].message.text()
    w.close()
    return on_card, on_sheet


@S.case("whom it guards", "the steam drone asks whom it guards: the name stands on its small card", True)
def _():
    import test_p89b_mekhanik as mk
    from PySide6.QtWidgets import QLabel
    from wp.ui.creature_ref import refs
    s, w = strong("p90who")
    s.new("Mekh", mk.mech(2, "personal_steam"))
    w.character_changed()
    s.dispatch("use_active", fid="mekh_personal_steam", aid="steam", label="Lira")
    kit.settle()
    said = [x.text() for x in refs(w.creatures.host, s)[0].findChildren(QLabel)]
    w.close()
    return any("Lira" in x for x in said)


if __name__ == "__main__":
    sys.exit(S.run())

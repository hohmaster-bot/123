"""Package 90: what the play of four heroes from zero found. Expected numbers by hand from RULES."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for p in (HERE, HERE.parent / "core", HERE.parents[2]):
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


@S.case("the menu grew", "the portraits of a companion make the menu higher: the board takes the new height, no scroll bars", (True, False, False))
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
    w.close()
    return out


if __name__ == "__main__":
    sys.exit(S.run())

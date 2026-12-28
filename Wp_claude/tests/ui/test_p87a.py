"""Package 87A through the window: the button "Movement" and its counter; the attack and the damage as two buttons of a row,
the ticks under the last attack, the switches of the damage, the setting, the cells, the combat log, Lite.
Str 16 (+3), "Saw" 2d6+3. The clipboard is an object of the test. Run: python Wp_claude/tests/ui/test_p87a.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import old_rolls  # noqa: E402,F401  the exact lines of the old look

import _p74_kit as kit  # noqa: E402

from wp.app import strikes as st  # noqa: E402
from wp.core.effects import Effect, Status  # noqa: E402
from wp.model.character import Feat, Maneuver, Special  # noqa: E402
from wp.ui import fight_log_window as flw  # noqa: E402
from wp.ui import roll_copy as rc  # noqa: E402

from PySide6.QtCore import QRect  # noqa: E402
from wp.ui import lite_mode, overlay_win as ow  # noqa: E402
from _p75_kit import Keys, settle  # noqa: E402
from test_p79be import attack_list, strong, weapon, widgets  # noqa: E402

S = Suite("test_p87a")


def fighter(tag, *statuses, fight=True, maneuvers=()):
    s, w = strong(tag)
    it = weapon(s, w, "Saw", damage_medium="2d6")
    w.set_setting("roll_damage_way", "apart")
    s.character = replace(s.character, statuses=tuple(statuses), maneuvers=tuple(maneuvers),
                          feats=s.character.feats + (Feat("bal", "Poise", effects=(Effect("balance_max", 10),)),))
    if fight:
        assert s.dispatch("start_combat").ok
        s.character = replace(s.character, balance_current=5)
    show(w)
    return s, w, it


def show(w):
    w.character_changed()
    kit.settle()


def strike(sid, active=False, **data):
    return Status(sid.upper(), sid=sid, active=active, strike=data)


def strip(w):
    return attack_list(w).widgets.get(("strip", ""), {})


def rolls(w):
    """The dice of the text of the clipboard."""
    return [x.split(" ")[1] for x in w.clipboard.text.split("\n") if x]


@S.case("two-buttons", "the attack throws the attack and the lucky one; then its damage is lit; the damage throws only itself",
        (["1d20cs>20+3", "1d20cs>20"], "\u0423\u0440\u043e\u043d 2d6+3", ["2d6+3"], 2))
def _():
    s, w, it = fighter("two")
    widgets(w, it)["button"].click()
    kit.settle()
    first = rolls(w)
    lit = widgets(w, it)["damage"].text()
    widgets(w, it)["damage"].click()
    kit.settle()
    return first, lit, rolls(w), w.clipboard.count


@S.case("no-strip", "before an attack there is no line of ticks; after it none either for a plain "
                    "character (package 87B: the player throws the crit himself)", (0, []))
def _():
    s, w, it = fighter("nostrip")
    before = len(strip(w))
    widgets(w, it)["button"].click()
    kit.settle()
    return before, list(strip(w))


@S.case("switch", "a tick is the status itself: on in both places, the button shows the macro at once, the price goes with the "
                  "damage", ("\u0423\u0440\u043e\u043d (2d6+3)*2", True, 5, ["(2d6+3)*2"], 3, False))
def _():
    s, w, it = fighter("switch", strike("x", double=True, cost_balance=2))
    widgets(w, it)["button"].click()
    kit.settle()
    strip(w)["sid:x"].click()
    kit.settle()
    text, on, whole = widgets(w, it)["damage"].text(), s.character.statuses[0].active, s.character.balance_current
    widgets(w, it)["damage"].click()
    kit.settle()
    return text, on, whole, rolls(w), s.character.balance_current, s.character.statuses[0].active


@S.case("everywhere", "a switch that is on is seen in the damage button of every row before any attack; its cell of the quick panel "
                      "is grey with the reason while its condition is not met",
        ("\u0423\u0440\u043e\u043d (2d6+3)*2", True, True, False))
def _():
    from wp.app import quick_cells as qc
    s, w, it = fighter("everywhere", strike("x", active=True, double=True), strike("y", dice="1d8", condition="moved_ge:1"))
    cell = {"kind": "status", "id": "sid:y", "name": ""}
    cell["id"] = qc.SID + "y"
    text = widgets(w, it)["damage"].text()
    state = lambda: qc.state(s, w.tr, "ru", cell)
    first = state()
    s.dispatch("move")
    return text, first.dim, bool(first.why), state().dim


@S.case("other-row", "the damage of a row that did not attack throws that row, plain", ["1d4+3"])
def _():
    s, w, it = fighter("other")
    other = weapon(s, w, "Knife", damage_medium="1d4")
    widgets(w, it)["button"].click()
    kit.settle()
    widgets(w, other)["damage"].click()
    return rolls(w)


@S.case("hits", "three targets: \"Hit: 1 2 3\"; the second one missed: two damages", (3, 3, 2))
def _():
    m = Maneuver("t", "Sweep", special=Special(with_what="any", targets=True))
    s, w, it = fighter("hits", maneuvers=(m,))
    w.answer_int = 3
    w.ask_int = lambda *_a, **_k: 3
    rc.copy_maneuver(w, "t", record=next(r["id"] for r in attack_list(w).rows if r.get("weapon") == it.iid))
    kit.settle()
    attacks = rolls(w).count("1d20cs>20+3")
    hits = [k for k in strip(w) if k.startswith("hit:")]
    strip(w)["hit:1"].click()
    kit.settle()
    rc.last_damage(w, w.blocks["combat"].run)
    return attacks, len(hits), rolls(w).count("2d6+3")


@S.case("new-round", "the line of the ticks goes with the round", (True, False))
def _():
    s, w, it = fighter("round", strike("x", double=True))
    widgets(w, it)["button"].click()
    kit.settle()
    first = bool(strip(w))
    w.blocks["combat"].press("zero")
    kit.settle()
    return first, bool(strip(w))


@S.case("moves", "the button: an action, the counter 1; the hand correction; out of combat the counter is not there",
        ("\u0414\u0432\u0438\u0436\u0435\u043d\u0438\u0439: 0", "\u0414\u0432\u0438\u0436\u0435\u043d\u0438\u0439: 1", 1, 4, True))
def _():
    s, w, it = fighter("moves")
    block = w.blocks["combat"]
    first = block.move_count.text()
    left = s.view("combat")["actions"]["current"]
    block.buttons["move"].click()
    kit.settle()
    second = block.move_count.text()
    spent = left - s.view("combat")["actions"]["current"]
    w.ask_int = lambda *_a, **_k: 4
    block.move_count.click()
    kit.settle()
    n = s.character.moves_round
    s.dispatch("end_combat")
    show(w)
    return first, second, spent, n, block.move_count.isHidden()


@S.case("together", "the old way: the attack throws the damage too; no line without switches; with one a new damage \"in place of "
                    "the last one\"", (["1d20cs>20+3", "2d6+3"], {}, ["sid:x"], True))
def _():
    s, w, it = fighter("together")
    w.set_setting("roll_damage_way", "together")
    show(w)
    widgets(w, it)["button"].click()
    kit.settle()
    first, none = rolls(w), strip(w)
    s.character = replace(s.character, statuses=(strike("x", max=True),))
    show(w)
    keys = list(strip(w))
    rc.last_damage(w, w.blocks["combat"].run)
    return first, none, keys, "\u0432\u043c\u0435\u0441\u0442\u043e \u043f\u0440\u043e\u0448\u043b\u043e\u0433\u043e" in w.clipboard.text


@S.case("peace", "out of combat the damage after a copied attack only copies: no command", (["2d6+3"], 0))
def _():
    s, w, it = fighter("peace", fight=False)
    n = len(s.character.log)
    widgets(w, it)["button"].click()
    kit.settle()
    widgets(w, it)["damage"].click()
    return rolls(w), len(s.character.log) - n


@S.case("log", "the combat log: the damage of an attack line once more", ["2d6+3"])
def _():
    s, w, it = fighter("log")
    widgets(w, it)["button"].click()
    kit.settle()
    box = flw.FightLogWindow(w, w)
    box.rows[0].damage.click()
    box.close()
    return rolls(w)


@S.case("cells", "the quick panel: movement, the damage of the last attack; a cell with the crit of an older "
                 "version looks empty, says why and throws nothing", (1, ["2d6+3"], ["2d6+3"], ("", True)))
def _():
    from wp.ui import quick_run
    s, w, it = fighter("cells")
    widgets(w, it)["button"].click()
    kit.settle()
    panel = w.blocks["quick_access"].panel
    out = []
    for cid in ("move", "last_damage", "last_crit"):
        quick_run.press(panel, 0, {"kind": "command", "id": cid})
        kit.settle()
        out.append(s.character.moves_round if cid == "move" else rolls(w))
    from wp.app import quick_cells as qc
    st_ = qc.state(s, w.tr, "ru", {"kind": "command", "id": "last_crit", "name": "x"})
    return tuple(out) + ((st_.name, st_.why == w.tr("quick.retired.last_crit")),)


@S.case("folded", "a small window: the menu of the folded attacks holds the damage of the last attack", (False, ["2d6+3"], False))
def _():
    s, w, it = fighter("folded")
    b = w.blocks["combat"]
    b._popup = lambda menu, at: None
    before = "damage" in b.open_attacks()
    widgets(w, it)["button"].click()
    w.clipboard.text = ""
    acts = b.open_attacks()
    acts["damage"].trigger()
    return before, rolls(w), "crit" in acts


@S.case("crit-words", "the crit is only words: the range, the multiplier and what the confirmation gets (x2 +0, x3 +4)",
        (True, True))
def _():
    s, w, it = fighter("critwords")
    first = widgets(w, it)["crit"].text()
    s.character = replace(s.character, items=tuple(replace(x, crit_mult=3, crit_range=19) if x.iid == it.iid else x
                                                   for x in s.character.items))
    show(w)
    return "20 \u00d72" in first and first.endswith("+0"), "19-20 \u00d73" in widgets(w, it)["crit"].text() and widgets(w, it)["crit"].text().endswith("+4")


@S.case("smallest", "the smallest window: the damage and the healing stand once, under the HP; the new round and the movement stay",
        ([False, False, False, False], [True, True, False, False], [False, False]))
def _():
    s, w, it = fighter("smallest")
    b = w.blocks["combat"]
    hidden = lambda: [b.buttons[k].isHidden() for k in ("take_damage", "heal", "zero", "move")]
    plain = hidden()
    b.set_fold(frozenset(["attacks", "hits"]), True)
    from PySide6.QtWidgets import QPushButton
    twins = [w.tr("resources.button." + k) for k in ("take_damage", "heal")]
    there = {x.text(): x.isHidden() for x in w.blocks["resources"].findChildren(QPushButton)}
    return plain, hidden(), [there[t] for t in twins]


@S.case("settings", "Rolls: the damage has its choice; the ticks that show belong to it", ((False, True), (True, False)))
def _():
    from wp.ui.roll_box import RollBox
    s, w, it = fighter("set", fight=False)
    box = RollBox(w)
    box.retranslate(w.tr)
    out = []
    for way in ("apart", "together"):
        box.way.setCurrentIndex(box.way.findData(way))
        box.set(st.SETTING, way)
        box.refresh(s)
        out.append((not box.checks["roll_damage"].isHidden(), not box.checks["roll_lucky_apart"].isHidden()))
    return tuple(out)


@S.case("lite", "Lite: the same two buttons, no ticks of a plain character and the movement", (["2d6+3"], [], 1))
def _():
    s, w, it = fighter("lite")
    m = lite_mode.of(w)
    m.hotkeys = ow.Hotkeys(Keys(()))
    w.actions["lite"].trigger()
    m.lite.fixed = QRect(0, 0, 1920, 1080)
    m.lite.place()
    settle()
    plates = [p.block for p in m.lite.plates.values()]
    block = next(b for b in plates if hasattr(b, "attack_list") and b.attack_list.isVisible())
    row = block.attack_list.widgets[("attack", next(r["id"] for r in block.attack_list.rows if r.get("weapon") == it.iid))]
    row["button"].click()
    settle()
    row = block.attack_list.widgets[("attack", next(r["id"] for r in block.attack_list.rows if r.get("weapon") == it.iid))]
    ticks = list(block.attack_list.widgets.get(("strip", ""), {}))
    row["damage"].click()
    settle()
    got = rolls(w)
    fight = next(b for b in plates if hasattr(b, "move_count") and not b.buttons["move"].isHidden())
    fight.buttons["move"].click()
    return got, ticks, s.character.moves_round


@S.case("form", "\"Create...\": a switch of the damage with its own form is on the sheet with what was typed",
        {"dice": "1d8", "condition": "moved_ge:2", "kinds": ("ranged",)})
def _():
    from test_p79ba import hero, make
    s, w = hero("strikeform")

    def boxes(dlg):
        box = dlg.boxes["@strike"]
        box.dice.setText("1d8")
        box.condition.setText("moved_ge:2")
        box.kind.setCurrentIndex(box.kind.findData("ranged"))
    make(w, "strike", {"name": "Boost"}, boxes=boxes)
    got = next(x for x in s.character.statuses if x.name == "Boost").strike
    return {k: tuple(v) if isinstance(v, (list, tuple)) else v for k, v in dict(got).items()}


if __name__ == "__main__":
    sys.exit(S.run())

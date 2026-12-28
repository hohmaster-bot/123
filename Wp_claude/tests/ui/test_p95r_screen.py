"""Package 95R B4, C2, C4 on the new main screen: the number beside the weapon, "Hit" / "Missed", the field "Enemy AC", "Now possible". The
browser is a fake. With WP_SHOTS=<folder> the pictures are written there. Run: python Wp_claude/tests/ui/test_p95r_screen.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, "..", "core"), os.path.join(HERE, "..", "model")):
    sys.path.insert(0, p)
import _ns_kit as nsk  # noqa: E402
from _runner import Suite  # noqa: E402

from wp.app import roll_read as rr  # noqa: E402
from wp.roll20 import browsers as br  # noqa: E402
from wp.roll20 import client as cl  # noqa: E402

from test_p86r import Fake  # noqa: E402

S = Suite("test_p95r_screen")
SHOTS = os.environ.get("WP_SHOTS", "")


def screen(read=True, hero="full_ranger", **more):
    s, w = nsk.window(hero, fight=True, **more)
    w.roll20.found = [br.Browser("edge", "Edge", "e.exe", "chromium")]
    w.roll20.make = Fake
    for key, value in (("roll_format", "labels"), ("roll_target", "roll20"), ("roll_read", read), ("roll_lucky_apart", False)):
        w.set_setting(key, value)
    w.character_changed()
    nsk.settle(3)
    return s, w, w.blocks["combat"].attacks_block


def came(w, *rolls):
    job, _lines, tag = w.roll20.worker.jobs.pop(0)
    w.roll20.worker.results.append((job, tag, cl.Result(cl.OK, {}, tuple(rolls), "")))
    w.roll20.tick()
    nsk.settle(3)


def shot(w, name):
    if SHOTS:
        w.grab().save(os.path.join(SHOTS, name + ".png"))


def first(a):
    """The row of the first weapon that can strike."""
    return next((k, d) for k, d in a.widgets.items() if k[0] == "attack" and d["button"].isEnabled())


def rects(a, w):
    return {k + (p,): nsk.rect_in(d[p], w).getRect() for k, d in a.widgets.items() for p in ("button", "hit", "damage")}


@S.case("off", "without the reading: no field of the AC, no number", (True, None))
def _():
    s, w, a = screen(read=False)
    return a.enemy.isHidden(), rr.mark(s, first(a)[0])


@S.case("beside", "the press of a weapon, 8 on the die: the number stands first in the words beside it, two buttons; no button of a weapon moves; "
        "'Missed' writes the word there and the buttons go", (True, ["read:hit", "read:miss"], True, True, []))
def _():
    s, w, a = screen()
    key, d = first(a)
    was = rects(a, w)
    hit = next(r for r in a.rows if r["id"] == key[1])["to_hit"] + 10
    d["button"].click()
    nsk.settle(2)
    came(w, (8 + hit, (8,)))
    d = a.widgets[key]
    number = d["crit"].shown()[0][0] == rr.short(w.tr, rr.mark(s, key)) and d["crit"].fontMetrics().horizontalAdvance(d["crit"].shown()[0][0]) <= d["crit"].width()
    buttons = [k for k in d if k.startswith("read:")]
    shot(w, "read_buttons")
    same = rects(a, w) == was
    d["read:miss"].click()
    nsk.settle(2)
    d = a.widgets[key]
    return number, buttons, same, "\u041c\u0438\u043c\u043e" in d["crit"].parts[0][0], [k for k in d if k.startswith("read:")]


@S.case("ac", "the AC typed into the field: no question any more, the word at once; the field is inside the block, over nothing", (True, True, True, True))
def _():
    s, w, a = screen()
    key, d = first(a)
    a.enemy.setText("1")
    a.enemy.textEdited.emit("1")
    d["button"].click()
    nsk.settle(2)
    came(w, (12, (8,)))
    d = a.widgets[key]
    shot(w, "read_ac")
    f = nsk.rect_in(a.enemy, w)
    over = [b for b in list(a.tabs.values()) + [a.series] if not b.isHidden() and nsk.rect_in(b, w).intersects(f)]
    return not [k for k in d if k.startswith("read:")], "\u041f\u043e\u043f\u0430\u043b" in d["crit"].parts[0][0], not over, nsk.rect_in(a, w).contains(f)


@S.case("small", "1366x768: the field and the row of attacks fit too", (True, True))
def _():
    s, w, a = screen(size=(1366, 768)) if "size" in nsk.window.__code__.co_varnames else screen()
    f = nsk.rect_in(a.enemy, w)
    over = [b for b in list(a.tabs.values()) + [a.series] if not b.isHidden() and nsk.rect_in(b, w).intersects(f)]
    shot(w, "read_small")
    return not over, a.series.width() > 40


@S.case("now", "Blur on the hero: 'Now possible' has the button with the percent, a press throws it", (True, True))
def _():
    s, w, a = screen()
    entry = {"id": "x_blur", "name": "Blur", "kind": "buff", "duration": "infinite", "effects": [{"target": "miss_chance", "value": 20, "note": "Blur"}]}
    assert s.dispatch("apply_status", entry=entry).ok
    w.character_changed()
    nsk.settle(3)
    from wp.ui import ns_kit as nk
    found = [b for b in w.findChildren(nk.Button) if b.text() == "\u041f\u0440\u043e\u043c\u0430\u0445 20 %" and b.isVisibleTo(w)]
    shot(w, "miss_button")
    w.roll20.worker.jobs.clear()
    if found:
        found[0].click()
    return len(found) == 1, bool(w.roll20.worker.jobs) and "[[1d100 ]]" in w.roll20.worker.jobs[0][1][0]


if __name__ == "__main__":
    sys.exit(S.run())

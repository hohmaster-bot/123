"""Queue task 70, stage 2 in the window: the page "Mine", editing in the play, the offer for a hero whose copies are old.
Run: python Wp_claude/tests/ui/test_p99_own.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
import _ns_kit as nsk  # noqa: E402
from _runner import Suite  # noqa: E402

from wp.app import create as cr  # noqa: E402
from wp.app import sharing  # noqa: E402
from wp.ui import form_dialog as fd  # noqa: E402
from wp.ui.ns_own import open_own  # noqa: E402

S = Suite("test_p99_own")
AC = {"target": "ac", "value": 1}


def window():
    s, w = nsk.window("rn_ranger")
    for kind, fields in (("weapons", {"name": "\u041a\u043b\u0438\u043d\u043e\u043a", "groups": ["basic_simple"], "damage_medium": "1d8", "hands": 1}),
                         ("items", {"name": "\u041a\u043e\u043b\u044c\u0446\u043e", "slot": "ring", "effects_off": [AC], "usage": {"charges": 3, "recharge": "long_rest"}}),
                         ("feats", {"name": "\u0421\u043d\u043e\u0440\u043e\u0432\u043a\u0430", "effects": [AC]})):
        assert s.catalog_command(kind, "catalog_add_entry", fields=fields).ok
    return s, w


def names(page):
    return [x if isinstance(x, str) else x.name for x in page.lines]


@S.case("page", "the kinds with their counts, the list by kind; the search; the words of what it gives; nothing sideways",
        (["\u041e\u0440\u0443\u0436\u0438\u0435", "\u041a\u043b\u0438\u043d\u043e\u043a", "\u0414\u043e\u0441\u043f\u0435\u0445\u0438 \u0438 \u0432\u0435\u0449\u0438", "\u041a\u043e\u043b\u044c\u0446\u043e", "\u0427\u0435\u0440\u0442\u044b", "\u0421\u043d\u043e\u0440\u043e\u0432\u043a\u0430"], "3", ["\u0414\u043e\u0441\u043f\u0435\u0445\u0438 \u0438 \u0432\u0435\u0449\u0438", "\u041a\u043e\u043b\u044c\u0446\u043e"], True))
def _():
    s, w = window()
    p = open_own(w).page
    p.show_data()
    whole, count = names(p), p.kinds[""].tail
    p.find.setText("\u043a\u043e\u043b\u044c\u0446")
    found = names(p)
    p.find.setText("")
    ring = next(r for r in p.rows if r.name == "\u041a\u043e\u043b\u044c\u0446\u043e")
    return whole, count, found, "\u041a\u0414" in ring.says and "3" in ring.says


@S.case("flow", "in the play: give it to the hero, edit it by the form, the hero's one follows, one undo brings the former back",
        (False, True, "2", "\u041a\u043e\u043b\u044c\u0446\u043e \u0441\u0438\u043b\u044b", "\u041a\u043e\u043b\u044c\u0446\u043e"))
def _():
    s, w = window()
    p = open_own(w).page
    p.show_data()
    ring = next(r for r in p.rows if r.name == "\u041a\u043e\u043b\u044c\u0446\u043e")
    assert p.select(ring.kind, ring.id)
    was = s.editor_mode
    p.side.buttons["take"].click()
    on = next(r for r in p.rows if r.id == ring.id).on_hero
    d = p.edit()
    d.set_text("name", "\u041a\u043e\u043b\u044c\u0446\u043e \u0441\u0438\u043b\u044b")
    d.boxes["@effects_off"].set_rows([dict(AC, value=2)])
    assert d.save(), d.message.text()
    it = s.character.items[-1]
    s.undo()
    return was, on, str(it.effects_off[0].value), it.name, s.character.items[-1].name


@S.case("same", "a similar one: a new form with the fields, another id, the first one untouched", ("1d8", True, "\u041a\u043b\u0438\u043d\u043e\u043a", 4))
def _():
    s, w = window()
    p = open_own(w).page
    p.show_data()
    blade = next(r for r in p.rows if r.name == "\u041a\u043b\u0438\u043d\u043e\u043a")
    p.select(blade.kind, blade.id)
    d = p.same()
    dice = d.widgets["damage_medium"].text()
    d.set_text("name", "\u0412\u0442\u043e\u0440\u043e\u0439")
    assert d.save_as(False)
    p.show_data()
    return dice, d.new_id != blade.id, cr._entry(s, "weapons", blade.id)["name"], len(p.rows)


@S.case("friends", "a pasted code is in the list from friends, and only it", (["\u0414\u043e\u0441\u043f\u0435\u0445\u0438 \u0438 \u0432\u0435\u0449\u0438", "\u041a\u043e\u043b\u044c\u0446\u043e"], True))
def _():
    s, w = window()
    p = open_own(w).page
    p.show_data()
    ring = next(r for r in p.rows if r.name == "\u041a\u043e\u043b\u044c\u0446\u043e")
    w.answer_text = sharing.entry_code(s, ring.kind, ring.id)
    w.answer = False
    r = p.paste()
    p.choose_which("friends")
    return names(p), r.ok


@S.case("offer", "the hero was away while his ring was changed: the line offers it; left = it is silent; changed again = offered again; brought = one undo",
        (False, True, False, True, "3", False, "1"))
def _():
    s, w = window()
    p = open_own(w).page
    p.show_data()
    ring = next(r for r in p.rows if r.name == "\u041a\u043e\u043b\u044c\u0446\u043e")
    p.select(ring.kind, ring.id)
    p.take()
    out, away = [], s.character

    def seen():
        w.character_changed()
        return not w.hint.own.isHidden()
    out.append(seen())
    for n in (2, 3):
        s.catalog_command("items", "catalog_edit_entry", eid=ring.id, effects_off=[dict(AC, value=n)])
        s.character = away
        out.append(seen())
        if n == 2:
            w.hint.leave.click()
            out.append(seen())
            away = s.character
    w.hint.bring.click()
    now = str(s.character.items[-1].effects_off[0].value)
    gone = seen()
    s.undo()
    return tuple(out) + (now, gone, str(s.character.items[-1].effects_off[0].value))


@S.case("shipped", "a shipped entry still opens for editing only in the editor mode; an own one of a kind without a type form opens too", (None, True))
def _():
    s, w = window()
    r = s.catalog_command("drive_types", "catalog_add_entry", fields={"name": "Own"})
    d = fd.open_form(w, "catalog:drive_types", r.info["id"])
    return fd.open_form(w, "catalog:weapons", "rn_longsword"), d is not None


if __name__ == "__main__":
    sys.exit(S.run())

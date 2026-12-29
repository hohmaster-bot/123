"""Queue task 70, stage 1 (ergo/ux3_prompt.txt): the traps of the forms of own things. The expected values by hand from the task and from
RULES/gear.md. Run: python Wp_claude/tests/ui/test_p99_forms.py"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
import _ns_kit as nsk  # noqa: E402
from _runner import Suite  # noqa: E402

from wp.app import condition_words as cw  # noqa: E402
from wp.app import create as cr  # noqa: E402
from wp.app import effect_targets as etg  # noqa: E402
from wp.ui import create_dialog as cd  # noqa: E402
from wp.ui.condition_box import ConditionBox  # noqa: E402
from wp.ui.effect_dialog import EffectDialog  # noqa: E402
from wp.ui.form_dialog import RawWords, label_of  # noqa: E402

S = Suite("test_p99_forms")
KEPT = []


def window():
    if not KEPT:
        KEPT.extend(nsk.window("rn_ranger", editor=True))
    return KEPT


def weapon(pattern="", **preset):
    s, w = window()
    return s, w, cd.open_view(w, "weapon", preset=preset, pattern=pattern)


@S.case("search", "1: the exact word goes into the target; several that only contain it are shown and none is taken; one press takes one",
        ("damage", True, "", True, True))
def _():
    s, w = window()
    d = EffectDialog(w)
    d.search.setText("\u0423\u0420\u041e\u041d")
    exact = d.form()["target"]
    first = d.hits.item(0).text() == "\u0423\u0440\u043e\u043d"
    d.target.setEditText("")
    d.search.setText("\u043e\u0433\u043e\u043d\u044c")
    many = d.form()["target"]
    shown = not d.hits.isHidden() and d.hits.count() > 1
    d.choose_hit(1)
    return exact, first, many, shown, d.form()["target"] == d.found[1][0]


@S.case("numbers", "1: the numbers of the rules are in the list only with the tick", (0, True, 0))
def _():
    s, w = window()
    d = EffectDialog(w)

    def consts():
        return sum(str(d.target.itemData(i)).startswith(etg.CONST) for i in range(d.target.count()))
    a = consts()
    d.numbers.setChecked(True)
    b = consts()
    d.numbers.setChecked(False)
    return a, b > 100, consts()


CONDITIONS = ("", "in_combat", "moved_ge:2", "pressure_le:-4", "pain_ge:3", "still", "first_attack", "status_tag:rage", "wears_le:light",
              "manual:\u0441\u043f\u0438\u043d\u043e\u0439 \u043a \u0441\u0442\u0435\u043d\u0435", "in_combat&pressure_eq:0", "stance:no_such", "pool_ge:tempo:2", "charges_left:feat:x", "\u0431\u0443\u0434\u0443\u0449\u0435\u0435:7", "pain_ge:\u043c\u043d\u043e\u0433\u043e")


@S.case("kept", "2: every condition, also one the list does not know, goes through the box unchanged; read again from its fields it is the same", ([], []))
def _():
    s, w = window()
    boxes = [(c, ConditionBox(w.tr, s, c)) for c in CONDITIONS]
    plain = [c for c, b in boxes if b.text() != c]
    for _c, b in boxes:
        b.touch()
    return plain, [c for c, b in boxes if b.text() != c]


@S.case("words", "2: the list of the effects says the condition in words", ("\u0434\u0432\u0438\u0436\u0435\u043d\u0438\u0439 \u0432 \u044d\u0442\u043e\u043c \u0440\u0430\u0443\u043d\u0434\u0435 2 \u0438 \u0431\u043e\u043b\u044c\u0448\u0435", "\u0442\u043e\u043b\u044c\u043a\u043e \u0432 \u0431\u043e\u044e \u0438 \u0434\u0430\u0432\u043b\u0435\u043d\u0438\u0435 \u0440\u043e\u0432\u043d\u043e 0"))
def _():
    s, w = window()
    return cw.words(w.tr, s.character, "moved_ge:2"), cw.words(w.tr, s.character, "in_combat&pressure_eq:0")


@S.case("chosen", "2: chosen in the window: a number, then a second row", ("moved_ge:3", "moved_ge:3&in_combat", ""))
def _():
    s, w = window()
    b = ConditionBox(w.tr, s)
    r = b.rows[0]
    r.kind.setCurrentIndex(r.kind.findData("moved_ge:"))
    r.number.setValue(3)
    one = b.text()
    two = b.add()
    two.kind.setCurrentIndex(two.kind.findData("in_combat"))
    both = b.text()
    for x in b.rows:
        x.kind.setCurrentIndex(0)
    return one, both, b.text()


@S.case("labels", "3: the activations are prices in spirit", ("\u0410\u043a\u0442\u0438\u0432\u0430\u0446\u0438\u044f \u0434\u043e \u043a\u043e\u0440\u043e\u0442\u043a\u043e\u0433\u043e \u043e\u0442\u0434\u044b\u0445\u0430, \u0434\u0443\u0445", "\u0410\u043a\u0442\u0438\u0432\u0430\u0446\u0438\u044f \u0434\u043e \u0434\u043b\u0438\u043d\u043d\u043e\u0433\u043e \u043e\u0442\u0434\u044b\u0445\u0430, \u0434\u0443\u0445"))
def _():
    s, w = window()
    return label_of(w.tr, "activation_day"), label_of(w.tr, "activation_decade")


@S.case("weapon", "4: the bonus, both prices and the extra damage stand in the open part; +1 without a price is said, with a price not",
        (True, False, True, False, True))
def _():
    s, w, d = weapon()
    keys = dict(cr.layout("weapon", d.fields))["main"]
    seen = all(k in keys for k in cd.ENCHANT + ("damage_parts",)) and d.sections["main"].opened()
    a = not d.note.isHidden()
    d.set_text("enchant", "1")
    b = not d.note.isHidden()
    d.set_text("activation_day", "1")
    c = not d.note.isHidden()
    d.set_text("activation_day", "0")
    said = "+1" in d.note.text()
    d.reject()
    return seen, a, b, c, said


@S.case("kind", "5: made from a longsword it counts as a longsword on the sheet; made from nothing it is a kind of its own", ("rn_longsword", "own"))
def _():
    out = []
    for pattern, name in (("rn_longsword", "\u041c\u043e\u0439 \u043c\u0435\u0447"), ("", "\u041c\u043e\u0439 \u043f\u0440\u0443\u0442")):
        s, w, d = weapon(pattern)
        d.set_text("name", name)
        assert d.save_as(True), d.message.text()
        it = next(i for i in s.character.items if i.name == name)
        out.append(it.wkind if pattern else "own" if it.wkind == d.new_id else it.wkind)
    return tuple(out)


@S.case("wide", "6: no form of a type has a bar to the side; the weapon form is higher than the few lines a scroll area asks for", ([], True))
def _():
    s, w = window()
    bad, high = [], 0
    for view in cr.VIEWS:
        d = cd.open_view(w, view)
        d.show()
        for sec in d.sections.values():
            sec.button.setChecked(True)
        nsk.settle(2)
        if d.scroll.horizontalScrollBar().maximum() > 0:
            bad.append((view, d.scroll.horizontalScrollBar().maximum()))
        if view == "weapon":
            high = d.height()
        d.reject()
    return bad, high >= 500


@S.case("raw", "7: buttons, numbers, grants of a class ability are words, not data to type; an entry with an unknown condition and such data, "
        "opened and saved untouched, is byte for byte the same", (True, True, True))
def _():
    s, w = window()
    entry = {"name": "\u041f\u0440\u043e\u0431\u0430", "class": "rn_scout", "text": "t", "actives": [{"id": "a", "name": "\u0420\u044b\u0432\u043e\u043a", "future": [1, {"x": 2}]}],
             "numbers": [{"k": 1}], "grants": {"armor": "light"}, "statuses": ["x"],
             "effects": [{"target": "ac", "value": 1, "condition": "\u0431\u0443\u0434\u0443\u0449\u0435\u0435:7"}]}
    r = s.catalog_command("class_abilities", "catalog_add_entry", fields=entry, path="")
    assert r.ok, r
    eid = r.info["id"]
    before = json.dumps(cr._entry(s, "class_abilities", eid), sort_keys=True)
    d = cd.open_view(w, "class_ability", eid)
    raw = [k for k in ("actives", "numbers", "grants") if isinstance(d.widgets[k], RawWords)]
    words = "\u0420\u044b\u0432\u043e\u043a" in d.widgets["actives"].text() and "{" not in d.widgets["actives"].text()
    ok = d.save()
    return len(raw) == 3 and words, ok, json.dumps(cr._entry(s, "class_abilities", eid), sort_keys=True) == before


if __name__ == "__main__":
    sys.exit(S.run())

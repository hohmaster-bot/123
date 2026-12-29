"""Queue task 70, stage 4 in the window: the fields of the status a button gives, "It grows", the special attacks of a thing.
Run: python Wp_claude/tests/ui/test_p99_gives_ui.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
import _ns_kit as nsk  # noqa: E402
from _runner import Suite  # noqa: E402

from wp.app import create as cr  # noqa: E402
from wp.app import own_things as ot  # noqa: E402
from wp.ui import create_dialog as cd  # noqa: E402
from wp.ui.effect_dialog import EffectDialog  # noqa: E402
from wp.ui.own_ability_dialog import OwnAbilityDialog  # noqa: E402
from wp.ui.special_dialog import open_special  # noqa: E402

S = Suite("test_p99_gives_ui")
KEPT = []


def window():
    if not KEPT:
        KEPT.extend(nsk.window("rn_ranger"))
    return KEPT


def pick(box, value):
    i = box.findData(value)
    assert i >= 0, value
    box.setCurrentIndex(i)


@S.case("ability", "the form of an own ability: the part is there for a button only; filled it becomes the status of the button", (True, False, "Guarded", 3))
def _():
    s, w = window()
    d = OwnAbilityDialog(w, w.tr)
    d.title.setText("Guard")
    hidden = d.gives_part.isHidden()
    pick(d.mode, "active")
    shown = d.gives_part.isHidden()
    d.gives.name.setText("Guarded")
    d.gives.rounds.setValue(3)
    d.gives.effects.set_rows([{"target": "ac", "value": 2}])
    r = s.dispatch("add_own_ability", **d.params())
    assert r.ok, r.reason
    f = next(x for x in s.character.feats if x.fid == r.info["fid"])
    st = next(x for x in s.character.statuses if x.sid == f.actives[0].add_status)
    return hidden, shown, st.name, st.full_ticks


@S.case("entry", "the same fields in the type Ability; on another the effects are not asked; opened again it is the same form; the page says it",
        ("others", True, None, "Blinded", ("ability", True)))
def _():
    s, w = window()
    d = cd.open_view(w, "ability")
    d.set_text("name", "Dust")
    box = d.boxes["@press_status"]
    empty = box.value()["use_status"]
    box.name.setText("Blinded")
    pick(box.whom, "others")
    hidden = box.effects.isHidden()
    assert d.save_as(False), d.message.text()
    again = cd.edit_own(w, "feats", d.new_id)
    name = again.boxes["@press_status"].name.text()
    again.reject()
    row = next(r for r in ot.rows(s, w.tr) if r.id == d.new_id)
    return cr._entry(s, "feats", d.new_id)["use_status"]["whom"], hidden, empty, name, (row.group, "Blinded" in row.says)


@S.case("grow", "It grows: from level 1 so much, from 5 so much; opened again the rows are filled; an unknown formula stays as it is when closed",
        ("at(level, 1, 1, 1, 1, 2)", (5, 2), "level + pain"))
def _():
    s, w = window()
    e = EffectDialog(w)
    g = e.value.open()
    for i, (level, value) in enumerate(((1, 1), (5, 2))):
        g.rows[i][0].setValue(level)
        g.rows[i][1].setValue(value)
    g.accept()
    text = e.value.text()
    again = e.value.open()
    row = again.rows[1][0].value(), again.rows[1][1].value()
    again.reject()
    e.value.setText("level + pain")
    e.value.open().reject()
    return text, row, e.value.text()


@S.case("thing", "a special attack made in the form of a belt: saved, taken, worn = it is among the techniques; the card says it before that", (1, "Spin", True))
def _():
    s, w = window()
    d = cd.open_view(w, "worn")
    d.set_text("name", "Belt of spin")
    pick(d.widgets["slot"], "belt")
    f = d.boxes["@attacks"].add()
    level_hidden = not f.level.isVisibleTo(f)
    f.name.setText("Spin")
    f.fields.dice.setText("3d6")
    f.accept()
    d.live.show()
    said = any("Spin" in x for x in d.live.got.lines)
    assert d.save_as(True), d.message.text()
    it = s.character.items[-1]
    assert s.dispatch("equip_item", iid=it.iid, swap=True).ok
    m = [x for x in s.character.maneuvers if x.source == "item:" + it.iid]
    return len(m), m[0].name, said and level_hidden


@S.case("whom", "the window of a special attack: the status goes to somebody else", "others")
def _():
    s, w = window()
    d = open_special(w)
    d.name.setText("Trip")
    pick(d.fields.status, "own_status")
    d.fields.status_name.setText("Down")
    pick(d.fields.status_whom, "others")
    d.accept()
    return s.character.maneuvers[-1].special.give_status.get("whom") if ":" not in s.character.maneuvers[-1].source else [
        m for m in s.character.maneuvers if m.name == "Trip"][0].special.give_status.get("whom")


@S.case("special-card", "the window of a special attack has the card too: its attack, a DC that cannot be read is said; saved and another similar: the dice stay",
        (True, True, "4d6", 2))
def _():
    s, w = window()
    n = len(s.character.maneuvers)
    d = open_special(w)
    d.name.setText("Whirl")
    pick(d.fields.damage_mode, "own")
    d.fields.dice.setText("4d6")
    pick(d.fields.save, "fort")
    d.fields.dc.setText("10 +")
    d.live()
    line, wrong = any("Whirl" in x for x in d.got.lines), any(good is False for good, _t in d.got.checks)
    d.fields.dc.setText("10 + 2")
    e = d.save_again()
    dice = e.fields.dice.text()
    e.name.setText("Whirl two")
    e.accept()
    return line, wrong, dice, len(s.character.maneuvers) - n


if __name__ == "__main__":
    sys.exit(S.run())

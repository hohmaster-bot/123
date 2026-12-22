"""Package 76 D: natural attacks through the window: the row with its source, its numbers in the editor mode, an own one made in
the form of a source (wp/ui/attack_list.py, wp/app/data/forms.json)."""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402
from _p75_kit import ru  # noqa: E402

from PySide6.QtWidgets import QComboBox  # noqa: E402

from wp.catalog import store as cs  # noqa: E402
from wp.ui.attack_list import type_name  # noqa: E402
from wp.ui.form_dialog import open_form  # noqa: E402

S = Suite("test_p76d")
TAIL = next(e for e in cs.load_shipped("race_abilities").entries if e["id"] == "dragon_tail")
RID = "natural:feat:dragon_tail:tail"


def tailed(tag):
    s, w, _p = kit.hero(tag)
    assert s.dispatch("catalog_add", kind="race_abilities", entry=TAIL).ok
    kit.settle()
    return s, w


def row(w, rid=RID):
    return w.blocks["combat"].attack_list.widgets[("attack", rid)]


@S.case("row", "the tail stands under the unarmed attack with \"from: Dragon tail\"; its button is an attack; no \"Edit\" outside the editor "
        "mode", (True, True, 1, False))
def _():
    s, w = tailed("row")
    assert s.dispatch("start_combat").ok        # package 79b: out of combat the button only copies the roll
    kit.settle()
    r = row(w)
    seen = r["from"].text() == ru("attack.from", name=TAIL["name"]), "1d8" in r["damage"].text()
    r["button"].click()
    kit.settle()
    return seen + (s.view("combat")["iterative_count"], "edit" in row(w))


@S.case("edit", "the editor mode: \"Edit\" of the row opens the attacks of its source: 2d6 piercing, + 1d4 fire, Dex; the row shows them",
        (["natural_attacks"], True, True, "dex", True))
def _():
    s, w = tailed("edit")
    w.actions["editor"].trigger()
    kit.settle()
    row(w)["edit"].click()
    d = w.form_dialog
    t = d.widgets["natural_attacks"]
    for key, value in (("dice", "2d6"), ("damage_type", "piercing"), ("extra", "1d4"), ("extra_type", "fire"), ("stat", "dex")):
        t.set_cell(0, key, value)
    d.resize(900, 320)
    d.show()
    kit.settle()
    d.grab().save(os.path.join(kit.SHOTS, "natural_form_dark.png"))
    words = ru("damage_type.fire") in [c.currentText() for c in t.table.findChildren(QComboBox)]
    d.save()
    kit.settle()
    text = row(w)["damage"].text()
    w.grab().save(os.path.join(kit.SHOTS, "natural_attacks_dark.png"))
    part = " + 1d4 " + type_name(w.tr, "fire")
    return [f.key for f in d.fields], "2d6" in text, part in text, s.character.feats[-1].natural_attacks[0].stat, words


@S.case("own", "an own ability of the player, its form (also in play): a row in \"Natural attacks\" = a new attack in the list; the same in "
        "the form of an own status, there while it is on", (True, "Bite", True))
def _():
    from wp.core.effects import Status
    s, w, _p = kit.hero("own")
    assert s.dispatch("add_own_ability", title="Wolf blood").ok
    fid = s.character.feats[-1].fid
    d = open_form(w, "feats_own", fid)
    t = d.widgets["natural_attacks"]
    t.add_row()
    t.set_cell(0, "name", "Bite")
    t.set_cell(0, "dice", "1d6")
    d.save()
    kit.settle()
    rows = [r for r in w.blocks["combat"].attack_list.rows if r.get("from")]
    s.dispatch("add_status", status=Status("Bear", sid="bear"), active=True)
    d = open_form(w, "statuses_own", s.character.statuses[-1].sid)
    d.widgets["natural_attacks"].add_row()
    d.widgets["natural_attacks"].set_cell(0, "dice", "1d8")
    d.save()
    kit.settle()
    names = [r["name"] for r in w.blocks["combat"].attack_list.rows if r.get("from")]
    return len(rows) == 1, rows[0]["name"], names == ["Bite", "Bear"]


if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(kit.TMP, ignore_errors=True)
    sys.exit(code)

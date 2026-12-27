"""Package 77, part 0: a natural attack is set up like a weapon attack through the window: the stat and the factor of the damage in
the form of its source; the same fields of a weapon attack in the records dialog (RULES/combat.md "Natural attacks", "Attack kinds")."""
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402
from _p75_kit import ru  # noqa: E402

from wp.model.character import Item  # noqa: E402
from wp.ui import records_dialog as rd  # noqa: E402
from wp.ui.form_dialog import open_form  # noqa: E402

S = Suite("test_p77a")


def mod(s, stat):
    from wp.model import derived_view as dv
    return dv.ability_mod(s.character, stat)


@S.case("natural", "own ability: claws, Dex to hit, Int to damage x1.5, 2 actions and 1 reaction: the row shows the numbers and the price in "
        "the hover; no English word in the table", (True, True, True, True, []))
def _():
    s, w, _p = kit.hero("natural")
    assert s.dispatch("add_own_ability", title="Wolf blood").ok
    d = open_form(w, "feats_own", s.character.feats[-1].fid)
    t = d.widgets["natural_attacks"]
    t.add_row()
    for key, v in (("name", "Claws"), ("dice", "1d6"), ("stat", "dex"), ("damage_stat", "int"), ("damage_mult", "1,5"),
                   ("cost_reactions", "1"), ("cost_actions", "2")):
        t.set_cell(0, key, v)
    d.resize(1300, 420)
    d.show()
    kit.settle()
    d.grab().save(os.path.join(kit.SHOTS, "natural_form_77_dark.png"))
    words = [t.table.horizontalHeaderItem(c).text() for c in range(t.table.columnCount())]
    words += [t.table.cellWidget(0, c).itemText(i) for c in range(t.table.columnCount()) if t.table.cellWidget(0, c)
              for i in range(t.table.cellWidget(0, c).count())]
    latin = [x for x in words if x.isascii() and x.strip(" -") and not re.fullmatch(r"x?\d+(-\d+)?", x)]
    ok = d.save()
    kit.settle()
    lst = w.blocks["combat"].attack_list
    r = next(x for x in lst.rows if x.get("from"))
    tip = lst.widgets[("attack", r["id"])]["button"].toolTip()
    i = mod(s, "int")
    want = i * 3 // 2 if i > 0 else i
    return (ok, sum(v for k, v, _s in r["hit_lines"] if k == "stat:dex") == mod(s, "dex"),
            sum(v for k, v, _s in r["damage_lines"] if k.startswith("int:")) == want and want != mod(s, "str"),
            [ru("attack.cost_actions", n=2), ru("attack.cost_reactions", n=1)] == lst.widgets[("attack", r["id"])]["cost"].text().split(", "), latin)


@S.case("weapon", "\"Pools, attacks, maneuvers\", an attack of a sword: the stat to damage Dex, x0.5: saved into the record", (True, "dex", 0.5))
def _():
    s, w, _p = kit.hero("weapon")
    s.dispatch("add_entry", collection="items", record=Item("sword77", "Sword 77", kind="weapon", hands=1, groups=("long_swords",)))
    assert s.dispatch("add_attack", iid="sword77", rid="r77").ok
    w.actions["editor"].trigger()
    kit.settle()
    dlg = rd.open_records(w)
    dlg.kind.setCurrentIndex(dlg.kind.findData("attacks"))
    dlg.select("r77")
    form = dlg.act("edit")
    form.set_text("damage_stat", "dex")
    form.set_text("damage_mult", "0,5")
    form.show()
    kit.settle()
    form.grab().save(os.path.join(kit.SHOTS, "attack_form_77_dark.png"))
    dlg.show()
    kit.settle()
    dlg.grab().save(os.path.join(kit.SHOTS, "records_77_dark.png"))
    ok = form.save()
    r = next(x for x in s.character.attacks if x.rid == "r77")
    return ok, r.damage_stat, r.damage_mult


if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(kit.TMP, ignore_errors=True)
    sys.exit(code)

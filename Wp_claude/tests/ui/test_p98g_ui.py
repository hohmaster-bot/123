"""Queue task 65 through the window: a feat that asks for a weapon group, the further strikes of the other hand in the list of the
attacks, the hover of the crit. ASCII only. Run: python Wp_claude/tests/ui/test_p98g_ui.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _ns_kit as nsk  # noqa: E402

from wp.app import choice_words  # noqa: E402
from wp.app import number_cards as nmc  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.model.character import AttackRecord, Item  # noqa: E402
from wp.ui.ns_feats import open_tree  # noqa: E402

S = Suite("test_p98g_ui")
KEPT = []
FEATS = {e["id"]: e for e in cs.load_shipped("feats").entries}


def start(*feats):
    if not KEPT:
        s, w = nsk.window("empty")
        KEPT.extend((s, w, s.character))
    s, w, ch = KEPT
    card = dict(name="Blade", kind="weapon", groups=("basic_simple",), in_hands=True, damage_small="1d6", damage_medium="1d8", crit_range=19)
    ch = replace(ch, training=100000, bab_override=6, items=ch.items + (Item(iid="w", hand="right", **card), Item(iid="d", hand="left", finesse=True, **card)),
                 attacks=(AttackRecord("r", "w", "basic_simple", twf=True, twf_off="o"), AttackRecord("o", "d", "basic_simple")))
    for i in feats:
        ch = dispatch(ch, "catalog_buy", kind="feats", entry=FEATS[i]).state
    s.character = ch
    w.character_changed()
    return s, w


def block(w):
    from wp.ui.ns_attacks import AttacksBlock
    return next(x for x in w.findChildren(AttacksBlock))


@S.case("choice", "Improved Critical bought in the tree: the choice opens, its lines are names and never ids; chosen: the range 17-20 and the name on the sheet",
        (True, True, 17, True))
def _():
    s, w = start()
    p = open_tree(w).page
    p.refresh(s)
    p.select("improved_critical")
    w.choices_dialog = None
    p.side.buttons["main"].click()
    dlg, f = w.choices_dialog, s.character.feats[-1]
    combo = dlg.combos[f.fid]
    words = {combo.itemData(i): combo.itemText(i) for i in range(1, combo.count())}
    combo.setCurrentIndex(combo.findData("basic_simple"))
    dlg.accept()
    from wp.app import attack_rows as ar
    row = next(r for r in ar.rows(s) if r["id"] == "r")
    return dlg is not None, bool(words) and all(v != k for k, v in words.items()), row["crit_range"], choice_words.said(s, s.character.feats[-1]) == words["basic_simple"]


@S.case("strikes", "all three feats of two weapons: four lines, the last ones with -5 and -10 of the first strike of the other hand; each has its own damage button",
        (4, [-5, -10], 4))
def _():
    s, w = start("two_weapon_fighting", "improved_two_weapon_fighting", "greater_two_weapon_fighting")
    b = block(w)
    rows = [r for r in b.rows if r["kind"] == "off" or r["id"] == "r"]
    keys = [(r["kind"], r["id"]) for r in rows]
    return len(rows), [r["to_hit"] - rows[1]["to_hit"] for r in rows[2:]], len({id(b.widgets[k]["damage"]) for k in keys if k in b.widgets})


@S.case("one damage", "the damage of the third strike alone: one throw, not the whole press", 1)
def _():
    from wp.app import strikes as st
    s, w = start("two_weapon_fighting", "improved_two_weapon_fighting")
    m = st.of_row(w.tr, s, "attack", "r")
    text, _sids = st.damage(w.tr, s, m, only=2)
    return len(m.hits) - 2 if text else 0


@S.case("card", "the hover of the crit: +4 and the feat that gives it", True)
def _():
    s, w = start("critical_focus")
    row = next(r for r in block(w).rows if r["id"] == "r")
    return FEATS["critical_focus"]["name"].lower() in repr(nmc.crit(w.tr, row)).lower()


@S.case("sources", "the AC of the front cell: the rows add up and name the feat of the shield; the CMD says whose shield it is", (True, True, True))
def _():
    from wp.model import sources as src
    s, w = start("shield_focus", "shield_specialization")
    ch = replace(s.character, items=s.character.items[:-1] + (Item(iid="s", name="S", kind="shield", shield=2, shield_type="heavy", in_hands=True, hand="left"),))
    ch = dispatch(ch, "set_ability_choice", fid="shield_specialization", value=FEATS["shield_specialization"]["choice_options"][2]).state
    ac, cmd = src.view(ch, "ac:2"), src.view(ch, "cmd")
    name = FEATS["shield_focus"]["name"]
    return (ac["total"] == sum(r["value"] for r in ac["rows"] if r["counted"]), any(r["name"] == name for r in ac["rows"]),
            any(r["name"] == "source.shield" and r["value"] == 3 and FEATS["shield_specialization"]["name"] in r["via"] for r in cmd["rows"]))


if __name__ == "__main__":
    sys.exit(S.run())

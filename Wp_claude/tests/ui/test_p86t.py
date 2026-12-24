"""Package 86 T (owner 2026-12-24; RULES/training.md "Attention course"): "Training" is one table of what is bought,
nothing is lost; the tab "Downtime" holds the ways of spending attention, comfort and time; the same actions stand in
"Injuries" and "Base". Numbers by hand: level 1, Str 16 (+3), Dex 14 (+2), Con / Int / Wis 10 (+0).
Run: python Wp_claude/tests/ui/test_p86t.py"""
import io
import json
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from _p74_kit import settle  # noqa: E402
from test_p79be import strong  # noqa: E402

from wp.app import actions  # noqa: E402

S = Suite("test_p86t")
ROOT = os.path.join(HERE, "..", "..", "..")


def data(name):
    with io.open(os.path.join(ROOT, "wp", "app", "data", name), encoding="utf-8") as f:
        return json.load(f)


def hero(tag, **fields):
    s, w = strong(tag)
    w.resize(1366, 768)
    w.show()
    s.new("T" + tag, replace(s.character, **dict({"attention": 5, "training": 3000, "comfort_current": 3, "trauma": 9},
                                                 **fields)))
    w.character_changed()
    settle()
    return s, w, w.blocks["tabs"]


def page(block, tab):
    p = block.tab_page(tab)
    p.show_data(p._tr, p.session)
    settle()
    return p


@S.case("nothing-lost", "everything that could be bought before is a row of the training table or of the downtime",
        ((), ()))
def _():
    s, _w, block = hero("t-lost")
    p = page(block, "training")
    rows = {r[0] for r in p.cat_rows}
    here = {x.split(":", 1)[1] for x in rows if x.startswith("purchase:")} | {a["id"] for a in actions.of("training")}
    there = {a["cmd"] for a in actions.ACTIONS}
    before = data("purchases.json")
    ids = [x["id"] for x in before["purchases"]] + [x["id"] for x in before["structured"]]
    lost = tuple(x for x in ids if x not in here and x not in there)
    catalog = tuple(tid for tid, _n, _m, _p, units, _l, ok, _w in s.view("trainings")
                    if (ok or units) and tid not in rows and not _purchase(s, tid))
    return lost, catalog


def _purchase(s, tid):
    from wp.app import ui_data
    return (ui_data.catalog_entry(s, "trainings", tid) or {}).get("purchase")


@S.case("row-buys", "the row 'ability +1' with Strength 16: the price of the row is the price of the command",
        (True, 17))
def _():
    s, _w, block = hero("t-buy")
    p = page(block, "training")
    p.purchases.choose("buy_ability", "str")
    said = next(r[3] for r in p.cat_rows if r[0] == "purchase:buy_ability")
    before = s.character.training
    p.purchases.buy()
    return str(before - s.character.training) in said, s.character.abilities["str"].base


def press(block, aid, **values):
    p = page(block, "downtime")
    p.values.setdefault(aid, {}).update(values)
    p.show_data(p._tr, p.session)
    p.rows_table.buttons[aid].click()
    settle()
    return p


@S.case("ways", "attention: Dex 2 attention = comfort 1 each -> +20 training; Str removes OT 3; Con 0 -> 2 time points; "
        "Int 0 -> 4 tenths; Wis 0 -> 1 quest, a line of the log", (3020, 6, 2, 4, 0, "attention_quests"))
def _():
    s, _w, block = hero("t-ways", attention=6)
    press(block, "attention_dex", n=2)
    training = s.character.training
    press(block, "attention_str_ot")
    ot = s.character.trauma
    press(block, "attention_con")
    ov = s.character.ov
    press(block, "attention_int")
    tenths = s.character.base_points_tenths
    press(block, "attention_wis")
    return training, ot, ov, tenths, s.character.attention, s.character.log[-1].command


@S.case("craft", "twice as much for craft only: its own counter, burnt at the end of the cycle; undone", (0, 8, 0, 8))
def _():
    s, _w, block = hero("t-craft")
    press(block, "attention_con", n=2, craft=True)
    out = [s.character.ov, s.character.ov_craft]
    press(block, "end_cycle")
    out.append(s.character.ov_craft)
    s.undo()
    return tuple(out) + (s.character.ov_craft,)


@S.case("where", "the same actions where they belong: injuries, base, training", (
    ["attention_str_ot", "attention_str_heal", "remove_ot_comfort"], ["attention_int"],
    ["exchange_comfort", "attention_dex"]))
def _():
    _s, _w, block = hero("t-where")
    hurt, base, train = page(block, "injuries"), page(block, "base"), page(block, "training")
    return (list(hurt.downtime.table.keys), list(base.downtime.table.keys),
            [r[0] for r in train.cat_rows if r[0] in {a["id"] for a in actions.ACTIONS}])


if __name__ == "__main__":
    sys.exit(S.run())

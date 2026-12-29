"""Queue task 70, point c: the live card of the forms of own things, its checks, "Save and another similar one", "Make a similar one" of
the catalog. Numbers by hand from RULES (gear.md: +N works only while activated; combat.md: the confirmation = the attack + 0 / 4 / 8
by the multiplier). Run: python Wp_claude/tests/ui/test_p99_card.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
import _ns_kit as nsk  # noqa: E402
from _runner import Suite  # noqa: E402

from wp.app import own_card as oc  # noqa: E402
from wp.ui import create_dialog as cd  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402

S = Suite("test_p99_card")
KEPT = []


def window():
    if not KEPT:
        KEPT.extend(nsk.window("rn_ranger"))
    return KEPT


def card(kind, entry, base=None):
    s, w = window()
    return oc.card(s, w.tr, kind, dict({"name": "X"}, **entry), base)


def keys(kind, entry):
    s, w = window()
    e = dict({"name": "X"}, **entry)
    made = oc._with(s, kind, e) if kind in oc.ef.COLLECTION else None
    return [(ok, k.rpartition(".")[2]) for ok, k, _p in oc.check(s, kind, e, made)]


def number(text):
    return int(text.replace("\u2212", "-"))


@S.case("weapon", "a longsword with +2 and a price: the attack and the confirmation 2 higher than of the pattern, the damage 2 more; the hero is untouched",
        (2, 2, 2, True))
def _():
    s, w = window()
    before = s.character
    d = cd.open_view(w, "weapon", pattern="rn_longsword")
    d.set_text("enchant", "2")
    d.set_text("activation_day", "1")
    d.live.show()
    was = {name: (a, b) for name, a, b in d.live.got.changes}
    hit, sure, damage = (was[w.tr("own.card.name_" + k)] for k in ("hit", "sure", "damage"))
    tail = lambda x: number(x.partition("1d20")[2])        # noqa: E731
    more = lambda x: number(x.partition("1d8")[2].split(" ")[0] or "0")        # noqa: E731
    d.reject()
    return number(hit[1]) - number(hit[0]), tail(sure[1]) - tail(sure[0]), more(damage[1]) - more(damage[0]), s.character is before


@S.case("confirm", "x3 confirms with 4 more than the attack, x4 with 8 more", (0, 4, 8))
def _():
    out = []
    for mult in (2, 3, 4):
        c = card("weapons", {"groups": ["basic_simple"], "damage_medium": "1d8", "hands": 1, "crit_mult": mult})
        hit = number(c.lines[0].split(" ")[1].rstrip(","))
        out.append(number(c.lines[0].rpartition("1d20")[2]) - hit)
    return tuple(out)


@S.case("ring", "a ring +2 AC (deflection) and Str +4: 2 more AC, 4 more Str among the changes", (2, 4))
def _():
    s, w = window()
    c = card("items", {"slot": "belt", "effects_off": [{"target": "ac", "value": 2, "btype": "deflection"}, {"target": "stat:str", "value": 4}]})
    got = {n: number(b) - number(a) for n, a, b in c.changes if a.lstrip("+-").isdigit()}
    return got[w.tr("own.num.ac")], got[w.tr("stat.str")]


@S.case("checks", "each check of the first set: said when it is so, silent when not", (
        [(False, "no_price")], [(True, "price"), (None, "asleep")], [(False, "no_slot")], [], [(False, "formula")],
        [(False, "idle_button")], [(False, "empty_pool")], [], [(False, "no_pool")]))
def _():
    blade = {"groups": ["basic_simple"], "damage_medium": "1d8", "hands": 1, "enchant": 1}
    ac = {"target": "ac", "value": 1}
    pool = {"id": "p", "name": "P", "max": 5}
    return (keys("weapons", blade), keys("weapons", dict(blade, activation_day=1)), keys("items", {"effects_off": [ac]}),
            keys("items", {"slot": "belt", "effects_off": [ac]}), keys("statuses", {"effects": [dict(ac, value="1 +")]}),
            keys("feats", {"actives": [{"id": "a", "name": "A"}]}), keys("feats", {"pools": [pool]}),
            keys("feats", {"pools": [dict(pool, restore="long_rest")]}), keys("feats", {"use_cost": {"resource": "pool", "pool": "none", "amount": 1}}))


@S.case("doubled", "two morale bonuses to the attack: the larger counts, the other source is named; an untyped one says nothing",
        ([(False, "same_less")], [(True, "same_more")], []))
def _():
    s, w = window()
    was = s.character
    s.dispatch("apply_status", entry={"id": "m", "name": "Hymn", "effects": [{"target": "attack", "value": 2, "btype": "morale"}]}, source="catalog:m", ticks=None, end="")
    if not any(x.name == "Hymn" and x.active for x in s.character.statuses):
        raise AssertionError([x.name for x in s.character.statuses])
    try:
        return tuple(keys("statuses", {"effects": [dict({"target": "attack", "value": v}, **more)]})
                     for v, more in ((1, {"btype": "morale"}), (3, {"btype": "morale"}), (1, {})))
    finally:
        s.character = was


@S.case("spell", "Bless: the status with its rounds stands in the card, the attacks of the hands go up by 1", (True, True))
def _():
    s, w = window()
    d = cd.open_view(w, "spell", pattern="bless")
    d.live.show()
    got = d.live.got
    d.reject()
    return any("20" in x or w.tr("own.card.rounds", n="").strip() in x for x in got.lines), all(number(b) - number(a) == 1 for _n, a, b in got.changes) and bool(got.changes)


@S.case("wrong", "a field that cannot be read is said in the card, nothing falls", True)
def _():
    s, w = window()
    d = cd.open_view(w, "weapon")
    d.set_text("enchant", "\u043c\u043d\u043e\u0433\u043e")
    d.live.show()
    said = " ".join(d.live.side.notes)
    d.reject()
    return "\u043c\u043d\u043e\u0433\u043e" in said


@S.case("again", "Save and another similar one: the first is saved, the next form has its fields and the cursor's field is the name; three in a row",
        (3, "1d10", True))
def _():
    s, w = window()
    n = len(s.catalog("weapons").user.entries)
    d = cd.open_view(w, "weapon")
    d.set_text("damage_medium", "1d10")
    for i in range(3):
        d.set_text("name", "Row %d" % i)
        d = d.save_again()
    out = len(s.catalog("weapons").user.entries) - n, d.widgets["damage_medium"].text(), d.oid == ""
    d.reject()
    return out


@S.case("catalog", "Make a similar one stands among the rare buttons of any entry of the catalog, in the play too", (False, "rn_longsword"))
def _():
    s, w = window()
    p = open_page(w, "catalogs").page
    p.open_kind("weapons")
    nsk.settle(2)
    p.table.selectRow(next(i for i, r in enumerate(p.rows) if r is not None and r.id == "rn_longsword"))
    p.card.more()
    w.card.buttons["same"].click()
    return s.editor_mode, w.form_dialog.start.get("wkind")


if __name__ == "__main__":
    sys.exit(S.run())

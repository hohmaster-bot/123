"""Package 86 W (owner 2026-12-24 and the class text of the Wizard): the card "Professionalism" on the class tab and
the wizard's tower inside it. By hand: professionalism 1 -> a card without the tower, one spell to choose; 2 -> 4 slots
of the tower and 2 spells; 3 -> 6 slots and 3 spells; a bonus of 2 slots needs 25 mana (10 + 15), then +1 to saves
while in the tower.
Run: python Wp_claude/tests/ui/test_p86w.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from _p74_kit import settle  # noqa: E402
from test_p79be import strong  # noqa: E402

from wp.app import ui_data  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import gear_view as gv  # noqa: E402
from wp.ui import prof_card as pc  # noqa: E402

S = Suite("test_p86w")


def wizard(tag, level=3, cls="volshebnik"):
    s, w = strong(tag)
    w.resize(1366, 900)
    w.show()
    r = s.dispatch("set_class", class_id=cls, catalog={cls: ui_data.catalog_entry(s, "classes", cls)})
    assert r.ok, r.reason
    s.new("T" + tag, replace(s.character, level=level, training=5000))
    w.character_changed()
    settle()
    return s, w


def card(w):
    p = w.blocks["tabs"].tab_page("class")
    p.show_data(p._tr, p.session)
    settle()
    return p.card


def buy(s, w, n):
    for _ in range(n):
        r = s.dispatch("buy_professionalism")
        assert r.ok, r.reason
    w.character_changed()
    return card(w)


def seen(c, s):
    has = "add" in c.buttons
    return (bool(c.lines), has, gv.tower_max(s.character),
            next((x for x in c.lines if " 0 " in x and x.endswith(str(s.character.professionalism))), "") != "")


@S.case("card-grows", "0 -> no card; 1 -> one spell, no tower; 2 -> 4 slots and 2 spells; 3 -> 6 slots and 3 spells",
        ((False, False, 0, False), (True, False, 0, True), (True, True, 4, True), (True, True, 6, True)))
def _():
    s, w = wizard("grow")
    out = [seen(card(w), s)]
    for _i in range(3):
        out.append(seen(buy(s, w, 1), s))
    return tuple(out)


@S.case("koldun", "the Koldun has its own parts: skills words, a spell, the DC bonus; from 2 the circle above; no tower",
        ((1, False), (2, False)))
def _():
    s, w = wizard("koldun", cls="koldun")
    out = []
    for _i in range(2):
        c = buy(s, w, 1)
        numbers = sum(1 for p in pc.parts_of(s.character) if p["kind"] == "number" and p["level"]
                      <= s.character.professionalism)
        out.append((numbers, "add" in c.buttons))
    return tuple(out)


def silver(tag):
    s, w = wizard(tag)
    c = buy(s, w, 2)
    s.dispatch("set_value", resource="mana", value=40)
    entry = next(e for e in pc.bonus_entries(s) if e["id"] == "volsh_tower_silver")
    r = c.add(entry)
    assert r.ok, r.reason
    return s, w


def acting(s):
    return [it.iid for it in dv.base_buffs(s.character)]


@S.case("mana", "25 mana in portions 10 + 15; only then it acts; away from the tower nothing counts; undo brings back",
        ((2, 4), [], (30, 15), (15, 0), ["volsh_tower_silver"], [], ["volsh_tower_silver"], []))
def _():
    s, w = silver("mana")
    out = [(gv.tower_used(s.character), gv.tower_max(s.character)), acting(s)]
    for n in (10, 15):
        s.dispatch("tower_pour", iid="volsh_tower_silver", mana=n)
        it = s.character.item("volsh_tower_silver")
        out.append((dv.mana_pool(s.character).current, it.mana_missing))
    out.append(acting(s))
    w.character_changed()
    card(w).buttons["inside"].setChecked(False)
    settle()
    out.append(acting(s))
    s.undo()
    out.append(acting(s))
    s.undo()
    out.append(acting(s))
    return tuple(out)


@S.case("slots", "into the tower slots only: 4 slots hold two bonuses of 2, the third is refused; removing is free",
        (True, True, False, "tower_no_slots", True, 2))
def _():
    s, w = silver("slots")
    entries = {e["id"]: e for e in pc.bonus_entries(s)}
    s.editor_mode = False
    c = card(w)
    a = c.add(entries["volsh_tower_maze"]).ok
    r = c.add(entries["volsh_tower_lab"])
    gone = s.dispatch("tower_remove", iid="volsh_tower_maze").ok
    return True, a, r.ok, r.reason, gone, gv.tower_used(s.character)


@S.case("old-file", "a tower item taken before the switch (no status, mana not missing) acts: the player is in",
        (["volsh_tower_silver"], 0, False))
def _():
    s, w = wizard("old")
    buy(s, w, 2)
    from wp.catalog import convert
    entry = next(e for e in pc.bonus_entries(s) if e["id"] == "volsh_tower_silver")
    s.dispatch("add_entry", collection="items", record=convert.item_from_entry(entry, entry["id"]))
    return (acting(s), s.character.item("volsh_tower_silver").mana_missing,
            any(x.source_ref == "tower:" for x in s.character.statuses))


@S.case("not-things", "the list of items has no tower bonuses; the base tab does not show them", (0, False))
def _():
    s, w = silver("list")
    rows = ui_data.catalog_index(s, kind="items")["rows"]
    p = w.blocks["tabs"].tab_page("base")
    p.show_data(p._tr, p.session)
    return (sum(1 for r in rows if "tower" in (r.entry.get("tags") or ())),
            any(r[0] == "volsh_tower_silver" for r in p.rows))


@S.case("library", "the library: +1 to four chosen knowledge skills; three are refused", (False, True, 4))
def _():
    s, w = wizard("lib")
    c = buy(s, w, 2)
    entry = next(e for e in pc.bonus_entries(s) if e["id"] == "volsh_tower_library")
    c.add(entry)
    three = s.dispatch("tower_knowledge", iid=entry["id"], skills=("know_magic", "know_war", "know_it")).ok
    w.character_changed()
    dlg = card(w).knowledge(entry["id"])
    dlg.accept()
    settle()
    return three, len(dlg.boxes) == 4, len(s.character.item(entry["id"]).effects_off)


@S.case("spell-choice", "'Choose...' opens the spell purchase with the free source and the maximal circle",
        ("professionalism", True))
def _():
    s, w = wizard("spell")
    c = buy(s, w, 1)
    dlg = c.choose_spell()
    return dlg.values()["source"] if hasattr(dlg, "values") else dlg.widgets["source"].currentData(), dlg is not None


if __name__ == "__main__":
    sys.exit(S.run())

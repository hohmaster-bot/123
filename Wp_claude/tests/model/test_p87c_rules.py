"""Package 87C part C (RULES/modules.md "What the catalog shows", "Switching"): what a rule set shows by default, a thing that
stands instead of a common one, a technique with the mark of a rule set, what a style keeps while it sleeps, the counters of a
combat. By hand from the document of the owner. Run: python Wp_claude/tests/model/test_p87c_rules.py"""
import os
import sys
from dataclasses import fields, replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from test_p85b import NINIA, STANCE, hero, run, take  # noqa: E402

from _runner import Suite  # noqa: E402

from wp.app import module_view as mv  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.model import group_sources as gs  # noqa: E402
from wp.model import style_lines as sl  # noqa: E402

S = Suite("test_p87c_rules")
POOL = "group:" + NINIA + ":rhythm"


def rules(s, mid):
    s.set_editor_mode(True)
    take(s, "mechanics", mid)
    s.set_editor_mode(False)


def shown(mid, kind, value=mv.HERE):
    return {e["id"] for e, _l in mv.store.merged(mv.store.Layers(mv.store.load_shipped(kind), mv.store.Catalog(kind)))
            if mv.shows(e, mid, value, kind)}


@S.case("own-armor", "Godbound shows no common armor by default; 'all' does; Classic and Ranniag show the common one as before",
        (False, True, True, True, False))
def _():
    return ("full_plate" in shown("godbound", "armor_shields"), "full_plate" in shown("godbound", "armor_shields", mv.ALL),
            "full_plate" in shown("classic", "armor_shields"), "full_plate" in shown("ranniag", "armor_shields"),
            "gacha_moss" in shown("godbound", "armor_shields"))


@S.case("own-rest", "every other kind shows the common things under Godbound", True)
def _():
    return all(shown("classic", k) <= shown("godbound", k) for k in ("weapons", "items", "spells", "feats", "weapon_groups"))


@S.case("own-player", "an armor the player made himself is seen under Godbound too", True)
def _():
    return mv.shows({"id": "my_own_armor", "name": "x"}, "godbound", mv.HERE, "armor_shields")


@S.case("instead", "a thing that stands instead of a common one: under its rule set the common one is not seen, elsewhere it is",
        (False, True, True))
def _():
    real = mv.store.load_shipped
    base = real("weapons")
    one = "longsword" if any(e["id"] == "longsword" for e in base.entries) else base.entries[-1]["id"]      # nothing of Ranniag stands instead of it
    new = mv.store.freeze({"id": "gb_try", "name": "try", "module": "godbound", "instead_of": one})
    try:
        mv.hidden.cache_clear()
        mv.store.load_shipped = lambda kind: replace(base, entries=base.entries + (new,)) if kind == "weapons" else real(kind)
        return tuple(mv.shows({"id": one}, mid, value, "weapons")
                     for mid, value in (("godbound", mv.HERE), ("godbound", mv.ALL), ("ranniag", mv.HERE)))
    finally:
        mv.store.load_shipped = real
        mv.hidden.cache_clear()


def marked():
    """A common group with a technique and a line that only Godbound knows."""
    s = hero("contact", 4, (), "ranniag")
    m, _st, _p = gs.from_entry({"granted_maneuvers": [{"id": "all", "name": "All"}, {"id": "gb", "name": "Gb", "module": "godbound"}]})
    lines = gs.lines_from({"lines": [{"id": "gb", "name": "Gb", "module": "godbound"}]})
    ch = s.character
    s.character = replace(ch, weapons=tuple(replace(e, maneuvers=m, lines=lines) if e.gid == "contact" else e for e in ch.weapons))
    run(s, "adjust_value", resource="balance", delta=-1)
    return s


def seen(s):
    e = next(x for x in s.character.weapons if x.gid == "contact")
    return tuple(m.mid for m in s.character.maneuvers if m.required_group == "contact"), sl.why_off(s.character, e, e.lines[0]) == "rules"


@S.case("mark", "a technique and a line with the mark of Godbound: nothing of them under Ranniag, there under Godbound, gone again; "
        "the star of the technique is kept", ((("contact.all",), True), (("contact.all", "contact.gb"), False), (("contact.all",), True), True))
def _():
    s = marked()
    a = seen(s)
    rules(s, "godbound")
    b = seen(s)
    ch = s.character
    s.character = replace(ch, maneuvers=tuple(replace(m, favorite=True) if m.mid == "contact.gb" else m for m in ch.maneuvers))
    rules(s, "ranniag")
    c = seen(s)
    rules(s, "godbound")
    return a, b, c, next(m.favorite for m in s.character.maneuvers if m.mid == "contact.gb")


def rich(combat):
    """A hero of Ranniag with the violin: the counter 3, every second star, other techniques around, energy lost, notes."""
    s = hero(NINIA, 8)
    if combat:
        run(s, "start_combat")
        run(s, "set_active_stance", fid=STANCE[NINIA], pay="spirit")
    else:
        run(s, "set_active_stance", fid=None)
    ch = s.character
    rows = tuple(replace(m, favorite=i % 2 == 0, notes="n%d" % i) for i, m in enumerate(ch.maneuvers))
    s.character = replace(ch, maneuvers=tuple(reversed(rows)), energy_lost=1,
                          pools=tuple(replace(p, current=3) for p in ch.pools))
    return s


def same(a, b, *but):
    return [f.name for f in fields(a) if f.name not in ("log", "log_seq") + but and getattr(a, f.name) != getattr(b, f.name)]


@S.case("there-and-back", "Ranniag, Godbound, Ranniag: every field is equal except the journal; in between nothing of the style is "
        "on the sheet; the same with Classic on the way", ([], 0, 0, []))
def _():
    s = rich(False)
    was = s.character
    rules(s, "godbound")
    here = s.character
    rules(s, "ranniag")
    first = same(was, s.character)
    for mid in ("godbound", "classic", "godbound", "ranniag"):
        rules(s, mid)
    return (first, sum(m.required_group == NINIA for m in here.maneuvers), sum(p.source == POOL for p in here.pools),
            same(was, s.character))


@S.case("in-combat", "the same inside a combat: the counter 3 comes back; only the active stance is off", (["active_stance"], None, 3))
def _():
    s = rich(True)
    was = s.character
    rules(s, "godbound")
    rules(s, "ranniag")
    now = s.character
    return same(was, now), now.active_stance, next(p.current for p in now.pools if p.source == POOL)


@S.case("undo", "undo of each switch gives the hero before it", ([], [], True))
def _():
    s = rich(True)
    a = s.character
    rules(s, "godbound")
    b = s.character
    rules(s, "ranniag")
    s.undo()
    first = same(b, s.character)
    s.undo()
    return first, same(a, s.character), s.character.active_stance == a.active_stance


@S.case("saved", "saved, closed and opened between the two switches", [])
def _():
    s = rich(False)
    was = s.character
    rules(s, "godbound")
    s.save()
    name = s.character_name if hasattr(s, "character_name") else "Actor"
    s.open(name)
    rules(s, "ranniag")
    return same(was, s.character)


@S.case("trained-asleep", "a style left out for good takes its sleep along", (True, ()))
def _():
    s = rich(False)
    rules(s, "godbound")
    before = bool(s.character.asleep.maneuvers)
    s.character = replace(s.character, weapons=tuple(e for e in s.character.weapons if e.gid != NINIA))
    run(s, "adjust_value", resource="balance", delta=-1)
    return before, s.character.asleep.maneuvers


@S.case("counter-combat", "the counter: 3 in the combat, 0 after it, grey outside; one undo of the end of the combat gives 3 back; "
        "a sleeping counter ends with the combat too", ((3, False), (0, True), 3, 0))
def _():
    s = rich(True)

    def look():
        p = next(p for p in s.character.pools if p.source == POOL)
        return p.current, s.view("resources")["pool_info"][p.pid]["idle"]
    a = look()
    run(s, "end_combat")
    b = look()
    s.undo()
    c = look()[0]
    rules(s, "godbound")
    run(s, "end_combat")
    rules(s, "ranniag")
    return a, b, c, look()[0]


@S.case("counter-count", "counted: 2 shipped styles have a counter of a combat (Rhythm, Spark)", 2)
def _():
    return sum(1 for e in mv.store.load_shipped("weapon_groups").entries for p in e.get("pools") or () if p.get("combat_start", "") != "")


@S.case("choosers", "every chooser asks for the things of its kind: the creation of a Godbound hero offers no common armor", (True, True))
def _():
    s = hero("contact", 0, (), "godbound")
    rows = {e["id"] for e in mv.listed(s, [e for e, _l in mv.store.merged(s.catalog("armor_shields"))], "armor_shields")}
    index = {r.id for r in ui_data.catalog_index(s, kind="armor_shields", fields={"module": mv.HERE})["rows"]}
    return "full_plate" not in rows, "full_plate" not in index


if __name__ == "__main__":
    sys.exit(S.run())

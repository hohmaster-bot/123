"""Package 87D part K (RULES/weapons.md "The groups of Godbound"): every weapon of the twelve documents of the owner against the
catalog, field by field, and every technique, line and stance of his list: closed one level below, open at its level, closed
with another weapon of the group. The documents: RULES/classes_src/weapons_godbound.txt; the list: tests/data/p87d_list.txt.
Run: python Wp_claude/tests/model/test_p87d_weapons.py"""
import io
import os
import re
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [os.path.join(HERE, "..", "core"), ROOT]
from _runner import Suite  # noqa: E402

from wp.app.session import Session  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.catalog import weapons_catalog as wc  # noqa: E402
from wp.model import maneuver_view as mv  # noqa: E402
from wp.model import mastery as mst  # noqa: E402
from wp.model import rule_set  # noqa: E402,F401
from wp.model import stance_view as stv  # noqa: E402
from wp.model import style_lines as sln  # noqa: E402
from wp.rules_data import rules as rd  # noqa: E402

S = Suite("test_p87d_weapons")
TMP = tempfile.mkdtemp(prefix="wp_p87d_")
WEAPONS = {e["id"]: e for e in cs.load_shipped("weapons").entries}
GROUPS = {e["id"]: e for e in cs.load_shipped("weapon_groups").entries}
LEVELS = wc.qualification_levels(cs.Layers(cs.load_shipped("weapons"), cs.Catalog("weapons")))
OWN = [g for g in GROUPS if g.startswith("gb_")]


def read(*path):
    with io.open(os.path.join(ROOT, "Wp_claude", *path), encoding="utf-8") as f:
        return f.read().split("\n")


DOC, LIST = read("RULES", "classes_src", "weapons_godbound.txt"), read("tests", "data", "p87d_list.txt")
number = lambda s: int(re.sub(r"\D", "", s) or 0)
E = lambda s: s.replace("\u0451", "\u0435").lower()


# ------------------------------------------------------------------ 1. the tables
def tables():
    """[(section, cells), ...] of the weapon tables of the documents."""
    section, out = "", []
    for line in DOC:
        if line.startswith("## "):
            section = line[3:].split(". ", 1)[1]
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and "---" not in line and ":-:" not in line and len(cells) > 8 and cells[8] in LEVELS:
            out.append((section, cells))
    return out


CRIT = {"+4": (20, 3), "x3": (20, 3), "+8": (20, 4)}


def expected(c):
    if c[9] in ("1H", "2H"):                             # the column "F." is missing in this row
        c = c[:9] + [""] + c[9:]
    price = number(c[1]) * (1 if "\u0437\u043c" in c[1] else 0.1)
    return {"price": round(price, 2), "small": c[2], "medium": c[3], "crit": CRIT.get(c[4].lower()) or (number(c[4][:2]) or 20, 2),
            "range": number(c[5]), "weight": 1 if c[6] == "L" else number(c[6]) * 10, "type": re.sub(r"[^A-Z]", "", c[7]),
            "level": LEVELS[c[8]], "finesse": "+" in c[9], "hands": number(c[10][:1]), "hardness": number(c[11]), "hp": number(c[12])}


def carried(e, gid):
    arms = {a["kind"]: a["level"] for a in GROUPS.get(gid, {}).get("arms", ())}
    n = e.get("quantity", 1)
    two = lambda k: "/".join(x for x in (e.get(k, ""), e.get(k + "2", "") if gid else "") if x)
    small = e.get("damage_small", "") if e["id"] == "quarterstaff" else two("damage_small")      # the table writes one end of it
    return {"price": round(e["price_sp"], 2), "small": small, "medium": two("damage_medium"),
            "crit": (e.get("crit_range", 20), e.get("crit_mult", 2)), "range": e.get("range_ft", 0),
            "weight": round(e["weight_l"] * n, 2), "type": re.sub(r"[^A-Z]", "", e.get("dmg_type", "")),
            "level": arms.get(e["id"], LEVELS.get(e.get("qualification", ""), 0)), "finesse": bool(e.get("finesse")),
            "hands": e.get("hands", 0), "hardness": e.get("durability", 0), "hp": e.get("hp", 0)}


def of_name(section, name):
    gid = next((g for g in OWN if E(GROUPS[g]["name"]) == E(section)), "")
    kinds = {a["kind"] for a in GROUPS.get(gid, {}).get("arms", ())}
    name = E(name.split(",")[0] if name[-1].isdigit() else name)
    return gid, next((e for i, e in WEAPONS.items() if E(e["name"]) == name and (gid in e.get("groups", ()) or i in kinds)), None)


def compare():
    wrong, seen = [], 0
    for section, cells in tables():
        gid, e = of_name(section, cells[0])
        if not gid:                                      # "Contact" and "Basic": older than this package
            continue
        seen += 1
        if e is None:
            wrong.append((section, cells[0], "is not in the catalog"))
            continue
        want, got = expected(cells), carried(e, gid)
        if e["id"] == "gb_net":                          # no damage at all: the document has "-"
            want.update(small="", medium="", crit=(20, 2), type="")
        for k in want:
            if want[k] != got[k] and (e["id"], k) not in KNOWN:
                wrong.append((cells[0], k, want[k], got[k]))
    return seen, wrong


# the staff is one thing with the one of the basic group; the document of the clubs gives it another HP (Q642);
# the dagger of the light blades has no range there, the one of the basic group is thrown 10 ft: one thing
KNOWN = {("quarterstaff", "hp"), ("dagger", "range")}


@S.case("tables", "every weapon of the ten new groups as the tables of the owner have it", (0, True))
def _():
    seen, wrong = compare()
    for w in wrong:
        print("   ", *w)
    print("    rows compared", seen)
    return len(wrong), seen >= 35


# ------------------------------------------------------------------ 2. the techniques
def rows():
    """[(group name, technique, level), ...] of the list."""
    group, out = "", []
    for line in LIST:
        if line.startswith("### "):
            group = line[4:].strip()
        c = [x.strip() for x in line.strip("|").split("|")]
        if line.startswith("|") and len(c) == 5 and c[0] and "---" not in line and c[2] != "\u0421\u0442\u0443\u043f\u0435\u043d\u044c":
            out.append((group, c[0], LEVELS.get(c[2], 0)))
    return out


def things(gid):
    """{id: (name, kinds, level, what)} of all that a group brings under Godbound."""
    e, out = GROUPS[gid], {}
    for m in e.get("granted_maneuvers", ()):
        sp = m.get("special") or {}
        out[m["id"]] = (m["name"], tuple(sp.get("only_kinds") or sp.get("pair_kinds") or ()), m["level"], "maneuver")
    for x in e.get("lines", ()):
        out[x["id"]] = (x["name"], tuple(x.get("kinds") or ()), x["level"], "line")
    for x in e.get("stances", ()):
        out[x["id"]] = (x["name"], tuple(x.get("kinds") or ()), x["level"], "stance")
    return out


def words(kinds):
    return " ".join(E(WEAPONS[k]["name"]) if k in WEAPONS else "\u043a\u0443\u043b\u0430\u043a" for k in kinds)


def found(group, name, level):
    gid = "contact" if E(group) == "\u043a\u043e\u043d\u0442\u0430\u043a\u0442\u043d\u043e\u0435" else next(g for g in OWN if E(GROUPS[g]["name"]) == E(group))
    short = E(name.split("(")[0].strip())
    hint = E(name.split("(")[1].strip(")")) if "(" in name else ""
    got = [(i, x) for i, x in things(gid).items() if x[2] == level and (E(x[0]).startswith(short[:12]) or short.startswith(E(x[0])[:12]))]
    if len(got) > 1 and hint:
        got = [(i, x) for i, x in got if E(x[1][0] if not x[1] else words(x[1])).startswith(hint[:5])] or got
    return gid, got


@S.case("list", "every line of the owner's list has its technique, line or stance at its level", ())
def _():
    missing = [(g, n, lv) for g, n, lv in rows() if not found(g, n, lv)[1]]
    for m in missing:
        print("    missing:", *m)
    return tuple(missing)


@S.case("count", "a line of the list for everything the ten groups bring, besides what the program says of its own", ())
def _():
    """What has no line in the list is said here by name: rules of the weapon written as lines."""
    said = {i for g, n, lv in rows() for i, _x in found(g, n, lv)[1]}
    extra = [(g, i) for g in OWN + ["contact"] for i in things(g) if i not in said]
    return tuple(x for x in extra if x != ("gb_clubs", "one_end"))


def hero(gid, level, kinds=(), twice=False, rules="godbound"):
    """A character with the group at the level and the weapons in the hands."""
    s = Session(tempfile.mkdtemp(dir=TMP), os.path.join(TMP, "user"))
    s.new("Actor")
    ch = replace(s.character, mechanics=replace(s.character.mechanics, mid=rules), level=5,
                 attributes=s.character.attributes) if hasattr(s.character, "attributes") else replace(
        s.character, mechanics=replace(s.character.mechanics, mid=rules))
    node = mst.node_from_entry(GROUPS[gid])
    node = replace(node, weapon=replace(node.weapon, grades=level))
    cat = wc.load_default()
    items = tuple(replace(wc.make_item(cat, k, "w%d" % n), in_hands=True, carried=True) for n, k in enumerate(kinds) if k in WEAPONS)
    s.character = replace(ch, weapons=tuple(n for n in ch.weapons if n.gid != gid) + (node,), items=ch.items + items,
                          balance_current=60)
    r = s.dispatch("set_character_name", name="Actor")
    assert r.ok, r.message
    return s


def works(s, gid, tid, what):
    ch = s.character
    with rd.using(ch):
        if what == "maneuver":
            m = next((x for x in ch.maneuvers if x.mid == "%s.%s" % (gid, tid)), None)
            if m is None:
                return "gone"
            view = mv.view_one(ch, m)
            return "open" if any(not w.need for w in view.weapons) and view.available else (view.reasons or ("grey",))[0]
        e = mst.node(ch, gid)
        if what == "line":
            why = sln.why_off(ch, e, next(x for x in e.lines if x.lid == tid))
            return why or "open"
        need = stv.stance_need(ch, next(f for f in ch.feats if f.fid == "%s.%s" % (gid, tid)))
        return "open" if need == "" else "weapon" if need == "weapon" else "level"


def hold(gid, kinds, what, pair):
    """What to hold for a technique: its kind (twice for a pair), else the weapon of the group that needs the least."""
    if kinds:
        return () if kinds[0] == "unarmed" else tuple(kinds[:1]) * (2 if pair else 1)
    if gid == "contact":
        return ()
    own = [(LEVELS.get(e.get("qualification", ""), 0), i) for i, e in WEAPONS.items() if gid in e.get("groups", ()) and e["kind"] == "weapon"]
    own += [(a["level"], a["kind"]) for a in GROUPS[gid].get("arms", ())]
    return (min(own)[1],)


def need_of(gid, kind):
    arms = {a["kind"]: a["level"] for a in GROUPS[gid].get("arms", ())}
    return arms.get(kind, LEVELS.get(WEAPONS[kind].get("qualification", ""), 0)) if kind in WEAPONS else 0


def every():
    for gid in OWN + ["contact"]:
        for tid, (name, kinds, level, what) in things(gid).items():
            raw = next((m for m in GROUPS[gid].get("granted_maneuvers", ()) if m["id"] == tid), {})
            yield gid, tid, name, kinds, level, what, bool((raw.get("special") or {}).get("pair_kinds"))


@S.case("levels", "one level below closed, at its level open", ())
def _():
    wrong, n = [], 0
    for gid, tid, name, kinds, level, what, pair in every():
        held = hold(gid, kinds, what, pair)
        general = not level and (what == "maneuver" or not kinds)      # no level of its own: the one the weapon needs
        want = max(level, need_of(gid, held[0]) if held and (what == "maneuver" or general) else 0)
        n += 1
        at = works(hero(gid, want, held), gid, tid, what)
        below = works(hero(gid, want - 1, held), gid, tid, what) if want else "level"
        if at != "open" or below == "open":
            wrong.append((gid, name, want, "at", at, "below", below))
    for w in wrong:
        print("   ", *w)
    print("    things tried", n)
    return tuple(wrong)


@S.case("other", "a technique of one weapon does not work with another weapon of the group", ())
def _():
    wrong = []
    for gid, tid, name, kinds, level, what, pair in every():
        if not kinds or gid == "contact":
            continue
        other = next((i for i, e in WEAPONS.items() if gid in e.get("groups", ()) and i not in kinds and e["kind"] == "weapon"), None)
        if other is not None and works(hero(gid, 12, (other,) * (2 if pair and WEAPONS[other]["hands"] == 1 else 1)), gid, tid, what) == "open":
            wrong.append((gid, name, other))
    return tuple(wrong)


@S.case("modules", "the techniques of the common group are not seen in another rule set; the new groups and weapons are Godbound's",
        ((0, 0), True))
def _():
    ch = hero("contact", 12, (), rules="ranniag").character
    seen = sum(1 for m in ch.maneuvers if m.mid.startswith("contact."))
    with rd.using(ch):
        on = sum(1 for e, _line in sln.working(ch) if e.gid == "contact")
    return (seen, on), all(e.get("module") == "godbound" for i, e in list(GROUPS.items()) + list(WEAPONS.items()) if i.startswith("gb_"))


@S.case("pictures", "every technique has a picture of its own", ())
def _():
    return tuple((g, m["id"]) for g in OWN + ["contact"] for m in GROUPS[g].get("granted_maneuvers", ()) if not m.get("icon"))


if __name__ == "__main__":
    sys.exit(S.run())

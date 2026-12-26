"""Package 87D part K3: a player takes a group from the catalog and trains it from Novice to Master. After every grade, for every weapon
of the group: the list, the wheel of the attacks (F2) and a quick cell say the same of every technique, and it is what the list
of the owner says (tests/data/p87d_list.txt): open from its level and the level of the weapon. Every technique stands in all three.
Run: python Wp_claude/tests/app/test_p87d_walk.py"""
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(HERE, "..", "core"), os.path.join(HERE, "..", "model")):
    sys.path.insert(0, os.path.abspath(p))
import test_p87d_weapons as t  # noqa: E402
from _runner import Suite  # noqa: E402

from wp.app import attack_rows as ar  # noqa: E402
from wp.app import quick_cells as qc  # noqa: E402
from wp.app import strike_wheel as sw  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.catalog import weapons_catalog as wc  # noqa: E402
from wp.commands import attack_cmds  # noqa: E402,F401
from wp.i18n import i18n  # noqa: E402

S = Suite("test_p87d_walk")
TMP = tempfile.mkdtemp(prefix="wp_p87d_walk_")
tr = lambda key, **kw: i18n.t(key, "ru", **kw)
CAT = wc.load_default()


def new(gid):
    s = Session(os.path.join(TMP, gid, "characters"), os.path.join(TMP, gid, "settings"))
    s.new("Actor")
    ch = s.character
    s.character = replace(ch, mechanics=replace(ch.mechanics, mid="godbound"), training=100000, balance_bonus=60, balance_current=60)
    kinds = [i for i, e in t.WEAPONS.items() if gid in e.get("groups", ()) and e["kind"] == "weapon" and i.startswith("gb_")]
    kinds += [a["kind"] for a in t.GROUPS[gid].get("arms", ()) if a["kind"] not in kinds]
    return s, kinds


def hold(s, kind):
    """The hands hold this weapon, two of it when it is a weapon of one hand, each with its attack."""
    n = 1 if t.WEAPONS[kind]["hands"] > 1 else 2
    ch = s.character
    s.character = replace(ch, items=(), attacks=())
    for i in range(n):
        assert s.dispatch("add_entry", collection="items", record=replace(wc.make_item(CAT, kind, "w%d" % i), carried=True)).ok
        r = s.dispatch("equip_hands", iid="w%d" % i)
        assert r.ok, (r.reason, r.params)


def seen(s, gid):
    """{technique: (open in the list, open in the wheel, open in a quick cell)}."""
    rows = {r["id"]: r for r in ar.rows(s) if r["kind"] == "maneuver" and r["id"].startswith(gid + ".")}
    wheel = {}
    for arm in sw.arms(s, tr):
        for c in sw.cells(s, tr, arm):
            if c.key[0] == sw.SPECIAL:
                wheel[c.key[1]] = wheel.get(c.key[1], False) or not c.why
    out = {}
    for mid, r in rows.items():
        cell = qc.state(s, tr, "ru", {"kind": "maneuver", "id": mid, "name": r["name"]})
        out[mid[len(gid) + 1:]] = (bool(r["available"]) and bool(r["rows"]) and any(not n for n in r["needs"]), wheel.get(mid, False),
                                   not cell.gone and not cell.dim)
    return out


def walk(gid):
    s, kinds = new(gid)
    entry = ui_data.catalog_entry(s, "weapon_groups", gid)
    wrong, open_ones, looked = [], set(), 0
    names = {m["id"]: m for m in t.GROUPS[gid].get("granted_maneuvers", ())}
    for level in range(1, 13):
        r = s.dispatch("buy_weapon_grade", wid=gid, entry=entry)
        assert r.ok, (r.reason, r.params)
        for kind in kinds:
            hold(s, kind)
            got = seen(s, gid)
            if set(got) != set(names):
                wrong.append((gid, level, kind, "not in the list", sorted(set(names) - set(got))))
            for tid, three in got.items():
                m = names[tid]
                sp = m.get("special") or {}
                only = sp.get("only_kinds") or sp.get("pair_kinds") or ()
                want = level >= max(m["level"], t.need_of(gid, kind)) and (not only or kind in only)
                looked += 1
                if three != (want,) * 3:
                    wrong.append((gid, level, kind, m["name"], "want", want, "list, wheel, cell", three))
                if want:
                    open_ones.add(tid)
    never = sorted(set(names) - open_ones)
    for w in wrong[:12]:
        print("   ", *w)
    print("   ", gid, "looked", looked, "times")
    return len(wrong), never


for _gid in t.OWN:
    S.case(_gid, "from Novice to Master: the list, the wheel and the cell as the owner's list says", (0, []))(lambda g=_gid: walk(g))


@S.case("names", "where no weapon stands beside a technique (the choice of a quick cell, the sheet) no two of a group read the same", [])
def _():
    out = []
    for gid in t.OWN:
        s = t.hero(gid, 12)
        rows = [name for mid, name, _tip in qc.choices(s, tr, "maneuver")]
        out += [(gid, x) for x in sorted(set(rows)) if rows.count(x) > 1]
    return out


if __name__ == "__main__":
    sys.exit(S.run())

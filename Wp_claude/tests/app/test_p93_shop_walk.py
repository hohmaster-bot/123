"""Package 93 stage 5: every group of the common shop of Ranniag from Novice to Master, every weapon of it: the list, the wheel (F2) and a
quick cell say the same of every technique, and it is open from its level and the level the weapon needs.
Run: python Wp_claude/tests/app/test_p93_shop_walk.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(HERE, "..", "core"), os.path.join(HERE, "..", "model")):
    sys.path.insert(0, os.path.abspath(p))
import test_p93_shop as t  # noqa: E402
from _runner import Suite  # noqa: E402

from wp.app import attack_rows as ar  # noqa: E402
from wp.app import quick_cells as qc  # noqa: E402
from wp.app import strike_wheel as sw  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.catalog import convert  # noqa: E402

S = Suite("test_p93_shop_walk")


def hold(s, eid):
    e = t.WEAPONS[eid]
    s.character = replace(s.character, items=(), attacks=())
    for i in range(1 if e["hands"] > 1 else 2):
        it = replace(convert.entry_to_item("weapons", e, "w%d" % i), carried=True)
        assert s.dispatch("add_entry", collection="items", record=it).ok
        assert s.dispatch("equip_hands", iid="w%d" % i).ok


def seen(s, gid):
    rows = {r["id"]: r for r in ar.rows(s) if r["kind"] == "maneuver" and r["id"].startswith(gid + ".")}
    wheel = {}
    for arm in sw.arms(s, t.tr):
        for c in sw.cells(s, t.tr, arm):
            if c.key[0] == sw.SPECIAL:
                wheel[c.key[1]] = wheel.get(c.key[1], False) or not c.why
    out = {}
    for mid, r in rows.items():
        cell = qc.state(s, t.tr, "ru", {"kind": "maneuver", "id": mid, "name": r["name"]})
        out[mid[len(gid) + 1:]] = (bool(r["available"]) and bool(r["rows"]) and any(not n for n in r["needs"]), wheel.get(mid, False), not cell.gone and not cell.dim)
    return out


def walk(gid):
    s = t.hero({})
    s.character = replace(s.character, training=100000)
    kinds = [i for i, e in t.WEAPONS.items() if gid in e.get("groups", ()) and e["kind"] == "weapon" and e.get("shop")]
    entry, names = ui_data.catalog_entry(s, "weapon_groups", gid), {m["id"]: m for m in t.GROUPS[gid].get("granted_maneuvers", ())}
    wrong, opened, looked = [], set(), 0
    for level in range(1, 13):
        r = s.dispatch("buy_weapon_grade", wid=gid, entry=entry)
        assert r.ok, (r.reason, r.params)
        for eid in kinds:
            hold(s, eid)
            got = seen(s, gid)
            attack = [x for x in ar.rows(s) if x["kind"] == "attack" and x["group"] == gid]
            need = t.level_of(t.WEAPONS[eid], gid)
            if not attack or attack[0]["unqualified"] != (level < need):
                wrong.append((gid, level, eid, "the attack with this group", len(attack), "needs", need))
            if set(got) != set(names):
                wrong.append((gid, level, eid, "not in the list", sorted(set(names) ^ set(got))))
            for tid, three in got.items():
                only = (names[tid].get("special") or {}).get("only_kinds") or ()
                want = level >= max(names[tid]["level"], need) and (not only or (t.WEAPONS[eid].get("wkind") or eid) in only)
                looked += 1
                if three != (want,) * 3:
                    wrong.append((gid, level, eid, tid, "want", want, "list, wheel, cell", three))
                if want:
                    opened.add(tid)
    for w in wrong[:8]:
        print("   ", *w)
    print("   ", gid, "weapons", len(kinds), "techniques looked at", looked, "times")
    return len(wrong), sorted(set(names) - opened)


for _gid in t.OWN:
    S.case(_gid, "from Novice to Master: the list, the wheel and the cell say the same", (0, []))(lambda g=_gid: walk(g))


if __name__ == "__main__":
    sys.exit(S.run())

"""The options of a class taken by points (package 89B; RULES/classes.md "Options by points"), Qt-free: what the window
"Build the exoskeleton" and the creation show. The groups are data (wp/app/data/option_groups.json).

group(session, gid) -> {"id", "points" (allowed), "taken", "for_good", "sections": ((title key or name, n, text, rows), ...)};
a row = {"id", "name", "text", "points", "count", "most" (None = no limit), "level"}.
Plan: a dict {option id: how many}; change(session, gid, plan) -> the parameters of the command change_options."""
import io
import json
import os

from wp.app import ui_data
from wp.model import class_view
from wp.rules_data import rules as rd

REBUILD = "class.rebuild_ov"             # the price of a rebuild (constants.json); a group names it in "ov"
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "option_groups.json")
with io.open(DATA, encoding="utf-8") as _f:
    GROUPS = json.load(_f)["groups"]
PRICE = "price"
USED = "used"                          # the tag the status of a mode carries after its first start
SEP = ": "


def short(name):
    """"Exoskeleton: Armor" -> "Armor": the window says already what it is about."""
    return name.split(SEP, 1)[-1]


def _entries(session, gid):
    from wp.app import creation_view as cv
    return [e for e in cv.entries(session, "class_abilities") if e.get("group") == gid]


def ids(session):
    """The groups of the character's class that are taken by points."""
    ch = session.character
    cid = ch.class_id if ch is not None else ""
    return tuple(g for g in GROUPS if cid and any(e.get("class") == cid for e in _entries(session, g)))


def counts(ch, gid):
    """{option id: how many the character has}."""
    out = {}
    for f in ch.feats:
        if f.group == gid:
            base = class_view.base_id(f)
            out[base] = out.get(base, 0) + 1
    return out


def _most(ch, e):
    if e.get("limit"):
        return class_view.formula_value(ch, e["limit"])
    return None if e.get("repeatable") else 1


def group(session, gid):
    ch, data = session.character, GROUPS[gid]
    entries, have = _entries(session, gid), counts(session.character, gid)
    with rd.using(ch):
        allowed = class_view.allowed(ch, entries[0].get("pick", "")) if entries else 0
        sections = []
        for e in entries:
            key = int(e.get("points", 1)) if data["sections"] == PRICE else e.get("needs", "")
            row = {"id": e["id"], "name": short(str(e["name"])), "text": str(e.get("text") or ""), "points": int(e.get("points", 1)),
                   "count": have.get(e["id"], 0), "most": _most(ch, e), "needs": _needs(session, gid, e)}
            found = next((s for s in sections if s[0] == key), None)
            if found is None:
                found = (key, [])
                sections.append(found)
            found[1].append(row)
    made = []
    for key, rows in sections:
        base = ui_data.catalog_entry(session, "class_abilities", key) if data["sections"] != PRICE else None
        made.append({"key": key, "name": str(base["name"]) if base else "", "text": str(base.get("text") or "") if base else "",
                     "rows": tuple(rows)})
    return {"id": gid, "points": allowed or 0, "taken": spent(made, have), "for_good": bool(data.get("for_good")),
            "price": data["sections"] == PRICE, "sections": tuple(made)}


def _needs(session, gid, e):
    """The name of another option of the group this one stands on, "" = none (the base of a branch comes by itself)."""
    if not e.get("needs") or e["needs"] in e.get("brings", ()):
        return ""
    base = ui_data.catalog_entry(session, "class_abilities", e["needs"]) or {}
    return short(str(base.get("name") or e["needs"]))


def spent(sections, plan):
    return sum(r["points"] * plan.get(r["id"], 0) for s in sections for r in s["rows"])


def was_used(ch, gid):
    sid = GROUPS[gid].get("used", "")
    return any(s.sid == sid and USED in s.tags for s in ch.statuses) if sid else False


def price(ch, gid, plan):
    """The time points of a rebuild: only when something is dropped and the thing has been used already."""
    have = counts(ch, gid)
    if not GROUPS[gid].get("ov") or not was_used(ch, gid) or all(plan.get(k, 0) >= n for k, n in have.items()):
        return 0
    return int(rd.const(GROUPS[gid]["ov"], ch))


def change(session, gid, plan):
    """The parameters of change_options for a plan; None = nothing changes. The last copies go, new ones come."""
    ch = session.character
    have, drop, take = counts(ch, gid), [], []
    for e in _entries(session, gid):
        now, want = have.get(e["id"], 0), max(0, int(plan.get(e["id"], 0)))
        mine = [f.fid for f in ch.feats if f.group == gid and class_view.base_id(f) == e["id"]]
        drop += mine[want:]
        for _i in range(want - now):
            got = ui_data.take_params(session, "class_abilities", e["id"])
            take.append({"entry": got["entry"], "grants": got.get("grants") or ()})
    if not drop and not take:
        return None
    return {"group": gid, "drop": tuple(drop), "take": tuple(take), "ov": price(ch, gid, plan)}

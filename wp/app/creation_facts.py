"""What stands beside a race or a class in the lists of the creation (package 95.7 [OWNER]): "Con +2, Int -2 . HP +12", "HP d6 . mana 2", what is
chosen in each step, and what the numbers of the hero were when the step was opened. Qt-free; every number from the entry or the draft."""
from wp.app import creation as cr
from wp.app import creation_rows as rows
from wp.app import creation_view as cv
from wp.app import ui_data
from wp.i18n import numbers as num
from wp.model.character import ABILITIES

DOT = " \u00b7 "
SHOWN = ("hp", "bp", "balance", "mana", "spirit", "ac", "fort", "ref", "will", "melee", "ranged")


def race_facts(tr, session, rid):
    """The abilities a race changes and the HP it adds (plain numbers of its entries only)."""
    found = {}
    pack = ui_data.take_params(session, "packs", rid)
    for x in pack["entries"] if pack else ():
        for e in x["entry"].get("effects") or ():
            if isinstance(e.get("value"), int) and not e.get("condition"):
                found[e.get("target")] = found.get(e.get("target"), 0) + e["value"]
    stats = ", ".join("%s %s" % (tr("stat_short." + a), num.signed(found["stat:" + a])) for a in ABILITIES if found.get("stat:" + a))
    hp = "%s %s" % (tr("creation.num.hp"), num.signed(found["hp_max"])) if found.get("hp_max") else ""
    return DOT.join(x for x in (stats, hp) if x)


def class_facts(tr, session, cid):
    """The hit die and the mana of the first level."""
    e = ui_data.catalog_entry(session, "classes", cid) or {}
    level, table = session.character.level, e.get("mana_table") or ()
    parts = [tr("creation.fact.die", n=e["hit_die"])] if e.get("hit_die") else []
    mana = table[min(level, len(table)) - 1] if table else 0
    if mana:
        parts.append(tr("creation.fact.mana", n=mana))
    return DOT.join(parts)


def chosen(tr, session, sid, left):
    """The second line of a step button; left(sid) = the words of its purse."""
    d = session.draft
    if sid == "basics":
        return d["name"].strip() or tr("creation.no_name")
    if sid == "race":
        return rows.race_name(tr, session, d) if d["race"].get("id") or d["race"].get("own") else tr("creation.not_chosen.race")
    if sid == "class":
        return rows.class_name(tr, session, d) if d["class"].get("id") else tr("creation.not_chosen.class")
    if sid == "history":
        return tr("creation.story", n=len(d["drives"])) if d["drives"] else tr("creation.may_skip")
    return left(sid)


def changes(before, now):
    """((key, before, now, +1 / 0 / -1), ...) of the numbers of the column "The hero now"."""
    out = []
    for k in SHOWN:
        was, got = before.get(k, now[k]), now[k]
        way = 0 if was == got else 1 if value(got) > value(was) else -1
        out.append((k, was, got, way))
    return tuple(out)


def value(x):
    text = str(x).replace(num.MINUS, "-").replace("+", "")
    try:
        return float(text)
    except ValueError:
        return 0.0


def things(session):
    return [s for s in session.draft["steps"] if s["section"] == cr.THINGS]


def steps():
    return cv.STEPS

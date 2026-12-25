"""Actives of class abilities (package 49, owner D-C3; RULES/classes.md "D-C3", ARCH/mechanisms.md#actives).

An ability with an active shows a panel button (command use_active, wp/commands/active_cmds.py); hovering it shows the
live numbers: the formula numbers the active names (DC, damage ...), the charges left of what it spends, and a refusal
when it cannot be pressed now (a dry run of the command). A buff an option gives is a standard status (D-C3: "baf
primenyaetsya kak standartnyj baf"), never an active.
Field mark (owner package 49, the field mark kinds, the classification table in the package 49 report):
- MARK_TAG: every school mark status carries the tag "field_mark"; a kind (a) ability counts while a status with that
  tag is active (condition cond:status_tag:field_mark) and stops when the mark goes;
- drop_marks(ch): the school text "Metka ... spadaet, kogda peregruzka dostignet nulya": every active field mark is
  switched off when the overload is 0 (the tick and use_active call it).
rows(ch) -> ((feat id, active id, name, text, hover), ...) with hover = {"numbers": ((name, value), ...),
"charges": (left, max) or None, "refused": reason id or "", "values": the refusal values}.
"""
from dataclasses import replace

from wp.core import effects as ef
from wp.model import throws as th

MARK_TAG = "field_mark"


def drop_marks(ch):
    """The character with every active field mark switched off when the overload is 0 (else unchanged)."""
    if ch.overload > 0 or not any(s.active and MARK_TAG in s.tags for s in ch.statuses):
        return ch
    return replace(ch, statuses=tuple(ef.deactivate(s) if s.active and MARK_TAG in s.tags else s
                                      for s in ch.statuses))


def find(ch, fid, aid):
    f = next((x for x in ch.feats if x.fid == fid), None)
    a = next((x for x in getattr(f, "actives", ()) if x.aid == aid), None) if f is not None else None
    return f, a


def running(ch, sid):
    """The statuses of that id that are on, also its copies for a chosen thing ("<id>:<choice>")."""
    return tuple(s for s in ch.statuses if sid and s.active and (s.sid == sid or s.sid.startswith(sid + ":")))


def weapons(ch):
    """((iid, name), ...) of the weapons in the hands (package 87A2: an ability for one of them)."""
    from wp.model import items as itm
    from wp.model import records as rec
    return tuple((it.iid, it.name) for it in ch.items if itm.in_hand(it) and it.groups and not rec.is_shield(it))


def things(ch, choose):
    """The things a press may be for: "thing:weapon" = a weapon of the bag or the base, "thing:hard" = one whose hardness
    is above 1 (package 89B)."""
    from wp.model import items as itm
    from wp.model import records as rec
    if choose.endswith(":shield"):             # package 91: a shield that is not in his own hands
        return tuple((it.iid, it.name) for it in ch.items if rec.is_shield(it) and not itm.in_hand(it) and not itm.spent(it))
    if choose.endswith(":weapon"):
        return tuple((it.iid, it.name) for it in ch.items if it.groups and not rec.is_shield(it) and not itm.worn(it)
                     and (it.damage_medium or it.damage_small) and not itm.spent(it))
    return tuple((it.iid, it.name) for it in ch.items if it.durability > 1)


def _kept(ch, sid):
    if not sid:
        return ""
    from wp.commands import cast_more
    return cast_more.kept(ch, sid)[1]


def injuries(ch, what):
    """((id, name), ...) of the injuries a press may halve (only once) or make unfelt (package 87C)."""
    return tuple((j.jid, j.name) for j in ch.injuries if not (j.halved if what == "halve" else j.ignored))


def negative(ch):
    """((sid, name), ...) of every negative status that is on (package 87C)."""
    return tuple((s.sid, s.name) for s in ch.statuses if s.active and s.kind == ef.DEBUFF)


def seeds(ch):
    """((id, name), ...) of the seeds that have not sprouted (package 91)."""
    return tuple((s.sid, s.name) for s in ch.seeds if not s.sprouted)


def debuffs(ch):
    """((sid, name with its rounds), ...) of the negative statuses that count rounds (package 91)."""
    return tuple((s.sid, "%s (%d)" % (s.name, s.remaining)) for s in ch.statuses if s.active and s.kind == ef.DEBUFF
                 and s.duration == ef.TICKS and s.remaining > 0)


def chosen(ch, sid):
    """What the running status of an ability was put on for ("fire"), "" = nothing."""
    return next((t.split(":", 1)[1] for s in running(ch, sid) for t in s.tags if t.startswith("choice:")), "")


def again(ch, a):
    """Is this press only the throw once more (its charge is still there)?"""
    return bool(a.free_while and running(ch, a.free_while))


def spend_ref(a):
    """(feat id) whose usage the active spends, or ""."""
    kind, _, ref = a.spend.partition(":")
    return ref if kind == "feat" else ""


def spend_pool(a, ch=None, fid=""):
    """(pool id, n) the active spends ("pool:<id>:<n>"; "grant:<id>:<n>" = the resource its ability fid brings, package
    79b: the pool that carries it on the sheet), or ("", 0)."""
    kind, _, rest = a.spend.partition(":")
    if kind not in ("pool", "grant"):
        return "", 0
    pid, _, n = rest.partition(":")
    if kind == "grant" and ch is not None:
        ref = "feat:%s:%s" % (fid, pid)
        pid = next((p.pid for p in ch.pools if p.source == ref), pid)
    if n and not n.isdigit():                  # package 89B: a price that grows is a formula ("1 + taken:big_doll")
        return pid, max(0, formula_of(ch, n, 0)) if ch is not None else 1
    return pid, int(n or 1)


def spend_res(a):
    """(counter, n) of "res:<mana / spirit>:<n>" or "res:slots:<circle>:<n>" (package 79b), else ("", 0)."""
    kind, _, rest = a.spend.partition(":")
    if kind != "res":
        return "", 0
    target, _, n = rest.rpartition(":")
    return target, int(n or 1)


def _numbers(ch, f, a):
    """Package 55 fix: the numbers on the FULL sheet context (class_view.formula_value: max_circle, armor_ac ...);
    package 54 read them with the short context, so "max_circle" showed 0 on the hover."""
    from wp.model import class_view as cv
    nums = {n.nid: n for x in ch.feats for n in x.numbers}
    out = []
    for nid in a.hover:
        n = nums.get(nid)
        if n is not None:
            out.append((n.name, cv.formula_value(ch, n.formula)))
    return tuple(out)


def _charges(ch, f, a):
    pid, _ = spend_pool(a, ch, f.fid)
    if pid:
        from wp.model import pool_view as pv
        p = next((x for x in ch.pools if x.pid == pid), None)
        return (pv.current(ch, p), pv.max_of(ch, p)) if p is not None else None
    ref = spend_ref(a)
    f = next((x for x in ch.feats if x.fid == ref), None) if ref else None
    if f is None or f.usage is None:
        return None
    return f.usage.charges_current, f.usage.charges_max


def hover(ch, f, a):
    from wp.commands import REGISTRY
    from wp.commands.base import CommandError
    refused, values = "", ()
    try:
        REGISTRY["use_active"](ch, fid=f.fid, aid=a.aid)
    except CommandError as err:
        refused, values = err.reason, tuple(err.params.get("values", ()))
    return {"numbers": _numbers(ch, f, a), "charges": _charges(ch, f, a), "refused": refused, "values": values,
            "save": th.save_of(ch, a), "ask": getattr(a, "ask", ""),
            "ask_max": formula_of(ch, a.ask_max, 0) if a.ask_max else None, "on": bool(a.toggle and running(ch, a.add_status)), "ask_number": asked_base(ch, a), "again": again(ch, a),
            "spid": _kept(ch, a.lets_out), "choices": () if again(ch, a) else weapons(ch) if a.choose == "weapon"
            else things(ch, a.choose) if a.choose.startswith("thing") else debuffs(ch) if a.choose == "debuff" else injuries(ch, a.injury) if a.choose == "injury" else negative(ch) if a.choose == "debuffs" else seeds(ch) if a.choose == "seed" else a.options}


ASKED = "asked"


def asked_total(ch, a, base, n):
    """Package 57 (Q400): the result of an asked active: its ask_formula with the typed number as "asked" (a broken
    formula reads 0), else the base number + the typed number."""
    formula = getattr(a, "ask_formula", "")
    if not formula:
        return base + n
    return formula_of(ch, formula, n)


def formula_of(ch, formula, n):
    """A formula with the typed number in it."""
    import re
    from wp.model import class_view as cv
    return cv.formula_value(ch, re.sub(r"\b%s\b" % ASKED, "(%d)" % int(n), formula))


def asked_base(ch, a):
    """Package 55: (name, value) of the number the typed enemy-side number is added to, or None."""
    nid = getattr(a, "ask_adds", "")
    if not nid:
        return None
    from wp.model import class_view as cv
    n = next((n for x in ch.feats for n in x.numbers if n.nid == nid), None)
    return None if n is None else (n.name, cv.formula_value(ch, n.formula))


def rows(ch):
    """A repeated copy of an ability brings its button no second time (package 89B)."""
    from wp.model import class_view as cv
    have = {f.fid: f.actives for f in ch.feats}
    return tuple((f.fid, a.aid, a.name, a.text, hover(ch, f, a)) for f in ch.feats
                 if cv.base_id(f) == f.fid or have.get(cv.base_id(f)) != f.actives for a in getattr(f, "actives", ())
                 if not a.at_cast.get("always"))     # package 91: it goes with every cast by itself: no button

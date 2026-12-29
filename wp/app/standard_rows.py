"""What the windows show of the maneuvers everybody has (package 83 E), without Qt: name, actions, the number without a
weapon and with every armed thing, the short text; and the text of one copy."""
from wp.app import attack_rows as ar
from wp.app import quick_more as qm
from wp.app import roll_lines as rls
from wp.app import roll_text as rt
from wp.model import records as rec
from wp.model import standard as std
from wp.rules_data import rules as rd


def name(tr, mid):
    return tr("std.maneuver." + mid)


def weapon_names(session, tr):
    """{record id: the name of the armed thing} in the order of the doll."""
    names = {r["id"]: qm.attack_name(tr, r) for r in ar.rows(session) if r["kind"] == "attack"}
    ch = session.character
    with rd.using(ch):
        armed = std.armed(ch)
    return {r.rid: names.get(r.rid) or (tr("attack.unarmed") if r.item == rec.UNARMED else r.rid) for r in armed}


def rows(session, tr):
    """({"id", "name", "actions", "number", "with": ((record, name, number), ...), "text"}, ...); () without one."""
    ch = session.character
    if ch is None:
        return ()
    names = weapon_names(session, tr)
    with rd.using(ch):
        armed = std.armed(ch)
        return tuple({"id": mid, "name": name(tr, mid), "actions": n, "number": std.number(ch, mid), "lines": ar.source_lines(ch, std.lines(ch, mid)),
                      "with": tuple((r.rid, names[r.rid], std.number(ch, mid, r)) for r in armed),
                      "text": tr("std.maneuver.%s.text" % mid)} for mid, n in std.MANEUVERS)


def row(session, tr, mid):
    return next((r for r in rows(session, tr) if r["id"] == mid), None)


def text(tr, r, record="", fmt=rt.ROLLS):
    """(the text of the copy, the number): without a weapon or with the armed thing of the record; r["lines"] = its sources (with_weapon)."""
    number, shown = r["number"], rt.clean(r["name"])
    found = next((w for w in r["with"] if w[0] == record), None)
    if found is not None:
        _rid, weapon, number = found
        shown = "%s (%s)" % (shown, rt.clean(weapon))
    if fmt == rt.LINES:
        return rls.joined((rt.d20(shown, number, rt.lines_of(tr, r["lines"]), tr("roll.cmb"), fmt), rls.said(r["text"]))), number
    if fmt == rt.LABELS:
        return "%s. %s" % (rt.d20(shown, number, rt.lines_of(tr, r["lines"]), tr("std.check"), fmt), rt.clean(r["text"])), number
    return rt.d20(shown, number, (), tr("std.check")) + rt.NL + "%s: %s" % (rt.clean(r["name"]), rt.clean(r["text"])), number


def with_weapon(session, r, record):
    """The row with the number and its sources WITH the armed thing of the record ("" = without a weapon)."""
    ch = session.character
    if not record:
        return r
    with rd.using(ch):
        arm = next(x for x in std.armed(ch) if x.rid == record)
        return dict(r, number=std.number(ch, r["id"], arm), lines=ar.source_lines(ch, std.lines(ch, r["id"], arm)), **{"with": ()})

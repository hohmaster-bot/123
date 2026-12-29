"""The creatures in the cells of the quick panel and of the wheels (package 89A A6): "open", "attack", "free attack", "damage",
"damage to it", "call". The id of a cell of the kind "creature" = "<what>:<creature id>[:<line>]" or "call:<template id>" /
"call:<ability id>/<key>". Qt-free; the press: wp/ui/quick_run.py."""
from wp.app import creature_view as cv
from wp.app import quick_cells as qc
from wp.i18n import numbers as num

OPEN, ATTACK, FREE, DAMAGE, HURT, CALL = WHATS = ("open", "attack", "free", "damage", "hurt", "call")


def parts(cid):
    """(what, the id, the number of the line)."""
    what, _x, rest = cid.partition(":")
    if what == CALL:
        return what, rest, 0
    oid, _x, line = rest.partition(":")
    return what, oid, int(line) if line.isdigit() else 0


def cell_id(what, oid):
    return "%s:%s" % (what, oid)


def _call_id(entry):
    return "%s/%s" % (entry["fid"], entry["key"]) if "fid" in entry else entry["id"]


def entry_of(session, oid):
    return next((e for e, _src in cv.templates(session) if _call_id(e) == oid), None)


def rows(session, tr):
    """((id, name, hover), ...) of the chooser."""
    out = []
    for b in cv.cards(session):
        cid, name = b["head"]["id"], b["head"]["name"]
        if b["head"]["card"] != cv.REFERENCE:
            out.append(("%s:%s" % (OPEN, cid), tr("creature.cell.open", name=name), cv.line(tr, b)))
        for i, word, hit, dmg, tip in cv.attack_buttons(tr, b):
            if hit:
                out.append(("%s:%s:%d" % (ATTACK, cid, i), tr("creature.cell.attack", name=name, what=word), tip))
                out.append(("%s:%s:%d" % (FREE, cid, i), tr("creature.cell.free", name=name, what=word), tr("combat.react.free_tip")))
            if dmg:
                out.append(("%s:%s:%d" % (DAMAGE, cid, i), tr("creature.cell.damage", name=name, what=word), dmg))
        out.append(("%s:%s" % (HURT, cid), tr("creature.cell.hurt", name=name), ""))
    return out + [("%s:%s" % (CALL, _call_id(e)), tr("creature.cell.call", name=e["name"]), src) for e, src in cv.templates(session)]


def state(session, tr, cell):
    """What the cell shows now; None = no such creature."""
    what, oid, i = parts(cell["id"])
    if what == CALL:
        e = entry_of(session, oid)
        return None if e is None else qc.State(tr("creature.cell.call", name=e["name"]))
    b = cv.card(session, oid)
    if b is None or what not in WHATS:
        return None
    h = b["head"]
    if what in (OPEN, HURT):
        return qc.State(tr("creature.cell." + what, name=h["name"]), "%d" % h["hp"], text=cv.line(tr, b))
    row = next((r for r in cv.attack_buttons(tr, b) if r[0] == i), None)
    if row is None:
        return None
    return qc.State(tr("creature.cell." + what, name=h["name"], what=row[1]), {ATTACK: row[2], FREE: num.signed(b["attack"]["attacks"][i]["bonus"] or 0)}.get(what, row[3]), text=row[4])

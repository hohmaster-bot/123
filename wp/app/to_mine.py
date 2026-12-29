"""What lives only on the sheet of one hero - an own ability of the tab "Class", a special attack made for him - as an entry of the own
catalog ("Into mine", package 99, ergo/ux3_prompt.txt stage 2). Both become a feat: a feat brings buttons, statuses, resources and
techniques (wp/commands/feat_take.py). The one of the sheet stays as it is. Qt-free.

technique(session, mid), ability(session, fid) -> the result of the catalog command (info "id")."""
from wp.catalog import convert
from wp.catalog import store as cs
from wp.catalog import technique_rows as tr
from wp.core import natural as na
from wp.core import resource_types as rt
from wp.model import effect_form as ef

KIND = "feats"


def usage_of(u):
    out = {"charges": u.charges_max, "recharge": u.recharge}
    return dict(out, cooldown_rounds=u.cooldown_rounds) if u.cooldown_rounds else out


def _add(session, fields):
    return session.catalog_command(KIND, "catalog_add_entry", fields={k: v for k, v in fields.items() if v not in (None, "", [], (), {}, 0, False)})


def technique(session, mid):
    m = next(x for x in session.character.maneuvers if x.mid == mid)
    return _add(session, {"name": m.name, "desc": m.description, "maneuvers": [tr.row(m)]})


def _active(a, fid, eid):
    """A button; its price "one use of this ability" names the entry."""
    out = tr.lean(a)
    out["id"] = out.pop("aid")
    if out.get("spend") == "feat:" + fid:
        out["spend"] = "feat:" + eid
    return out


def ability(session, fid):
    ch = session.character
    f = next(x for x in ch.feats if x.fid == fid)
    eid = cs.new_id(session.catalog(KIND), f.title)[0]
    mine = {b.partition(":")[-1] for b in f.brought if b.startswith("statuses:")}
    statuses = [dict(convert.entry_from_status(s), id=s.sid) for s in ch.statuses if s.sid in mine]
    for s in statuses:
        s.pop("own_source", None)
        if "charges_max" in s:
            s["charges"] = s.pop("charges_max")
    return _add(session, {
        "name": f.title, "desc": f.text, "cost": f.cost, "effects": [ef.to_data(e) for e in f.effects], "moves": f.moves, "at_start": f.at_start,
        "is_stance": f.is_stance, "usage": usage_of(f.usage) if f.usage is not None else None, "pools": rt.grants_to_data(f.pools),
        "natural_attacks": na.to_data(f.natural_attacks), "actives": [_active(a, fid, eid) for a in f.actives],
        "numbers": [{"id": n.nid, "name": n.name, "formula": n.formula, "note": n.note} for n in f.numbers],
        "metamagic": tr.lean(f.metamagic) if f.metamagic is not None else None, "statuses": statuses})

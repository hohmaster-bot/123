"""A feat of the catalog comes to the sheet with all it carries (from catalog_take_cmds; queue task 60 A): its statuses (a switch at
the attacks), its techniques ("maneuvers"), its buttons ("actives" as of a class ability, or "use_cost")."""
from dataclasses import replace

from wp.catalog import feats_catalog as fcat
from wp.catalog import item_fields as itf
from wp.commands.base import CommandError
from wp.model import press_status
from wp.model.character import Feat
from wp.model.class_types import ClassActive

CATALOG = "catalog:"
PRESSED = "_press"                     # the end of the id of the status a button gives


def next_id(ch, entry):
    """The id on the sheet: a feat that is taken again and again gets a number ("tough_2")."""
    have = {f.fid for f in ch.feats}
    if entry["id"] not in have:
        return entry["id"]
    if not entry.get("repeatable"):
        raise CommandError("feat already on the sheet: %s" % entry["id"], "feat_already_sheet", values=(entry["id"],))
    n = 2
    while "%s_%d" % (entry["id"], n) in have:
        n += 1
    return "%s_%d" % (entry["id"], n)


def feat(ch, entry, cost):
    from wp.model import races                 # package 93: a feat brings its statuses (a switch at the attacks) like an ability
    fid = next_id(ch, entry)
    t = fcat.from_entries([entry]).templates[0]
    source, brought, fields = CATALOG + t.fid, [], {}
    try:
        usage, actives = use_of(entry, t.fid, t.name)
        actives += races._actives(entry)
        for coll, key, make in (("statuses", "sid", races._status), ("maneuvers", "mid", races._maneuver)):
            have = {getattr(r, key) for r in getattr(ch, coll)}
            new = tuple(make("", d, source) for d in entry.get(coll, ()) if d["id"] not in have)
            brought += ["%s:%s" % (coll, getattr(r, key)) for r in new]
            fields[coll] = getattr(ch, coll) + new
        if press_status.given(entry.get("use_status")):            # package 99: its button puts a status on
            sid = fid + PRESSED
            actives = (replace(actives[0], add_status=sid),) + actives[1:] if actives else (ClassActive("use", t.name, "", "", add_status=sid),)
            fields["statuses"] += (press_status.made(entry["use_status"], sid, source),)
            brought.append("statuses:" + sid)
    except (KeyError, ValueError, TypeError, AttributeError) as e:
        raise CommandError("bad entry %s: %s" % (entry["id"], e), "bad_entry", values=(entry["id"],))
    one = Feat(fid=fid, title=t.name, flags=t.flags, source=source, cost=cost, effects=t.effects,
               granted_maneuvers=t.granted_maneuvers, is_stance=t.is_stance, rerolls=t.rerolls, pools=t.pools,
               natural_attacks=t.natural_attacks, metamagic=t.metamagic, usage=usage, actives=actives, text=t.desc,
               moves=bool(entry.get("moves", False)), brought=tuple(brought), choice_kind=str(entry.get("choice", "")),
               triggers=races._triggers(entry), numbers=races._numbers(entry), at_start=bool(entry.get("at_start", False)), choice_options=tuple(str(x) for x in entry.get("choice_options", ())))
    return replace(ch, feats=ch.feats + (one,), **fields)


def use_of(entry, fid, name):
    """Package 79b (RULES/resources.md "Cost of a use"): the charges and the "use" button of an own ability from its
    entry ("usage", "use_cost"): the button is an ordinary active, so it spends exactly what the entry says."""
    usage = itf.decode("usage", entry.get("usage"))
    cost = entry.get("use_cost") or {}
    what, n = str(cost.get("resource", "")), int(cost.get("amount", 1))
    if not what:
        return usage, ()
    if what == "charges":
        spend = "feat:" + fid
    elif what in ("mana", "spirit"):
        spend = "res:%s:%d" % (what, n)
    elif what == "slots":
        spend = "res:slots:%d:%d" % (int(cost.get("circle", 0)), n)
    elif what in ("pool", "grant"):                  # a resource of the sheet / the one this ability brings
        spend = "%s:%s:%d" % (what, cost.get("pool", ""), n)
    else:
        raise ValueError("unknown cost %r" % what)
    return usage, (ClassActive("use", name, "", spend),)

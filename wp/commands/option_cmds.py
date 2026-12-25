"""The options of a class taken by points (package 89B; RULES/classes.md "Options by points"): one press changes the whole
set of a group and is one step of the undo.

change_options(group, drop, take, ov): drop = the ids of the abilities that go, take = [{"entry", "grants", "choice"}] of
the catalog, ov = the time points the rebuild costs (the window says how many; refused when there are fewer). The points,
the limits and the levels are warned about, never blocked (class_view.warnings).
factory_choice(kind, entry | name): the thing a professionalism makes without a cost: a thing of the catalog, or a bonus of
one's own (a permanent record, its effects are written by the usual editor). The next choice takes the former away.
"""
from dataclasses import replace

from wp.commands import catalog_take_cmds as take_cmds
from wp.commands import remove_cmds
from wp.commands.base import CommandError, command, commit
from wp.model import class_view as cv
from wp.model.character import Feat


@command
def change_options(ch, group="", drop=(), take=(), ov=0):
    names, removed = [], []
    ov = max(0, int(ov))
    if ov > ch.ov:
        raise CommandError("not enough OV: need %d, have %d" % (ov, ch.ov), "not_enough_ov_need", values=(ov, ch.ov))
    for fid in drop:
        rec = next((f for f in ch.feats if f.fid == fid and f.group == group), None)
        if rec is None:
            raise CommandError("no option %r" % (fid,), "not_found", values=("feats", fid))
        names.append("-" + (rec.title or fid))
        ch = remove_cmds._remove(ch, "feats", fid, removed)
    for row in take:
        entry = row.get("entry") or {}
        if entry.get("group") != group:
            raise CommandError("%r is no option of %s" % (entry.get("id"), group), "not_found",
                               values=("class_abilities", entry.get("id", "")))
        ch = take_cmds._class_ability(ch, entry, 0, row.get("grants") or ())
        fid = ch.feats[-1].fid
        if row.get("choice"):
            ch = replace(ch, feats=tuple(replace(f, choice=str(row["choice"])) if f.fid == fid else f for f in ch.feats))
        names.append("+" + str(entry.get("name") or fid))
    taken = cv.groups(ch).get(group, (0, None))
    return commit(replace(ch, ov=ch.ov - ov), "change_options", "%s: %s" % (group, ", ".join(names) or "-"),
                  {"taken": taken[0], "ov": ov, "warnings": tuple(w for w in cv.warnings(ch) if w[0] != "group_left")})


FACTORY = "factory"                    # the tag of the thing, the id of the bonus of one's own
PROFESSIONALISM = "professionalism"


def _former(ch):
    """The character without what the factory made before, also from the hands of a creature."""
    return replace(ch, items=tuple(i for i in ch.items if FACTORY not in i.tags), feats=tuple(f for f in ch.feats if f.fid != FACTORY),
                   creatures=tuple(replace(c, inventory=tuple(i for i in c.inventory if FACTORY not in i.tags)) for c in ch.creatures))


@command
def factory_choice(ch, kind="", entry=None, name=""):
    ch = _former(ch)
    if entry is None:
        name = str(name or "").strip()
        if not name:
            raise CommandError("no name", "empty_name")
        new = replace(ch, feats=ch.feats + (Feat(FACTORY, title=name, source=PROFESSIONALISM),))
    else:
        had = {i.iid for i in ch.items}
        new, name = take_cmds.taken(ch, kind, entry), str(entry.get("name") or entry.get("id"))
        new = replace(new, items=tuple(i if i.iid in had else replace(i, tags=i.tags + (FACTORY,)) for i in new.items))
    return commit(new, "factory_choice", name, {"name": name})

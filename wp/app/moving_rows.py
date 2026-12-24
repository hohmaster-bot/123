"""The list beside the button "Movement" (package 87A2 D1), Qt-free: the ways of moving in words and the parameters of
their press."""
from wp.commands.action_cmds import preset_cost
from wp.model import moving as mv
from wp.rules_data import rules as rd


def params(tr, wid):
    """The command "move" for this way: the name for the log, the name and the line of its status."""
    if wid == mv.PLAIN:
        return {}
    w = mv.way(wid)
    out = {"way": wid, "name": tr("moving." + wid)}
    if w is not None and w.status:
        out["note"] = tr("moving.%s.status" % wid)
    return out


def rows(session, tr):
    """({"id", "name", "text", "actions", "moves"}, ...) of the ways, then of those that are only words."""
    with rd.using(session.character):
        return tuple({"id": w.id, "name": tr("moving." + w.id), "text": tr("moving.%s.text" % w.id), "moves": w.moves,
                      "actions": preset_cost(w.cost, session.character) if w.cost else 0, "only_text": w.list == mv.TEXT}
                     for w in mv.EVERY)


def line(tr, row):
    return tr("moving.line", name=row["name"], n=row["actions"])


def tip(tr, row):
    return "\n".join((row["text"], tr("moving.counts" if row["moves"] else "moving.counts_not")))

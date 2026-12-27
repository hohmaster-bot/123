"""The buttons under the last attack: what happened by it (package 87D N9; package 88: also those of an ability, some paid)."""
from wp.commands import weapon_cmds as wcm
from wp.core import dice as dc
from wp.core import formula as cf
from wp.model import formulas as fx
from wp.rules_data import rules as rd


def after_buttons(session, moment):
    """The buttons of what happened by this attack (package 87D N9): ({"where", "aid", "name", "formula", "done"}, ...)."""
    if moment is None or not moment.hits:
        return ()
    then, target, out = moment.then, moment.hits[0].target, []
    done = {(x.params.get("where"), x.params.get("aid")) for x in session.fight_lines() if x.command == "after_attack"
            and not x.cancelled and x.params.get("lid") == moment.lid} if moment.lid else set()
    iid = moment.hits[0].row.get("weapon", "")
    with rd.using(then):
        for where, a in wcm.rows(then, moment.kind, moment.oid, target.group, target.wkind):
            if a.pays and not any(p.pid == a.pays.partition(":")[0] for p in session.character.pools):
                continue                              # what it pays from is not there any more (another mode was chosen)
            formula = number(then, a.damage) if a.damage else ""
            out.append({"where": where, "aid": a.aid, "name": a.name, "formula": formula, "done": not a.pays and (where, a.aid) in done,
                        "again": a.again, "says": a.says, "iid": iid})
    return tuple(out)


def number(ch, text):
    """Dice as they are, a formula as its number."""
    if dc.valid(text):
        return text
    return str(int(cf.evaluate(text, fx.variables(ch))))

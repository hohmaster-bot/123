"""The live line of the form of a special attack (package 83 C4): how the press of this record would be copied, made on a
copy of the character (nothing is changed)."""
from wp.app import attack_rows as ar
from wp.app import roll_lines as rls
from wp.app import roll_text as rt
from wp.commands import CommandError, dispatch
from wp.model import maneuver_view as mv
from wp.rules_data import rules as rd

SHOWN = 6                              # lines of the preview at most (UI, not a rule)


def made(session, tr, mid, params):
    """(the hero with the record as the form says it, the record); CommandError, ValueError, TypeError as the command."""
    ch = session.character
    if mid:
        r = dispatch(ch, "edit_maneuver", mid=mid, **params) if params else None
        new, one = (r.state if r is not None else ch), mid
    else:
        r = dispatch(ch, "add_maneuver", **dict(params, name=params.get("name") or tr("special.form.title")))
        new, one = r.state, r.info["mid"]
    return new, next(x for x in new.maneuvers if x.mid == one)


def preview(session, tr, mid, params):
    try:
        new, m = made(session, tr, mid, params)
    except (CommandError, ValueError, TypeError) as e:
        return str(e)
    with rd.using(new):
        row = ar.maneuver_row(new, mv.view_one(new, m))
    if not row["rows"]:
        return tr("attack.maneuver_none")
    names = tuple(r["name"] or tr("attack.unarmed") for r in row["rows"])
    shown = dict(row, rows=[dict(r, name=n) for r, n in zip(row["rows"], names)], weapon_names=names,
                 seconds=tuple(r and dict(r, name=r["name"] or tr("attack.unarmed")) for r in row["seconds"]))
    text = rt.special(tr, shown, 0, session.setting("roll_format"))
    if session.setting("roll_format") == rt.LINES:
        text = rls.finish(tr, text).strip(rls.ONE + "\n")
    return "\n".join(text.split("\n")[:SHOWN])

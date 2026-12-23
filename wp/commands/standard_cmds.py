"""A maneuver everybody has (package 83 E): one press, one undo. In combat it spends its actions, moves the iteration
and counts as an attack; the roll is written by the window from the sheet of before the press."""
from dataclasses import replace

from wp.commands import status_cmds
from wp.commands.action_cmds import pay_press
from wp.commands.base import CommandError, command, commit
from wp.model import iterative as itv
from wp.model import standard as std


@command
def use_standard(ch, mid="", record=""):
    """Press the maneuver mid; record = the attack of the armed thing it is made with, "" = without a weapon."""
    n = std.actions(mid)
    if n is None:
        raise CommandError("no maneuver %r" % (mid,), "no_maneuver", values=(mid,))
    used = next((r for r in std.armed(ch) if r.rid == record), None) if record else None
    if record and used is None:
        raise CommandError("no attack record %r" % (record,), "no_attack_record", values=(record,))
    info = {"iterative": itv.penalty(ch, used), "count": ch.iterative_count, "number": std.number(ch, mid, used)}
    new, info = pay_press(ch, n, info)
    if ch.in_combat:
        new = status_cmds.after_attack(replace(new, iterative_count=ch.iterative_count + 1))
        info["count"] = ch.iterative_count + 1
    return commit(new, "use_standard", "standard maneuver %s" % mid, info)

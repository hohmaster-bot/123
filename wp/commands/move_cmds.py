"""The button "Movement" and the hand correction of its counter (package 87A M1-M2; model/movement.py)."""
from dataclasses import replace

from wp.commands.action_cmds import pay_press, preset_cost
from wp.commands.base import CommandError, command, commit
from wp.model import movement as mvt


@command
def move(ch):
    """One movement: its actions (in combat), the counter, the statuses that end by it. A step of 5 feet is none."""
    gone = mvt.ending(ch)
    new, info = pay_press(ch, preset_cost("move", ch), {})
    new = mvt.moved(new)
    if gone:
        info["ended"] = ", ".join(gone)
    info["moves"] = new.moves_round
    return commit(new, "move", "movement, %d in this round" % new.moves_round, info)


@command
def set_moves(ch, n=0):
    """The movements of this round by hand: no action is spent, no status ends."""
    n = int(n)
    if n < 0:
        raise CommandError("the movements cannot be negative", "out_of_range", values=(n, 0, None), min=0)
    if not ch.in_combat:
        raise CommandError("no combat is active", "no_combat_active")
    return commit(replace(ch, moves_round=n), "set_moves", "movements %d -> %d" % (ch.moves_round, n))

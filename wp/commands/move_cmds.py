"""The button "Movement" and the hand correction of its counter (package 87A M1-M2; model/movement.py)."""
from dataclasses import replace

from wp.commands.action_cmds import pay_press, preset_cost
from wp.commands.base import REGISTRY, CommandError, command, commit
from wp.model import movement as mvt
from wp.model import moving as mv


@command
def move(ch, way=mv.PLAIN, name="", note=""):
    """One way of moving (rules_data/moves.json): its actions (in combat), one movement when it counts as one, whatever its
    price, and the status it puts on until the next round. name, note = the words of the window for the log and the status."""
    w = mv.way(way)
    if w is None:
        raise CommandError("no way of moving %r" % (way,), "no_way_of_moving", values=(way,))
    gone = mvt.ending(ch) if w.moves else ()
    new, info = pay_press(ch, preset_cost(w.cost, ch) if w.cost else 0, {})
    new = mvt.moved(new) if w.moves else new
    st = mv.status(w, name, note) if ch.in_combat else None
    if st is not None:                 # pressed again: the same status anew
        new = replace(new, statuses=tuple(s for s in new.statuses if s.source != st.source))
        new = REGISTRY["add_status"](new, status=st, active=True).state
        info["status"] = st.name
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

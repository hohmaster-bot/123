"""Package 73 (L2): the number the player rolled for a one-time part with dice ("heals 1d8"). The program rolls nothing:
the command left a note that waits for the number (wp/commands/changes.TYPED); the Session asks the window at once
(session.ask_typed(note) -> the number or None) and runs the note in the SAME undo step, so one undo takes back the use
and the number. No answer (quiet mode, a closed dialog): the note stays among the reminders with its button.
"""
from wp.commands import changes
from wp.commands import CommandError
from wp.commands import dispatch as character_dispatch
from wp.commands import journal


def waiting(before, after):
    """The notes this command left for a typed number."""
    old = {n.nid for n in before.trigger_notes}
    return tuple(n for n in after.trigger_notes if n.nid not in old and not n.handled and n.action == changes.TYPED
                 and n.tid == changes.TID)


def ask(session, before, info):
    if session.ask_typed is None:
        return info
    from wp.app import files
    for note in waiting(before, session.character):
        n = session.ask_typed(note)
        if n is None:
            continue
        try:
            with journal.stamped(files.stamp(session.clock())):
                done = character_dispatch(session.character, "run_trigger_action", nid=note.nid, typed=int(n))
        except CommandError:
            continue                       # it cannot run now: the note stays a reminder
        session.character = done.state
        for k, v in done.info.items():
            info[k] = tuple(info.get(k, ())) + tuple(v) if k in ("warnings", "reminders") else v
    return info

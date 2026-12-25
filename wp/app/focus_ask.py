"""Package 87C: HP were lost while a status hangs that needs concentration (Status.concentration, the hymn of an order). The
command says (name, DC) of each (wp/commands/hit_cmds.py); here the Session asks the window: session.ask_focus(name, dc) ->
True = the concentration broke: the status goes in the SAME undo step. No window, no answer: only the reminder stays."""
from wp.commands import dispatch as character_dispatch
from wp.commands import journal


def ask(session, info):
    from wp.app import files
    hard = info.get("concentration", ())
    if not hard:
        return info
    info["reminders"] = tuple(info.get("reminders", ())) + tuple(("reminder.concentration", (name, dc)) for name, dc in hard)
    if session.ask_focus is None:
        return info
    for name, dc in hard:
        if not session.ask_focus(name, dc):
            continue
        for sid in [s.sid for s in session.character.statuses if s.name == name and s.active and s.concentration > 0]:
            with journal.stamped(files.stamp(session.clock())):
                session.character = character_dispatch(session.character, "remove_status", sid=sid).state
    return info

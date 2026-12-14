"""Package 64 (owner 2026-12-15, Q453): the question at the moment HP drop below 0 (RULES/resources.md "Statuses at hp
< 0"). The command (commands/base.dispatch) already set dying and put NEGATIVE_ASK and the warning
negative_state_default into its info; here the Session asks the window (session.ask_negative_state() -> "dying" /
"resting" / anything else = no answer):
- dying: the warning goes (the player chose);
- resting: set_negative_state runs on the new state in the SAME undo step (one undo takes back the drop and the
  choice; the journal gets both lines);
- no answer (quiet mode, a closed dialog, no window): dying stays with the warning.
"""
from wp.commands import dispatch as character_dispatch
from wp.commands import journal
from wp.commands.base import NEGATIVE_ASK, NEGATIVE_DEFAULT
from wp.core import statuses as nst


def _not_default(w):
    return not (isinstance(w, tuple) and w and w[0] == NEGATIVE_DEFAULT)


def ask(session, info):
    if not info.pop(NEGATIVE_ASK, False) or session.ask_negative_state is None:
        return info
    choice = session.ask_negative_state()
    if choice not in (nst.DYING, nst.RESTING):
        return info
    info["warnings"] = tuple(w for w in info.get("warnings", ()) if _not_default(w))
    if choice != nst.DYING:
        from wp.app import files
        with journal.stamped(files.stamp(session.clock())):
            session.character = character_dispatch(session.character, "set_negative_state", state=choice).state
    info["negative_state"] = choice
    return info

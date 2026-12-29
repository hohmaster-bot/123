"""Where the temporary HP a spell rolled go (queue task 40): to the status the cast has just started (they end with it), else to the
number typed by hand, as before. Qt-free. mark = the step of the undo the number belongs to (session.into_step)."""
from contextlib import contextmanager

from wp.app import spell_throws as spt
from wp.commands import changes
from wp.commands.status_cmds import SPELL
from wp.commands.status_temp import FROM
from wp.core import effects as ef
from wp.core import temp_hp as thp

TEMP = ef.TEMP_HP


def throw_of(ch, spell):
    """The throw of the spell when it is temporary HP, else None."""
    return next((g for g in spt.groups(ch, spell)[:1] if spt.what(g) == TEMP), None) if spell is not None else None


@contextmanager
def silent(session, on=True):
    """The cast asks for the number itself (its small window, the reading of Roll20), so the command does not ask too."""
    asks = session.ask_typed
    session.ask_typed = None if on else asks
    try:
        yield
    finally:
        session.ask_typed = asks


def _status(statuses, spid):
    return next((s for s in statuses if s.active and s.source == SPELL + spid and thp.by_dice(s)), None)


def _note(ch, spid):
    st = _status(ch.statuses, spid)
    return next((n for n in reversed(ch.trigger_notes) if not n.handled and n.action == changes.TYPED and n.target == TEMP
                 and n.source == FROM + st.sid), None) if st is not None else None


def to_hero(session, spid, total, mark):
    """total = the whole number of the throw."""
    ch = session.character
    note = _note(ch, spid)
    if note is not None:
        return session.into_step(mark, "run_trigger_action", nid=note.nid, typed=max(0, int(total) - note.amount))
    return session.into_step(mark, "set_temp_hp", value=max(ch.temp_hp, int(total)))


def to_creature(session, spid, cid, total, mark):
    cr = next(c for c in session.character.creatures if c.cid == cid)
    st = _status(cr.statuses, spid)
    if st is not None:
        return session.into_step(mark, "creature_temp_hp", cid=cid, value=int(total), sid=st.sid)
    return session.into_step(mark, "creature_temp_hp", cid=cid, value=max(cr.temp_hp, int(total)))

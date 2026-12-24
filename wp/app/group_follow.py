"""One living system (package 84, RULES/weapons.md "A group follows its catalog"): the ONE place where a weapon group of
the sheet reads the player's catalog again - after every change of a group in the own catalog and when a character is
opened. Grades, picks, uses and prices stay; an unknown group stays as in the file; a shipped group is not read again by
an update of the program. No undo step of its own: the catalog is not undone, so the kept states follow it too."""
from wp.app import files
from wp.catalog import store as cs
from wp.commands import dispatch, journal

KIND = "weapon_groups"


def _entries(session, changed):
    """The catalog entries to read: the player's own ones (new or a changed copy) and the one just changed."""
    have = {e.weapon.name for e in session.character.weapons}
    return [e for e, layer in cs.merged(session.catalog(KIND))
            if e["id"] in have and (layer != cs.SHIPPED or e["id"] == changed)]


def follow(session, kind=KIND, changed=None, opened=False):
    """opened: the character was just read (no window listens yet: it only becomes unsaved)."""
    if kind != KIND or session.character is None:
        return
    entries = _entries(session, changed)
    if not entries:
        return

    def read(state):
        return dispatch(state, "follow_groups", entries=entries).state
    with journal.stamped(files.stamp(session.clock())):
        new = read(session.character)
    if new == session.character:
        return
    session.character = new
    session.map_steps(read)            # undo, redo and the combat log
    if opened:
        session.dirty_since = session.clock()
    else:
        session._changed(("all",), {})

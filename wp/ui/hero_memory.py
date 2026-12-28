"""What the screen remembers for one hero (package 94B): which page of the skills, what is unfolded, the switch of the left column. Kept
in the settings of the character (char_settings), so it is no step of the undo and goes with the file of the hero."""


def get(session, key, default=None):
    ch = session.character if session is not None else None
    return default if ch is None else ch.char_settings.get(key, default)


def put(win, key, value):
    return win.session.dispatch("set_char_setting", key=key, value=value)


def turned(win, key, one, on):
    """A list of ids: this one in it or not."""
    have = [x for x in get(win.session, key, ()) or () if x != one]
    return put(win, key, have + [one] if on else have)

"""The ways into the window of creation (package 82 B1, D2): Character > New character, the characters window and the
very first start. Kept drafts are offered first: continue one of them or begin a new one."""
from wp.app import creation_drafts as dr


def _draft(win):
    """(go on, the draft to continue or None)."""
    if not dr.drafts(win.session):
        return True, None
    from wp.ui.creation_drafts_view import StartDialog
    ask = StartDialog(win)
    win.creation_ask = ask             # tests answer it
    if win.quiet:
        return True, None
    return (True, ask.draft) if ask.exec() else (False, None)


def new_character(win):
    """The window of creation (one at a time); None when the question about drafts was closed."""
    from wp.ui.creation_window import open_creation
    if win.creation is not None:
        return open_creation(win)
    go, draft = _draft(win)
    return open_creation(win, draft) if go else None


def first_start(win):
    """No character at all: the creation window before the program window; closed without a character, the program
    starts with the demo as before."""
    from wp.ui.app import start_character
    dlg = new_character(win)
    if dlg is not None and not win.quiet:
        dlg.exec()
    if win.session.character is None:
        start_character(win)
    return dlg

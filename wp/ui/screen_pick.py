"""Which main screen the full window shows (package 94): the NEW one (layout_spec.json "screen_new", the blocks ns_*.py) or the
FORMER arrangement. The setting "screen": "" = by itself: a layout profile that was never changed gets the new screen, a changed one
stays as the player left it and a strip asks once; "new" / "old" = the player's own word (menu View, the strip). The changes of the
layout editor are kept apart (profile fields panels / panels_new), so switching loses neither.

A quiet window (the tests of the former packages) stays with the former arrangement while the setting is "": QUIET = NEW or the
environment WP_SCREEN=new turns it round."""
import json
import os

from wp.app import ui_data
from wp.ui import layout_profile as lp

NEW, OLD, AUTO = "new", "old", ""
SETTING, NEWS = "screen", "screen_new"
CLASSIC, PANELS, PANELS_NEW = "classic", "panels", "panels_new"
QUIET = os.environ.get("WP_SCREEN") or OLD


def untouched(session):
    """The player never changed the arrangement of the former screen."""
    prof, shipped = session.profile(CLASSIC), ui_data.shipped_panels(CLASSIC)
    items = lp.merge([dict(i) for i in prof.get(PANELS, ())], shipped)
    home = {i.get("id", i.get("panel")): i for i in shipped}
    return (len(items) == len(shipped) and not lp.changes(items, shipped) and not prof.get("tab_rows")
            and all(bool(i.get("visible", True)) == bool(home[i.get("id", i.get("panel"))].get("visible", True)) for i in items))


def shown(win):
    said = win.session.setting(SETTING)
    if said in (NEW, OLD):
        return said
    if win.quiet:
        return QUIET
    return NEW if untouched(win.session) else OLD


def is_new(win):
    """Is the new screen on NOW (the board of the window; Lite and the creation window have none)."""
    return getattr(getattr(win, "board", None), "screen", OLD) == NEW


def signature(win):
    """What the board is built from."""
    screen = shown(win)
    prof = win.session.profile(CLASSIC)
    return screen + json.dumps([dict(i) for i in prof.get(collection(screen), ()) or ()], sort_keys=True)


def collection(screen):
    return PANELS_NEW if screen == NEW else PANELS


def news(win):
    """Does the strip "there is a new arrangement" stand: a changed screen, not answered yet."""
    s = win.session
    return s.setting(SETTING) == AUTO and shown(win) == OLD and not win.quiet or getattr(win, "news_asked", False)


def pick(win, screen):
    """The menu View and the strip."""
    win.news_asked = False
    return win.set_setting(SETTING, screen)


def board(win):
    if shown(win) == NEW:
        from wp.ui.ns_board import NewBoard
        return NewBoard(win, win.hint)
    from wp.ui.board import Board
    return Board(win, win.hint)

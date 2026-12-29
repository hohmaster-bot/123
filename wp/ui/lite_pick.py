"""Which Lite is shown (package 96.1): the small parts at the CORNERS of the screen, the same parts along the LEFT edge, or the former
PANELS with their pages. The setting "lite_look": "" = by itself: a lite profile the player never changed gets the corners, a changed one
keeps its panels and Lite says once that there is a new look; the others = the player's word (Settings, "Lite"). The places of each are
kept apart in the profile, so switching loses none.

A quiet window (the tests of the former packages) keeps the panels while the setting is ""; the environment WP_LITE=corners turns it round."""
import os

from wp.app import lite_data as ld

CORNERS, LEFT, PANELS, AUTO = LOOKS = ("corners", "left", "panels", "")
SETTING = "lite_look"
QUIET = os.environ.get("WP_LITE") or PANELS


def shown(win):
    said = win.session.setting(SETTING)
    if said:
        return said
    if win.quiet:
        return QUIET
    return CORNERS if ld.untouched(win.session) else PANELS


def news(win):
    """Is the player told that there is another look: his own panels, nothing chosen yet."""
    return win.session.setting(SETTING) == AUTO and shown(win) == PANELS and not win.quiet


def tell_keys(win):
    """The table of the keys: the parts at the corners have no pages, one window with the tabs (wp/app/key_table.py)."""
    win.session.lite_corners = shown(win) != PANELS


def window(mode):
    """The window of the look of now; the kept one while the look is the same."""
    look, lite = shown(mode.win), mode.lite
    tell_keys(mode.win)
    if lite is not None and (lite.look == PANELS) == (look == PANELS):
        lite.look = look
        return lite
    if lite is not None:
        lite.dispose()
    if look == PANELS:
        from wp.ui.lite_window import LiteWindow
        return LiteWindow(mode)
    from wp.ui.lite_corner import CornerLite
    made = CornerLite(mode)
    made.look = look
    return made

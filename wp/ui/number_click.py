"""What a click on a sheet number opens (package 70, part D): OT -> the window "Injuries" with the OT field ready for typing
(the owner: "wherever OT is shown"); every other number -> its Sources. The hover of the number says which of the two
(wp/app/number_tips.py)."""
from wp.app.number_tips import OT
from wp.ui.sources_dialog import open_sources


def open_number(win, number):
    if win is None or win.session is None or win.session.character is None:
        return None
    if number == OT:
        from wp.ui.page_window import open_injuries
        return open_injuries(win)
    return open_sources(win, number)

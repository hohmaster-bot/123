"""The button "Miss chance 20 %" of "Now possible" (package 95R C4): the throw goes the way of all rolls; no command, nothing changes."""
from wp.app import miss_chance as mc
from wp.app import roll_read as rr
from wp.ui import roll_copy as rc


def throw(win):
    found = mc.best(win.session)
    if found is None:
        return None
    name = win.tr("miss_chance.button", n=found[0])
    text = mc.text(win.tr, found[0], rc.fmt(win.session))
    rc.put(win, text, name, rr.Press(rr.MISS, ("miss",), name=name, more=found[0]))
    return text

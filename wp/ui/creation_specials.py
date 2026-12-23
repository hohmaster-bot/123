"""The own special attacks of the creation window (package 83 C): in the full list of the tile "Feats and stances". A
row is a choice of the draft (the command add_maneuver), the same window as in the program."""
from wp.app.session import DispatchResult
from wp.i18n import i18n
from wp.ui import creation_widgets as cw
from wp.ui.special_dialog import open_special

COMMAND = "add_maneuver"


def _done():
    """The draft rebuilds itself after a command."""


def open_form(win, step=None):
    """The window of a new own special attack, or of one already written (step)."""
    session = win.session
    if step is None:
        return open_special(win, session=session, done=_done)
    made = session.result(step["key"])
    ids = tuple(made.made.get("maneuvers", ())) if made is not None and made.ok else ()
    mid = ids[0] if ids else ""
    preset = None if mid else step["params"]
    return open_special(win, mid, preset, session=session, done=_done, save=lambda params: save(win, step, params))


def save(win, step, params):
    """A written one changed in place; refused = the old one stays."""
    session = win.session
    old, step["params"] = step["params"], dict(step["params"], **params)
    session.rebuild(tell=False)
    got = session.result(step["key"])
    r = DispatchResult(got.ok, reason=got.reason, params=got.params)
    if not got.ok:
        step["params"] = old
    session.rebuild()
    return r


def block(win, lay):
    """The written ones with "change" / "remove", and the button of a new one."""
    tr, session = win.tr, win.session
    for step in session.steps(COMMAND):
        key = step["key"]
        lay.addWidget(cw.label(str(step["params"].get("name", "")), "row_label"))
        got = session.result(key)
        if got is not None and not got.ok:
            why = i18n.text_for(DispatchResult(False, reason=got.reason, params=got.params), win.lang())
            lay.addWidget(cw.label(why, "warning"))
        lay.addWidget(cw.flow(
            cw.button(tr("creation.change"), lambda s=step: open_form(win, s), focus="special_change_%d" % key),
            cw.button(tr("creation.remove"), lambda k=key: session.remove(k), focus="special_remove_%d" % key)))
    lay.addWidget(cw.flow(cw.button(tr("creation.own_special"), lambda: open_form(win), focus="own_special")))

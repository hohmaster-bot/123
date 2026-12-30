"""The scale of the interface (package 94B R2): one function gives its number to every reader.

"Auto" = the player never chose a percent: the setting ui_scale is not among the stored values (settings_reset brings it back). The
window then says which step fits its size (step), the session keeps it (session.auto_scale); only the new main screen scales itself.
The steps and the least size at 100 % are numbers of the interface: shell.json auto_scale."""
from wp.ui.shell_data import SHELL

KEY = "ui_scale"
WHOLE = 1.0


def rules():
    return SHELL["auto_scale"]


def is_auto(session):
    return KEY not in session.app.values


def number(session):
    """The scale that is shown now."""
    return float(getattr(session, "auto_scale", WHOLE) if is_auto(session) else session.setting(KEY))


def step(width, height, now=None):
    """The largest step whose window still has the least size; upwards from `now` only with some px to spare. Package 101, B5 (the owner:
    "too big on my screen"): 1920x1080 = 1.15; a window narrower than `wide` never gets more than `most_below`."""
    r, best = rules(), WHOLE
    for s in r["steps"]:
        if width < r["wide"] and s > r["most_below"]:
            continue
        spare = r["spare"] if now is not None and s > now else 0
        if width / s >= r["least"][0] + spare and height / s >= r["least"][1] + spare:
            best = max(best, s)
    return best

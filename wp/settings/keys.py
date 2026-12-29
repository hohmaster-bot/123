"""The keys of the program (package 76 A, owner: "a combination or just one key that always triggers what the player needs; he
changes them to his own"). One table for all characters: the app setting "hotkeys" = {action: key}, only what the player changed;
an action that is not in it has the key of the schema default, "" = no key.

Actions: toggle_mode, exit (work while the program runs), fold, through (while Lite is on), page:<page id>, cell:<row>:<column>
(while Lite is unfolded; both from 1; the quick access panel), menu:<menu id> (a radial menu, package 79: held = the menu),
sheet and next_creature (package 89A: the next companion; keys of the full window only), lite_rest (package 96: the window with the tabs of
Lite; only while the parts at the corners are shown). wp/app/key_table.py makes
the list for the window.
A key used twice is NOT refused (owner: a warning, never a block): the table names the other action, the first one works.
Commands: key_set, key_reset (back to the default), keys_reset."""
import re
from dataclasses import replace

from wp.commands.base import CommandError
from wp.core.frozen import FrozenDict
from wp.settings import schema as sch
from wp.settings import settings_cmds as sc
from wp.settings import store as st

SETTING = "hotkeys"
TOGGLE, EXIT, FOLD, THROUGH, SHEET, NEXT, REST = PLAIN = ("toggle_mode", "exit", "fold", "through", "sheet", "next_creature", "lite_rest")
PAGE, CELL, MENU = "page:", "cell:", "menu:"
_ACTION = re.compile(r"^(page:[A-Za-z0-9_]+|menu:[A-Za-z0-9_]+|cell:\d+:\d+)$")


def cell(row, column):
    """The action of a cell; row and column from 1."""
    return "%s%d:%d" % (CELL, row, column)


def cell_at(action):
    """(row, column) of a cell action."""
    row, column = action[len(CELL):].split(":")
    return int(row), int(column)


def own(app):
    """What the player changed."""
    return dict(app.values.get(SETTING, {}))


def default_of(action):
    return st.default_of(SETTING).get(action, "")


def key_of(app, action):
    return own(app).get(action, default_of(action))


def norm(key):
    """Shift+Ctrl+W is the same key as Ctrl+Shift+W."""
    parts = str(key).split("+")
    return "+".join(sorted(parts[:-1]) + parts[-1:])


def _save(app, mine):
    values = {k: v for k, v in app.values.items() if k != SETTING}
    if mine:
        values[SETTING] = st.freeze(mine)
    return replace(app, values=FrozenDict(values))


def without(app, action):
    """The action is as shipped again (a page that is gone leaves no key behind)."""
    return _save(app, {a: k for a, k in own(app).items() if a != action})


def _known(action):
    if action not in PLAIN and not _ACTION.match(str(action)):
        raise CommandError("no action %r" % (action,), "not_allowed", values=(action,), allowed=PLAIN)


@sc.settings_command
def key_set(app, action="", key=""):
    _known(action)
    bad = sch.check_value({"type": "hotkey"}, key)
    if bad:
        sc.refuse(bad)
    mine = dict(own(app), **{action: key})
    return sc.SettingsResult(_save(app, {a: k for a, k in mine.items() if k != default_of(a)}), {"action": action})


def unknown(app):
    """The actions of a newer version the file holds: they can only be removed (package 83 A7)."""
    return tuple(a for a in own(app) if a not in PLAIN and not _ACTION.match(a))


@sc.settings_command
def key_reset(app, action=""):
    if action not in unknown(app):
        _known(action)
    return sc.SettingsResult(without(app, action), {"action": action})


@sc.settings_command
def keys_reset(app):
    return sc.SettingsResult(_save(app, {}), {})

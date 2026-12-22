"""The table of the keys (package 76 A): every action of the program that a key starts, with its key and what is wrong with it.
Qt-free; the commands: wp/settings/keys.py; the keys of the computer: wp/ui/overlay_win.py.

actions(session) -> the actions of now in the order of the table: the modes, the pages of Lite, the cells of the quick access
panel, the radial menus, the full window. wanted(session, on, folded) -> {action: key} the keys that must work now; of two
actions on one key the first one of the table works. A menu (held) and a short action on one key are not a conflict (package
79). double(session, action) -> (the other action, does that one win), or None."""
from wp.app import lite_data as ld
from wp.app import quick_cells as qc
from wp.app import radial_data as rm
from wp.settings import keys as ky
from wp.settings.keys import CELL, EXIT, FOLD, MENU, PAGE, SHEET, THROUGH, TOGGLE, norm  # noqa: F401

MODES, PAGES, CELLS, MENUS, FULL = GROUPS = ("modes", "pages", "cells", "menus", "full")
ALWAYS = (TOGGLE, EXIT)
MODE_KEYS = (TOGGLE, FOLD, THROUGH, EXIT)


def is_menu(action):
    """A menu opens when its key is HELD, so it shares a key with a short action without a conflict (package 79)."""
    return action.startswith(MENU)


def group_of(action):
    if is_menu(action):
        return MENUS
    return PAGES if action.startswith(PAGE) else CELLS if action.startswith(CELL) else FULL if action == SHEET else MODES


def cells(session):
    """[(the action, the number of the cell from 0)] of the panel as it is now."""
    v = qc.view(session)
    return [(ky.cell(i // v["columns"] + 1, i % v["columns"] + 1), i) for i in range(v["cells"])]


def actions(session):
    return (MODE_KEYS + tuple(PAGE + p["id"] for p in ld.pages(session)) + tuple(a for a, _i in cells(session))
            + tuple(MENU + m["id"] for m in rm.menus(session)) + (SHEET,))


def key_of(session, action):
    return ky.key_of(session.app, action)


def default_of(action):
    return ky.default_of(action)


def changed(session, action):
    return key_of(session, action) != ky.default_of(action)


def index_of(session, action):
    """The number of the cell of an action; None = the panel is smaller now."""
    return dict(cells(session)).get(action)


def name(session, tr, action):
    if is_menu(action):
        m = rm.menu(session, action[len(MENU):])
        return tr("keys.menu", name=rm.menu_name(tr, m)) if m else action
    if action.startswith(PAGE):
        p = next((p for p in ld.pages(session) if PAGE + p["id"] == action), None)
        return tr("keys.page", name=ld.page_name(tr, p)) if p else action
    if action.startswith(CELL):
        row, column = ky.cell_at(action)
        i = index_of(session, action)
        held = {} if i is None else qc.view(session)["layout"][i]
        what = qc.state(session, tr, session.setting("language"), held).name if held else tr("keys.empty")
        return tr("keys.cell", row=row, n=column, what=what)
    return tr("keys." + action)


def _together(a, b):
    """Can the two work at the same time? A key of the full window and one of Lite cannot."""
    return a in ALWAYS or b in ALWAYS or (a == SHEET) == (b == SHEET)


def _first(session, among):
    """{action: key} without the ones whose key an earlier action of the same sort (short press / held menu) has."""
    out, seen = {}, set()
    for a in among:
        key = key_of(session, a)
        if key and (is_menu(a), ky.norm(key)) not in seen:
            seen.add((is_menu(a), ky.norm(key)))
            out[a] = key
    return out


def wanted(session, on, folded):
    """The keys of the computer: the modes and the exit always, the rest while Lite is on, its pages and cells only while it
    is unfolded, so folded Lite gives F2 back to the browser."""
    return _first(session, [a for a in actions(session) if a in ALWAYS or (
        on and a != SHEET and (a in MODE_KEYS or not folded))])


def double(session, action):
    key, table = key_of(session, action), actions(session)
    if not key or action not in table:
        return None
    other = next((a for a in table if a != action and _together(a, action) and is_menu(a) == is_menu(action)
                  and ky.norm(key_of(session, a) or "-") == ky.norm(key)), None)
    return None if other is None else (other, table.index(other) < table.index(action))

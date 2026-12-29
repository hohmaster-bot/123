"""The radial menus in the settings (package 79 A; the word of the program is "menu", never "ring"). Qt-free.

A menu = {"id", "name", "source", "items"}: source = one of data/radial_menus.json "sources"; items = the cells of a `list`
menu ({"kind", "id", "name"}, the kinds of wp/app/quick_cells.py), empty for the other sources. The list of the menus is the
field radial_menus of the classic layout profile and stays with the CHARACTER, like the cells of the quick panel
(wp/settings/designs.py OWN_FIELDS); without the field the shipped menus. The keys are in the one key table of the program:
action "menu:<id>" (wp/settings/keys.py).

Commands: menu_add, menu_rename, menu_source, menu_move, menu_items, menu_delete (its key goes too), menu_repeat (the middle holds what was pressed last), menus_reset (the shipped
menus and their keys again), menus_add_shipped (only the missing shipped ones)."""
import io
import json
import os
from dataclasses import replace

from wp.commands.base import CommandError
from wp.settings import keys as ky
from wp.settings import settings_cmds as sc
from wp.settings import store as st

FIELD, MODE = "radial_menus", "classic"
OFF, SCROLL = "radial_outer_off", "radial_outer_scroll"       # package 84: the outer circle
NEW = "menu_%d"


def load(path=os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "radial_menus.json")):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


DATA = load()
TIMES = DATA["times"]
PAGE_ITEMS = DATA["page_items"]
LATE_KEYS = tuple(DATA["late_keys"])     # package 81: a standard key that came later never takes a used one
SOURCES = tuple(DATA["sources"])
LIST = SOURCES[0]
SHIPPED = tuple(DATA["menus"])
SHIPPED_IDS = tuple(m["id"] for m in SHIPPED)
KNOWN = "radial_known"                  # package 96: the shipped wheels this list has seen; one deleted by the player stays away
FORMER = tuple(DATA["former"])          # those of the time before that field


def _item(raw):
    """A cell; what a newer version added to it stays (package 83 A7)."""
    c = dict(raw) if hasattr(raw, "keys") else {}
    if not c.get("kind") or not c.get("id"):
        return None
    return dict(c, **{k: str(c.get(k) or "") for k in ("kind", "id", "name")})


def _menu(raw):
    """A menu as the program reads it; None for a record that is not one. A source of a newer version and extra fields are
    kept (package 83 A7: shown as unknown, never lost)."""
    m = dict(raw) if hasattr(raw, "keys") else {}
    if not m.get("id") or not m.get("source"):
        return None
    items = [x for x in map(_item, m.get("items") or ()) if x]
    return dict(m, id=str(m["id"]), name=str(m.get("name") or ""), source=str(m["source"]), items=items)


def kept(profile):
    """The menus of a classic layout profile; without the field: the shipped ones."""
    saved = (profile or {}).get(FIELD)
    if saved is None:
        return [x for x in map(_menu, SHIPPED) if x]
    known = (profile or {}).get(KNOWN) or FORMER
    rows = [x for x in map(_menu, saved) if x]
    have = {m["id"] for m in rows} | set(known)
    return rows + [x for x in map(_menu, SHIPPED) if x and x["id"] not in have]      # a wheel the program got later comes by itself, once


def _now(app):
    return kept(st.profile(app, MODE))


def _find(rows, mid):
    m = next((m for m in rows if m["id"] == mid), None)
    if m is None:
        raise CommandError("no menu %r" % (mid,), "not_found", values=("menus", mid))
    return m


def _save(app, rows, **info):
    prof = dict(st.profile(app, MODE), **{FIELD: rows, KNOWN: list(SHIPPED_IDS)})
    return sc.SettingsResult(sc._with_profile(app, MODE, st.freeze(prof)), info)


def _source(source):
    if source not in SOURCES:
        raise CommandError("no menu source %r" % (source,), "not_allowed", values=(source,), allowed=SOURCES)
    return source


@sc.settings_command
def menu_add(app, name="", source=LIST):
    """A new empty menu. Its id comes from a counter of the program: the key of a menu belongs to one menu only."""
    rows, n = _now(app), app.counter + 1
    mid = NEW % n
    rows.append({"id": mid, "name": str(name).strip(), "source": _source(source), "items": []})
    return _save(replace(app, counter=n), rows, id=mid)


@sc.settings_command
def menu_rename(app, mid="", name=""):
    """"" = the name of the program again (a shipped menu)."""
    rows = _now(app)
    _find(rows, mid)["name"] = str(name).strip()
    return _save(app, rows, id=mid)


@sc.settings_command
def menu_source(app, mid="", source=LIST):
    rows = _now(app)
    _find(rows, mid)["source"] = _source(source)
    return _save(app, rows, id=mid)


@sc.settings_command
def menu_move(app, mid="", step=0):
    """Some places up (below 0) or down."""
    rows = _now(app)
    m = _find(rows, mid)
    at = rows.index(m)
    rows.insert(max(0, min(len(rows) - 1, at + int(step))), rows.pop(at))
    return _save(app, rows, id=mid)


@sc.settings_command
def menu_items(app, mid="", items=()):
    """The cells of a list menu, in their order."""
    rows = _now(app)
    _find(rows, mid)["items"] = [x for x in map(_item, items) if x]
    return _save(app, rows, id=mid)


@sc.settings_command
def menu_delete(app, mid=""):
    rows = _now(app)
    rows.remove(_find(rows, mid))
    return _save(ky.without(app, ky.MENU + mid), rows, id=mid)


def outer_off(profile):
    """((key, name), ...) of the cells taken out of the outer circles."""
    return tuple((str(d.get("key")), str(d.get("name") or d.get("key"))) for d in (profile or {}).get(OFF) or ()
                 if hasattr(d, "get") and d.get("key"))


def outer_scroll(profile):
    return bool((profile or {}).get(SCROLL))


def _set_profile(app, **fields):
    prof = dict(st.profile(app, MODE), **fields)
    return sc.SettingsResult(sc._with_profile(app, MODE, st.freeze(prof)), {})


@sc.settings_command
def menu_outer_off(app, key="", name=""):
    """A cell goes from the outer circles (for every weapon)."""
    rows = [{"key": k, "name": n} for k, n in outer_off(st.profile(app, MODE)) if k != key]
    return _set_profile(app, **{OFF: rows + [{"key": str(key), "name": str(name)}]})


@sc.settings_command
def menu_outer_back(app, key=""):
    rows = [{"key": k, "name": n} for k, n in outer_off(st.profile(app, MODE)) if k != key]
    return _set_profile(app, **{OFF: rows})


@sc.settings_command
def menu_outer_scroll(app, on=False):
    return _set_profile(app, **{SCROLL: bool(on)})


def repeats(m):
    """Package 87A: does the middle of this menu hold what was pressed last? The attacks: unless switched off."""
    return bool(m.get("repeat", m["source"] == "attacks"))


@sc.settings_command
def menu_repeat(app, mid="", on=False):
    rows = _now(app)
    _find(rows, mid)["repeat"] = bool(on)
    return _save(app, rows, id=mid)


def missing(rows):
    """The shipped menus the list has not (package 81)."""
    have = {m["id"] for m in rows}
    return [x for x in map(_menu, SHIPPED) if x["id"] not in have]


@sc.settings_command
def menus_add_shipped(app):
    """The shipped menus this character has not, added after its own; nothing else changes (package 81). A key another
    menu has stays with that menu (wp/app/key_table.py key_of)."""
    rows = _now(app)
    new = missing(rows)
    if not new:
        raise CommandError("every standard menu is there already", "menus_all_there")
    return _save(app, rows + new, ids=tuple(m["id"] for m in new))


@sc.settings_command
def menus_reset(app):
    """The shipped menus, their keys as shipped, the keys of the own menus of this character gone."""
    for m in _now(app) + list(SHIPPED):
        app = ky.without(app, ky.MENU + m["id"])
    prof = {k: v for k, v in st.profile(app, MODE).items() if k not in (FIELD, KNOWN)}
    return sc.SettingsResult(sc._with_profile(app, MODE, st.freeze(prof)), {})

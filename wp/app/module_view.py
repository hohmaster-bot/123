"""Whose things the lists show (package 86 F4, [OWNER]): first only those of the present rule set and the common
ones (an entry without a module). One choice for the whole program, kept until it closes; a change of the rule set
sets it again. Nothing is removed from the character: this is only what the lists offer. Qt-free.

choice(mid) -> HERE (the start), ALL or a module id; put(mid, choice); shows(entry, mid) -> bool;
listed(session, entries) -> the entries a chooser offers; options(tr, mid) -> ((id, words), ...) of the chooser.
"Classic" counts as common: it is the base every rule set stands on (the spells and statuses of the SRD carry its
name; open question of package 86).
"""
from wp.catalog import catalog_filters as cf

HERE, ALL = "*here", ""
COMMON = (None, "", "core", "classic")
_kept = {}                              # {"mid": rule set of the choice, "choice": ...}


def mid_of(session):
    draft = getattr(session, "draft", None)
    if draft:
        return draft["rules"]
    ch = session.character
    return ch.mechanics.mid if ch is not None else "classic"


def reset():
    _kept.clear()


def choice(mid):
    if _kept.get("mid") != mid:
        _kept.clear()
        _kept["mid"] = mid
    return _kept.get("choice", HERE)


def put(mid, value):
    choice(mid)
    _kept["choice"] = value


def shows(entry, mid, value=None):
    value = choice(mid) if value is None else value
    module = entry.get("module")
    if value == ALL:
        return True
    if value == HERE:
        return module in COMMON or module == mid
    return module == value


def listed(session, entries):
    mid = mid_of(session)
    value = choice(mid)
    return [e for e in entries if shows(e, mid, value) and not e.get("replaced_by")]     # package 87B: one thing, one entry


def name(tr, module):
    key = "catalog_module." + module
    return tr(key) if tr(key) != key else cf.MODULE_NAMES.get(module, module)


def options(tr, mid):
    return ((HERE, tr("module_view.here", name=name(tr, mid))), (ALL, tr("module_view.all"))) + tuple(
        (m, name(tr, m)) for m in cf.MODULES)

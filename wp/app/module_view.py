"""Whose things the lists show (package 86 F4, [OWNER]): first only those of the present rule set and the common
ones (an entry without a module). One choice for the whole program, kept until it closes; a change of the rule set
sets it again. Nothing is removed from the character: this is only what the lists offer. Qt-free.

choice(mid) -> HERE (the start), ALL or a module id; put(mid, choice); shows(entry, mid) -> bool;
listed(session, entries) -> the entries a chooser offers; options(tr, mid) -> ((id, words), ...) of the chooser.
Package 87C (RULES/modules.md "What the catalog shows"): the rule set may say for a kind that only its own things are seen
(mechanics.json "seen": {"armor_shields": "own"}), and an entry of a module may stand instead of a common one ("instead_of": id):
where the module is shown, the common one is not. ALL and a chosen module show everything of theirs.
"Classic" counts as common: it is the base every rule set stands on (the spells and statuses of the SRD carry its
name; open question of package 86).
"""
from functools import lru_cache

from wp.catalog import catalog_filters as cf
from wp.catalog import store

HERE, ALL = "*here", ""
COMMON = (None, "", "core", "classic")
OWN = "own"                             # the other word is "base_and_own", the default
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


@lru_cache(maxsize=None)
def hidden(mid, kind):
    """The shipped common entries the rule set does not show by default: all of them (its catalog is "own"), or the ones a
    thing of its own stands instead of. An entry the player made himself is never hidden."""
    if not kind:
        return frozenset()
    rows = store.load_shipped(kind).entries
    if own_only(mid, kind):
        return frozenset(e["id"] for e in rows if e.get("module") in COMMON)
    return frozenset(e["instead_of"] for e in rows if e.get("instead_of") and e.get("module") == mid)


def own_only(mid, kind):
    rules = next((e for e in store.load_shipped("mechanics").entries if e["id"] == mid), {})
    return (rules.get("seen") or {}).get(kind) == OWN


def shows(entry, mid, value=None, kind=""):
    value = choice(mid) if value is None else value
    module = entry.get("module")
    if value == ALL:
        return True
    if value == HERE:
        return module == mid or module in COMMON and entry.get("id") not in hidden(mid, kind)
    return module == value


def listed(session, entries, kind=""):
    mid = mid_of(session)
    value = choice(mid)
    return [e for e in entries if shows(e, mid, value, kind) and not e.get("replaced_by")]     # package 87B: one thing, one entry


def name(tr, module):
    key = "catalog_module." + module
    return tr(key) if tr(key) != key else cf.MODULE_NAMES.get(module, module)


def options(tr, mid):
    return ((HERE, tr("module_view.here", name=name(tr, mid))), (ALL, tr("module_view.all"))) + tuple(
        (m, name(tr, m)) for m in cf.MODULES)

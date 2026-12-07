"""The filters of the catalog tabs and the game module list (package 46 P3 / P4; data:
wp/catalog/data/catalog_filters.json, wp/catalog/data/modules.json).

of(kind) gives the filters of a tab: ({"field", "type", "values", "fields"}, ...): the kind's own ones, "default" for a
kind not listed, "all" for the All tab (kind ""), "packs" for the Ready packs tab. A choice filter keeps the entries
whose field holds the chosen value (a list field: has it); a range filter (from, to) keeps the entries whose largest
number among its fields lies in the range (an open end: None). An entry without the field is never found by a chosen
value (owner, package 46 P4: an entry without a module is NOT found by the module filter; All still shows it).
MODULES: the module ids, in data order (a new module is one more line of modules.json).
"""
import io
import json
import os

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
CHOICE, RANGE = "choice", "range"
MODULE_LIST = "modules"                # "values": "modules" = the choices are the module list, not the values found


def _load(name):
    with io.open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


DECL = _load("catalog_filters.json")
MODULES = tuple(m["id"] for m in _load("modules.json")["modules"])
MODULE_NAMES = {m["id"]: m.get("name", m["id"]) for m in _load("modules.json")["modules"]}


def of(kind):
    """The filters of the tab of a kind ("" = the All tab, "packs" = the Ready packs tab)."""
    if not kind:
        out = DECL.get("all", ())
    elif kind == "packs":
        out = DECL.get("packs", ())
    else:
        out = DECL.get("kinds", {}).get(kind, DECL.get("default", ()))
    return tuple(dict(f) for f in out)


def _values(entry, field):
    v = entry.get(field)
    if v is None or v == "":
        return ()
    return tuple(str(x) for x in v) if isinstance(v, (list, tuple)) else (str(v),)


def number(entry, fields):
    """The largest whole number among the fields of an entry (None: the entry has none of them)."""
    nums = []
    for f in fields:
        try:
            nums.append(int(entry[f]))
        except (KeyError, TypeError, ValueError):
            continue
    return max(nums) if nums else None


def _sort_key(v):
    return (0, int(v), "") if v.lstrip("-").isdigit() else (1, 0, v.casefold())


def found(rows, flt):
    """The values a filter offers: the module list, the values found in the rows, or the numbers found (a range)."""
    if flt.get("values") == MODULE_LIST:
        return MODULES
    if flt.get("type") == RANGE:
        return tuple(str(n) for n in sorted({number(r.entry, flt.get("fields", (flt["field"],))) for r in rows}
                                            - {None}))
    return tuple(sorted({v for r in rows for v in _values(r.entry, flt["field"])}, key=_sort_key))


def keeps(entry, flt, chosen):
    """True when the entry passes one filter with its chosen value (choice: a str; range: (from, to))."""
    if flt.get("type") == RANGE:
        lo, hi = chosen
        n = number(entry, flt.get("fields", (flt["field"],)))
        return n is not None and (lo is None or n >= int(lo)) and (hi is None or n <= int(hi))
    return str(chosen) in _values(entry, flt["field"])

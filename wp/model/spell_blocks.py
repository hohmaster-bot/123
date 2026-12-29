"""The status block of a spell (package 56): the statuses it gives, as SpellStatus records. Qt-free.

from_entry(entry) -> the block of a catalog entry (unknown keys dropped: no migrations).
of(sp) -> the block of a spell of the sheet: its own one; a spell learned without one (by its name alone, or before the
    blocks existed) reads the block of the catalog spell of the same name. Read only, nothing is written to the sheet
    (package 72 C: the cast of such a spell starts its status too).
own_only(sp) -> the spell never reaches anybody but its caster (range "personal" / target "you"; the card of the spell,
    an empty one = the catalog spell of its name); False when nothing says so (package 75: then the cast asks)."""
from dataclasses import replace
from functools import lru_cache

from wp.model.class_types import SpellStatus

REACH = ("range", "target", "area")
PERSONAL, YOU, OTHERS = "personal", "you", "touch"     # the words of the OGL spell cards ("personal or touch")
FLAGS = ("keep_on_long_rest",)        # package 63: the yes / no fields of a row (the rest are texts)


def _value(key, v):
    if key in FLAGS:
        return v is True or str(v).strip().lower() in ("true", "1", "yes")
    return str(v)


def from_entry(entry):
    keys = set(SpellStatus.__dataclass_fields__)
    return tuple(SpellStatus(**{k: _value(k, v) for k, v in dict(d).items() if k in keys})
                 for d in entry.get("status_block", ()) or ())


@lru_cache(maxsize=1)
def _shipped():
    from wp.catalog import store as cs
    return {str(e["name"]).strip().lower(): (from_entry(e), _reach(e.get)) for e in cs.load_shipped("spells").entries
            if e.get("status_block")}


def _reach(get):
    return tuple(str(get(k) or "").strip().lower() for k in REACH)


def of(sp):
    shipped = _shipped().get(sp.name.strip().lower(), ((), None))[0]
    if not sp.status_block or any(r.pick for r in shipped) and not any(r.status for r in sp.status_block):     # Resist Energy learned before
        return shipped
    learned = {(r.name, r.text): r.status for r in shipped if r.status}      # package 95R: the numbers a shipped row of words has got since
    return tuple(replace(r, status=learned[(r.name, r.text)]) if not r.status and (r.name, r.text) in learned else r for r in sp.status_block)


def own_only(sp):
    where = _reach(sp.get if isinstance(sp, dict) else lambda k: getattr(sp, k, ""))
    if not any(where):
        name = sp.get("name", "") if isinstance(sp, dict) else sp.name
        where = _shipped().get(str(name).strip().lower(), ((), where))[1]
    reach, target, _area = where
    return target == YOU or (reach.startswith(PERSONAL) and OTHERS not in reach)

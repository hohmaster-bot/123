"""The status block of a spell (package 56): the statuses it gives, as SpellStatus records. Qt-free.

from_entry(entry) -> the block of a catalog entry (unknown keys dropped: no migrations).
of(sp) -> the block of a spell of the sheet: its own one; a spell learned without one (by its name alone, or before the
    blocks existed) reads the block of the catalog spell of the same name. Read only, nothing is written to the sheet
    (package 72 C: the cast of such a spell starts its status too)."""
from functools import lru_cache

from wp.model.class_types import SpellStatus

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
    return {str(e["name"]).strip().lower(): from_entry(e) for e in cs.load_shipped("spells").entries
            if e.get("status_block")}


def of(sp):
    return tuple(sp.status_block) or _shipped().get(sp.name.strip().lower(), ())

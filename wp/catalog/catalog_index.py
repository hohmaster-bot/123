"""The catalog index over every kind (package 39, owner decisions 2, 3; D38; RULES/catalog.md "Sources and filters").

Read only. rows(layers) lists the merged entries of one kind with their SOURCE label: a shipped entry (and its user
override) keeps the label of its shipped file, a user-only entry has the label of the user file. index(all_layers,
source, kind) gives the two filters of the catalog window, which work together:
- sources: every label found in the loaded files (built from the files, never a hand-kept list), "" = All;
- types: every catalog kind, "" = All;
plus the rows that pass both filters (and an optional text search on the name / id) and the load warnings: an entry
whose own module tag disagrees with the label of its file (a warning, never a refusal).
Package 42 P5: field filters of a kind: fields = {field: value} keeps the rows whose field equals the value (a list
field: holds it); "field_values" gives the values each filter of the chosen kind offers (in the rows of the source and
type filters). Package 46 P3: the filters of each tab are data (wp/catalog/catalog_filters.py: choice or range, the
module list); a range filter takes (from, to). Package 46 P2: the text search finds the Russian and the English names
(name, name_en, name_i18n), case-insensitive, as a part of the name (and the id); it works with every other filter.
"""
import os
from collections import namedtuple

from wp.catalog import catalog_filters as cf
from wp.catalog import store as cs

ALL = ""
Row = namedtuple("Row", "id name kind source layer entry")
Label = namedtuple("Label", "id name name_i18n")


def _name(e):
    return str(e.get("name") or e.get("title") or "")


def entry_source(layers, eid, layer):
    """The label id of a merged entry: its shipped file's for shipped / override, the user file's for user-only."""
    if layer in (cs.SHIPPED, cs.OVERRIDE) and layers.shipped is not None:
        return layers.shipped.label_id(eid)
    return layers.user.label_id(eid)       # package 40 P5: the label of the user file the entry is in


def rows(layers):
    return tuple(Row(e["id"], _name(e), layers.kind, entry_source(layers, e["id"], layer), layer, e)
                 for e, layer in cs.merged(layers))


def _user_file(cat):
    """A user file counts once it exists on disk or holds entries (the implicit empty one adds no label)."""
    return bool(cat.entries) or bool(cat.path and os.path.exists(cat.path))


def labels(all_layers):
    """Every label of the loaded files, each id once: the shipped files (kind order, file order), then the user
    files."""
    seen, out = set(), []
    files = [ly.shipped for ly in all_layers.values() if ly.shipped is not None]
    # package 85: the labels of the module files beside one file come after those of the main files
    shipped = [lb for c in files for lb in ((c.source,) if c.source else c.all_labels())]
    shipped += [lb for c in files for lb in c.all_labels()]
    user = [lb for ly in all_layers.values() if ly.user.labels or _user_file(ly.user) for lb in ly.user.all_labels()]
    for lb in shipped + user:
        lid = str(lb.get("id", ""))
        if lid and lid not in seen:
            seen.add(lid)
            out.append(Label(lid, str(lb.get("name", "")), dict(lb.get("name_i18n") or {})))
    return tuple(out)


def warnings(all_rows):
    """(kind, id, module tag, file label) of every entry whose module tag is not its file label."""
    return tuple((r.kind, r.id, str(r.entry["module"]), r.source) for r in all_rows
                 if r.entry.get("module") and str(r.entry["module"]) != r.source)


def names(r):
    """Every name of a row the search looks in: the id, name, name_en and the name_i18n texts (package 46 P2)."""
    e = r.entry
    return (r.id, r.name, str(e.get("name_en") or "")) + tuple(str(v) for v in dict(e.get("name_i18n") or {}).values())


def found_by(r, text):
    t = (text or "").strip().casefold()
    return not t or any(t in n.casefold() for n in names(r))


def field_values(all_rows, field):
    """The values of a choice field found in the rows (numbers in number order)."""
    return cf.found(all_rows, {"field": field, "type": cf.CHOICE})


def _chosen(v):
    if isinstance(v, (tuple, list)):
        return None if all(x in (None, ALL) for x in v) else tuple(None if x in (None, ALL) else x for x in v)
    return None if v in (None, ALL) else str(v)


def filtered(all_rows, source=ALL, kind=ALL, text="", fields=None, decl=()):
    """decl: the filters of the tab (cf.of); a field chosen without a declaration is a choice."""
    by = {f["field"]: f for f in decl}
    want = {f: c for f, c in ((f, _chosen(v)) for f, v in dict(fields or {}).items()) if c is not None}
    return tuple(r for r in all_rows if (source == ALL or r.source == source) and (kind == ALL or r.kind == kind)
                 and found_by(r, text)
                 and all(cf.keeps(r.entry, by.get(f, {"field": f, "type": cf.CHOICE}), c) for f, c in want.items()))


def index(all_layers, source=ALL, kind=ALL, text="", fields=None):
    """{"sources": labels, "types": kinds, "rows": the rows of every filter, "total": every row, "warnings",
    "filters": the filters of the tab of the kind (package 46 P3), "field_values": {field: the values it offers}}."""
    every = tuple(r for layers in all_layers.values() for r in rows(layers))
    decl = cf.of(kind)
    base = filtered(every, source, kind, text)
    return {"sources": labels(all_layers), "types": tuple(all_layers),
            "rows": filtered(base, fields=fields, decl=decl) if fields else base, "total": len(every),
            "warnings": warnings(every), "filters": decl,
            "field_values": {f["field"]: cf.found(base, f) for f in decl}}

"""Whole user catalog files (package 41 P3, owner decision 1; RULES/catalog.md "Editing the catalog").

user_files(session, kind) -> ((label id, label name, path), ...): the user files of a kind (<kind>.json when it
    exists or holds entries, then every <kind>__<name>.json).
file_of(session, kind, label) -> the path of the user file with that label, or "".
export_file(session, kind, label, dest): the user file of that label copied to dest as it is.
import_file(session, src): a catalog file becomes a NEW user file of its kind (<kind>__<its label>.json, a free
    name); an entry id already present in the loaded catalogs is renamed (<id>_<n>, never asked) and listed in the
    result (info "renamed": ((old, new), ...)); the shipped files never change.
Results are like Session.dispatch results (ok, reason, params, info).
"""
import os
from collections import namedtuple
from dataclasses import replace

from wp.catalog import store as cs
from wp.core.frozen import FrozenDict
from wp.model import ids

Done = namedtuple("Done", "ok reason params info")


def _folder(session):
    return os.path.join(session.user_dir, "catalogs")


def user_files(session, kind):
    user = session.catalog(kind).user
    out = []
    if user.entries and any(e["id"] not in user.entry_files for e in user.entries) or os.path.exists(user.path):
        out.append((user.label_id(), str(user.source.get("name", "")), user.path))
    out += [(p.label_id(), str(p.source.get("name", "")), p.path) for p in user.parts]
    return tuple(out)


def file_of(session, kind, label):
    return next((p for lid, _n, p in user_files(session, kind) if lid == label), "")


def _refused(reason, *values):
    return Done(False, reason, {"values": values}, {})


def export_file(session, kind, label, dest):
    path = file_of(session, kind, label)
    if not path or not os.path.exists(path):
        return _refused("not_found", kind, label)
    try:
        cat = cs.load(path)
        cs.atomic_write(dest, cs.dumps(replace(cat, path=dest)))
    except (cs.CatalogError, OSError) as e:
        return Done(False, "catalog_error", {"values": (str(e),)}, {})
    return Done(True, "", {}, {"file": dest, "entries": len(cat.entries)})


def _free_path(folder, kind, name):
    base = os.path.join(folder, kind + cs.EXTRA + (ids.slug(name) or cs.USER_LABEL))
    path, n = base + ".json", 1
    while os.path.exists(path):
        n += 1
        path = "%s_%d.json" % (base, n)
    return path


def import_file(session, src):
    try:
        cat = cs.load(src)
    except (cs.CatalogError, OSError) as e:
        return Done(False, "catalog_error", {"values": (str(e),)}, {})
    from wp.catalog import schema
    if cat.kind not in schema.KINDS:
        return _refused("unknown_kind", cat.kind)
    layers = session.catalog(cat.kind)
    taken = set(cs.taken_ids(layers)) | {e["id"] for e, _l in cs.merged(layers)}
    entries, renamed = [], []
    for e in cat.entries:
        eid = e["id"]
        if eid in taken:
            new = ids.make_id(eid, taken)
            renamed.append((eid, new))
            e = FrozenDict(dict(e, id=new))
            eid = new
        taken.add(eid)
        entries.append(e)
    label = cat.source if cat.source else FrozenDict(id=ids.slug(cat.title) or cs.USER_LABEL, name=cat.title)
    path = _free_path(_folder(session), cat.kind, str(label.get("name") or label.get("id")))
    try:
        cs.atomic_write(path, cs.dumps(replace(cat, entries=tuple(entries), source=label, path=path)))
    except (cs.CatalogError, OSError) as e:
        return Done(False, "catalog_error", {"values": (str(e),)}, {})
    session.reload_catalog(cat.kind)
    return Done(True, "", {}, {"file": path, "kind": cat.kind, "entries": len(entries), "renamed": tuple(renamed)})


def entry_code(session, kind, eid):
    """Package 62 (gear.md "Item codes / sharing"): the text code of one catalog entry (store.export_entry), "" when
    the entry is missing. The other player pastes it (import_code)."""
    from wp.app import ui_data
    entry = ui_data.catalog_entry(session, kind, eid)
    return cs.export_entry(kind, entry) if entry is not None else ""


def import_code(session, code):
    """Package 62: a pasted entry code -> a NEW user entry of the kind the code names (catalog_import_entry; the
    shipped files are never written). A broken code is the refusal catalog_error (never a raise)."""
    code = str(code or "").strip()
    try:
        kind, entry = cs.import_code(code)
    except cs.CatalogError as e:
        from wp.app.session import DispatchResult
        return DispatchResult(False, reason="catalog_error", params={"values": (str(e),)}, info={"text": str(e)})
    r = session.catalog_command(kind, "catalog_import_entry", code=code)
    if r.ok:
        r.info.update(kind=kind, name=str(entry.get("name", "")))
    return r


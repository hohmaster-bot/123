"""Catalog files (RULES/catalog.md "Catalog files", package 18, D21).

One catalog = ONE self-contained JSON file:
    {"kind": "<kind>", "format": 1, "title": "...", "counter": 0, "retired": [ids], "meta": {...},
     "entries": [{"id": ..., "name": ..., "sample": false, <fields of the kind>, <unknown fields kept>}, ...]}
Known top-level fields: kind, format, title, counter, retired, meta, entries; any other top-level field is dropped on
load. Unknown fields of an ENTRY are kept on edit and save, never interpreted. Files of later versions: ARCH/compat.md.
A tombstone entry {"id": x, "deleted": true} lives only in a user file: it hides a shipped entry.

Two layers: SHIPPED catalogs (read-only, wp/catalog/data/<kind>.json) and USER catalogs (a folder next to the
characters, catalogs/<kind>.json). A user entry with the same id wins over the shipped one ("override"). The program
never writes into the shipped folder.
Ids: made by the program from the name (transliteration); on a collision with ANY id ever used in either layer
(live, tombstoned or retired) a number from the user file's counter is added. A deleted user id is kept in "retired"
and never given again.
Saving is atomic: the text is built first, written to <path>.tmp, then os.replace; a failed save leaves the old file.
Package 39 (owner decision 2, D38): every file carries a SOURCE label {"id", "name", "name_i18n"} (top field
"source"; shipped: core / ranniag / godbound; a user file its own one, given by catalog_create; a user file without
one has the label "user"). Entries inherit the label of their file; a folder kind (data/<kind>/ one file per module)
keeps the label of every file (Catalog.entry_sources) and every label (Catalog.labels).
"""
import base64
import io
import json
import os
import re
import zlib
from dataclasses import dataclass, replace
from typing import Any, Optional, Tuple

from wp.core.frozen import FrozenDict
from wp.i18n import names
from wp.model import ids
from wp import version as app_version
from wp.storage import file_replace, newer, upgrades

FORMAT = 1
SHIPPED_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
TOP = ("kind", "format", "app", "title", "counter", "retired", "meta", "source", "entries")
USER_LABEL = "user"                    # the label of a user file that has none (package 39)
DELETED = "deleted"
SHIPPED = "shipped"
USER = "user"
OVERRIDE = "override"
CODE_PREFIX = "WFC1:"
LATER_CODE = re.compile(r"WFC(?:[2-9]|[1-9][0-9]+):")      # a code of a later format (package 80)
_replace = file_replace.replace  # patched by the atomic-save test


class CatalogError(ValueError):
    """A catalog file could not be read or written."""


@dataclass(frozen=True)
class Catalog:
    kind: str
    entries: Tuple[Any, ...] = ()      # FrozenDicts, file order
    title: str = ""
    counter: int = 0
    retired: Tuple[str, ...] = ()
    meta: Any = FrozenDict()
    path: str = ""                     # where it was loaded from / is saved to ("" = not on disk yet)
    source: Any = FrozenDict()         # the source label of the file (package 39): {"id", "name", "name_i18n"}
    entry_sources: Any = FrozenDict()  # a folder kind: entry id -> label id of its file
    labels: Tuple[Any, ...] = ()       # a folder kind: the labels of all its files (file name order)
    entry_files: Any = FrozenDict()    # package 40 P5: a user entry id -> the path of its own user file
    parts: Tuple[Any, ...] = ()        # package 40 P5: the other user files of the kind (Catalog heads, no entries)

    def label_id(self, eid=None):
        """The label id of an entry (its file's), or of the file."""
        if eid is not None and eid in self.entry_sources:
            return self.entry_sources[eid]
        return str(self.source.get("id", "")) if self.source else ""

    def all_labels(self):
        return self.labels or ((self.source,) if self.source else ())

    def ids(self):
        return tuple(e["id"] for e in self.entries)

    def find(self, eid):
        """The entry of an id; an id that was renamed (meta "moved": {old: new}, package 80) finds its new entry."""
        seen = set()
        while eid is not None and eid not in seen:
            seen.add(eid)
            got = next((e for e in self.entries if e["id"] == eid), None)
            if got is not None:
                return got
            eid = self.meta.get("moved", {}).get(eid) if self.meta else None
        return None


@dataclass(frozen=True)
class Layers:
    """The shipped catalog of a kind (or None) and the user catalog of the same kind."""
    shipped: Optional[Catalog]
    user: Catalog

    @property
    def kind(self):
        return self.user.kind


# ------------------------------------------------------------------ files

def freeze(v):
    """Read-only copy: dicts -> FrozenDict, lists -> tuples (deep)."""
    if isinstance(v, dict):
        return FrozenDict((k, freeze(x)) for k, x in v.items())
    if isinstance(v, (list, tuple)):
        return tuple(freeze(x) for x in v)
    return v


def from_data(data, path=""):
    data = upgrades.run("catalog", data)
    if newer.is_newer(data, FORMAT, TOP):          # package 80: what can be read of it; kept aside before a write
        data = dict(data, format=FORMAT)
    if not isinstance(data, dict) or data.get("format") != FORMAT or not data.get("kind"):
        raise CatalogError("not a WipeFinder catalog file (kind + format 1 needed): %s" % (path or "<text>"))
    entries = []
    for e in data.get("entries", ()):
        if not isinstance(e, dict) or not e.get("id"):
            raise CatalogError("an entry without an id in %s" % (path or data["kind"]))
        entries.append(freeze(e))
    seen = [e["id"] for e in entries]
    if len(seen) != len(set(seen)):
        raise CatalogError("duplicate entry ids in %s" % (path or data["kind"]))
    source = data.get("source")
    return Catalog(kind=str(data["kind"]), entries=tuple(entries), title=str(data.get("title", "")),
                   counter=int(data.get("counter", 0)), retired=tuple(data.get("retired", ())),
                   meta=freeze(data.get("meta", {})), path=path,
                   source=freeze(source) if isinstance(source, dict) and source.get("id") else FrozenDict())


def _plain(v):
    if isinstance(v, dict):
        return {k: _plain(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_plain(x) for x in v]
    return v


def to_data(cat):
    out = {"kind": cat.kind, "format": FORMAT, "app": app_version.VERSION, "title": cat.title, "counter": cat.counter,
           "retired": list(cat.retired), "meta": _plain(cat.meta)}
    if cat.source:
        out["source"] = _plain(cat.source)
    out["entries"] = [_plain(e) for e in cat.entries]
    return out


def dumps(cat):
    return json.dumps(to_data(cat), ensure_ascii=False, indent=1)


def loads(text, path=""):
    try:
        data = json.loads(text)
    except ValueError as e:
        raise CatalogError("catalog file is not valid JSON: %s" % e)
    return from_data(data, path)


def load(path):
    with io.open(path, encoding="utf-8") as f:
        return loads(f.read(), path)


def _worded(cat):
    """The marks of a name ({~balance.gen}) in the texts of the shipped entries -> the word of the entry's rule set."""
    if not any(MARKED in repr(e) for e in cat.entries):
        return cat
    return replace(cat, entries=tuple(freeze(names.fill_entry(e, e.get("module") or "classic")) if MARKED in repr(e)
                                      else e for e in cat.entries))


def shipped_path(kind):
    return os.path.join(SHIPPED_DIR, kind + ".json")


_SHIPPED = {}                           # {(folder, kind): (its files with their time and size, the catalog)}


def _shipped_files(kind):
    folder = os.path.join(SHIPPED_DIR, kind)
    if os.path.isdir(folder):
        return [os.path.join(folder, n) for n in sorted(os.listdir(folder)) if n.endswith(".json")]
    return [p for p in (shipped_path(kind),) + extra_paths(SHIPPED_DIR, kind) if os.path.exists(p)]


def load_shipped(kind):
    """The shipped catalog of a kind, read once while its files are the same (package 89B: the list of a quick cell read the
    statuses 237 times). The entries are read-only (freeze), so one catalog serves everybody."""
    sign = tuple((p, s.st_mtime_ns, s.st_size) for p, s in ((p, os.stat(p)) for p in _shipped_files(kind)))
    hit = _SHIPPED.get((SHIPPED_DIR, kind))
    if hit is None or hit[0] != sign:
        hit = _SHIPPED[(SHIPPED_DIR, kind)] = (sign, _read_shipped(kind))
    return hit[1]


def _read_shipped(kind):
    """The shipped catalog of a kind; package 36: a folder data/<kind>/ of one file per game module (races) is
    merged into one catalog (the entries of every module file, in file name order). Package 85: the same for one file
    with files data/<kind>__<module>.json beside it."""
    folder = os.path.join(SHIPPED_DIR, kind)
    if os.path.isdir(folder):
        return _merged_files(kind, [os.path.join(folder, n) for n in sorted(os.listdir(folder)) if n.endswith(".json")],
                             folder)
    p = shipped_path(kind)
    if not os.path.exists(p):
        return None
    base, more = _worded(load(p)), extra_paths(SHIPPED_DIR, kind)
    if not more:
        return base
    both = _merged_files(kind, more, p)        # the file keeps its meta, title and source; the others add entries
    return replace(base, entries=base.entries + both.entries, retired=base.retired + both.retired,
                   entry_sources=both.entry_sources, labels=(base.source,) + both.labels)


def _merged_files(kind, paths, path):
    data = {"kind": kind, "format": FORMAT, "title": kind, "counter": 0, "retired": [], "meta": {}, "entries": []}
    sources, labels, moved = {}, [], {}
    for name in paths:
        part = _worded(load(name))
        data["retired"] += list(part.retired)          # package 80: removed / renamed ids of the module files
        moved.update(part.meta.get("moved", {}))
        data["meta"] = {"moved": moved} if moved else {}
        data["entries"] += [_plain(e) for e in part.entries]
        labels.append(part.source)
        sources.update((e["id"], part.label_id()) for e in part.entries)
    return replace(from_data(data, path), entry_sources=FrozenDict(sources), labels=tuple(labels))


def user_path(folder, kind):
    return os.path.join(folder, kind + ".json")


MARKED = "{~"
EXTRA = "__"                           # catalogs/<kind>__<name>.json: one more user file of the kind (package 22 B9)


def extra_paths(folder, kind):
    """The other user files of a kind, in file name order (package 40 P5, owner decision 6)."""
    if not os.path.isdir(folder):
        return ()
    pre = kind + EXTRA
    return tuple(os.path.join(folder, n) for n in sorted(os.listdir(folder))
                 if n.startswith(pre) and n.endswith(".json"))


def _labelled(cat):
    return cat if cat.source else replace(cat, source=FrozenDict(id=USER_LABEL))


def load_user(folder, kind):
    """The user catalog of a kind (an empty one when the file does not exist yet). Package 40 P5 (owner decision 6):
    every user file of the kind is loaded (<kind>.json and <kind>__<name>.json), each with its own source label (a
    file without one: "user"); the entries are merged into one user layer (an id already loaded from an earlier file
    is left out), Catalog.entry_sources keeps the label of each entry, entry_files the file of each entry of the
    other files (save() writes every entry back into its own file), labels every label (file order)."""
    p = user_path(folder, kind)
    main = _labelled(_load_own(p, kind))
    extras = tuple(_labelled(_load_own(x, kind)) for x in extra_paths(folder, kind))
    if not extras:
        return main
    entries, sources, files = list(main.entries), {e["id"]: main.label_id() for e in main.entries}, {}
    for part in extras:
        for e in part.entries:
            if e["id"] in sources:
                continue
            entries.append(e)
            sources[e["id"]] = part.label_id()
            files[e["id"]] = part.path
    labels = ((main.source,) if (main.entries or os.path.exists(p)) else ()) + tuple(x.source for x in extras)
    return replace(main, entries=tuple(entries), entry_sources=FrozenDict(sources), labels=labels,
                   entry_files=FrozenDict(files), parts=tuple(replace(x, entries=()) for x in extras))


def _load_own(path, kind):
    """A user file; one that cannot be read gives an empty layer, never a crash (package 80: it is copied aside before
    anything is written over it)."""
    if os.path.exists(path):
        try:
            return load(path)
        except (OSError, ValueError, TypeError, AttributeError, KeyError, RecursionError):
            pass
    return Catalog(kind=kind, path=path)


def load_layers(kind, user_folder):
    return Layers(load_shipped(kind), load_user(user_folder, kind))


def in_shipped_folder(path):
    a = os.path.normcase(os.path.abspath(path))
    b = os.path.normcase(os.path.abspath(SHIPPED_DIR))
    return a == b or a.startswith(b + os.sep)


def _single(cat, entries):
    return replace(cat, entries=tuple(entries), entry_sources=FrozenDict(), labels=(), entry_files=FrozenDict(),
                   parts=())


def save(cat, path=None):
    """Atomic save of a USER catalog. Never into the shipped folder. Package 40 P5: a user layer of several files
    writes every entry back into its own file (an edited entry keeps its file; a new one goes to <kind>.json)."""
    path = path or cat.path
    if not path:
        raise CatalogError("no path to save the catalog to")
    if in_shipped_folder(path):
        raise CatalogError("shipped catalogs are read-only: %s" % path)
    if not cat.parts:
        text = dumps(cat)                     # the text is built before anything is written
        newer.keep_aside(path, FORMAT, TOP)
        atomic_write(path, text)
        return replace(cat, path=path)
    texts = []
    for part in cat.parts:
        if in_shipped_folder(part.path):
            raise CatalogError("shipped catalogs are read-only: %s" % part.path)
        texts.append((part.path, dumps(_single(part, [e for e in cat.entries
                                                      if cat.entry_files.get(e["id"]) == part.path]))))
    main = [e for e in cat.entries if e["id"] not in cat.entry_files]
    if main or os.path.exists(path):
        texts.append((path, dumps(_single(cat, main))))
    for p, text in texts:
        newer.keep_aside(p, FORMAT, TOP)
        atomic_write(p, text)
    return replace(cat, path=path)


def atomic_write(path, text):
    """Write text to <path>.tmp, flush, fsync, then replace <path>; a failure leaves the old file (also used by the
    settings files, package 19)."""
    tmp = path + ".tmp"
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    try:
        with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        _replace(tmp, path)
    except OSError as e:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise CatalogError("saving failed (the old file is kept): %s" % e)


# ------------------------------------------------------------------ layers

def is_tombstone(e):
    return bool(e.get(DELETED))


def merged(layers):
    """[(entry, layer)] in order: shipped entries (overridden or hidden by the user file), then user-only entries."""
    user = {e["id"]: e for e in layers.user.entries}
    out = []
    for e in (layers.shipped.entries if layers.shipped else ()):
        u = user.get(e["id"])
        if u is None:
            out.append((e, SHIPPED))
        elif not is_tombstone(u):
            out.append((u, OVERRIDE))
    shipped_ids = set(layers.shipped.ids()) if layers.shipped else set()
    out += [(e, USER) for e in layers.user.entries if e["id"] not in shipped_ids and not is_tombstone(e)]
    return out


def taken_ids(layers):
    out = set(layers.user.ids()) | set(layers.user.retired)
    if layers.shipped:
        out |= set(layers.shipped.ids()) | set(layers.shipped.retired)
    return out


def new_id(layers, name):
    """(id, new counter): the slug of the name, or slug_N with N from the counter when it was ever used."""
    base = ids.slug(name)
    taken = taken_ids(layers)
    counter = layers.user.counter
    if base not in taken:
        return base, counter
    while True:
        counter += 1
        eid = "%s_%d" % (base, counter)
        if eid not in taken:
            return eid, counter


# ------------------------------------------------------------------ entry codes

def export_entry(kind, entry, linked=()):
    """One entry as a text code for the clipboard (gear.md "Item codes / sharing"). linked (package 78): the own
    entries it names, [{"kind", "entry"}, ...]; a code without them has no "with" key."""
    data = {"kind": kind, "entry": _plain(entry), "app": app_version.VERSION}
    if linked:
        data["with"] = [{"kind": x["kind"], "entry": _plain(x["entry"])} for x in linked]
    raw = json.dumps(data, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return CODE_PREFIX + base64.urlsafe_b64encode(zlib.compress(raw)).decode("ascii")


B64 = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_")
# what a chat program puts around and inside a long text: spaces, line breaks, ``` and quotes (package 78)
NOISE = frozenset(" \t\r\n`>\"'\u00ab\u00bb\u201c\u201d\u201e\u2018\u2019\u00a0\u200b")


def find_code(text, cap):
    """The body of the code inside any text (without the prefix); cap: the longest body."""
    at = text.find(CODE_PREFIX) if isinstance(text, str) else -1
    if at < 0 and isinstance(text, str) and LATER_CODE.search(text):
        raise CatalogError("the entry code is of a newer version of WipeFinder: update the program")
    if at < 0:
        raise CatalogError("not a WipeFinder entry code")
    out, padded = [], False
    for c in text[at + len(CODE_PREFIX):]:
        if c in B64 and not padded or c == "=":
            padded = padded or c == "="
            out.append(c)
            if len(out) > cap:
                raise CatalogError("the entry code is too long")
        elif c not in NOISE:
            break
    body = "".join(out)
    return body[:len(body) - len(body) % 4]     # a word typed after the code: the stream ends before it


def import_bundle(text):
    """(kind, entry dict, linked list) from a text that holds a code made by export_entry. Review 5 F11: the code
    length and the unpacked size are limited (wp/app/data/limits.json code_max_chars / code_max_unpacked /
    code_max_linked, a bounded decompress); the data must be {"kind": text, "entry": {...}, "with": [the same]};
    every problem is a CatalogError (the command gives catalog_error)."""
    from wp.app import limits
    body = find_code(text, limits.get("code_max_chars"))
    cap = limits.get("code_max_unpacked")
    try:
        z = zlib.decompressobj()
        raw = z.decompress(base64.urlsafe_b64decode(body.encode("ascii")), cap + 1)
        if len(raw) > cap or z.unconsumed_tail:
            raise CatalogError("the entry code unpacks to more than %d bytes" % cap)
        if not z.eof:
            raise CatalogError("the entry code is cut")
        data = upgrades.run("code", json.loads(raw.decode("utf-8")))
    except (ValueError, zlib.error, RecursionError, UnicodeError) as e:
        raise CatalogError("broken entry code: %s" % e)

    def pair(d):
        if not isinstance(d, dict) or not isinstance(d.get("kind"), str) or not isinstance(d.get("entry"), dict):
            raise CatalogError("broken entry code: not {kind, entry}")
        return {"kind": d["kind"], "entry": dict(d["entry"])}

    first = pair(data)
    linked = data.get("with", [])
    if not isinstance(linked, list) or len(linked) > limits.get("code_max_linked"):
        raise CatalogError("broken entry code: the linked entries")
    return first["kind"], first["entry"], [pair(x) for x in linked]


def import_code(code):
    """(kind, entry dict) of a code: the main entry (import_bundle gives the linked ones too)."""
    kind, entry, _linked = import_bundle(code)
    return kind, entry

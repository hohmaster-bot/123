"""Ready packs (package 40 P3, owner decision 3, D39; RULES/catalog.md "Ready packs").

A pack entry (kind packs): {"id", "name", "name_en", "module", "pack_kind": "race" (later "class_level"), "entries":
["<kind>:<entry id>", ...]}. params(pack, get) gives the parameters of pack_buy / pack_add: the pack, its entries
resolved in pack order ({"kind", "entry"}; a missing reference is left out) and the catalog feats the race abilities
grant for free. get(kind, id) -> a plain entry dict or None (the Session's merged catalogs, or the shipped ones).
"""
import json

from wp.catalog import store as cs

KIND = "packs"
RACE = "race"


def plain(e):
    return json.loads(json.dumps(e))


def refs(pack):
    """((kind, id), ...) of a pack."""
    out = []
    for r in pack.get("entries", ()):
        kind, _, eid = str(r).partition(":")
        if kind and eid:
            out.append((kind, eid))
    return tuple(out)


def params(pack, get):
    entries = []
    for kind, eid in refs(pack):
        e = get(kind, eid)
        if e is not None:
            entries.append({"kind": kind, "entry": e})
    wanted = [f for x in entries if x["kind"] in ("race_abilities", "class_abilities") for f in x["entry"].get("grants_feats", ())]
    grants = [g for g in (get("feats", f) for f in dict.fromkeys(wanted)) if g is not None]
    return {"pack": plain(pack), "entries": entries, "grants": grants}


def shipped_get():
    """get(kind, id) over the shipped catalogs (tests and tools)."""
    cache = {}

    def get(kind, eid):
        if kind not in cache:
            cat = cs.load_shipped(kind)
            cache[kind] = {e["id"]: e for e in (cat.entries if cat else ())}
        e = cache[kind].get(eid)
        return plain(e) if e is not None else None
    return get


def shipped_params(pid):
    """The pack_add / pack_buy parameters of a shipped pack (tests)."""
    get = shipped_get()
    return params(get(KIND, pid), get)

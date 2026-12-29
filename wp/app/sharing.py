"""Package 78 (gear.md "Item codes / sharing"): sharing a catalog entry or an item of the sheet by a text code.

A code carries the entry and every OWN entry it names (share_links.json: a weapon group, a status of use ...), followed to
the end. A status an item names may be a status of the sheet: it travels as a catalog entry made from it. Import adds
everything to the user catalogs, or nothing: a linked entry identical to one the player already has is reused, the
links are rewritten to the new ids. A code is data of a stranger: the limits of limits.json, the schema of every
entry, the formulas; nothing is executed. Qt-free.
"""
import io
import json
import os
from dataclasses import replace

from wp.catalog import convert
from wp.catalog import schema
from wp.catalog import store as cs
from wp.commands import CommandError
from wp.core import formula as cf
from wp.core.effects import ALL

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "share_links.json")
with io.open(PATH, encoding="utf-8") as _f:
    LINKS = json.load(_f)["kinds"]

GROUPS, STATUSES, ORGS = "weapon_groups", "statuses", "organizations"
ITEM_KINDS = convert.ITEM_KINDS      # the kinds that become an item
FRIEND = "from_friend"                 # package 99: the mark of an entry that came by a code
IGNORED = ("id", "sample", "source", FRIEND)    # not the content of an entry
# the formula texts of an entry, by the list they sit in
FORMULA_ROWS = {"effects": ("value",), "effects_off": ("value",), "effects_on": ("value",), "pools": ("max", "start"),
                "actions": ("amount",), "damage_parts": ("dice_count", "flat"), "damage": ("dice_count", "flat", "times"),
                "throws": ("dice_count", "flat", "times"),
                "numbers": ("formula",), "status_block": ("rounds",)}
FORMULA_TOP = {"trainings": ("price", "limit")}


def plain(v):
    if isinstance(v, dict):
        return {k: plain(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [plain(x) for x in v]
    return v


def rewrite(kind, entry, fn):
    """A plain copy of the entry with every named id replaced by fn(target kind, id)."""
    out = plain(entry)
    for link in LINKS.get(kind, ()):
        out = _walk(out, link["field"].split("."), link, fn)
    return out


def _walk(value, path, link, fn):
    if isinstance(value, list):
        return [_walk(x, path, link, fn) for x in value]
    if not path:
        return _leaf(value, link, fn)
    if isinstance(value, dict) and path[0] in value:
        when = link.get("when", {}) if len(path) == 1 else {}
        if all(value.get(k) == v for k, v in when.items()):
            value = dict(value, **{path[0]: _walk(value[path[0]], path[1:], link, fn)})
    return value


def _leaf(value, link, fn):
    if not isinstance(value, str) or not value:
        return value
    if link["to"] == "*":
        kind, sep, eid = value.partition(":")
        return kind + sep + fn(kind, eid) if sep and eid else value
    prefix = link.get("prefix", "")
    if not value.startswith(prefix):
        return value
    return prefix + fn(link["to"], value[len(prefix):])


def _same(a, b):
    def bare(e):
        return {k: v for k, v in plain(e).items() if k not in IGNORED and v not in ("", [], {}, None)}
    return bare(a) == bare(b)


def _found(session, kind, eid):
    """(entry, layer) of a catalog id, or (None, "")."""
    if kind not in schema.KINDS:
        return None, ""
    return next(((e, layer) for e, layer in cs.merged(session.catalog(kind)) if e["id"] == eid), (None, ""))


def _sheet_status(session, ref):
    """(entry to travel or None, the id the code names) of a status of the sheet, or None when the sheet has none."""
    ch = session.character
    st = next((s for s in ch.statuses if s.sid == ref), None) if ch is not None else None
    if st is None:
        return None
    entry = convert.entry_from_status(st)
    source = st.source.partition(":")[-1] if st.source.startswith("catalog:") else ""
    shipped, layer = _found(session, STATUSES, source) if source else (None, "")
    if shipped is not None and layer == cs.SHIPPED:
        taken = convert.entry_from_status(convert.status_from_entry(shipped, st.sid))
        if _same(taken, entry):                   # an unchanged shipped status: the other player has it
            return None, source
    return dict(entry, id=ref), ref


def _org_name(ch, item):
    """The id an item code names for the brand of a thing: the catalog entry of its card, else the card's own id."""
    org = next((o for o in ch.organisations if o.oid == item.org), None)
    return "" if org is None else org.source.partition(":")[-1] or org.oid


def _sheet_org(session, ref):
    """(entry to travel or None, the id the code names): a shipped card stays by its id, an own one travels; a card
    whose catalog entry is gone is written from the character (package 84 A1)."""
    found, layer = _found(session, ORGS, ref)
    if found is not None:
        return (plain(found) if layer != cs.SHIPPED else None), ref
    ch = session.character
    org = next((o for o in ch.organisations if (o.source.partition(":")[-1] or o.oid) == ref), None) if ch else None
    if org is None:
        return None, ref
    import dataclasses
    card = plain(dataclasses.asdict(org))
    return {"id": ref, "name": org.name, "link": org.link, "text": org.text, "effects": card["effects"],
            "lines": card["lines"], "module": "ranniag", "stamp_form": org.form, "stamp_color": org.color}, ref


def linked_of(session, kind, entry, sheet=False):
    """(the entry with its links, [{"kind", "entry"}, ...] the own entries it names, the deepest first). sheet: the
    entry was made from an item of the open character, so a status name is first looked for on the sheet."""
    out, seen = [], {}

    def follow(target, ref):
        key = (target, ref)
        if key in seen:
            return seen[key]
        seen[key] = ref                            # a loop ends here
        named = _sheet_status(session, ref) if sheet and target == STATUSES else None
        if sheet and target == ORGS:
            named = _sheet_org(session, ref)
        if named is None:
            found, layer = _found(session, target, ref)
            named = (plain(found) if found is not None and layer != cs.SHIPPED else None), ref
        child, new = named
        seen[key] = new
        if child is not None:
            child = rewrite(target, child, follow)
            out.append({"kind": target, "entry": child})
        return new

    main = rewrite(kind, entry, follow)
    main.pop(FRIEND, None)                     # whose it was is said by the one who gets it
    for x in out:
        x["entry"].pop(FRIEND, None)
    return main, out


def entry_code(session, kind, eid):
    """The code of one catalog entry ("" when it is gone)."""
    from wp.app import ui_data
    entry = ui_data.catalog_entry(session, kind, eid)
    if entry is None:
        return ""
    main, linked = linked_of(session, kind, entry, sheet=False)
    return cs.export_entry(kind, main, linked)


def item_code(session, iid):
    """The code of one item of the open character ("" when it is gone)."""
    ch = session.character
    item = next((i for i in ch.items if i.iid == iid), None) if ch is not None else None
    if item is None:
        return ""
    kind, entry = convert.entry_from_item(item, _levels(session))
    brand = _org_name(ch, item)
    if brand:
        entry = dict(entry, organisation=brand)
    main, linked = linked_of(session, kind, entry, sheet=True)
    return cs.export_entry(kind, main, linked)


def _levels(session):
    from wp.catalog import weapons_catalog as wcat
    return wcat.qualification_levels(session.catalog("weapons"))


def formulas(kind, entry):
    """(field, text) of every formula of an entry."""
    for key in FORMULA_TOP.get(kind, ()):
        if isinstance(entry.get(key), str):
            yield key, entry[key]

    def walk(v):
        if isinstance(v, dict):
            for k, x in v.items():
                if k in FORMULA_ROWS and isinstance(x, list):
                    for row in x:
                        if isinstance(row, dict):
                            for f in FORMULA_ROWS[k]:
                                if isinstance(row.get(f), str):
                                    yield f, row[f]
                yield from walk(x)
        elif isinstance(v, list):
            for x in v:
                yield from walk(x)

    yield from walk(entry)


def check(session, kind, entry):
    """Refuse (CommandError) an entry whose formulas are broken or that cannot become its record."""
    from wp.storage import typecheck
    for field, text in formulas(kind, entry):
        if text.strip() and text != ALL:
            try:
                cf.validate(text)
            except cf.FormulaError as e:
                raise CommandError("bad formula: %s" % e, "bad_effect_formula", values=(field, str(e)))
    name = entry.get("name", "")
    wrong = schema.check(kind, dict(entry, id="x"))
    if wrong:
        reason, params = wrong
        raise CommandError("%s: %s" % (reason, params), reason, **params)
    try:
        if kind in convert.ITEM_KINDS:
            record = convert.entry_to_item(kind, dict(entry, id="x"), "x", _levels(session))
        elif kind == STATUSES:
            record = convert.status_from_entry(dict(entry, id="x"), "x")
        else:
            return
        bad = typecheck.record_problem(record, kind)
    except (KeyError, ValueError, TypeError, AttributeError) as e:
        bad = str(e) or e.__class__.__name__
    if bad:
        raise CommandError("bad entry %s: %s" % (name, bad), "bad_entry", values=(name,))


def _added(session, kind, entry, linked):
    """(the new layers by kind, main id, [(kind, name)] that came along); nothing is written here."""
    from wp.catalog.catalog_cmds import catalog_dispatch
    layers, mapping, added, along = {}, {}, [], []

    def layer_of(k):
        if k not in schema.KINDS:
            raise CommandError("unknown catalog kind %s" % k, "unknown_kind", values=(k,))
        if k not in layers:
            layers[k] = session.catalog(k)
        return layers[k]

    def named(target, ref):
        return mapping.get((target, ref), ref)

    def add(k, incoming, reuse):
        old = incoming.get("id")
        fields = {f: v for f, v in incoming.items() if f != "id"}
        check(session, k, fields)
        fields = rewrite(k, fields, named)
        have = None
        if reuse:
            have = next((e["id"] for e, layer in cs.merged(layer_of(k))
                         if layer != cs.SHIPPED and _same(e, fields)), None)
        if have is None:
            result = catalog_dispatch(layer_of(k), "catalog_add_entry", fields=dict(fields, **{FRIEND: True}))
            layers[k] = result.state
            have = result.info["id"]
            added.append((k, have, incoming))
            if reuse:
                along.append((k, str(fields.get("name", ""))))
        if isinstance(old, str) and old:
            mapping[(k, old)] = have
        return have

    for x in linked:
        add(x["kind"], x["entry"], reuse=True)
    main = add(kind, entry, reuse=False)
    for k, eid, incoming in added:        # a loop of links: the ids that did not exist yet when an entry was added
        fields = rewrite(k, {f: v for f, v in incoming.items() if f != "id"}, named)
        now = next(e for e, _l in cs.merged(layers[k]) if e["id"] == eid)
        changed = {f: v for f, v in fields.items() if plain(now.get(f)) != v}
        if changed:
            layers[k] = catalog_dispatch(layers[k], "catalog_edit_entry", eid=eid, **changed).state
    return layers, main, along


def import_code(session, text):
    """A pasted code -> new user entries (the shipped files are never written). The result is like Session.dispatch:
    info kind, id, name, along ((kind, name) of the linked entries that were added)."""
    from wp.app.session import DispatchResult
    try:
        kind, entry, linked = cs.import_bundle(str(text or ""))
        layers, main, along = _added(session, kind, entry, linked)
        for k, state in layers.items():
            if state is not session.catalog(k):
                cs.save(state.user)
    except cs.CatalogError as e:
        return DispatchResult(False, reason="catalog_error", params={"values": (str(e),)}, info={"text": str(e)})
    except CommandError as e:
        return DispatchResult(False, reason=e.reason, params=e.params, info={"text": str(e)})
    except (TypeError, ValueError, KeyError, AttributeError, RecursionError, OSError) as e:    # a shape nobody expected
        return DispatchResult(False, reason="catalog_error", params={"values": (str(e),)}, info={"text": str(e)})
    for k in layers:
        session.reload_catalog(k)
    return DispatchResult(True, info={"kind": kind, "id": main, "name": str(entry.get("name", "")),
                                      "along": tuple(along)})


def read_code_file(path):
    """The text of a saved code ("" when it cannot be read or is far too long)."""
    from wp.app import limits
    cap = limits.get("code_file_chars")
    try:
        with io.open(path, encoding="utf-8", errors="replace") as f:
            text = f.read(cap + 1)
    except OSError:
        return ""
    return text if len(text) <= cap else ""


def save_code(path, code):
    """The code into a file of the player's choice; True when written."""
    try:
        cs.atomic_write(path, code + "\n")
    except OSError:
        return False
    return True


def take_statuses(session, entry):
    """The catalog statuses an item entry names (and the statuses they end into): a taken item brings them."""
    out, seen = [], set()

    def follow(target, ref):
        if target == STATUSES and ref not in seen:
            seen.add(ref)
            found, _layer = _found(session, STATUSES, ref)
            if found is not None:
                out.append(plain(found))
                rewrite(STATUSES, found, follow)
        return ref

    rewrite("items", entry, follow)
    return out


def status_commands(session, values):
    """The "add_status" commands of the catalog statuses the values name that are not on the sheet yet (inactive,
    under their catalog id, so that "use" finds them)."""
    ch, out = session.character, []
    for entry in take_statuses(session, values):
        ref = entry["id"]
        if not any(s.sid == ref or s.source == "catalog:" + ref for s in ch.statuses):
            out.append(("add_status", {"status": convert.status_from_entry(entry, ref)}))
    return out

"""What a shipped entry learned after it was taken (package 87A2 A3; ARCH/compat.md "Entries that learned something").

A character keeps a copy of every taken ability. When the entry of the catalog changes, the copy in a file of an OLDER
version gets the change while the file is read, without taking the ability again. wp/rules_data/entry_changes.json holds,
per version, every changed entry AS IT WAS SHIPPED BEFORE. Field by field: a field that is still what the old entry gave
takes the new value; a field the player changed stays his. New statuses, maneuvers ... of the entry come to the sheet;
what the player removed does not come back. Nothing here names an ability."""
import dataclasses
import io
import json
import os

from wp import version
from wp.catalog import maker_words

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rules_data", "entry_changes.json")
CATALOG = "catalog:"                   # Spell.source of a spell of the catalog
KINDS = {"class": "class_abilities", "race": "race_abilities"}       # by the head of the source of a taken ability
THINGS = ("items", "weapons", "armor_shields")       # the catalogs an Item is taken from (package 94: all three)
PARTS = ("spells", "things", "weapons", "classes")       # here a version names only the fields that changed
OWN = ("fid", "source", "cost", "brought", "choice")       # of the character, never of the entry


def _changes(app, kind="changes"):
    """{entry id: the entry as it was} for a file of the version app; the oldest one wins. A kind of
    PARTS: field by field (one version changed one field, a later one another: a file older than both gets both)."""
    with io.open(PATH, encoding="utf-8") as f:
        data = maker_words.clean_tree(json.load(f)[kind])         # package 91: the file that is read was cleaned too
    out = {}
    for since in sorted(data, key=version.key):
        if version.key(app) < version.key(since):
            for eid, old in data[since].items():
                out[eid] = {**old, **out.get(eid, {})} if kind in PARTS else out.get(eid, old)
    return out


def _merged(rec, old, new, own=()):
    """rec with every field that is still the shipped old one changed to the new one."""
    got = {}
    for f in dataclasses.fields(rec):
        was, now = getattr(old, f.name), getattr(new, f.name)
        if f.name not in own and was != now and getattr(rec, f.name) == was:
            got[f.name] = now
    return dataclasses.replace(rec, **got) if got else rec


def _made(races, feat, entry):
    """{collection: (the id field, {id: record})} of what the entry brings."""
    makers = (("statuses", "sid", races._status), ("pools", "pid", races._pool), ("quirks", "kid", races._quirk),
              ("maneuvers", "mid", races._maneuver))
    out = {}
    for coll, key, make in makers:
        rows = [make("", d, feat.source) for d in entry.get(coll, ())]
        out[coll] = (key, {getattr(r, key): r for r in rows})
    return out


def _filled(ch, feat, old, new):
    from wp.model import races
    before, after = (races.ability_feat("", dict(e, id=feat.fid), feat.source) for e in (old, new))
    brought, had = list(feat.brought), _made(races, feat, old)
    for coll, (key, rows) in _made(races, feat, new).items():
        have = {getattr(r, key) for r in getattr(ch, coll)}
        fresh = tuple(r for i, r in rows.items() if i not in have and i not in had[coll][1])
        same = tuple(_merged(r, had[coll][1][getattr(r, key)], rows[getattr(r, key)])
                     if r.source == feat.source and getattr(r, key) in had[coll][1] and getattr(r, key) in rows else r
                     for r in getattr(ch, coll))         # package 87B: a status it already has learns too
        ch = dataclasses.replace(ch, **{coll: same + fresh}) if fresh or same != getattr(ch, coll) else ch
        brought += ["%s:%s" % (coll, getattr(r, key)) for r in fresh]
    given = _feats(ch, feat, old, new)
    brought += ["feats:" + g.fid for g in given]
    feat = dataclasses.replace(_merged(feat, before, after, OWN), brought=tuple(brought))
    return dataclasses.replace(ch, feats=tuple(feat if f.fid == feat.fid else f for f in ch.feats) + given)


def _feats(ch, feat, old, new):
    """Package 87B: the free feats the entry learned to bring."""
    fresh = [x for x in new.get("grants_feats", ()) if x not in old.get("grants_feats", ())]
    if not fresh:
        return ()
    from wp.catalog import feats_catalog, store
    return feats_catalog.granted({f.fid for f in ch.feats}, fresh, store.load_shipped("feats").entries, feat.fid, feat.source)


def _rows(block):
    """A status block without its long texts: is it still the shipped one."""
    return [(r.name, r.kind, r.rounds, r.status, r.escape_dc) for r in block]


def _statuses(ch, app):
    """Queue task 40: a status of a spell or of the catalog on the sheet whose effects are still the shipped old ones gets the new."""
    changed = _changes(app, "statuses")
    if not changed or not ch.statuses:
        return ch
    from wp.catalog import store
    from wp.catalog.item_fields import effect
    now, by_name = {e["id"]: e for e in store.load_shipped("statuses").entries}, {}
    for eid, old in ((k, v) for k, v in changed.items() if k in now):
        by_name.setdefault(old["name"], []).append((tuple(effect(e) for e in old["effects"]), tuple(effect(e) for e in now[eid].get("effects", ())), now[eid]))
    out = []
    for st in ch.statuses:
        if st.source.startswith(("spell:", CATALOG)):
            for was, new, entry in by_name.get(st.name, ()):
                if st.effects == was:
                    st = dataclasses.replace(st, effects=new, kind=entry.get("kind", st.kind), name=entry.get("name", st.name))
                    break
        out.append(st)
    return dataclasses.replace(ch, statuses=tuple(out)) if tuple(out) != tuple(ch.statuses) else ch


def _spells(ch, app):
    """The spells taken from the catalog: a field that is still what the old entry gave."""
    changed = _changes(app, "spells")
    from wp.catalog import store
    from wp.model.spell_blocks import from_entry
    shipped, out = None, []
    for sp in ch.spells:
        eid = sp.source[len(CATALOG):] if sp.source.startswith(CATALOG) else ""
        if eid in changed:
            shipped = shipped or {e["id"]: e for e in store.load_shipped("spells").entries}
            now = shipped.get(eid, {})
            if "damage" in changed[eid] and not sp.damage:            # package 91: the dice of the description
                from wp.commands.catalog_take_cmds import _damage
                sp = dataclasses.replace(sp, damage=_damage(now))
            if "status_block" in changed[eid] and _rows(sp.status_block) == _rows(from_entry(changed[eid])):      # queue task 40
                sp = dataclasses.replace(sp, status_block=from_entry(now))
            sp = dataclasses.replace(sp, **{k: type(old)(now.get(k, type(old)())) for k, old in changed[eid].items() if k not in ("damage", "status_block")
                                            if getattr(sp, k) == old})
        out.append(sp)
    return dataclasses.replace(ch, spells=tuple(out)) if tuple(out) != tuple(ch.spells) else ch


def _weapons(ch, app):
    """Package 90: a weapon whose entry learned something: a field that is still what the old entry gave."""
    changed = _changes(app, "weapons")
    if not any(it.wkind in changed for it in ch.items):
        return ch
    from wp.catalog import store
    now = {e["id"]: e for e in store.load_shipped("weapons").entries}
    return dataclasses.replace(ch, items=tuple(
        dataclasses.replace(it, **{k: now[it.wkind][k] for k, old in changed[it.wkind].items() if getattr(it, k) == old})
        if it.wkind in changed and it.wkind in now else it for it in ch.items))


def _things(ch, app):
    """Package 91: a thing of the catalog whose entry learned something (the same way as a weapon)."""
    changed = _changes(app, "things")
    mine = [it.source[len(CATALOG):] for it in ch.items if it.source.startswith(CATALOG)]
    if not any(eid in changed for eid in mine):
        return ch
    from wp.catalog import store
    from wp.catalog.item_fields import decode
    now, out = {e["id"]: e for kind in THINGS for e in store.load_shipped(kind).entries}, []
    for it in ch.items:
        eid = it.source[len(CATALOG):] if it.source.startswith(CATALOG) else ""
        new = {k: decode(k, now[eid][k]) for k, old in changed[eid].items()
               if getattr(it, k) == decode(k, old)} if eid in changed and eid in now else {}
        out.append(dataclasses.replace(it, **new) if new else it)
    return dataclasses.replace(ch, items=tuple(out))


def _groups(ch, app):
    """Package 87B: a style of the catalog learned something (its own list of weapons); a thing whose entry was replaced by
    another one (`replaced_by`) is of the kind and the groups of that one: name, price and numbers stay."""
    from wp.catalog import store
    from wp.model.mastery import node_from_entry
    changed = _changes(app, "groups")
    if any(n.gid in changed for n in ch.weapons):
        now = {e["id"]: e for e in store.load_shipped("weapon_groups").entries}
        ch = dataclasses.replace(ch, weapons=tuple(
            _merged(n, node_from_entry(changed[n.gid]), node_from_entry(now[n.gid]), ("weapon", "title", "picks"))
            if n.gid in changed and n.gid in now else n for n in ch.weapons))
    if not changed or not any(it.kind == "weapon" for it in ch.items):
        return ch
    gone = {e["id"]: e for e in store.load_shipped("weapons").entries if e.get("replaced_by")}
    if not any(it.wkind in gone for it in ch.items):
        return ch
    return dataclasses.replace(ch, items=tuple(
        dataclasses.replace(it, wkind=gone[it.wkind]["wkind"], groups=tuple(gone[it.wkind]["groups"]), required_level=0,
                            qualification="") if it.wkind in gone else it for it in ch.items))


def _classes(ch, app):
    """Package 93: the record of a class whose entry learned something: a value that is still the old one changes."""
    old = _changes(app, "classes").get(ch.class_id)
    if not old or ch.class_info is None:
        return ch
    from wp.catalog import store
    from wp.commands.class_cmds import class_info
    entry = next((e for e in store.load_shipped("classes").entries if e["id"] == ch.class_id), None)
    if entry is None:
        return ch
    now = class_info(entry)
    new = {k: getattr(now, k) for k, v in old.items()
           if getattr(ch.class_info, k) == (tuple(v) if isinstance(v, (list, tuple)) else v)}
    return dataclasses.replace(ch, class_info=dataclasses.replace(ch.class_info, **new)) if new else ch


WORDS = ("text", "desc", "description", "situational", "note")
WORDED = ("feats", "statuses", "quirks", "pools", "maneuvers", "items", "weapons", "creatures", "trainings", "counters")


def _worded(node, words):
    """A record of the sheet with every sentence that is still a shipped old one, word for word, as the catalog says it now."""
    if isinstance(node, tuple):
        new = tuple(_worded(x, words) for x in node)
        return new if any(a is not b for a, b in zip(new, node)) else node
    if not dataclasses.is_dataclass(node):
        return node
    got = {}
    for f in dataclasses.fields(node):
        old = getattr(node, f.name)
        new = words.get(old, old) if f.name in WORDS and isinstance(old, str) else _worded(old, words)
        if new is not old:
            got[f.name] = new
    return dataclasses.replace(node, **got) if got else node


def _texts(ch, app):
    """Package 93 (A0 e): what is taken from the catalog speaks with the words of the catalog; words of the player stay."""
    with io.open(PATH, encoding="utf-8") as f:
        data = json.load(f)["texts"]
    for since in sorted(data, key=version.key):
        if version.key(app) < version.key(since):
            words = {maker_words.clean(k): v for k, v in data[since].items()}
            new = {c: _worded(getattr(ch, c), words) for c in WORDED if hasattr(ch, c)}
            ch = dataclasses.replace(ch, **{c: v for c, v in new.items() if v is not getattr(ch, c)})
    return ch


def fill(ch, app):
    """The character of a file written by the version app with what its abilities learned since."""
    return _texts(_filled_all(ch, app), app) if app else ch


def _filled_all(ch, app):
    ch = _classes(ch, app) if app and ch.class_info is not None else ch
    ch = _things(_weapons(_groups(ch, app), app), app) if app else ch
    ch = _statuses(_spells(ch, app) if ch.spells else ch, app) if app else ch
    changed = _changes(app) if app else {}
    if not changed:
        return ch
    from wp.catalog import store
    from wp.model.class_view import base_id
    shipped = {}
    for feat in ch.feats:
        eid = base_id(feat)
        kind = KINDS.get(feat.source.partition(":")[0]) if eid in changed else None
        if kind:
            if kind not in shipped:
                shipped[kind] = {e["id"]: e for e in store.load_shipped(kind).entries}
            if eid in shipped[kind]:
                ch = _filled(ch, feat, changed[eid], shipped[kind][eid])
    return ch

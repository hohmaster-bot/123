"""Data the Classic UI needs from the core layers it must not import itself (package 35; D25: wp/ui imports only
wp.app, wp.i18n, wp.theme, wp.panels). Thin read-only helpers over a Session; nothing here changes anything.

journal_kinds() -> the journal kinds (the filter of the Journal tab) + "other".
catalog_kinds() -> every catalog kind (game-module data: nothing is hard-coded in the UI).
catalog_rows(session, kind) -> ((id, name, layer), ...) sorted by id (shipped / override / user entries).
catalog_index(session, source, kind) -> the catalog index of package 39 (sources, types, filtered rows, warnings).
setting_range(key) / profile_field_range(mode, field) -> (min, max) of an app setting / a profile field.
layout_warnings(session, mode) -> the layout warnings of the active profile (never refusals).
background_path(session) -> the file of the own background picture, or "" (none, unknown or missing).
"""
import json

from wp.catalog import schema as csch
from wp.catalog import store as cs
from wp.commands import journal
from wp.settings import images
from wp.settings import schema as sch
from wp.settings import screen_settings as ss


def journal_kinds():
    return tuple(journal.KIND) + (journal.OTHER,)


def catalog_kinds():
    return tuple(csch.KINDS)


def catalog_rows(session, kind):
    return tuple(sorted((e["id"], str(e.get("name") or e.get("title") or ""), layer)
                        for e, layer in cs.merged(session.catalog(kind))))


ALL = ""                               # the "All" choice of the catalog filters (package 39)


def catalog_index(session, source="", kind="", text=""):
    """Package 39 (D38): the two filters of the catalog window (wp/catalog/catalog_index.py); works without a
    character."""
    from wp.catalog import catalog_index as cix
    return cix.index({k: session.catalog(k) for k in csch.KINDS}, source, kind, text)


def catalog_entry(session, kind, eid):
    """One catalog entry as a plain dict (the race tab gives it to take_race / change_race), or None. Package 39: a
    race comes with its abilities resolved from the race_abilities catalog (wp/catalog/race_catalog.py)."""
    for e, _layer in cs.merged(session.catalog(kind)):
        if e["id"] == eid:
            if kind == "races":
                from wp.catalog import race_catalog as rcat
                return rcat.resolve(e, rcat.by_id(session.catalog(rcat.KIND)))
            return json.loads(json.dumps(e))
    return None


def take_params(session, kind, eid):
    """The parameters of catalog_buy / catalog_add for one entry (package 39): {"kind", "entry", "grants"} (grants =
    the catalog feats a race ability grants for free), or None when the entry is gone."""
    entry = catalog_entry(session, kind, eid)
    if entry is None:
        return None
    wanted = entry.get("grants_feats", ()) if kind == "race_abilities" else ()
    grants = [catalog_entry(session, "feats", f) for f in wanted]
    return {"kind": kind, "entry": entry, "grants": [g for g in grants if g]}


def catalog_offer(session, kind, eid):
    """Can the open character Buy / Add the entry? {"buy": None or the refusal, "add": ...} by a dry run of the two
    commands (pure functions: nothing is stored). A refusal has .reason and .params (i18n.text_for gives its text)."""
    from wp.catalog import schema
    from wp.commands import CommandError, dispatch
    ch = session.character
    out = {}
    for key in ("buy", "add"):
        p = take_params(session, kind, eid) if ch is not None and kind in schema.TAKE else None
        if p is None:
            out[key] = CommandError("not taken", "kind_not_taken", values=(kind,))
            continue
        try:
            dispatch(ch, "catalog_" + key, **p)
            out[key] = None
        except CommandError as e:
            out[key] = e
    return out


def race_grants(session, aid):
    """The catalog entries of the feats a race ability grants for free (package 38: Wall of Bones -> Toughness)."""
    from wp.model import races
    ch = session.character
    a = races.ability(ch, aid) if ch is not None else None
    found = [catalog_entry(session, "feats", fid) for fid in (a.get("grants_feats", ()) if a else ())]
    return [e for e in found if e]


def notes(session):
    """The "!" notes of the active classic profile (package 38): ({"id", "target", "text"}, ...)."""
    from wp.settings import notes as nt
    return nt.notes(session.profile("classic"))


def note_targets(session):
    """Every place a note may sit (the profile blocks, then tab:<id> of every tab)."""
    from wp.settings import note_cmds
    from wp.settings import notes as nt
    return nt.targets(session.profile("classic"), note_cmds.tabs())


NOTE_TAB = "tab:"


def effect_catalog_kinds():
    """The catalog kinds whose entries the effect editor edits (package 38 P5)."""
    from wp.app import effect_editor as ee
    return tuple(ee.CATALOG_KINDS)


def setting_range(key):
    k = sch.KEYS[key]
    return int(k["min"]), int(k["max"])


def profile_field_range(mode, field):
    f = sch.FIELDS[mode][field]
    return int(f["min"]), int(f["max"])


def layout_warnings(session, mode="classic"):
    return ss.layout_warnings(session.app, mode, None, None)


def background_path(session):
    image = session.setting("background_image")
    if not image:
        return ""
    path, warn = images.resolve(session.app, image, session.user_dir)
    return path if warn is None else ""

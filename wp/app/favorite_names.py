"""The names of the favourites row (package 69, part E): always the name the player reads, never an internal id.

name(session, tr, kind, oid) -> the text of one favourite (kind "status", or a kind of set_favorite: feat / item /
attack / maneuver / spell). The order: the name of the record on the sheet, then the name of its catalog entry, then
the plain words "Ability without a name" of that kind. Spell and power names stay as the catalog has them (they are
not translated). No Qt."""
from wp.app import ui_data
from wp.core import effects as ef

SHEET = {"status": ("statuses", "sid", "name"), "feat": ("feats", "fid", "title"), "item": ("items", "iid", "name"),
         "attack": ("attacks", "rid", "name"), "maneuver": ("maneuvers", "mid", "name"),
         "spell": ("spells", "spid", "name")}
CATALOGS = {"status": ("statuses",), "feat": ("feats", "race_abilities", "class_abilities"), "item": ("items",),
            "maneuver": ("maneuvers",), "spell": ("spells",)}


def _record(ch, kind, oid):
    """(the record of the sheet or None, its name)."""
    coll, key, field = SHEET[kind]
    rec = next((r for r in getattr(ch, coll, ()) if getattr(r, key) == oid), None)
    return rec, str(getattr(rec, field, "") or "")


def _catalog_name(session, kind, oid):
    for cat in CATALOGS.get(kind, ()):
        found = ui_data.catalog_entry(session, cat, oid)
        if found and found.get("name"):
            return str(found["name"])
    return ""


def name(session, tr, kind, oid):
    ch = session.character
    rec, text = _record(ch, kind, oid) if ch is not None and kind in SHEET else (None, "")
    if kind == "attack" and rec is not None and not text:
        it = next((i for i in ch.items if i.iid == rec.item), None)      # an attack is called by its weapon
        text = it.name if it is not None else ""
    if not text or text == oid:
        text = _catalog_name(session, kind, oid) or (text if kind == "status" else "")
    text = text or tr("favorites.unnamed." + (kind if kind in SHEET else "feat"))
    return text + ef.mark(rec.stacks) if kind == "status" and rec is not None else text


def status_name(s):
    """"name xN" of a status with stacks, for the parts of wp/ui that may not read the core (D25)."""
    return ef.shown_name(s)

"""The words of the choices of a form (package 77): no list to choose from shows an id of the program. Qt-free.

word(session, tr, form, key, value) -> the text of one choice, in this order: choice.<key>.<value> of the locale; the
locale families of the key (forms.json "words": {"grip": ["attack.grip"], ...}); the name of the catalog entry, when the
list is a catalog (forms.json enums "catalog:<kind>"); the value as it is.
"""
from wp.app import forms
from wp.catalog import catalog_view as cv
from wp.catalog import schema
from wp.catalog import store as cs

LANG = "ru"
ENTRY = "entry"


def catalog_of(form, key):
    """The catalog kind a field chooses from, or ""."""
    src = forms.DEF["enums"].get("%s.%s" % (form, key), forms.DEF["enums"].get(key))
    return src[len(forms.CATALOG):] if isinstance(src, str) and src.startswith(forms.CATALOG) else ""


def entry_name(session, kind, eid, lang=LANG):
    if kind not in schema.KINDS:
        return eid
    for e, _layer in cs.merged(session.catalog(kind)):
        if e["id"] == eid:
            return cv.display_name(e, lang)
    return eid


def word(session, tr, form, key, value, lang=LANG):
    if str(value).startswith("named:"):        # package 78: a named weapon by the name of the item
        return group_name(session, value, lang)
    for family in ["choice." + key] + forms.DEF["words"].get(key, []):
        text = tr("%s.%s" % (family, value))
        if text != "%s.%s" % (family, value):
            return text
    if key == "wkind":                     # package 99: "counts as": the name of the weapon
        return entry_name(session, "weapons", value, lang) if value else tr("form.wkind_own")
    if key == ENTRY and ":" in value:      # an entry of a ready pack: its name and its kind
        kind, _c, eid = value.partition(":")
        return "%s (%s)" % (entry_name(session, kind, eid, lang), tr("catalog.kind." + kind))
    if value.startswith("record:"):        # an attack of the character
        from wp.app import attack_rows
        r = next((r for r in session.character.attacks if r.rid == value[len("record:"):]), None)
        return attack_rows.record_text(session, r, tr("attack.unarmed")) if r is not None else value
    kind = catalog_of(form, key)
    return entry_name(session, kind, value, lang) if kind and value else value


def group_name(session, gid, lang=""):
    """The name of a weapon group or of a named weapon, never an id (package 78)."""
    from wp.app import mastery_data
    return mastery_data.group_name(session, gid, lang)

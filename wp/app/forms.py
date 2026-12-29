"""The generic form editor (package 41, owner decision 3, D40): ONE data-driven form model, no dialog per kind.

The fields of a form come from data: wp/app/data/forms.json names them (forms of the character sheet and of the taken
records), catalog_schemas.json gives the fields of a catalog entry; the TYPE of a field comes from the stored
dataclass (wp/storage/typecheck hints) or the catalog schema: int, number, text / long text, formula (Any), bool, a
list of texts, an enum (forms.json enums) or a reference to a catalog id (catalog:<kind>, a chooser).
Qt-free; the Qt dialog (wp/ui/form_dialog.py) only shows the fields and gives back the typed texts.

fields(session, form, oid) -> [Field] with the current values (form = "sheet", a collection, or "catalog:<kind>").
parse(field, raw) -> the typed value, or raises FormError (key, values): the message the dialog shows.
plan(session, form, raws, oid) -> [(command, params)] of the CHANGED fields, or raises FormError (nothing is run).
apply(session, form, raws, oid) -> the list of results; nothing is run when one field is invalid.
Every edit is a command (journal, undo): edit_sheet / edit_ability / set_size / set_base_speed / add_experience /
add_entry / remove_entry (languages) on the character, edit_entry on a taken record, catalog_edit_entry /
catalog_add_entry on a catalog entry (Session.catalog_command).
"""
import dataclasses
import io
import json
import os
import re
import typing
from collections import namedtuple

from wp.app import form_picks
from wp.commands.base import CommandError
from wp.core import formula as cf
from wp.storage import typecheck

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "forms.json")
INT, NUMBER, TEXT, LONG, FORMULA, BOOL, LIST, ENUM, REF, ANY = (
    "int", "number", "text", "long_text", "formula", "bool", "list", "enum", "ref", "any")
BOOL3 = "bool3"                         # yes / no / not set (an optional true / false: the default applies)
BOOL3_CHOICES = ("", "true", "false")
ABILITY = "ability:"
CATALOG = "catalog:"
CODE = "code:"
SHEET = "sheet"
CLASS = "class"                        # package 51 (owner Q380): the class card (set_class_numbers)
PURCHASE = "purchase:"                 # package 42 P3: the form of a structured training purchase (purchase_forms.py)
NAME_FIELDS = ("name", "title")
COURSE = "course:"                     # package 87B: a field of the sheet form per exchange of attention
NAMED_LISTS = {"languages": ("languages", ""), "native_languages": ("languages", "native"), "seeds": ("seeds", ""),
               "sprouted_seeds": ("seeds", "sprouted")}      # a field of the sheet form: (the collection, its flag)
CHAR_NAME = "name"                     # package 42 (decision 3): the character name (set_character_name; the file keeps
                                       # its name, Save as renames it); an old file shows its file name
_INT = re.compile(r"^\s*[-+]?\d+\s*$")
_NUM = re.compile(r"^\s*[-+]?\d+([.,]\d+)?\s*$")

Field = namedtuple("Field", "key kind value choices low high empty columns table", defaults=((), None))
TABLE = "table"                         # a list / table of rows (package 42 P1: wp/app/form_tables.py)


class FormError(ValueError):
    """A field that cannot be saved: key = the i18n text key, values = its parameters (field first)."""

    def __init__(self, key, values=()):
        super().__init__("%s %s" % (key, values))
        self.key, self.values = key, tuple(values)


def load(path=DATA):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


DEF = load()


def choices(session, key, form=""):
    """The allowed values of an enum / reference field, or None."""
    src = DEF["enums"].get("%s.%s" % (form, key), DEF["enums"].get(key))
    if src is None:
        return None
    if isinstance(src, list):
        return tuple(src)
    if src.startswith(CODE):
        from wp.app import form_enums
        return tuple(form_enums.of(session, src[len(CODE):]))
    from wp.catalog import store as cs
    return ("",) + tuple(e["id"] for e, _layer in cs.merged(session.catalog(src[len(CATALOG):])))


def _limits(form, key):
    lim = DEF["limits"].get("%s.%s" % (form, key)) or DEF["limits"].get(key)
    return (lim[0], lim[1]) if lim else (None, None)


def _kind_of_type(t, key):
    opt = typing.get_origin(t) is typing.Union and type(None) in typing.get_args(t)
    if opt:
        t = next(a for a in typing.get_args(t) if a is not type(None))
    if t is bool:
        k = BOOL3 if opt else BOOL
    elif t is int:
        k = INT
    elif t is float:
        k = NUMBER
    elif t is str:
        k = LONG if key.split(".")[-1] in DEF["long_text"] else TEXT
    elif t is typing.Any:
        k = FORMULA
    elif typing.get_origin(t) is tuple and typing.get_args(t)[:1] == (str,):
        k = LIST
    else:
        k = ANY
    return k, opt


def _resolve(rec, path):
    """(the leaf value, its type) of a dotted path of a record; a missing nested record reads as its default."""
    obj, cls, opt = rec, type(rec), False
    parts = path.split(".")
    for i, p in enumerate(parts):
        t = typecheck.hints(cls)[p]
        if i == len(parts) - 1:
            return (getattr(obj, p) if obj is not None else None), t, opt
        inner = next((a for a in typing.get_args(t) if dataclasses.is_dataclass(a)), t)
        opt = opt or inner is not t                     # an Optional nested record: its fields may stay empty
        obj, cls = (getattr(obj, p) if obj is not None else None), inner
    return None, None, opt


def _table(session, form, key, value):
    """The Field of a list / table field declared in forms.json "tables", or None."""
    from wp.app import form_tables
    tdef = form_tables.table_def(form, key)
    if tdef is None:
        return None
    tdef = dict(tdef, store="list" if form.startswith(CATALOG) else "tuple")
    return Field(key, TABLE, value, None, None, None, True, form_tables.columns(session, tdef, key), tdef)


def _field(session, form, key, value, t, special=None, nested_opt=False):
    tab = _table(session, form, key, value)
    if tab is not None:
        return tab
    kind, opt = _kind_of_type(t, key)
    opt = opt or nested_opt
    if special and special.get("kind"):
        kind = special["kind"]
    ch = BOOL3_CHOICES if kind == BOOL3 else None if "%s.%s" % (form, key) in DEF["plain"] else choices(session, key, form)
    if ch is not None and kind != BOOL3:
        src = DEF["enums"].get("%s.%s" % (form, key), DEF["enums"].get(key))
        kind = REF if str(src).startswith(CATALOG) else ENUM
    low, high = _limits(form, key)
    empty = bool(opt or (special or {}).get("empty"))
    if ch is not None and empty and "" not in ch:
        ch = ("",) + ch                                  # an empty choice for a field that may stay empty
    return Field(key, kind, value, ch, low, high, empty)


# ------------------------------------------------------------------ the forms

def _sheet_fields(session):
    from wp.model.character import ABILITIES, Ability, Character
    ch, spec = session.character, DEF["forms"][SHEET]
    out = []
    for key in spec["fields"]:
        sp = spec.get("special", {}).get(key)
        if key.startswith(ABILITY):
            f = key[len(ABILITY):]
            for a in ABILITIES:
                out.append(_field(session, SHEET, "%s%s:%s" % (ABILITY, a, f), getattr(ch.abilities[a], f),
                                  typecheck.hints(Ability)[f])._replace(low=_limits(SHEET, key)[0],
                                                                         high=_limits(SHEET, key)[1]))
        elif key == COURSE:                    # package 87B: the courses of attention, one number per exchange
            from wp.model import attention
            out += [_field(session, SHEET, COURSE + x, attention.own(ch, x), int)._replace(
                low=_limits(SHEET, COURSE)[0], high=_limits(SHEET, COURSE)[1]) for x in attention.EXCHANGES]
        elif key in NAMED_LISTS:
            coll, flag = NAMED_LISTS[key]
            out.append(_field(session, SHEET, key, tuple(x.name for x in getattr(ch, coll) if not flag or getattr(x, flag)),
                              None, sp))
        elif key == CHAR_NAME:
            out.append(_field(session, SHEET, key, character_name(session), None, sp))
        elif sp and sp.get("of"):              # package 77: what the general attack number is counted from (combat.md)
            out.append(_field(session, SHEET, key, getattr(ch, sp["of"]).get(sp["with"]["kind"], ""), None, sp))
        elif sp and sp.get("kind") and key not in typecheck.hints(Character):
            out.append(_field(session, SHEET, key, None, None, sp))
        else:
            out.append(_field(session, SHEET, key, getattr(ch, key), typecheck.hints(Character)[key], sp))
    return out


def character_name(session):
    """The character name: the stored name, else (an old file) the file name (package 42, decision 3)."""
    ch = session.character
    return (ch.name if ch is not None else "") or session.name


def record(session, collection, oid):
    from wp.commands import edit_cmds
    key, rec = edit_cmds._find(session.character, collection, oid)
    return rec


def collection_of(form):
    """Package 52: a short form of a collection ("items_own", "items_base", "feats_own") names its collection."""
    spec = DEF["forms"].get(form, {})
    return spec.get("collection", form)


def _entry_fields(session, form, oid):
    collection = collection_of(form)
    rec = record(session, collection, oid)
    out = []
    for key in DEF["forms"][form]["fields"]:
        value, t, nested_opt = _resolve(rec, key)
        if not value and key in DEF["forms"][form].get("if_any", ()):       # package 87B: the buttons of what has none
            continue
        out.append(_field(session, collection, key, value, t, nested_opt=nested_opt))
    return form_picks.added(session, form, collection, rec, oid, out)


SCHEMA_KIND = {"str": TEXT, "int": INT, "number": NUMBER, "bool": BOOL, "list": ANY, "dict": ANY, "any": ANY,
               "int_or_null": INT, "str_or_null": TEXT, "dice": TEXT, "bool_or_null": BOOL3}


def is_data(form, field):
    """Lists and records of a catalog entry without a form of their own: they are read, not typed (package 99); a number that may also be a
    formula or a table (the price of a training) is typed as before."""
    from wp.catalog import schema
    if field.kind != ANY or not form.startswith(CATALOG):
        return False
    return any(f["name"] == field.key and f.get("type") in ("list", "dict") for f in schema.SCHEMAS[form[len(CATALOG):]])


def _catalog_fields(session, kind, eid, seed=None):
    """The fields of a catalog entry of a kind (catalog_schemas.json: name first, then the kind's fields; effects
    stay in the effect editor, D37)."""
    from wp.catalog import schema
    from wp.catalog import store as cs
    entry = next((e for e, _l in cs.merged(session.catalog(kind)) if e["id"] == eid), {}) if eid else dict(seed or {})
    out = []
    for f in schema.SCHEMAS[kind]:            # the common fields (name, short name ...) first
        name = f["name"]
        if name in ("id", "effects", "sample", "from_friend") or name in DEF["catalog_hidden"].get(kind, ()):
            continue
        tab = _table(session, "catalog:" + kind, name, entry.get(name))
        if tab is not None:
            out.append(tab._replace(empty=not f.get("required")))
            continue
        kind_ = SCHEMA_KIND.get(f.get("type", "any"), ANY)
        if kind_ == TEXT and name in DEF["long_text"]:
            kind_ = LONG
        if f.get("type") == "list" and all(isinstance(x, str) for x in entry.get(name, ())):
            kind_ = LIST
        ch = tuple(str(x) for x in f["allowed"]) if f.get("allowed") else choices(session, name, "catalog")
        if "%s.%s" % (kind, name) in DEF["plain"]:
            ch = None
        if ch is not None:
            kind_ = REF if str(DEF["enums"].get(name, "")).startswith(CATALOG) else ENUM
            if (eid or seed) and entry.get(name) is None and not f.get("required") and "" not in ch:
                ch = ("",) + ch                    # package 77: nothing chosen is shown as nothing, not as the first choice
        low, high = _limits("catalog", name)
        value = entry.get(name)
        if name == REQUIRED_LEVEL and value is None and entry.get("qualification"):    # package 79: the card says a word
            from wp.app import form_enums
            value = form_enums.word_level(session, entry["qualification"])
        out.append(Field(name, kind_, value, ch, low, high, not f.get("required")))
    return out


ITEMS, BRAND = "items", "brand"
REQUIRED_LEVEL = "required_level"
USE_FORMS = ("items", "items_own", "items_use")
USE_WAY = "use_way"
CONTINUES = "continues"
TYPED_ONLY = ("bab", "fort", "ref", "will")    # the class card: BAB / saves only for a class with typed numbers


def _class_fields(session):
    """Package 51 (owner Q380): the numbers of the character's class record (ClassInfo), typed by the player."""
    from wp.model.class_types import ClassInfo
    ci = session.character.class_info if session.character is not None else None
    if ci is None:
        return []
    hints = typecheck.hints(ClassInfo)
    return [_field(session, CLASS, key, getattr(ci, key), hints[key]) for key in DEF["forms"][CLASS]["fields"]
            if ci.typed_numbers or key not in TYPED_ONLY]


def fields(session, form, oid="", seed=None):
    if form.startswith(PURCHASE):                  # package 42 P3: a structured training purchase
        from wp.app import purchase_forms
        return purchase_forms.fields(session, form[len(PURCHASE):])
    if form == SHEET:
        return _sheet_fields(session)
    if form == CLASS:
        return _class_fields(session)
    if form.startswith(CATALOG):
        return _catalog_fields(session, form[len(CATALOG):], oid, seed)
    out = _entry_fields(session, form, oid)
    if form == ITEMS and session.character is not None:   # package 47 / 84: the brand line, only where there are brands
        from wp.app import org_data
        out = org_data.form_fields(session, out, oid)
    return out


# ------------------------------------------------------------------ parsing (one field)

def text(field):
    """The value as the text the dialog shows."""
    v = field.value
    if field.kind == TABLE:
        from wp.app import form_tables
        return form_tables.rows_text(field)
    if v is None:
        return ""
    if field.kind == LIST:
        return ", ".join(str(x) for x in v)
    if field.kind == BOOL:
        return v
    if field.kind == BOOL3:
        return "true" if v else "false"
    if field.kind == ANY:
        return json.dumps(v, ensure_ascii=False)
    return str(v)


def parse(field, raw):
    k, name = field.kind, field.key
    if k == BOOL:
        if isinstance(raw, bool):
            return raw
        if str(raw).strip().lower() in ("true", "1", "yes"):
            return True
        if str(raw).strip().lower() in ("false", "0", "no", ""):
            return False
        raise FormError("form.bad_bool", (name, raw))
    if k == TABLE:
        from wp.app import form_tables
        return form_tables.parse_table(field, raw)
    raw = "" if raw is None else str(raw)
    if raw.strip() == "" and field.empty:
        return None
    if k == INT:
        if not _INT.match(raw):
            raise FormError("form.bad_int", (name, raw))
        v = int(raw)
        if (field.low is not None and v < field.low) or (field.high is not None and v > field.high):
            raise FormError("form.out_of_range", (name, v, field.low, field.high))
        return v
    if k == NUMBER:
        if not _NUM.match(raw):
            raise FormError("form.bad_number", (name, raw))
        v = float(raw.replace(",", "."))
        if (field.low is not None and v < field.low) or (field.high is not None and v > field.high):
            raise FormError("form.out_of_range", (name, raw.strip(), field.low, field.high))
        return int(v) if v.is_integer() else v
    if k == FORMULA:
        if _INT.match(raw):
            return int(raw)
        try:
            cf.validate(raw)
        except cf.FormulaError as e:
            raise FormError("form.bad_formula", (name, str(e)))
        return raw.strip()
    if k == BOOL3:
        if raw not in BOOL3_CHOICES:
            raise FormError("form.not_allowed", (name, raw))
        return raw == "true"
    if k in (ENUM, REF):
        if raw not in (field.choices or ()) and raw != text(field):     # the current value is always kept
            raise FormError("form.not_allowed", (name, raw))
        return int(raw) if name in DEF["int_enums"] else raw
    if k == LIST:
        return tuple(x.strip() for x in raw.split(",") if x.strip())
    if k == ANY:
        try:
            return json.loads(raw)
        except ValueError:
            raise FormError("form.bad_data", (name, raw))
    from wp.app import limits
    if name in NAME_FIELDS and not raw.strip():
        raise FormError("form.name_needed", (name,))
    if name in NAME_FIELDS and len(raw) > limits.get("name_max"):
        raise FormError("form.too_long", (name, limits.get("name_max")))
    return raw


def parse_all(fs, raws):
    """{key: value} of the fields given in raws (all checked first; the first problem raises)."""
    out = {}
    for f in fs:
        if f.key in raws:
            out[f.key] = parse(f, raws[f.key])
    return out


# ------------------------------------------------------------------ commands

def _nested(rec, path, value):
    """The top-level field value of a record with a dotted leaf set (a missing nested record is built)."""
    head, _, rest = path.partition(".")
    if not rest:
        return value
    cur = getattr(rec, head)
    if cur is None:
        t = typecheck.hints(type(rec))[head]
        cls = next(a for a in typing.get_args(t) if dataclasses.is_dataclass(a))
        cur = cls()
    return dataclasses.replace(cur, **{rest: _nested(cur, rest, value)})


def _plain(v):
    """A value compared as data (a stored tuple equals the list the form gives back)."""
    if isinstance(v, (list, tuple)):
        return [_plain(x) for x in v]
    if isinstance(v, typing.Mapping):
        return {k: _plain(x) for k, x in v.items()}
    return v


def _blank(v):
    """An empty catalog value: an absent key, an empty text or list, no (an untouched field is not a change)."""
    return v is None or v is False or (isinstance(v, (str, list, tuple)) and not v)


def _schema_types(kind, values):
    """A whole number chosen from a list of allowed values is stored as a number (catalog_schemas.json type)."""
    from wp.catalog import schema
    ints = {f["name"] for f in schema.SCHEMAS[kind] if f.get("type") in ("int", "int_or_null")}
    return {k: int(v) if k in ints and isinstance(v, str) and _INT.match(v) else v for k, v in values.items()}


def plan(session, form, raws, oid="", path=""):
    if form.startswith(PURCHASE):
        from wp.app import purchase_forms
        return purchase_forms.plan(session, form[len(PURCHASE):], raws)
    fs = fields(session, form, oid)
    values = parse_all(fs, raws)
    if form == SHEET:
        from wp.app import sheet_form
        return sheet_form.plan(session, fs, values)
    if form == CLASS:
        before = {f.key: f.value for f in fs}
        changed = {k: v for k, v in values.items() if v is not None and v != before.get(k)}
        return [("set_class_numbers", changed)] if changed else []
    before = {f.key: f.value for f in fs}
    if form.startswith(CATALOG):
        values = _schema_types(form[len(CATALOG):], values)
    changed = {k: v for k, v in values.items() if _plain(v) != _plain(before.get(k))
               and not (form.startswith(CATALOG) and (_blank(v) or k == "full_ticks" and not v) and _blank(before.get(k)))}
    if form.startswith(CATALOG):
        kind = form[len(CATALOG):]
        if not oid:
            return [("catalog:" + kind, ("catalog_add_entry", {"fields": {k: v for k, v in values.items()
                                                                           if v is not None}, "path": path}))]
        return [("catalog:" + kind, ("catalog_edit_entry", dict(changed, eid=oid)))] if changed else []
    if not changed:
        return []
    changed.pop(USE_WAY, None), changed.pop(CONTINUES, None)     # not written by edit_entry: their own commands
    from wp.app import org_data
    brand = org_data.brand_commands(session, form, oid, changed)     # package 84: the organisation of a thing
    rec = record(session, collection_of(form), oid)
    top = {}
    for key, v in changed.items():
        head = key.split(".")[0]
        base = dataclasses.replace(rec, **top) if top else rec
        top[head] = _nested(base, key, v)
    out = [("edit_entry", dict(top, collection=collection_of(form), oid=oid))] if top else []
    if collection_of(form) == ITEMS:       # package 78: a status chosen from the catalog comes to the sheet
        from wp.app import sharing
        out = sharing.status_commands(session, changed) + out
    if CONTINUES in values and values[CONTINUES] != before.get(CONTINUES):
        out.append(("set_weapon_continues", {"iid": oid, "group": values[CONTINUES] or ""}))
    if USE_WAY in values and values[USE_WAY] != before.get(USE_WAY):
        out.append(("set_weapon_use", {"iid": oid, "way": values[USE_WAY] or ""}))
    return out + brand


def apply(session, form, raws, oid="", path=""):
    """Run the commands of the changed fields; [] when nothing changed; raises FormError before running anything.
    path: the user file a NEW catalog entry goes into (package 41 P3)."""
    out = []
    try:
        todo = plan(session, form, raws, oid, path)
    except CommandError as e:              # package 77: the record left the sheet (undo, delete) while its form was open
        raise FormError("form.record_gone" if e.reason == "not_found" else "reason." + e.reason, tuple(e.params.get("values", ())))
    for cmd, params in todo:
        if cmd.startswith(CATALOG):
            out.append(session.catalog_command(cmd[len(CATALOG):], params[0], **params[1]))
        else:
            out.append(session.dispatch(cmd, **params))
        if not out[-1].ok:
            break
    return out

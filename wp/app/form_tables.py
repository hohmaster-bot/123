"""List / table fields of the generic form engine (package 42 P1, D40): a field that holds a list of rows.

A table is declared in data (wp/app/data/forms.json "tables", by '<form>.<field>', 'catalog.<field>' or the field
name): its columns, the id field of a row, an optional row check and the enum source prefix of its columns. Shapes:
- rows of records: the stored type is a tuple of a frozen record (Trigger, Reroll, QualificationAbility) on a character,
  or a list of dicts in a catalog entry; every column is a field of the row with its own kind (int, text, enum ...);
- a list of values (item weapon groups, pack entries): one column and no id, one value per row;
- "one": true: a single optional record kept as a dict (the usage of a catalog entry): zero or one row.
A row keeps its id (a new row gets one made by the program) and every field that is not a column (trigger params).

Field.columns of a table field = the column Fields; Field.table = the declaration (+ "store": tuple / list);
Field.value = the stored rows. rows_text(field) -> the rows as the dialog shows them ([{"_id": id, column: text}]);
parse_table(field, rows) -> the stored value, or FormError("form.bad_row", (field, row number, column, value)).
Qt-free.
"""
import dataclasses

ID = "_id"                     # the hidden id of a row in the raw rows of the dialog
TABLE = "table"
CHECK_COLUMN = {"unknown_event": "event", "unknown_action": "action", "command_not_allowed": "target"}


def _forms():
    from wp.app import forms
    return forms


def table_def(form, key):
    """The table declaration of a field of a form, or None (catalog forms share the prefix 'catalog.')."""
    tables = _forms().DEF.get("tables", {})
    if form.startswith(_forms().CATALOG):
        return tables.get("catalog." + key)
    return tables.get("%s.%s" % (form, key)) or tables.get(key)


def row_class(tdef, key="row"):
    """The record class of a row of a character table (None = a dict row or a single value); key "defaults": of the
    defaults of a catalog row (package 77)."""
    name = tdef.get(key, "")
    if not name:
        return None
    from wp.core.natural import NaturalAttack
    from wp.core.rerolls import Reroll
    from wp.core.resource_types import PoolAction, PoolGrant
    from wp.core.triggers import Trigger
    from wp.core.effects import OneShot
    from wp.model.character import SpellUpgrade
    from wp.model.class_types import ClassActive, QualificationAbility, SpellDamage, SpellStatus
    return {"trigger": Trigger, "reroll": Reroll, "qualification_ability": QualificationAbility,
            "pool_grant": PoolGrant, "pool_action": PoolAction, "spell_damage": SpellDamage, "spell_status": SpellStatus, "one_shot": OneShot,
            "natural_attack": NaturalAttack, "spell_upgrade": SpellUpgrade, "active": ClassActive}[name]


def _scalar(tdef):
    return not tdef.get("id") and not tdef.get("row") and not tdef.get("one") and not tdef.get("dict_rows")


def columns(session, tdef, key):
    """The Fields of the columns (their kind from the row record type or the declared type)."""
    fm = _forms()
    from wp.storage import typecheck
    cls, sub = row_class(tdef), tdef.get("enums", key)
    out = []
    for c in tdef["columns"]:
        name, typ = (c, "str") if isinstance(c, str) else (c[0], c[1])
        if cls is not None:
            f = fm._field(session, sub, name, None, typecheck.hints(cls)[name])
        else:
            kind = fm.SCHEMA_KIND.get(typ, fm.ANY)
            ch = fm.choices(session, name, sub)
            if ch is not None:
                src = fm.DEF["enums"].get("%s.%s" % (sub, name), fm.DEF["enums"].get(name))
                kind = fm.REF if str(src).startswith(fm.CATALOG) else fm.ENUM
            low, high = fm._limits(sub, name)
            f = fm.Field(name, kind, None, ch, low, high, True)      # a dict row may leave a key out
        if name in tdef.get("open", ()):         # package 73: a list to choose from that also takes a typed text
            f = f._replace(kind=fm.TEXT)
        out.append(f._replace(empty=f.empty or f.kind in (fm.TEXT, fm.LONG) or name in tdef.get("empty", ())))
    return tuple(out)


def _rows(value, tdef):
    if value is None:
        return []
    if tdef.get("one"):
        return [value] if value else []
    return list(value)


def _get(row, name):
    return row.get(name) if isinstance(row, dict) else getattr(row, name)


def _row_id(row, tdef):
    idf = tdef.get("id")
    return str(_get(row, idf) or "") if idf else ""


def _defaults(tdef):
    """{field: its default} of the record whose defaults the rows of a table have ({} = none is named)."""
    cls = row_class(tdef) or row_class(tdef, "defaults")
    return {f.name: f.default for f in dataclasses.fields(cls) if f.default is not dataclasses.MISSING} if cls else {}


def default_row(field):
    """The texts of a new row (the defaults of the row record, else empty / the first choice)."""
    fm = _forms()
    known = _defaults(field.table)
    out = {ID: ""}
    for c in field.columns:
        v = None
        if known:
            v = known.get(c.key)
        elif c.kind == fm.INT:
            v = 0
        elif c.choices:
            v = c.choices[0]
        out[c.key] = fm.text(c._replace(value=v))
    return out


def rows_text(field):
    """[{"_id": id, column: text}] of the stored rows."""
    fm = _forms()
    tdef = field.table
    out = []
    for row in _rows(field.value, tdef):
        d = {ID: _row_id(row, tdef)}
        for c in field.columns:
            d[c.key] = fm.text(c._replace(value=row if _scalar(tdef) else _get(row, c.key)))
        out.append(d)
    return out


def _check(tdef, rec):
    if tdef.get("check") != "trigger":
        return None
    from wp.core import triggers as tg
    if isinstance(rec, dict):
        names = {f.name for f in dataclasses.fields(tg.Trigger)}
        rec = tg.Trigger(**dict({k: v for k, v in rec.items() if k in names}, tid=rec.get("tid") or "t"))
    return tg.check(rec)


def _new_id(rec_name, tdef, taken):
    from wp.model import ids
    rid = ids.make_id(str(rec_name or tdef.get("row") or tdef.get("id")), taken)
    taken.append(rid)
    return rid


def _stored(field):
    """{column: the texts of the stored rows}: a choice that is there already may stay, even out of the list."""
    fm, rows = _forms(), _rows(field.value, field.table)
    return {c.key: tuple(fm.text(c._replace(value=r if _scalar(field.table) else _get(r, c.key))) for r in rows)
            for c in field.columns}


def _cells(field, raw, i, stored):
    fm = _forms()
    out = {}
    for c in field.columns:
        cell = raw.get(c.key, "")
        if c.kind in (fm.ENUM, fm.REF) and cell in stored[c.key]:
            c = c._replace(choices=tuple(c.choices or ()) + (cell,))
        try:
            v = fm.parse(c, cell)
        except fm.FormError:
            raise fm.FormError("form.bad_row", (field.key, i, c.key, cell))
        blank = c.kind in (fm.TEXT, fm.LONG) or c.key in field.table.get("empty", ())    # package 68: stored as ""
        out[c.key] = "" if v is None and blank else v
    return out


def parse_table(field, raw_rows):
    """The stored value of the typed rows; every cell is checked like a field, then the row check."""
    fm = _forms()
    tdef = field.table
    if not isinstance(raw_rows, (list, tuple)):
        raise fm.FormError("form.bad_data", (field.key, raw_rows))
    cls, idf = row_class(tdef), tdef.get("id")
    old = {_row_id(r, tdef): r for r in _rows(field.value, tdef)} if idf else {}
    by_place = _rows(field.value, tdef) if not idf else []     # package 54: rows without an id keep their place
    taken = [k for k in old if k]
    out, stored = [], _stored(field)
    for i, raw in enumerate(raw_rows, 1):
        cells = _cells(field, raw, i, stored)
        if _scalar(tdef):
            v = cells[field.columns[0].key]
            if v not in (None, ""):
                out.append(v)
            continue
        base = old.get(str(raw.get(ID, "") or "")) if idf else (by_place[i - 1] if i <= len(by_place) else None)
        name = cells.get("name") or cells.get("text")
        if cls is not None:
            if base is None:                  # package 54: a row record without an id (SpellDamage)
                base = cls(**({idf: _new_id(name, tdef, taken)} if idf else {
                    f.name: "" for f in dataclasses.fields(cls) if f.default is dataclasses.MISSING
                    and f.default_factory is dataclasses.MISSING}))
            rec = dataclasses.replace(base, **{k: v for k, v in cells.items() if v is not None})
        else:
            rec, known = dict(base or {}), _defaults(tdef)
            for k, v in cells.items():
                if v is None:
                    rec.pop(k, None)
                elif v == "" and base is not None and k not in rec:
                    continue                  # package 91: the entry never had it and nobody typed it
                elif k in rec or (v != known[k] if k in known else v not in ("", 0, False)):
                    rec[k] = v                # a default value is not written into a key the entry never had
            if idf and not rec.get(idf):
                rec[idf] = _new_id(name, tdef, taken)
        why = _check(tdef, rec)
        if why:
            col = CHECK_COLUMN.get(why[0], "")
            raise fm.FormError("form.bad_row", (field.key, i, col, why[1][0] if why[1] else ""))
        out.append(rec)
    if tdef.get("one") or (not out and field.value is None and tdef.get("store") == "list"):
        return out[0] if out else None          # a catalog entry without the field keeps it absent
    return tuple(out) if tdef.get("store") == "tuple" else list(out)

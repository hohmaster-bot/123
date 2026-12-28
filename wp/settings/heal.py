"""The one reading of a settings file that is not whole (package 87A2 E1): a field that is not there, of a wrong type or out
of its limits is not an error, it has its shipped value; a broken record of a list goes, the others stay. What this version
does not know is kept as it is. healed(data) -> the data every reader can trust. The shapes come from the schema
(profile_fields) and from the shipped profile, so a new field needs nothing here."""
from wp.settings import schema as sch

LISTS = {"panels": "panel", "panels_new": "panel", "cells": "cell", "elements": "element", "radial_menus": "", "notes": "", "pages": "", "strips": None,
         "quick_layout": None}          # the records of a list: the table of their fields; "" = needs an id; None = as it is
STRIPS = "strips"                      # not records: every strip is a list of the ids of its cells
NEEDS = {"pages": {"panels": list}, "radial_menus": {"source": str, "items": list}, "notes": {"target": str, "text": str}}
TOP = {"values": dict, "profiles": dict, "active": dict, "quick_buttons": list, "images": list, "image_for": dict,
       "designs": list, "design": str, "owners": dict, "owner": str, "counter": int, "retired": list}


def _is(value, t):
    return isinstance(value, t) and not (t is int and isinstance(value, bool))


def _fits(value, like):
    """Is the value of the same sort as the shipped one (a whole number may stand for a fraction)?"""
    if isinstance(like, bool) or isinstance(value, bool):
        return isinstance(like, bool) and isinstance(value, bool)
    if isinstance(like, (int, float)):
        return isinstance(value, (int, float))
    return isinstance(value, (list, tuple)) if isinstance(like, (list, tuple)) else \
        isinstance(value, dict) if hasattr(like, "items") else isinstance(value, type(like))


def _fields(rec, table):
    """The record without the fields its table refuses."""
    known = sch.FIELDS.get(table, {}) if table else {}
    return {k: v for k, v in rec.items() if k not in known or sch.check_value(known[k], v) is None}


def _records(name, rows, shipped):
    """The records of one list; what a record lost comes from the shipped one with its id."""
    table = LISTS.get(name)
    if name == STRIPS:
        return [[c for c in r if isinstance(c, str)] for r in rows if isinstance(r, (list, tuple))]
    if table is None:
        return [r for r in rows if isinstance(r, dict)]
    own = {r["id"]: dict(r) for r in shipped or () if hasattr(r, "items") and "id" in r}
    out = []
    for r in rows:
        if not isinstance(r, dict) or not isinstance(r.get("id"), str) or not r["id"]:
            continue
        like = own.get(r["id"], {})
        r = {k: v for k, v in _fields(r, table).items() if k not in like or _fits(v, like[k])}
        r = dict(like, **r)
        need = NEEDS.get(name, {})
        if name == "pages":
            r["name"] = r["name"] if isinstance(r.get("name"), str) else ""
            r["panels"] = [p for p in r["panels"] if isinstance(p, str)] if isinstance(r.get("panels"), list) else None
        if name == "radial_menus" and not isinstance(r.get("items", []), list):
            r = {k: v for k, v in r.items() if k != "items"}
        if all(k == "items" or isinstance(r.get(k), t) for k, t in need.items()):
            out.append(r)
    return out


def _doll(value, shipped):
    """The places of the doll by their form; a form that is broken is the shipped one."""
    out = {}
    for form, like in shipped.items():
        got = value.get(form)
        if isinstance(like, (list, tuple)):
            own = {r["id"]: dict(r) for r in like}
            rows = [r for r in got if isinstance(r, dict) and isinstance(r.get("id"), str)] if isinstance(got, list) else None
            out[form] = [dict(own.get(r["id"], {}), **_fields(r, "doll_slot")) for r in rows] if rows is not None else like
        else:
            out[form] = got if _fits(got, like) else like
    return dict(value, **out)


def profile(rec, mode, shipped):
    """A layout profile (or the part of one kept by a design) every field of which can be read."""
    out = {}
    for k, v in _fields(rec, mode).items():
        like = shipped.get(k)
        if v is None or like is not None and not _fits(v, like):
            continue
        if k in LISTS:
            v = _records(k, v, like) if isinstance(v, (list, tuple)) else None
            if v is None:
                continue
        elif k == "doll":
            v = _doll(v, like)
        elif k == "radial_outer_off":
            v = [x for x in v if isinstance(x, (dict, list, str))]
        out[k] = v
    return out


def _values(values):
    return {k: v for k, v in values.items() if k not in sch.KEYS or sch.check_key(k, v) is None}


def _parts(rec, shipped):
    """The content of a design, the own part of a character: values, classic, lite, fields."""
    out = {}
    for k, v in rec.items():
        if k == "values":
            out[k] = _values(v) if isinstance(v, dict) else {}
        elif k in shipped:
            if isinstance(v, dict):
                out[k] = profile(v, k, shipped[k])
        elif k == "fields":
            out[k] = profile(v, "classic", shipped["classic"]) if isinstance(v, dict) else {}
        else:
            out[k] = v
    return out


def named(data, kind, form):
    """A file that has the insides of a settings file and only lost its label is one (package 87A2 E1)."""
    if not isinstance(data, dict) or not isinstance(data.get("values"), dict) or not isinstance(data.get("profiles"), dict):
        return data
    more = {} if isinstance(data.get("kind"), str) else {"kind": kind}
    return dict(data, **dict(more, **({} if _is(data.get("format"), int) else {"format": form})))


def healed(data, shipped):
    """data = a settings file as read; shipped = {mode: its shipped profile}."""
    if not isinstance(data, dict):
        return data
    data = {k: v for k, v in data.items() if k not in TOP or _is(v, TOP[k])}
    if "values" in data:
        data["values"] = _values(data["values"])
    if "profiles" in data:
        data["profiles"] = {m: [profile(p, m, shipped[m]) for p in rows if isinstance(p, dict)] if isinstance(rows, list) else []
                            for m, rows in data["profiles"].items() if m in shipped}
    if "active" in data:
        data["active"] = {m: data["active"][m] if isinstance(data["active"].get(m), str) else "" for m in shipped}
    if "quick_buttons" in data:
        data["quick_buttons"] = [_fields(b, "quick_button") for b in data["quick_buttons"]
                                 if isinstance(b, dict) and isinstance(b.get("id"), str)]
    if "image_for" in data:
        data["image_for"] = {k: v for k, v in data["image_for"].items() if isinstance(v, str)}
    if "retired" in data:
        data["retired"] = [x for x in data["retired"] if isinstance(x, str)]
    if data.get("counter", 0) < 0:
        del data["counter"]
    if "designs" in data:
        data["designs"] = [dict(d, content=_parts(d["content"], shipped)) if isinstance(d.get("content"), dict)
                           else {k: v for k, v in d.items() if k != "content"} for d in data["designs"] if isinstance(d, dict)]
    if "owners" in data:
        data["owners"] = {n: dict(o, own=_parts(o["own"], shipped)) if isinstance(o.get("own"), dict)
                          else {k: v for k, v in o.items() if k != "own"} for n, o in data["owners"].items()
                          if isinstance(o, dict) and isinstance(o.get("design"), str)}
    return data

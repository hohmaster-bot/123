"""Field table per catalog kind (data: wp/catalog/data/catalog_schemas.json, package 18).

check(kind, entry) -> None, or (reason id, params) for the first problem: unknown_kind, field_required, field_type,
field_not_allowed. Fields that are not in the table are not checked (they are kept as they are).
"""
import io
import json
import os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "catalog_schemas.json")


def _load(path=PATH):
    with io.open(path, encoding="utf-8") as f:
        d = json.load(f)
    common = tuple(d["common"])
    out = {}
    # package 46 P4: module is a common field; a kind that lists a common field itself (trainings: module required)
    # keeps its own line instead
    for kind, own in d["kinds"].items():
        fields = tuple(c for c in common if c["name"] not in {f["name"] for f in own}) + tuple(own)
        skip = d.get("item_kinds", {}).get(kind)
        if skip is not None:          # package 78: an entry that becomes an item holds every field of one
            have = {f["name"] for f in fields} | set(skip)
            fields += tuple(f for f in d["item_fields"] if f["name"] not in have)
        out[kind] = fields
    return out


SCHEMAS = _load()
KINDS = tuple(SCHEMAS)


def _take(path=PATH):
    with io.open(path, encoding="utf-8") as f:
        return dict(json.load(f).get("take", {}))


TAKE = _take()                         # package 39: kind -> {"price": field in training points} (Buy / Add)


def _is(value, t):
    if t == "any":
        return True
    if value is None:
        return t.endswith("_or_null")
    t = t.replace("_or_null", "")
    if t == "int":
        return isinstance(value, int) and not isinstance(value, bool)
    if t == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if t == "str":
        return isinstance(value, str)
    if t == "dice":                    # package 44 P3: status damage dice text ("" = none)
        from wp.core import dice
        return isinstance(value, str) and (not value.strip() or dice.valid(value))
    if t == "bool":
        return isinstance(value, bool)
    if t == "list":
        return isinstance(value, (list, tuple))
    if t == "dict":
        return isinstance(value, dict)
    return False


def check(kind, entry):
    if kind not in SCHEMAS:
        return "unknown_kind", {"values": (kind,)}
    for f in SCHEMAS[kind]:
        name = f["name"]
        if name not in entry:
            if f.get("required"):
                return "field_required", {"values": (name,), "field": name}
            continue
        v = entry[name]
        if not _is(v, f["type"]):
            return "field_type", {"values": (name, f["type"]), "field": name, "expected": f["type"]}
        if "allowed" in f and v is not None and v not in f["allowed"]:
            return "field_not_allowed", {"values": (name, v), "field": name, "allowed": tuple(f["allowed"])}
    return None

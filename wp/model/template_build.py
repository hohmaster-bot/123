"""A template of the catalog (kind templates) read for one tier (package 87C S1; RULES/creation.md "Templates"). Qt-free, data in,
data out; nothing here names a family or an order.

An entry: {"group": "family" | "order", "text", "tiers": [{"id", "name", "experience", "text", "scores": {stat: n}, "abilities":
[entries like the abilities of a class], "skills": {skill id: tier}, "asks": [{"key", "kind", ...}]}, ...]}. A higher tier contains
the lower ones: an ability, a skill or an ask with the same id says only what is new. The price is that of the tier taken.
"""
from dataclasses import fields

from wp.model import template as tpl

ASK = tuple(f.name for f in fields(tpl.TemplateAsk) if f.name not in ("value", "label", "was"))


def tiers(entry):
    return tuple(entry.get("tiers") or ())


def tier(entry, tier_id):
    """The tier of an id, or None."""
    return next((t for t in tiers(entry) if t["id"] == tier_id), None)


def experience(entry, tier_id):
    return int((tier(entry, tier_id) or {}).get("experience", 0))


def _merged(rows, key):
    out = {}
    for row in rows:
        out[row[key]] = dict(out.get(row[key], {}), **row)
    return out


def parts(entry, tier_id):
    """{"name", "scores", "abilities": [...], "asks": [TemplateAsk, ...], "defaults": {key: value}} of a tier with everything the
    lower ones give; None = no such tier."""
    rows = tiers(entry)
    at = next((i for i, t in enumerate(rows) if t["id"] == tier_id), None)
    if at is None:
        return None
    used = rows[:at + 1]
    asks = _merged([a for t in used for a in t.get("asks") or ()], "key")
    skills = {k: v for t in used for k, v in (t.get("skills") or {}).items()}
    made = [tpl.TemplateAsk(**dict({k: tuple(v) if isinstance(v, (list, tuple)) else v for k, v in a.items() if k in ASK}))
            for a in asks.values()]
    made += [tpl.TemplateAsk(key=s, kind=tpl.FIXED, value=s, tier=t) for s, t in skills.items()]
    return {"name": rows[at].get("name", ""), "scores": {k: int(v) for t in used for k, v in (t.get("scores") or {}).items()},
            "abilities": list(_merged([a for t in used for a in t.get("abilities") or ()], "id").values()), "asks": tuple(made),
            "defaults": {k: str(a["value"]) for k, a in asks.items() if a.get("value")}}


def made_asks(rows):
    """The asks of a class ability (package 88)."""
    return tuple(tpl.TemplateAsk(**{k: tuple(v) if isinstance(v, (list, tuple)) else v for k, v in a.items() if k in ASK}) for a in rows)


def texts(entry, tier_id):
    """((name of the tier, its words), ...) up to this tier."""
    out = []
    for t in tiers(entry):
        out.append((t.get("name", ""), t.get("text", "")))
        if t["id"] == tier_id:
            break
    return tuple(out)

"""The needs of a feat and what they do to its price (queue task 60 A2 [OWNER]; RULES/training.md "The tree of the feats").

The tree: wp/catalog/data/feats_tree_catalog.json {feat id: {"branch", "depth", "parents", "reqs", "price", "url"}}. A need never
forbids: each one that is NOT met adds constant training.feat_need_cost to the price. needs(ch, fid) -> (Need, ...): met = True / False /
None (the program cannot know it: no addition, the player looks himself). What a need in words means for the sheet is data:
wp/rules_data/feat_needs.json. Another feat (a homebrew one, a metamagic one) is not in the tree: its price is its own."""
import functools
import io
import json
import os
from typing import Any, NamedTuple, Optional, Tuple

from wp.rules_data import rules as rd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = os.path.join(HERE, "catalog", "data", "feats_tree_catalog.json")
PATHS = os.path.join(HERE, "catalog", "data", "feats_paths_catalog.json")
WORDS = os.path.join(HERE, "rules_data", "feat_needs.json")
MORE = rd.ref("training.feat_need_cost")
SOURCE = "catalog:"
CASTER, CLASS = "caster", "class:"


class Need(NamedTuple):
    kind: str                          # stat / bab / feat / skill / level / group / text
    ref: Tuple[str, ...] = ()          # the stat, the skill, the class; the feats one of which is enough
    value: int = 0
    text: str = ""                     # the words of a need in words
    met: Optional[bool] = None


def _read(path):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


@functools.lru_cache(maxsize=1)
def tree():
    return _read(TREE)


@functools.lru_cache(maxsize=1)
def paths():
    return tuple(_read(PATHS)["paths"])


@functools.lru_cache(maxsize=1)
def words():
    return _read(WORDS)["words"]


def taken(ch):
    """The ids of the catalog feats the hero has; one taken several times stands once."""
    return {f.fid for f in ch.feats} | {f.source[len(SOURCE):] for f in ch.feats if f.source.startswith(SOURCE)}


def _names(ch, kind):
    from wp.model import races
    ci = ch.class_info
    found = (ch.class_id, ci.name if ci is not None else "") if kind == "class" else (ch.race_id, races.race_name(ch))
    return " ".join(str(x) for x in found).lower()


def _said(ch, check):
    """A need in words by its data; None = the program cannot know it."""
    from wp.model import grades, mastery
    kind, value = next(iter(check.items())) if check else ("", None)
    if kind == "shield":
        return grades.shield(ch) != "none"
    if kind == "group_level":              # some weapon group of this level
        return any(mastery.own_level(ch, e.gid) >= int(value) for e in ch.weapons)
    if kind == "group":                    # one of the groups whose names begin so
        titles = [(mastery.stored_title(ch, e.gid) or e.gid).lower() for e in ch.weapons]
        return any(t.startswith(tuple(value)) for t in titles)
    if kind in ("class", "race"):
        return any(w in _names(ch, kind) for w in value)
    if kind == "spellbook":
        from wp.model import classes as klass
        return klass.spellbook(ch)
    if kind == "size":
        from wp.model import size_view
        return size_view.size(ch) in value
    return None


def _met(ch, q, have):
    from wp.model import classes as klass
    from wp.model import derived_view as dv
    kind, value = q["kind"], q.get("value")
    if kind == "stat":
        return dv.ability_current(ch, q["id"]) >= value
    if kind == "bab":
        return klass.bab(ch) >= value
    if kind == "skill":
        s = dv.skill(ch, q["id"]) if any(x.name == q["id"] for x in ch.skills) else None
        return s is not None and s.ranks >= value
    if kind == "feat":
        return any(x in have for x in refs(q))
    if kind == "level":
        of = str(q.get("of", ""))
        if of == CASTER:
            return bool(klass.caster(ch)) and klass.caster_level(ch) >= value
        return of.startswith(CLASS) and of[len(CLASS):] in _names(ch, "class") and ch.level >= value
    return _said(ch, words().get(q.get("text", ""), {}))


def refs(q):
    out = []
    for key in ("id", "or_id"):
        v = q.get(key)
        out += v if isinstance(v, list) else [v] if v else []
    return tuple(out)


def _one(q, met):
    return Need(q["kind"], refs(q), int(q.get("value") or 0), str(q.get("text") or q.get("of") or ""), met)


def needs(ch, fid) -> Tuple[Need, ...]:
    """With the overrides of the character's rules only inside rd.using(ch)."""
    entry: Any = tree().get(fid)
    if entry is None:
        return ()
    have = taken(ch)
    return tuple(_one(q, _met(ch, q, have)) for q in entry["reqs"])


def missing(ch, fid):
    return sum(1 for n in needs(ch, fid) if n.met is False)


def price(ch, fid, cost):
    """The price of the entry and the addition for each need that is not met."""
    return int(cost) if ch is None else int(cost) + int(MORE) * missing(ch, fid)

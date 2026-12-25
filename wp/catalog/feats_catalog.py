"""Feat catalog shipped as data (RULES/catalog.md, training.md).

Default feats live in the catalog folder wp/catalog/data/feats/ (kind "feats", package 18; package 54: core.json +
classic.json = the PF1e metamagic feats). A feat copied into a
sheet keeps its flags (e.g. "finesse": attacks with finesse weapons may use Dex).
Feat price: entered by the author, default 200 (training.md); only source
"training" spends training points.
"""
import io
import json
import os
from dataclasses import dataclass, replace
from typing import Optional, Tuple

from wp.catalog import store as cs
from wp.core import natural as na
from wp.core import rerolls as rr
from wp.core import resource_types as rt
from wp.core.effects import Effect
from wp.core.rerolls import Reroll
from wp.core.formula import validate as validate_formula
from wp.model.class_types import Metamagic
from wp.rules_data import rules as rd

KIND = "feats"
DEFAULT_COST = rd.ref("training.feat_default_cost")
FINESSE = "finesse"


def granted(have, wanted, entries, holder, source):
    """The free feats an ability brings (package 38; package 87B: also of a class): catalog copies, cost 0, held by the
    ability `holder`; one the character has already is not brought again. An entry that is not given: KeyError."""
    from wp.model.character import Feat
    by = {x["id"]: x for x in entries or () if hasattr(x, "get") and x.get("id")}
    out = []
    for fid in wanted:
        if fid in have:
            continue
        t = from_entries([by[fid]]).templates[0]
        out.append(Feat(fid=fid, title=t.name, flags=t.flags, source=source, cost=0, effects=t.effects,
                        granted_maneuvers=t.granted_maneuvers, is_stance=t.is_stance, rerolls=t.rerolls, pools=t.pools,
                        natural_attacks=t.natural_attacks, metamagic=t.metamagic, text=t.desc, held_by="feat:" + holder))
    return tuple(out)


@dataclass(frozen=True)
class FeatTemplate:
    fid: str
    name: str
    name_en: str = ""
    desc: str = ""
    cost: int = rd.default("training.feat_default_cost")
    flags: Tuple[str, ...] = ()
    source: str = "default"
    effects: Tuple[Effect, ...] = ()   # copied to the sheet feat (package 11 D)
    granted_maneuvers: Tuple[str, ...] = ()
    is_stance: bool = False
    rerolls: Tuple[Reroll, ...] = ()   # package 38: reroll charges the feat grants
    pools: Tuple[rt.PoolGrant, ...] = ()   # package 68: the resources the feat brings
    natural_attacks: Tuple[na.NaturalAttack, ...] = ()   # package 76: claws, a tail ...
    metamagic: Optional[Metamagic] = None   # package 54: a metamagic feat (copied to the sheet feat)


@dataclass(frozen=True)
class FeatCatalog:
    templates: Tuple[FeatTemplate, ...] = ()

    def get(self, fid):
        for t in self.templates:
            if t.fid == fid:
                return t
        raise KeyError("no feat template %r" % (fid,))


EFFECT_KEYS = ("target", "value", "btype", "weapon", "dice", "note", "stat_mod", "multiplier", "block_type",
               "block_scope", "block_stats", "block_actions", "block_resources", "stacks",
               "condition", "situational", "scope", "cells")      # package 38: Endurance is situational


def _effect(d):
    """An effect in the catalog file: {"target": ..., "value": N | "stat_mod": "str", ...}."""
    unknown = set(d) - set(EFFECT_KEYS)
    if unknown:
        raise ValueError("unknown effect fields in the feat catalog: %s" % ", ".join(sorted(unknown)))
    d = {k: tuple(v) if isinstance(v, (list, tuple)) else v for k, v in d.items()}
    e = Effect(**d)
    if isinstance(e.value, str) and e.value != "all":
        validate_formula(e.value)          # a broken formula is refused when the catalog is read (package 14 C)
    return e


METAMAGIC_KEYS = ("name", "circle_up", "circle_up_max", "effect", "damage_percent", "damage_max")


def metamagic(d):
    """Package 54: the metamagic of a catalog feat ({"circle_up": 2, "effect": ..., "damage_percent": 150}) or None."""
    if not d:
        return None
    unknown = set(d) - set(METAMAGIC_KEYS)
    if unknown:
        raise ValueError("unknown metamagic fields in the feat catalog: %s" % ", ".join(sorted(unknown)))
    m = Metamagic(name=str(d.get("name", "")), circle_up=int(d.get("circle_up", 1)),
                  circle_up_max=int(d.get("circle_up_max", 0)), effect=str(d.get("effect", "")),
                  damage_percent=int(d.get("damage_percent", 100)), damage_max=bool(d.get("damage_max", False)))
    if m.circle_up < 0 or m.damage_percent < 0:
        raise ValueError("metamagic numbers cannot be negative")
    return m


def from_entries(entries):
    out = tuple(FeatTemplate(fid=f["id"], name=f["name"], name_en=f.get("name_en", ""),
                             desc=f.get("desc", ""), cost=int(f.get("cost", int(DEFAULT_COST))),
                             flags=tuple(f.get("flags", ())),
                             effects=tuple(_effect(e) for e in f.get("effects", ())),
                             granted_maneuvers=tuple(f.get("granted_maneuvers", ())),
                             is_stance=bool(f.get("is_stance", False)),
                             rerolls=rr.from_data(f.get("rerolls")), pools=rt.grants_from_data(f.get("pools")),
                             natural_attacks=na.from_data(f.get("natural_attacks")),
                             metamagic=metamagic(f.get("metamagic"))) for f in entries)
    ids = [t.fid for t in out]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate feat ids in the catalog file")
    return FeatCatalog(out)


def parse(text):
    """A feat catalog from the text of a catalog file of kind "feats"."""
    cat = cs.loads(text)
    if cat.kind != KIND:
        raise ValueError("not a WipeFinder feat catalog")
    return from_entries(cat.entries)


def load_default(user_folder=None):
    layers = cs.load_layers(KIND, user_folder) if user_folder else cs.Layers(cs.load_shipped(KIND), cs.Catalog(KIND))
    return from_entries([e for e, _ in cs.merged(layers)])


def add_template(catalog, template):
    if any(t.fid == template.fid for t in catalog.templates):
        raise ValueError("feat id already exists: %r" % (template.fid,))
    return replace(catalog, templates=catalog.templates + (replace(template, source="user"),))


def has_flag(ch, flag):
    """Does any feat on the sheet carry this flag?"""
    from wp.model import stance_view as stv
    return any(flag in f.flags and stv.reached(ch, f) for f in ch.feats)

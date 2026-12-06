"""Test helper (package 40 P3): the race steps of the older race tests on the new commands. A race is taken as its
ready pack (pack_add with the shipped pack resolved: wp/catalog/packs.py) and a race ability is bought from the
catalog (catalog_buy with its entry and the feats it grants). Nothing here computes a test number."""
import json

from wp.catalog import packs
from wp.catalog import store as cs

_GET = packs.shipped_get()
_AB = [json.loads(json.dumps(e)) for e in cs.load_shipped("race_abilities").entries]


def params(rid):
    """pack_add / pack_buy parameters of the shipped race pack rid."""
    return packs.shipped_params(rid)


def base_params(rid):
    """The shipped race pack without its priced traits (package 45, Q309: the packs hold them now): the race as the
    older race tests took it before buying a trait."""
    p = params(rid)
    p["entries"] = [x for x in p["entries"] if not int(x["entry"].get("price", 0) or 0)]
    return p


def pack(rid):
    return "pack_add", params(rid)


def entry(aid, race=None):
    """The catalog entry of a race ability by the id the character gets (ability_id or id)."""
    return next(e for e in _AB if e.get("ability_id", e["id"]) == aid and (race is None or e["race"] == race))


def ability(aid, race=None):
    """catalog_buy / catalog_add parameters of one race ability (with the feats it grants)."""
    e = entry(aid, race)
    grants = [g for g in (_GET("feats", f) for f in e.get("grants_feats", ())) if g is not None]
    return {"kind": "race_abilities", "entry": e, "grants": grants}


def cmd(aid, race=None):
    """The old buy_race_ability paid the price and took a free (price 0) ability too: catalog_buy for a priced
    ability, catalog_add for one without a price (a Mordon history)."""
    return "catalog_buy" if int(entry(aid, race).get("price", 0) or 0) else "catalog_add"


def buy(aid, race=None):
    return cmd(aid, race), ability(aid, race)

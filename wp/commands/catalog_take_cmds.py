"""Buy and Add of any catalog entry a character can hold (package 39 P3, owner decision 5, D38; RULES/catalog.md
"Buy and Add").

catalog_buy(kind, entry, grants, sub, units): pays the price of the entry in training points and checks its
    conditions (needs, limits, unlock); refused with the reason when the entry has no price (the kind has no price
    field in catalog_schemas.json "take", or the entry has none) or a condition fails.
catalog_add(kind, entry, grants, sub): free, no conditions (the journal result says added=free); only what makes the
    record impossible is refused (the same id already taken, a skill family without a sub-skill name). Package 40:
    the kind races is retired (packs are taken by pack_buy / pack_add).
The entry comes from the catalog (the Session / UI gives it); grants = the catalog entries of the feats
a race ability grants for free (Wall of Bones -> Toughness). The source of what was taken is recorded as usual: a race
ability race:<its race>, everything else catalog:<entry id>. Both are commands: validation, journal, undo.
Kinds: catalog_schemas.json "take" (feats, race_abilities, trainings, items, statuses, skills; packs: pack_cmds).
"""
from dataclasses import replace

from wp.catalog import convert
from wp.catalog import feats_catalog as fcat
from wp.catalog import race_catalog as rcat
from wp.catalog import schema
from wp.catalog import skills_catalog as sc
from wp.commands.base import CommandError, command, commit
from wp.commands.race_cmds import _granted
from wp.core import training as tr
from wp.model import ids
from wp.model import races
from wp.model import trainings as trn
from wp.model.character import Feat
from wp.model.training_taken import TrainingTaken

CATALOG = "catalog:"
PACKS = "packs"                        # package 40: taken by pack_buy / pack_add (wp/commands/pack_cmds.py)
FREE = "free"


def _entry(kind, entry):
    if kind not in schema.TAKE or kind == PACKS:
        raise CommandError("a character does not take %s entries" % (kind,), "kind_not_taken", values=(kind,))
    if not entry or not isinstance(entry, dict) or not entry.get("id"):
        raise CommandError("no catalog entry given", "no_entry_given")
    return entry


def price(kind, entry):
    """The price in training points, or None (no price: Buy is impossible)."""
    field = schema.TAKE.get(kind, {}).get("price")
    if not field:
        return None
    if kind == "feats":
        return fcat.from_entries([entry]).templates[0].cost
    v = entry.get(field)
    return v if v not in (None, "", 0) else None


def _feat(ch, entry, cost):
    if any(f.fid == entry["id"] for f in ch.feats):
        raise CommandError("feat already on the sheet: %s" % entry["id"], "feat_already_sheet", values=(entry["id"],))
    t = fcat.from_entries([entry]).templates[0]
    feat = Feat(fid=t.fid, title=t.name, flags=t.flags, source=CATALOG + t.fid, cost=cost, effects=t.effects,
                granted_maneuvers=t.granted_maneuvers, is_stance=t.is_stance, rerolls=t.rerolls)
    return replace(ch, feats=ch.feats + (feat,))


def _race_ability(ch, entry, grants, cost, check):
    a, rid = rcat.ability(entry), entry.get("race", "")
    if any(f.fid == a["id"] for f in ch.feats):
        raise CommandError("already taken: %s" % a["id"], "feat_already_sheet", values=(a["id"],))
    need = a.get("needs", "")
    if check and need and not any(f.fid == need for f in ch.feats):
        raise CommandError("%s needs %s first" % (a["id"], need), "needs_ability", values=(a["id"], need))
    granted = _granted(ch, a, grants, rid)
    new = races.take_ability(ch, rid, a, cost)     # package 40: with its statuses, pools, quirks, languages, speed
    feat = new.feats[-1]
    feat = replace(feat, brought=feat.brought + tuple("feats:" + g.fid for g in granted))
    return replace(new, feats=new.feats[:-1] + (feat,) + granted)


def _training(ch, entry, check):
    have = trn.units(ch, entry["id"])
    if check:
        ok, why = trn.unlocked(ch, entry)
        if not ok:
            raise CommandError("the training %s is locked" % entry["id"], "training_locked",
                               values=(entry["id"],) + tuple(why[1]))
        cap = trn.limit(ch, entry)
        if cap is not None and have + 1 > cap:
            raise CommandError("the limit of %s is %d units" % (entry["id"], cap), "training_limit",
                               values=(entry["id"], cap, have))
    old = trn.taken(ch, entry["id"])
    if old is not None:
        return replace(ch, trainings=tuple(replace(t, units=have + 1) if t.tid == entry["id"] else t
                                           for t in ch.trainings))
    rec = TrainingTaken(entry["id"], entry.get("name", entry["id"]), 1,
                        tuple(convert.effect(x) for x in entry.get("effects", ())), entry.get("module", ""))
    return replace(ch, trainings=ch.trainings + (rec,))


def _item(ch, entry):
    item = convert.item_from_entry(entry, ids.make_id(entry["name"], (i.iid for i in ch.items)))
    return replace(ch, items=ch.items + (item,))


def _status(ch, entry):
    st = convert.status_from_entry(entry, ids.make_id(entry["name"], (s.sid for s in ch.statuses)))
    return replace(ch, statuses=ch.statuses + (st,))


def _skill(ch, entry, sub):
    try:
        skill = sc.make_skill(sc.from_entries([entry]), entry["id"], sub or "")
    except ValueError as e:
        raise CommandError(str(e), "skill_needs_sub", values=(entry["id"],))
    if any(s.name == skill.name for s in ch.skills):
        raise CommandError("skill already on the sheet: %s" % skill.name, "skill_already_sheet", values=(skill.name,))
    return replace(ch, skills=ch.skills + (skill,))


def taken(ch, kind, entry, grants=(), sub="", cost=0, check=False):
    """The character with the entry added (no payment)."""
    if kind == "feats":
        return _feat(ch, entry, cost)
    if kind == "race_abilities":
        return _race_ability(ch, entry, grants, cost, check)
    if kind == "trainings":
        return _training(ch, entry, check)
    if kind == "items":
        return _item(ch, entry)
    if kind == "statuses":
        return _status(ch, entry)
    if kind == "skills":
        return _skill(ch, entry, sub)
    raise CommandError("a character does not take %s entries one by one" % (kind,), "kind_not_taken", values=(kind,))


@command
def catalog_buy(ch, kind="", entry=None, grants=(), sub=""):
    e = _entry(kind, entry)
    cost = price(kind, e)
    if cost is None:
        raise CommandError("%s has no price in training" % e["id"], "no_price", values=(e["id"],))
    if kind == "trainings":
        cost = trn.price(ch, e)
    new = taken(ch, kind, e, grants, sub, int(cost), check=True)
    try:
        left = tr.pay(ch.training, int(cost), tr.TRAINING)
    except ValueError as err:
        raise CommandError(str(err), "rule_refused")
    return commit(replace(new, training=left), "catalog_buy", "%s %s for %d" % (kind, e["id"], int(cost)),
                  {"kind": kind, "id": e["id"], "cost": int(cost)})


@command
def catalog_add(ch, kind="", entry=None, grants=(), sub=""):
    e = _entry(kind, entry)
    new = taken(ch, kind, e, grants, sub)
    return commit(new, "catalog_add", "%s %s added free" % (kind, e["id"]),
                  {"kind": kind, "id": e["id"], "added": FREE})

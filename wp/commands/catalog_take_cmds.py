"""Buy and Add of any catalog entry a character can hold (package 39 P3, owner decision 5, D38; RULES/catalog.md
"Buy and Add").

catalog_buy(kind, entry, grants, sub, units): pays the price of the entry in training points and checks its
    conditions (needs, limits, unlock); refused with the reason when the entry has no price (the kind has no price
    field in catalog_schemas.json "take", or the entry has none) or a condition fails.
    Package 69: a kind with a money price (the "money" field of "take": weapons, armor and shields) is paid from the
    line "Den'gi" (model/money.py): it may go below 0 (the warning money_negative), no training is spent.
catalog_add(kind, entry, grants, sub): free, no conditions (the journal result says added=free); only what makes the
    record impossible is refused (the same id already taken, a skill family without a sub-skill name). Package 40:
    the kind races is retired (packs are taken by pack_buy / pack_add).
The entry comes from the catalog (the Session / UI gives it); grants = the catalog entries of the feats
a race ability grants for free (Wall of Bones -> Toughness). The source of what was taken is recorded as usual: a race
ability race:<its race>, everything else catalog:<entry id>. Both are commands: validation, journal, undo.
Kinds: catalog_schemas.json "take" (feats, race_abilities, trainings, items, statuses, skills; packs: pack_cmds).
Package 42 P4 (Q304): weapons, armor_shields -> an inventory item with the stored fields of the card (levels = the
qualification levels of the weapons catalog meta; no weapon group mechanics); spells -> the spell list (Spell: id,
name, circle, classes, text, source; Buy pays the new spell price of learn_spell).
Package 45 (RULES/classes.md): classes -> the class of the character (set like set_class: the snapshot ClassInfo;
the same class again is skipped, another class is refused: no multiclass); class_abilities -> a feat with source
class:<class id> and everything it carries (as a race ability). The app WARNS and never blocks a class ability:
its "needs", choice group count and minimum level are never checked here (wp/model/class_view.warnings; the result
of catalog_add / catalog_buy lists them).
"""
from dataclasses import replace

from wp.catalog import class_catalog as ccat
from wp.catalog import convert
from wp.catalog import feats_catalog as fcat
from wp.catalog import race_catalog as rcat
from wp.catalog import schema
from wp.catalog import skills_catalog as sc
from wp.commands.base import CommandError, command, commit, pay_training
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


def price(kind, entry, ch=None):
    """The price in training points, or None (no price: Buy is impossible)."""
    if schema.TAKE.get(kind, {}).get("price_rule") == "learn_spell" and ch is not None:
        from wp.commands.spell_cmds import new_spell_price
        return new_spell_price(ch, _circle(entry))
    field = schema.TAKE.get(kind, {}).get("price")
    if not field:
        return None
    if kind == "feats":
        return fcat.from_entries([entry]).templates[0].cost
    v = entry.get(field)
    return v if v not in (None, "", 0) else None


def money_price(kind, entry):
    """Package 69: the price in silver (the line "Den'gi"), or None: no money price known."""
    from wp.model import money
    return money.price_of(entry, schema.TAKE.get(kind, {}).get("money"))


def _feat(ch, entry, cost):
    if any(f.fid == entry["id"] for f in ch.feats):
        raise CommandError("feat already on the sheet: %s" % entry["id"], "feat_already_sheet", values=(entry["id"],))
    t = fcat.from_entries([entry]).templates[0]
    feat = Feat(fid=t.fid, title=t.name, flags=t.flags, source=CATALOG + t.fid, cost=cost, effects=t.effects,
                granted_maneuvers=t.granted_maneuvers, is_stance=t.is_stance, rerolls=t.rerolls, pools=t.pools, metamagic=t.metamagic)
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


def _class_ability(ch, entry, cost):
    a, cid = ccat.ability(entry), entry.get("class", "")
    have = {f.fid for f in ch.feats}
    if a["id"] in have and a.get("repeatable"):     # package 45: Izuchenie magii, Zona pomeh may be taken again
        n = 1                                        # the copies: <id>_2, <id>_3 ...
        while n == 1 or "%s_%d" % (a["id"], n) in have:
            n += 1
        a["id"] = "%s_%d" % (a["id"], n)
    if a["id"] in have:
        raise CommandError("already taken: %s" % a["id"], "feat_already_sheet", values=(a["id"],))
    return races.take_ability(ch, cid, a, cost, source=ccat.source_of(cid))


def _class(ch, entry):
    from wp.commands.class_cmds import class_info
    if ch.class_id == entry["id"]:
        raise CommandError("the class %s is already taken" % entry["id"], "class_already_taken", values=(entry["id"],))
    if ch.class_id:
        raise CommandError("the character already has the class %s (no multiclass)" % ch.class_id, "class_other",
                           values=(ch.class_id, entry["id"]))
    return replace(ch, class_id=entry["id"], class_info=class_info(entry))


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


def _id_name(entry):
    """The name an id is made from: the English name of a renamed shipped entry (package 60: ids stay as before)."""
    return entry.get("name_en") or entry["name"]


def _item(ch, entry):
    item = convert.item_from_entry(entry, ids.make_id(_id_name(entry), (i.iid for i in ch.items)))
    return _laid(ch, item)


def _laid(ch, item):
    """A new item in its place: without a slot = at the base (package 69, Q482)."""
    from wp.commands import container_cmds as cc
    return replace(ch, items=ch.items + (cc.laid(item)[0],))


def _new_iid(ch, entry):
    return ids.make_id(_id_name(entry), (i.iid for i in ch.items))


def _weapon(ch, entry, levels):
    from wp.catalog import weapons_catalog as wcat
    try:
        cat = wcat.from_entries((), [entry], dict(levels) if levels else _levels())
    except (KeyError, ValueError) as e:
        raise CommandError("bad weapon entry %s: %s" % (entry["id"], e), "bad_entry", values=(entry["id"],))
    return _laid(ch, replace(wcat.make_item(cat, entry["id"], _new_iid(ch, entry)), source=CATALOG + entry["id"]))


def _levels():
    from wp.catalog import store as cs
    from wp.catalog import weapons_catalog as wcat
    return wcat.qualification_levels(cs.Layers(cs.load_shipped("weapons"), None))


def _armor(ch, entry):
    from wp.catalog import armor_catalog as acat
    try:
        row = acat._row(entry)
    except (KeyError, ValueError) as e:
        raise CommandError("bad armor entry %s: %s" % (entry["id"], e), "bad_entry", values=(entry["id"],))
    return _laid(ch, replace(acat.make_item(row, _new_iid(ch, entry)), source=CATALOG + entry["id"]))


def _circle(entry):
    try:
        return int(entry.get("circle", 0))
    except (TypeError, ValueError):
        raise CommandError("bad circle of %s" % entry["id"], "bad_entry", values=(entry["id"],))


def _spell(ch, entry, cost):
    from wp.model.character import Spell
    if any(s.source == CATALOG + entry["id"] for s in ch.spells):
        raise CommandError("spell already in the list: %s" % entry["id"], "spell_already_taken", values=(entry["id"],))
    sp = Spell(ids.make_id(entry["name"], (s.spid for s in ch.spells)), entry["name"], _circle(entry),
               CATALOG + entry["id"], int(cost), classes=tuple(str(c) for c in entry.get("classes", ())),
               text=str(entry.get("description", "")), mana_cost=_mana(entry), damage=_damage(entry),
               status_block=status_block(entry),
               **{k: str(entry.get(k, "") or "") for k in SPELL_CARD})
    return replace(ch, spells=ch.spells + (sp,))


SPELL_CARD = ("school", "casting_time", "components", "range", "target", "area", "duration", "save", "sr", "book",
              "levels")


def _damage(entry):
    """Package 54: the damage components of a catalog spell (a list of dicts) as SpellDamage records."""
    from wp.commands.spell_cmds import damage_component
    return tuple(damage_component(d) for d in entry.get("damage", ()) or ())


def status_block(entry):
    """Package 56: the status block of a catalog spell (a list of dicts) as SpellStatus records (unknown keys
    dropped: no migrations)."""
    from wp.model.class_types import SpellStatus
    keys = set(SpellStatus.__dataclass_fields__)
    return tuple(SpellStatus(**{k: _block_value(k, v) for k, v in dict(d).items() if k in keys})
                 for d in entry.get("status_block", ()) or ())


BLOCK_FLAGS = ("keep_on_long_rest",)  # package 63: the yes / no fields of a status block row (the rest are texts)


def _block_value(key, v):
    if key in BLOCK_FLAGS:
        return v is True or str(v).strip().lower() in ("true", "1", "yes")
    return str(v)


def _mana(entry):
    v = entry.get("mana_cost")
    return None if v is None else int(v)


def _status(ch, entry):
    st = convert.status_from_entry(entry, ids.make_id(_id_name(entry), (s.sid for s in ch.statuses)))
    return replace(ch, statuses=ch.statuses + (st,))


def _skill(ch, entry, sub):
    try:
        skill = sc.make_skill(sc.from_entries([entry]), entry["id"], sub or "")
    except ValueError as e:
        raise CommandError(str(e), "skill_needs_sub", values=(entry["id"],))
    if any(s.name == skill.name for s in ch.skills):
        raise CommandError("skill already on the sheet: %s" % skill.name, "skill_already_sheet", values=(skill.name,))
    return replace(ch, skills=ch.skills + (skill,))


def taken(ch, kind, entry, grants=(), sub="", cost=0, check=False, levels=None):
    """The character with the entry added (no payment)."""
    if kind == "weapons":
        return _weapon(ch, entry, levels)
    if kind == "armor_shields":
        return _armor(ch, entry)
    if kind == "spells":
        return _spell(ch, entry, cost)
    if kind == "feats":
        return _feat(ch, entry, cost)
    if kind == "race_abilities":
        return _race_ability(ch, entry, grants, cost, check)
    if kind == "class_abilities":
        return _class_ability(ch, entry, cost)
    if kind == "classes":
        return _class(ch, entry)
    if kind == "mechanics":                  # package 47: the rule set (mechanics_cmds)
        from wp.commands import mechanics_cmds
        return mechanics_cmds.taken(ch, entry)
    if kind == "summon_templates":           # package 48: Add of a template = summon it (summon_cmds)
        from wp.commands import summon_cmds
        return summon_cmds.taken(ch, entry)
    if kind == "trainings":
        return _training(ch, entry, check)
    if kind == "items":
        return _item(ch, entry)
    if kind == "statuses":
        return _status(ch, entry)
    if kind == "skills":
        return _skill(ch, entry, sub)
    raise CommandError("a character does not take %s entries one by one" % (kind,), "kind_not_taken", values=(kind,))


def _with_circle(kind, e, circle):
    """Package 54 (owner decision 5: "Esli dobavlyaesh' sebe spell, prosto vybiraj, kakim krugom ego zanesti"): a spell
    taken at the chosen circle (None = the catalog circle); the price and the cast cost follow it; never refused by
    the class."""
    if kind != "spells" or circle is None:
        return e
    from wp.core import magic as mg
    if not mg.valid_circle(int(circle)):
        raise CommandError("circle must be 0..%d" % mg.CIRCLES[-1], "circle_out_of_range", values=(mg.CIRCLES[-1],))
    return dict(e, circle=int(circle))


def purchase_of(kind, e):
    """Package 55 (GP07, Q356): the purchase command of a catalog training that runs one ("purchase"), or ""."""
    return str(e.get("purchase") or "") if kind == "trainings" and isinstance(e, dict) else ""


def run_purchase(ch, e, params=None):
    """The catalog training runs THE purchase command (DESIGN.md 7, one code path): its fixed params + the player's
    inputs; the command keeps every rule (price, refusal) and writes the journal."""
    from wp.commands.base import REGISTRY
    cmd = purchase_of("trainings", e)
    if cmd not in REGISTRY:
        raise CommandError("no purchase %r" % (cmd,), "not_found", values=("purchases", cmd))
    p = dict(e.get("params") or {})
    p.update(dict(params or {}))
    return REGISTRY[cmd](ch, **p)


@command
def catalog_buy(ch, kind="", entry=None, grants=(), sub="", levels=None, circle=None, params=None):
    e = _with_circle(kind, _entry(kind, entry), circle)
    if purchase_of(kind, e):
        return run_purchase(ch, e, params)
    if schema.TAKE[kind].get("money"):
        return _buy_for_money(ch, kind, e, levels)
    cost = price(kind, e, ch)
    if cost is None:
        raise CommandError("%s has no price in training" % e["id"], "no_price",
                           values=(e.get("name") or e["id"],))      # package 50 (GP67): the name the player reads
    if kind == "trainings":
        cost = trn.price(ch, e)
    new = taken(ch, kind, e, grants, sub, int(cost), check=True, levels=levels)
    left = pay_training(ch.training, int(cost), tr.TRAINING)
    return commit(replace(new, training=left), "catalog_buy", "%s %s for %d" % (kind, e["id"], int(cost)),
                  dict({"kind": kind, "id": e["id"], "cost": int(cost)}, **_warned(new, kind, ch)))


def _buy_for_money(ch, kind, e, levels):
    from wp.model import money
    silver = money_price(kind, e)
    if silver is None:
        raise CommandError("%s has no price in money" % e["id"], "no_money_price", values=(e.get("name") or e["id"],))
    new = taken(ch, kind, e, check=True, levels=levels)
    new = replace(new, money=ch.money - silver)
    warn = list(_warned(new, kind, ch).get("warnings", ())) + (["money_negative"] if new.money < 0 else [])
    return commit(new, "catalog_buy", "%s %s for %d silver" % (kind, e["id"], silver),
                  dict({"kind": kind, "id": e["id"], "silver": silver, "gold": money.text(silver)}, **({"warnings": warn} if warn else {})))


@command
def catalog_add(ch, kind="", entry=None, grants=(), sub="", levels=None, circle=None):
    e = _with_circle(kind, _entry(kind, entry), circle)
    if purchase_of(kind, e):            # package 55: a purchase is bought (Buy); a free change is the sheet editor
        raise CommandError("%s is a purchase: Buy runs it" % e["id"], "purchase_entry", values=(e.get("name", e["id"]),))
    new = taken(ch, kind, e, grants, sub, levels=levels)
    return commit(new, "catalog_add", "%s %s added free" % (kind, e["id"]),
                  dict({"kind": kind, "id": e["id"], "added": FREE}, **_warned(new, kind, ch)))


def _warned(ch, kind, before=None):
    """{"warnings": ...} after a class ability is taken (package 45: warn, never block), else {}. Package 47: a rule
    set switched after one was chosen warns rules_change."""
    if kind == "mechanics":
        from wp.commands import mechanics_cmds
        return mechanics_cmds.warned(before, ch)
    if kind == "spells":                       # package 54: a spell above the max circle warns
        from wp.commands.spell_cmds import circle_warnings
        w = circle_warnings(ch, ch.spells[-1].circle) if ch.spells else ()
        return {"warnings": w} if w else {}
    if kind in ("items", "weapons", "armor_shields"):
        from wp.model import items as itm
        return {"warnings": ["base_item_at_base"]} if itm.base_item(ch.items[-1]) else {}
    if kind not in ("class_abilities", "classes"):
        return {}
    from wp.model import class_view
    w = class_view.warnings(ch)
    return {"warnings": w} if w else {}

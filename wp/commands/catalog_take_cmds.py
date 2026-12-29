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
from wp.catalog import item_fields as itf
from wp.catalog import race_catalog as rcat
from wp.catalog import schema
from wp.catalog import skills_catalog as sc
from wp.commands.base import CommandError, command, commit, condition, is_gift, pay_money, pay_training
from wp.commands.race_cmds import _granted, with_granted
from wp.core import decimals as dc
from wp.core import training as tr
from wp.model import ids
from wp.model import races
from wp.model import rule_set as rs
from wp.model import switches as sw
from wp.model import trainings as trn
from wp.model.character import Feat
from wp.model.class_types import ClassActive
from wp.model.spell_blocks import from_entry as status_block
from wp.model.training_taken import TrainingTaken
from wp.rules_data import rules as rd

CATALOG = "catalog:"
PACKS = "packs"                        # package 40: taken by pack_buy / pack_add (wp/commands/pack_cmds.py)
FREE = "free"
NO_CHECK = rd.ref("shop.no_check_percent")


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
    """The price in money (the line "Den'gi", a plain number), or None: the entry has no price."""
    from wp.model import money
    return money.price_of(entry, schema.TAKE.get(kind, {}).get("money"))


def no_check(cost):
    """The price of a common shop without the check."""
    return dc.price(cost * NO_CHECK / sw.PCT)


def unchecked_price(kind, entry):
    """Package 93 5.6: what a thing of a common shop costs without the check; None = it is no such thing."""
    cost = money_price(kind, entry) if entry.get("shop") else None
    return None if cost is None else no_check(cost)


def _food(ch, entry):
    """Package 93 5.6: a catalog thing that is food goes into the line "Food", not into the bag as a thing."""
    return replace(ch, food_count=ch.food_count + int(entry["food"]))


def _feat(ch, entry, cost):
    if any(f.fid == entry["id"] for f in ch.feats):
        raise CommandError("feat already on the sheet: %s" % entry["id"], "feat_already_sheet", values=(entry["id"],))
    t = fcat.from_entries([entry]).templates[0]
    try:
        usage, actives = use_of(entry, t.fid, t.name)
    except (KeyError, ValueError, TypeError, AttributeError) as e:
        raise CommandError("bad entry %s: %s" % (entry["id"], e), "bad_entry", values=(entry["id"],))
    feat = Feat(fid=t.fid, title=t.name, flags=t.flags, source=CATALOG + t.fid, cost=cost, effects=t.effects,
                granted_maneuvers=t.granted_maneuvers, is_stance=t.is_stance, rerolls=t.rerolls, pools=t.pools,
                natural_attacks=t.natural_attacks, metamagic=t.metamagic, usage=usage, actives=actives, text=t.desc,
                moves=bool(entry.get("moves", False)))
    from wp.model import races                 # package 93: a feat brings its statuses (a switch at the attacks) like an ability
    have = {s.sid for s in ch.statuses}
    new = tuple(races._status("", d, CATALOG + t.fid) for d in entry.get("statuses", ()) if d["id"] not in have)
    feat = replace(feat, brought=tuple("statuses:" + s.sid for s in new))
    return replace(ch, feats=ch.feats + (feat,), statuses=ch.statuses + new)


def use_of(entry, fid, name):
    """Package 79b (RULES/resources.md "Cost of a use"): the charges and the "use" button of an own ability from its
    entry ("usage", "use_cost"): the button is an ordinary active, so it spends exactly what the entry says."""
    usage = itf.decode("usage", entry.get("usage"))
    cost = entry.get("use_cost") or {}
    what, n = str(cost.get("resource", "")), int(cost.get("amount", 1))
    if not what:
        return usage, ()
    if what == "charges":
        spend = "feat:" + fid
    elif what in ("mana", "spirit"):
        spend = "res:%s:%d" % (what, n)
    elif what == "slots":
        spend = "res:slots:%d:%d" % (int(cost.get("circle", 0)), n)
    elif what in ("pool", "grant"):                  # a resource of the sheet / the one this ability brings
        spend = "%s:%s:%d" % (what, cost.get("pool", ""), n)
    else:
        raise ValueError("unknown cost %r" % what)
    return usage, (ClassActive("use", name, "", spend),)


def _race_ability(ch, entry, grants, cost, check):
    a, rid = rcat.ability(entry), entry.get("race", "")
    if any(f.fid == a["id"] for f in ch.feats):
        raise CommandError("already taken: %s" % a["id"], "feat_already_sheet", values=(a["id"],))
    need = a.get("needs", "")
    if check and need and not any(f.fid == need for f in ch.feats):
        condition("%s needs %s first" % (a["id"], need), "needs_ability", values=(a["id"], need))
    granted = _granted(ch, a, grants, rid)
    new = races.take_ability(ch, rid, a, cost)     # package 40: with its statuses, pools, quirks, languages, speed
    return with_granted(new, granted)


def _class_ability(ch, entry, cost, grants=()):
    a, cid = ccat.ability(entry), entry.get("class", "")
    have = {f.fid for f in ch.feats}
    if a["id"] in have and a.get("repeatable"):     # package 45: Izuchenie magii, Zona pomeh may be taken again
        n = 1                                        # the copies: <id>_2, <id>_3 ...
        while n == 1 or "%s_%d" % (a["id"], n) in have:
            n += 1
        a["id"] = "%s_%d" % (a["id"], n)
    if a["id"] in have:
        raise CommandError("already taken: %s" % a["id"], "feat_already_sheet", values=(a["id"],))
    source = ccat.source_of(cid)
    for b in a.get("brings", ()):                  # package 89B: the first talent of a branch opens its base ability
        base = next((g for g in grants or () if g.get("id") == b), None)
        if b not in have and base is not None:
            ch = races.take_ability(ch, cid, ccat.ability(base), 0, source=source)
    granted = _granted(ch, a, grants, source=source)       # package 87B: a class brings its feats by itself too
    return with_granted(races.take_ability(ch, cid, a, cost, source=source), granted)


def _class(ch, entry):
    from wp.commands.class_cmds import class_info, first_die
    if ch.class_id == entry["id"]:
        raise CommandError("the class %s is already taken" % entry["id"], "class_already_taken", values=(entry["id"],))
    if ch.class_id:
        raise CommandError("the character already has the class %s (no multiclass)" % ch.class_id, "class_other",
                           values=(ch.class_id, entry["id"]))
    return first_die(ch, replace(ch, class_id=entry["id"], class_info=class_info(entry)))


def _training(ch, entry, check):
    have = trn.units(ch, entry["id"])
    if check:
        ok, why = trn.unlocked(ch, entry)
        if not ok:
            condition("the training %s is locked" % entry["id"], "training_locked",
                      values=(entry["id"],) + tuple(why[1]))
        cap = trn.limit(ch, entry)
        if cap is not None and have + 1 > cap:
            condition("the limit of %s is %d units" % (entry["id"], cap), "training_limit",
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


def _laid(ch, item):
    """A new item in its place (container_cmds.laid, package 70)."""
    from wp.commands import container_cmds as cc
    return replace(ch, items=ch.items + (cc.laid(item),))


def _new_iid(ch, entry):
    return ids.make_id(_id_name(entry), (i.iid for i in ch.items))


def _weapon(ch, entry, levels):
    return _built(ch, "weapons", entry, levels)


def _built(ch, kind, entry, levels=None):
    try:
        item = convert.entry_to_item(kind, entry, _new_iid(ch, entry), levels)
    except (KeyError, ValueError, TypeError, AttributeError) as e:
        raise CommandError("bad entry %s: %s" % (entry["id"], e), "bad_entry", values=(entry["id"],))
    from wp.commands.edit_cmds import with_group
    return _laid(ch, with_group(item))


def _circle(entry):
    try:
        return int(entry.get("circle", 0))
    except (TypeError, ValueError):
        raise CommandError("bad circle of %s" % entry["id"], "bad_entry", values=(entry["id"],))


def _spell(ch, entry, cost):
    from wp.model.character import Spell
    if any(s.source == CATALOG + entry["id"] for s in ch.spells):
        raise CommandError("spell already in the list: %s" % entry["id"], "spell_already_taken", values=(entry.get("name") or entry["id"],))
    usage, spend = spell_cost_of(entry)
    sp = Spell(ids.make_id(entry["name"], (s.spid for s in ch.spells)), entry["name"], _circle(entry),
               CATALOG + entry["id"], int(cost), classes=tuple(str(c) for c in entry.get("classes", ())),
               text=str(entry.get("description", "")), mana_cost=_mana(entry), damage=_damage(entry),
               status_block=status_block(entry), use_cost=spend, usage=usage, moves=bool(entry.get("moves", False)),
               hit=str(entry.get("hit") or ""), counts_attack=entry.get("counts_attack"),
               pools=itf.decode("pools", entry.get("pools") or ()),
               **{k: str(entry.get(k, "") or "") for k in SPELL_CARD})
    return replace(ch, spells=ch.spells + (sp,))


def spell_cost_of(entry):
    """Package 80: (the charges, what a cast spends instead of mana) of a spell entry; (None, "") = mana."""
    usage = itf.decode("usage", entry.get("usage"))
    cost = entry.get("use_cost") or {}
    what, n = str(cost.get("resource", "")), int(cost.get("amount", 1))
    if not what:
        return None, ""
    if what == "charges":
        return usage, "charges"
    if what in ("pool", "grant"):
        return usage, "%s:%s:%d" % (what, cost.get("pool", ""), n)
    raise CommandError("bad entry %s: unknown cost %r" % (entry["id"], what), "bad_entry", values=(entry["id"],))


SPELL_CARD = ("school", "casting_time", "components", "range", "target", "area", "duration", "save", "sr", "book",
              "levels")


def _damage(entry):
    """Package 54: the damage components of a catalog spell (a list of dicts) as SpellDamage records."""
    from wp.commands.spell_cmds import damage_component
    return tuple(damage_component(d) for d in entry.get("damage", ()) or ())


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


def _weapon_group(ch, entry, parents):
    """Package 78 (weapons.md "Training any group"): the group on the sheet at level 0; level 0 gives nothing."""
    from wp.commands import mastery_cmds as mc
    from wp.model import mastery as mst
    name = entry.get("name", entry["id"])
    if entry.get("basic"):
        raise CommandError("group Basic/simple cannot be trained", "group_basic_simple_cannot")
    if mst.node(ch, entry["id"]) is not None:
        raise CommandError("group already on the sheet: %s" % entry["id"], "group_already_sheet", values=(name,))
    return mc.ensure_node(ch, entry["id"], entry, parents)


def _brought(ch, statuses):
    """Package 78 (gear.md "Item codes / sharing"): the item taken last brings the statuses it names. Each goes to the
    sheet, inactive, unless it is there already; the item then names the record that is on the sheet."""
    ids_ = {}
    for e in statuses or ():
        ref = str(e.get("id") or "")
        have = next((s for s in ch.statuses if s.sid == ref), None) or next(
            (s for s in ch.statuses if s.source == CATALOG + ref), None)
        if have is None:
            try:
                have = convert.status_from_entry(e, ref)
            except (KeyError, ValueError, TypeError, AttributeError) as err:
                raise CommandError("bad entry %s: %s" % (ref, err), "bad_entry", values=(ref,))
            ch = replace(ch, statuses=ch.statuses + (have,))
        ids_[ref] = have.sid
    it = ch.items[-1]
    triggers = tuple(replace(t, target=ids_.get(t.target, t.target)) if t.action == "add_status" else t
                     for t in it.triggers)
    new = replace(it, on_use_status=ids_.get(it.on_use_status, it.on_use_status),
                  aftermath=ids_.get(it.aftermath, it.aftermath), triggers=triggers)
    return replace(ch, items=ch.items[:-1] + (new,))


def taken(ch, kind, entry, grants=(), sub="", cost=0, check=False, levels=None, parents=(), statuses=()):
    """The character with the entry added (no payment)."""
    if entry.get("food"):
        return _food(ch, entry)
    if kind in convert.ITEM_KINDS:
        new = _weapon(ch, entry, levels) if kind == "weapons" else _built(ch, kind, entry)
        return _brought(new, statuses)
    if kind == "weapon_groups":
        return _weapon_group(ch, entry, parents)
    if kind == "spells":
        return _spell(ch, entry, cost)
    if kind == "feats":
        return _feat(ch, entry, cost)
    if kind == "race_abilities":
        return _race_ability(ch, entry, grants, cost, check)
    if kind == "class_abilities":
        return _class_ability(ch, entry, cost, grants)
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
    if kind == "organizations":              # package 84 A: a brand card (free)
        from wp.commands import org_cmds
        new, org = org_cmds.taken(ch, entry)
        if new is ch:
            raise CommandError("%s is already on the sheet" % org.name, "org_taken", values=(org.name,))
        return new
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
def catalog_buy(ch, kind="", entry=None, grants=(), sub="", levels=None, circle=None, params=None, parents=(),
                statuses=(), organisation=None, unchecked=False):
    e = _with_circle(kind, _entry(kind, entry), circle)
    if purchase_of(kind, e):
        return run_purchase(ch, e, params)
    if schema.TAKE[kind].get("money"):
        return _buy_for_money(ch, kind, e, levels, statuses, organisation, unchecked)
    cost = price(kind, e, ch)
    if cost is None:
        if not is_gift():
            raise CommandError("%s has no price in training" % e["id"], "no_price",
                               values=(e.get("name") or e["id"],))  # package 50 (GP67): the name the player reads
        cost = 0
    elif kind == "trainings":
        cost = trn.price(ch, e)
    new = branded(ch, taken(ch, kind, e, grants, sub, int(cost), check=True, levels=levels), organisation)
    left = pay_training(ch.training, int(cost), tr.TRAINING)
    return commit(replace(new, training=left), "catalog_buy", "%s %s for %d" % (kind, e["id"], int(cost)),
                  dict({"kind": kind, "id": e["id"], "cost": int(cost)}, **_warned(new, kind, ch, e)))


def branded(before, after, organisation):
    """The things the take added get the card of the brand the entry names (package 84 A1: an item code)."""
    if not organisation:
        return after
    from wp.commands import org_cmds
    old = {i.iid for i in before.items}
    if not rs.brand_line(after):          # package 85: in another rule set only the words stay
        name = str(organisation.get("name", ""))
        return replace(after, items=tuple(i if i.iid in old else replace(i, brand=name) for i in after.items))
    after, org = org_cmds.taken(after, dict(organisation))
    return replace(after, items=tuple(i if i.iid in old else replace(i, org=org.oid, brand="") for i in after.items))


def _buy_for_money(ch, kind, e, levels, statuses=(), organisation=None, unchecked=False):
    cost = money_price(kind, e)
    cost = unchecked_price(kind, e) or cost if unchecked else cost
    if cost is None:
        if not is_gift():
            raise CommandError("%s has no price in money" % e["id"], "no_money_price",
                               values=(e.get("name") or e["id"],))
        cost = 0
    new = branded(ch, taken(ch, kind, e, check=True, levels=levels, statuses=statuses), organisation)
    new = replace(new, coins=pay_money(ch.coins, cost))
    warn = list(_warned(new, kind, ch, e).get("warnings", ())) + (["money_negative"] if new.coins < 0 and not is_gift() else [])
    return commit(new, "catalog_buy", "%s %s for %d money" % (kind, e["id"], cost),
                  dict({"kind": kind, "id": e["id"], "money": cost}, **({"warnings": warn} if warn else {})))


@command
def catalog_add(ch, kind="", entry=None, grants=(), sub="", levels=None, circle=None, parents=(), statuses=(),
                organisation=None):
    e = _with_circle(kind, _entry(kind, entry), circle)
    if purchase_of(kind, e):            # package 55: a purchase is bought (Buy); a free change is the sheet editor
        raise CommandError("%s is a purchase: Buy runs it" % e["id"], "purchase_entry", values=(e.get("name", e["id"]),))
    new = taken(ch, kind, e, grants, sub, levels=levels, parents=parents, statuses=statuses)
    new = branded(ch, new, organisation)
    return commit(new, "catalog_add", "%s %s added free" % (kind, e["id"]),
                  dict({"kind": kind, "id": e["id"], "added": FREE}, **_warned(new, kind, ch, e)))


def _warned(ch, kind, before=None, entry=None):
    """{"warnings": ...} after a class ability is taken (package 45: warn, never block), else {}. Package 47: a rule
    set switched after one was chosen warns rules_change."""
    if kind == "mechanics":
        from wp.commands import mechanics_cmds
        return mechanics_cmds.warned(before, ch)
    if kind == "spells":                       # package 54: a spell above the max circle warns
        from wp.commands.spell_cmds import circle_warnings
        w = circle_warnings(ch, ch.spells[-1].circle) if ch.spells else ()
        return {"warnings": w} if w else {}
    if kind == "feats":                        # package 93
        w = feat_needs(ch, entry or {})
        return {"warnings": w} if w else {}
    if kind not in ("class_abilities", "classes"):
        return {}
    from wp.model import class_view
    w = class_view.warnings(ch)
    return {"warnings": w} if w else {}


def feat_needs(ch, entry):
    """Package 93: what a feat asks for (a trained weapon group) is said, never refused."""
    from wp.model import mastery as mst
    groups = entry.get("needs_groups") or ()
    if not groups or any(mst.node(ch, g) is not None for g in groups):
        return ()
    return (("feat_needs", entry.get("name", entry["id"]), entry.get("needs_text", "")),)

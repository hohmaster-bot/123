"""Doll and item list commands (RULES/gear.md "Doll", "Item HP").

- equip_item / unequip_item: wear an item on the doll (armor, rings...). Armor or a shield at
  item HP 0 (or destroyed) cannot be put on.
- remove_item: the player removes an item from the list by hand; works for destroyed items too.
  Items are removed automatically only with the mark "delete when it runs out" (package 69, item_tab_cmds). Attack records of the item go with it.
- set_item_masterwork: the masterwork flag (package 8 D3), independent of activation.
- set_ignore_bag_weight: the "drop bag" button (gear.md "Bag", package 8 E).
"""
from dataclasses import replace

from wp.commands import changes
from wp.commands.base import CommandError, command, commit
from wp.model import derived_view as dv
from wp.model import doll
from wp.model import items as itm
from wp.model import usage as us

OTHER = "other"                        # somebody at the table, no creature of the hero


def _put(ch, item):
    return replace(ch, items=tuple(item if it.iid == item.iid else it for it in ch.items))


def check_wearable(ch, it):
    """Armor or a shield at item HP 0 / destroyed cannot be put on (gear.md [OWNER pkg 7]). A base buff is not an
    equipment item (package 45, owner Q330): it is never worn or held, it takes base slots only."""
    if itm.unarmed(it):
        raise CommandError("%s is always ready" % it.name, "unarmed_stays", values=(it.name,))
    if itm.immaterial(it):             # package 70 A: it lies at the base
        raise CommandError("%s is immaterial: it lies at the base, never worn or held" % it.name,
                           "base_buff_not_equipment", values=(it.name,))
    if not itm.slot_of(it):            # package 70 A: an ordinary thing of the bag
        raise CommandError("%s has no slot" % it.name, "item_without_slot", values=(it.name,))
    if itm.defensive(it) and not dv.works(ch, it):
        raise CommandError("%s cannot be put on: item HP %d (%s)" % (
            it.name, itm.hp_current(it), "destroyed" if it.destroyed else "repair it first"), "cannot_put_item_hp", values=(
            it.name, itm.hp_current(it), "destroyed" if it.destroyed else "repair it first"))


@command
def equip_item(ch, iid="", swap=False, slot=""):
    """Wear an item in its doll slot (items.slot_of, doll.md) or in another one (slot, package 69: the card keeps its
    own slot, Item.worn_slot remembers the chosen one): one item per slot; an occupied slot is refused (reason
    slot_occupied) unless swap=True, which takes the other item off (it stays in the bag). The hands slot is
    equip_hands (package 16 E)."""
    it = ch.item(iid)
    if itm.on_doll(it):
        raise CommandError("%s is already worn" % it.name, "already_worn", values=(it.name,))
    check_wearable(ch, it)
    slot = slot or itm.slot_of(it)
    if slot not in doll.SLOT_IDS:
        raise CommandError("unknown doll slot %r" % (slot,), "unknown_slot", values=(slot,))
    if slot == doll.HANDS:
        raise CommandError("%s goes into the hands: use equip_hands" % it.name, "use_hands", values=(it.name,))
    other = doll.occupant(ch, slot, iid)
    if other is not None and not swap:
        raise CommandError("slot %s is taken by %s" % (slot, other.name), "slot_occupied",
                           values=(slot, other.name), slot=slot, item=other.iid)
    if other is not None:
        ch = _put(ch, replace(other, equipped=False, worn_slot=""))
    from wp.commands import container_cmds as cc  # package 52: requirements warn, never block
    return commit(_put(ch, replace(it, equipped=True, carried=True, pouch=False,
                                        worn_slot="" if slot == itm.slot_of(it) else slot)), "equip_item", "%s worn" % it.name,
                  {"warnings": cc.use_warnings(ch, it)})


@command
def unequip_item(ch, iid=""):
    it = ch.item(iid)
    if not itm.on_doll(it):
        raise CommandError("%s is not worn" % it.name, "not_worn", values=(it.name,))
    return commit(_put(ch, replace(it, equipped=False, worn_slot="")), "unequip_item", "%s taken off" % it.name)


@command
def set_item_masterwork(ch, iid="", value=True):
    it = ch.item(iid)
    return commit(_put(ch, replace(it, masterwork=bool(value))), "set_item_masterwork",
                  "%s masterwork %s" % (it.name, "on" if value else "off"))


TAGS = ("none", "combat_only", "out_of_combat_only")


@command
def set_condition_tag(ch, target="item", oid="", tag="none"):
    """Display-only condition tag on an item / status / feat (package 9 E); changes no number."""
    if tag not in TAGS:
        raise CommandError("tag must be one of %s" % ", ".join(TAGS), "tag_must_one", values=", ".join(TAGS))
    fields = {"item": ("items", "iid"), "status": ("statuses", "sid"), "feat": ("feats", "fid")}
    if target not in fields:
        raise CommandError("target must be item, status or feat", "target_must_item_status")
    name, key = fields[target]
    rows = getattr(ch, name)
    if not any(getattr(r, key) == oid for r in rows):
        raise CommandError("no %s with id %r" % (target, oid), "not_found", values=(target, oid))
    rows = tuple(replace(r, condition_tag=tag) if getattr(r, key) == oid else r for r in rows)
    return commit(replace(ch, **{name: rows}), "set_condition_tag", "%s %s tag %s" % (target, oid, tag))


@command
def set_ignore_bag_weight(ch, value=True):
    """While on, the bag's weight is not counted in the carried weight (derived_view.weight_view)."""
    return commit(replace(ch, ignore_bag_weight=bool(value)), "set_ignore_bag_weight",
                  "bag weight %s" % ("ignored" if value else "counted"))


@command
def remove_item(ch, iid=""):
    """Remove an item from the list (by hand; destroyed items too). The base unarmed combat card always stays."""
    it = ch.item(iid)
    if iid == itm.UNARMED:
        raise CommandError("%s is always ready" % it.name, "unarmed_stays", values=(it.name,))
    return commit(without_item(ch, iid), "remove_item", "%s removed" % it.name)


def without_item(ch, iid):
    gone = {r.rid for r in ch.attacks if r.item == iid}
    # a two-weapon record whose off-hand record goes with the item loses the combination (review 4, F6)
    left = tuple(replace(r, twf=False, twf_off="") if r.twf_off in gone else r for r in ch.attacks if r.rid not in gone)
    return replace(ch, items=tuple(i for i in ch.items if i.iid != iid), attacks=left)


@command
def use_consumable(ch, iid="", n=1, who=""):
    """Use n of a consumable (gear.md "Consumables", package 13 D): quantity -n, refused below 0 and while its cooldown
    runs; package 70: a thing with charges (a wand) spends a charge the same way (spend_charge). At quantity 0 the
    thing stays (spent, grey, weight 0) unless it is marked to be deleted. on_use_status: that status is activated; if it cannot be activated, the whole use is refused (assumption Q87); a
    status that is not on the sheet only warns (package 87B). who (package 102, C2): "" = the hero, "other" = somebody at the table (the charge
    is spent, nothing comes to the hero), else the id of a creature of the hero: the status goes on it."""
    from wp.commands import container_cmds as cc  # package 52: requirements warn, never block
    it = ch.item(iid)
    n = int(n)
    if itm.stack(it):                  # package 87B B-1.11: a pile of plain things is used up by the piece
        it = replace(it, consumable=True)
        ch = _put(ch, it)
    warnings = cc.use_warnings(ch, it)
    if who and not it.for_others:
        raise CommandError("%s is only for the hero" % it.name, "not_for_others", values=(it.name,))
    if itm.counter_of(it) is None:
        raise CommandError("%s is not a consumable" % it.name, "not_consumable", values=(it.name,))
    if n < 1:
        raise CommandError("use at least 1", "use_least_1")
    have = itm.counter_of(it)[0]
    if have - n < 0:
        raise CommandError("not enough %s: have %d, use %d" % (it.name, have, n), "not_enough_have_use",
                           values=(it.name, have, n))
    if not itm.expendable(it):
        from wp.commands import usage_cmds
        new = usage_cmds.spend_charge(ch, "item", iid, n).state
    else:
        cool, rounds = us.cooldown("item", it)
        if cool > 0:
            raise CommandError("%s is on cooldown (%d rounds left)" % (it.name, cool), "cooldown_rounds_left",
                               values=("item", iid, cool))
        left = itm.with_counter(it, have - n)
        new = _put(ch, us.with_values("item", left, cool=rounds) if rounds > 0 else left)
    st = next((s for s in new.statuses if s.sid == it.on_use_status), None) if it.on_use_status else None
    if it.on_use_status and st is None:    # package 87B B-1.11: the player used it; the effect is told at the table
        warnings = list(warnings) + ["use_status_missing"]
    if who:
        new, name = _for_another(new, st, who)
        return commit(new, "use_consumable", "%s -%d (%d left) for %s" % (it.name, n, have - n, who), {"warnings": [], "for_whom": name})
    if st is not None:
        from wp.commands import combat_cmds
        new, started = combat_cmds._start(new, st)
        if it.aftermath:               # package 56: the aftermath of this use comes when the status ends
            started = replace(started, aftermath=it.aftermath, aftermath_ask=it.aftermath_ask,
                              aftermath_rule=it.aftermath_rule, aftermath_n=it.aftermath_n)
        new = combat_cmds._put_status(new, started)
    source, changed = "item:" + it.iid, {}
    for _ in range(n if it.on_use else 0):      # package 73: the one-time part of the use (wp/commands/changes.py)
        new, got = changes.run(new, it.on_use, source)
        changed = {k: changed.get(k, 0) + got.get(k, 0) for k in {**changed, **got}}
    after = ()
    if it.aftermath and not it.on_use_status:   # package 56: no status of the use: the aftermath right after the use
        from wp.model import aftermath
        new, done = aftermath.apply(new, "item:" + it.iid, it.aftermath, it.aftermath_ask, it.aftermath_rule,
                                    it.aftermath_n)
        after = ((it.name,) + done,)
    return commit(new, "use_consumable", "%s -%d (%d left)" % (it.name, n, have - n),
                  dict({"warnings": warnings}, **dict({"aftermath": after} if after else {},
                                                                     **({"changes": changed} if changed else {}))))


def _for_another(ch, st, who):
    """(the hero, the name of the creature, "" for somebody else): the status of the use begins on the creature."""
    if who == OTHER:
        return ch, ""
    from wp.commands.base import REGISTRY
    from wp.commands.summon_cmds import _find
    name = _find(ch, who).name
    if st is not None:
        ch = REGISTRY["creature_add_status"](ch, cid=who, status=replace(st, active=True), ticks=int(st.remaining or 0) or None).state
    return ch, name


def _effects(effects):
    from wp.core.effects import Effect
    from wp.core import formula as fm
    from wp.model import formulas as fx
    out = tuple(e if isinstance(e, Effect) else Effect(**dict(e)) for e in (effects or ()))
    try:
        fx.validate_effects(out)
    except fm.FormulaError as e:
        raise CommandError("bad effect formula: %s" % e, "bad_effect_formula", values=(str(e),))
    return out


@command
def add_qualification_ability(ch, iid="", text="", effects=(), ability_level=1):
    """A qualification ability of an item (package 43 P4, owner decision 3): its text always shown, its effects act at
    ability_level once that qualification is bought for this item and only while the item is worn or held."""
    from wp.model import ids
    from wp.model.class_types import QualificationAbility
    it = ch.item(iid)
    if int(ability_level) < 1:
        raise CommandError("a qualification level starts at 1", "qualification_level_low", values=(ability_level,))
    aid = ids.make_id(text or "ability", (a.aid for a in it.qualification_abilities))
    a = QualificationAbility(aid, text, _effects(effects), int(ability_level))
    return commit(_put(ch, replace(it, qualification_abilities=it.qualification_abilities + (a,))),
                  "add_qualification_ability", "%s qualification ability %s (level %d)" % (iid, aid, a.level),
                  {"id": aid})


@command
def remove_qualification_ability(ch, iid="", aid=""):
    it = ch.item(iid)
    if not any(a.aid == aid for a in it.qualification_abilities):
        raise CommandError("no qualification ability %r" % (aid,), "not_found",
                           values=("qualification_abilities", aid))
    left = tuple(a for a in it.qualification_abilities if a.aid != aid)
    return commit(_put(ch, replace(it, qualification_abilities=left)), "remove_qualification_ability",
                  "%s qualification ability %s removed" % (iid, aid))

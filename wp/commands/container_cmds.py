"""Package 52: the containers of the items and the player's own records (owner: "the base and the inventory must
really work"). Warn, never block (DESIGN.md 4): every warning id goes to Result.info["warnings"] (i18n warning.<id>).

- move_item(iid, place): bag / pouch (the unload) / base. The item leaves the doll and the hands. base = not carried
  (no weight; base slots, a base buff gives its bonus there, RULES/gear.md "Base contents"); pouch = carried in the
  unload (RULES/gear.md "Belt (unload)": things with a quantity, base 10 L). An immaterial item (package 70, the owner's
  correction of Q482) never leaves the base: refused, base_item_stays; unarmed combat is in no bag. Warnings: base_over (more base slots than the base
  has), pouch_over (over the unload capacity), pouch_not_consumable (the unload is for consumables).
- add_own_item(name, place, immaterial): an item made by hand (source "own"); immaterial = a buff of the base "by
  agreement with the master" (owner): weight 0, lies at the base, the tag tower when tower=True.
- set_requirements_met(iid, on): the checkbox "I meet the conditions" (owner, package 52 Part 2).
- add_own_ability(title, text, mode, charges_max, recharge, number_name, number_formula): the player's own ability
  (owner: "Class abilities are NOT built by us: the player creates his own"): mode permanent (a feat: its effects
  count while owned), toggle (a feat + its own status, off; D-SRC2 "on / off = a conditional buff"), active (a feat
  with a panel button, use_active; the hover shows the charges and the number typed here).
  Package 83 A8: level (kept and shown; nothing of it works below that level, wp/model/stance_view.reached), effects
  (of the feat; of its status for toggle), an own resource (name, maximum, when it comes back), the price of the
  button (its charges, that resource, balance, spirit, mana), at_start (D3), a price in training.
"""
from dataclasses import replace

from wp.catalog import convert
from wp.commands.base import CommandError, command, commit, pay_training
from wp.core import decimals as dc
from wp.core.effects import Status
from wp.core.resource_types import PoolGrant
from wp.model import gear_view as gv
from wp.model import ids
from wp.model import press_status
from wp.model import items as itm
from wp.model import sheet_numbers as sn
from wp.model import usage as us
from wp.model.character import Feat, Item, Usage
from wp.model.class_types import ClassActive, ClassNumber

OWN = "own"                            # the source of a record the player made by hand
MODES = ("permanent", "toggle", "active")
USES, RESOURCE = "uses", "resource"
PRICES = ("", USES, RESOURCE, "balance", "spirit", "mana")     # the price of the button of an own ability
RESOURCE_SUFFIX = "_r"                 # the id of the own resource of an ability: <fid>_r
RECHARGES = us.SHOWN                   # the restore moments of charges in the order of the forms (package 70 B)
WARNINGS = ("base_over", "pouch_over", "pouch_not_consumable", "wrong_slot", "requirements_unmet",
            "qualification_missing", "money_negative")


def _item(ch, iid):
    it = next((x for x in ch.items if x.iid == iid), None)
    if it is None:
        raise CommandError("no item %r" % (iid,), "no_such_item", values=(iid,))
    return it


def _put(ch, item):
    return replace(ch, items=tuple(item if it.iid == item.iid else it for it in ch.items))


def place_warnings(ch, it):
    out = []
    p = gv.place(it)
    _used, _mx, base_over = sn.base_view(ch)
    _pused, _cap, pouch_over = gv.pouch_view(ch)
    if p == gv.BASE and base_over:
        out.append("base_over")
    if p == gv.POUCH:
        if pouch_over:
            out.append("pouch_over")
        if not itm.expendable(it):
            out.append("pouch_not_consumable")
    return out


@command
def move_item(ch, iid="", place=gv.BAG):
    if place not in gv.PLACES:
        raise CommandError("unknown place %r" % (place,), "unknown_place", values=(place,))
    it = _item(ch, iid)
    if itm.unarmed(it):
        raise CommandError("%s is always ready" % it.name, "unarmed_stays", values=(it.name,))
    if place != gv.BASE and itm.immaterial(it):
        raise CommandError("%s is immaterial: it stays at the base" % it.name, "base_item_stays", values=(it.name,))
    if gv.place(it) == place:
        raise CommandError("%s is already there" % it.name, "already_there", values=(it.name,))
    new_it = replace(it, equipped=False, worn_slot="", in_hands=False, hand="", carried=place != gv.BASE, pouch=place == gv.POUCH)
    new = _put(ch, new_it)
    return commit(new, "move_item", "%s -> %s" % (it.name, place), {"warnings": place_warnings(new, new_it)})


@command
def add_own_item(ch, name="", place=gv.BAG, immaterial=False, tower=False, weight_l=0.0, quantity=1, slot="",
                 charges=0, recharge=us.MANUAL, base_slot_cost=1, consumable=False):
    """Package 58 (GP22): the short form of the Inventory tab also gives the weight (L), the quantity and the slot.
    Package 70: consumable = the quantity is used up (made for the unload without a slot it always is; it goes to the
    unload); charges > 0 come back at the moment `recharge`; immaterial = it lies at the base, weight 0."""
    name = str(name).strip()
    if not name:
        raise CommandError("an item needs a name", "name_required")
    weight_l, quantity, slot = dc.number(weight_l or 0), int(quantity if quantity not in (None, "") else 1), str(slot or "")
    if weight_l < 0:
        raise CommandError("the weight cannot be negative", "out_of_range", values=(weight_l, 0, None), min=0)
    if quantity < 1:
        raise CommandError("the quantity is at least 1", "out_of_range", values=(quantity, 1, None), min=1)
    charges, base_slot_cost = int(charges or 0), int(base_slot_cost or 0)
    if min(charges, base_slot_cost) < 0:
        raise CommandError("a number below 0", "out_of_range", values=(min(charges, base_slot_cost), 0, None), min=0)
    if place not in gv.PLACES:
        raise CommandError("unknown place %r" % (place,), "unknown_place", values=(place,))
    if recharge not in us.RECHARGES:
        raise CommandError("unknown recharge %r" % (recharge,), "unknown_recharge", values=(recharge,))
    if immaterial:
        place, weight_l, slot = gv.BASE, 0, ""
    elif consumable and place == gv.BAG:
        place = gv.POUCH
    iid = ids.make_id(name, [it.iid for it in ch.items])
    it = Item(iid=iid, name=name, source=OWN, base_buff=bool(immaterial), carried=place != gv.BASE,
              pouch=place == gv.POUCH, tags=(gv.TOWER_TAG,) if immaterial and tower else (), weight_l=weight_l,
              quantity=quantity, slot=slot, base_slot_cost=base_slot_cost,
              consumable=bool(consumable) or (place == gv.POUCH and not slot and not charges),
              usage=Usage(charges, charges, recharge) if charges else None)
    new = replace(ch, items=ch.items + (it,))
    return commit(new, "add_own_item", "%s added" % name, {"iid": iid, "warnings": place_warnings(new, it)})


def laid(it):
    """A new item in its place (package 70): immaterial = at the base, a thing with a quantity = in the unload."""
    if itm.immaterial(it):
        return replace(it, carried=False, pouch=False)
    return replace(it, pouch=True) if itm.slot_of(it) == itm.POUCH_SLOT and itm.expendable(it) else it


@command
def set_requirements_met(ch, iid="", on=True):
    it = _item(ch, iid)
    return commit(_put(ch, replace(it, requirements_met=bool(on))), "set_requirements_met",
                  "%s requirements %s" % (it.name, bool(on)))


def use_warnings(ch, it):
    """The warnings of using / equipping an item (owner: requirements are anything, never a block)."""
    unticked, missing = gv.requirement_marks(ch, it)
    return (["requirements_unmet"] if unticked else []) + (["qualification_missing"] if missing else [])


def item_usable(it):
    """What "Use" does for an item: "consumable" (use_consumable: quantity -1, or a charge -1 with the status of the
    use), "charge" (spend_charge) or "" (nothing)."""
    if itm.expendable(it) or itm.stack(it) or (itm.charged(it) and (it.on_use_status or it.aftermath or it.on_use)):
        return "consumable"
    return "charge" if itm.charged(it) else ""


def _checked_formula(text):
    from wp.core import formula as fm
    from wp.model import formulas as fx
    try:
        fx.validate(text)
    except fm.FormulaError as e:
        raise CommandError("bad formula: %s" % e, "bad_effect_formula", values=(str(e),))


@command
def add_own_ability(ch, title="", text="", mode="permanent", charges_max=0, recharge="manual", number_name="",
                    number_formula="", metamagic_circles=0, metamagic_effect="", metamagic_damage_percent=100,
                    level=0, effects=(), resource_name="", resource_max="", resource_restore=us.LONG_REST, price="",
                    price_amount=1, at_start=False, cost=0, moves=False, strike=None, gives=None):
    title = str(title).strip()
    if not title:
        raise CommandError("an ability needs a name", "name_required")
    if mode not in MODES:
        raise CommandError("unknown mode %r" % (mode,), "unknown_mode", values=(mode,))
    if recharge not in RECHARGES:
        raise CommandError("unknown recharge %r" % (recharge,), "unknown_recharge", values=(recharge,))
    charges_max, level, cost = int(charges_max or 0), int(level or 0), int(cost or 0)
    for n in (charges_max, level, cost):
        if n < 0:
            raise CommandError("charges, level and price cannot be below 0", "out_of_range", values=(n, 0, None), min=0)
    if price not in PRICES:
        raise CommandError("unknown price %r" % (price,), "unknown_price", values=(price,))
    resource_name, resource_max = str(resource_name).strip(), str(resource_max).strip()
    if mode != "active":
        price = ""                             # only a button has a price
    if price == RESOURCE and not resource_name:
        raise CommandError("the price is a resource with no name", "ability_no_resource")
    if price == USES and not charges_max:
        raise CommandError("the price is a use and there are none", "ability_no_uses")
    price_amount = max(1, int(price_amount or 1))
    fid = ids.make_id(title, [f.fid for f in ch.feats] + [s.sid for s in ch.statuses])
    usage = Usage(charges_max, charges_max, recharge) if charges_max else None
    numbers, actives, brought, statuses = (), (), (), ch.statuses
    if str(number_formula).strip():
        _checked_formula(str(number_formula).strip())
        numbers = (ClassNumber(fid + "_n", str(number_name).strip() or title, str(number_formula).strip()),)
    pools, rid = (), fid + RESOURCE_SUFFIX
    if resource_name:
        if not resource_max:
            raise CommandError("the resource needs a maximum", "ability_resource_max")
        if not resource_max.isdigit():
            _checked_formula(resource_max)
        pools = (PoolGrant(rid, resource_name, max=int(resource_max) if resource_max.isdigit() else resource_max,
                           restore=resource_restore),)
    own_effects = tuple(convert.effect(dict(d)) for d in effects)
    if mode == "active":
        spend = "feat:" + fid if usage and price in ("", USES) else ""
        if price == RESOURCE:
            spend = "grant:%s:%d" % (rid, price_amount)
        elif price in ("balance", "spirit", "mana"):
            spend = "res:%s:%d" % (price, price_amount)
        sid = ids.make_id(title + " press", [s.sid for s in statuses] + [fid]) if press_status.given(gives) else ""      # package 99
        actives = (ClassActive(fid, title, str(text), spend, hover=tuple(n.nid for n in numbers), add_status=sid),)
        if sid:
            statuses, brought = statuses + (press_status.made(gives, sid, "feat:" + fid),), ("statuses:" + sid,)
    if mode == "toggle":
        sid = ids.make_id(title + " on", [s.sid for s in ch.statuses] + [fid])
        statuses = ch.statuses + (Status(name=title, sid=sid, active=False, source="feat:" + fid,
                                         note=str(text), effects=own_effects),)
        own_effects = ()
        brought = ("statuses:" + sid,)
    if strike and any(strike.get(k) for k in ("dice", "dice_size", "flat", "hit")):        # package 88: extra damage of an attack
        for k in ("dice_count", "dice_size", "flat", "hit"):
            if isinstance(strike.get(k), str) and strike[k]:
                _checked_formula(strike[k])
        sid = ids.make_id(title + " strike", [s.sid for s in statuses] + [fid])
        statuses += (Status(name=title, sid=sid, active=False, source="feat:" + fid, note=str(text), standing="yes",
                            strike=dict(strike, addon=True)),)
        brought += ("statuses:" + sid,)
    meta = None
    if int(metamagic_circles or 0) > 0:      # package 54 (owner decision 3): the player's own metamagic feat
        from wp.model.class_types import Metamagic
        if int(metamagic_damage_percent) < 0:
            raise CommandError("damage percent below 0", "out_of_range", values=(metamagic_damage_percent, 0, None))
        meta = Metamagic(name=title, circle_up=int(metamagic_circles), effect=str(metamagic_effect or ""),
                         damage_percent=int(metamagic_damage_percent))
    feat = Feat(fid=fid, title=title, source=OWN, text=str(text), usage=usage, numbers=numbers, actives=actives,
                brought=brought, metamagic=meta, class_level=level, effects=own_effects, pools=pools,
                at_start=bool(at_start), cost=cost, moves=bool(moves))
    training = pay_training(ch.training, cost, "own ability %s" % title) if cost else ch.training
    new = replace(ch, feats=ch.feats + (feat,), statuses=statuses, training=training)
    return commit(new, "add_own_ability", "%s added" % title, {"fid": fid})

"""Package 52: what the Inventory / Doll / Base / Class tabs need from the model and the commands (D25: wp/ui reads
only wp/app). Names of places, the "Use" kind of an item, the doll entries, the own-ability kinds, the class record
numbers (with the character's rule overrides)."""
from wp.commands import container_cmds as cc
from wp.core import decimals as dc
from wp.model import doll_layout as dl
from wp.model import gear_view as gv
from wp.model import money
from wp.model import usage as us
from wp.i18n import numbers as num
from wp.rules_data import rules as rd

BAG, POUCH, BASE, DOLL, HANDS = gv.BAG, gv.POUCH, gv.BASE, gv.DOLL, gv.HANDS
OWN, MODES, RECHARGES, BY_HAND = cc.OWN, cc.MODES, cc.RECHARGES, us.MANUAL
DOES = ("counts", "throws", "casts", "pays", "text")      # package 87A2: the marks of a class ability (entry field "does")
ENTRY_IDS, HAND_ENTRIES = dl.ENTRY_IDS, dl.HAND_ENTRIES
READY, POUCH_SLOT, HANDS_SLOT = gv.READY, gv.itm.POUCH_SLOT, gv.itm.HANDS_SLOT
UNARMED, slot_of = gv.itm.UNARMED, gv.itm.slot_of
PICTURE = "item"                       # the image_for target kind of an item picture (package 69)
money_parse, tidy = money.parse, dc.tidy


def slot_ids(session):
    """Package 58: the doll slot ids an own item may name (the catalog doll_slots; "" = none)."""
    from wp.app import forms
    return tuple(x for x in (forms.choices(session, "slot") or ()) if x)


def picture(session, iid):
    """Package 69: the file of the item's own picture, or None (none chosen, the file is gone)."""
    from wp.settings import images
    path, _why = images.image_of(session.app, PICTURE, iid, session.user_dir)
    return None if path == images.PLACEHOLDER else path


THING = "thing"                        # the picture of an item without a slot


def icon_kind(it, gear):
    """Which line picture stands for the item: unarmed, its slot type, consumable, base or a plain thing (no slot)."""
    if gear["places"][it.iid] == READY:
        return "unarmed"
    if it.iid in gear["immaterial"]:
        return "base"
    slot = gear["slots"][it.iid]
    return "consumable" if it.iid in gear["expendable"] and slot == POUCH_SLOT else slot or THING


def durability(session, iid):
    """(current HP, max HP, hardness, state) of an item, for the durability window; None = not tracked."""
    from wp.model import derived_view as dv
    from wp.model import items as itm
    from wp.rules_data import rules as rd
    ch = session.character
    with rd.using(ch):
        it = ch.item(iid)
        p = dv.picks(ch, it)
        return (itm.hp_current(it, p), itm.hp_max(it, p), itm.durability(it, p), itm.state(it, p),
                itm.tracked(it) or it.destroyed)


def money_price(kind, entry):
    """The money price of a catalog entry (a plain number), or None."""
    from wp.commands import catalog_take_cmds as ct
    return ct.money_price(kind, entry)


def unchecked_price(kind, entry):
    """What it costs without the check of a common shop (package 93 5.6), or None = no such shop."""
    from wp.commands import catalog_take_cmds as ct
    return ct.unchecked_price(kind, entry)


def money_text(tr, session, value):
    """"6 mz": a sum with the word of the money of the rule set."""
    from wp.app import creation as cr
    key = cr.rule_data(session.character.mechanics.mid).get("money_name") if session.character is not None else ""
    return " ".join(x for x in (num.pretty("%g" % value), tr(key).lower() if key else "") if x)


def worth(session, it):
    """What this thing cost (queue task 60 B): the number on it, else the price of its card in the catalog; a pile = its share of the
    pack the card sells; None = nobody knows."""
    from wp.app import ui_data
    from wp.catalog import convert
    kind, entry = "", {}
    if it.source.startswith("catalog:"):
        for kind in dict.fromkeys((convert.item_entry_kind(it),) + convert.ITEM_KINDS):
            entry = ui_data.catalog_entry(session, kind, it.source.split(":", 1)[1]) or {}
            if entry:
                break
    price = it.price_sp or (money_price(kind, entry) if entry else None)
    return price * it.quantity / max(1, int(entry.get("quantity") or 1)) if price else None


def trade(session, it):
    """{"sell" / "repair": the sum, None = nobody knows the price} of what the shop does with this thing now."""
    from wp.commands import shop_cmds as sc
    ch, out = session.character, {}
    with rd.using(ch):
        price = worth(session, it)
        if sc.sellable(it):
            out["sell"] = None if price is None else sc.sold_for(price)
        if sc.repairable(ch, it):
            out["repair"] = None if price is None else sc.repaired_for(price)
    return out


def has_charges(it):
    return gv.itm.charged(it)


def shop_rules(tr):
    """The rules of a common shop in words (package 93 5.6)."""
    return tr("shop.rules", more=rd.const("shop.no_check_percent"), sell=rd.const("shop.sell_percent"), repair=rd.const("shop.repair_percent"))


def parry_weapons(session):
    """The weapons in the hands a blow can be parried with (package 93 4.2)."""
    from wp.model import hands
    return tuple(it for it in hands.held(session.character) if it.groups and not it.destroyed)


def usable(it):
    return cc.item_usable(it)


def class_record(session):
    """((number key, value), ...) of the class record and the caster type ("" = none); None without a class."""
    from wp.model import classes as klass
    from wp.rules_data import rules as rd
    ch = session.character
    if ch is None or klass.info(ch) is None:
        return None
    with rd.using(ch):
        nums = (("bab", klass.bab(ch)), ("fort", klass.save_base(ch, "fort")), ("ref", klass.save_base(ch, "ref")),
                ("will", klass.save_base(ch, "will")), ("mana", klass.mana(ch)))
        return nums, klass.caster(ch) or ""


def class_magic(session):
    """Package 54: the class magic setup of the Class tab: {max_circle (None = none), circle_source (kind, name),
    mana, mana_mode, progression, table (the circle table in use), progressions ((class id, name), ...)}; None
    without a class."""
    from wp.commands import class_cmds
    from wp.model import classes as klass
    from wp.rules_data import rules as rd
    ch = session.character
    ci = klass.info(ch) if ch is not None else None
    if ci is None:
        return None
    with rd.using(ch):
        return {"max_circle": klass.max_circle(ch), "circle_source": klass.max_circle_source(ch),
                "mana": klass.mana(ch), "mana_mode": klass.mana_mode(ch), "progression": ci.progression,
                "table": klass.circle_table(ci), "progressions": class_cmds.progressions(),
                "own": klass.OWN, "table_mode": klass.TABLE, "manual_mode": klass.MANUAL, "typed_mana": int(ci.mana),
                # package 55 (Q393 changed): the mana modes the class may choose and the mana progression picker
                "none_mode": klass.NONE, "progression_mode": klass.PROGRESSION, "mana_source": klass.mana_source(ch),
                "mana_progression": ci.mana_progression, "mana_progressions": class_cmds.mana_progressions(),
                "mana_modes": _mana_modes(ch, ci)}


def _mana_modes(ch, ci):
    """Package 55 (owner): a class made by hand: by hand or none; another class: its own table (when it has one), a
    chosen mana progression, by hand, none."""
    from wp.commands import class_cmds
    from wp.model import classes as klass
    if ch.class_id == class_cmds.OWN_CLASS:
        return (klass.MANUAL, klass.NONE)
    return ((klass.TABLE,) if klass.own_mana_table(ch) else ()) + (klass.PROGRESSION, klass.MANUAL, klass.NONE)


def qualification_offer(session, iid):
    """Package 55 (owner, Q385): the qualification of THIS item for its hover and the Inventory button "Kvalifikaciya
    +1": {"level", "top", "need", "price" (the training the next level costs, a dry run of buy_item_qualification:
    the rule lives only in the command) or None, "refusal" (a CommandError) or None}; None for an unknown item."""
    from wp.commands import CommandError, dispatch
    from wp.model import items as itm
    ch = session.character
    it = next((x for x in ch.items if x.iid == iid), None) if ch is not None else None
    if it is None:
        return None
    level, top = itm.qualification_level(it), itm.top_level(it)
    out = {"level": level, "top": top, "need": int(it.qualification_n), "price": None, "refusal": None}
    try:
        r = dispatch(ch, "buy_item_qualification", iid=iid, to_level=level + 1)
    except CommandError as e:
        out["refusal"] = e
        return out
    out["price"] = ch.training - r.state.training
    return out

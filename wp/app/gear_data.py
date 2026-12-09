"""Package 52: what the Inventory / Doll / Base / Class tabs need from the model and the commands (D25: wp/ui reads
only wp/app). Names of places, the "Use" kind of an item, the doll entries, the own-ability kinds, the class record
numbers (with the character's rule overrides)."""
from wp.commands import container_cmds as cc
from wp.model import doll_layout as dl
from wp.model import gear_view as gv

BAG, POUCH, BASE, DOLL, HANDS = gv.BAG, gv.POUCH, gv.BASE, gv.DOLL, gv.HANDS
OWN, BASE_KIND, MODES, RECHARGES = cc.OWN, cc.BASE_KIND, cc.MODES, cc.RECHARGES
ENTRY_IDS, HAND_ENTRIES = dl.ENTRY_IDS, dl.HAND_ENTRIES


def slot_ids(session):
    """Package 58: the doll slot ids an own item may name (the catalog doll_slots; "" = none)."""
    from wp.app import forms
    return tuple(x for x in (forms.choices(session, "slot") or ()) if x)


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
    return ((klass.TABLE,) if ci.mana_table else ()) + (klass.PROGRESSION, klass.MANUAL, klass.NONE)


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

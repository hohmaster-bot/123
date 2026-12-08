"""Package 52: what the Inventory / Doll / Base / Class tabs need from the model and the commands (D25: wp/ui reads
only wp/app). Names of places, the "Use" kind of an item, the doll entries, the own-ability kinds, the class record
numbers (with the character's rule overrides)."""
from wp.commands import container_cmds as cc
from wp.model import doll_layout as dl
from wp.model import gear_view as gv

BAG, POUCH, BASE, DOLL, HANDS = gv.BAG, gv.POUCH, gv.BASE, gv.DOLL, gv.HANDS
OWN, BASE_KIND, MODES, RECHARGES = cc.OWN, cc.BASE_KIND, cc.MODES, cc.RECHARGES
ENTRY_IDS, HAND_ENTRIES = dl.ENTRY_IDS, dl.HAND_ENTRIES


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
                "own": klass.OWN, "table_mode": klass.TABLE, "manual_mode": klass.MANUAL, "typed_mana": int(ci.mana)}

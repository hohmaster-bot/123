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

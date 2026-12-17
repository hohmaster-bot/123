"""Reading a file written before package 70 (the owner asked for it there: RULES/items_tabs.md "Old files"). It runs on
READING only; nothing is written back until the player saves. A file written by package 70 has the field
Character.coins; a file without it is an older one:

- kind "base" = the mark of the old base buff -> immaterial (Item.base_buff; an item with that flag keeps it);
- charges that were used up (a consumable of package 69: the flag, ammunition, "delete at 0", made for or lying in the
  unload, with charges that do not come back by themselves) -> a quantity: the uses that are left. Several pieces of
  several charges: all the uses together. The weight of the whole stays: one of them weighs the exact part (package 72: 20 arrows of 3 balks = 0.15 each);
- every other thing with charges keeps them with its moment (the mark "used up" of one piece goes); the mark "delete at 0" stays only with a quantity;
- the money of package 69 was stored in silver and shown in gold (10 silver = 1 gold): the shown number is kept, whole.
"""
from dataclasses import replace

from wp.core import decimals as dc
from wp.model import items as itm
from wp.model import usage as us

SILVER_PER_GOLD = 10                   # how package 69 stored the shown number: a file format, not a rule of the game


def _used_up(it):
    """The consumables of package 69 whose charges never came back."""
    if not itm.charged(it) or it.usage.recharge != us.MANUAL or itm.immaterial(it):
        return False
    loose = not it.slot and itm.slot_of(it) == ""
    return itm.expendable(it) or ((loose or it.slot == itm.POUCH_SLOT)
                                  and (it.pouch or it.delete_when_empty or it.slot == itm.POUCH_SLOT))


def _item(it):
    if it.kind == itm.BASE_KIND:
        it = replace(it, kind="", base_buff=True)
    if _used_up(it):
        u = it.usage
        full = max(1, it.quantity) * u.charges_max
        left = max(0, (it.quantity - 1) * u.charges_max + u.charges_current) if it.quantity > 0 else 0
        rest = replace(u, charges_max=0, charges_current=0) if u.cooldown_rounds > 0 else None
        it = replace(it, consumable=True, quantity=left, usage=rest, weight_l=dc.number(it.weight_l * max(1, it.quantity) / full))
    elif it.consumable and itm.charged(it) and it.usage.recharge != us.MANUAL and it.quantity == 1:
        it = replace(it, consumable=False)                 # its charges come back: charges, not a supply
    return it if itm.expendable(it) or not it.delete_when_empty else replace(it, delete_when_empty=False)


def character(ch, raw):
    """The character of a file; raw = its stored fields."""
    if "coins" in raw:
        return ch
    silver = raw.get("money", 0)
    coins = int(silver / SILVER_PER_GOLD) if isinstance(silver, int) else 0
    return replace(ch, items=tuple(_item(it) for it in ch.items), coins=coins)

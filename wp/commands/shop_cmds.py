"""Queue task 60 B (Q673; RULES/gear.md "The common shop"): a thing of the hero is sold for a part of its price and repaired for
another one. price = what the thing cost (the window reads it from the thing or from its card in the catalog, wp/app/gear_data.worth);
amount = the sum typed by the player when nobody knows the price. One command = one step of the undo."""
from dataclasses import replace

from wp.commands.base import CommandError, command, commit, pay_money
from wp.commands.item_cmds import _put, without_item
from wp.core import decimals as dc
from wp.model import derived_view as dv
from wp.model import items as itm
from wp.model import switches as sw
from wp.rules_data import rules as rd

SELL = rd.ref("shop.sell_percent")
REPAIR = rd.ref("shop.repair_percent")


def sold_for(price):
    return dc.price(price * SELL / sw.PCT)


def repaired_for(price):
    return dc.price(price * REPAIR / sw.PCT)


def sellable(it):
    """Not the fists, not a buff of the base, not a pile that is used up."""
    return not itm.unarmed(it) and not itm.immaterial(it) and not itm.spent(it)


def repairable(ch, it):
    picks = dv.picks(ch, it)
    return itm.tracked(it) and not it.destroyed and itm.hp_current(it, picks) < itm.hp_max(it, picks)


def _sum(it, price, amount, part):
    if amount is None and price is None:
        raise CommandError("%s has no price" % it.name, "sum_needed", values=(it.name,))
    value = part(dc.number(price)) if amount is None else dc.price(amount)
    if value < 0:
        raise CommandError("a sum below 0", "out_of_range", values=(value, 0, None), min=0)
    return value


@command
def sell_item(ch, iid="", price=None, amount=None):
    """The thing (a pile as a whole) leaves the sheet, the money comes."""
    it = ch.item(iid)
    if not sellable(it):
        raise CommandError("%s cannot be sold" % it.name, "not_for_sale", values=(it.name,))
    got = _sum(it, price, amount, sold_for)
    return commit(replace(without_item(ch, iid), coins=dc.price(ch.coins + got)), "sell_item", "%s sold for %s" % (it.name, got), {"money": got})


@command
def repair_item(ch, iid="", price=None, amount=None):
    """Its HP are full again. A destroyed thing is not repaired (gear.md "Item HP")."""
    it = ch.item(iid)
    if it.destroyed:
        raise CommandError("destroyed: %s" % it.name, "item_destroyed", values=(it.name,))
    if not repairable(ch, it):
        raise CommandError("%s is whole" % it.name, "item_whole", values=(it.name,))
    cost = _sum(it, price, amount, repaired_for)
    new = replace(_put(ch, itm.with_hp(it, itm.hp_max(it, dv.picks(ch, it)))), coins=pay_money(ch.coins, cost))
    return commit(new, "repair_item", "%s repaired for %s" % (it.name, cost),
                  dict({"money": cost}, **({"warnings": ["money_negative"]} if new.coins < 0 else {})))

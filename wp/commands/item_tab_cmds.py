"""The item tabs (packages 69, 70; RULES/items_tabs.md): quantity, charges, delete at 0, money, food, unarmed copies.

- change_item_charges(iid, delta) / set_item_charges(iid, value): the number of an item (items.counter_of): the
  QUANTITY of a thing that is used up (arrows, potions, scrolls: no maximum), or the CHARGES of a wand. Below 0 and above
  the maximum of the charges: refused. Only the number: the status and the aftermath of a use come with "Use".
- set_delete_when_empty(iid, on): "delete when it runs out" (off by default), only for a thing with a quantity.
  delete_empty(result) runs after every command (commands/base.dispatch): a marked thing at quantity 0 goes away with its
  attack records in the SAME undo step. Charges at 0 never delete anything.
- set_money(value): the money, one plain number (package 70); below 0 = the warning money_negative. set_food(count, weight_l): the pieces of
  food and the weight of ONE piece (load_view.food_weight_l = count x weight).
- copy_unarmed(name): an editable copy of the unarmed combat card beside the base one (the base one stays).
"""
from dataclasses import replace

from wp.commands.base import CommandError, command, commit
from wp.core import decimals as dc
from wp.model import ids
from wp.model import items as itm


OWN = "own"                            # Item.source of a record the player made (container_cmds.OWN)


def _put(ch, item):
    return replace(ch, items=tuple(item if it.iid == item.iid else it for it in ch.items))


def _counted(ch, iid):
    it = ch.item(iid)
    c = itm.counter_of(it)
    if c is None:
        raise CommandError("%s has no charges" % it.name, "item_no_charges", values=(it.name,))
    return it, c


def _set(ch, it, value, mx, cmd):
    if value < 0:
        raise CommandError("charges below 0", "out_of_range", values=(value, 0, mx), min=0)
    if mx is not None and value > mx:
        raise CommandError("charges must be 0..%d" % mx, "charges_must_0", values=(mx,))
    return commit(_put(ch, itm.with_counter(it, value)), cmd, "%s = %d" % (it.iid, value), {"left": value})


@command
def change_item_charges(ch, iid="", delta=-1):
    it, (cur, mx) = _counted(ch, iid)
    if cur + int(delta) < 0:
        raise CommandError("not enough charges: have %d, spend %d" % (cur, -int(delta)), "not_enough_charges_have",
                           values=(cur, -int(delta)))
    return _set(ch, it, cur + int(delta), mx, "change_item_charges")


@command
def set_item_charges(ch, iid="", value=0):
    it, (_, mx) = _counted(ch, iid)
    return _set(ch, it, int(value), mx, "set_item_charges")


@command
def set_delete_when_empty(ch, iid="", on=True):
    it = ch.item(iid)
    if not itm.expendable(it):
        raise CommandError("%s has no quantity" % it.name, "item_no_quantity", values=(it.name,))
    return commit(_put(ch, replace(it, delete_when_empty=bool(on))), "set_delete_when_empty",
                  "%s delete at 0: %s" % (iid, bool(on)))


def _empty(it):
    return it.delete_when_empty and itm.spent(it)


def delete_empty(result):
    """The post-step of dispatch: the marked items at 0 are deleted (no second undo step)."""
    ch = result.state
    gone = [it for it in getattr(ch, "items", ()) if _empty(it)]
    if not gone:
        return result
    from wp.commands.item_cmds import without_item
    for it in gone:
        ch = without_item(ch, it.iid)
    return replace(result, state=ch, info=dict(result.info, deleted=tuple(it.name for it in gone)))


@command
def set_money(ch, value=0.0):
    value = dc.price(value)
    return commit(replace(ch, coins=value), "set_money", "money %s" % value,
                  dict({"money": value}, **({"warnings": ["money_negative"]} if value < 0 else {})))


@command
def set_food(ch, count=0, weight_l=0.0):
    count, weight_l = int(count), dc.number(weight_l)
    for v in (count, weight_l):
        if v < 0:
            raise CommandError("food below 0", "out_of_range", values=(v, 0, None), min=0)
    return commit(replace(ch, food_count=count, food_weight_l=weight_l), "set_food", "food %d x %s" % (count, weight_l))


def _base_unarmed(ch):
    it = next((x for x in ch.items if x.iid == itm.UNARMED), None)
    if it is not None:
        return it
    from wp.catalog import store as cs                # a character made without the start card
    from wp.catalog import weapons_catalog as wcat
    entries = [e for e in cs.load_shipped("weapons").entries if e["id"] == itm.UNARMED_KIND]
    return wcat.make_item(wcat.from_entries((), entries, {}), itm.UNARMED_KIND, itm.UNARMED)


@command
def start_card(ch, iid="", entry=None, levels=None):
    """Package 93 5.3: a new hero has the start card of its rule set (the entry that stands instead of the common one)."""
    old = ch.item(iid)
    if old is None or not entry or entry.get("instead_of") != old.wkind:
        raise CommandError("no start card %s" % iid, "not_found", values=("items", iid))
    from wp.catalog import convert
    new = convert.entry_to_item("weapons", entry, iid, levels)
    return commit(replace(ch, items=tuple(new if x.iid == iid else x for x in ch.items)), "start_card", "%s is %s now" % (iid, entry["id"]))


@command
def copy_unarmed(ch, name=""):
    base = _base_unarmed(ch)
    iid = ids.unique(itm.UNARMED, {it.iid for it in ch.items} | {itm.UNARMED})
    copy = replace(base, iid=iid, name=str(name).strip() or base.name, wkind=itm.UNARMED_KIND, source=OWN,
                   in_hands=False, equipped=False)
    return commit(replace(ch, items=ch.items + (copy,)), "copy_unarmed", "%s made" % iid, {"iid": iid})

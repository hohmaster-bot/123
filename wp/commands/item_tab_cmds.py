"""The item tabs (package 69; RULES/items_tabs.md): charges, the delete-at-0 mark, money, food, the unarmed copies.

- change_item_charges(iid, delta) / set_item_charges(iid, value): the charges of an item (arrows 20, a scroll 1 or 3),
  or the pieces of a consumable without charges (items.charges_of). Below 0 and above the maximum: refused. Only the
  number: the status and the aftermath of a use come with "Use" (use_consumable).
- set_delete_when_empty(iid, on): "delete when it runs out" (off by default). delete_empty(before, result) runs after
  every command (commands/base.dispatch): a marked item at 0 goes away with its attack records in the SAME undo step.
- set_money(value): the money in silver; below 0 = the warning money_negative. set_food(count, weight_l): the pieces of
  food and the weight of ONE piece (load_view.food_weight_l = count x weight).
- copy_unarmed(name): an editable copy of the unarmed combat card beside the base one (the base one stays).
"""
from dataclasses import replace

from wp.commands.base import CommandError, command, commit
from wp.model import ids
from wp.model import items as itm
from wp.model import money


OWN = "own"                            # Item.source of a record the player made (container_cmds.OWN)


def _put(ch, item):
    return replace(ch, items=tuple(item if it.iid == item.iid else it for it in ch.items))


def _counted(ch, iid):
    it = ch.item(iid)
    c = itm.charges_of(it)
    if c is None:
        raise CommandError("%s has no charges" % it.name, "item_no_charges", values=(it.name,))
    return it, c


def _set(ch, it, value, mx, cmd):
    if value < 0:
        raise CommandError("charges below 0", "out_of_range", values=(value, 0, mx), min=0)
    if mx is not None and value > mx:
        raise CommandError("charges must be 0..%d" % mx, "charges_must_0", values=(mx,))
    return commit(_put(ch, itm.with_charges(it, value)), cmd, "%s = %d" % (it.iid, value), {"left": value})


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
    if itm.charges_of(it) is None:
        raise CommandError("%s has no charges" % it.name, "item_no_charges", values=(it.name,))
    return commit(_put(ch, replace(it, delete_when_empty=bool(on))), "set_delete_when_empty",
                  "%s delete at 0: %s" % (iid, bool(on)))


def _empty(it):
    c = itm.charges_of(it)
    return it.delete_when_empty and c is not None and c[0] <= 0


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
def set_money(ch, value=0):
    value = int(value)
    return commit(replace(ch, money=value), "set_money", "money %d silver" % value,
                  dict({"gold": money.text(value)}, **({"warnings": ["money_negative"]} if value < 0 else {})))


@command
def set_food(ch, count=0, weight_l=0):
    count, weight_l = int(count), int(weight_l)
    for v in (count, weight_l):
        if v < 0:
            raise CommandError("food below 0", "out_of_range", values=(v, 0, None), min=0)
    return commit(replace(ch, food_count=count, food_weight_l=weight_l), "set_food", "food %d x %d L" % (count, weight_l))


def _base_unarmed(ch):
    it = next((x for x in ch.items if x.iid == itm.UNARMED), None)
    if it is not None:
        return it
    from wp.catalog import store as cs                # a character made without the start card
    from wp.catalog import weapons_catalog as wcat
    entries = [e for e in cs.load_shipped("weapons").entries if e["id"] == itm.UNARMED_KIND]
    return wcat.make_item(wcat.from_entries((), entries, {}), itm.UNARMED_KIND, itm.UNARMED)


@command
def copy_unarmed(ch, name=""):
    base = _base_unarmed(ch)
    iid = ids.unique(itm.UNARMED, {it.iid for it in ch.items} | {itm.UNARMED})
    copy = replace(base, iid=iid, name=str(name).strip() or base.name, wkind=itm.UNARMED_KIND, source=OWN,
                   in_hands=False, equipped=False)
    return commit(replace(ch, items=ch.items + (copy,)), "copy_unarmed", "%s made" % iid, {"iid": iid})

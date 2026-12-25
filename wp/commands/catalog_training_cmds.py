"""Buying a catalog training (package 37, owner decision 2): buy_training(training, units). The entry comes from the
catalog (the Session / UI gives it); refused while locked (the unlock is missing), above the limit, or without enough
training points; the price per unit times units is paid; the units are counted on the character (TrainingTaken, a
snapshot of the unit effects). Journal, undo; no refund.
"""
from dataclasses import replace

from wp.catalog import convert
from wp.commands.base import CommandError, command, commit, condition, is_gift, pay_training
from wp.core import training as tr
from wp.model import trainings as trn
from wp.model.training_taken import TrainingTaken


@command
def buy_training(ch, training=None, units=1, params=None):
    """Package 55: a catalog training with "purchase" runs that purchase command (catalog_take_cmds.run_purchase)."""
    e = training
    if not e or not isinstance(e, dict) or not e.get("id"):
        raise CommandError("no training entry given", "no_training_given")
    if e.get("purchase"):
        from wp.commands.catalog_take_cmds import run_purchase
        return run_purchase(ch, e, params)
    units = int(units)
    if units < 1:
        raise CommandError("buy at least one unit", "out_of_range", values=(units, 1, None), min=1)
    priced = str(e.get("price", "")).strip() != ""
    if not priced and not is_gift():              # package 52: a qualification without a price yet (Q385)
        raise CommandError("%s has no price" % e["id"], "no_price", values=(e.get("name", e["id"]),))
    ok, why = trn.unlocked(ch, e)
    if not ok:
        condition("the training %s is locked" % e["id"], "training_locked",       # by name (GP69)
                  values=(e.get("name") or e["id"],))
    have, cap = trn.units(ch, e["id"]), trn.limit(ch, e)
    if cap is not None and have + units > cap:
        condition("the limit of %s is %d units" % (e["id"], cap), "training_limit", values=(e["id"], cap, have))
    cost = trn.price(ch, e) * units if priced else 0
    left = pay_training(ch.training, cost, tr.TRAINING)
    old = trn.taken(ch, e["id"])
    rec = TrainingTaken(e["id"], e.get("name", e["id"]), have + units,
                        tuple(convert.effect(x) for x in e.get("effects", ())), e.get("module", ""))
    if old is not None:
        rec = replace(old, units=have + units)
        rows = tuple(rec if t.tid == e["id"] else t for t in ch.trainings)
    else:
        rows = ch.trainings + (rec,)
    return commit(replace(ch, trainings=rows, training=left), "buy_training", "%s +%d for %d" % (e["id"], units, cost),
                  {"cost": cost, "units": have + units})

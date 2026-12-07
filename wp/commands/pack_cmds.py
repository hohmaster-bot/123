"""Ready packs (package 40 P3, owner decision 3, D39; RULES/catalog.md "Ready packs").

A pack is a catalog entry of the kind packs: a list of catalog entry refs ("<kind>:<id>") and a pack kind (race now;
class_level later). The Session / UI resolves the refs (like the entry of catalog_add) and gives them in pack order.
pack_add(pack, entries, grants): every entry of the pack is added free, with no conditions.
pack_buy(pack, entries, grants): pays the sum of the prices of the entries that have a price (training points; the
    others come free) and checks the conditions of every entry in the pack order (a chain inside the pack works);
    refused with nothing added when a condition fails or the training is short.
Both: an entry the character already holds (the same feat / ability / skill) is skipped and not paid; a race pack
sets the race name of the character to the pack name. One command: one journal line, one undo step.
entries = [{"kind": <catalog kind>, "entry": <entry dict>}, ...]; grants = the catalog feats the race abilities grant.
"""
from dataclasses import replace

from wp.catalog import schema
from wp.commands import catalog_take_cmds as tk
from wp.commands.base import CommandError, command, commit
from wp.core import training as tr
from wp.model import trainings as trn

RACE = "race"
CLASS_LEVEL = "class_level"            # package 45: "<Class> level N" packs (RULES/classes.md)
CLASS_OPTION = "class_option"          # package 46 (owner Q342): one pack per choice option (an approach = its abilities)
CLASS_PROF = "class_prof"              # package 49: "Professionalizm <Klass> N" (pack fields class, number, reminder)
SKIPPED = ("feat_already_sheet", "skill_already_sheet", "class_already_taken")


def _parts(pack, entries):
    if not pack or not isinstance(pack, dict) or not pack.get("id"):
        raise CommandError("no pack given", "no_entry_given")
    out = []
    for x in entries or ():
        kind = x.get("kind") if isinstance(x, dict) else None
        if kind not in schema.TAKE or kind == "packs" or not isinstance(x.get("entry"), dict):
            raise CommandError("a pack entry is not a catalog entry a character takes", "kind_not_taken",
                               values=(kind,))
        out.append((kind, x["entry"]))
    if not out and pack.get("pack_kind") != CLASS_PROF:
        raise CommandError("the pack %s has no entries" % pack["id"], "pack_empty", values=(pack["id"],))
    return out


def _cost(ch, kind, entry):
    p = tk.price(kind, entry)
    if p is None:
        return 0
    return int(trn.price(ch, entry)) if kind == "trainings" else int(p)


def _take(ch, pack, entries, grants, check):
    """(new character, added ids, skipped ids, cost)."""
    added, skipped, cost = [], [], 0
    for kind, e in _parts(pack, entries):
        c = _cost(ch, kind, e) if check else 0
        try:
            ch = tk.taken(ch, kind, e, grants, cost=c, check=check)
        except CommandError as err:
            if err.reason in SKIPPED:
                skipped.append(e["id"])
                continue
            raise
        added.append(e["id"])
        cost += c
    if pack.get("pack_kind") == RACE:
        ch = replace(ch, race_name=str(pack.get("name") or pack["id"]))
    return ch, tuple(added), tuple(skipped), cost


def prof_take(ch, pack, entries, grants, pay, source=tr.TRAINING):
    """Professionalism BY NUMBER (package 49, owner: "Ya poetomu i govoril tebe narezat' vse sposobnosti"): the pack of
    number N gives the professionalism count +1 and the abilities of number N (free: the price is the purchase); Buy
    pays the professionalism price (300, Q333), Add (the editor mode) is free; the pack reminder (the spell of the
    number, the Koldun skills line) becomes a trigger note. Warnings, never a refusal: N is not count + 1
    (prof_number), the count would exceed the level (prof_over_level). The Training tab purchase of a class with its
    own professionalism is the same path (progression_cmds.buy_professionalism -> the pack of number count + 1).
    -> (new character, info)."""
    n, count = int(pack.get("number", 0)), ch.professionalism
    warn = []
    if n != count + 1:
        warn.append(("prof_number", n, count + 1))
    if count + 1 > ch.level:
        warn.append(("prof_over_level", count + 1, ch.level))
    new, added, skipped, _ = _take(ch, pack, entries, grants, False)
    new = replace(new, professionalism=count + 1)
    cost = tr.PROFESSIONALISM_COST if pay else 0
    if pay:
        try:
            new = replace(new, training=tr.pay(ch.training, cost, source))
        except ValueError as err:
            raise CommandError(str(err), "rule_refused")
    if pack.get("reminder"):
        from wp.core import triggers as tg
        from wp.model import trigger_view as tv
        new = tv._add(new, [("pack:" + pack["id"], tg.Trigger("prof_%d" % n, tg.MANUAL, str(pack["reminder"])))])
    w = tuple(dict.fromkeys(tuple(warn) + tuple(_warned(new, dict(pack, pack_kind=CLASS_OPTION)).get("warnings", ()))))
    info = {"id": pack["id"], "added": added, "skipped": skipped, "cost": cost, "count": count + 1, "number": n}
    return new, dict(info, **({"warnings": w} if w else {}))


@command
def pack_add(ch, pack=None, entries=(), grants=()):
    if pack and pack.get("pack_kind") == CLASS_PROF:
        new, info = prof_take(ch, pack, entries, grants, False)
        return commit(new, "pack_add", "pack %s: professionalism %d free" % (pack["id"], info["count"]),
                      dict(info, price=tk.FREE))
    new, added, skipped, _ = _take(ch, pack, entries, grants, False)
    return commit(new, "pack_add", "pack %s: %d added free" % (pack["id"], len(added)),
                  dict({"id": pack["id"], "added": added, "skipped": skipped, "price": tk.FREE}, **_warned(new, pack)))


@command
def pack_buy(ch, pack=None, entries=(), grants=()):
    if pack and pack.get("pack_kind") == CLASS_PROF:
        new, info = prof_take(ch, pack, entries, grants, True)
        return commit(new, "pack_buy", "pack %s: professionalism %d for %d" % (pack["id"], info["count"],
                                                                             info["cost"]), info)
    new, added, skipped, cost = _take(ch, pack, entries, grants, True)
    try:
        left = tr.pay(ch.training, cost, tr.TRAINING)
    except ValueError as err:
        raise CommandError(str(err), "rule_refused")
    return commit(replace(new, training=left), "pack_buy", "pack %s: %d for %d" % (pack["id"], len(added), cost),
                  dict({"id": pack["id"], "added": added, "skipped": skipped, "cost": cost}, **_warned(new, pack)))


def _warned(ch, pack):
    """Package 45: a class level (package 46: or class option) pack lists the class warnings (never blocks)."""
    return tk._warned(ch, "class_abilities") if pack.get("pack_kind") in (CLASS_LEVEL, CLASS_OPTION) else {}

"""The player's own counters of the group "Uchyot" (package 68, owner Q464: "svoi schyotchiki igroka <Nazvanie
(chislo)>"). Character.counters, in the player's order; every command is one journal line and one undo step.

add_counter(name, value, max) / edit_counter(cid, name, value, max: only the given ones) / change_counter(cid, delta)
/ move_counter(cid, by) / remove_counter(cid). A value below 0 is refused like in every other resource (Q485); above
the maximum it stays and is shown as over the max ("Over max").
"""
from dataclasses import replace

from wp.commands.base import CommandError, command, commit
from wp.core.resource_types import OwnCounter
from wp.model import ids

FIELDS = ("name", "value", "max")


def _find(ch, cid):
    c = next((c for c in ch.counters if c.cid == cid), None)
    if c is None:
        raise CommandError("no counter %r" % (cid,), "not_found", values=("counters", cid))
    return c


def _check(c):
    from wp.app import limits
    from wp.storage import typecheck
    bad = typecheck.record_problem(c, "counter")
    if bad:
        raise CommandError("bad counter: %s" % bad, "wrong_type", values=(bad,), field="counter")
    c = replace(c, name=c.name.strip())
    if not c.name:
        raise CommandError("a counter needs a name", "counter_needs_name")
    if len(c.name) > limits.get("name_max"):
        raise CommandError("the name is longer than %d" % limits.get("name_max"), "name_too_long",
                           values=(limits.get("name_max"),))
    for v in (c.value, c.max):
        if v is not None and v < 0:
            raise CommandError("a counter cannot go below 0", "out_of_range", values=(c.name, 0, None), min=0, max=None,
                               parameter="value")
    return c


def _put(ch, c):
    return replace(ch, counters=tuple(c if x.cid == c.cid else x for x in ch.counters))


@command
def add_counter(ch, name="", value=0, max=None):
    c = _check(OwnCounter(ids.make_id(name or "counter", (x.cid for x in ch.counters)), name, value, max))
    return commit(replace(ch, counters=ch.counters + (c,)), "add_counter", "%s (%d)" % (c.name, c.value), {"cid": c.cid})


@command
def edit_counter(ch, cid="", **fields):
    unknown = sorted(set(fields) - set(FIELDS))
    if unknown:
        raise CommandError("unknown fields: %s" % ", ".join(unknown), "unknown_fields", values=(", ".join(unknown),))
    c = _check(replace(_find(ch, cid), **fields))
    return commit(_put(ch, c), "edit_counter", "%s (%d)" % (c.name, c.value), {"value": c.value})


@command
def change_counter(ch, cid="", delta=0):
    c = _find(ch, cid)
    c = _check(replace(c, value=c.value + delta))
    return commit(_put(ch, c), "change_counter", "%s %+d" % (c.name, delta), {"value": c.value})


@command
def move_counter(ch, cid="", by=0):
    """by -1 = one place up, +1 = one place down; at the end of the list nothing changes."""
    c = _find(ch, cid)
    rest = [x for x in ch.counters if x.cid != cid]
    at = min(len(rest), max(0, ch.counters.index(c) + by))
    return commit(replace(ch, counters=tuple(rest[:at] + [c] + rest[at:])), "move_counter", "%s -> %d" % (c.name, at),
                  {"place": at + 1})


@command
def remove_counter(ch, cid=""):
    _find(ch, cid)
    return commit(replace(ch, counters=tuple(x for x in ch.counters if x.cid != cid)), "remove_counter", cid)

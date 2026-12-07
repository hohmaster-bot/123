"""Test helper (package 45): the class catalog entries of the shipped data and the steps the class tests repeat
(a class level pack by pack_add / pack_buy resolved like the UI does, one class ability by catalog_add). Nothing here
computes a test number."""
from dataclasses import replace

from wp.catalog import packs
from wp.catalog import store as cs
from wp.commands import CommandError, dispatch
from wp.model.character import Ability, Character

CLASSES = {e["id"]: e for e in cs.load_shipped("classes").entries}
ABILITIES = {e["id"]: e for e in cs.load_shipped("class_abilities").entries}
PACKS = {e["id"]: e for e in cs.load_shipped("packs").entries}


def hero(die=4, stats=None, **kw):
    """Level 1, every stat 10 (or stats {name: score}), the level 1 hit die roll = the die max, training 2000."""
    ab = {a: Ability() for a in ("str", "dex", "con", "int", "wis", "cha")}
    for k, v in (stats or {}).items():
        ab[k] = Ability(base=v)
    base = dict(hp_rolls=(die,), hp_current=die, spirit_current=5, training=2000, abilities=ab)
    base.update(kw)
    return Character(**base)


def pack(ch, pid, buy=False):
    return dispatch(ch, "pack_buy" if buy else "pack_add", **packs.shipped_params(pid))


def packed(ch, *pids):
    """Package 46: the ready packs added one after another (a class option pack = every ability of the option)."""
    for p in pids:
        ch = pack(ch, p).state
    return ch


def take(ch, aid, buy=False):
    return dispatch(ch, "catalog_buy" if buy else "catalog_add", kind="class_abilities", entry=ABILITIES[aid])


def taken(ch, *aids):
    for a in aids:
        ch = take(ch, a).state
    return ch


def refused(ch, name, **kw):
    try:
        dispatch(ch, name, **kw)
    except CommandError as e:
        return e.reason
    return "allowed"


def pool(ch, pid):
    from wp.model import pool_view as pv
    p = next(x for x in ch.pools if x.pid == pid)
    return pv.current(ch, p), pv.max_of(ch, p)


def number(ch, nid, aid=None):
    from wp.model import class_view as cv
    return next(n[3] for n in cv.numbers(ch) if n[1] == nid and (aid is None or n[0] == aid))


def press(ch, aid, tid):
    """The manual trigger button of a class ability, then its action button (fire_trigger + run_trigger_action)."""
    ch = dispatch(ch, "fire_trigger", source="feat:" + aid, tid=tid).state
    return dispatch(ch, "run_trigger_action", nid=ch.trigger_notes[-1].nid).state


def at(ch, **kw):
    return replace(ch, **kw)

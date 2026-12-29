"""The special attacks a thing brings (package 99, ergo/ux3_prompt.txt stage 4 point 9: the pair thing -> special attack; "a base buff and
a worn thing may give a new option"). sync(ch) runs after every command like model/group_sources.py: while the thing is worn, in the
hands or a base buff - and activated, when it says so - its attacks "<thing>.<attack>" with the source "item:<thing>" are on the sheet;
taken off = they go. What the player did with them (the star, the uses left, the note) stays while they are there."""
from dataclasses import replace

from wp.model import group_sources as gs
from wp.model import items as itm

SOURCE = "item:"


def acts(it):
    """The thing gives its attacks now."""
    return bool(it.maneuvers) and not it.destroyed and (itm.worn(it) or it.base_buff) and (not it.maneuvers_on or itm.item_active(it))


def wanted(ch):
    return {"%s.%s" % (it.iid, m.mid): replace(m, mid="%s.%s" % (it.iid, m.mid), source=SOURCE + it.iid)
            for it in ch.items if acts(it) for m in it.maneuvers}


def sync(ch):
    want = wanted(ch)
    if not want and not any(m.source.startswith(SOURCE) for m in ch.maneuvers):
        return ch
    new = gs._merged(ch.maneuvers, want, "mid", ("favorite", "usage", "notes"), SOURCE)
    return ch if new == ch.maneuvers else replace(ch, maneuvers=new)

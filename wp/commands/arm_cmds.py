"""Changing what is in the hands (package 87B B-1.12, owner 2026-12-24: "take away the tie between actions and the change of
things in the inventory, even during a combat"): free, one command, one undo; what is in the way goes into the bag.

- arm(iid, side): take the thing. side "" = a free hand; none free = the usual hand of such a thing (a shield the shield hand).
- keep_hands(name): remember the hands of now as a set; the same things again = only the new name.
- take_hands(hid): the hands become the set; a thing that is gone is left out with a warning (warn, never block).
- drop_hands(hid): forget the set; nothing in the hands changes."""
from dataclasses import replace

from wp.commands import attack_cmds
from wp.commands.base import CommandError, command, commit
from wp.model import derived_view as dv
from wp.model import hand_sets as hs
from wp.model import hands as hd
from wp.model import items as itm

SEP = " + "


def _away(ch, iid):
    return attack_cmds.unequip_hands(ch, iid=iid).state


def _held(ch):
    return [it for it in hd.held(ch) if it.hands > 0 and not itm.beside(it)]


def _room(ch, it, side):
    """(the character with the way free for `it`, the ids that went into the bag)."""
    if it.hands <= 0 or itm.beside(it):
        return ch, ()
    gone = []
    now = replace(ch, items=tuple(replace(x, in_hands=True) if x.iid == it.iid else x for x in ch.items))
    if hd.two_handed(it, now):
        gone = [x.iid for x in _held(ch)]
    else:
        free = hd.free_sides(ch)
        want = side or next((s for s in hd.preferred(ch, it) if s in free), hd.preferred(ch, it)[0])
        holder = hd.occupant(ch, want)
        gone = [holder.iid] if holder is not None else []
    for iid in gone:
        ch = _away(ch, iid)
    for x in _held(ch):                        # an old file may hold more than two hands can
        if dv.hands_used(replace(ch, items=tuple(replace(y, in_hands=True) if y.iid == it.iid else y for y in ch.items))) <= attack_cmds.MAX_HANDS:
            break
        ch, gone = _away(ch, x.iid), gone + [x.iid]
    return ch, tuple(gone)


@command
def arm(ch, iid="", side=""):
    attack_cmds._check_side(side)
    it = ch.item(iid)
    if itm.in_hand(it):
        raise CommandError("%s is already in the hands" % it.name, "already_hands", values=(it.name,))
    ch, gone = _room(ch, it, side)
    r = attack_cmds.equip_hands(ch, iid=iid, side="" if hd.two_handed(it) and not hd.free_sides(ch) else side)
    info = {"warnings": tuple((r.info or {}).get("warnings", ()))}
    if gone:
        info["away"] = SEP.join(ch.item(x).name for x in gone)
    return commit(r.state, "arm", "%s in hands" % it.name, info)


def _new_id(ch):
    used, n = {x.hid for x in ch.hand_sets}, 1
    while "set%d" % n in used:
        n += 1
    return "set%d" % n


@command
def keep_hands(ch, name=""):
    sides = hd.sides(ch)
    now = tuple((it.iid, sides.get(it.iid, "")) for it in _held(ch))
    if not now:
        raise CommandError("the hands are empty", "hands_empty")
    name = str(name).strip() or SEP.join(ch.item(iid).name for iid, _s in now)
    have = next((x for x in ch.hand_sets if set(x.items) == set(now)), None)
    if have is None:
        one = hs.HandSet(_new_id(ch), name, now)
        ch = replace(ch, hand_sets=ch.hand_sets + (one,))
    else:
        one = replace(have, name=name)
        ch = replace(ch, hand_sets=tuple(one if x.hid == one.hid else x for x in ch.hand_sets))
    return commit(ch, "keep_hands", name, {"hid": one.hid, "name": name})


def _set(ch, hid):
    one = hs.find(ch, hid)
    if one is None:
        raise CommandError("no set %r" % (hid,), "not_found", values=("hand_sets", hid))
    return one


@command
def take_hands(ch, hid=""):
    one = _set(ch, hid)
    gone = hs.missing(ch, one)
    want = [(iid, side) for iid, side in one.items if iid not in gone]
    if not want:
        raise CommandError("nothing of the set %s is left" % one.name, "set_empty", values=(one.name,))
    sides = hd.sides(ch)
    for it in _held(ch):
        if (it.iid, sides.get(it.iid, "")) not in want:
            ch = _away(ch, it.iid)
    warnings = []
    for iid, side in want:
        if not itm.in_hand(ch.item(iid)):
            r = attack_cmds.equip_hands(ch, iid=iid, side=side if side in hd.SIDES else "")
            ch, warnings = r.state, warnings + [w for w in (r.info or {}).get("warnings", ()) if w not in warnings]
    if gone:
        warnings.append("set_missing")
    return commit(ch, "take_hands", one.name, {"name": one.name, "warnings": tuple(warnings)})


@command
def drop_hands(ch, hid=""):
    one = _set(ch, hid)
    return commit(replace(ch, hand_sets=tuple(x for x in ch.hand_sets if x.hid != hid)), "drop_hands", one.name,
                  {"name": one.name})

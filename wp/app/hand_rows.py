"""What the list "Change weapon" shows (package 87B B-1.12). Qt-free."""
from wp.model import hand_sets as hs
from wp.model import hands as hd
from wp.model import items as itm

SEP = " + "


def arms(session):
    """((item, is it in the hands), ...): every weapon and shield that needs a hand or stands beside it; the held first."""
    ch = session.character
    rows = [(it, itm.in_hand(it)) for it in ch.items
            if itm.slot_of(it) == itm.HANDS_SLOT and not itm.unarmed(it) and not it.destroyed
            and (it.hands > 0 or itm.beside(it))]
    return tuple(sorted(rows, key=lambda r: not r[1]))


def words(ch, one):
    names = {it.iid: it.name for it in ch.items}
    return SEP.join(names.get(iid, "?") for iid, _side in one.items)


def sets(session):
    """((id, name, its things, is something missing), ...)"""
    ch = session.character
    return tuple((x.hid, x.name, words(ch, x), bool(hs.missing(ch, x))) for x in ch.hand_sets)


def offer(session):
    """The name offered for the hands of now; "" = nothing to remember."""
    return SEP.join(it.name for it in hd.held(session.character) if it.hands > 0)


def held(session, hid):
    """Is this set in the hands now?"""
    ch = session.character
    one = hs.find(ch, hid)
    return one is not None and {i for i, _s in one.items} == {it.iid for it in hd.held(ch) if it.hands > 0}

"""One thing, several styles (package 87B B-1.7, RULES/weapons.md "A style has its own list of weapons"): with which trained
group or style a weapon is used, and why the -4 stands. Qt-free."""
from wp.app import mastery_data as md
from wp.model import mastery as mst
from wp.model import weapon_props as wpr
from wp.rules_data import rules as rd


def _item(session, iid):
    return next((x for x in session.character.items if x.iid == iid), None) if session.character is not None else None


def options(session, iid, thrown=True):
    """((group id, its name, is it the one in use), ...) of the trained groups that fit; () with fewer than two. thrown: a thing that can
    be thrown offers every way of it, learned or not (package 94 C4): the throw and the blow by hand."""
    it = _item(session, iid)
    if it is None:
        return ()
    with rd.using(session.character):
        found = mst.trained(session.character, it)
        now = it.continues or mst.continued(session.character, it)
        way = mst.auto_way(session.character, it)
        ways = mst.groups(session.character, it)
        if thrown and any(wpr.can_use(session.character, g) for g in ways):
            found = ways
    if not found[1:]:
        return ()
    now = now if mst.is_named(way) else way
    return tuple((g, md.group_name(session, g), g == now) for g in found)


def to_ask(session, iid):
    """The choice at the moment the thing is taken in the hand: only while the player has not chosen yet."""
    it = _item(session, iid)
    return options(session, iid, thrown=False) if it is not None and not it.continues else ()


def lack(session, gid, iid, tr):
    """Why the -4 stands and what to do: "needs X, you have Y; the next level: N training"; "" = nothing lacks."""
    it, ch = _item(session, iid), session.character
    if it is None:
        return ""
    with rd.using(ch):
        if not mst.unskilled(ch, gid, it):
            return ""
        need, have = mst.needed(ch, gid, it), mst.level(ch, gid)
    price = md.next_price(session, gid)
    text = tr("style.lack", need=tr("mastery.level.%d" % need), have=tr("mastery.level.%d" % have))
    return text if price is None else tr("style.lack_price", text=text, price=price)

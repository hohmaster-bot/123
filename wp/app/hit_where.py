"""Where a hit goes (package 94 B.11), Qt-free: the hero (take_hit, the damage window as before), the balance (damage_to_balance) or a
thing: a weapon in the hands (a parry: with its parry hardness), the shield, the worn armor (hit_item).

places(session) -> ((id, name of the thing or ""), ...): HERO and BALANCE first; a thing by its iid.
command(session, place, amount) -> (command, params); preview(session, tr, place, amount) -> (words, refusal or None): a dry run."""
from wp.commands import CommandError, dispatch
from wp.model import derived_view as dv
from wp.model import items as itm
from wp.model import records as rec
from wp.rules_data import rules as rd

HERO, BALANCE = "", "balance"
MINUS = "\u2212"


def things(ch):
    held = [it for it in ch.items if itm.in_hand(it) and not it.destroyed and (it.groups or rec.is_shield(it))]
    return tuple(held + [it for it in ch.items if itm.worn(it) and dv.is_armor(it) and not it.destroyed])


def places(session):
    ch = session.character
    if ch is None:
        return ((HERO, ""),)
    return ((HERO, ""), (BALANCE, "")) + tuple((it.iid, it.name) for it in things(ch))


def _item(session, place):
    return next((it for it in things(session.character) if it.iid == place), None)


def command(session, place, amount):
    if place == BALANCE:
        return "damage_to_balance", {"amount": int(amount)}
    it = _item(session, place)
    parry = it is not None and bool(it.parry_hardness) and not rec.is_shield(it) and not dv.is_armor(it)
    return "hit_item", dict({"iid": place, "damage": int(amount)}, **({"parry": True} if parry else {}))


def hardness(ch, it):
    """The hardness of this blow: the thing's own and, for a weapon, what it has more in a parry."""
    h = itm.durability(it, dv.picks(ch, it))
    return h + (it.parry_hardness if h > 0 and not rec.is_shield(it) and not dv.is_armor(it) else 0)


def preview(session, tr, place, amount):
    ch = session.character
    name, params = command(session, place, amount)
    try:
        r = dispatch(ch, name, **params)
    except CommandError as e:
        return "", e
    if place == BALANCE:
        was, now = ch.balance_current, r.state.balance_current
        rep = r.info["report"]
        words = [tr("hit.total.balance", n=was - now, was=was, now=now)]
        words += [tr("hit.total.ot", n=rep.overflow)] if rep.overflow else []
        words += [tr("hit.total.pain", n=rep.pain_added)] if rep.pain_added else []
        return "\n".join(words), None
    it = _item(session, place)
    with rd.using(ch):
        hard, picks = hardness(ch, it), dv.picks(ch, it)
        if r.info.get("refused"):
            return tr("hit.where.no_hardness", name=it.name), None
        lost = itm.hp_current(it, picks) - itm.hp_current(r.state.item(place), picks)
        return tr("hit.where.result", hard=hard, name=it.name, n=lost, was=itm.hp_current(it, picks), now=itm.hp_current(it, picks) - lost), None

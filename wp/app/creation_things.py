"""The step of the things of the creation window (package 82 B4, step 6), without Qt: the catalog with what the
character can use first, the things it has and where they are, the shares of the money."""
from collections import namedtuple
from dataclasses import dataclass

from wp.app import catalog_columns as columns
from wp.app import creation as cr
from wp.app import creation_rows as rows
from wp.app import creation_view as cv
from wp.app import icons
from wp.app import ui_data
from wp.commands import CommandError, dispatch
from wp.model import attack_view
from wp.model import damage_parts
from wp.model import doll
from wp.model import item_view
from wp.model import items as itm
from wp.model import mastery as mst
from wp.rules_data import rules as rd

KINDS = ("weapons", "armor_shields", "items")
BAG, POUCH, BASE = "bag", "pouch", "base"


@dataclass
class Way:
    """What attack_view.qualification reads of an attack record."""
    group: str


@dataclass
class Thing:
    kind: str
    eid: str
    name: str
    short: str
    price: object                      # in money, None: it can only be added for nothing
    warning: str = ""                  # "not trained: -4 to attack" / the armor penalty
    numbers: str = ""                  # package 83 A9: damage, type, crit, hands / AC, max Dex, penalty; weight
    mark: str = ""                     # package 87B B-1.5: the square of the class of weight
    seller: str = ""                   # package 93 5.6: the common shop or the organisation ("" = nobody named)


_Entry = namedtuple("_Entry", "entry kind name")
NUMBERS = {"weapons": ("damage", "crit", "hands", "weight"), "armor_shields": ("ac", "max_dex", "skill", "weight")}


def numbers(tr, session, kind, entry):
    """Package 83 A9: the numbers beside the name, the cells of the catalog list (catalog_columns); the damage is the
    one of the character's size, with its type."""
    ctx, out = columns.Context(session, tr), []
    row = _Entry(entry, kind, str(entry.get("name") or entry.get("id", "")))
    for col in NUMBERS.get(kind, ("weight",)):
        text = columns.cell(ctx, row, col).text
        if not text:
            continue
        if col == "damage":
            types = "/".join(tr("damage_type." + t) for t in damage_parts.own_types(_Types(entry.get("dmg_type", ""))))
            text = " ".join(x for x in (text, types) if x)
        out.append(tr("creation.numbers." + col, v=text))
    speed = entry.get("speed_penalty_ft")
    if speed:
        out.append(tr("creation.numbers.speed", v=speed))
    return " \u00b7 ".join(out)


_Types = namedtuple("_Types", "dmg_type")


def warning(tr, ch, item):
    """What the character lacks to use this item, in words ("" = nothing)."""
    with rd.using(ch):
        if item.kind == "weapon" and item.groups:
            way = mst.auto_way(ch, item)
            if way and attack_view.qualification(ch, Way(way), item):
                return tr("creation.not_trained", n=cv.mastery_penalty())
        elif not item_view.proficient(ch, item):
            worse = -itm.skill_penalty(item)
            return tr("creation.not_proficient", n=worse) if worse else tr("creation.not_proficient_free")
    return ""


def catalog(tr, session, kind):
    """The things of a catalog kind, what the character can use first."""
    from wp.commands import catalog_take_cmds as take
    ch, out = session.character, []
    for e in cv.listed(session, kind):
        got = ui_data.take_params(session, kind, e["id"])
        try:
            made = dispatch(ch, "catalog_add", **got).state
        except CommandError:
            continue
        have = {i.iid for i in ch.items}
        item = next((i for i in made.items if i.iid not in have), None)
        if item is None and not e.get("food"):
            continue
        out.append(Thing(kind, e["id"], str(e.get("name") or e["id"]), rows.short(e.get("description") or e.get("text")),
                         take.money_price(kind, e), warning(tr, made, item) if item is not None else "",
                         numbers(tr, session, kind, e), icons.entry_weight(kind, e),
                         str(e.get("shop") or e.get("organisation") or "")))
    return sorted(out, key=lambda t: bool(t.warning))


def sellers(tr, session, things):
    """((id, name), ...) of the shops of these things, the common shop first (package 93 5.6)."""
    out = {}
    for t in things:
        if t.seller and t.seller not in out:
            key = "choice.shop." + t.seller
            common = tr(key) != key
            card = ui_data.catalog_entry(session, "organizations", t.seller) or {}
            out[t.seller] = (not common, tr(key) if common else str(card.get("name") or t.seller))
    return tuple((k, v[1]) for k, v in sorted(out.items(), key=lambda kv: kv[1]))


def step_of_item(session, iid):
    """The choice that brought the item, or None (a starting thing)."""
    return rows.made_by(session, "items", iid)


@dataclass
class Owned:
    iid: str
    name: str
    place: str                         # the words of where it is
    warning: str
    moves: tuple                       # ((button key, command, params), ...)
    step: object = None                # the key of the choice that brought it (the cross)
    numbers: str = ""                  # of the catalog entry it came from
    mark: str = ""


def owned(tr, session):
    ch, out = session.character, []
    for it in ch.items:
        if itm.unarmed(it):
            continue
        moves = []
        if itm.on_doll(it):
            place = tr("creation.place.worn")
            moves.append(("unequip", "unequip_item", {"iid": it.iid}))
        elif itm.in_hand(it):
            place = tr("creation.place.hands")
            moves.append(("unhand", "unequip_hands", {"iid": it.iid}))
        else:
            where = BASE if not it.carried else POUCH if it.pouch else BAG
            place = tr("creation.place." + where)
            slot = itm.slot_of(it)
            if slot and slot != doll.HANDS:
                moves.append(("wear", "equip_item", {"iid": it.iid, "swap": True}))
            if it.hands > 0:
                moves.append(("hand", "equip_hands", {"iid": it.iid}))
            moves += [("to_" + p, "move_item", {"iid": it.iid, "place": p}) for p in (BAG, POUCH, BASE) if p != where]
        step = step_of_item(session, it.iid)
        take = step["params"].get("take") if step else None
        entry = ui_data.catalog_entry(session, *take) if take and take[0] in KINDS else None
        out.append(Owned(it.iid, it.name, place, warning(tr, ch, it), tuple(moves), step["key"] if step else None,
                         numbers(tr, session, take[0], entry) if entry else "", icons.weight(it)))
    return out


def receipt(session):
    """((key, name, money, refusal or None), ...) of the purchases for money and the refused things."""
    out = []
    for step in session.draft["steps"]:
        if step["section"] != cr.THINGS:
            continue
        r = session.result(step["key"])
        take = step["params"].get("take")
        if take and (r.money or not r.ok):
            out.append((step["key"], rows.entry_name(session, *take), r.money, None if r.ok else r))
        elif not r.ok:
            out.append((step["key"], str(step["params"].get("name") or step["cmd"]), 0, r))
    return tuple(out)


def shares(tr, session):
    """((kind, name, money spent), ...) for the bar of the money."""
    spent = {}
    for step in session.draft["steps"]:
        take = step["params"].get("take")
        r = session.result(step["key"])
        if step["section"] == cr.THINGS and take and r.ok and r.money:
            spent[take[0]] = spent.get(take[0], 0) + r.money
    return tuple((k, tr("creation.kind." + k), spent[k]) for k in KINDS if spent.get(k))

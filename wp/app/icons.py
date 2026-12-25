"""Which small picture stands beside a name (package 79b part D), without Qt. The answer is a short code that the
window paints (wp/ui/icons.py): "w:<weapon picture>" (data/weapon_icons.json), "s:<slot picture>" (slot_icons.json),
"f:<file>" (the own picture), "m:<armor|shield>:<class of weight>" (a coloured square), "" = none. The word of the class is in the hover and in the
column "Category", so the colour is never the only sign."""
import io
import json
import os

from wp.app import gear_data as gd
from wp.app import mastery_data
from wp.catalog import store as cs
from wp.model.character import SHIELD, WEAPON
from wp.model.items import BASE_KIND

WEAPON_MARK, SLOT_MARK, SQUARE, OWN_MARK = "w:", "s:", "m:", "f:"     # f: = the player's own picture, a file
COMMON, FIST, SHIELD_PICTURE = "weapon", "fist", "shield"
CARD = "catalog:"
BUFF, BUFF_USE = "base_buff", "base_buff_use"
ARMOR, SHIELDS = "armor", "shield"
# the class of weight -> the colour (owner: armor light / medium / heavy; shields not heavy, heavy, tower)
SQUARES = {ARMOR: {"light": "light", "medium": "medium", "heavy": "heavy"},
           SHIELDS: {"light": "light", "heavy": "medium", "tower": "heavy"}}
# a natural attack is pictured by its id inside its carrier; anything else is a fist
NATURAL = {"claw": "claws", "claws": "claws", "bite": "fangs", "fangs": "fangs", "tail": "tail"}
PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "weapon_icons.json")


def load(path=PATH):
    with io.open(path, encoding="ascii") as f:
        return json.load(f)


DATA = load()


def names():
    """The weapon pictures of the chooser, in the order of the file."""
    return tuple(DATA["icons"])


def square(side, category):
    return "%s%s:%s" % (SQUARE, side, category) if str(category or "") in SQUARES[side] else ""


def colour_of(code):
    """"light" / "medium" / "heavy": the colour of the square of a code, "" = the code is no square."""
    if not code.startswith(SQUARE):
        return ""
    side, category = code[len(SQUARE):].split(":", 1)
    return SQUARES[side][category]


def word(tr, code):
    """The class of weight of a square in words ("heavy armor", "light shield"), "" for another picture."""
    return tr("weight." + code[len(SQUARE):].replace(":", ".")) if code.startswith(SQUARE) else ""


def weapon(session, own="", groups=(), card=""):
    """The own picture of the weapon, else the one of its catalog card, else of its first group that has one (never
    the fist: that is for unarmed combat and natural attacks, package 84), else the common weapon."""
    if own or card:
        return WEAPON_MARK + str(own or card)
    for gid in groups or ():
        found = mastery_data.entry(session, gid)
        if found and found.get("icon") and found["icon"] != FIST:
            return WEAPON_MARK + str(found["icon"])
    return WEAPON_MARK + COMMON


def card_icon(session, it):
    """The picture the catalog card of a taken thing names now ("" = none)."""
    ids = {it.wkind, it.source[len(CARD):] if it.source.startswith(CARD) else ""} - {""}
    if ids:
        for kind in ("weapons", "items"):
            for e, _layer in cs.merged(session.catalog(kind)):
                if e["id"] in ids and e.get("icon"):
                    return str(e["icon"])
    return ""


def usable(it):
    """A thing that is used: charges, uses per cycle or activation."""
    return bool((it.usage and it.usage.charges_max) or it.activation_day or it.activation_decade or it.effects_on)


def uses(it):
    """"1/2" = the uses left of all, "" = the thing has no charges."""
    u = it.usage
    return "%d/%d" % (u.charges_current, u.charges_max) if u and u.charges_max else ""


def thing(session, it, gear):
    """THE picture of a thing (package 84, one source: the doll, the item card, the attacks, the wheels, the quick
    panel and Lite ask it): the player's own picture; else a shield for a shield; else the weapon picture (of the thing,
    of its card, of its group); else the picture of the slot. gear = session.view("items")["gear"]."""
    path = gd.picture(session, it.iid)
    if path:
        return OWN_MARK + path
    if it.iid == gd.UNARMED or gear["places"].get(it.iid) == gd.READY:
        return WEAPON_MARK + FIST
    if it.kind == SHIELD or it.shield_type:
        return WEAPON_MARK + SHIELD_PICTURE
    if it.kind == WEAPON or it.groups:
        return weapon(session, it.icon, it.groups, "" if it.icon else card_icon(session, it))
    if it.base_buff:
        return SLOT_MARK + (BUFF_USE if usable(it) else BUFF)
    kind = gd.icon_kind(it, gear)
    return SLOT_MARK + (ARMOR if kind == gd.THING and it.armor_type else kind)


def weight(it):
    """The square of the class of weight of armor and shields, "" for any other thing (package 87B B-1.5 [OWNER]: it stands
    at the type or at the end of the line with the numbers, never beside the name: there it looked like a brand)."""
    if it is None or it.iid == gd.UNARMED:
        return ""
    return square(SHIELDS, it.shield_type) if it.kind == SHIELD or it.shield_type else square(ARMOR, it.armor_type)


def entry_weight(kind, e):
    """The same of a catalog entry."""
    if kind != "armor_shields":
        return ""
    return square(SHIELDS if e.get("kind") == SHIELDS else ARMOR, e.get("category"))


def entry(session, kind, e):
    """The picture of a catalog entry of the kind."""
    if kind == "weapons":
        return weapon(session, e.get("icon"), e.get("groups"))
    if kind == "weapon_groups":
        return weapon(session, e.get("icon"))
    if kind == "armor_shields":
        return WEAPON_MARK + SHIELD_PICTURE if e.get("kind") == SHIELDS else SLOT_MARK + ARMOR
    if kind != "items":
        return ""
    if e.get("base_buff") or e.get("kind") == BASE_KIND:
        used = (e.get("usage") or {}).get("charges") or e.get("activation_day") or e.get("activation_decade") or e.get("effects_on")
        return SLOT_MARK + (BUFF_USE if used else BUFF)
    if e.get("kind") == SHIELDS:
        return SLOT_MARK + "hands"
    return SLOT_MARK + str(e.get("slot") or ("consumable" if e.get("consumable") else gd.THING))


TECHNIQUES = ("aimed", "aggressive", "double")             # package 87B: drawn for the program (slot_icons.json)


def technique(session, row):
    """The picture of a technique (package 87B), "" = none of its own: the player's own one, else the chosen one."""
    from wp.app import quick_cells as qc
    path = qc.own_picture(session, {"kind": qc.MANEUVER, "id": row["id"]})
    if path:
        return OWN_MARK + path
    return code_of(str(row.get("icon") or ""))


def code_of(name):
    """The code of a picture of the list of a technique; "" = no such picture."""
    return (SLOT_MARK if name in TECHNIQUES else WEAPON_MARK) + name if name in TECHNIQUES + names() else ""


def technique_names():
    return TECHNIQUES + names()


def of_maneuver(session, row):
    """The picture beside a technique in the lists: its own, else of its first weapon."""
    return technique(session, row) or (attack(session, row["rows"][0]) if row.get("rows") else WEAPON_MARK + COMMON)


def attack(session, row):
    """The picture of an attack row (wp/app/attack_rows.py)."""
    ch = session.character
    it = next((x for x in ch.items if x.iid == row["weapon"]), None)
    if it is None:                                  # a natural attack
        nid = str(row["weapon"]).rsplit(":", 1)[-1]
        return WEAPON_MARK + NATURAL.get(nid, FIST)
    return thing(session, it, session.view("items")["gear"])

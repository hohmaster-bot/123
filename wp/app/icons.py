"""Which small picture stands beside a name (package 79b part D), without Qt. The answer is a short code that the
window paints (wp/ui/icons.py): "w:<weapon picture>" (data/weapon_icons.json), "s:<slot picture>" (slot_icons.json),
"m:<armor|shield>:<class of weight>" (a coloured square), "" = none. The word of the class is in the hover and in the
column "Category", so the colour is never the only sign."""
import io
import json
import os

from wp.app import gear_data as gd
from wp.app import mastery_data
from wp.model.character import SHIELD, WEAPON
from wp.model.items import BASE_KIND

WEAPON_MARK, SLOT_MARK, SQUARE = "w:", "s:", "m:"
COMMON, FIST = "weapon", "fist"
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
    """The class of weight of a square in words, "" for another picture."""
    return tr("choice.category." + code.rsplit(":", 1)[1]) if code.startswith(SQUARE) else ""


def weapon(session, own="", groups=()):
    """The own picture of the weapon, else the one of its first group that has one, else the common weapon."""
    if own:
        return WEAPON_MARK + str(own)
    for gid in groups or ():
        found = mastery_data.entry(session, gid)
        if found and found.get("icon"):
            return WEAPON_MARK + str(found["icon"])
    return WEAPON_MARK + COMMON


def usable(it):
    """A thing that is used: charges, uses per cycle or activation."""
    return bool((it.usage and it.usage.charges_max) or it.activation_day or it.activation_decade or it.effects_on)


def uses(it):
    """"1/2" = the uses left of all, "" = the thing has no charges."""
    u = it.usage
    return "%d/%d" % (u.charges_current, u.charges_max) if u and u.charges_max else ""


def item(session, it, gear):
    """The picture of a thing of the sheet; gear = session.view("items")["gear"]."""
    if it.iid == gd.UNARMED or gear["places"].get(it.iid) == gd.READY:
        return SLOT_MARK + "unarmed"
    mark = square(SHIELDS, it.shield_type) if it.kind == SHIELD or it.shield_type else square(ARMOR, it.armor_type)
    if mark:
        return mark
    if it.kind == WEAPON or it.groups:
        return weapon(session, it.icon, it.groups)
    if it.base_buff:
        return SLOT_MARK + (BUFF_USE if usable(it) else BUFF)
    return SLOT_MARK + gd.icon_kind(it, gear)


def entry(session, kind, e):
    """The picture of a catalog entry of the kind."""
    if kind == "weapons":
        return weapon(session, e.get("icon"), e.get("groups"))
    if kind == "weapon_groups":
        return weapon(session, e.get("icon"))
    if kind == "armor_shields":
        return square(SHIELDS if e.get("kind") == SHIELDS else ARMOR, e.get("category"))
    if kind != "items":
        return ""
    if e.get("base_buff") or e.get("kind") == BASE_KIND:
        used = (e.get("usage") or {}).get("charges") or e.get("activation_day") or e.get("activation_decade") or e.get("effects_on")
        return SLOT_MARK + (BUFF_USE if used else BUFF)
    if e.get("kind") == SHIELDS:
        return SLOT_MARK + "hands"
    return SLOT_MARK + str(e.get("slot") or ("consumable" if e.get("consumable") else gd.THING))


def attack(session, row):
    """The picture of an attack row (wp/app/attack_rows.py)."""
    ch = session.character
    it = next((x for x in ch.items if x.iid == row["weapon"]), None)
    if it is None:                                  # a natural attack
        nid = str(row["weapon"]).rsplit(":", 1)[-1]
        return WEAPON_MARK + NATURAL.get(nid, FIST)
    if it.iid == gd.UNARMED:
        return WEAPON_MARK + FIST
    return weapon(session, it.icon, it.groups)

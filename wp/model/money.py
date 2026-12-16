"""The line "Den'gi" (package 69 A; RULES/items_tabs.md "Money"): one number the player types and changes freely.

Stored in SILVER, whole (Character.money; may be below 0: a warning, never a block), shown in gold: 1 gold = the
constant items.silver_per_gold silver (Item.price_sp: "price in silver (1 gp = 10 sp)"). A catalog purchase takes the
price of the card: the field named in catalog_schemas.json "take": "money": a number = silver (weapons), a text
"3 gp" / "5 sp" (armor and shields). A price in another currency ("15 pr.") or no price = None: not known, nothing is
taken (open question Q489)."""
import math
import re

from wp.rules_data import rules as rd

PER_GOLD = rd.ref("items.silver_per_gold")
_TEXT = re.compile(r"^\s*(?P<n>\d+)\s*(?P<unit>gp|sp)\.?\s*$", re.IGNORECASE)


def price_of(entry, field):
    """The price of a catalog entry in silver, or None = not known."""
    v = entry.get(field) if field else None
    if isinstance(v, bool) or v in (None, ""):
        return None
    if isinstance(v, int):
        return v if v >= 0 else None
    m = _TEXT.match(str(v))
    if not m:
        return None
    return int(m.group("n")) * (int(PER_GOLD) if m.group("unit").lower() == "gp" else 1)


def text(silver):
    """Silver as gold: 125 -> "12.5", -30 -> "-3"."""
    per = int(PER_GOLD)
    whole, rest = divmod(abs(int(silver)), per)
    frac = ("%.6f" % (rest / per)).rstrip("0")[1:] if rest else ""
    return ("-" if silver < 0 else "") + str(whole) + frac


def parse(value):
    """The typed gold ("12", "12.5", "12,5") in silver, or None = not a number."""
    try:
        v = float(str(value).strip().replace(",", ".").replace(" ", ""))
    except ValueError:
        return None
    return int(round(v * int(PER_GOLD))) if math.isfinite(v) else None

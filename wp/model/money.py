"""The line "Den'gi" (packages 69, 70; RULES/items_tabs.md "Money"): one plain whole number the player types and changes
freely (Character.coins; may be below 0: a warning, never a block). The owner, package 70: prices are plain conditional
units: "15" = 15, "15 pr." = 15: the number of the card as it is written, its currency word is not read.

A catalog purchase takes the price of the card: the field named in catalog_schemas.json "take": "money". No number in it =
None: no price, such a thing is only added for free (loot)."""
import re

_PRICE = re.compile(r"^\s*(\d+)")


def price_of(entry, field):
    """The price of a catalog entry, or None = it has none."""
    v = entry.get(field) if field else None
    if isinstance(v, bool) or v in (None, ""):
        return None
    if isinstance(v, int):
        return v if v >= 0 else None
    m = _PRICE.match(str(v))
    return int(m.group(1)) if m else None


def parse(value):
    """The typed whole number ("12", "-3", "1 200"), or None = not one."""
    try:
        return int(str(value).strip().replace(" ", "").replace("\u2212", "-"))
    except ValueError:
        return None

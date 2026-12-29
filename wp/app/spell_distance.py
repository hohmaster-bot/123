"""How far a spell reaches, as a finished number for the hero (package 95.2; the owner, 26 Dec 22:42), without Qt.

"close (25 ft. + 5 ft./2 levels)" at caster level 5 = 35 ft: always the numbers of the entry itself (some differ), whole steps only.
"personal" = on oneself, "personal or touch" and "touch" = touch. What cannot be read = the word "text": the card has the original."""
import re

SELF, TOUCH, ANY, TEXT, NONE, FEET, MILES = "self", "touch", "any", "text", "none", "feet", "miles"
SAME = ((r"\bfeet\b|\bf t\.", "ft."), (r"\btwo levels", "2 levels"), (r"caster ", ""), (r"ft\. (\d)/levels", r"ft./\1 levels"))      # slips of the books
GROWS = re.compile(r"(\d+)\s*ft\.?\s*(?:\+|plus)\s*(?P<more>\d+)\s*ft\.?\s*/?\s*(?P<per>\d+)?\s*levels?", re.I)
EACH = re.compile(r"(\d+)\s*(?P<unit>ft\.?|feet|miles?)\s*(?:/|per )\s*(?P<per>\d+)?\s*levels?", re.I)
FIXED = re.compile(r"(\d+)\s*-?\s*(?P<unit>ft\b|feet|foot|miles?)", re.I)
VARIANT = re.compile(r",\s*(mass|communal|greater|lesser|improved|superior)\b.*$", re.I)


def read(text, level):
    """(the kind, the number) of the words of an entry at this caster level."""
    t = " ".join(str(text or "").lower().replace(",", "").split())
    if not t:
        return NONE, 0
    for was, now in SAME:
        t = re.sub(was, now, t)
    if "cube" in t or "hex" in t:
        return TEXT, 0
    m = GROWS.search(t)
    if m:
        return FEET, int(m.group(1)) + int(m["more"]) * (int(level) // int(m["per"] or 1))
    m = EACH.search(t)
    if m:
        return (MILES if m["unit"].startswith("mile") else FEET), int(m.group(1)) * (int(level) // int(m["per"] or 1))
    m = FIXED.search(t)
    if m and not t.startswith("touch"):
        return (MILES if m["unit"].startswith("mile") else FEET), int(m.group(1))
    if "touch" in t:
        return TOUCH, 0
    if t.startswith("personal") or t.startswith("you"):
        return SELF, 0
    return (ANY, 0) if t.startswith("unlimited") else (TEXT, 0)


def _named(name, entries):
    """A variant without a distance of its own has the one of the spell it is a variant of."""
    base = VARIANT.sub("", str(name)).strip().lower()
    return next((str(e.get("range") or "") for e in entries if str(e.get("name", "")).lower() == base), "") if base != str(name).strip().lower() else ""


def of(ch, spell, entries=()):
    from wp.model import classes as klass
    get = spell.get if isinstance(spell, dict) else lambda k: getattr(spell, k, "")
    return read(get("range") or _named(get("name"), entries), klass.caster_level(ch))


def shown(tr, session, spell):
    """The column of the list: the finished words for the hero of the session."""
    from wp.rules_data import rules as rd
    with rd.using(session.character):
        return words(tr, of(session.character, spell))


def words(tr, found):
    """The short words of the column: "35 ft", "touch", "on oneself"."""
    kind, n = found
    return tr("distance." + kind, n=n)

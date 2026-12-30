"""The skills of the new main screen (package 94B, ux4 V3), without Qt.

stats(session, tr) = the six rows "a skill from a characteristic": what an untrained skill of it throws now.
every(session, tr) = every skill of the catalog and of the sheet; mine(...) = those with a rank or with a number of their own (from a class, a
race, a feat, a thing, the player), also one that works only sometimes, so the list never jumps when an enemy is chosen. A number that
hits every skill is no reason. rest(...) = "the other knowledge": one row for a number that is given to the whole group."""
import re
from typing import NamedTuple

from wp.app import ui_data
from wp.core import skills as sk
from wp.model import ability_choice as ach
from wp.model import derived_view as dv
from wp.model import items as itm
from wp.model.character import ABILITIES
from wp.rules_data import rules as rd

KNOWLEDGE, CRAFT, PLAIN = "know_", "craft_", ""
PARTS = (PLAIN, KNOWLEDGE, CRAFT)
OWN = "skill:"
ARMOR_STATS = ("str", "dex")
_ROMAN = re.compile(r"\s+[IVX]+$")


class Row(NamedTuple):
    sid: str
    name: str
    number: int
    tier: str = sk.NORMAL
    ranks: int = 0
    there: bool = False                # it stands on the sheet: it has a card of sources
    part: str = PLAIN
    stat: str = ""


def _part(sid):
    return next((p for p in (KNOWLEDGE, CRAFT) if sid.startswith(p)), PLAIN)


def _word(name):
    """"Knowledge (magic)" -> ("Knowledge", "magic"); the mark of a family and the roman number go."""
    name = name.replace("(\u0445)", "").replace("(x)", "")
    sub = ""
    if ":" in name:
        name, _s, sub = name.partition(":")
    name = _ROMAN.sub("", " ".join(name.split()))
    if "(" in name and not sub:
        name, _s, sub = name.partition("(")
        sub = sub.rstrip(") ")
    return name.strip(), sub.strip()


def named(tr, sid):
    """THE word of a skill from its id (package 101, A10): "craft_3:smith" -> "Craft: smith", never the id; a typed name stays as it is."""
    family, _s, sub = str(sid).partition(":")
    key = "skill." + (family if sub else str(sid))
    word = tr(key)
    if word == key:
        return str(sid)
    return "%s: %s" % (family_word(word), sub) if sub else word


def family_word(word):
    """The name of a family without its mark and its number: "Craft (x) III" -> "Craft", "Knowledge (culture) (x)" -> "Knowledge (culture)"."""
    head, inner = _word(word)
    return "%s (%s)" % (head, inner) if inner else head


def shown(name, bare=False):
    head, sub = _word(name)
    return sub if bare and sub else "%s: %s" % (head, sub) if sub else head


def _row(ch, s, name, there):
    return Row(s.name, shown(name), dv.skill_value(ch, s), s.tier, sk.effective_ranks(s, ch.level), there, _part(s.name), s.stat)


def every(session, name_of):
    """name_of(id) = the word of a skill."""
    ch = session.character
    with rd.using(ch):
        have = {s.name: s for s in ach.skills(ch)}
        out = [_row(ch, s, name_of(k), True) for k, s in have.items()]
        families = {k.partition(":")[0] for k in have}
        for e in ui_data.catalog_all(session, "skills"):
            if e["id"] not in have and e["id"] not in families and not e.get("sample"):
                s = sk.Skill(e["id"], e["stat"], armor_penalty_applies=e["stat"] in ARMOR_STATS)
                out.append(_row(ch, s, name_of(e["id"]), False))
    return tuple(sorted(out, key=lambda r: (PARTS.index(r.part), r.name.lower())))


def stats(session):
    """((characteristic, number), ...): Str, Dex, Con, Int, Wis, Cha."""
    ch = session.character
    with rd.using(ch):
        return tuple((a, dv.skill_value(ch, sk.Skill("stat_" + a, a, armor_penalty_applies=a in ARMOR_STATS))) for a in ABILITIES)


def _effects(ch):
    for coll in (ch.feats, ch.statuses, tuple(i for i in ch.items if itm.on_doll(i) or itm.in_hand(i)), ch.templates, ch.quirks):
        for x in coll:
            yield from getattr(x, "effects", ()) or ()


def own_numbers(ch):
    """The ids of the skills something gives a number of its own, working now or not."""
    out = {e.target[len(OWN):] for e in _effects(ch) if e.target.startswith(OWN)}
    return out | {r.number[len(OWN):] for r in ch.source_rows if r.number.startswith(OWN)}


def mine(session, name_of):
    """(the rows, the row "the other knowledge" or None = ("", number or None))."""
    ch = session.character
    rows, own = every(session, name_of), own_numbers(ch)
    know = [r for r in rows if r.part == KNOWLEDGE]
    whole = bool(know) and all(r.sid in own for r in know)               # a number for the whole group
    out = [r for r in rows if r.ranks > 0 or r.tier != sk.NORMAL or r.sid in own and not (whole and r.part == KNOWLEDGE)]
    if not whole:
        return tuple(out), None
    left = [r for r in know if r not in out]
    if not left:
        return tuple(out), None
    base = dict(stats(session))
    gives = {r.number - base[r.stat] for r in left}
    return tuple(out), ("rest", gives.pop() if len(gives) == 1 and gives != {0} else None)


def armor(session, name_of):
    """(the penalty of the armour, how many skills take it); (0, 0) = none."""
    ch = session.character
    with rd.using(ch):
        n = dv.item_skill_penalty(ch) + dv.load_skill_penalty(ch)
    return (n, sum(1 for r in every(session, name_of) if r.stat in ARMOR_STATS)) if n else (0, 0)


def rank(tier):
    """The frame of the button (ns_look.py)."""
    return {sk.ADVANCED: "advanced", sk.SPECIALIZED: "specialised"}.get(tier, "")


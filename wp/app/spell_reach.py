"""Whom a spell can be cast on (package 95 N3; the owner, 28 Dec: "Cast" = always the hero himself, a small button = the others), without Qt.

others(session, spell) = does the small button stand there: the spell gives a status, temporary HP or healing and may reach somebody else.
many(spell) = it reaches several at once: the field `targets` of the entry ("many"), else a guess from the words of its card."""
import re

from wp.app import creature_view as cv
from wp.app import spell_self
from wp.app import spell_throws as spt
from wp.model import spell_blocks

HERO, OTHER = "@hero", ""              # who = HERO, OTHER (somebody of another player) or the id of a creature
MANY = "many"
GIVES = ("heal", "temp_hp")
WORDS = re.compile(r"/\s*(?:\d+\s+|two\s+|three\s+)?levels?\b.*\bapart\b|\bcreatures\b|\ballies\b|\ball(?:y| your)\b.*\ballies\b", re.I)


def gives(session, spell):
    """Does the cast leave something on the one it is cast on."""
    return bool(spell_self.on_cast(spell) or spell_self.picks(spell)) or any(spt.what(g) in GIVES for g in spt.groups(session.character, spell))


def others(session, spell):
    return spell is not None and gives(session, spell) and not spell_blocks.own_only(spell)


def many(spell):
    said = getattr(spell, "targets", "")
    if said:
        return said == MANY
    return any(WORDS.search(str(getattr(spell, k, "") or "")) for k in ("target", "area"))


def creatures(session):
    """((id, name, HP, most HP), ...): the living creatures in the order of the strip."""
    found = [b["head"] for b in cv.listed(session) if b["head"]["active"] and not b["head"]["down"]]
    return tuple((h["id"], n, h["hp"], h["hp_max"]) for h, n in zip(found, short_names([h["name"] for h in found])))


def short_names(names):
    """Without the word of a sample before the name and the bracket after it; equal names get a number: "Wolf", "Wolf 2"."""
    out, seen = [], {}
    for name in names:
        word = name.partition(": ")[2] if name.startswith(cv.SAMPLES) else name
        word = word.partition(" (")[0].strip() or name
        word = word[:1].upper() + word[1:]
        seen[word] = seen.get(word, 0) + 1
        out.append(word if seen[word] == 1 else "%s %d" % (word, seen[word]))
    return out

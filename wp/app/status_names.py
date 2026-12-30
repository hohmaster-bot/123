"""How a shipped status is called and what it changes (package 102, B5 [OWNER]): the status of a spell by its English name, the Russian one behind it
("Bless \u00b7 Blagoslovenie"), found by both; its card says what it changes instead of "a status of the spell ...". The words: data/status_words.json
{status id: {"spell": the English name of its spell, "what": the numbers in words}}."""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "status_words.json")
COMMON, SPELL, EVERY = "common", "spell", ""           # the filter "Common / Of spells / All"
DOT = " \u00b7 "
_WORDS = {}


def words():
    if not _WORDS:
        with open(PATH, encoding="utf-8") as f:
            _WORDS.update(json.load(f))
    return _WORDS


def spell(entry):
    """The English name of the spell this status belongs to, "" = a common one."""
    return words().get(entry.get("id"), {}).get("spell", "")


def shown(entry):
    name, en = str(entry.get("name") or entry.get("id")), str(entry.get("name_en") or "")
    head = en or spell(entry)
    return head + DOT + name if spell(entry) and head and head.casefold() != name.casefold() else name


def what(entry):
    return words().get(entry.get("id"), {}).get("what", "")


def fits(entry, way):
    return way == EVERY or bool(spell(entry)) == (way == SPELL)

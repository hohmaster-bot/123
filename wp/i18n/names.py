"""The words that a rule set may call by another name (package 86 N, [OWNER]: "change it in one place").

A text of ru.json / en.json holds a mark in place of the word: {~balance.gen}; a capital letter of the mark
({~Balance.gen}) gives the word with a capital letter. names.json holds the base words in the cases they are used in
(nom gen dat acc ins prep short; English: one form); a rule set writes only what differs, in its "names" field of
wp/catalog/data/mechanics.json. follow(session) says whose rule set is the present one.
"""
import io
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
RULE_SETS = os.path.join(HERE, "..", "catalog", "data", "mechanics.json")
MARK = re.compile(r"\{~([A-Za-z_]+)\.([a-z]+)\}")
_CACHE = {}
_whose = []                             # the sessions that were followed, the last one counts


def _data():
    if not _CACHE:
        with io.open(os.path.join(HERE, "names.json"), encoding="utf-8") as f:
            _CACHE["base"] = json.load(f)["names"]
        with io.open(RULE_SETS, encoding="utf-8") as f:
            _CACHE["sets"] = {e["id"]: e.get("names", {}) for e in json.load(f)["entries"]}
    return _CACHE


def follow(session):
    """The rule set of this session's character is the present one from now on."""
    unfollow(session)
    _whose.append(session)


def unfollow(session):
    if session in _whose:
        _whose.remove(session)


def mid():
    if not _whose:
        return "classic"
    ch = _whose[-1].character
    return ch.mechanics.mid if ch is not None else "classic"


def word(nid, case, lang, rules=None):
    """The word of an id in a case, in the rule set; None for an unknown id."""
    data = _data()
    for table in (data["sets"].get(rules or mid(), {}), data["base"]):
        forms = table.get(nid, {}).get(lang)
        if forms:
            return forms.get(case) or forms.get("nom")
    return None


def fill(text, lang, rules=None):
    """rules: the words of this rule set (a text of the catalog); None = of the character that is open."""
    if "{~" not in text:
        return text

    def one(found):
        nid, case = found.group(1), found.group(2)
        got = word(nid.lower(), case, lang, rules)
        if got is None:
            return found.group(0)
        return got[:1].upper() + got[1:] if nid[:1].isupper() else got
    return MARK.sub(one, text)


def fill_entry(value, rules):
    """A catalog entry of a rule set with its words in place of the marks (package 87A): what is taken from the catalog
    onto a sheet has the finished words."""
    if isinstance(value, str):
        return fill(value, "ru", rules)
    if hasattr(value, "items"):
        return {k: fill_entry(v, rules) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [fill_entry(v, rules) for v in value]
    return value

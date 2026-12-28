"""The abbreviations as each player is used to (package 94B): one table (abbreviations.json), one place that changes a shown text.

said(text) -> the text with every abbreviation of any set in the words of the chosen set. Only whole words, only in Russian texts (the
English ones always say AC, BAB, DC, CMB, CMD). The setting: "abbreviations"."""
import functools
import io
import json
import os
import re

SETTING = "abbreviations"
with io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "abbreviations.json"), encoding="utf-8") as _f:
    _DATA = json.load(_f)
SETS = tuple(_DATA["sets"])
DEFAULT = SETS[0]
_ID = {w: i for words in _DATA["sets"].values() for w, i in zip(words, _DATA["ids"])}
_ID.update(_DATA["old"])
_WORD = re.compile(r"(?<!\w)(%s)(?!\w)" % "|".join(sorted(map(re.escape, _ID), key=len, reverse=True)))


def words(name):
    return dict(zip(_DATA["ids"], _DATA["sets"].get(name) or _DATA["sets"][DEFAULT]))


def chosen():
    """The set of the player whose window is open."""
    from wp.i18n import names
    if not names._whose or not hasattr(names._whose[-1], "setting"):
        return DEFAULT
    return names._whose[-1].setting(SETTING)


def said(text, name=None):
    return _said(text, name or chosen()) if isinstance(text, str) and text else text


@functools.lru_cache(maxsize=4096)
def _said(text, name):
    mine = words(name)
    return _WORD.sub(lambda m: mine[_ID[m.group(1)]], text)


def shown(text):
    """A text of the catalog or of the player on the screen: only in the Russian program."""
    from wp.i18n import names
    russian = not names._whose or not hasattr(names._whose[-1], "setting") or names._whose[-1].setting("language") == "ru"
    return said(text) if russian else text

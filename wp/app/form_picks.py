"""Package 80: the fields of a weapon that are chosen, not typed (the damage types by their words, the crit range and the
multiplier from a list, dice with a hint). Qt-free; the widgets: wp/ui/form_picks.py. The lists are in forms.json.

picks(key) -> ((stored value, shown text), ...) of a number chosen from a list, or None.
split(text) -> (the damage type ids a stored text names, the words that name none); join(ids, others) -> a stored text
("P/S", "fire"): the physical types by their letters, as the shipped cards write them.
"""
import re

from wp.app import forms

TYPES_KEY = "dmg_type"
LETTERS = {"piercing": "P", "slashing": "S", "bludgeoning": "B"}
_WORDS = re.compile(r"[A-Za-z]+")


def picks(key):
    """The crit range is stored as the lowest d20 that threatens and shown as a range; the multiplier as "x2"."""
    spec = forms.DEF["picks"].get(key)
    if spec is None:
        return None
    top = spec.get("top")
    return tuple((v, spec["text"].format(low=v, top=top) if v != top else str(v)) for v in spec["values"])


def hint(key):
    """The example written in an empty line, "" = none."""
    return forms.DEF["hints"].get(key, "")


def split(text, known):
    ids, others = [], []
    by_letter = {v: k for k, v in LETTERS.items()}
    for w in _WORDS.findall(str(text or "")):
        t = by_letter.get(w.upper(), w.lower())
        if t in known:
            ids.append(t)
        else:
            others.append(w)
    return tuple(dict.fromkeys(ids)), tuple(others)


def join(ids, others=()):
    return "/".join([LETTERS.get(i, i) for i in ids] + list(others))

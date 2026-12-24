"""Package 80: the fields of a weapon that are chosen, not typed (the damage types by their words, the crit range and the
multiplier from a list, dice with a hint). Qt-free; the widgets: wp/ui/form_picks.py. The lists are in forms.json.

picks(key) -> ((stored value, shown text), ...) of a number chosen from a list, or None.
split(text) -> (the damage type ids a stored text names, the words that name none); join(ids, others) -> a stored text
("P/S", "fire"): the physical types by their letters, as the shipped cards write them.
"""
import re

TYPES_KEY = "dmg_type"
LETTERS = {"piercing": "P", "slashing": "S", "bludgeoning": "B"}
_WORDS = re.compile(r"[A-Za-z]+")


def _def():
    from wp.app import forms         # forms.py imports this module
    return forms


def when(form):
    """The fields of a form that are shown only for one value of another field, or None."""
    return _def().DEF["forms"].get(form, {}).get("when")


def added(session, form, collection, rec, oid, fields):
    """The fields of a record form as they are shown: a maneuver's tick holds what is true now (untouched = still not
    said, package 80); "use as" for a weapon with two or more ways (package 78)."""
    forms = _def()
    if collection == "maneuvers":
        from wp.model import maneuver_view as mv
        fields = [f._replace(kind=forms.BOOL, choices=None, value=mv.counts_attack(rec)) if f.key == "counts_attack"
                  else f for f in fields]
    if form in forms.USE_FORMS:
        from wp.app import mastery_data
        state = mastery_data.use_state(session, oid)
        if state is not None:
            fields.append(forms.Field(mastery_data.USE_FIELD, forms.ENUM, state[0], ("",) + tuple(state[1]), None, None,
                                      True))
        state = mastery_data.continues_state(session, oid)     # package 85: a weapon trained by name
        if state is not None:
            fields.append(forms.Field(mastery_data.CONTINUES_FIELD, forms.ENUM, state[0], ("",) + state[1], None, None,
                                      True))
    return fields


def picks(key):
    """The crit range is stored as the lowest d20 that threatens and shown as a range; the multiplier as "x2"."""
    spec = _def().DEF["picks"].get(key)
    if spec is None:
        return None
    top = spec.get("top")
    return tuple((v, spec["text"].format(low=v, top=top) if v != top else str(v)) for v in spec["values"])


def hint(key):
    """The example written in an empty line, "" = none."""
    return _def().DEF["hints"].get(key, "")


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

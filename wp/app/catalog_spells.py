"""The spells of the catalog window by class, circle and school (package 95 C5; the owner, 28 Dec 22:27-22:32), without Qt.

THE CIRCLE BELONGS TO THE CLASS: levels(entry) reads "cleric/oracle 2, sorcerer/wizard 3" of the entry. A class chosen = its circle decides the
group, the filter and the price; "all" classes = under each circle when a circle is chosen, once under the lowest one else. found(...) and
rank(...) = the search of every kind: the whole name, its beginning, the beginning of a word, the rest; the Russian name of a spell is
the name of its status (nothing is invented: the others have none)."""
import re

ALL = ""
SCHOOLS = ("abjuration", "conjuration", "divination", "enchantment", "evocation", "illusion", "necromancy", "transmutation", "universal")
OWN = {"volshebnik": "wizard", "koldun": "sorcerer", "sample_mage": "wizard", "sample_cleric": "cleric"}      # the class of a hero -> the list of its spells
PART = re.compile(r"^\s*([A-Za-z][A-Za-z /]*?)\s+(\d)\b")
WORD = re.compile(r"[^\W_]+", re.UNICODE)
WHOLE, STARTS, IN_WORD, INSIDE, NO = "0", "1", "2", "3", ""


def levels(entry):
    """{class id: circle} in the order of the entry."""
    out = {}
    for part in str(entry.get("levels") or "").split(","):
        m = PART.match(part)
        for name in m.group(1).split("/") if m else ():
            out.setdefault(name.strip().lower().replace(" ", "_"), int(m.groups()[-1]))
    return out


def circles(entry):
    """Every circle it is of; without the words of the classes the one of the entry."""
    return tuple(sorted(set(levels(entry).values()))) or (int(entry.get("circle") or 0),)


def school(entry):
    word = str(entry.get("school") or "").split("(")[0].strip().lower()
    return word if word in SCHOOLS else ""


def own_class(session):
    """The list of the hero's class ("" = the program does not know which, or he has no spells)."""
    return OWN.get(session.character.class_id, ALL) if session.character is not None else ALL


def starts_with_own(session):
    """Godbound: every class may take every spell, so the choice begins at "all"."""
    return bool(own_class(session)) and not free_for_all(session)


def free_for_all(session):
    """Godbound: the classes are only words beside the circles."""
    from wp.model import rule_set
    return rule_set.slots_forbidden(session.character)


def placed(rows, cls=ALL, circle=None, of_school=""):
    """[(circle, school, row), ...] sorted by circle, school, name: where each spell stands."""
    out = []
    for r in rows:
        kind = school(r.entry)
        if of_school and kind != of_school:
            continue
        if cls:
            n = levels(r.entry).get(cls)
            at = (n,) if n is not None else ()
        else:
            at = circles(r.entry) if circle is not None else circles(r.entry)[:1]
        out += [(n, kind, r) for n in at if circle is None or n == circle]
    order = {s: i for i, s in enumerate(SCHOOLS)}
    return sorted(out, key=lambda x: (x[0], order.get(x[1], len(order)), x[-1].name.casefold()))


def default_circle(entry, cls=ALL):
    """What "learn as" begins with: the circle of the class, else the lowest."""
    return levels(entry).get(cls, circles(entry)[0]) if cls else circles(entry)[0]


def ru_name(entry):
    named = (entry.get("name_i18n") or {}).get("ru")
    if named:
        return str(named)
    block = entry.get("status_block") or ()
    return re.sub(r"\s*\([A-Za-z' ,]+\)$", "", str(block[0].get("name") or "")) if len(block) == 1 else ""


def names(entry):
    return tuple(str(x) for x in (entry.get("name"), entry.get("name_en"), ru_name(entry)) + tuple((entry.get("name_i18n") or {}).values()) if x)


def rank(entry, text):
    """How well the entry answers the search: "0" the best, "" not at all."""
    t, best = " ".join(str(text or "").lower().split()), NO
    for name in names(entry):
        low = name.lower()
        got = WHOLE if low == t else STARTS if low.startswith(t) else IN_WORD if any(
            low[m.start():].startswith(t) for m in WORD.finditer(low)) else INSIDE if t in low else NO
        if got and (not best or got < best):
            best = got
    return best


def found(rows, text):
    """The rows of the search, the best first."""
    if not str(text or "").strip():
        return tuple(rows)
    made = [(rank(r.entry, text), len(r.name), r.name.casefold(), r) for r in rows]
    return tuple(x[-1] for x in sorted((m for m in made if m[0]), key=lambda x: x[:-1]))


def whose(tr, entry, cls=ALL):
    """"Wizard 2, sorcerer 2, bard 3": the class of the hero first."""
    got = levels(entry)
    order = ([cls] if cls in got else []) + [c for c in got if c != cls]
    return [(class_word(tr, c), got[c], c == cls) for c in order]


def class_word(tr, cid):
    key = "spell_class." + cid
    return tr(key) if tr(key) != key else cid.replace("_", " ")


def mana(circle):
    from wp.core import magic as mg
    return mg.circle_mana(int(circle))

"""Words of the makers of the data (package 91, point 4, Q628): "seed, the author fills it in", "auto, check it", the licence,
numbers of packages and questions. The player never sees them: the shipped entries are written without them (a test walks over
every shown text), and a copy taken by an older version loses them while its file is read (clean_tree). Where the data come
from stands in the Help (wp/legal)."""
import re

SINCE = "2026.12.26.1"                  # files written by an older version may still have the words
SHOWN = ("text", "note", "book", "situational", "desc", "description")            # the keys whose words a player reads and a catalog may have filled
_NUMBERS = (r"(?:\u043f\u0430\u043a\u0435\u0442\u0430? \d+[A-Z]?(?: [A-Z]\d?)?|package \d+[A-Z]?(?: [A-Z]\d?)?|Q\d{2,3}(?: ?/ ?Q\d{2,3})*"
            r"|[a-z_]+\.md(?: (?:\"[^\"]*\"|\u00ab[^\u00bb]*\u00bb|[^(),;\"\u00ab]*))?)")
RULES = tuple((re.compile(a), b) for a, b in (
    # "Semya, avtor zapolnit. OGL (Pathfinder 1e, sostoyanie Dazed): "
    (r"^(?:\u0421\u0435\u043c\u044f, \u0430\u0432\u0442\u043e\u0440 \u0437\u0430\u043f\u043e\u043b\u043d\u0438\u0442\. )?OGL \(Pathfinder 1e[^)]*\): ", ""),
    (r"^\[\u0430\u0432\u0442\u043e, \u043f\u0440\u043e\u0432\u0435\u0440\u0438\u0442\u044c\]\s*", ""),                 # "[avto, proverit']"
    (r" \(\u0430\u0432\u0442\u043e, \u043f\u0440\u043e\u0432\u0435\u0440\u0438\u0442\u044c\): [^.]*OGL\.", "."),       # "(avto, proverit'): ..."
    (r" \(OGL(?: [^)]*)?\)", ""),
    (r"^OGL \([^)]*\): ", ""),
    (r"[,;] " + _NUMBERS + r"(?=[,;)])", ""),               # "(like the wizard, Q359)" keeps the rest
    (r"\(" + _NUMBERS + r"[,;:] ", "("),
    (r" ?\(" + _NUMBERS + r"\)", "")))


def clean(text):
    """The text without the words of the makers; an ordinary text comes back as it is."""
    out = text
    for rule, new in RULES:
        out = rule.sub(new, out)
    return out[:1].upper() + out[1:] if out[:1] != text[:1] else out


def clean_tree(data):
    """The plain data of a file with every shown text cleaned."""
    if isinstance(data, dict):
        return {k: clean(v) if k in SHOWN and isinstance(v, str) else clean_tree(v) for k, v in data.items()}
    return [clean_tree(v) for v in data] if isinstance(data, list) else data

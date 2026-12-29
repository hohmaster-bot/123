"""What an effect may change, in words, for the lists of the effect forms (package 77). Qt-free.

offers(session, tr, consts) -> ((target id, words), ...), sorted: the six abilities first, then the rest by its words. A
family of the core (a target that ends with ":") is offered by its members: every ability, skill, damage type, resource of
the character, way to move, spell circle. A member that is not in the lists (a rule switch, a reminder) can still be typed
as the core writes it. consts: the rule numbers (const:<id>) too, at the end.
id_of(offers, text) -> the id of the words, else the text as typed.
"""
from wp.app import effect_text as et
from wp.catalog import store as cs
from wp.core import magic as mg
from wp.model import defense_view as dfv
from wp.model import standard as std
from wp.model.character import ABILITIES

MOVES = ("fly", "swim", "climb", "burrow")  # the ways to move that have a name (locale move.<id>)
STAT, CONST, ABSORBER = "stat:", "const:", "absorber:"


def _skills(session):
    own = [s.name for s in session.character.skills] if session.character is not None else []
    return tuple(dict.fromkeys(own + [e["id"] for e, _layer in cs.merged(session.catalog("skills"))]))


def _family(session, head):
    """The members of a family of targets, or None: not a list the program can make."""
    pools = tuple(p.pid for p in session.character.pools) if session.character is not None else ()
    return {"check:": ABILITIES, "skill:": _skills(session), "resist:": dfv.TYPES, "percent:": dfv.TYPES,
            "maneuver:": std.IDS,
            "pool_max:": pools, "move:": MOVES, "slots:": tuple(str(c) for c in mg.CIRCLES),
            ABSORBER: ("mana",) + tuple("pool:" + p for p in pools)}.get(head)


def offers(session, tr, consts=False):
    ch = session.character
    rest, numbers = [], []
    for t in session.view("effect_targets"):
        if t.startswith(CONST):
            numbers.append((t, et.target(tr, ch, t)))
        elif not t.endswith(":"):
            rest.append((t, et.target(tr, ch, t)))
        elif t != STAT:
            rest += [(t + m, et.target(tr, ch, t + m)) for m in _family(session, t) or ()]
    stats = [(STAT + a, et.target(tr, ch, STAT + a)) for a in ABILITIES]
    rest.sort(key=lambda x: x[1].casefold())
    numbers.sort(key=lambda x: x[1].casefold())
    return tuple(stats + rest + (numbers if consts else []))


ORDER = ("exact", "begins", "word", "inside")         # how a typed text fits the words of a target, the best first


def find(offered, text):
    """(the offers that fit the typed text, the sure one or None): the exact words first, then what begins with the text, then a word
    inside that begins with it, then the rest; sure = the only exact one, else the only one at all (package 99: "Damage" is not "Damage: fire")."""
    t = str(text or "").strip().casefold()
    if not t:
        return tuple(offered), None

    def rank(row):
        tid, words = row[0].casefold(), row[1].casefold()
        how = "exact" if t in (tid, words) else "begins" if words.startswith(t) else "word" if " " + t in words else "inside" if t in words or t in tid else ""
        return ORDER.index(how) if how else None
    ranked = [(rank(x), i, x) for i, x in enumerate(offered)]
    rows = tuple(x for r, _i, x in sorted((y for y in ranked if y[0] is not None), key=lambda y: (y[0], y[1])))
    exact = [x for r, _i, x in ranked if r == 0]
    return rows, exact[0] if len(exact) == 1 else rows[0] if len(rows) == 1 else None


def id_of(offered, text):
    t = str(text or "").strip()
    return next((i for i, words in offered if words == t), t)


def words_of(offered, tid):
    return next((words for i, words in offered if i == tid), tid)

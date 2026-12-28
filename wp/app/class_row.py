"""The one row of the class mechanism in the block of the attacks (package 94B, ux4 V1, V2), without Qt.

cells(session, tr) -> (Cell, ...) in the order of the data (data/main_mechanics.json "class_row"): only what the hero has. A class is
data: this module knows kinds, not classes. Cell.kind:
    count     a number between two arrows: a pool or the overload (step -> (command, params));
    lamp      a switch: a mark of statuses (sids), a button of an ability that switches a status (mech), one of several (mech, family);
    act       a button that happens at once (mech, or spend = (command, params)); idle = why it looks grey though a press asks;
    open      it opens the card of a pool;
    beast     the button of a creature that comes by itself;
    kinds     an attack with kinds (V1.10): a switch and a joined strip of its kinds (options), one at a time; the data: Status.strike kind_of.
overload_place(session) -> where the counter of the overload stands: "row", "left" or "" (ux4 V1.6). pools(session), statuses(session),
buttons(session) = what stands in the row (or in the card of its counter) and is not repeated anywhere else."""
from typing import Any, NamedTuple, Tuple

from wp.app import main_rows as mr
from wp.model import actives as ac
from wp.model import class_view as cv
from wp.model import derived_view as dv
from wp.rules_data import rules as rd

COUNT, LAMP, ACT, OPEN, BEAST, KINDS = "count", "lamp", "act", "open", "beast", "kinds"
ROW, LEFT = "row", "left"
RULES, IN_CARD, ONLY_NOW = mr._DATA["class_row"], mr._DATA["in_card"], frozenset(mr._DATA["now"])
WIDE = 2                               # columns of the main button when they are free
COLUMNS = 4
OVERLOAD = "overload"
READS = ("attack", "damage")


class Cell(NamedTuple):
    key: str
    kind: str
    name: str                          # the whole name (the hover)
    short: str                         # what stands in the cell
    value: int = 0
    most: Any = None
    on: bool = False
    why: str = ""                      # it cannot be pressed
    idle: str = ""                     # it can, but looks grey and asks first
    tip: str = ""
    mech: Any = None
    sids: Tuple[str, ...] = ()
    step: Any = None                   # (command, params) of one arrow; {"delta": 1} is put in by the window
    pool: str = ""
    wide: bool = False
    tight: str = ""                    # the word of a narrow window
    options: Tuple[Any, ...] = ()      # the kinds: ((sid, name, words of the hover), ...)


def _bases(ch):
    return {cv.base_id(f) for f in ch.feats if mr_reached(ch, f)}


def mr_reached(ch, f):
    from wp.model import stance_view as stv
    return stv.reached(ch, f)


def _reads_overload(ch):
    """An effect of an attack or a damage that counts the overload: a thing, an ability or a status of the hero."""
    def reads(effects):
        return any(e.target in READS and OVERLOAD in str(e.value) for e in effects or ())
    return any(reads(getattr(x, "effects", ())) for x in tuple(ch.feats) + tuple(ch.statuses) + tuple(i for i in ch.items if i.equipped))


def _casts(ch):
    """Mana or slots with a maximum, or a spell of his own (a thing that casts only its own spell gives none)."""
    return dv.mana_max(ch) > 0 or any(p is not None and p.max > 0 for p in dv.slot_pools(ch).values()) or bool(ch.spells)


def overload_place(session):
    ch = session.character
    if ch is None:
        return ""
    with rd.using(ch):
        owned = any(b.startswith(tuple(r["of"])) for r in RULES if r["kind"] == "mark" for b in _bases(ch))
        if owned or ch.class_id in OVERLOAD_CLASSES or _reads_overload(ch):
            return ROW
        return LEFT if _casts(ch) or ch.overload > 0 else ""


OVERLOAD_CLASSES = tuple(mr._DATA.get("overload_classes", ()))


def _found(session):
    """(the rule, what it needs) of every row of the data the hero has."""
    ch = session.character
    have, bases, pools = mr._have(ch), _bases(ch), {p.pid: p for p in ch.pools}
    for r in RULES:
        kind = r["kind"]
        if kind == "overload":
            if overload_place(session) == ROW:
                yield r, None
        elif kind == "mark":
            sids = tuple(s for s in r["statuses"] if any(x.sid == s for x in ch.statuses))
            if sids and any(b.startswith(tuple(r["of"])) for b in bases):
                yield r, sids
        elif kind == "family":
            data = next(d for d in mr.SWITCHES if d["id"] == r["key"])
            if any(m in have for m in data["members"]):
                yield r, data
        elif kind == "beast":
            if any(b in r["of"] for b in bases):
                yield r, None
        elif "pool" in r:
            if r["pool"] in pools:
                yield r, pools[r["pool"]]
        elif r["key"] in have:
            yield r, have[r["key"]]


def cells(session, tr):
    ch = session.character
    if ch is None:
        return ()
    out = []
    with rd.using(ch):
        have = mr._have(ch)
        for r, got in _found(session):
            c = _cell(session, tr, r, got, have)
            out.append(c._replace(tight=tr(r["tight"])) if r.get("tight") else c)
    out += _kinds(session, tr)
    wide = [c.key for c in out if c.kind in (ACT, BEAST)]
    if wide and COLUMNS - len(out) >= WIDE - 1 and len(wide) == 1:
        out = [c._replace(wide=c.key == wide[0]) for c in out]
    return tuple(out)


def _cell(session, tr, r, got, have):
    ch, kind, key = session.character, r["kind"], r["key"]
    word = tr(r["word"]) if r.get("word") else ""
    if kind == "overload":
        return Cell(key, COUNT, word, word, int(ch.overload), None, ch.overload > 0, step=("adjust_value", {"resource": OVERLOAD}))
    if kind == "count":
        view = session.view("resources")
        now = next((d for pid, _n, d in view["pools"] if pid == got.pid), {"current": 0, "max": 0})
        most = int(now["max"]) or None
        return Cell(key, COUNT, got.name or word, word, int(now["current"]), most, int(now["current"]) > 0,
                    step=("adjust_value", {"resource": "pool:" + got.pid}), pool=got.pid)
    if kind == "mark":
        on = any(ac.running(ch, s) for s in got)
        return Cell(key, LAMP, word, word, on=on, sids=got, tip="" if on else tr("class.field_tip"))
    if kind == "family":
        m = mr._family(session, tr, got, have)
        return Cell(key, LAMP, m.name, m.name, on=m.on, tip=m.tip, mech=m)
    if kind in ("spend", "card"):
        now = session.view("resources")["pools"]
        left = next((int(d["current"]) for pid, _n, d in now if pid == got.pid), 0)
        why = "" if left > 0 else tr("class.no_charges")
        if kind == "card":
            return Cell(key, OPEN, word, word, tip=_trigger(ch, got.pid), pool=got.pid)
        return Cell(key, ACT, word, word, why=why, tip=_trigger(ch, got.pid), step=("spend_pool", {"pid": got.pid, "n": r["n"]}))
    if kind == "beast":
        return _beast(session, tr, r)
    f, a = got
    m = mr._press(session, tr, key, have, ())
    if kind == "big":
        name = a.name.partition(":")[0]
        marked = any(ac.running(ch, s) for x in RULES if x["key"] == r["mark"] for s in x["statuses"])
        need = cv.formula_value(ch, a.min_overload) if a.min_overload else 0
        low = marked and int(ch.overload) < need
        return Cell(key, ACT, name, name, why="" if marked else tr("class.no_field"),
                    idle=tr("class.low", word=tr("class.overload"), n=int(ch.overload), need=need) if low else "", tip=m.tip, mech=m, wide=True)
    lamp = bool(a.add_status)
    return Cell(key, LAMP if lamp else ACT, a.name, word or m.name, on=m.on, why="" if m.on else m.why, tip=m.tip, mech=m)


def kind_statuses(ch):
    """{attack: (its statuses, ...)}: the kinds the hero has, in the order he took them."""
    out = {}
    for s in ch.statuses:
        if s.strike and s.strike.get("kind_of"):
            out.setdefault(s.strike["kind_of"], []).append(s)
    return out


def _kinds(session, tr):
    from wp.app import strikes as st
    out, ch = [], session.character
    for group, mine in kind_statuses(ch).items():
        now = next((s for s in mine if s.active), None)
        word = mine[0].name.partition(": ")[0]
        said = st.add_text(now or mine[0])
        options = tuple((s.sid, s.name.partition(": ")[2] or s.name, st.describe(tr, ch, s)) for s in mine)
        out.append(Cell("kinds:" + group, KINDS, word, word + (" " + said if said and said != "0" else ""), on=now is not None,
                        sids=tuple(s.sid for s in mine), options=options, pool=now.sid if now is not None else ""))
    return out


def kind_words(session):
    """What the kind that is on does to the target, in words ("no free attacks for 1 round")."""
    ch = session.character
    return ", ".join(str(s.strike.get("text", "")) for mine in kind_statuses(ch).values() for s in mine if s.active and s.strike.get("text"))


def _beast(session, tr, r):
    """How near the beast is: more tokens than the level and a pressure below 0."""
    from wp.model import beast
    ch, word = session.character, tr(r["word"])
    have, need, low = beast.near(ch)
    near = tr("class.beast_near", n=have, need=need) if have < need else tr("class.beast_pressure") if not low else word
    return Cell(r["key"], BEAST, word, near, tip=tr("class.beast_tip"), wide=True)


def _trigger(ch, pid):
    """The words of the reminder that speaks of this pool."""
    for f in ch.feats:
        if any(p.pid == pid for p in f.pools):
            return next((t.text for t in f.triggers if t.text), f.text)
    return ""


def pools(session):
    """The pools that stand in the row: not on the left once more."""
    ch = session.character
    if ch is None:
        return frozenset()
    return frozenset(got.pid for r, got in _found(session) if r["kind"] == "count")


def keys(session):
    """The buttons of abilities that stand in the row or in the card of a counter of it."""
    ch = session.character
    if ch is None:
        return frozenset()
    out = set()
    for r, got in _found(session):
        if r["kind"] in ("big", "press"):
            out.add(r["key"])
        elif r["kind"] == "family":
            out |= set(got["members"])
        elif r["kind"] == "count":
            out |= set(IN_CARD.get(got.pid, ()))
    return frozenset(out)


def in_card(session, pid):
    """The buttons of the card of a counter: ((feat, button), ...)."""
    have = mr._have(session.character)
    return tuple(have[k] for k in IN_CARD.get(pid, ()) if k in have)


def status_ids(session):
    """The statuses whose switch stands in the row."""
    ch = session.character
    if ch is None:
        return frozenset()
    out, have = set(), mr._have(ch)
    for r, got in _found(session):
        if r["kind"] == "mark":
            out |= set(r["statuses"])
        elif r["kind"] == "press" and got[1].add_status:
            out.add(got[1].add_status)
        elif r["kind"] == "family":
            out |= {have[m][1].add_status for m in got["members"] if m in have}
    return frozenset(out)

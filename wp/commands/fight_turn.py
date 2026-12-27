"""One line of the combat log turned round on the state of NOW (package 84 L; RULES/combat.md "Combat log and undo").

turn(now, back, done, same_round) -> a Character: `done` is the state the line made, `back` the state it came from (for
"put back" the two change places). A three-way merge; nothing after the line is computed again:
- what nobody changed since goes back exactly as it was;
- a number: now + (back - done), never below its floor, never over the maximum of now;
- a record the line put in is taken away (gone already = nothing), one it took away comes back, one it changed is merged
  field by field; other values go back only when they still are as the line left them;
- actions, reactions and the series of attacks belong to a round: only with same_round.
"""
import dataclasses
from typing import Mapping        # not collections.abc: a new module would refuse the update installer
from dataclasses import replace

from wp.commands import action_cmds, reaction_cmds
from wp.core import damage as dm
from wp.model import derived_view as dv
from wp.model import pool_view, summons
from wp.rules_data import rules as rd

KEEP = ("log", "log_seq", "journal_notes", "injury_counter", "trigger_counter", "creature_counter",
        "xp_counter")                          # counters that never go down and the journal: as now
PEAK = "combat_morale_peak"                    # a maximum, not a count: back only when it stands as the line left it
ROUND_BOUND = ("actions_current", "reactions_current", "iterative_count", "moves_round", "moves_last_round", "round_uses")
KEYS = ("iid", "fid", "rid", "mid", "pid", "spid", "xid", "nid", "did", "qid", "stid", "kid", "jid", "tid", "sid",
        "cid", "lid", "name")
FLOOR = ("moves_round", "temp_hp", "balance_current", "bp_current", "spirit_current", "iterative_count", "ov", "trauma", "overload")
CEILING = (("hp_current", dv.hp_max), ("balance_current", dv.balance_max), ("spirit_current", dv.spirit_max),
           ("bp_current", dv.bp_max))


def key_of(x):
    """The name a record keeps through its changes; None = it has none (matched by its value)."""
    if isinstance(x, str):
        return x
    weapon = getattr(x, "weapon", None)
    if weapon is not None:
        return weapon.name
    for k in KEYS:
        v = getattr(x, k, None)
        if isinstance(v, str) and v:
            return v
    return None


def _number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def merge(now, back, done):
    if back == done:
        return now
    if now == done:
        return back
    if _number(now) and _number(back) and _number(done):
        return now + (back - done)
    if dataclasses.is_dataclass(now) and type(now) is type(back) is type(done):
        out = {}
        for f in dataclasses.fields(now):
            v = merge(getattr(now, f.name), getattr(back, f.name), getattr(done, f.name))
            if v is not getattr(now, f.name):
                out[f.name] = v
        return replace(now, **out) if out else now
    if isinstance(now, Mapping) and isinstance(back, Mapping) and isinstance(done, Mapping):
        return _mapping(now, back, done)
    if isinstance(now, tuple) and isinstance(back, tuple) and isinstance(done, tuple):
        return _records(now, back, done)
    return now                                 # somebody changed it since the line


def _mapping(now, back, done):
    out = dict(now)
    for k in set(back) | set(done):
        if k in back and k in done:
            if k in out:
                out[k] = merge(out[k], back[k], done[k])
        elif k in done:
            out.pop(k, None)
        else:
            out.setdefault(k, back[k])
    return out


def _named(rows):
    """[(key, record)] with a number for a key that stands twice; None when a record has no name."""
    seen, out = {}, []
    for x in rows:
        k = key_of(x)
        if k is None:
            return None
        seen[k] = seen.get(k, 0) + 1
        out.append(((k, seen[k]), x))
    return out


def _insert(rows, at_back, item, index):
    """item comes back after the nearest record that stood before it."""
    for before in reversed(at_back[:index]):
        for i, (k, _x) in enumerate(rows):
            if k == before[0]:
                rows.insert(i + 1, item)
                return
    rows.insert(0, item)


def _records(now, back, done):
    named = [_named(x) for x in (now, back, done)]
    if any(x is None for x in named):
        return _values(now, back, done)
    rows, was, made = named[0], dict(named[1]), dict(named[2])
    rows = [(k, x) for k, x in rows if not (k in made and k not in was)]          # the line put it in
    for i, (k, x) in enumerate(rows):
        if k in was and k in made:
            rows[i] = (k, merge(x, was[k], made[k]))
    have = {k for k, _x in rows}
    for i, (k, x) in enumerate(named[1]):
        if k not in made and k not in have:                                       # the line took it away
            _insert(rows, named[1], (k, x), i)
    return tuple(x for _k, x in rows)


def _values(now, back, done):
    """Records without a name (a pain entry, a hit die of a level): by value, as many as the line added or took."""
    out, spare = list(now), list(back)
    for x in done:
        if x in spare:
            spare.remove(x)
        elif x in out:
            out.reverse()
            out.remove(x)
            out.reverse()
    extra = list(done)
    for x in back:
        if x in extra:
            extra.remove(x)
        else:
            out.append(x)
    return tuple(out)


CREATURE_ROUND = ("actions_used", "reactions_used", "attacks_made", "throws_made")


def _creatures(out, now, same_round):
    """Package 89A: what a creature spent belongs to its round too, and no count of it goes below 0."""
    have, rows = {c.cid: c for c in now.creatures}, []
    for c in out.creatures:
        if not same_round and c.cid in have:
            c = replace(c, **{n: getattr(have[c.cid], n) for n in CREATURE_ROUND})
        old = have.get(c.cid)
        if old is not None and c.hp_current > old.hp_current:         # never over the maximum of now, as the character
            c = replace(c, hp_current=min(c.hp_current, max(old.hp_current, summons.hp_max(out, c))))
        low = {n: 0 for n in CREATURE_ROUND + ("balance_current",) if getattr(c, n) < 0}
        rows.append(replace(c, **low) if low else c)
    return replace(out, creatures=tuple(rows)) if tuple(rows) != out.creatures else out


def _left(ch, field):
    with rd.using(ch):
        cur, mx = ((action_cmds.actions_current, action_cmds.actions_max) if field == "actions_current" else
                   (reaction_cmds.reactions_current, reaction_cmds.reactions_max))
        return mx(ch) - cur(ch)


def _spent(out, now, back, done, field):
    """Actions / reactions by what is SPENT of them (None in the sheet = all left)."""
    if getattr(back, field) == getattr(done, field):
        return out
    if getattr(now, field) == getattr(done, field):
        return replace(out, **{field: getattr(back, field)})
    spent = _left(now, field) + _left(back, field) - _left(done, field)
    with rd.using(out):
        if field == "actions_current":
            mx = action_cmds.actions_max(out)
            spent = max(0, min(mx, spent))
            return replace(out, actions_current=None if not spent else mx - spent)
        mx = reaction_cmds.reactions_max(out)
        spent = max(0, min(mx, spent))
        return replace(out, reactions_current=None if not spent else mx - spent + dv.reaction_penalty(out))


def _bounds(out, now, done):
    """Floors and the maxima of now, only for what was merged (what stood untouched is already exact)."""
    fix = {}
    merged = lambda name: getattr(now, name) != getattr(done, name)
    for name in FLOOR:
        if merged(name) and getattr(out, name) < 0:
            fix[name] = 0
    with rd.using(out):
        for name, maximum in CEILING:
            value = fix.get(name, getattr(out, name))
            if merged(name) and value > getattr(now, name):
                fix[name] = min(value, max(getattr(now, name), maximum(out)))
        old = {p.pid: p for p in now.pools}
        pools = []
        for p in out.pools:
            have = old.get(p.pid)
            if have is not None and p.current != have.current:
                top = max(have.current, pool_view.max_of(out, p))
                p = replace(p, current=max(0, min(p.current, top)))
            pools.append(p)
        if tuple(pools) != out.pools:
            fix["pools"] = tuple(pools)

    def clip(new, have):
        if new == have:
            return new
        return dm.Pool(max(0, min(new.current, max(new.max, have.current))), new.max)
    if out.mana != now.mana:
        fix["mana"] = clip(out.mana, now.mana)
    for name in ("slots", "resources"):
        rows = dict(getattr(out, name))
        new = {k: clip(v, getattr(now, name)[k]) if k in getattr(now, name) else v for k, v in rows.items()}
        if new != rows:
            fix[name] = new
    return replace(out, **fix) if fix else out


def turn(now, back, done, same_round=True):
    changes = {}
    for f in dataclasses.fields(now):
        name = f.name
        if name in KEEP or name in ("actions_current", "reactions_current"):
            continue
        if name in ROUND_BOUND and not same_round:
            continue
        old = getattr(now, name)
        if name == PEAK:
            new = getattr(back, name) if old == getattr(done, name) else old
        else:
            new = merge(old, getattr(back, name), getattr(done, name))
        if new is not old:
            changes[name] = new
    out = replace(now, **changes) if changes else now
    if same_round:
        for name in ("actions_current", "reactions_current"):
            out = _spent(out, now, back, done, name)
    out = _creatures(out, now, same_round) if out.creatures else out
    return _bounds(out, now, done)


def round_kept(back, done):
    """What the line did that a cancel cannot give back once its round is over: the names of the fields."""
    return tuple(n for n in ROUND_BOUND if getattr(back, n) != getattr(done, n))

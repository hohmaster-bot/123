"""A resource that rises and falls by itself in a combat (package 88; RULES/classes.md "A gauge"; data of the pool: ResourcePool.auto, the
causes that act; auto_off = the ones the player switched off). The causes:
  moved        +1 a movement of the round, up to the maximum
  hit          -1 for a received damage, whatever takes it: HP, temporary HP, the balance
  vulnerable   -1 for a Vulnerability received
  flanked      -1 when a round begins and the character is marked as flanked
  empty        all of it when the balance falls to 0 and the damage goes on into the trauma
  still        all of it when a round ends without one movement
  zero         all of it at every zero initiative
Several causes of one hit count once each. A thing with Feat.on_still gives its status when a round ends without a movement; its
number is counted BEFORE anything is lost.

steps(before, after, cmd, info) -> ((cause, pool id, the change, the character after it), ...), in the order they happen. The command
is over by then: every step is a line of the combat log of its own, all of them are one undo with the command (app/steps.py)."""
from dataclasses import replace

from wp.core import effects as ef
from wp.model import derived_view as dv
from wp.model import formula_vars as fv
from wp.model import formulas as fx
from wp.model import pool_view as pv
from wp.model import stance_view as stv

MOVED, HIT, VULNERABLE, FLANKED, EMPTY, STILL, ZERO = CAUSES = ("moved", "hit", "vulnerable", "flanked", "empty", "still", "zero")
GIVES = "gives"
STATUS = {VULNERABLE: "vulnerability", FLANKED: "flanked"}
HITS = ("take_hit", "take_damage", "damage_to_balance")
TICK = "tick"


def acts(p, cause):
    return cause in p.auto and cause not in p.auto_off


def _marks(ch, cause):
    """How many of the marks of this cause hang on the character (its stacks)."""
    sid = STATUS[cause]
    return sum(max(1, s.stacks) for s in ch.statuses if ef.is_effective(s) and (s.sid == sid or s.sid.rpartition("_")[0] == sid))


def _received(before, after, cmd, info):
    if cmd == TICK:
        return getattr(info.get("report"), "dot_damage", 0) > 0
    return cmd in HITS and (after.hp_current < before.hp_current or after.balance_current < before.balance_current
                            or dv.temp_hp_total(after) < dv.temp_hp_total(before))


def causes(before, after, cmd, info):
    """((cause, change), ...); None = everything that is there."""
    out, over = [], cmd == TICK
    if not over and after.moves_round > before.moves_round:
        out.append((MOVED, after.moves_round - before.moves_round))
    if _received(before, after, cmd, info):
        out.append((HIT, -1))
    if _marks(after, VULNERABLE) > _marks(before, VULNERABLE):
        out.append((VULNERABLE, -1))
    if before.balance_current > 0 >= after.balance_current and after.trauma > before.trauma:
        out.append((EMPTY, None))
    if over and not before.moves_round:
        out.append((STILL, None))
    if over and _marks(after, FLANKED):
        out.append((FLANKED, -1))
    return tuple(out) + (((ZERO, None),) if over else ())


def _changed(ch, p, change):
    have = pv.current(ch, p)
    if change is None:
        return 0
    if change > 0:
        return max(have, min(pv.max_of(ch, p), have + change))
    return max(0, have + change)


def _given(before, ch):
    """The statuses for a round without a movement."""
    for f in before.feats:
        row = dict(f.on_still)
        if not row or not stv.reached(before, f) or row.get("condition") and not fv.condition(before, row["condition"]):
            continue
        n = fx.safe_value(row.get("amount", "0"), before)
        st = next((s for s in ch.statuses if s.sid == row.get("status")), None)
        if st is not None and n > 0:
            shots = tuple(replace(o, amount=n) for o in st.one_shot)
            yield f, n, replace(st, active=False, stacks=0, one_shot=shots)


def steps(before, after, cmd, info):
    if not (before.in_combat and after.in_combat):
        return ()
    watched = [p.pid for p in after.pools if p.auto]
    still = cmd == TICK and not before.moves_round and any(f.on_still for f in before.feats)
    if not watched and not still:
        return ()
    out, ch = [], after
    if still:
        from wp.commands.base import REGISTRY
        for _f, n, st in _given(before, ch):
            ch = replace(ch, statuses=tuple(st if s.sid == st.sid else s for s in ch.statuses))
            ch = REGISTRY["activate_status"](ch, sid=st.sid).state
            ch = replace(ch, statuses=tuple(replace(s, stacks=n) if s.sid == st.sid else s for s in ch.statuses))
            out.append((GIVES, st.sid, n, ch))
    for cause, change in causes(before, after, cmd, info):
        for pid in watched:
            p = next(x for x in ch.pools if x.pid == pid)
            if not acts(p, cause):
                continue
            have, now = pv.current(ch, p), _changed(ch, p, change)
            if now != have:
                ch = replace(ch, pools=tuple(replace(x, current=now) if x.pid == pid else x for x in ch.pools))
                out.append((cause, pid, now - have, ch))
    return tuple(out)

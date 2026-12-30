"""Command plumbing (D5): validate -> new state -> action log -> 'changed' event.

A command is a plain function `cmd(ch, **params) -> Result`. It never mutates
the character: it returns a new one. `dispatch` looks a command up by name,
runs it and calls listeners (the future UI) with the result.
"""
import contextlib
import contextvars
from dataclasses import dataclass, field, replace
from typing import Any, Dict, Tuple

from wp.model.character import LogEntry

CHANGED = "changed"
INVALID = "invalid_value"          # reason of a plain ValueError from the core
NOT_FOUND = "not_found"            # reason of a KeyError (unknown id)
UNKNOWN_COMMAND = "unknown_command"
WRONG_TYPE = "wrong_type"


class CommandError(ValueError):
    """Validation failed: the state is unchanged (package 16 A4).

    reason: a stable id of the refusal kind (the UI picks its text by it later; the English text stays for now).
    params: numbers / ids for that text; "values" = the arguments of the English message, in order."""

    def __init__(self, text="", reason=INVALID, **params):
        super().__init__(text)
        self.text = text
        self.reason = reason or INVALID
        self.params = dict(params)


@dataclass(frozen=True)
class Result:
    state: Any                         # the new Character
    entry: LogEntry
    events: Tuple[str, ...] = (CHANGED,)
    info: Dict[str, Any] = field(default_factory=dict)


def normalize(ch):
    """States at HP < 0 exist only while HP < 0 (resources.md): at HP >= 0 the state is cleared. In combat the
    balance never stays above the current balance cap (package 22 A3: restores are clamped, not refused)."""
    if ch.negative_state is not None and ch.hp_current >= 0:
        ch = replace(ch, negative_state=None)
    if ch.in_combat:
        from wp.model import derived_view as dv
        cap = dv.balance_max(ch)
        if ch.balance_current > cap:
            ch = replace(ch, balance_current=cap)
    return ch


def commit(ch, command, summary, info=None):
    """Wrap the new (normalized) state in a Result. The journal entry is written by dispatch (package 14 H:
    ids and numbers only); `summary` is a developer note and is NOT stored."""
    return Result(state=normalize(ch), entry=LogEntry(command=command), info=dict(info or {}))


REGISTRY = {}
_GIVING = contextvars.ContextVar("wp_giving", default=None)     # package 87B: the unmet conditions of a gift


@contextlib.contextmanager
def giving():
    """Package 87B (B-1.14): purchases inside are a gift of the GM: the SAME command, only the payment is left out
    (pay_training, money_left) and an unmet condition is noted in the list this gives instead of refusing."""
    unmet = []
    token = _GIVING.set(unmet)
    try:
        yield unmet
    finally:
        _GIVING.reset(token)


def is_gift():
    return _GIVING.get() is not None


def condition(text, reason, **params):
    """A condition of a purchase is not met: a refusal; for a gift only a line of the answer (warn, never block)."""
    err = CommandError(text, reason, **params)
    if not is_gift():
        raise err
    _GIVING.get().append(err)


def pay_money(available, cost):
    """The money after a payment (it may go below 0: package 69); a gift takes nothing."""
    from wp.core import decimals as dc
    return available if is_gift() else dc.price(available - cost)


def pay_training(available, cost, source):
    """Package 58 (GP60): the training balance after a payment (wp/core/training.pay); too little training is the
    refusal not_enough_training with (cost, available) for the window text, not the general rule_refused."""
    from wp.core import training as tr
    if is_gift():
        return available
    try:
        return tr.pay(available, cost, source)
    except ValueError as err:
        raise CommandError(str(err), "not_enough_training", values=(int(cost), int(available)))


def command(fn):
    """Register a command under its function name."""
    REGISTRY[fn.__name__] = fn
    return fn


def _fire_events(before, result, cmd):
    """The events of the command (end_cycle -> cycle_end ...) and "HP fell below 1" fire their triggers."""
    from wp.model import trigger_view as tv
    state = result.state
    if not hasattr(state, "trigger_notes"):
        return result
    event = tv.EVENT_OF.get(cmd)
    if event:
        state = tv.fire(state, event)
    if before.hp_current >= 1 > state.hp_current:
        state = tv.fire(state, tv.HP_BELOW_ONE)
    return result if state is result.state else replace(result, state=state)


def _marks(before, result):
    """Package 90: the mark of the magic field goes when the overload comes to 0, whatever brought it there: the end of
    a combat, a rest, the button in Resources, not only the tick (the school text; model/actives.py)."""
    if getattr(before, "overload", 0) <= 0 or getattr(result.state, "overload", 1) > 0:
        return result
    from wp.model import actives
    state = actives.drop_marks(result.state)
    return result if state is result.state else replace(result, state=state)


def _aftermath(before, result):
    """Package 56 (owner 2026-12-08): a status that ended in this command applies or asks its aftermath."""
    from wp.model import aftermath
    skip = set((result.info or {}).get("aftermath_done", ()))   # package 63: the long rest applied them itself
    state, done = aftermath.after_end(before, result.state, skip)
    if not done:
        return result
    return replace(result, state=state, info=dict(result.info, aftermath=done))


def _start_strip(result, cmd):
    """Package 83 D3: opened by the start of a combat, closed by the first attack / maneuver / spell, zero initiative,
    the end of combat; the same undo step."""
    from wp.model import start_strip
    state = start_strip.after(cmd, result.state)
    return result if state is result.state else replace(result, state=state)


NEGATIVE_DEFAULT = "negative_state_default"   # package 64: the warning when the question was not shown
SWITCH_DYING = "dying"                         # the default of the switch at_negative_hp (rules_data/switches.json)


def negative_default_on(ch):
    """Package 64 (Q453): HP below 0 default to dying unless a switch at_negative_hp says otherwise (package 36)."""
    from wp.model import switches as sw
    from wp.rules_data import rules as rd
    with rd.using(ch):
        return str(sw.value(ch, "at_negative_hp") or SWITCH_DYING) == SWITCH_DYING
NEGATIVE_ASK = "negative_state_ask"            # package 64: the info flag "ask the player now" (Session / window)


def _negative_default(result):
    """Package 64 (owner 2026-12-15, Q453): HP below 0 never stay without a state. When a command leaves HP below 0
    with no state (the moment of the drop: damage, a balance overflow, ability damage, a tick, a set value), the state
    becomes dying and the info asks the player (Session.ask_negative_state: "pri smerti" / "bez soznaniya"); when the
    question cannot be shown the state stays dying with the warning negative_state_default (the HP per tick).
    A race / ability switch at_negative_hp other than dying (package 36: "status:<id>" INSTEAD of dying, "nothing")
    keeps its own rule: no state, no question (Q456)."""
    state = result.state
    if getattr(state, "negative_state", "") is not None or int(getattr(state, "hp_current", 0)) >= 0:
        return result
    from wp.core import statuses as nst
    if not negative_default_on(state):
        return result
    from wp.model import derived_view as dv
    from wp.model import feat_marks as fm
    from wp.rules_data import rules as rd
    state = replace(state, negative_state=nst.DYING)
    info = dict(result.info, negative_state=nst.DYING)
    with rd.using(state):
        dead = dv.is_dead(state)
        loss = int(nst.hp_loss_per_tick(nst.DYING, fm.traits(state)))
    if not dead:                       # a dead character is not asked (the combat tab shows death)
        info["warnings"] = tuple(info.get("warnings", ())) + ((NEGATIVE_DEFAULT, loss),)
        info[NEGATIVE_ASK] = True
    return replace(result, state=state, info=info)


def _sync_pools(before, result):
    """Package 68: the resources items, feats and statuses bring come and go with them (model/pool_sources.py)."""
    if not hasattr(result.state, "pools"):
        return result
    from wp.model import asleep
    from wp.model import group_sources as gs
    from wp.model import links
    from wp.model import pool_sources as ps
    from wp.model import thing_sources as ts
    from wp.rules_data import rules as rd
    with rd.using(result.state):
        state = result.state
        if hasattr(state, "weapons"):
            state = gs.sync(before, state)               # package 79b: what a weapon group / style brings
            state = ts.sync(state)                       # package 99: the special attacks a thing brings
        if hasattr(state, "injuries") and hasattr(state, "statuses"):
            state = links.sync(state)                    # package 101: the statuses of an injury go with it
        state = ps.sync(before, state)
        if hasattr(state, "weapons"):
            state = asleep.follow(before, state)         # package 87C: what a style of another rule set keeps
    return result if state is result.state else replace(result, state=state)


def _track_fight(before, result):
    """Package 38 (owner decision 5): after a changing command in combat the stored peak follows |morale|; package 94: the OT that came."""
    if CHANGED not in result.events or not hasattr(result.state, "combat_morale_peak"):
        return result
    from wp.model import fight_comfort as fc
    state = fc.ot_track(before, fc.track(result.state))
    return result if state is result.state else replace(result, state=state)


def dispatch(ch, cmd, listeners=(), /, **params):
    """Run a command by name; on success notify listeners(result)."""
    if cmd not in REGISTRY:
        raise CommandError("unknown command: %r" % (cmd,), UNKNOWN_COMMAND, command=cmd)
    from wp.commands import params as cp
    from wp.model import cache
    from wp.rules_data import rules as rd
    from wp.storage import typecheck
    cache.clear()                      # a read cache never survives a command (package 23 B)
    try:
        with rd.using(ch):             # rule constants of this character (package 20, D23)
            cp.check(cmd, REGISTRY[cmd], params, ch)     # declared parameter types first (package 27 B, D29)
            result = REGISTRY[cmd](ch, **params)
    except CommandError:
        raise
    except KeyError as e:
        raise CommandError(str(e), NOT_FOUND)
    except ValueError as e:
        raise CommandError(str(e), INVALID)
    except (TypeError, AttributeError, OverflowError, RecursionError, ZeroDivisionError) as e:
        # a safety net, not the main check (package 27 B): a wrong value never crashes the UI
        raise CommandError("invalid value for %s: %s" % (cmd, e), INVALID, command=cmd)
    bad = typecheck.character_problem(result.state, ch)
    if bad:                            # the result must still fit the stored types (review 5 F5)
        raise CommandError("the result of %s does not fit the character: %s" % (cmd, bad), WRONG_TYPE, command=cmd,
                           values=(bad,))
    result = _fire_events(ch, result, cmd)   # package 36 (decision 6): event triggers become reminder notes
    result = _marks(ch, result)              # package 90: overload 0 = no mark of the magic field
    result = _start_strip(result, cmd)       # package 83 D3: the strip of the start of a combat
    result = _aftermath(ch, result)          # package 56: the aftermath of every status this command ended
    result = _negative_default(result)       # package 64 (Q453): HP below 0 -> dying, the player is asked
    from wp.commands import item_tab_cmds
    result = item_tab_cmds.delete_empty(result)      # package 69: "delete when it runs out", the same undo step
    result = _sync_pools(ch, result)         # package 68: the pools of items, feats and statuses follow their carrier
    result = _track_fight(ch, result)        # package 38: the largest |morale| of the combat (comfort per fight)
    if CHANGED in result.events and result.state == ch:
        result = replace(result, events=tuple(e for e in result.events if e != CHANGED))   # no-op: not logged (F7)
    if CHANGED in result.events:       # read-only / refused-softly / no-op commands are not logged
        from wp.commands import journal
        result = journal.record(ch, result, cmd, params)
        from wp.commands import gauge_cmds
        with rd.using(result.state):
            result = gauge_cmds.follow(ch, result, cmd)      # package 88: a resource that moves by itself in a combat
    for listener in listeners:
        listener(result)
    return result

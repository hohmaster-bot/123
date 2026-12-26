"""The gauge (package 88; model/gauge.py): what changes a resource by itself, switched off and on by the player, and the hook of every
command that makes those changes: each is a line of the journal and of the combat log of its own (command id "gauge")."""
from dataclasses import replace

from wp.commands.base import CommandError, command, commit
from wp.model import gauge

LINE = "gauge"
STATES = "gauge_states"


def follow(before, result, cmd):
    """The result with what followed by itself; info[STATES] = ((name of the line, its params, before, after), ...) for the combat log."""
    from wp.commands import journal
    from wp.commands.base import Result
    from wp.model.character import LogEntry
    if not hasattr(result.state, "pools") or cmd == LINE:
        return result
    rows, state = gauge.steps(before, result.state, cmd, dict(result.info or {})), result.state
    if not rows:
        return result
    lines = []
    for cause, oid, change, ch in rows:
        kept = replace(ch, log=state.log, log_seq=state.log_seq)
        params = {"cause": cause, "sid" if cause == gauge.GIVES else "pid": oid, "n": change}
        made = journal.record(state, Result(state=kept, entry=LogEntry(command=LINE)), LINE, params).state
        lines.append((params, state, made))
        state = made
    return replace(result, state=state, info=dict(result.info, **{STATES: tuple(lines)}))


@command
def set_addon_free(ch, sid="", on=True):
    """Extra damage of an attack (package 88 A3): does it work with free attacks (a tick of the player, yes by default)."""
    st = next((s for s in ch.statuses if s.sid == sid and s.strike.get("addon")), None)
    if st is None:
        raise CommandError("no extra damage %r" % (sid,), "not_found", values=("statuses", sid))
    new = replace(st, strike=dict(st.strike, not_free=not on))
    return commit(replace(ch, statuses=tuple(new if s.sid == sid else s for s in ch.statuses)), "set_addon_free",
                  "%s: free attacks %s" % (st.name, "on" if on else "off"))


@command
def set_pool_rule(ch, pid="", rule="", on=True):
    """One cause of a gauge on or off."""
    p = next((x for x in ch.pools if x.pid == pid), None)
    if p is None or rule not in p.auto:
        raise CommandError("no rule %r of %r" % (rule, pid), "not_found", values=("pools", pid))
    off = tuple(x for x in p.auto_off if x != rule) + (() if on else (rule,))
    return commit(replace(ch, pools=tuple(replace(x, auto_off=off) if x.pid == pid else x for x in ch.pools)), "set_pool_rule",
                  "%s: %s %s" % (p.name, rule, "on" if on else "off"))

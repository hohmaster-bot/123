"""The aftermath of a status (package 56, owner 2026-12-08: "On end (manual or automatic) an AFTERMATH debuff can be
applied (rage fatigue) ... an optional field of the status / consumable ("posle okonchaniya: status X"), with a switch
whether it is applied automatically or asked"). RULES/buffs.md "Aftermath".

A status (or a consumable) names its aftermath by a status id: a status on the sheet, or an entry of the status catalog
(added to the sheet, inactive, when it is needed). When a status ENDS - the tick ran its time out, the player ended it,
its duration was set to 0, the end of combat, a per-round payment failed, an active switched it off - its aftermath:
  - automatic (aftermath_ask False): is switched on for its own duration (combat_cmds._start: charges, one-time part);
    when it cannot start by itself (an N-ticks status without its number of ticks, no charges) it is asked instead;
  - asked (aftermath_ask True): becomes a reminder note with the button "apply" (trigger action add_status, the
    reminders panel; nothing changes until the player presses it).
Package 57 (owner Q404: "the AFTERMATH duration = TWICE the number of rounds the source status ACTUALLY lasted"): the
ended status names the duration rule of its aftermath (aftermath_rule / aftermath_n): its own duration (""), N rounds,
until ended, or "x lasted" = the factor (aftermath_n; 0 = the constant tick.aftermath_lasted_factor, 2) x the rounds the
status ran (rounds_lasted, counted by the tick; a status ended by hand counts the rounds it did run). 0 rounds lasted
x a factor = 0 rounds: no aftermath (Q412).
One place does it for every command: commands/base.dispatch compares the statuses before and after the command
(after_end). A deleted entry (delete_status) has no aftermath. The status window and the hovers show the field.
"""
from dataclasses import replace

from wp.core import effects as ef
from wp.core import triggers as tg

NOTE_TEXT = "status.aftermath_note"    # the i18n key of the reminder ("after X: apply Y?")
TID = "aftermath"
AUTO, ASK, MISSING, ALREADY = "auto", "ask", "missing", "already"
CATALOG = "catalog:"


def ended(before, after):
    """The statuses that were active before the command and are inactive after it (the entry stays)."""
    was = {s.sid for s in getattr(before, "statuses", ()) if s.active}
    return tuple(s for s in after.statuses if s.sid in was and not s.active)


def catalog_entry(aid):
    """A shipped status catalog entry by id (the character file has no user catalog: the window applies those)."""
    from wp.catalog import store as cs
    return next((e for e in cs.load_shipped("statuses").entries if e.get("id") == aid), None)


def find(ch, aid):
    """The aftermath status already on the sheet: its id, or the entry taken from the catalog entry aid."""
    return next((s for s in ch.statuses if s.sid == aid), None) or next(
        (s for s in ch.statuses if s.source == CATALOG + aid), None)


def on_sheet(ch, aid):
    """(character, status or None): the aftermath status on the sheet; a catalog one is added (inactive) first."""
    st = find(ch, aid)
    if st is not None:
        return ch, st
    e = catalog_entry(aid)
    if e is None:
        return ch, None
    from wp.catalog import convert
    from wp.model import ids
    st = ef.deactivate(convert.status_from_entry(e, ids.make_id(e["name"], (s.sid for s in ch.statuses))))
    return replace(ch, statuses=ch.statuses + (st,)), st


def _ask(ch, source, st):
    from wp.model import trigger_view as tv
    return tv._add(ch, [(source, tg.Trigger(TID, tg.MANUAL, NOTE_TEXT, "add_status", st.sid))])


ZERO = "zero"


def rounds_of(rule, n, lasted):
    """The rounds of an aftermath by its rule: None = its own duration / until ended, else a number of rounds."""
    if rule == ef.AFTER_ROUNDS:
        return max(0, int(n))
    if rule == ef.AFTER_LASTED:
        from wp.rules_data import rules as rd
        factor = int(n) if int(n) > 0 else int(rd.const("tick.aftermath_lasted_factor"))
        return factor * max(0, int(lasted))
    return None


def _timed(ch, st, rule, n, lasted):
    """The sheet aftermath entry with the duration of the rule (a status already running is left as it is)."""
    if not rule or st.active:
        return ch, st
    ticks = rounds_of(rule, n, lasted)
    if rule == ef.AFTER_UNTIL_ENDED:
        st2 = replace(st, duration=ef.INFINITE, full_ticks=0, remaining=0)
    else:
        st2 = replace(st, duration=ef.TICKS, full_ticks=ticks, remaining=0)
    return replace(ch, statuses=tuple(st2 if s.sid == st.sid else s for s in ch.statuses)), st2


def apply(ch, source, aid, ask=False, rule="", n=0, lasted=0):
    """(character, (mode, aftermath name)) with the aftermath aid of `source` applied or asked; rule / n / lasted:
    the duration rule of package 57 (default: the aftermath's own duration)."""
    if rule in (ef.AFTER_ROUNDS, ef.AFTER_LASTED) and not rounds_of(rule, n, lasted):
        return ch, (ZERO, aid)
    ch, st = on_sheet(ch, aid)
    if st is None:
        return ch, (MISSING, aid)
    ch, st = _timed(ch, st, rule, n, lasted)
    if not ask:
        if st.active and not st.refresh_on_reuse:
            return ch, (ALREADY, st.name)
        from wp.commands.base import CommandError
        from wp.commands import combat_cmds as cc
        try:
            ch2, started = cc._start(ch, st)
            return cc._put_status(ch2, started), (AUTO, st.name)
        except CommandError:
            pass                       # cannot start by itself (no ticks, no charges): the player is asked
    return _ask(ch, source, st), (ASK, st.name)


def after_end(before, after, skip=()):
    """(character, ((ended name, mode, aftermath name), ...)): the aftermath of every status this command ended;
    skip: status ids whose end the command handled itself (package 63: the long rest)."""
    if not hasattr(after, "statuses") or not hasattr(after, "trigger_notes"):
        return after, ()
    out = []
    for st in ended(before, after):
        if st.sid in skip:
            continue
        if st.aftermath and st.aftermath != st.sid:
            after, (mode, name) = apply(after, "status:" + st.sid, st.aftermath, st.aftermath_ask, st.aftermath_rule,
                                        st.aftermath_n, st.rounds_lasted)
            out.append((st.name, mode, name))
    return after, tuple(out)


def text_of(ch, st):
    """(aftermath name, asked) of a status for the hovers, or None."""
    if not st.aftermath:
        return None
    have = find(ch, st.aftermath)
    if have is not None:
        return have.name, st.aftermath_ask
    e = catalog_entry(st.aftermath)
    return (e["name"] if e else st.aftermath), st.aftermath_ask

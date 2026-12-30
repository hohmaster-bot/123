"""Status window commands (package 56, owner 2026-12-08; RULES/buffs.md "Status window").

apply_status(entry, ticks, timer, source, end): a status catalog entry (or the status of a spell an ally cast) put on the
    character with the duration ENTERED BY HAND (ticks; none = the entry's own duration). timer=True: "prosto tajmer"
    (no effects, no one-time part: the rounds and the text only). The same entry already on the sheet (same source
    and name) is switched on again (inactive) or gets the new number of rounds (active): no second copy.
spell_status(spid, index, timer, ticks, end): the status block row `index` of a known spell: a BUFF on oneself for the
    rounds its duration formula gives on the current sheet (e.g. "level"); timer=True (a DEBUFF on enemies, or any
    row) adds it as a timer only. The status gets the effects and the one-time part of its catalog status.
    Package 58 (owner 2026-12-09): a spell status of MORE than tick.spell_until_ended_over (20) rounds is put on
    until ended (no countdown); its hover says the original duration text "(uslovno beskonechno)". The same rule for
    apply_status of a spell catalog status (source spell:...).
set_status_group(sid, group, entry): "sokhranit' kak istochnik...": the status goes to the player's own source of the
    window ("Soyuzniki"); with an entry (a catalog row not on the sheet) an inactive copy is saved there.
set_negative_state(state): package 63 (Q426): the state below 0 HP chosen by the player (dying / resting / stabilized).
Everything else (on / off, end, change the rounds, delete) is the status container commands (combat_cmds).
"""
import re
from dataclasses import replace

from wp.commands import changes, status_temp
from wp.commands.base import REGISTRY, CommandError, command, commit
from wp.core import effects as ef
from wp.core import temp_hp as thp
from wp.model import spell_blocks

CATALOG = "catalog:"
LEVEL_WORD = re.compile(r"\blevel\b|\blvl\b")
SPELL = "spell:"


def _shipped(aid):
    from wp.model import aftermath
    return aftermath.catalog_entry(aid) if aid else None


def _ticks(ticks):
    if ticks is None or ticks == "":
        return None
    n = int(ticks)
    if n <= 0:
        raise CommandError("rounds must be above 0", "status_rounds_positive", values=(n,))
    return n


def _built(entry, ticks, timer, source, end=""):
    """The Status of an entry: its own duration, N ticks typed by the player, or the picked end (package 72: by hand,
    end of combat, short rest, long rest); a timer has no effects."""
    from wp.catalog import convert
    if not entry or not str(entry.get("name", "")).strip():
        raise CommandError("no status given", "no_status_given")
    st = convert.status_from_entry(dict(entry, id=str(entry.get("id") or entry["name"])))
    st = replace(st, source=source or st.source)
    if ticks is not None:
        st = replace(st, duration=ef.TICKS, full_ticks=ticks, remaining=0)
    elif end:
        if end not in ef.PICKED_ENDS:
            raise CommandError("unknown end of a status %r" % (end,), "status_end_unknown", values=(end,))
        st = replace(st, duration=end, full_ticks=0, remaining=0)
    if timer:
        st = replace(st, kind=ef.TIMER, effects=(), one_shot=(), per_tick_hp=0, per_tick_dice="", per_tick_restore={},
                     triggers=(), rerolls=(), pools=(), charges=None, charge_per_round=0, aftermath="")
    return st


def _same(ch, st):
    return next((s for s in ch.statuses if s.source == st.source and s.name == st.name and s.kind == st.kind), None)


DURATION_FIELDS = ("duration", "full_ticks", "nominal_rounds", "duration_text")


def until_ended_over():
    """Package 58 (owner 2026-12-09): a spell status of MORE rounds than this is applied until ended."""
    from wp.rules_data import rules as rd
    return int(rd.const("tick.spell_until_ended_over"))


def long_rule(st, n):
    """(status, ticks) after the owner rule of long spell statuses: more than until_ended_over() rounds = until ended
    (no countdown, no timer), the rounds it would have had kept in nominal_rounds for the hover; else unchanged."""
    if n is None or n <= until_ended_over():
        return st, n
    return replace(st, duration=ef.INFINITE, full_ticks=0, remaining=0, nominal_rounds=int(n)), None


def _synced(ch, have, st):
    """The sheet entry `have` with the duration fields of the new status st (a spell status long or short now)."""
    if all(getattr(have, k) == getattr(st, k) for k in DURATION_FIELDS):
        return ch, have
    was_ticks = have.duration == ef.TICKS
    have = replace(have, **{k: getattr(st, k) for k in DURATION_FIELDS})
    if have.duration != ef.TICKS:
        have = replace(have, remaining=0)
    elif not was_ticks and have.active:
        have = replace(have, remaining=have.full_ticks)
    return replace(ch, statuses=tuple(have if s.sid == have.sid else s for s in ch.statuses)), have


def _put_on(ch, st, ticks, chosen=False):
    """The character with st active: a new entry (add_status), or the same entry on again / with the new rounds;
    chosen: the player picked the end now (package 72), the entry gets it whatever it had."""
    have = _same(ch, st)
    if have is None:
        r = REGISTRY["add_status"](ch, status=st, ticks=ticks, active=True)
        return r.state, r.state.statuses[-1].sid
    if have.active and thp.by_dice(have):      # cast again while it lasts: thrown again, the larger number stays (RULES/resources.md)
        ch, have = status_temp.start(ch, have)
        if have.duration != ef.TICKS and have.duration == st.duration:
            return ch, have.sid
    if st.nominal_rounds or have.nominal_rounds or chosen:
        was = have
        ch, have = _synced(ch, have, st)
        if have.active and was.duration != have.duration:
            return ch, have.sid
    if not have.active:
        if ticks is not None and have.duration != ef.TICKS:
            have = replace(have, duration=ef.TICKS, full_ticks=ticks)
            ch = replace(ch, statuses=tuple(have if s.sid == have.sid else s for s in ch.statuses))
        return REGISTRY["activate_status"](ch, sid=have.sid, ticks=ticks).state, have.sid
    if have.duration == ef.TICKS:
        return REGISTRY["set_status_duration"](ch, sid=have.sid, remaining=ticks or have.full_ticks or 1).state, have.sid
    raise CommandError("status %s is already active" % have.name, "status_already_active", values=(have.name,))


@command
def apply_status(ch, entry=None, ticks=None, timer=False, source="", end="", held_by=""):
    """Put a catalog status on the character for ticks rounds typed by hand (owner: "an ally cast something on me") or
    until the picked end (package 72 D). held_by (package 101, B9) = the carrier it hangs on: "injury:<id>"."""
    from wp.model import links
    if held_by and not links.holder_present(ch, str(held_by)):
        raise CommandError("no holder %s" % held_by, "not_found", values=("holders", held_by))
    entry = dict(entry or {})
    if not source and entry.get("id"):
        source = CATALOG + str(entry["id"])
    n = _ticks(ticks)
    st = _built(entry, n, bool(timer), source, str(end or ""))
    if st.duration == ef.TICKS and not (n or st.full_ticks):
        raise CommandError("status %s lasts N ticks: give the number of ticks (> 0)" % st.name, "status_lasts_n_ticks",
                           values=(st.name,))
    if source.startswith(SPELL):           # package 58: the status of a spell (an ally's spell of the catalog)
        st, n = long_rule(st, n if n is not None else (st.full_ticks if st.duration == ef.TICKS else None))
    new, sid = _put_on(ch, st, n, bool(end) or n is not None)
    if held_by:
        new = replace(new, statuses=tuple(replace(s, held_by=str(held_by), held_kept=True) if s.sid == sid else s for s in new.statuses))
    return commit(new, "apply_status", "%s on (%s)" % (st.name, "timer" if timer else "status"),
                  dict(changes.info(ch, new, st.one_shot), sid=sid))


def block_row(ch, spid, index):
    sp = next((s for s in ch.spells if s.spid == spid), None)
    if sp is None:
        raise CommandError("no spell %r" % (spid,), "no_spell", values=(spid,))
    index, block = int(index), spell_blocks.of(sp)
    if not 0 <= index < len(block):
        raise CommandError("spell %s has no status %d" % (sp.name, index), "spell_status_missing",
                           values=(sp.name, index + 1))
    return sp, block[index]


def rounds(ch, row):
    """The rounds of a spell status on the current sheet (its duration formula; "" = until ended: None)."""
    if not str(row.rounds).strip():
        return None
    from wp.core import formula as fm
    from wp.model import class_view, classes
    from wp.model import formulas as fx
    try:
        fx.validate(str(row.rounds))
    except fm.FormulaError as e:
        raise CommandError("bad formula %r: %s" % (row.rounds, e), "bad_effect_formula", values=(str(e),))
    return int(class_view.formula_value(ch, _by_caster(str(row.rounds), classes.caster_level(ch))))       # queue task 40: Ranger


def row_entry(sp, row, index):
    """A catalog-like entry of a spell status row: the catalog status it names (effects, one-time part) + its text."""
    base = dict(_shipped(row.status) or {})
    return dict(base, id="%s_%d" % (sp.spid, index), name=row.name or base.get("name") or sp.name,
                text=row.text or base.get("text") or base.get("description", ""),
                kind=row.kind if row.kind in (ef.BUFF, ef.DEBUFF) else ef.BUFF, escape_dc=row.escape_dc,
                keep_on_long_rest=bool(row.keep_on_long_rest or base.get("keep_on_long_rest", False)),
                duration=ef.INFINITE, duration_text=str(getattr(sp, "duration", "") or ""), nominal_rounds=0)


def _by_caster(value, level):
    """A formula of a spell with the level of the caster in it (a Ranger casts at his level - 3); {"dice", "plus"} too."""
    if isinstance(value, dict):
        return {k: _by_caster(v, level) for k, v in value.items()}
    return LEVEL_WORD.sub(str(level), value) if isinstance(value, str) else value


def _at_cast(ch, entry):
    """What lasts for one roll has the number of its cast: the formulas are read at the caster level now (package 95R, True Strike)."""
    from wp.model import classes, formulas
    level = classes.caster_level(ch)
    if not entry.get("one_roll"):
        if level == ch.level or not entry.get("effects"):
            return entry
        return dict(entry, effects=[dict(e, value=_by_caster(e.get("value", 0), level)) for e in entry["effects"]])       # queue task 40: Ranger
    then = replace(ch, level=level)
    return dict(entry, effects=[dict(e, value=formulas.safe_value(e.get("value", 0), then)) for e in entry["effects"]])


@command
def spell_status(ch, spid="", index=0, timer=False, ticks=None, end=""):
    """A spell's own status: a buff on oneself for the rounds of its formula (or until the picked end, package 72), or
    a timer only (a debuff)."""
    sp, row, st, n, ticks = spell_status_made(ch, spid, index, timer, ticks, end)
    new, sid = _put_on(ch, st, ticks, bool(end) or ticks is not None)
    return commit(new, "spell_status", "%s %s %s%s" % (sp.spid, row.name, "timer" if timer else "self",
                                                       " until ended" if st.nominal_rounds else ""),
                  {"sid": sid, "rounds": n, "until_ended": bool(st.nominal_rounds)})


def spell_status_made(ch, spid, index, timer=False, ticks=None, end=""):
    """(the spell, the row, the status with the numbers of its caster, its rounds, the ticks it is put on for)."""
    sp, row = block_row(ch, spid, index)
    n = _ticks(ticks) if ticks not in (None, "") else None if end else rounds(ch, row)
    if n is not None and n <= 0:
        raise CommandError("status %s: the formula gives %d rounds" % (row.name, n), "status_rounds_positive",
                           values=(n,))
    return (sp, row) + _with_rounds(ch, sp, row, index, n, timer, end)


def _with_rounds(ch, sp, row, index, n, timer, end):
    st, ticks = long_rule(_built(_at_cast(ch, row_entry(sp, row, int(index))), n, bool(timer), SPELL + sp.spid, str(end or "")), n)
    return st, n, ticks


@command
def set_status_group(ch, sid="", group="", entry=None):
    """Save a status in the player's own source of the window (group "" = out of it again)."""
    group = str(group or "").strip()
    if entry:
        if not group:
            raise CommandError("a source needs a name", "name_required")
        st = ef.deactivate(replace(_built(dict(entry), None, False, ""), own_source=group))
        r = REGISTRY["add_status"](ch, status=st)
        return commit(r.state, "set_status_group", "%s -> %s" % (st.name, group), {"sid": r.state.statuses[-1].sid})
    st = next((s for s in ch.statuses if s.sid == sid), None)
    if st is None:
        raise CommandError("no status with id %r" % (sid,), "no_status_id", values=(sid,))
    new = replace(ch, statuses=tuple(replace(s, own_source=group) if s.sid == sid else s for s in ch.statuses))
    return commit(new, "set_status_group", "%s -> %s" % (st.name, group or "-"))


NEGATIVE_STATES = ("dying", "resting", "stabilized")    # wp/core/statuses.py: DYING, RESTING, STABILIZED


@command
def set_negative_state(ch, state=""):
    """Package 63 (owner 2026-12-14, Q426): the player SETS the state below 0 HP (RULES/resources.md "Statuses at hp
    < 0": "player sets manually"): dying (-2 HP per tick), resting (-1), stabilized (0); "" = none chosen. The state
    lives only while HP < 0 (base.normalize clears it at HP >= 0), so setting one at HP >= 0 is refused (an impossible
    state); package 64 (Q453): "" (none) below 0 HP is refused too (the drop itself sets dying and asks).
    Stabilized needs auto-stabilize or a d100 90+ roll made at the table: the program does not roll, so it is
    set with a warning when the sheet has no auto-stabilize (warn, never block)."""
    from wp.core import statuses as nst
    state = str(state or "")
    if state and state not in NEGATIVE_STATES:
        raise CommandError("unknown state %r" % (state,), "negative_state_unknown", values=(state,))
    if state and not nst.in_negatives(ch.hp_current):
        raise CommandError("the state below 0 HP needs HP below 0 (HP %d)" % ch.hp_current, "negative_state_hp",
                           values=(ch.hp_current,))
    from wp.commands.base import negative_default_on
    if not state and nst.in_negatives(ch.hp_current) and negative_default_on(ch):    # package 64 (Q453)
        raise CommandError("HP below 0 need a state (HP %d)" % ch.hp_current, "negative_state_needed",
                           values=(ch.hp_current,))
    info = {}
    from wp.model import feat_marks as fm
    if state == nst.STABILIZED and not fm.traits(ch).auto_stabilize:
        info["warnings"] = ("stabilize_roll",)
    new = replace(ch, negative_state=state or None)
    return commit(new, "set_negative_state", "state below 0 HP: %s" % (state or "-"), info)

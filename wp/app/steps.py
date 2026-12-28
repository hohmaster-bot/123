"""The steps of the Session: undo / redo and the combat log (package 84 L; RULES/combat.md "Combat log and undo").

A step = the character before a command (whole, with the answers to its questions). Every step made while a fight runs
is also a LINE of the combat log: before and after, the journal lines it wrote, the round. The lines are kept for the
whole fight whatever undo_depth says, until the next fight starts or the character is closed; they are not saved.
Cancel, put back and "roll back to here" are ordinary undo steps with one journal line each.
"""
from dataclasses import dataclass, replace
from typing import Any, Tuple

from wp.app import files
from wp.commands import fight_turn
from wp.commands import journal
from wp.commands.base import Result
from wp.commands.press_cmds import DEBUFFS, HIT  # noqa: F401 - what a press asks for, read by the window
from wp.model.character import LogEntry
from wp.rules_data import rules as rd

GAUGE_LINE = "gauge"
CANCEL, RETURN, ROLLBACK = "fight_cancel", "fight_return", "fight_rollback"
PANEL = "quick_layout"
JOIN_S = 1.5                           # seconds: presses of one control that are one step
HITS = ("take_hit", "take_damage")
OWN_FIELDS = ("log", "log_seq")        # a roll back keeps the journal of now


class PanelStep(str):
    """Package 87B B-1.11: the name of a step that changed the quick panel, not the character; .mode / .fields = what the undo
    puts back."""
    mode, fields = "", {}

    @classmethod
    def of(cls, mode, fields):
        step = cls(PANEL)
        step.mode, step.fields = mode, fields
        return step


@dataclass(frozen=True)
class FightLine:
    lid: int
    command: str
    entries: Tuple[Any, ...]           # the journal lines the step wrote: what was done, by names
    before: Any
    after: Any
    cancelled: bool = False
    params: Any = None                 # package 87A: what the command was called with (the damage of an attack)
    note: str = ""                     # package 95R: what the throw of this line gave ("18 + 5 = 23"), read from Roll20

    @property
    def round(self):
        """The round the step was made in."""
        return self.before.combat_round


class Steps:
    """A part of the Session: needs character, setting(), _changed(), _keep_current, _topics()."""

    def _forget_steps(self):
        self.opened = object()              # package 95R: another hero, or the same one opened anew = another one
        self._undo, self._redo = [], []     # [(state before, command, the combat log before)] newest last
        self._fight, self._fight_next = (), 1
        self.plain_attack = None            # package 87A: the attack copied last out of combat (command, params, character)
        self.cast_ticks = ()
        self.strike_ticks = {}              # the crit and the strikes that missed, of one attack (app/strikes.py)

    cast_ticks = ()                     # package 87A2: what is ticked for the next cast ((feat id, active id), ...)

    # -------------------------------------------------------------- presses that are one step (package 94B)
    _join_key, _joined = "", None

    def join_next(self, key):
        """The next command belongs to the control `key`: with the one before of the same control, made not longer than JOIN_S ago, it
        is one step of the undo and one line of the log."""
        self._join_key = key

    def _join(self, before):
        """Called by dispatch after the step was recorded and before anybody is told."""
        key, self._join_key = self._join_key, ""
        was, now = self._joined, self.clock()
        self._joined = (key, now, self.character) if key else None
        if not key or was is None or was[0] != key or now - was[1] > JOIN_S or was[2] is not before or len(self._undo) < 2:
            return
        self._undo.pop()
        first = self._undo[-1][0]
        cut = [e for e in self.character.log if e.seq > before.log_seq]
        kept = tuple(e for e in self.character.log if e.seq <= first.log_seq)
        same = all(getattr(first, f) == getattr(self.character, f) for f in first.__dataclass_fields__ if f not in OWN_FIELDS)
        self.character = replace(self.character, log=kept + (() if same else tuple(cut)))
        if len(self._fight) > 1 and self.character.in_combat:
            a, b = self._fight[-2], self._fight[-1]
            self._fight = self._fight[:-2] + (() if same else (replace(b, lid=a.lid, before=a.before, after=self.character),))
        if same:                                   # turned round to where it was: nothing was done
            self._undo.pop()
            self._joined = None
        else:
            self._joined = (key, now, self.character)

    def _push(self, before, command):
        """One undo step; the combat log as it is now goes with it."""
        depth = int(self.setting("undo_depth"))
        if depth > 0:
            self._undo = (self._undo + [(before, command, self._fight)])[-depth:]
            self._redo = []

    def keep_layout(self, mode, was, fields):
        """The quick panel changed by the player: the settings at once, and one step of the undo (was = the same fields before)."""
        r = self.settings("profile_set", mode=mode, pid=self.profile(mode).get("id"), **fields)
        if r.ok and r.topics and self.character is not None:
            self._push(self.character, PanelStep.of(mode, was))
        return r

    def _turned(self, command):
        """The step that goes to the other stack; the panel is put back."""
        if not isinstance(command, PanelStep):
            return command
        prof = self.profile(command.mode)
        now = PanelStep.of(command.mode, {k: prof.get(k) for k in command.fields})
        self.settings("profile_set", mode=command.mode, pid=prof.get("id"), **command.fields)
        return now

    def _record(self, before, command, params=None, more=()):
        """The line of the step just made (self.character is the state after it); more = what followed by itself (package 88): lines of
        their own, one undo with the command."""
        after = more[0][1] if more else self.character
        if not before.in_combat:
            if after.in_combat:          # a new fight: the log starts empty
                self._fight, self.plain_attack = (), None
            return
        entries = tuple(e for e in after.log if e.seq > before.log_seq)
        self._fight += (FightLine(self._fight_next, command, entries, before, after,
                                 params=dict(params or {})),)
        self._fight_next += 1
        for what, was, now in more:
            self._fight += (FightLine(self._fight_next, GAUGE_LINE, now.log[-1:], was, now, params=dict(what)),)
            self._fight_next += 1

    # -------------------------------------------------------------- what came after a step (package 95R)
    def note_line(self, lid, text):
        """The number of the throw beside the words of its line; no step of its own."""
        def noted(rows):
            return tuple(replace(x, note=text) if x.lid == lid else x for x in rows)
        self._fight = noted(self._fight)
        self._undo = [(s, c, noted(f)) for s, c, f in self._undo]        # an undo of a later step keeps the number
        self._redo = [(s, c, noted(f)) for s, c, f in self._redo]

    def command_line(self):
        """The line the last command made: a resource that moved by itself (GAUGE_LINE) stands after it."""
        return next((x for x in reversed(self._fight) if x.command != GAUGE_LINE), None)

    def taken_back(self, lid=0, mark=None):
        """Was the press undone or cancelled since: its line of the log, or the step it belongs to, is gone."""
        line = self.fight_line(lid) if lid else None
        if lid and (line is None or line.cancelled):
            return True
        return mark is not None and all(s is not mark[0] for s, _c, _f in self._undo) and len(self._undo) < int(self.setting("undo_depth"))

    def step_mark(self):
        """The last step of the undo as it is now (into_step)."""
        return (self._undo[-1][0], self.character) if self._undo else None

    def into_step(self, mark, command, **params):
        """A command that belongs to the step `mark` (the number of its own throw came a moment later): one undo with it. When something
        else was done since, or without a mark, it is an ordinary step. The step was undone (taken_back): ask before."""
        if mark is None or not self._undo or self._undo[-1][0] is not mark[0] or self.character is not mark[1]:
            return self.dispatch(command, **params)
        undo, redo, fight = self._undo, self._redo, self._fight
        r = self.dispatch(command, **params)
        if not r.ok or self._undo is undo and self._fight is fight:
            return r
        self._undo, self._redo = undo, redo
        if len(self._fight) > len(fight) and fight:
            last = fight[-1]
            self._fight = fight[:-1] + (replace(last, after=self.character) if last.after is mark[1] else last,)
        return r

    def map_steps(self, read):
        """Every kept state through `read` (a catalog change that is not undone: wp/app/group_follow.py)."""
        done = {}

        def lines(rows):
            out = []
            for x in rows:
                if x.lid not in done:
                    done[x.lid] = (read(x.before), read(x.after))
                out.append(replace(x, before=done[x.lid][0], after=done[x.lid][1]))
            return tuple(out)
        self._fight = lines(self._fight)
        self._undo = [(read(s), c, lines(f)) for s, c, f in self._undo]
        self._redo = [(read(s), c, lines(f)) for s, c, f in self._redo]

    # -------------------------------------------------------------- undo / redo
    def can_undo(self):
        return bool(self._undo)

    def can_redo(self):
        return bool(self._redo)

    def undo_command(self):
        """The command Ctrl+Z takes back now ("" = nothing)."""
        return self._undo[-1][1] if self._undo else ""

    def _journal_step(self, state, line, params):
        entry = Result(state=state, entry=LogEntry(command=line))
        with journal.stamped(files.stamp(self.clock())):
            return journal.record(self.character, entry, line, params).state

    def _step(self, source, target, line, times=1):
        """times (package 92): the key was held; every step is made, the windows are told once."""
        if self.character is None:
            return self._refused("no_character")
        if not source:
            return self._refused("nothing_to_" + line)
        topics = []
        for _i in range(min(times, len(source))):
            command = self._one(source, target, line)
            topics += [t for t in self._topics(command) if t not in topics]
        return self._changed(tuple(topics), {"command": command})

    def _one(self, source, target, line):
        state, command, fight = source.pop()
        target.append((self.character, self._turned(command), self._fight))
        state = replace(state, **{f: getattr(self.character, f) for f in self._keep_current})
        self.character, self._fight = self._journal_step(state, line, {"command": str(command)}), fight
        return command

    def undo(self, times=1):
        """The Character before the last undoable command (nothing is deep-copied); the journal gets a line "undo"."""
        return self._step(self._undo, self._redo, "undo", times)

    def redo(self, times=1):
        return self._step(self._redo, self._undo, "redo", times)

    # -------------------------------------------------------------- the combat log
    def fight_lines(self):
        """Oldest first."""
        return self._fight

    def fight_line(self, lid):
        return next((x for x in self._fight if x.lid == lid), None)

    def fight_preview(self, lid):
        """(the state now, the state after "cancel" - or after "put back" for a cancelled line)."""
        line = self.fight_line(lid)
        now = self.character
        if line is None:
            return now, now
        back, done = (line.after, line.before) if line.cancelled else (line.before, line.after)
        with rd.using(now):
            return now, fight_turn.turn(now, back, done, line.after.combat_round == now.combat_round)

    def _fight_step(self, command, state, rows, what):
        self._push(self.character, command)
        state = replace(state, **{f: getattr(self.character, f) for f in self._keep_current})
        self.character, self._fight = self._journal_step(state, command, {"command": what}), rows
        return self._changed(("all",), {"command": what})

    def fight_turn_line(self, lid, cancel=True):
        """"Cancel" (or with cancel=False "put back") one line: its changes turned round on the state of now."""
        line = self.fight_line(lid)
        if self.character is None or line is None or line.cancelled == cancel:
            return self._refused("not_found", values=("fight", lid))
        _now, state = self.fight_preview(lid)
        rows = tuple(replace(x, cancelled=cancel) if x.lid == lid else x for x in self._fight)
        return self._fight_step(CANCEL if cancel else RETURN, state, rows, line.command)

    def round_hits(self):
        """The lines of damage received in this round, newest first (package 87C)."""
        now = self.character
        if now is None or not now.in_combat:
            return ()
        return tuple(x for x in reversed(self._fight) if x.command in HITS and not x.cancelled
                     and x.after.combat_round == now.combat_round)

    def take_back(self, lid, **press):
        """Package 87C ("I will survive this"): the press is paid and that damage line is turned round with all it brought, as
        ONE step: one undo, one line of the log."""
        line = self.fight_line(lid)
        if line is None or line not in self.round_hits():
            return self._refused("not_found", values=("fight", lid))
        r = self.dispatch("use_active", choice=str(lid), **press)
        if not r.ok:
            return r
        _now, state = self.fight_preview(lid)
        self.character = state
        self._fight = tuple(replace(x, cancelled=True) if x.lid == lid else x for x in self._fight)
        self._fight = self._fight[:-1] + (replace(self._fight[-1], after=state),)
        return self._changed(("all",), dict(r.info))

    def fight_rollback(self, lid):
        """The state before that line; it and everything after it is marked cancelled."""
        line = self.fight_line(lid)
        if self.character is None or line is None:
            return self._refused("not_found", values=("fight", lid))
        state = replace(line.before, **{f: getattr(self.character, f) for f in OWN_FIELDS})
        rows = tuple(replace(x, cancelled=True) if x.lid >= lid else x for x in self._fight)
        return self._fight_step(ROLLBACK, state, rows, line.command)

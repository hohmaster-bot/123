"""The temporary HP of a status (queue task 40; RULES/resources.md "HP and temp HP"): they live as long as the status.

start(ch, status) = its one-time part, and what it gives: a plain number at once; dice ("1d10 + level") = the number the player rolls: a
note waits for it (changes.TYPED), as for every other one-time part with dice.
rolled(ch, note, typed) = the typed number goes to the status that asked, None = it is no such note."""
from dataclasses import replace

from wp.commands import changes
from wp.core import effects as ef
from wp.core import temp_hp as thp
from wp.model import derived_view as dv

FROM = "status:"


def rows(ch, status):
    """The dice of its temporary HP as one-time parts: the fixed part of now + the die."""
    ctx = ef.stack_context(dv.context(ch), status)
    return tuple(ef.OneShot(ef.TEMP_HP, int(e.resolve(ctx)), e.dice) for e in thp.by_dice(status) if e.applies(ctx))


def start(ch, status):
    out = changes.run(ch, status.one_shot + rows(ch, status), FROM + status.sid, True)[0]
    if ef.holds_temp_hp(status):
        status = replace(status, temp_hp_left=max(status.temp_hp_left, thp.given(status)))
    return _counted(ch, out, status), status


def _counted(before, ch, status):
    """A status whose temporary HP are a plain effect: whole again, whatever was spent of an earlier one."""
    ctx = ef.stack_context(dv.context(ch), status)
    new = [(e.resolve(ctx), e.stacks) for e in ef.effects_of(status) if e.target == ef.TEMP_HP and not e.dice]
    if not new or not ch.temp_hp_spent:
        return ch
    others = replace(before, statuses=tuple(s for s in before.statuses if s.sid != status.sid))
    after = replace(others, statuses=others.statuses + (status,))
    own = (max([0] + [n for n, stacks in new if not stacks]), sum(n for n, stacks in new if stacks))
    return replace(ch, temp_hp_spent=thp.spent_after_start(dv.temp_hp_own_left(others), dv.temp_hp_own_max(after), own))


def rolled(ch, note, typed):
    if note.target != ef.TEMP_HP or not note.source.startswith(FROM):
        return None
    st = next((s for s in ch.statuses if s.sid == note.source[len(FROM):]), None)
    if st is not None and not ef.holds_temp_hp(st):
        return None                            # an instant one: the typed number, till the short rest
    if st is None or not st.active:
        return ch                              # it has ended: there is nothing left to hold them
    n = max(st.temp_hp_left, changes.typed_total(note.amount, note.params.get("dice", ""), typed))
    return replace(ch, statuses=tuple(replace(s, temp_hp_left=n) if s.sid == st.sid else s for s in ch.statuses))

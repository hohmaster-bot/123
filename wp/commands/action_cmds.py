"""Actions as a resource (package 26 A, RULES/combat.md "Actions"; owner: base 3 per turn).

max = the constant actions.base + effects "actions_max" (spells, abilities, items, statuses; typed stacking like
every sheet target), never below 0; current = Character.actions_current (None = full). The zero-initiative tick and
the end of combat bring them back to max (like reactions). Package 83 B: in combat a press of an attack, a maneuver or
a spell spends its actions itself (pay_press; how many: wp/model/press.py), one record with the press; short = the
counter stops at 0 and the press says so, never refused. Out of combat nothing is spent. spend_actions / return_action
stay for the rest. The combat.md costs (shift 1, move 1, standard 2, full round 3, complete round 4) are the presets
of the constant actions.cost_presets.
"""
from dataclasses import replace

from wp.commands.base import CommandError, command, commit
from wp.core import damage as dm
from wp.core import effects as ef
from wp.model import sheet_targets as stg
from wp.rules_data import rules as rd

TARGET = "actions_max"
NOT_ENOUGH = "not_enough_actions"
NOTHING_SPENT = "nothing_spent"
SHED_TAG = "shed_by_action"


def actions_max(ch):
    return max(0, int(rd.const("actions.base", ch)) + stg.value(ch, TARGET))


def actions_current(ch):
    mx = actions_max(ch)
    return mx if ch.actions_current is None else max(0, ch.actions_current)


def actions_pool(ch):
    return dm.Pool(actions_current(ch), actions_max(ch))


def preset_cost(name, ch=None):
    """The action cost of a combat.md preset (shift, move, standard, full_round, complete_round)."""
    presets = rd.const("actions.cost_presets", ch)
    if name not in presets:
        raise CommandError("unknown action cost %r" % (name,), "unknown_action_cost", values=(name,))
    return int(presets[name])


def refill(ch):
    return replace(ch, actions_current=None)


ROUND = "round_actions"                # effect target: added to the actions a new round begins with (package 87C)


def round_start(ch):
    """A new round: a status that hangs takes its actions (the hymn of an order: 3 -> 2). Nothing at the moment it is put on."""
    n = stg.value(ch, ROUND) if ch.in_combat else 0
    return replace(ch, actions_current=max(0, min(actions_max(ch), actions_max(ch) + n))) if n else ch


def actions_view(ch):
    """current / max and the sources for a tooltip: (source, value, note) of the base and every actions_max effect."""
    p = actions_pool(ch)
    return {"current": p.current, "max": p.max,
            "sources": (("base", int(rd.const("actions.base", ch)), ""),) + stg.entries(ch, TARGET)}


SHORT = "actions_short"


def pay_press(ch, n, info=None):
    """The actions of a press (package 83 B) -> (character, info with "actions" and, when short, the warning)."""
    info, n = dict(info or {}), int(n)
    if n <= 0 or not ch.in_combat:
        return ch, info
    have = actions_current(ch)
    info["actions"] = n
    if have < n:
        info["actions_had"] = have         # the journal line keeps flat numbers only
        info["warnings"] = tuple(info.get("warnings", ())) + ((SHORT, n, have),)
    return replace(ch, actions_current=max(0, have - n)), info


@command
def spend_actions(ch, n=1):
    n = int(n)
    if n < 0:
        raise CommandError("cannot spend a negative number of actions", "cannot_spend_negative_amount")
    have = actions_current(ch)
    if have < n:
        raise CommandError("not enough actions: need %d, have %d" % (n, have), NOT_ENOUGH, values=(n, have))
    new = replace(ch, actions_current=have - n)
    return commit(new, "spend_actions", "actions -%d" % n, {"left": have - n})


@command
def shed_status(ch, sid=""):
    """A status shaken off by the character (package 81 C3, the tag "shed_by_action": Vulnerability): the constant
    effect.status_shed_actions actions take one stack off; at one the status ends."""
    st = next((s for s in ch.statuses if s.sid == sid), None)
    if st is None:
        raise CommandError("no status with id %r" % (sid,), "no_status_id", values=(sid,))
    if not st.active:
        raise CommandError("status %s is not active" % st.name, "status_not_active", values=(st.name,))
    if SHED_TAG not in st.tags:
        raise CommandError("status %s is not shaken off by actions" % st.name, "status_not_shed", values=(st.name,))
    new = spend_actions(ch, int(rd.const("effect.status_shed_actions", ch))).state
    left = replace(st, stacks=st.stacks - 1) if st.stacks > 1 else ef.deactivate(st)
    new = replace(new, statuses=tuple(left if s.sid == sid else s for s in new.statuses))
    return commit(new, "shed_status", "status %s: one off" % st.name)


@command
def restore_actions(ch):
    return commit(refill(ch), "restore_actions", "actions to max")


@command
def return_action(ch, n=1):
    """Give back n spent actions (owner, package 35: a click on a spent square returns that one); the squares stay
    derived smallest-first; refused when fewer than n are spent."""
    n = int(n)
    have, mx = actions_current(ch), actions_max(ch)
    if have + n > mx:
        raise CommandError("only %d actions are spent" % (mx - have), NOTHING_SPENT, values=(n, mx - have))
    new = replace(ch, actions_current=None if have + n == mx else have + n)
    return commit(new, "return_action", "actions +%d" % n, {"left": have + n})

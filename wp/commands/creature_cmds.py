"""Playing one's own creature (package 89A A4, A5, A7; RULES/summons.md "Playing a creature"; numbers: wp/model/summons.py).

The statuses, the damage and the round of a creature run through the same commands as the character's: the creature is
given to them as a stand-in character (wp/model/creature_live.py) and what they made of it is written back.
- creature_attack(cid, attack): one press of an attack line: its own actions (0 of its own = the owner's), its own row of
  attacks, its statuses for N attacks. creature_throw(cid, what, name): any other throw, a line of the combat log.
- set_creature_actions(cid, left), set_creature_row(cid, count): by hand.
- creature_add_status / creature_start_status / creature_end_status / creature_drop_status / creature_status_rounds.
- creature_count(cid, delta), creature_dismiss(cid): the pieces of a reference card and the card itself put away (nothing
  is lost with it: the ability makes it again); any other card is removed in the editor mode only.
- creature_follow(cid, name): a change made by hand over the ability of the card is taken back ("" = all of them).
round_over, combat_over, rested: called by the zero initiative, the end of the combat and the long rest.
"""
from dataclasses import replace

from wp.commands import action_cmds
from wp.commands.base import CommandError, command, commit, dispatch
from wp.commands.summon_cmds import _amount, _find, _put
from wp.core import effects as ef
from wp.model import counted
from wp.model import creature_live as cl
from wp.model import summon_types as stt
from wp.model import summons as sm


def through(ch, cr, name, **params):
    """One command of the character run on the stand-in of the creature: (the creature after it, the info)."""
    r = dispatch(stand_of(ch, cr), name, **params)
    return cl.back(cr, r.state), dict(r.info)


def stand_of(ch, cr):
    live = cl.live(ch, cr)
    return cl.stand(ch, live, sm.hp_max(ch, cr), sm.balance_max(ch, cr))


def _pay(ch, cr, n, info):
    """The actions of a press in combat: the creature's own, or the owner's when it has none (short = said, not refused)."""
    if not ch.in_combat or n <= 0:
        return ch, cr, info
    if not sm.actions_max(ch, cr):
        ch, info = action_cmds.pay_press(ch, n, info)
        return ch, cr, info
    have = sm.actions_left(ch, cr)
    info = dict(info, actions=n)
    if have < n:
        info["actions_had"] = have
        info["warnings"] = tuple(info.get("warnings", ())) + ((action_cmds.SHORT, n, have),)
    return ch, replace(cr, actions_used=cr.actions_used + min(n, have)), info


@command
def creature_attack(ch, cid="", attack=0):
    cr = _find(ch, cid)
    rows = sm.numbers(ch, cr)["attacks"]
    if not 0 <= int(attack) < len(rows):
        raise CommandError("no attack %r" % (attack,), "not_found", values=("attack", attack))
    row = rows[int(attack)]
    info = {"name": row["name"], "penalty": sm.penalty(ch, cr)}
    ch, cr, info = _pay(ch, cr, row["actions"], info)
    if ch.in_combat and row["bonus"] is not None:
        st = stand_of(ch, cr)
        step = 0 if counted.holds_series(st, None) else 1
        cr = replace(cl.back(cr, counted.after_attack(st, None)), attacks_made=cr.attacks_made + step)
        info["row"] = cr.attacks_made
    elif ch.in_combat:
        cr = replace(cr, throws_made=cr.throws_made + 1)
    return commit(_put(ch, cr), "creature_attack", "%s: %s" % (cid, row["name"]), info)


@command
def creature_throw(ch, cid="", what="", name=""):
    """what = "damage" / "save" / "skill" / "cmb"; name = the words of the throw (the journal line)."""
    cr = _find(ch, cid)
    return commit(_put(ch, replace(cr, throws_made=cr.throws_made + 1)), "creature_throw", "%s %s" % (cid, what))


@command
def set_creature_actions(ch, cid="", left=0):
    cr = _find(ch, cid)
    top = sm.actions_max(ch, cr)
    n = int(left)
    if not 0 <= n <= top:
        raise CommandError("actions 0..%d" % top, "out_of_range", values=(n, 0, top))
    return commit(_put(ch, replace(cr, actions_used=top - n)), "set_creature_actions", "%s %d" % (cid, n))


@command
def set_creature_row(ch, cid="", count=0):
    cr = _find(ch, cid)
    return commit(_put(ch, replace(cr, attacks_made=_amount(count))), "set_creature_row", "%s %s" % (cid, count))


# ------------------------------------------------------------------ statuses
def _status(ch, cid, name, command_name, **params):
    cr, info = through(ch, _find(ch, cid), command_name, **params)
    return commit(_put(ch, cr), name, "%s %s" % (cid, params.get("sid", "")), info)


@command
def creature_add_status(ch, cid="", status=None, ticks=None, active=True):
    if status is None:
        raise CommandError("no status given", "no_status_given")
    cr = _find(ch, cid)
    same = next((s for s in cr.statuses if status.sid and s.sid == status.sid), None)
    if same is not None:                       # the same status again: it starts anew, no second record
        cr = replace(cr, statuses=tuple(s for s in cr.statuses if s.sid != same.sid))
    cr, info = through(ch, cr, "add_status", status=replace(status, aftermath_ask=False), ticks=ticks, active=bool(active))
    return commit(_put(ch, cr), "creature_add_status", "%s %s" % (cid, status.name), info)


@command
def creature_start_status(ch, cid="", sid=""):
    return _status(ch, cid, "creature_start_status", "activate_status", sid=sid)


@command
def creature_end_status(ch, cid="", sid=""):
    return _status(ch, cid, "creature_end_status", "remove_status", sid=sid)


@command
def creature_drop_status(ch, cid="", sid=""):
    return _status(ch, cid, "creature_drop_status", "delete_status", sid=sid)


@command
def creature_status_rounds(ch, cid="", sid="", rounds=0):
    return _status(ch, cid, "creature_status_rounds", "set_status_duration", sid=sid, remaining=int(rounds))


@command
def creature_apply_status(ch, cid="", entry=None, ticks=None, timer=False, source="", end=""):
    """A status of the window "+ Status" (its catalog entry and its end) on the creature."""
    entry = dict(entry or {}, aftermath_ask=False)
    return _status(ch, cid, "creature_apply_status", "apply_status", entry=entry, ticks=ticks, timer=timer, source=source,
                   end=end)


@command
def creature_charge(ch, cid="", fid="", value=0):
    """The charges left of an ability of the creature."""
    return _status(ch, cid, "creature_charge", "set_charges", owner_kind="feat", owner_id=fid, value=value)


@command
def summon_of_ability(ch, fid="", key=""):
    """The card an ability describes, called without its press (nothing is paid)."""
    from wp.commands.summon_cmds import of_ability
    f = next((x for x in ch.feats if x.fid == fid), None)
    if f is None:
        raise CommandError("no ability %r" % (fid,), "not_found", values=("feats", fid))
    new, cr = of_ability(ch, f, key)
    return commit(new, "summon_of_ability", "%s of %s" % (cr.cid, fid), {"name": cr.name, "id": cr.cid})


# ------------------------------------------------------------------ reference cards and the link to an ability
def _without(ch, cid):
    return replace(ch, creatures=tuple(c for c in ch.creatures if c.cid != cid))


@command
def creature_count(ch, cid="", delta=-1):
    """More or fewer pieces of one reference card; the last piece takes the card along."""
    cr = _find(ch, cid)
    n = cr.count + int(delta)
    if cr.card != stt.REFERENCE or n < 0:
        raise CommandError("no such number of pieces", "out_of_range", values=(n, 0, cr.count))
    new = _put(ch, replace(cr, count=n, hp_current=sm.hp_max(ch, cr))) if n else _without(ch, cid)
    return commit(new, "creature_count", "%s x%d" % (cid, n), {"left": n})


@command
def creature_dismiss(ch, cid=""):
    cr = _find(ch, cid)
    if cr.card != stt.REFERENCE:
        raise CommandError("only a reference card is put away", "creature_dismiss_card", values=(cr.name,))
    return commit(_without(ch, cid), "creature_dismiss", cid)


@command
def creature_follow(ch, cid="", name=""):
    cr = _find(ch, cid)
    src = cl.source(ch, cr) if cr.link else None
    if src is None:
        raise CommandError("the card follows no ability", "creature_no_link", values=(cr.name,))
    gone = tuple(n for n in cr.changed if not name or n == name)
    new = replace(cr, changed=tuple(n for n in cr.changed if n not in gone), **{n: getattr(src, n) for n in gone})
    return commit(_put(ch, new), "creature_follow", "%s %s" % (cid, ",".join(gone) or "-"))


# ------------------------------------------------------------------ the round, the end of the combat, the rest
def _fresh(cr):
    return replace(cr, actions_used=0, attacks_made=0, throws_made=0)


def round_over(ch):
    """The zero initiative of every creature that is on: its statuses, the damage of the round, its actions and row again."""
    out = []
    for cr in ch.creatures:
        if cr.active and cr.card != stt.REFERENCE and (cr.statuses or cr.balance or cr.feats):
            cr = through(ch, cr, "tick")[0]
        out.append(_fresh(cr))
    return replace(ch, creatures=tuple(out)) if ch.creatures else ch


def combat_over(ch):
    if not ch.creatures:
        return ch
    return replace(ch, creatures=tuple(_fresh(replace(c, statuses=counted.end_combat(ef.end_combat(c.statuses))))
                                       for c in ch.creatures))


def rested(ch):
    """The long rest ends the statuses counted in rounds, as the character's (RULES/rest.md)."""
    if not any(c.statuses for c in ch.creatures):
        return ch
    from wp.commands.resource_cmds import end_round_statuses
    out = []
    for c in ch.creatures:
        if c.statuses:
            st = stand_of(ch, c)
            c = cl.back(c, end_round_statuses(st, st)[0])
        out.append(c)
    return replace(ch, creatures=tuple(out))

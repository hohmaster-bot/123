"""Playing one's own creature (package 89A A4, A5, A7; RULES/summons.md "Playing a creature"; numbers: wp/model/summons.py).

The statuses, the damage and the round of a creature run through the same commands as the character's: the creature is
given to them as a stand-in character (wp/model/creature_live.py) and what they made of it is written back.
- creature_attack(cid, attack): one press of an attack line: its own actions (0 of its own = the owner's), its own row of
  attacks, its statuses for N attacks. creature_throw(cid, what, name): any other throw, a line of the combat log.
- creature_attack(free=True): an attack out of turn (package 93): its reaction, no penalty, no place in the row.
- set_creature_actions(cid, left), set_creature_reactions(cid, left), set_creature_row(cid, count): by hand.
- creature_add_status / creature_start_status / creature_end_status / creature_drop_status / creature_status_rounds /
  creature_status_stacks.
- creature_count(cid, delta), creature_dismiss(cid): the pieces of a reference card and the card itself put away (nothing
  is lost with it: the ability makes it again); any other card is removed in the editor mode only.
- creature_follow(cid, name): a change made by hand over the ability of the card is taken back ("" = all of them).
round_over, combat_over, rested: called by the zero initiative, the end of the combat and the long rest.
"""
from dataclasses import replace

from wp.commands import action_cmds
from wp.commands import press_cmds as prc
from wp.commands.base import CommandError, command, commit, dispatch
from wp.commands.summon_cmds import GIVEN, _amount, _find, _put, given_back, own_again
from wp.core import effects as ef
from wp.model import counted
from wp.model import creature_gear as cg
from wp.model import creature_live as cl
from wp.model import summon_types as stt
from wp.model import summons as sm
from wp.model import usage as us

RESTED = (us.LONG_REST, us.SHORT_REST, us.COMBAT_START, us.COMBAT_END)    # what a creature has back after a long rest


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


def _react(ch, cr, n, info):
    """The reactions of the creature in combat (short = said, not refused)."""
    if not ch.in_combat or n <= 0:
        return cr, info
    have = sm.reactions_left(ch, cr)
    if have < n:
        info = dict(info, warnings=tuple(info.get("warnings", ())) + ((prc.REACTIONS_SHORT, n, have),))
    cr = replace(cr, reactions_used=cr.reactions_used + min(n, have))
    return cr, dict(info, reactions=sm.reactions_left(ch, cr))


@command
def creature_attack(ch, cid="", attack=0, free=False):
    cr = _find(ch, cid)
    rows = sm.numbers(ch, cr)["attacks"]
    if not 0 <= int(attack) < len(rows):
        raise CommandError("no attack %r" % (attack,), "not_found", values=("attack", attack))
    row = rows[int(attack)]
    info = {"name": row["name"], "penalty": 0 if free else sm.penalty(ch, cr)}
    ch, cr, info = (ch, *_react(ch, cr, 1, info)) if free else _pay(ch, cr, row["actions"], info)
    left = cr.count - 1 if row.get("spends") else cr.count
    if ch.in_combat and row["bonus"] is not None and not free:
        st = stand_of(ch, cr)
        step = 0 if counted.holds_series(st, None) else 1
        cr = replace(cl.back(cr, counted.after_attack(st, None)), attacks_made=cr.attacks_made + step)
        info["row"] = cr.attacks_made
    elif ch.in_combat:
        cr = replace(cr, throws_made=cr.throws_made + 1)
    if left < cr.count:                        # package 89B: the throw takes one piece along
        info["left"] = left
    ch = _put(ch, cr) if left == cr.count else _fewer(ch, cr, left)
    return commit(ch, "creature_attack", "%s: %s" % (cid, row["name"]), info)


@command
def creature_press(ch, cid="", fid="", aid="", asked=None):
    """A button of the shared mode used by the creature (package 89B: the upgrades of the exoskeleton on Alpha): the price is
    the owner's, the actions, the status and the throw are the creature's."""
    from wp.model import actives as ac
    from wp.model import throws as th
    cr = _find(ch, cid)
    f, a = ac.find(ch, fid, aid)
    if a is None or (fid, aid) not in [(x.fid, y.aid) for x, y in cg.mode_buttons(ch, cl.live(ch, cr))]:
        raise CommandError("no such button of %s" % cr.name, "not_found", values=("actives", "%s/%s" % (fid, aid)))
    info = {"name": a.name}
    ch = prc.price(ch, a, fid, info)
    if a.ask_pool:
        ch = prc.asked_pool(ch, a, int(asked or 0), info)
    ch, cr, info = _pay(ch, cr, prc.actions_of(ch, a, asked), info)
    cr, info = _react(ch, cr, a.reactions, info)
    st = next((s for s in ch.statuses if s.sid == a.add_status), None)
    if st is not None:
        cr = replace(cr, statuses=tuple(s for s in cr.statuses if s.sid != st.sid))
        cr = through(ch, cr, "add_status", status=cg.own_status(ch, st), ticks=st.full_ticks or None, active=True)[0]
    if ch.in_combat and th.is_attack(a.throw.get("hit", ""), a.counts_attack):
        cr = replace(cr, attacks_made=cr.attacks_made + 1)
        info["row"] = cr.attacks_made
    elif ch.in_combat and a.throw:
        cr = replace(cr, throws_made=cr.throws_made + 1)
    return commit(_put(ch, cr), "creature_press", "%s: %s" % (cid, a.name), info)


def _fewer(ch, cr, n):
    """The card with n pieces; none = the card goes, one that keeps itself is destroyed until the long rest."""
    if n > 0:
        return _put(ch, replace(cr, count=n, hp_current=sm.hp_max(ch, cr)))
    if cl.live(ch, cr).keeps:
        return _put(ch, replace(cr, hp_current=0, active=False))
    return _without(given_back(ch, cr), cr.cid)


@command
def creature_throw(ch, cid="", what="", name="", attack=None):
    """what = "damage" / "save" / "skill" / "cmb"; name = the words of the throw (the journal line);
    attack = the line whose damage it is (package 89B: a drone that hits is gone)."""
    cr = _find(ch, cid)
    rows = sm.numbers(ch, cr)["attacks"] if what == "damage" and attack is not None else ()
    info = {}
    if rows and int(attack) < len(rows) and rows[int(attack)]["bursts"]:
        row = rows[int(attack)]
        if row["bonus"] is None:                   # no attack before it: the actions are paid here
            ch, cr, info = _pay(ch, cr, row["actions"], info)
        ch, info = _fewer(ch, cr, cr.count - 1), dict(info, left=cr.count - 1)
    else:
        ch = _put(ch, replace(cr, throws_made=cr.throws_made + 1))
    return commit(ch, "creature_throw", "%s %s" % (cid, what), info)


@command
def set_creature_actions(ch, cid="", left=0):
    cr = _find(ch, cid)
    top = sm.actions_max(ch, cr)
    n = int(left)
    if not 0 <= n <= top:
        raise CommandError("actions 0..%d" % top, "out_of_range", values=(n, 0, top))
    return commit(_put(ch, replace(cr, actions_used=top - n)), "set_creature_actions", "%s %d" % (cid, n))


@command
def set_creature_reactions(ch, cid="", left=0):
    cr = _find(ch, cid)
    top, n = sm.reactions_max(ch, cr), int(left)
    if not 0 <= n <= top:
        raise CommandError("reactions 0..%d" % top, "out_of_range", values=(n, 0, top))
    return commit(_put(ch, replace(cr, reactions_used=top - n)), "set_creature_reactions", "%s %d" % (cid, n))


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
def creature_temp_hp(ch, cid="", value=0, sid=""):
    """The temporary HP a spell gave to a creature by dice (Q698, package 96): as the hero's, damage takes them first, the short rest clears
    them (RULES/resources.md). sid (queue task 40) = its status that gives them: they end with it."""
    cr, n = _find(ch, cid), int(value)
    if n < 0:
        raise CommandError("temporary HP are not below 0", "bad_amount", values=(value,))
    if sid:
        if not any(s.sid == sid and s.active for s in cr.statuses):
            raise CommandError("status %s is not active" % sid, "status_not_active", values=(sid,))
        cr = replace(cr, statuses=tuple(replace(s, temp_hp_left=max(s.temp_hp_left, n)) if s.sid == sid else s for s in cr.statuses))
        return commit(_put(ch, cr), "creature_temp_hp", "%s = %d" % (cid, n), {"temp_hp": n})
    return commit(_put(ch, replace(cr, temp_hp=n)), "creature_temp_hp", "%s = %d" % (cid, n), {"temp_hp": n})


@command
def creature_status_stacks(ch, cid="", sid="", stacks=1):
    """How many times the status hangs on it (package 95): the same numbers as for the hero."""
    return _status(ch, cid, "creature_status_stacks", "set_status_stacks", sid=sid, stacks=int(stacks))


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
    new = _put(ch, replace(cr, count=n, hp_current=sm.hp_max(ch, cr))) if n else _without(given_back(ch, cr), cid)
    return commit(new, "creature_count", "%s x%d" % (cid, n), {"left": n})


@command
def creature_dismiss(ch, cid=""):
    cr = _find(ch, cid)
    if cr.card != stt.REFERENCE:
        raise CommandError("only a reference card is put away", "creature_dismiss_card", values=(cr.name,))
    if cl.live(ch, cr).keeps:                  # it is switched off: its HP stay its own
        return commit(_put(ch, replace(cr, active=False)), "creature_dismiss", cid)
    ch = given_back(ch, cr)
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


# ------------------------------------------------------------------ the things of the owner (package 89B)
@command
def creature_give(ch, cid="", iid=""):
    """A thing of the owner goes to the creature: armor is worn, a weapon is in its hands; its numbers count at once."""
    it = next((x for x in ch.items if x.iid == iid), None)
    new = given(ch, cid, iid)
    return commit(new, "creature_give", "%s %s" % (cid, it.name), {"name": it.name, "to": sm.find(new, cid).name})


def given(ch, cid, iid):
    cr = _find(ch, cid)
    it = next((x for x in ch.items if x.iid == iid), None)
    if it is None:
        raise CommandError("no item %r" % (iid,), "not_found", values=("items", iid))
    from wp.commands.item_cmds import without_item
    one = replace(it, iid=GIVEN + it.iid, equipped=True, in_hands=False, hand="", carried=True)
    return _put(without_item(ch, iid), replace(cr, inventory=cr.inventory + (one,)))


@command
def creature_take(ch, cid="", iid=""):
    """The thing is back with the owner, in his bag; a thing the creature came with is only taken off."""
    cr = _find(ch, cid)
    it = next((x for x in cr.inventory if x.iid == iid), None)
    if it is None:
        raise CommandError("no item %r" % (iid,), "not_found", values=("items", iid))
    ch = _put(ch, replace(cr, inventory=tuple(x for x in cr.inventory if x.iid != iid)))
    if iid.startswith(GIVEN):
        ch = replace(ch, items=ch.items + (own_again(it),))
    return commit(ch, "creature_take", "%s %s" % (cid, it.name), {"name": it.name, "to": cr.name})


# ------------------------------------------------------------------ the round, the end of the combat, the rest
def _fresh(cr):
    return replace(cr, actions_used=0, reactions_used=0, attacks_made=0, throws_made=0)


def _upkeep(ch, cr):
    """Package 89B: what a creature costs by itself after so many rounds; it cannot be paid = the creature is off."""
    now = cl.live(ch, cr)
    cr = replace(cr, lasted=cr.lasted + 1)
    every = sm.value(cl.Context(ch, cr), now.pay.get("every", "")) or 0
    if not every or cr.lasted % every:
        return ch, cr
    n = sm.value(cl.Context(ch, cr), now.pay.get("amount", "1")) or 0
    p = next((x for x in ch.pools if x.pid == now.pay.get("pool")), None)
    if p is None or p.current < n:
        return ch, replace(cr, active=False)
    return replace(ch, pools=tuple(replace(x, current=x.current - n) if x.pid == p.pid else x for x in ch.pools)), cr


def round_over(ch):
    """The zero initiative of every creature that is on: its statuses, the damage of the round, its actions and row again."""
    out = []
    for cr in ch.creatures:
        ch, cr = _upkeep(ch, cr) if cr.active else (ch, cr)
        if cr.active and (cr.card != stt.REFERENCE or cr.statuses) and (cr.statuses or cr.balance or cr.feats):
            cr = through(ch, cr, "tick")[0]
        out.append(_fresh(cr))
    return replace(ch, creatures=tuple(out)) if ch.creatures else ch


def combat_over(ch):
    ch = replace(ch, trigger_notes=tuple(sm.without(ch.trigger_notes, sm.PAY, sm.TURN)))     # package 89B
    if not ch.creatures:
        return ch
    return replace(ch, creatures=tuple(_fresh(replace(c, statuses=counted.end_combat(ef.end_combat(c.statuses))))
                                       for c in ch.creatures))


def rested(ch):
    """The long rest is the creature's too (package 91, Q612, RULES/rest.md): the statuses counted in rounds and "until a
    rest" end, HP, balance and charges are full, its actions are back. A destroyed one that keeps itself is whole again,
    switched off (package 89B); a simple one that is destroyed stays destroyed."""
    return replace(ch, creatures=tuple(_rested(ch, c) for c in ch.creatures)) if ch.creatures else ch


def _rested(ch, c):
    from wp.commands.resource_cmds import end_round_statuses
    fallen, keeps = sm.down(ch, c), cl.live(ch, c).keeps
    if c.statuses:
        st = stand_of(ch, c)
        c = cl.back(c, end_round_statuses(st, st)[0])
    if fallen and not keeps and c.tier != stt.COMPANION:
        return c
    st = stand_of(ch, c)
    c = cl.back(c, us.status_recharge(st, us.recharge(st, *RESTED), RESTED))
    items = tuple(replace(i, usage=replace(i.usage, charges_current=max(i.usage.charges_current, i.usage.charges_max)))
                  if i.usage is not None and i.usage.recharge in RESTED else i for i in c.inventory)
    c = _fresh(replace(c, inventory=items, hp_current=max(c.hp_current, sm.hp_max(ch, c)),
                       balance_current=max(c.balance_current, sm.balance_max(ch, c))))
    return replace(c, active=False) if fallen and keeps else c

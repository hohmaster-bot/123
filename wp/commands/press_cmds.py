"""The parts of ONE press of an ability (package 87A2; RULES/classes.md "One press"), used by use_active and cast_spell. All
of it is data of the ability (class_types.ClassActive): what is chosen, how much its status gives, the resource a typed
number gives back or takes, the ticks of the next cast. A price that cannot be paid refuses the whole press."""
from dataclasses import replace

from wp.commands.base import REGISTRY, CommandError
from wp.core import effects as ef
from wp.model import actives as ac
from wp.model import pool_view as pv

WEAPON, LIST = "weapon", "list"
OPTION = "option"                      # like a list, its words are said as they are written (package 87C)
INJURY = "injury"
DEBUFFS = "debuffs"                    # every negative status, the player unticks some (package 87C)
HIT = "hit"                            # a damage of this round, from the combat log (package 87C, app/take_back.py)
SAID = "@choice"
THING = "thing"                        # a thing of the bag or the base ("thing:weapon", "thing:hard"), package 89B
NAME = "name"                          # a word the player types ("whom this drone guards"), package 89B
AT_WEAPON = "@weapon"
AT_SHIELD = "@shield"                  # the value of an effect: the shield bonus of the chosen thing, package 91
DEBUFF = "debuff"
SEED = "seed"
CHOICE_TAG = "choice:"
CIRCLE = "circle"
USED = "used"
NO_WEAPON = "no_weapon_in_hands"
REACTIONS_SHORT = "reactions_short"


def picked(ch, a, choice, info=None):
    """(id, name) of what the press is for; nothing said = the first possible one (a dry run of the button). No weapon in the
    hands: a warning, the press goes on for nothing (warn, never block)."""
    if a.choose == WEAPON:
        held = ac.weapons(ch)
        if not held:
            if info is not None:
                info["warnings"] = tuple(info.get("warnings", ())) + (NO_WEAPON,)
            return "", ""
        found = held[0] if not choice else next((x for x in held if x[0] == choice), None)
    elif a.choose.startswith(THING):
        rows = ac.things(ch, a.choose)
        if not rows:
            raise CommandError("no thing for %s" % a.name, "press_no_thing", values=(a.name,))
        found = rows[0] if not choice else next((x for x in rows if x[0] == choice), None)
    elif a.choose == DEBUFF:                   # package 91: a negative status that counts rounds
        rows = ac.debuffs(ch)
        if not rows:
            raise CommandError("no negative status with rounds", "press_no_debuff", values=(a.name,))
        found = rows[0] if not choice else next((x for x in rows if x[0] == choice), None)
    elif a.choose == SEED:                     # package 91: a seed that has not sprouted; none = what the press gives instead
        rows = ac.seeds(ch)
        if not rows:
            return "", ""
        found = rows[0] if not choice else next((x for x in rows if x[0] == choice), None)
    elif a.choose == HIT:                      # the damage itself is turned round by the Session (app/steps.take_back)
        return choice, ""
    elif a.choose == INJURY:
        rows = ac.injuries(ch, a.injury)
        if not rows:
            raise CommandError("no injury for %s" % a.name, "press_no_injury", values=(a.name,))
        found = rows[0] if not choice else next((x for x in rows if x[0] == choice), None)
    elif a.choose == DEBUFFS:
        rows = ac.negative(ch)
        if not rows:
            raise CommandError("no negative status", "press_no_negative", values=(a.name,))
        names = [n for sid, n in rows if not choice or sid in choice.split(",")]
        return choice or ",".join(sid for sid, _n in rows), ", ".join(names)
    elif a.choose in (LIST, OPTION):
        found = a.options[0] if not choice and a.options else next((x for x in a.options if x[0] == choice), None)
    else:
        return "", ""
    if found is None:
        raise CommandError("no choice %r" % (choice,), "not_found", values=("choice", choice))
    return found


def _one_of(st, choice, name):
    """The status of the ability for one weapon / one word: its own record, so two weapons may have it at once."""
    effects = tuple(replace(e, weapon=choice) if e.weapon == AT_WEAPON else replace(e, note=name) if e.note == SAID else e for e in st.effects)
    return replace(st, sid="%s:%s" % (st.sid, choice), name="%s: %s" % (st.name, name), effects=effects, active=False,
                   remaining=0, tags=st.tags + (CHOICE_TAG + choice,))


def put_on(ch, a, choice, name, amount):
    """The status of the press goes on; for a chosen thing its own copy (again = the time starts anew, never twice)."""
    st = next((s for s in ch.statuses if s.sid == a.add_status), None)
    if st is not None and (a.status_pay_every or a.status_rounds):         # package 89B: the rounds by the abilities of now
        st = replace(st, pay_every=max(0, ac.formula_of(ch, a.status_pay_every or "0", 0)))
        if a.status_rounds:
            n = max(1, ac.formula_of(ch, a.status_rounds, 0))
            st = replace(st, duration=ef.TICKS, full_ticks=n, remaining=n)
        ch = replace(ch, statuses=tuple(st if s.sid == st.sid else s for s in ch.statuses))
    if st is None or not (a.choose or a.status_amount):
        if st is not None and st.active and a.ask_pool.startswith("more:"):        # package 91: its number grows, it stays on
            return ch
        if st is not None and st.active and ef.uses_stacks(st):       # package 90: like the trigger: once more = +1
            return replace(ch, statuses=tuple(replace(s, stacks=max(1, s.stacks) + 1) if s.sid == st.sid else s
                                              for s in ch.statuses))
        return REGISTRY["activate_status"](ch, sid=a.add_status).state
    if a.choose and not choice:
        return ch
    if a.choose:
        st = _one_of(shielded(ch, st, choice), choice, name)
        mine = [s for s in ch.statuses if s.sid.startswith(a.add_status + ":")]
        gone = {s.sid for s in mine if a.choose in (LIST, OPTION) or not s.active or s.sid == st.sid}
        ch = replace(ch, statuses=tuple(s for s in ch.statuses if s.sid not in gone) + (st,))
    if a.status_amount:
        shots = tuple(replace(o, amount=max(0, amount)) for o in st.one_shot)
        if st.active:                          # again: what is left of the old one goes, the new amount comes
            ch = REGISTRY["remove_status"](ch, sid=st.sid).state
        ch = replace(ch, statuses=tuple(replace(s, one_shot=shots) if s.sid == st.sid else s for s in ch.statuses))
    return REGISTRY["activate_status"](ch, sid=st.sid).state


def shielded(ch, st, iid):
    """The status with the shield bonus of the thing it is put on for."""
    if not any(e.value == AT_SHIELD for e in st.effects):
        return st
    from wp.model import derived_view as dv
    it = next((x for x in ch.items if x.iid == iid), None)
    n = dv.shield_value(it, dv.picks(ch, it)) if it is not None else 0
    return replace(st, effects=tuple(replace(e, value=n) if e.value == AT_SHIELD else e for e in st.effects))


def given(ch, a, n, choice, info):
    """Package 91: what the press changes at once: counters by their formulas, rounds of a chosen status, actions back."""
    from wp.commands import action_cmds, changes
    if a.choose == SEED and choice:
        return replace(ch, seeds=tuple(replace(s, sprouted=True) if s.sid == choice else s for s in ch.seeds))
    got = {}
    more = {t: ac.formula_of(ch, f, n) for t, f in a.gives.items()}        # all of it read before anything changes
    for target, amount in more.items():
        before = changes.value(ch, target)
        ch = changes.apply(ch, target, amount, a.name)
        if changes.value(ch, target) != before:
            got[target] = changes.value(ch, target) - before
    if got:
        info["changes"] = got
    if a.injury and choice:
        ch = replace(ch, injuries=tuple(j if j.jid != choice else replace(j, halved=True, heal_rating=j.heal_rating) if a.injury == "halve"
                                        else replace(j, ignored=True) for j in ch.injuries))
    if a.choose == DEBUFFS:
        for sid in choice.split(","):
            ch = REGISTRY["remove_status"](ch, sid=sid).state
    if a.rest:
        ch = REGISTRY[a.rest + "_rest"](ch).state
    if a.shortens and choice:
        st = next(s for s in ch.statuses if s.sid == choice)
        left = st.remaining - a.shortens
        ch = replace(ch, statuses=tuple((replace(s, remaining=left) if left > 0 else ef.deactivate(s)) if s.sid == choice else s
                                        for s in ch.statuses))
    if a.back_actions and ch.in_combat:
        ch = replace(ch, actions_current=min(action_cmds.actions_max(ch), action_cmds.actions_current(ch)
                                             + max(0, ac.formula_of(ch, a.back_actions, n))))
    return ch


def mend(ch, a, iid):
    """The thing of the press repaired (package 89B "Field repair"): its hardness and its HP change by the data."""
    it = next((x for x in ch.items if x.iid == iid), None)
    if it is None:
        return ch
    ch = replace(ch, items=tuple(replace(x, durability=x.durability + int(a.mend.get("hardness", 0)))
                                 if x.iid == iid else x for x in ch.items))
    from wp.model import derived_view as dv
    from wp.model import items as itm
    p, n = dv.picks(ch, it), int(a.mend.get("hp", 0))
    have, most = itm.hp_current(it, p), itm.hp_max(it, p)
    return REGISTRY["set_item_hp"](ch, iid=iid, value=min(most, have + n)).state if n and have < most else ch


def mark_used(ch, sid):
    """A mode that was started once is marked: the free set-up of its options is over (package 89B)."""
    return replace(ch, statuses=tuple(replace(s, tags=s.tags + (USED,)) if s.sid == sid and USED not in s.tags else s
                                      for s in ch.statuses))


def holds(ch, cond):
    from wp.model import formula_vars as fv
    return fv.condition(ch, cond)


def why_not(cond):
    """The refusal of a condition: its own words when there are some ("wears_le:none" = take the armor off)."""
    return "press_needs_no_armor" if cond.startswith("wears_le:") else "press_not_now"


def off(ch, sid):
    """Every running status of that id (also of a chosen thing) is over."""
    on = {s.sid for s in ac.running(ch, sid)}
    return replace(ch, statuses=tuple(ef.deactivate(s) if s.sid in on else s for s in ch.statuses)) if on else ch


def prices(ch, a, fid, info):
    """Both prices of a press, all or nothing (package 87C: a use of the combat and the spirit)."""
    ch = price(ch, a, fid, info)
    return price(ch, replace(a, spend=a.spend_too), fid, info) if a.spend_too else ch


def price(ch, a, fid, info):
    """The price of a press: a charge, a pool, mana, spirit or slots; short of it = refused."""
    from wp.commands import changes
    ref = ac.spend_ref(a)
    if ref:
        r = REGISTRY["spend_charge"](ch, owner_kind="feat", owner_id=ref)
        ch, info["left"] = r.state, r.info.get("left")
    pid, n = ac.spend_pool(a, ch, fid)
    if pid:
        ch = REGISTRY["spend_pool"](ch, pid=pid, n=n).state
    target, n = ac.spend_res(a)
    if target:                                 # package 79b: mana, spirit, slots; refused when short, like a pool
        have = changes.value(ch, target)
        if have is None or have < n:
            raise CommandError("not enough %s: %s of %d" % (target, have, n), "not_enough_resource", values=(n, have or 0))
        ch = changes.apply(ch, target, -n, a.name)
    return ch


def actions_of(ch, a, asked=None):
    """The actions of a press; package 89B: they may grow with the typed number (a mine put far away)."""
    return max(0, ac.formula_of(ch, a.actions_by, int(asked or 0))) if a.actions_by else a.actions


def react(ch, a, info):
    """The reactions of a press in combat: too few = said, never refused."""
    return pay_reactions(ch, a.reactions, info)


def pay_reactions(ch, n, info):
    if not n or not ch.in_combat:
        return ch, info
    from wp.commands import reaction_cmds
    have = reaction_cmds.reactions_current(ch)
    info = dict(info, reactions_spent=n)
    if have < n:
        info = dict(info, warnings=tuple(info.get("warnings", ())) + ((REACTIONS_SHORT, n, have),))
    return (reaction_cmds.spend(ch, min(have, n)) if have > 0 else ch), info


def on_cards(ch, a):
    """The status of the press on every card of an ability (package 89B: "all your dolls")."""
    st = next((s for s in ch.statuses if s.sid == a.add_status), None)
    if st is None:
        return ch
    for c in ch.creatures:
        if c.active and c.link.partition("/")[0] == a.to_cards:
            ch = REGISTRY["creature_add_status"](ch, cid=c.cid, status=st, ticks=st.full_ticks or None).state
    return ch


def asked_pool(ch, a, n, info):
    """The resource the typed number gives back (never above its maximum) or takes (as much as there is)."""
    way, _sep, rest = a.ask_pool.partition(":")
    pid, _sep, formula = rest.partition(":")
    p = next((x for x in ch.pools if x.pid == pid), None)
    if p is None and way == "more":            # package 89B: the status of the press brings it, with its first number
        from wp.model import pool_sources as ps
        ch = ps.sync(ch, ch)
        p = next((x for x in ch.pools if x.pid == pid), None)
        if p is None or p.current:
            return ch                          # its first number is there; package 91: it starts from 0 = the typed one is the first
    if p is None:
        raise CommandError("no pool %r" % (pid,), "not_found", values=("pools", pid))
    amount, have = max(0, ac.formula_of(ch, formula, n)), pv.current(ch, p)
    if way == "pay":                           # package 89B: exactly so much, at least 1, or the press is refused
        amount = max(1, amount)
        if amount > have:
            raise CommandError("not enough %s: need %d, have %d" % (p.name, amount, have), "not_enough_need_have",
                               values=(p.name, amount, have))
        info["took"] = (p.name, amount, have - amount)
        return REGISTRY["spend_pool"](ch, pid=pid, n=amount).state
    if way in ("give", "more"):
        after = REGISTRY["gain_pool"](ch, pid=pid, amount=str(amount))
        info["back"] = (p.name, after.info["gained"])
        return after.state
    took = min(have, amount)
    info["took"] = (p.name, took, have - took)
    ch = REGISTRY["spend_pool"](ch, pid=pid, n=took).state
    if have - took <= 0 and a.needs_status:
        info["over"] = ", ".join(s.name for s in ac.running(ch, a.needs_status))
        ch = off(ch, a.needs_status)
    return ch


def cast_ticks(ch, ticks, circle, info):
    """What is ticked for this one cast: ((feat id, active id), ...); its price is paid with the cast."""
    said = []
    for fid, aid in ticks or ():
        f, a = ac.find(ch, fid, aid)
        if a is None or not a.at_cast:
            raise CommandError("no tick %r" % (fid,), "not_found", values=("actives", "%s/%s" % (fid, aid)))
        t = a.at_cast
        n = ac.formula_of(ch, str(t.get("amount", "0")).replace(CIRCLE, "asked"), int(circle)) if t.get("pool") else 0
        if n:
            ch = REGISTRY["spend_pool"](ch, pid=t["pool"], n=n).state
        if t.get("dc"):
            info["dc_more"] = info.get("dc_more", 0) + int(t["dc"])
        said.append(a.name)
    if said:
        info["with"] = ", ".join(said)
    return ch

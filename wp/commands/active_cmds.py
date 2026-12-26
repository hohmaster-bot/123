"""use_active (package 49, owner D-C3; read side and the field mark: wp/model/actives.py).

use_active(fid, aid): presses the panel button of a class ability active. It does exactly what the active data says,
in this order, as ONE command (one journal line, one undo step):
- spend "feat:<id>": one charge of that ability (spend_charge rules: refused at 0 charges or on cooldown);
  "pool:<id>:<n>": n of that pool (spend_pool rules: refused when short; the Otstupnik secrets);
- drop_status: that status (or "tag:<tag>": every status with the tag) is switched off (the field mark of a
  one-shot school ability, kind (b));
- set_overload N: the overload becomes N (Kontrol' polya: 4; Stabil'naya magiya: 0);
- the field marks drop when the overload is 0 (the school text);
- add_status: that status is switched on for its own duration (the one-shot ability's own effect, kind (b)).
Package 87A2 (commands/press_cmds.py): the press pays its actions, may be for a chosen weapon or word (choice; label = its
word on the screen), gives or takes a resource by the typed number; a press while its charge is held is one more attack.
Nothing else is automated: the conditions the text names (the overload at least twice the max circle, "first round")
stay the player's (the GM polices it; the hover shows the numbers).
"""
from dataclasses import replace

from wp.commands import cast_more, changes
from wp.commands import press_cmds as prc
from wp.commands.action_cmds import pay_press
from wp.commands.base import REGISTRY, CommandError, command, commit
from wp.core import effects as ef
from wp.model import pool_sources as psrc
from wp.model import actives as ac
from wp.model import movement
from wp.model import press
from wp.model import stance_view as stv
from wp.model import throws as th

TAG = "tag:"


def _dropped(s, what):
    """drop_status: a status id, or "tag:<tag>" (every status with the tag: "tag:field_mark" = every school mark)."""
    return what[len(TAG):] in s.tags if what.startswith(TAG) else s.sid == what


OVERLOAD_LOW = "active_overload_low"


@command
def use_active(ch, fid="", aid="", asked=None, choice="", label=""):
    """Package 55 (owner, Dozhd' magii): asked = the enemy-side number the player typed for an active with "ask"
    (None = 0); info "asked" = (base number, asked, total) ("krug N + uyazvimosti"). Negative is refused."""
    f, a = ac.find(ch, fid, aid)
    if a is None:
        raise CommandError("no active %r of %r" % (aid, fid), "not_found", values=("actives", "%s/%s" % (fid, aid)))
    if stv.sleeps(ch, f):                      # package 87C: "Thirst" of the Alazar
        raise CommandError("%s sleeps" % f.title, "ability_asleep", values=(stv.sleeper(ch, f), f.title))
    if not stv.reached(ch, f):                 # package 83 A8: an own ability of a higher level
        raise CommandError("%s works from level %d" % (f.title, f.class_level), "ability_level",
                           values=(f.title, f.class_level))
    new, info = ch, {}
    if a.at_cast:                              # package 87A2: ticked by the window, paid by the cast itself
        raise CommandError("%s goes with a cast" % a.name, "active_at_cast", values=(a.name,))
    if a.lets_out:                             # package 91: the window casts the kept spell (cast_spell, stored)
        st, spid = cast_more.kept(ch, a.lets_out)
        if st is None:
            raise CommandError("nothing is kept", "press_nothing_kept", values=(a.name,))
        r = REGISTRY["cast_spell"](ch, spid=spid, stored=a.lets_out)
        return commit(r.state, "use_active", "%s %s" % (fid, aid), dict(r.info, **{"for": st.name}))
    if a.toggle and ac.running(ch, a.add_status):       # package 89B: the button of a mode switches it off, free
        name = ", ".join(s.name for s in ac.running(ch, a.add_status))
        return commit(prc.off(ch, a.add_status), "use_active", "%s %s off" % (fid, aid), {"off": name})
    if a.needs_cond and not prc.holds(ch, a.needs_cond):
        raise CommandError("%s: %s is not so" % (a.name, a.needs_cond), prc.why_not(a.needs_cond), values=(a.name,))
    if a.needs_status and not ac.running(ch, a.needs_status):
        name = next((s.name for s in ch.statuses if s.sid == a.needs_status), a.needs_status)
        raise CommandError("%s is not on" % name, "status_not_active", values=(name,))
    key = "active:%s/%s" % (fid, aid)
    if a.per_round and ch.in_combat:           # package 88: "once a round"
        most = max(1, ac.formula_of(ch, a.per_round, 0))
        if movement.uses(ch, key) >= most:
            raise CommandError("%s: %d a round" % (a.name, most), "press_per_round", values=(a.name, most))
    if ac.again(ch, a):                        # the charge is held: one more attack with it, nothing is paid for it
        info["again"] = 1
        new, info = pay_press(new, press.attack(ch), info)
        new, info = th.after(new, a.throw.get("hit", ""), a.counts_attack, info)
        return commit(new, "use_active", "%s %s again" % (fid, aid), info)
    if a.choose == prc.HIT and not choice:     # package 87C: the window asks which one; it is taken back by the Session
        raise CommandError("%s needs a damage of this round" % a.name, "press_no_hit", values=(a.name,))
    choice, name = prc.picked(ch, a, choice, info)
    amount = ac.formula_of(ch, a.status_amount, 0) if a.status_amount else 0      # before the price
    if getattr(a, "ask", ""):
        n = int(asked or 0)
        if n < 0:
            raise CommandError("the typed number cannot be negative", "out_of_range", values=(n, 0, None), min=0)
        base = ac.asked_base(ch, a)
        value = int(base[1]) if base is not None else 0
        info["asked"] = (value, n, ac.asked_total(ch, a, value, n))
    if a.min_overload:                         # package 54 (Q366): the overload condition warns, never blocks
        from wp.model import class_view as cv
        need = cv.formula_value(ch, a.min_overload)
        if int(ch.overload) < need:
            info["warnings"] = tuple(info.get("warnings", ())) + (OVERLOAD_LOW,)
            info["overload_needed"] = need
    new = prc.prices(new, a, fid, info)
    if a.drop_status:
        new = replace(new, statuses=tuple(ef.deactivate(s) if s.active and _dropped(s, a.drop_status) else s
                                          for s in new.statuses))
    if a.set_overload >= 0:
        new = replace(new, overload=int(a.set_overload))
        info["overload"] = new.overload
    new = ac.drop_marks(new)
    if a.to_cards:
        new = prc.on_cards(new, a)
    elif a.add_status and not (a.unless_status and ac.running(ch, a.unless_status)):
        new = prc.put_on(new, a, choice, label or name, amount)
        new = prc.mark_used(new, a.add_status) if a.toggle else new
        new = psrc.anew(new, "status", a.add_status) if a.drop_status else new
    if a.ask_pool:
        new = prc.asked_pool(new, a, int(asked or 0), info)
    if a.summons:                              # package 89A A7: the card of the ability comes
        from wp.commands import summon_cmds
        new, called = summon_cmds.of_ability(new, f, a.summons, label or name if a.choose == prc.NAME or a.choose.startswith(prc.THING) else "",
                                            asked if a.ask else None, choice if a.choose.startswith(prc.THING) else "")
        info["called"] = called.cid
    if a.mend:
        new = prc.mend(new, a, choice)
    new = prc.given(new, a, int(asked or 0), choice, info)
    if choice:
        info["for"] = label or name
    if a.moves or f.moves:                     # package 87A M3; once, also when its status was switched on above
        new = replace(new, moves_round=ch.moves_round)
        new = movement.moved(new)
        info["moved"] = 1
    if a.per_round:
        new = movement.used(new, key)
    pid, _sep, more = a.once_pool.partition(":")
    if pid and new.in_combat and any(p.pid == pid for p in new.pools) and not movement.in_combat(new, "once:" + pid):
        r = REGISTRY["gain_pool"](movement.used(new, "once:" + pid), pid=pid, amount=str(ac.formula_of(new, more, 0)))
        new = r.state
        info["back"] = (next(p.name for p in new.pools if p.pid == pid), r.info["gained"])
    save = th.save_of(ch, a)
    if save is not None:
        info["dc"] = save[1]                   # package 87B: the save stands in the line of the log
    new, info = pay_press(new, prc.actions_of(ch, a, asked), info)
    new, info = prc.react(new, a, info)
    new, info = th.after(new, a.throw.get("hit", ""), a.counts_attack, info)
    return commit(new, "use_active", "%s %s" % (fid, aid), info)

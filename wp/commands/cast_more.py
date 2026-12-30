"""What goes with a cast beside its own price (moved out of combat_cmds in package 91): another cost, the statuses on the
caster, and what the ticks of the abilities do to the price and to the spell (ClassActive.at_cast, all of it data):
  "cheaper": {"mana": 1, "balance": 1} taken off the price, "least" = never below this by it; "hp" = a formula ("2 * circle"): HP are paid
  instead of the mana; "balance" = a formula, lost on top of the price; "store" = the id of the status that keeps the spell:
  it is cast into a thing now and let out later for one action, free."""
import json
from dataclasses import replace

from wp.commands import changes, press_cmds
from wp.commands.base import REGISTRY, CommandError, command, commit
from wp.core import effects as ef
from wp.core import magic as mg
from wp.model import actives as ac
from wp.model import cast_time, press
from wp.rules_data import rules as rd

CHEAPER = ("mana", "balance", "overload")
BROKEN = "cast_broken"                 # the warning: a cast of one round was begun over another one
KEPT = "spell:"                        # Status.source_ref of the status that keeps a spell: "spell:<spid>"


def let_out_actions(ch):
    return rd.const("magic.let_out_actions", ch)


def longer(ch, sp, stored="", cast_actions=None, actions=None):
    """The cast goes on into the next round (package 99): its casting time is one round and nobody typed another number."""
    return bool(ch.in_combat and not stored and cast_actions is None and actions is None and cast_time.spell(sp).now)


def begin(ch, sp, info, price, calls, waits=None):
    """The first part of a cast of one round; what is left stands in Character.casting until the next round begins."""
    from wp.commands.action_cmds import actions_current, pay_press
    if ch.casting:
        info = dict(info, warnings=tuple(info.get("warnings", ())) + ((BROKEN, ch.casting["name"]),))
    now = min(price.now, actions_current(ch))
    ch, info = pay_press(ch, now, info)
    casting = {"spid": sp.spid, "name": sp.name, "left": price.actions - now, "calls": json.dumps(calls) if calls else "", "mine": json.dumps(waits, default=dict) if waits else ""}
    return go_on(replace(ch, casting=casting), info) if casting["left"] <= 0 else (replace(ch, casting=casting), info)


def go_on(ch, info=None):
    """(the character, what is said) at the start of a round: the actions that are left are paid at once; paid in full = the cast is
    finished and its creatures come."""
    from wp.commands.action_cmds import actions_current, pay_press
    info = dict(info or {})
    if not ch.casting or not ch.in_combat:
        return ch, info
    now = min(int(ch.casting["left"]), actions_current(ch))
    left = int(ch.casting["left"]) - now
    ch = pay_press(ch, now)[0]
    if left > 0:
        return replace(ch, casting=dict(ch.casting, left=left)), info
    done, ch = ch.casting, replace(ch, casting={})
    info["cast_done"] = done["name"]
    if done["calls"]:
        ch, names = call(ch, json.loads(done["calls"]))
        info["cast_calls"] = ", ".join(names)
    if done.get("mine"):                       # what the hero cast on himself begins now (package 102, C1)
        mine = json.loads(done["mine"])
        ch, names, _warnings = on_self(ch, done["spid"], mine["rows"], mine["ticks"], mine["end"])
        info["cast_self"] = ", ".join(names)
    return ch, info


@command
def stop_cast(ch):
    """The player breaks off a cast of one round: what was paid stays paid, nothing comes."""
    if not ch.casting:
        raise CommandError("nothing is being cast", "nothing_cast")
    return commit(replace(ch, casting={}), "stop_cast", "cast of %s broken off" % ch.casting["name"], {"name": ch.casting["name"]})


def pay_time(ch, sp, info, stored="", cast_actions=None, actions=None, calls=None, waits=None):
    """What a cast spends of the round (queue task 40; model/cast_time.py): its actions, or a reaction, or nothing and it is said."""
    from wp.commands.action_cmds import pay_press
    if stored:
        return pay_press(ch, let_out_actions(ch), info)
    if actions is not None or cast_actions is not None:
        return pay_press(ch, press.of(sp, cast_actions) if actions is None else int(actions), info)
    price = cast_time.spell(sp)
    if longer(ch, sp):
        return begin(ch, sp, info, price, calls, waits)
    ch, info = pay_press(ch, price.actions, info)
    ch, info = press_cmds.pay_reactions(ch, price.reactions, info)
    if ch.in_combat and cast_time.said(price):
        info = dict(info, warnings=tuple(info.get("warnings", ())) + cast_time.said(price))
    return ch, info


def _ticks(ch, ticks):
    return tuple(a.at_cast for fid, aid in ticks or () for _f, a in (ac.find(ch, fid, aid),) if a is not None)


def number(ch, text, circle):
    return max(0, ac.formula_of(ch, str(text or "0").replace(press_cmds.CIRCLE, "asked"), int(circle)))


def cost_of(ch, ticks, circle, cost):
    """The price of the cast with its ticks."""
    for t in _ticks(ch, ticks):
        least = int(t.get("least", 0))
        cost = replace(cost, **{k: max(min(getattr(cost, k), least), getattr(cost, k) - int(n))
                                for k, n in dict(t.get("cheaper", {})).items() if k in CHEAPER})
        if t.get("hp"):
            cost = replace(cost, mana=0, slot_circle=None)
        if t.get("balance"):
            cost = replace(cost, balance=cost.balance + number(ch, t["balance"], circle))
    return cost


def kept(ch, sid):
    """(the status that keeps a spell, the id of the spell); (None, "") = nothing is kept."""
    st = next((s for s in ch.statuses if s.sid == sid and s.active and s.source_ref.startswith(KEPT)), None)
    return (st, st.source_ref[len(KEPT):]) if st is not None else (None, "")


def free(ch, sid, spid):
    if kept(ch, sid)[1] != spid:
        raise CommandError("nothing is kept in %s" % sid, "status_not_active", values=(sid,))
    return mg.CastCost(0, 0, None, 0)


def after(ch, ticks, circle, sp, info, stored=""):
    """The HP that were paid; the spell kept in a thing, or the thing empty again."""
    if stored:
        return press_cmds.off(ch, stored)
    for t in _ticks(ch, ticks):
        if t.get("hp"):
            n = number(ch, t["hp"], circle)
            ch = changes.apply(ch, "hp", -n)
            info["hp_paid"] = n
        if t.get("store") and sp is not None:
            st = next((s for s in ch.statuses if s.sid == t["store"]), None)
            if st is not None:
                name = "%s: %s" % (st.name.partition(":")[0], sp.name)
                ch = replace(ch, statuses=tuple(replace(ef.deactivate(s), name=name, source_ref=KEPT + sp.spid) if s.sid == st.sid else s
                                                for s in ch.statuses))
                ch = REGISTRY["activate_status"](ch, sid=st.sid).state
                info["kept"] = sp.name
    return ch


def pay_other(ch, spid, spend):
    """Package 80: (the character, what was spent) of a spell with its own cost: its charges or a resource; short = the
    whole cast is refused."""
    if spend == "charges":
        return REGISTRY["spend_charge"](ch, owner_kind="spell", owner_id=spid).state, ("charges", "", 1)
    kind, pid, n = spend.split(":")
    if kind == "grant":
        pid = next((p.pid for p in ch.pools if p.source == "spell:%s:%s" % (spid, pid)), pid)
    name = next((p.name for p in ch.pools if p.pid == pid), pid)
    return REGISTRY["spend_pool"](ch, pid=pid, n=int(n)).state, ("pool", name, int(n))


def on_creatures(ch, spid, cids, rows):
    """The same statuses on the creatures of the hero (package 95 N3): one cast, one price. (the hero, their names, the warnings)."""
    from wp.commands.status_cmds import spell_status_made
    from wp.commands.summon_cmds import _find
    names, warnings = [], ()
    for cid in cids:
        name = _find(ch, cid).name
        for row in rows:
            try:
                _sp, _row, st, _n, ticks = spell_status_made(ch, spid, row)
                ch = REGISTRY["creature_add_status"](ch, cid=cid, status=st, ticks=ticks).state
            except CommandError:
                warnings = ("spell_status_not_started",)
        names.append(name)
    return ch, names, warnings


def call(ch, calls):
    """The creatures a cast calls (package 95): {"entry", "count", "rounds" (0 = until ended)}; with the cast one record and one undo."""
    names = []
    for _n in range(int(calls.get("count", 1))):
        entry = dict(calls["entry"], rounds=int(calls.get("rounds", 0)))
        r = REGISTRY["summon_from_template"](ch, entry=entry)
        ch = r.state
        names.append(entry["name"])
    return ch, names


def on_self(ch, spid, rows, ticks, end):
    """(the character, the names of the statuses on it now, the warnings) of the statuses a cast starts."""
    names, warnings = [], ()
    for row in rows:
        try:
            if isinstance(row, dict):
                r = REGISTRY["apply_status"](ch, entry=row.get("entry"), source=str(row.get("source") or ""),
                                             ticks=ticks, end=end)
            else:
                r = REGISTRY["spell_status"](ch, spid=spid, index=row, ticks=ticks, end=end)
        except CommandError as e:
            if e.reason != "status_already_active":      # it runs until ended: nothing to change
                warnings = ("spell_status_not_started",)
                continue
            names.append(str(e.params["values"][0]))
            continue
        ch = r.state
        names.append(next(s.name for s in ch.statuses if s.sid == r.info["sid"]))
    return ch, names, warnings

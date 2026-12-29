"""The switches of the damage (package 87A M6 / M6c; RULES/combat.md "Damage as a throw of its own").

A switch is a status of the sheet with `strike` (a mapping, all parts may be left out):
  max, double        every damage die at its maximum / the whole damage x2 (first the maximum with all bonuses, then x2)
  as_type            the own damage of the attack is of this type (package 87D N6)
  dice, flat, type   an add-on: more dice, a number, its damage type
  dice_count, dice_size      the dice as two formulas ("pool:x / 2" of "at(moves + 1, 4, 6)"); flat and hit may be formulas too
  addon              package 88: said as "extra damage", its owner in the hover; shown grey with the reason when it does nothing
  not_free           an add-on that does not work with free attacks
  one_of             of the switches with the same word only the largest counts
  btype              package 88: a typed bonus: only what is above the one of this type that acts already is added
  covered_by         the id of a status that gives the same already: while it is on, nothing is added
  hit                a number to the attack as well (package 87B: a favoured enemy)
  flat_by            queue task 60: {"two": ..., "light": ...} the number in the place of `flat` with a weapon in both hands / with a light
                     one, the other hand
  turn_actions       queue task 65: the actions it takes to switch it on in a combat
  confirm            queue task 65: a number to the confirmation of a crit
  triple_names       queue task 65: x3 in the place of x2 with a weapon that has one of these words in its name (a lance)
  action_back, morale, give_status, give_pool + give_amount      what the owner gets by the throw
  cost_balance, cost_spirit, cost_mana, cost_pool + cost_pool_amount      its price; its uses = the charges of the status
  kinds (melee / ranged / thrown), groups, weapon_kinds, maneuvers       the attacks it fits; left out = every one
  condition          a condition of formula_vars; not met = it does nothing now
  text               said beside the throw
  kind_of            package 94B: the kinds of one attack ("sneak"): one switch and a strip of its kinds on the screen, one at a time; the
                     statuses are named "<attack>: <kind>"
On = the next damage that it fits has it. One with a price or with uses pays when the damage is thrown and goes off; a free
one stays on. It is one state: the tick under the attack, the quick panel and the list of statuses show the same."""
from dataclasses import replace
from typing import NamedTuple, Tuple

from wp.core import effects as ef
from wp.core import weapons as wpn
from wp.model import formulas as fx
from wp.model import formula_vars as fv
from wp.model import pool_view as pv

COSTS = ("balance", "spirit", "mana")
KIND, WEAPON, TECHNIQUE, CONDITION, CHARGES, SHORT = "kind", "weapon", "technique", "condition", "charges", "short"
FREE = "free"
FORMULAS = ("flat", "hit", "confirm")


class Target(NamedTuple):
    """The attack a switch is asked about."""
    kind: str = "melee"
    group: str = ""
    wkind: str = ""
    maneuver: str = ""
    free: bool = False                 # an attack out of turn (package 88)
    grip: str = ""                     # queue task 60: "two" / "light"; "" = one hand
    called: str = ""                   # queue task 65: the name of the weapon


class Price(NamedTuple):
    kind: str                          # balance / spirit / mana / pool
    need: int
    have: int
    name: str = ""
    ref: str = ""


def solved(ch, st):
    """The switch with its formulas as numbers of the character ch (package 88): the moment of the attack."""
    d, now = st.strike, {}
    for key in FORMULAS:
        if isinstance(d.get(key), str):
            now[key] = fx.safe_value(d[key], ch)
    if d.get("flat_by"):
        now["flat_by"] = {grip: fx.safe_value(v, ch) if isinstance(v, str) else int(v) for grip, v in d["flat_by"].items()}
    if d.get("btype"):
        from wp.core import bonuses as bo
        from wp.model import derived_view as dv
        have = {key: bo.by_type(dv.all_bonuses(ch), target).get(d["btype"], 0) for key, target in (("flat", bo.DAMAGE), ("hit", bo.ATTACK))}
        now.update({key: max(0, int(now.get(key, d.get(key) or 0)) - have[key]) for key in have if d.get(key)})
    if d.get("dice_size"):
        count, size = fx.safe_value(d.get("dice_count", 1), ch), fx.safe_value(d["dice_size"], ch)
        now["dice"] = "%dd%d" % (count, size) if count > 0 and size > 0 else ""
    return replace(st, strike=dict(d, **now)) if now else st


def switches(ch, then=None):
    """Every switch of the sheet; its formulas are read at the moment `then` (left out = now)."""
    return tuple(_whose(ch, solved(then or ch, s)) for s in ch.statuses if s.strike)


def held(st, target):
    """The switch as it is with the grip and the weapon of this attack (Power Attack: 3 with both hands, 1 with a light weapon)."""
    if any(w in target.called.casefold() for w in words(st, "triple_names")):
        st = replace(st, strike=dict(st.strike, triple=True))
    by = st.strike.get("flat_by") or {}
    return replace(st, strike=dict(st.strike, flat=by[target.grip])) if target.grip in by else st


def _whose(ch, st):
    """Package 93: a switch called like a technique of the sheet says whose it is: the word `owner` of its data, else its class."""
    if not any(m.name == st.name and _awake(ch, m) for m in ch.maneuvers):
        return st
    of_class = ch.class_info.name if ch.class_info is not None and st.source == "class:" + ch.class_id else ""
    owner = str(st.strike.get("owner") or of_class)
    return replace(st, name="%s (%s)" % (st.name, owner)) if owner else st


def _awake(ch, m):
    from wp.model import mastery as mst
    from wp.model.maneuver_records import of_rules
    e = mst.node(ch, m.mid.rpartition(".")[0])
    return of_rules(ch, m.module) and (e is None or e.works_in(ch))


def technique_name(ch, m):
    """The other side of _whose: the technique says its group."""
    if not any(s.strike and s.name == m.name for s in ch.statuses):
        return m.name
    from wp.model import mastery as mst
    e = mst.node(ch, m.mid.rpartition(".")[0])
    return "%s (%s)" % (m.name, e.title) if e is not None and e.title else m.name


def on(ch):
    return tuple(s for s in switches(ch) if ef.is_effective(s))


def number(st, key):
    return int(st.strike.get(key) or 0)


def words(st, key) -> Tuple[str, ...]:
    got = st.strike.get(key) or ()
    return (got,) if isinstance(got, str) else tuple(str(x) for x in got)


def adds(st):
    """An add-on: it brings more dice or a number (the outer ring of the wheel)."""
    return bool(st.strike.get("dice") or st.strike.get("flat") or st.strike.get("hit") or st.strike.get("confirm") or addon(st))


def addon(st):
    """Package 88: extra damage of a class, a feat, an item: one word for all of them, also seen while it does nothing."""
    return bool(st.strike.get("addon"))


def changes_damage(st):
    return bool(adds(st) or st.strike.get("max") or st.strike.get("double") or st.strike.get("as_type")
                or st.strike.get("text"))


def _pool(ch, ref):
    return next((p for p in ch.pools if p.pid == ref), None) or next((p for p in ch.pools if p.name == ref), None)


def prices(ch, chosen):
    """The common price of the chosen switches: one Price a resource."""
    out = []
    for kind in COSTS:
        need = sum(number(s, "cost_" + kind) for s in chosen)
        if need > 0:
            have = {"balance": ch.balance_current, "spirit": ch.spirit_current, "mana": ch.mana.current}[kind]
            out.append(Price(kind, need, int(have)))
    pools = {}
    for s in chosen:
        if s.strike.get("cost_pool") and number(s, "cost_pool_amount") > 0:
            ref = str(s.strike["cost_pool"])
            pools[ref] = pools.get(ref, 0) + number(s, "cost_pool_amount")
    for ref, need in pools.items():
        p = _pool(ch, ref)
        out.append(Price("pool", need, int(pv.current(ch, p)) if p is not None else 0, p.name if p is not None else ref,
                         p.pid if p is not None else ""))
    return tuple(out)


def to_hit(ch, target):
    """((name, number), ...) the switches that are on add to an attack of now (package 87B)."""
    return tuple((s.name, number(s, "hit")) for s in chosen(ch, ch, target) if number(s, "hit"))


def pays(st):
    """It goes off after one throw: it has a price or a number of uses."""
    return bool(st.charges is not None or any(number(st, "cost_" + k) for k in COSTS)
                or st.strike.get("cost_pool") and number(st, "cost_pool_amount"))


def gives(st):
    return bool(number(st, "action_back") or number(st, "morale") or st.strike.get("give_status")
                or number(st, "give_amount"))


def unfit(ch, st, target):
    """"" = it fits this attack; else kind / weapon / technique / free (never with this attack)."""
    if target.free and st.strike.get("not_free"):
        return FREE
    if words(st, "kinds") and target.kind not in words(st, "kinds"):
        return KIND
    if words(st, "maneuvers") and target.maneuver not in words(st, "maneuvers"):
        return TECHNIQUE
    if words(st, "weapon_kinds") and target.wkind not in words(st, "weapon_kinds"):
        return WEAPON
    groups = words(st, "groups")
    if groups and target.group not in groups:
        catalog = ch.weapon_catalog()
        above = wpn.ancestors(catalog, target.group) if target.group in catalog else ()
        if not any(g in above for g in groups):
            return WEAPON
    return ""


def grey(now, then, st):
    """Why it does nothing now ("" = it works): its condition is read at the moment of the attack (then), its uses and its
    price now."""
    cid = str(st.strike.get("condition") or "")
    if cid and not fv.condition(then, cid):
        return CONDITION
    if st.charges is not None and st.charges.current < 1:
        return CHARGES
    if any(p.have < p.need for p in prices(now, (st,))):
        return SHORT
    return ""


def chosen(now, then, target, extra=()):
    """The switches the damage of this attack takes: the ones that are on (and `extra` ids), fit and work."""
    got = [held(s, target) for s in switches(now, then) if (ef.is_effective(s) or s.sid in extra)
           and not unfit(then, s, target) and not grey(now, then, s) and not covered(now, s)]
    best = {}
    for s in got:
        key = s.strike.get("one_of")
        if key and (key not in best or weight(s) > weight(best[key])):
            best[key] = s
    return tuple(s for s in got if not s.strike.get("one_of") or best[s.strike["one_of"]] is s)


def weight(st):
    return number(st, "hit") + number(st, "flat")


def covered(ch, st):
    """Another status gives the same now: the add-on is there already, it is not counted a second time."""
    sid = st.strike.get("covered_by")
    return bool(sid) and any(s.sid == sid and ef.is_effective(s) for s in ch.statuses)

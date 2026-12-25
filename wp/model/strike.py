"""The switches of the damage (package 87A M6 / M6c; RULES/combat.md "Damage as a throw of its own").

A switch is a status of the sheet with `strike` (a mapping, all parts may be left out):
  max, double        every damage die at its maximum / the whole damage x2 (first the maximum with all bonuses, then x2)
  as_type            the own damage of the attack is of this type (package 87D N6)
  dice, flat, type   an add-on: more dice, a number, its damage type
  hit                a number to the attack as well (package 87B: a favoured enemy)
  action_back, morale, give_status, give_pool + give_amount      what the owner gets by the throw
  cost_balance, cost_spirit, cost_mana, cost_pool + cost_pool_amount      its price; its uses = the charges of the status
  kinds (melee / ranged / thrown), groups, weapon_kinds, maneuvers       the attacks it fits; left out = every one
  condition          a condition of formula_vars; not met = it does nothing now
  text               said beside the throw
On = the next damage that it fits has it. One with a price or with uses pays when the damage is thrown and goes off; a free
one stays on. It is one state: the tick under the attack, the quick panel and the list of statuses show the same."""
from typing import NamedTuple, Tuple

from wp.core import effects as ef
from wp.core import weapons as wpn
from wp.model import formula_vars as fv
from wp.model import pool_view as pv

COSTS = ("balance", "spirit", "mana")
KIND, WEAPON, TECHNIQUE, CONDITION, CHARGES, SHORT = "kind", "weapon", "technique", "condition", "charges", "short"


class Target(NamedTuple):
    """The attack a switch is asked about."""
    kind: str = "melee"
    group: str = ""
    wkind: str = ""
    maneuver: str = ""


class Price(NamedTuple):
    kind: str                          # balance / spirit / mana / pool
    need: int
    have: int
    name: str = ""
    ref: str = ""


def switches(ch):
    return tuple(s for s in ch.statuses if s.strike)


def on(ch):
    return tuple(s for s in switches(ch) if ef.is_effective(s))


def number(st, key):
    return int(st.strike.get(key) or 0)


def words(st, key) -> Tuple[str, ...]:
    got = st.strike.get(key) or ()
    return (got,) if isinstance(got, str) else tuple(str(x) for x in got)


def adds(st):
    """An add-on: it brings more dice or a number (the outer ring of the wheel)."""
    return bool(st.strike.get("dice") or st.strike.get("flat") or st.strike.get("hit"))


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
    return tuple((s.name, number(s, "hit")) for s in on(ch) if number(s, "hit") and s in chosen(ch, ch, target))


def pays(st):
    """It goes off after one throw: it has a price or a number of uses."""
    return bool(st.charges is not None or any(number(st, "cost_" + k) for k in COSTS)
                or st.strike.get("cost_pool") and number(st, "cost_pool_amount"))


def gives(st):
    return bool(number(st, "action_back") or number(st, "morale") or st.strike.get("give_status")
                or number(st, "give_amount"))


def unfit(ch, st, target):
    """"" = it fits this attack; else kind / weapon / technique (never with this attack)."""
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
    return tuple(s for s in switches(now) if (ef.is_effective(s) or s.sid in extra)
                 and not unfit(then, s, target) and not grey(now, then, s))

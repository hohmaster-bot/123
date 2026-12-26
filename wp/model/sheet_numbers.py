"""Sheet numbers with effect targets (package 16 A2) and the base contents (gear.md "Base", package 16 G7).
Split out of derived_view (module size); derived_view re-exports these names."""
from wp.core import effects as ef
from wp.core.damage import Pool
from wp.model import items as itm
from wp.model import sheet_targets as stg
from wp.model.derived_view import works
from wp.rules_data import rules as rd



def mana_max(ch):
    from wp.model import classes as klass      # package 51 (Q380): the class mana is a number of the class record
    return max(0, ch.mana.max + klass.mana(ch) + stg.value(ch, "mana_max"))


def mana_pool(ch):
    """Mana with the effect "mana_max"; the stored Pool keeps the base max (bridge writes back the current only)."""
    return Pool(ch.mana.current, mana_max(ch))


def slot_pool(ch, circle):
    """The typed pool of the circle wins; else the table of a class ability (package 93: the max is derived, only
    what is spent is stored). Godbound: no slots shown or paid (stored ones kept, pkg 47)."""
    from wp.model import classes as klass, rule_set
    if rule_set.slots_forbidden(ch):
        return None
    p, more = ch.slots.get(circle), stg.value(ch, stg.SLOTS + str(circle))
    if p is not None:
        return Pool(p.current, max(0, p.max + more))
    top = klass.table_slots(ch).get(circle)
    if top is None:
        return None
    top = max(0, top + more)
    return Pool(max(0, top - ch.slots_spent.get(circle, 0)), top)


def slot_pools(ch):
    from wp.model import classes as klass, rule_set
    if rule_set.slots_forbidden(ch):
        return {}
    return {c: slot_pool(ch, c) for c in sorted(set(ch.slots) | set(klass.table_slots(ch)))}


def reactions(ch):
    return max(0, ch.reactions + stg.value(ch, "reactions"))


def reaction_penalty(ch):
    """The reactions the statuses take away now (package 81 C3). A SPENT reaction is counted against the maximum
    without them: it stays spent while they hang and after they go."""
    from wp.model.derived_view import context
    ctx = context(ch)
    own = -sum(min(0, e.resolve(ctx)) for s in ch.statuses if ef.is_effective(s) and s.kind != ef.TIMER
               for e in ef.effects_of(s) if e.target == "reactions")
    return max(0, ch.reactions + stg.value(ch, "reactions") + own) - reactions(ch)


def base_slots(ch):
    """Base slots: bought / start slots + whole base points of attention option 4 (tenths kept) + effects."""
    return max(0, ch.base_slots + ch.base_points_tenths // rd.const("training.tenths_per_point", ch) + stg.value(ch, "base_slots"))


def comfort_rate_bonus(ch):
    return stg.value(ch, "comfort_rate_bonus")


# ---------------------------------------------------------- base contents (gear.md "Base", package 16 G7)

def at_base(ch):
    """Items left at the base (not carried, not worn, not held) that still work: their acting tab gives its effects
    ("Strong" +2 Str, gear.md)."""
    return [it for it in ch.items if itm.at_base(it) and works(ch, it) and not itm.spent(it)]


def base_buffs(ch):
    """Items at the base that give their bonuses there (package 44, Q117; package 70 A): only the immaterial ones
    (items.immaterial), while their quantity lasts; every other item is only stored at the base and gives nothing."""
    from wp.model import tower                 # package 86: an unfinished bonus, or away from the tower: nothing
    return [it for it in at_base(ch) if itm.immaterial(it) and not tower.off(ch, it)]


def base_used(ch):
    """Base slots taken: Item.base_slot_cost of every item at the base; grey items (spent, destroyed) take 0."""
    return sum(max(0, it.base_slot_cost) for it in ch.items
               if itm.at_base(it) and not itm.spent(it) and not it.destroyed)


def base_view(ch):
    """(used, max, over): over the limit is shown red, never refused (gear.md)."""
    used, mx = base_used(ch), base_slots(ch)
    return used, mx, used > mx

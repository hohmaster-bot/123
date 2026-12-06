"""Resource pool values on read (RULES/resources.md "Resource pools"). Computed on read (D6).

max_of: the pool's max (a number, or a formula string evaluated on the current sheet, package 14 C).
current: the stored current as it is, never below 0; above the max it is shown as is (resources.md "Over max",
package 16 A6: no clamp).
Package 45: a COUNTER is a pool whose max is "" (echo points, wave / harvest charges ...): it has no max; its max
reads as its current (never over max, rests leave it as it is).
"""
from wp.model import formulas as fx


def counter(pool):
    return isinstance(pool.max, str) and not pool.max.strip()


def max_of(ch, pool):
    """Pool max on read; a bad formula never raises here (it counts as 0, see formulas.safe_value)."""
    from wp.model import sheet_targets as stg
    if counter(pool):
        return current(ch, pool)
    return max(0, fx.safe_value(pool.max, ch) + stg.value(ch, stg.POOL_MAX + pool.pid))


def current(ch, pool):
    return max(0, pool.current)

"""Special attacks (package 83 C; RULES/combat.md "Special attacks"). A maneuver record with `special` (Special). Pure
functions on the character, computed on read (D6): what it is made with, the numbers of one weapon, the price and why
it cannot be paid. The press is wp/commands/special_cmds.py, the roll text wp/app/roll_text.py.

Damage modes: "" the weapon's; "plus" the weapon's and more dice; "own" only the own dice + the number of the record +
the general damage bonuses of statuses and feats (no Str - a tick adds it -, no enchantment, no mastery, no morale, no
pain: assumption); "none". die_steps makes the weapon dice N steps higher (constant special.die_next)."""
from dataclasses import replace
from typing import NamedTuple

from wp.core import bonuses as bo
from wp.core import formula as cf
from wp.model import attack_view as av
from wp.model import counted
from wp.model import damage_parts as dp
from wp.model import derived_view as dv
from wp.model import feat_marks as fm
from wp.model import formulas as fx
from wp.model import mastery as mst
from wp.model import movement
from wp.model import natural
from wp.model import pool_view as pv
from wp.model import records as rec
from wp.model.maneuver_records import Special
from wp.rules_data import rules as rd

ATTACK, CMB, NO_ROLL = "", "cmb", "none"
WEAPON, PLUS, OWN, NONE = "", "plus", "own", "none"
BY_TAGS, UNARMED, NATURAL, ANY = "", "unarmed", "natural", "any"
PLAIN = Special()
NEEDS_STANCE = "needs_stance"
SHORT = "short_"                       # + what: balance / spirit / mana / reactions / pool / charges
COOLDOWN = "on_cooldown"
CHARGES_NAME = "charges"


class Price(NamedTuple):
    kind: str                          # balance / spirit / mana / reactions / pool / charges
    need: int
    have: int
    name: str = ""                     # the name of the resource
    ref: str = ""                      # the pid of the pool


def of(m):
    return m.special if m.special is not None else PLAIN


def style_level(ch, m):
    return mst.level_in_use(ch, m.required_group) if m.required_group else 0


def find_pool(ch, m, ref):
    """A pool of the character by its id, by the grant id of the record's style, by the grant id of any carrier, by name."""
    if not ref:
        return None
    own = "group:%s:%s" % (m.required_group, ref)
    for test in (lambda p: p.source == own, lambda p: p.pid == ref,
                 lambda p: pv.carrier_ref(p) is not None and p.source.endswith(":" + ref), lambda p: p.name == ref):
        got = next((p for p in ch.pools if test(p)), None)
        if got is not None:
            return got
    return None


def prices(ch, m):
    """The whole price but the actions: a tuple of Price; a part of 0 is left out ("all" needs at least 1)."""
    from wp.commands import reaction_cmds
    sp, out = of(m), []

    def part(kind, need, have, name="", ref=""):
        if need > 0:
            out.append(Price(kind, int(need), int(have), name, ref))

    part("balance", max(1, ch.balance_current) if sp.balance_all else m.cost_balance, ch.balance_current)
    part("spirit", m.cost_spirit, ch.spirit_current)
    part("mana", sp.cost_mana, ch.mana.current)
    part("reactions", m.cost_reactions, reaction_cmds.reactions_current(ch))
    if sp.cost_pool and (sp.pool_all or sp.cost_pool_amount):
        pool = find_pool(ch, m, sp.cost_pool)
        have = pv.current(ch, pool) if pool is not None else 0
        part("pool", max(1, have) if sp.pool_all else sp.cost_pool_amount, have,
             pool.name if pool is not None else sp.cost_pool, pool.pid if pool is not None else "")
    if m.usage is not None and m.usage.charges_max > 0:
        part("charges", 1, m.usage.charges_current)
    return tuple(out)


def spent(ch, m):
    """What "spent" means in a formula: what the resource of the price takes; without one, the balance it takes."""
    got = {p.kind: min(p.need, p.have) for p in prices(ch, m)}
    return got.get("pool", got.get("balance", 0))


def stance_needed(ch, m):
    """The stances one of which must be active: its own, else (a style that works only in a stance) any of the style's."""
    sp = of(m)
    if sp.stance:
        return (sp.stance,)
    if sp.stance_free or not m.required_group:
        return ()
    e = next((x for x in ch.weapons if x.gid == m.required_group), None)
    if e is None or not getattr(e, "stance_only", False):
        return ()
    return tuple("%s.%s" % (e.gid, s.fid) for s in e.stances)


def blocked(ch, m):
    """Why it cannot be used now besides the weapon and the level: (stance reasons..., price reasons...)."""
    out = []
    need = stance_needed(ch, m)
    if need and ch.active_stance not in need:
        out.append(NEEDS_STANCE)
    for p in prices(ch, m):
        if p.have < p.need:
            out.append(SHORT + p.kind)
    if m.usage is not None and m.usage.cooldown_current > 0:
        out.append(COOLDOWN)
    return tuple(out)


def natural_records(ch):
    """The natural attacks and the blow without a weapon (package 94B: it is one of them)."""
    from wp.model import records as rec
    return tuple(natural.records(ch)) + tuple(r for r in rec.visible(ch) if r.item == rec.UNARMED or rec.is_unarmed(ch, r.item) and not natural.is_ref(r.item))


def with_natural(m):
    return of(m).with_what == NATURAL or of(m).per_natural


def kind_fits(m, wkind):
    only = of(m).only_kinds
    return not only or wkind in only


# ------------------------------------------------------------------ numbers of one weapon
def formula(ch, m, text, pay=None):
    """A number of a special attack: a formula over the sheet with "style" and "spent"; None when it is no formula."""
    values = dict(fx.variables(ch), style=style_level(ch, m), spent=spent(ch, m) if pay is None else pay)
    try:
        return cf.evaluate(text, values)
    except (cf.FormulaError, TypeError, ValueError):
        return None


def die_kind(ch, record, card=None):
    """Which attack it is for a step of the weapon die alone (size_view.in_scope): natural / melee / ranged / thrown."""
    from wp.model import attack_kind as akd
    from wp.model import natural
    from wp.model.size_view import NATURAL
    if record is None:
        return ""
    if natural.is_ref(record.rid) or rec.is_unarmed(ch, record.item):
        return NATURAL
    return akd.kind(record, card if card is not None else next((x for x in ch.items if x.iid == record.item), None))


def step_die(die, steps, ch=None):
    ladder = rd.const("special.die_next", ch)
    for _n in range(max(0, int(steps))):
        die = ladder.get(die, die)
    return die


def first_free(ch, m, record):
    """Package 87A M7: this press is the first of the technique in the round and is no attack of the series."""
    sp = of(m)
    if not sp.first_free or movement.uses(ch, m.mid):
        return False
    if not sp.first_free_kinds:
        return True
    iid = record.item if record is not None else rec.UNARMED
    return next((x.wkind for x in ch.items if x.iid == iid), iid) in sp.first_free_kinds


def _stepped(m, record):
    """The record with the step of the technique's own."""
    own = of(m).iterative_step
    return replace(record, iterative_step=own) if own and record is not None else record


def penalty(ch, m, record):
    """The iterative penalty of this press: the same for every strike."""
    from wp.model import iterative as itv
    if first_free(ch, m, record):
        return 0
    record = _stepped(m, record)
    if record is not None and m.required_group:
        record = replace(record, group=m.required_group)       # a technique is an attack of its own group
    return 0 if of(m).no_iterative else itv.penalty(ch, record)


def strikes(ch, m, record):
    sp = of(m)
    n = sp.strikes_penalized if sp.strikes_penalized and penalty(ch, m, record) else sp.strikes
    return max(1, min(int(n), int(rd.const("special.max_strikes", ch))))


def extras(ch, m):
    return max(0, min(int(of(m).extra_strikes), int(rd.const("special.max_strikes", ch))))


def view(ch, m, record, extra):
    """The AttackView of the record as this special attack makes it: `extra` = the number and effects of the record."""
    sp = of(m)
    base = replace(ch, iterative_count=0) if sp.no_iterative or first_free(ch, m, record) else ch
    record = _stepped(m, record)
    base = counted.view(base, record.group)
    a = av.attack(base, record, extra)
    item = next((x for x in ch.items if x.iid == record.item), None)
    if item is None:
        item = av._item(ch, record)
    top = int(rd.const("dice.d20_faces", ch))
    if sp.crit_own:
        a = replace(a, crit_range=max(1, min(top, sp.crit_own)))
    elif sp.crit_wider:
        a = replace(a, crit_range=max(1, a.crit_range - sp.crit_wider))
    if sp.die_set and sp.damage_mode in (WEAPON, PLUS):
        a = replace(a, dice=tuple(sp.die_set for _d in a.dice))
    if sp.dice_times > 1 and sp.damage_mode in (WEAPON, PLUS):
        a = replace(a, dice=tuple(times(d, sp.dice_times) for d in a.dice))
    if sp.maneuver:
        from wp.model import standard as std
        a = replace(a, cmb=std.number(base, sp.maneuver, record))
    if sp.die_steps and sp.damage_mode in (WEAPON, PLUS):
        a = replace(a, dice=tuple(step_die(d, sp.die_steps, ch) for d in a.dice))
    if sp.base_dice and sp.damage_mode in (WEAPON, PLUS):
        a = _more_dice(ch, m, record, item, a)
    if sp.damage_mode == NONE:
        return replace(a, damage=0, damage_lines=(), dice=("", ""), extra_dice=(), parts=(), types=())
    if sp.damage_mode == WEAPON:
        return a
    number = formula(ch, m, sp.extra_dice)
    if sp.heals:                               # package 91: "heal 1d4": no bonus of the damage goes with it
        dice, flat = (sp.extra_dice.strip(), 0) if number is None else ("", number)
        return replace(a, damage=flat, damage_lines=(av.Line("special", flat),) if flat else (), dice=(dice, dice), extra_dice=(), parts=(), types=())
    dice, flat = (sp.extra_dice.strip(), 0) if number is None else ("", number)
    if sp.damage_mode == PLUS:
        if dice or flat:
            a = replace(a, parts=a.parts + (dp.Part(dice, flat, sp.damage_type, "", m.mid),))
        return a
    general = [b for b in list(dv.effect_bonuses(ch)) + list(extra) if b.weapon is None]
    lines = [av.Line(btype, value) for btype, value in sorted(bo.by_type(general, bo.DAMAGE).items()) if value]
    if flat:
        lines.append(av.Line("special", flat))
    if sp.add_str:
        lines.append(av.Line("stat:str", av.str_damage(dv.ability_mod(ch, "str"), record.grip)))
    return replace(a, damage=sum(x.value for x in lines), damage_lines=tuple(lines), dice=(dice, dice), extra_dice=(),
                   parts=tuple(dp.of_effects(ch, None, ())), types=(sp.damage_type,) if sp.damage_type else ())


def _more_dice(ch, m, record, item, a):
    """Queue task 65: the base dice N times more (they follow the size) and what a feat gives for each time."""
    from wp.model import sheet_targets as stg
    from wp.model import size_view
    n = of(m).base_dice
    die = size_view.die(ch, *a.dice, die_kind(ch, record, item)) if any(a.dice) else ""
    if die:
        a = replace(a, parts=a.parts + (dp.Part(times(die, n), 0, "", "", m.mid),))
    names = lambda target: tuple(src for src, _v, _n in stg.entries(ch, target))      # noqa: E731
    more, sure = n * stg.value(ch, fm.DICE_DAMAGE), n * stg.value(ch, fm.DICE_CONFIRM)
    if more:
        a = replace(a, damage=a.damage + more, damage_lines=a.damage_lines + (av.Line("bonuses", more, names(fm.DICE_DAMAGE)),))
    if sure:
        a = replace(a, confirm_lines=a.confirm_lines + (av.Line("bonuses", sure, names(fm.DICE_CONFIRM)),))
    return a


def times(dice, n):
    """The dice n times: "1d6" x2 = "2d6" (package 87D N2); what is no dice stays."""
    from wp.core import dice as dc
    if n <= 1 or not dc.valid(dice):
        return dice
    d = dc.parse(dice)
    return "%dd%d%s" % (d.count * n, d.size, "%+d" % (d.bonus * n) if d.bonus else "")


def if_damage(ch, m, view_):
    """The damage under the condition of if_text beside the usual one, as text: "+6", "+1d6" (never added)."""
    sp, out = of(m), []
    if sp.if_dice_times > 1 and view_ is not None:
        from wp.model import size_view
        record = next((r for r in rec.records(ch) if r.rid == view_.record), None)
        out.append(times(size_view.die(ch, *view_.dice, die_kind(ch, record)), sp.if_dice_times - 1) if any(view_.dice) else "")
    flat = sp.if_damage + (formula(ch, m, sp.if_formula) or 0 if sp.if_formula else 0)
    return "".join("+" + x for x in out if x) + ("%+d" % flat if flat else "")


def by_count(ch, m, record):
    """Package 87D N1: the damage by the number of this attack in the round."""
    row = of(m).count_damage
    if not row or not ch.in_combat:
        return 0
    return int(row[min(max(0, ch.iterative_count), len(row) - 1)])


def save_dc(ch, m):
    """(save kind, DC) or None; a broken formula -> DC 0."""
    sp = of(m)
    if not sp.save_kind:
        return None
    n = formula(ch, m, sp.save_dc)
    return sp.save_kind, 0 if n is None else n

"""Attack, damage and parry breakdown per ATTACK RECORD (RULES/combat.md, weapons.md,
defense.md, buffs.md). Computed on read (D6).

A record = weapon + one chosen weapon group + grip + attack stat (wp/model/records.py).
To hit = BAB + attack stat mod + pain penalty + qualification penalty
         + typed bonuses ("drum", stacked by bonuses.py): the chosen group's bonuses
           (mastery "attack +1" as proficiency, statuses scoped to the group), morale,
           the weapon's own tab, other worn items, statuses.
Damage = Str mod by grip + pain penalty + typed bonuses on damage.
Parry  = the chosen group's mastery "parry +1" picks.
Only the CHOSEN group counts: no second group, no parent groups.
Group "Basic/simple": no qualification penalty.
Str by grip: one hand 1x, off-hand 0.5x, two hands 1.5x; positive multiplied and
rounded DOWN, negative applied once. Morale and pain never touch the lucky die or
the crit die. Crit hint (text only): x2 -> +0, x3 -> +4, x4 -> +8.
"""
from dataclasses import dataclass, replace
from functools import lru_cache
from typing import Any, Tuple

from wp.catalog import store as cs
from wp.catalog.feats_catalog import FINESSE, has_flag
from wp.core import bonuses as bo
from wp.core import effects as ef
from wp.core import pain as pn
from wp.core import weapons as wpn
from wp.model import attack_kind as akd
from wp.model import blocks as blk
from wp.model import classes as klass
from wp.model import counted
from wp.model import damage_parts as dp
from wp.model import derived_view as dv
from wp.model import feat_marks as fm
from wp.model import iterative as itv
from wp.model import items as itm
from wp.model import mastery as mst
from wp.model import natural
from wp.model import pick_flags
from wp.model import records as rec
from wp.model import stats_view as stv
from wp.model import weapon_props as wpr
from wp.rules_data import rules as rd

# rule numbers that were inline literals (package 20: data, wp/rules_data/constants.json)
DEFAULT_CRIT_MULT = rd.ref("attack.default_crit_mult")   # crit multiplier without a weapon card
GRIP_FACTOR_DATA = rd.ref("attack.grip_factor")   # Str to damage by grip (numerator, denominator)
CRIT_HINT_DATA = rd.ref("attack.crit_hint")   # house-rule crit confirmation hint by multiplier (tooltip only)

UNARMED = rec.UNARMED
ONE = "one"
OFF = "off"
TWO = "two"
GRIPS = (ONE, OFF, TWO)
DEFAULT_STAT = "str"


@dataclass(frozen=True)
class Line:
    label: str
    value: int
    sources: Tuple[str, ...] = ()


@dataclass(frozen=True)
class AttackView:
    record: str                        # record id
    weapon: str                        # item iid, or UNARMED
    group: str
    stat: str
    to_hit: int
    to_hit_lines: Tuple[Line, ...]
    damage: int
    damage_lines: Tuple[Line, ...]
    parry: int
    parry_lines: Tuple[Line, ...]
    crit_hint: str = ""
    dice: Tuple[str, str] = ("", "")   # damage dice (small, medium) of the row used
    item_state: str = "ok"             # items.py: ok / broken / not_working / destroyed
    lucky: int = 20                    # lucky attack threshold (mastery picks, enchantment, lucky effects)
    crit_range: int = 20               # lowest d20 that threatens a crit (base, keen, picks, feats)
    crit_mult: int = 2                 # weapon multiplier + effects "crit_mult" (package 16 A2)
    extra_dice: Tuple[Tuple[str, str], ...] = ()   # (dice, note) from the weapon's effects, e.g. ("1d6", "fire")
    parts: Tuple[Any, ...] = ()        # package 73: damage_parts.Part of every source, shown after the own damage
    types: Tuple[str, ...] = ()        # package 73: the damage types of the own dice
    cmb: int = 0                       # CMB with this record: sheet CMB + the record group's mastery attack (Q58)
    available: bool = True             # all weapons it needs are in the hands (records.attack_available)
    missing: Tuple[str, ...] = ()      # item ids that must be taken in hand
    in_hands: Tuple[str, ...] = ()     # item ids now in the hands
    drops_shield_ac: bool = False      # attacking with a shield: no shield bonus to AC until the next turn
    iterative: int = 0                 # iterative penalty of the next attack (its own to-hit line, package 16 C)
    hand: str = ""                     # the hand holding its weapon: left / right / both / "" (package 24 A3)
    main_hand: str = "right"           # the record's main hand (AttackRecord.main_hand or hands.main_default)
    off_hand: bool = False             # its weapon is held in the other hand than its main hand
    abilities: tuple = ()              # stored-only picks of the record's group as flags (package 25 E, pick_flags)
    primary: bool = False              # the record is the primary attack (set_primary_attack; review 5 F16)
    main_hand_set: str = ""            # the main hand typed by the player ("" = the default; review 5 F16)
    confirm_lines: Tuple[Line, ...] = ()   # queue task 65: what is added to the confirmation of a crit, by its source


# ------------------------------------------------------------------ helpers

def str_damage(mod, grip):
    """Str to damage by grip. Positive: multiply, round down. Negative: once, as is."""
    mod = int(mod)
    if mod <= 0:
        return mod
    num, den = GRIP_FACTOR_DATA[grip]
    return mod * num // den


def crit_hint(mult):
    """House-rule tooltip text only, no calculation."""
    return CRIT_HINT_DATA.get(str(int(mult)), "")


def _item(ch, record):
    """The weapon card of a record. Unarmed: the "unarmed" card if the sheet has one; a natural attack: made of its carrier."""
    if natural.is_ref(record.item):
        return natural.card(ch, record.item)
    if record.item == UNARMED:
        return next((it for it in ch.items if it.iid == UNARMED), None)
    return ch.item(record.item)


def scope_ids(record, item=None):
    """Ids a scoped bonus may name: the item and the ONE chosen group (no parents); package 86 F1: also the kind of the
    weapon, and "<group>/<kind>" for an effect of one kind of weapon used in one group or style."""
    ids = (record.item, record.group)
    if item is not None and item.wkind:
        ids += (item.wkind, "%s/%s" % (record.group, item.wkind))
    if record.item == UNARMED or item is not None and itm.unarmed(item):       # package 94B: a blow without a weapon is a natural attack
        ids += (natural.GROUP,)
    return frozenset(ids)


def attack_stat(ch, item, record):
    """Record's stat > the stat of the weapon card (package 79b) > best of Str/Dex (finesse weapon + Finesse feat) > Str."""
    if record.stat:
        return record.stat
    if item is not None and item.attack_stat:
        return item.attack_stat
    by_kind = akd.default_attack_stat(ch, akd.kind(record, item))   # ranged / thrown: Dex by default (pkg 17)
    if by_kind:
        return by_kind
    if item is not None and item.finesse and has_flag(ch, FINESSE):
        return max(("str", "dex"), key=lambda a: (dv.ability_mod(ch, a), a == "dex"))
    return DEFAULT_STAT


# a weapon's own effects on these targets belong to that weapon only (lucky / crit range: package 10)
WEAPON_TARGETS = (bo.ATTACK, bo.DAMAGE, bo.LUCKY, bo.CRIT_RANGE)


def _item_bonuses(ch, item):
    """Worn/held items. This weapon's attack/damage effects are scoped to it; other
    weapons' attack/damage effects do not count for this record."""
    out = []
    ctx = dv.context(ch)
    for it in ch.items:
        if not itm.worn(it):
            continue
        for e in dv.item_tab(it, dv.picks(ch, it)):
            b = e.as_bonus(it.name, ctx)
            if rec.attack_groups(it) and b.target in WEAPON_TARGETS and b.weapon is None:
                if rec.is_shield(it) and b.value < 0:      # package 94 C1: a shield hinders every attack, not its own blow alone
                    b = replace(b, weapon=bo.EVERY)
                elif item is None or it.iid != item.iid:
                    continue
                else:
                    b = replace(b, weapon=it.iid)
            out.append(b)
    return out


def _group_bonuses(ch, record):
    """Mastery picks of the chosen group only: attack +1 (proficiency), damage +3 (flat)."""
    flat = wpn.mastery_flat(rec.group_picks(ch, record.group))
    out = []
    if flat["attack"]:
        out.append(bo.Bonus(flat["attack"], bo.PROFICIENCY, bo.ATTACK, record.group, record.group))
    if flat["damage"]:
        out.append(bo.Bonus(flat["damage"], bo.FLAT, bo.DAMAGE, record.group, record.group))
    return out


def enchant_bonuses(ch, item):
    """Weapon enchantment N: +N enhancement to attack and damage of this weapon, ONLY while the
    weapon is activated and works (gear.md, Q30, R2). A shield's enchantment raises its shield bonus
    instead. Masterwork: +1 enhancement to attack, so with +N the larger wins (package 8 D3)."""
    out = []
    if item is None:
        return out
    n = weapon_enchant(ch, item)
    if n > 0:
        out += [bo.Bonus(n, bo.ENHANCEMENT, t, item.iid, "enchant +%d" % n) for t in (bo.ATTACK, bo.DAMAGE)]
    mw = itm.masterwork_attack(item, dv.picks(ch, item))
    if not mw and not rec.is_shield(item) and held_masterwork(ch):         # package 89B: "at least masterwork"
        mw = itm.MASTERWORK_ATTACK
    if mw:
        out.append(bo.Bonus(mw, bo.ENHANCEMENT, bo.ATTACK, item.iid, "masterwork"))
    return out


def weapon_enchant(ch, item):
    return 0 if item is None or rec.is_shield(item) else dv.enchant(item, dv.picks(ch, item))


def extra_dice(ch, item):
    """Dice parts of the weapon's active tab (any kind: fire, acid...): shown, not summed."""
    if item is None:
        return ()
    return tuple((e.dice, e.note) for e in dv.item_tab(item, dv.picks(ch, item))
                 if e.dice and e.target == bo.DAMAGE)


def broken_bonuses(ch, item):
    """Broken weapon: -2 to attack and damage with it (gear.md, package 6)."""
    if item is None or not itm.broken(item, dv.picks(ch, item)):
        return []
    return [bo.Bonus(itm.BROKEN_PENALTY, bo.FLAT, t, item.iid, "broken") for t in (bo.ATTACK, bo.DAMAGE)]


def drum(ch, record, item):
    from wp.model import attack_kind as akd
    out = list(dv.effect_bonuses(ch))
    mine = [b for b in ef.bonuses_from(ch.statuses, dv.context(ch)) if b.target in ("attack_melee", "attack_ranged")]
    out += [b for b in bo.for_kind(mine, akd.kind(record, item)) if b.target == bo.ATTACK]       # queue task 40
    out += _item_bonuses(ch, item)
    out += enchant_bonuses(ch, item)
    out += broken_bonuses(ch, item)
    out += _group_bonuses(ch, record)
    out += proficiency_penalty(ch)
    device = natural.find(ch, record.rid) if natural.is_ref(record.rid) else None
    if device is not None and device.attack.to_hit:
        out.append(bo.Bonus(device.attack.to_hit, bo.FLAT, bo.ATTACK, source=natural.carrier_name(device.carrier)))
    out.append(replace(bo.morale(dv.morale_bonus(ch)), source="morale scale"))
    return out


def typed_lines(bonuses, target, ids):
    lines = []
    for btype, value in sorted(bo.by_type(bonuses, target, ids).items()):
        srcs = tuple(b.source for b in bonuses if b.btype == btype and bo.applies(b, target, ids))
        if value or srcs:
            lines.append(Line(btype, value, srcs))
    return lines


PROFICIENT = "proficient"              # effect target (package 89B): qualified with whatever is held


def qualified_by(ch, item=None):
    """An effect that makes the character qualified with the weapon he holds: only qualified, no techniques, no mastery;
    an effect with a weapon counts for that one ("unarmed")."""
    from wp.model import blocks as blk
    mine = {None, ""} | ({item.iid} if item is not None else set()) | ({UNARMED} if item is not None and item.wkind == UNARMED else set())
    ctx = dv.context(ch)
    return any(e.target == PROFICIENT and e.weapon in mine and e.applies(ctx) for _src, e in blk.active_effects(ch))


MASTERWORK = "masterwork_held"         # effect target (package 89B): every weapon in the hands counts as masterwork


def held_masterwork(ch):
    from wp.model import sheet_targets as stg
    return stg.value(ch, MASTERWORK) > 0


def qualification(ch, record, item):
    """-4 below the required mastery level (weapons.md). Basic/simple: none (a named basic weapon too). No card: none."""
    if item is None or qualified_by(ch, item):
        return 0
    pen = wpn.qualification_penalty(mst.level(ch, record.group), mst.needed(ch, record.group, item))
    return max([pen] + wpr.unskilled(ch, item, record.group)) if pen else 0


# --------------------------------------------------------------------- view

def _scoped(bonuses, target, ids):
    """Positive values of effects aimed at `target` for this weapon (or for every weapon)."""
    return sum(max(0, int(b.value)) for b in bonuses
               if b.target == target and (b.weapon is None or b.weapon in ids))


def lucky_extra(bonuses, ids):
    """+N to the lucky attack from class / race / feat / ability effects (target "lucky"), for this
    weapon or all weapons (combat.md "Lucky attack"; package 10, R7)."""
    return _scoped(bonuses, bo.LUCKY, ids)


CRIT_MULT = "crit_mult"


def crit_range(ch, record, item, bonuses, ids):
    """Crit range shown on the attack (combat.md "Crit", package 10 R8): the weapon's base range, keen
    doubles it, each mastery pick "crit +1" and each feat effect (target "crit_range") widen it by 1."""
    base = itm.crit_from(item) if item is not None else int(wpn.D20)
    keen = item is not None and item.keen or fm.crit_doubled(ch, record.group)      # queue task 65: doubled once, never twice
    return wpn.crit_threshold(base, keen, rec.group_picks(ch, record.group), _scoped(bonuses, bo.CRIT_RANGE, ids))


def confirm_lines(ch, bonuses, ids):
    """Queue task 65: the bonuses to the confirmation of a crit, a line for each type with its sources."""
    return tuple(typed_lines(blk.unblocked(ch, [b for b in bonuses if b.target == bo.CRIT], bo.CRIT), bo.CRIT, ids))


def proficiency_penalty(ch):
    """Armor worn / shields held without proficiency: their skill penalty (after masterwork, doubled
    if broken) ALSO to every attack roll (package 9 B)."""
    return [bo.Bonus(p, bo.FLAT, bo.ATTACK, source="not proficient: " + iid)
            for iid, p in dv.non_proficient_penalties(ch) if p]


def record_cmb(ch, record):
    """CMB with this record (combat.md, package 12 C, Q58): the sheet CMB (BAB + Str / Finesse rule + size +
    typed "cmb" bonuses + pain + morale) + the mastery attack bonus of the record's group (the same "attack +1"
    picks the record gets)."""
    return stv.cmb(ch).total + wpn.mastery_flat(rec.group_picks(ch, record.group))["attack"]


def attack(ch, record, extra=()):
    """Breakdown for one attack record. extra: more typed bonuses for this attack only (a maneuver's
    own modifiers and effects, maneuver_view)."""
    record = rec.read(ch, record)                # package 84: a way the weapon has no more = the automatic one
    ch = counted.view(ch, record.group)          # package 84: a status for N attacks of another group gives nothing
    item = wpr.card(ch, _item(ch, record), record.group)      # package 87D N8: what it becomes by its level
    if record.grip == TWO and item is not None and item.hands == 1 and ch.item(record.item).hands > 1:
        record = replace(record, grip=ONE)
    if record.grip == OFF and has_flag(ch, fm.OFF_STR):         # queue task 65: the whole Str for the other hand
        record = replace(record, grip=ONE)
    ids = scope_ids(record, item)
    st = attack_stat(ch, item, record)
    bonuses = drum(ch, record, item) + list(extra)
    pain = pn.penalty(dv.pain_total(ch), dv.pain_profile(ch))

    hit = [Line("bab", klass.bab(ch)), Line("stat:" + st, dv.ability_mod(ch, st))]
    if dv.size_mod(ch):
        hit.append(Line("size", dv.size_mod(ch)))      # size affects attack (combat.md, R9)
    q = qualification(ch, record, item)
    if q:
        hit.append(Line("qualification", q))
    if wpr.bow_lack(ch, item):
        hit.append(Line("bow_strength", int(rd.const("weapons.bow_lack_attack", ch))))
    weak = min(0, dv.ability_mod(ch, "str")) if item is not None and item.weak_str else 0      # package 93
    if weak:
        hit.append(Line("weak_str", weak))
    if pain:
        hit.append(Line("pain", pain))
    it_pen = itv.penalty(ch, record)
    if it_pen:
        hit.append(Line("iterative", it_pen))       # combat.md: a separate negative line (package 16 C)
    hit += typed_lines(blk.unblocked(ch, bonuses, bo.ATTACK), bo.ATTACK, ids)

    dmg = [Line(*akd.damage_part(ch, record, item, dv.ability_mod, str_damage))]   # kind rules (package 17)
    if weak and not dmg[0].label.startswith("str"):
        dmg.append(Line("weak_str", weak))
    if pain:
        dmg.append(Line("pain", pain))
    from dataclasses import replace as _replace
    from wp.model import body_view as bv
    kind = akd.kind(record, item)                  # package 37: a scoped damage_per_pain counts for its kind only
    prof = dv.pain_profile(ch)
    prof = _replace(prof, damage_per_pain=prof.damage_per_pain + bv.damage_per_pain(ch, kind) - bv.damage_per_pain(ch, ""))
    race = pn.damage_bonus(dv.pain_total(ch), prof)
    if race:
        dmg.append(Line("pain: race bonus", race))   # resources.md: damage bonus per pain (R6)
    dmg += typed_lines(blk.unblocked(ch, bonuses, bo.DAMAGE), bo.DAMAGE, ids)

    p = wpn.mastery_flat(rec.group_picks(ch, record.group))["parry"]
    parry_lines = (Line("group parry", p, (record.group,)),) if p else ()
    if item is not None and item.no_parry:
        # spiked gauntlets: no parry with the weapon itself; it is parrying with an empty hand
        p, parry_lines = 0, (Line("no parry: empty hand", 0, (item.iid,)),)

    ok, why = rec.attack_available(ch, record)
    return AttackView(record=record.rid, weapon=record.item, group=record.group, stat=st,
                      to_hit=sum(x.value for x in hit), to_hit_lines=tuple(hit),
                      damage=sum(x.value for x in dmg), damage_lines=tuple(dmg),
                      parry=p, parry_lines=parry_lines,
                      crit_hint=crit_hint(item.crit_mult if item is not None else DEFAULT_CRIT_MULT),
                      crit_mult=(item.crit_mult if item is not None else int(DEFAULT_CRIT_MULT))
                      + _scoped(blk.unblocked(ch, bonuses, CRIT_MULT), CRIT_MULT, ids),
                      dice=bare_dice(record) if item is None else dice_row(item, 1) if dv.works(ch, item) else ("", ""),
                      item_state=itm.state(item, dv.picks(ch, item)) if item is not None else itm.OK,
                      lucky=wpn.lucky_threshold(rec.group_picks(ch, record.group), weapon_enchant(ch, item),
                                                lucky_extra(blk.unblocked(ch, bonuses, bo.LUCKY), ids)),
                      crit_range=crit_range(ch, record, item, blk.unblocked(ch, bonuses, bo.CRIT_RANGE), ids),
                      extra_dice=extra_dice(ch, item), parts=dp.parts(ch, item, ids), types=dp.own_types(item), cmb=record_cmb(ch, record),
                      available=ok, missing=why["missing"], in_hands=why["in_hands"],
                      drops_shield_ac=item is not None and rec.is_shield(item), iterative=it_pen,
                      confirm_lines=confirm_lines(ch, bonuses, ids),
                      abilities=pick_flags.abilities(ch, record.group), primary=record.primary,
                      main_hand_set=record.main_hand, **hand_fields(ch, record))


def hand_fields(ch, record):
    """Package 24 A3: which hand holds the record's weapon and whether that is its main hand."""
    from wp.model import hands as hd
    main = record.main_hand or rd.const("hands.main_default", ch)
    side = "" if rec.is_unarmed(ch, record.item) else hd.side_of(ch, record.item)
    return {"hand": side, "main_hand": main, "off_hand": side in hd.SIDES and side != main}


@lru_cache(maxsize=1)
def _fist():
    card = next((e for e in cs.load_shipped("weapons").entries if e["id"] == itm.UNARMED_KIND), {})
    return (str(card.get("damage_small", "")), str(card.get("damage_medium", "")))


def bare_dice(record):
    """A sheet without the start card (made before it): the fist has the dice of its catalog card, never none (owner,
    package 87A2). Only the dice: the card itself is not put on the sheet."""
    return _fist() if record.item == UNARMED else ("", "")


def dice_row(item, row):
    """Damage dice (small, medium): row 1 = the normal (top) row; row 2 = the other end of a double weapon."""
    if item is None:
        return ("", "")
    if row == 2 and item.double:
        return (item.damage_small2, item.damage_medium2)
    return (item.damage_small, item.damage_medium)


def all_attacks(ch):
    """Every visible record: weapons in the hands + the unarmed attack (always). Each view has the
    availability flag (a two-weapon record with only one of its weapons in hand is visible but
    not available)."""
    return tuple(attack(ch, r) for r in rec.visible(ch))


def all_records(ch):
    """EVERY attack record (also of weapons not in the hands) + unarmed, each with `available`
    and `missing`, so the UI can grey out what cannot be used now (package 8 B)."""
    recs = [r for r in rec.records(ch) if not rec.is_unarmed(ch, r.item)]
    recs += [r for r in rec.visible(ch) if rec.is_unarmed(ch, r.item)]
    return tuple(attack(ch, r) for r in recs)


def by_record(ch, rid):
    for r in rec.visible(ch):
        if r.rid == rid:
            return attack(ch, r)
    raise KeyError("no visible attack record %r" % (rid,))

"""One effect system for every sheet part (D14, RULES/buffs.md).

Status = buff = debuff = situational. A status holds:
  - timed part: typed bonuses (target, value, bonus type) via bonuses.py;
  - one-shot part: applied once on activation (e.g. temp HP);
  - per-tick HP change (DoT < 0, heal > 0), applied in the zero-initiative phase;
  - no combat-only condition (owner, package 8): ticks are the combat clock, long effects are lowered by hand;
  - duration: N ticks (typed in by hand), until end of combat, infinite, instant;
  - charges (current/max), duration per charge (full_ticks); no cost of its own (Q69);
    no charges left -> cannot activate;
  - flags: temp HP stacks, ignores iterative penalty.
Container (buffs.md, package 11): a status is either ACTIVE or not; no on/off toggle, no pause. The end of its duration
makes it inactive and the entry stays; inactive = no effects, no ticks. hidden / favorite are display only.
Pure functions, frozen data.
"""
import math
from dataclasses import dataclass, field, fields, replace
from typing import Any, Dict, Optional, Tuple, Union

from wp.core import bonuses as bo
from wp.core import dice as dc
from wp.core import formula as fm
from wp.core.frozen import freeze_fields
from wp.core.damage import Pool
from wp.core.rerolls import Reroll  # noqa: F401 (a Status field type)
from wp.core.natural import NaturalAttack  # noqa: F401 (a Status field type)
from wp.core.resource_types import PoolGrant  # noqa: F401 (a Status field type)
from wp.core.triggers import Trigger  # noqa: F401 (a Status field type)

TICKS = "ticks"
END_OF_COMBAT = "end_of_combat"
INFINITE = "infinite"
INSTANT = "instant"
SHORT_REST, LONG_REST = "short_rest", "long_rest"    # package 72: until that rest button is pressed
PICKED_ENDS = (INFINITE, END_OF_COMBAT, SHORT_REST, LONG_REST)   # package 72: the ends picked by a word (by hand first)

TEMP_HP = "temp_hp"

BUFF, DEBUFF, TIMER = "buff", "debuff", "timer"     # package 56: Status.kind ("" = not said)
AFTER_OWN, AFTER_ROUNDS, AFTER_UNTIL_ENDED, AFTER_LASTED = "", "rounds", "until_ended", "lasted"   # pkg 57: aftermath_rule
AFTER_RULES = (AFTER_OWN, AFTER_ROUNDS, AFTER_UNTIL_ENDED, AFTER_LASTED)
KINDS = ("", BUFF, DEBUFF, TIMER)

OVERLOAD = "overload"      # value source: the current overload number
STAT_MOD = "stat_mod:"     # context key prefix: "stat_mod:str" = the CURRENT Str modifier
ALL = "all"                # value "all": unlimited (e.g. ignore the armor slowdown completely, gear.md)
ALL_VALUE = 10 ** 6        # what "all" resolves to: more than any real number on the sheet
COND = "cond:"             # context key prefix of a condition (wp/model/formula_vars.py, package 36)
REPLACE, STAT_PREFIX = "replace", "stat:"      # Effect.sets_stat (package 74)
STACKS = "stacks"          # formula variable: the stacks of the status the effect belongs to (package 37)
EVENTS = "events"          # queue task 40: the same number, but the status begins with 0: what it counts has not happened yet


def stat_mod_key(stat):
    return STAT_MOD + stat


@dataclass(frozen=True)
class Effect:
    target: str
    value: Union[int, str] = 0          # a number, a formula text (package 14 C) or "all"
    btype: str = bo.FLAT
    weapon: Optional[str] = None
    value_source: Optional[str] = None   # e.g. OVERLOAD: value = current overload
    dice: str = ""                     # extra dice (e.g. "1d6" on damage); not a number, shown as is
    note: str = ""                     # free text: "fire", "crit protection 25%" ... (any kind, D14)
    stat_mod: Optional[str] = None     # value = CURRENT modifier of this stat * multiplier (buffs.md, Q65)
    multiplier: float = 1
    block_type: str = ""               # block_bonus: bonus type or "any" (package 13 B)
    block_scope: Tuple[str, ...] = ()  # block_bonus: ("all",) (default when empty) or targets
    block_stats: Tuple[str, ...] = ()  # block_stat_bonus: stat names or ("all",)
    block_actions: Tuple[str, ...] = ()    # block_action: attack / move / spell_cast / heal / any (package 14 F)
    block_resources: Tuple[str, ...] = ()  # block_restore: hp / mana / spirit / balance / pool:<id> / any
    when_iterative: str = ""            # behaviour while an iterative penalty exists: STORED ONLY (package 16 C)
    stacks: bool = False               # DR entry: adds to the others (package 17, Q115); False = only the largest
    cells: Tuple[str, ...] = ()        # AC cell ids (package 24 B2): an AC / parry bonus counts only there; for the
                                       # targets parry_cells / shield_cells / dex_loss_cells: the cells added (value >= 0)
                                       # or removed (value < 0); () = every cell
    condition: str = ""                # package 36 (decision 7): "" = always; an automatic id (hp_full, bp_full,
                                       # in_combat, pressure_eq:N / pressure_ge:N / pressure_le:N, pain_ge:N,
                                       # charges_left:<kind>:<id> (package 37), status_tag:<tag>
                                       # (package 38)) or
                                       # "manual:<text>" (a checkbox); the effect counts only while it holds
    situational: str = ""              # package 36 (decision 8): "vs magic" ... never in a total, listed on hover
    scope: str = ""                    # package 37: damage_per_pain only for "melee" / "ranged" attacks ("" = all)

    def applies(self, context=None):
        """Does the effect count now: not situational and its condition holds (read from the context)."""
        if self.situational:
            return False
        return not self.condition or bool((context or {}).get(COND + self.condition, False))

    def resolve(self, context=None):
        """The effect's number: a fixed value, a context value (current overload), or the current
        modifier of a stat times the multiplier (rounded down; a negative modifier stays negative). Package 36: 0
        while it does not apply (situational, or its condition does not hold); nominal() is the number itself."""
        if (self.situational or self.condition) and not self.applies(context):
            return 0
        return self.nominal(context)

    def nominal(self, context=None):
        """The effect's own number, whether it applies now or not (the Sources dialog, the situational hover)."""
        ctx = context or {}
        if self.value == ALL:
            return ALL_VALUE
        if self.stat_mod is not None:
            return int(math.floor(ctx.get(stat_mod_key(self.stat_mod), 0) * self.multiplier))
        if isinstance(self.value, str):    # a formula (package 14 C); a broken one counts as 0
            try:
                return fm.evaluate(self.value, ctx)
            except fm.FormulaError:
                return 0
        if self.value_source is None:
            return int(self.value)
        return int(ctx.get(self.value_source, 0))

    def sets_stat(self):
        """Package 74 D: a stat effect with the note "replace" says what the score IS ("effective Dexterity 0"), it is
        no bonus (wp/model/sheet_targets.py stat_set)."""
        return self.note == REPLACE and self.target.startswith(STAT_PREFIX)

    def rolled(self):
        """Temporary HP by dice: no number of the sheet, they are rolled at the start (core/temp_hp.py)."""
        return bool(self.dice) and self.target == TEMP_HP

    def as_bonus(self, source="", context=None):
        return bo.Bonus(0 if self.sets_stat() or self.rolled() else self.resolve(context), self.btype, self.target, self.weapon, source,
                        tuple(str(c) for c in self.cells))


@dataclass(frozen=True)
class OneShot:
    resource: str = "hp"   # any target of wp/commands/changes.py (hp, temp_hp, ot, pool:<id>, damage:str ...)
    amount: int = 0        # up or down (package 73)
    dice: str = ""         # package 73: "1d8" = the player rolls and types the number (added to amount; "-1d8" = minus)


@dataclass(frozen=True)
class Status:
    name: str
    sid: str = ""                      # stable id (D7)
    effects: Tuple[Effect, ...] = ()
    one_shot: Tuple[OneShot, ...] = ()
    per_tick_hp: int = 0               # DoT < 0, heal per tick > 0
    per_tick_dice: str = ""            # package 44 P3: damage dice rolled at every tick ("1d4", "2d6+1"), wp/core/dice.py
    dot_type: str = "untyped"          # damage type of the DoT part
    duration: str = INFINITE
    remaining: int = 0                 # ticks left (duration == TICKS)
    charges: Optional[Pool] = None     # None = no charges
    temp_hp_stacks: bool = False
    ignores_iterative: bool = False
    attacks: int = 0                   # package 83 D5: ends after so many attacks (0 = no such end)
    attacks_used: int = 0              # the attacks counted since it was switched on
    one_roll: bool = False             # package 95R: with attacks: only the FIRST roll to hit has it ("1 roll"); a free attack takes it too
    attack_group: str = ""             # package 84: only attacks of this weapon group count ("" = any)
    concentration: int = 0             # package 87C: HP lost while it is on = a hint: concentration DC this + the damage
    this_round: bool = False           # package 84: goes at the next round
    ends_on_move: bool = False         # package 87A M4: goes at a movement (model/movement.py)
    iterative_limit: int = 0           # package 87A M7: the iterative penalty is at most this many (2 = -2); 0 = no limit
    strike: Dict[str, Any] = field(default_factory=dict)   # package 87A M6: a switch of the damage (model/strike.py)
    lowers_balance_cap: bool = False   # DoT flag: its hits lower the balance cap in combat
    temp_hp_left: int = 0              # temp HP given by this status, lasting as long as the status
    active: bool = True
    source: str = ""
    condition_tag: str = "none"        # display only: none / combat_only / out_of_combat_only (no effect)
    source_ref: str = ""               # charges follow this source (feat:<id> / item:<id> / pool:<id> / attack:<id> /
                                       # maneuver:<id> / template:<id>); "" = no recharge by rests (Q108, package 16 G3)
    full_ticks: int = 0                # full duration in ticks (per charge); used when activated
    charge_source: str = "own"         # per-round payment from: "own" (its charges) or a pool id (package 13 C)
    charge_per_round: int = 0          # paid every tick while active; cannot pay -> the status ends
    pay_every: int = 0                 # package 89B: paid only after every so many rounds (0 = every round)
    per_tick_restore: Dict[str, int] = field(default_factory=dict)   # {mana|spirit|balance|pool:<id>: n} per tick (pkg 14 F)
    cooldown_rounds: int = 0           # spend_charge starts this cooldown (package 14 B)
    cooldown_current: int = 0          # rounds left; the tick lowers it by 1
    hidden: bool = False               # DISPLAY ONLY: hidden on the panel, still active / ticking
    favorite: bool = False             # pinned for the panel / screen
    standing: str = ""                 # package 87B: seen in the list also when off: "yes" / "no" / "" = by its source
    note: str = ""                     # the player's note shown on the chip (package 30)
    stacks: int = 0                    # package 37: a cumulative status turned on again adds a stack (formula "stacks")
    triggers: Tuple[Trigger, ...] = ()   # package 36 (decision 6)
    rerolls: Tuple[Reroll, ...] = ()   # package 38 (decision 7): reroll charges this carrier grants
    pools: Tuple[PoolGrant, ...] = ()  # package 68: the resources it brings while it is active
    natural_attacks: Tuple[NaturalAttack, ...] = ()   # package 76: the attacks it gives while it is active
    held_by: str = ""                  # package 36 (decision 14)
    held_kept: bool = True
    tags: Tuple[str, ...] = ()         # package 38: free tags ("bleeding"): the condition status_tag:<tag>
    refresh_on_reuse: bool = False     # package 44 (Q286): used again while active -> the full duration again, no stack
    kind: str = ""                     # package 56, the status window: "" / "buff" / "debuff" / "timer" ("prosto tajmer": no effects, rounds only)
    escape_dc: str = ""                # text: an ability ("Sila") or a number / formula ("15"); shown, never rolled
    aftermath: str = ""                # a status id applied when this one ENDS (by the tick or by hand); "" = none
    aftermath_ask: bool = False        # False = applied automatically; True = a reminder with an "apply" button
    own_source: str = ""               # the player's own saved source of the status window ("Soyuzniki"); "" = none
    # package 57 (owner Q404): the rounds this status ran (counted by the tick, kept when it ends) and the duration
    # rule of its aftermath: "" = the aftermath's own duration, "rounds" = aftermath_n rounds, "until_ended",
    # "lasted" = aftermath_n (0: the constant tick.aftermath_lasted_factor) x rounds_lasted
    rounds_lasted: int = 0
    aftermath_rule: str = ""
    aftermath_n: int = 0
    # package 58 (owner 2026-12-09, RULES/buffs.md "Long spell statuses"): the original duration text of a spell status
    # ("1 hour/level") and, when the rule made it until ended, the rounds its formula gave (0 = a real duration)
    duration_text: str = ""
    nominal_rounds: int = 0
    # package 63 (owner 2026-12-14, Q444 changed): a status counted in rounds ends at the long rest unless this is on
    # ("Ne snimaetsya dlinnym otdykhom"); an until-ended status is never touched by the long rest
    keep_on_long_rest: bool = False
    source_kind: str = ""              # package 72: the source kind of a catalog status (wp/model/status_kinds.py)
    tone: str = ""                     # package 100 (Q712): good / bad / neutral; "" = by its kind (status_kinds.tone_of)

    def __post_init__(self):
        freeze_fields(self, ("per_tick_restore", "strike"))     # read-only (package 16 A7)


# ------------------------------------------------------------- reading

def uses_stacks(status):
    """A cumulative status: one of its effects reads the formula variable "stacks" (package 37, Hunt) or "events"."""
    return any(isinstance(e.value, str) and {STACKS, EVENTS} & set(fm.variables(e.value)) for e in status.effects)


def counts_events(status):
    return any(isinstance(e.value, str) and EVENTS in fm.variables(e.value) for e in status.effects)


def one_more(status):
    return replace(status, stacks=(status.stacks if counts_events(status) else max(1, status.stacks)) + 1)


# ------------------------------------------------------------- stacks (package 81, RULES/buffs.md "Stacks")
# One number per status, Status.stacks (0 = 1). Every AMOUNT of the status counts that many times inside its own
# source; a status whose formulas read "stacks" already does that and is not multiplied a second time.
FLAGS = (bo.NO_FLANK, bo.NO_SURPRISE, bo.BLOCK_RESTORE, bo.BLOCK_REGEN, bo.BLOCK_ACTION, bo.BLOCK_STAT, bo.BLOCK_BONUS,
         "parry_cells", "shield_cells", "dex_loss_cells", "spell_armor_penalty_free", "no_iterative", "no_dodge", "miss_chance")
FLAG_PREFIXES = ("switch:", "reminder:", "absorber:")


@dataclass(frozen=True)
class Times(Effect):
    """An effect whose number is not stored (a formula, a stat modifier, a value source) of a status hung N times.
    Made on read only, never saved."""
    times: int = 1

    def nominal(self, context=None):
        return super().nominal(context) * self.times


@dataclass(frozen=True)
class OfStacks(Effect):
    """An effect whose formula reads "stacks", with the number of its status: every reader gets the right number (DR, sizes ...).
    Made on read only, never saved."""
    count: int = 1

    def nominal(self, context=None):
        return super().nominal(_Stacks(context, self.count))


def times_of(status):
    """How many times the numbers of this status count."""
    n = status.stacks
    if n <= 1 or status.attacks or uses_stacks(status):  # package 84: a number of attacks multiplies nothing
        return 1
    return n


def counted(e, n):
    """The effect counted n times; a flag, "all" and a "replace" are no amounts and stay."""
    if n == 1 or e.value == ALL or e.note == REPLACE or e.target in FLAGS or e.target.startswith(FLAG_PREFIXES):
        return e
    dice = dc.times(e.dice, n)
    if isinstance(e.value, int) and e.stat_mod is None and e.value_source is None:
        return replace(e, value=e.value * n, dice=dice)
    own = _fields(e)
    own["dice"] = dice
    return Times(times=n, **own)


def effects_of(status):
    """The effects of a status as they count now: what every reader of the sheet takes."""
    n = times_of(status)
    if uses_stacks(status):
        return tuple(OfStacks(count=status.stacks, **_fields(e)) if isinstance(e.value, str) else e for e in status.effects)
    return status.effects if n == 1 else tuple(counted(e, n) for e in status.effects)


def _fields(e):
    return {f.name: getattr(e, f.name) for f in fields(Effect)}


def stack_context(context, status):
    return _Stacks(context, status.stacks)


def tick_hp(status):
    return status.per_tick_hp * times_of(status)


def tick_dice(status):
    return dc.times(status.per_tick_dice, times_of(status))


def tick_restore(status):
    n = times_of(status)
    return {k: v * n for k, v in status.per_tick_restore.items()}


def shown_name(status):
    """The name of a status as every list shows it: with its number from two stacks on ("... x2")."""
    return status.name + mark_of(status)


def mark_of(status):
    """The mark beside the name: the attacks left of a status for N attacks (from one on), else its stacks."""
    if status.one_roll:
        return ""                          # the lists say "1 roll" in words (app/status_list.info)
    if status.attacks and status.active:
        return " \u00d7%d" % max(0, status.attacks - status.attacks_used)
    return mark(status.stacks, counts_events(status))


def mark(stacks, first=False):
    return " \u00d7%d" % stacks if stacks > (0 if first else 1) else ""


def is_effective(status):
    """Active and not expired."""
    if not status.active:
        return False
    if status.duration == TICKS and status.remaining <= 0:
        return False
    return status.duration != INSTANT


def bonuses_from(statuses, context=None):
    """Typed bonuses of every effective status (feed into bonuses.total).
    context: values effects may read, e.g. {OVERLOAD: 3}. A timer-only status (package 56) gives nothing."""
    out = []
    for s in statuses:
        if is_effective(s) and s.kind != TIMER:
            ctx = _Stacks(context, s.stacks)
            out.extend(e.as_bonus(s.name, ctx) for e in effects_of(s))
    return tuple(out)


class _Stacks(dict):
    """The context of one status: the variables "stacks" (package 37), "events" + every value of the character context."""

    def __init__(self, base, stacks):
        super().__init__({STACKS: max(1, stacks), EVENTS: stacks})
        self.base = base if base is not None else {}

    def get(self, key, default=None):
        return self[key] if super().__contains__(key) else self.base.get(key, default)

    def __missing__(self, key):
        return self.base[key]

    def __contains__(self, key):
        return super().__contains__(key) or key in self.base

    def __bool__(self):
        return True


def ignores_iterative(statuses):
    """True if an effective status carries the 'ignores iterative penalty' flag."""
    return any(s.ignores_iterative for s in statuses if is_effective(s))


# ------------------------------------------------------------- changing

def can_activate(status):
    return status.charges is None or status.charges.current > 0


def activate(status, ticks=None, cost=1):
    """Spend `cost` charges (if it has charges; 1 normally, charge_per_round for a per-round status with
    source "own", package 14 A), switch on, set ticks for TICKS duration. Not enough charges -> ValueError."""
    if not can_activate(status) or (status.charges is not None and status.charges.current < cost):
        raise ValueError("no charges left: %s" % status.name)
    charges = status.charges
    if charges is not None:
        charges = replace(charges, current=charges.current - cost)
    if ticks is not None:
        remaining = int(ticks)
    else:
        remaining = status.full_ticks or status.remaining
    return replace(status, charges=charges, active=True, remaining=remaining, rounds_lasted=0)


def deactivate(status):
    """End the status now: inactive, no time left, its temp HP gone; the entry stays."""
    return replace(status, active=False, remaining=0, temp_hp_left=0, stacks=0, attacks_used=0)


def ends_on_long_rest(status):
    """Package 63 (RULES/rest.md "Long rest", Q444 changed): an ACTIVE status counted in rounds without the flag
    keep_on_long_rest ends at the long rest."""
    return status.active and status.duration == TICKS and not status.keep_on_long_rest


def end_at(statuses, duration):
    """Package 72 (owner 2026-12-17): the button of `duration` (end of combat, short rest, long rest) was pressed: the
    active statuses that last until it become inactive (entries stay), no other kind is touched."""
    return tuple(deactivate(s) if s.duration == duration and s.active else s for s in statuses)


def set_active(status, on):
    return replace(status, active=True) if on else deactivate(status)


def apply_temp_hp(current_temp, amount, stacks):
    """Temp HP from a status: adds if the flag says so, else the higher value."""
    amount = int(amount)
    return current_temp + amount if stacks else max(current_temp, amount)


def apply_one_shot(status, temp_hp):
    """Apply the one-shot part. Returns new temp HP (other resources: caller)."""
    for o in status.one_shot:
        if o.resource == TEMP_HP and o.amount >= 0 and not o.dice.strip():   # package 73: the rest = commands/changes.py
            temp_hp = apply_temp_hp(temp_hp, o.amount, status.temp_hp_stacks)
    return temp_hp


def tick_duration(status):
    """Duration -1 for an ACTIVE TICKS status; at 0 it becomes inactive (the entry stays).
    An inactive status does not tick. Package 57 (Q404): every active status counts the rounds it ran
    (rounds_lasted +1; kept when it ends: the aftermath "x lasted" reads it)."""
    if not status.active:
        return status
    lasted = status.rounds_lasted + 1
    if status.duration != TICKS:
        return replace(status, rounds_lasted=lasted)
    left = status.remaining - 1
    if left <= 0:
        return deactivate(replace(status, rounds_lasted=lasted))
    return replace(status, remaining=left, rounds_lasted=lasted)


def expired_now(before, after):
    return before.active and not after.active


OWN = "own"


def rounds_to_pay(status):
    """The rounds before the next payment of a status paid in rounds (package 89B): 1 = at this zero initiative."""
    return status.pay_every - status.rounds_lasted % status.pay_every


def pay_round(status, pools):
    """Per-round payment of an ACTIVE status (buffs.md "Per-round cost", package 13 C), before its
    duration drops. Returns (status, pools). Cannot pay -> the status ends (inactive, entry stays)."""
    n = status.charge_per_round
    if not status.active or n <= 0:
        return status, pools
    if status.duration == TICKS and status.remaining <= 1:
        return status, pools       # it ends at this tick: no next round, nothing to pay (package 15, Q95)
    if status.pay_every and rounds_to_pay(status) > 1:
        return status, pools
    if status.charge_source == OWN:
        if status.charges is None or status.charges.current < n:
            return deactivate(status), pools
        return replace(status, charges=replace(status.charges, current=status.charges.current - n)), pools
    have = pools.get(status.charge_source)
    if have is None or have < n:
        return deactivate(status), pools
    out = dict(pools)
    out[status.charge_source] = have - n
    return status, out


def pay_all(statuses, pools):
    out = []
    for s in statuses:
        s, pools = pay_round(s, pools)
        out.append(s)
    return tuple(out), pools


def tick_all(statuses):
    """Step 1 of the zero-initiative phase: durations -1; expired ones become inactive."""
    return tuple(tick_duration(s) for s in statuses)


def end_combat(statuses):
    """'Until end of combat' statuses become inactive (entries stay)."""
    return end_at(statuses, END_OF_COMBAT)


def holds_temp_hp(status):
    """Temp HP from a status with a duration (ticks / until end of combat / infinite) lives with
    the status and goes when it ends (resources.md, package 8 R1); an instant status keeps nothing,
    its temp HP go to the "by button" pool (until the short rest)."""
    return status.duration == TICKS or status.duration in PICKED_ENDS


def drop_instant(statuses):
    """Instant statuses are applied once and not kept."""
    return tuple(s for s in statuses if s.duration != INSTANT)

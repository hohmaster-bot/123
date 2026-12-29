"""The records of maneuvers and weapon groups on the sheet (parts of wp/model/character.py, which re-exports them)."""
from dataclasses import dataclass, field
from typing import Any, Dict, Optional, Tuple

from wp.core.effects import Effect
from wp.core.frozen import freeze_fields
from wp.core.resource_types import PoolGrant
from wp.core.triggers import Trigger
from wp.core.weapons import Pick, Weapon


@dataclass(frozen=True)
class Usage:
    """Charges and cooldown of a usable thing (item, feat, attack record, maneuver; gear.md, package 14 B)."""
    charges_max: int = 0
    charges_current: int = 0
    recharge: str = "manual"           # short_rest / long_rest / combat_start / manual
    cooldown_rounds: int = 0           # spending starts this cooldown
    cooldown_current: int = 0          # rounds left; the tick lowers it by 1


@dataclass(frozen=True)
class After:
    """Package 87D N9: a button under the last attack ("Killed: +1 action"): the player says what happened, the press gives it."""
    aid: str
    name: str = ""
    damage: str = ""                   # dice or a formula: thrown by the press ("2d4", "max(0, str_mod)")
    action_back: int = 0
    morale: int = 0                    # the combat pressure = the morale scale
    status: Dict[str, Any] = field(default_factory=dict)   # a status entry put on oneself
    pays: str = ""                     # package 88: "<resource id>:<n>": the button is there while the resource is, any number of times
    again: bool = False                # the same roll to hit once more
    says: str = ""                     # the words the press shows
    pool: str = ""                     # package 88: "<resource id>:<formula>" gained, never above its maximum
    wear: int = 0                      # package 93: the weapon of the attack loses so many HP
    breaks_at: int = 0                 # package 93: at so many stacks of the status above the weapon is at 0 HP

    def __post_init__(self):
        freeze_fields(self, ("status",))


@dataclass(frozen=True)
class LineSwitch:
    """Package 87D N6: a switch of the damage a line of a group brings (model/strike.py): a status of the sheet that stays
    where the player put it."""
    key: str
    name: str = ""
    strike: Dict[str, Any] = field(default_factory=dict)
    on: bool = False                   # package 93: it is on from the beginning

    def __post_init__(self):
        freeze_fields(self, ("strike",))


@dataclass(frozen=True)
class Special:
    """Package 83 C (RULES/combat.md "Special attacks"): what a special attack is beyond the old maneuver. Every default
    changes nothing: a record without it is an attack with the weapon, as before."""
    roll: str = ""                     # "" an attack / "cmb" a combat maneuver / "none" no roll
    with_what: str = ""                # "" by the weapon tags / "unarmed" / "natural" / "any"
    only_kinds: Tuple[str, ...] = ()   # of those, only these weapon kinds
    stance: str = ""                   # the fid of the stance it needs
    stance_free: bool = False          # not bound by "the style works only in a stance"
    damage_mode: str = ""              # "" of the weapon / "plus" more dice / "own" own dice only / "none"
    extra_dice: str = ""               # "1d6" (plus, own); a formula is read too ("spent")
    damage_type: str = ""              # the type of those dice
    die_steps: int = 0                 # the weapon dice N steps higher
    add_str: bool = False              # own dice: add the Str damage
    crit_wider: int = 0
    crit_own: int = 0                  # "14+": the threat starts here; 0 = the weapon's
    strikes: int = 1
    strikes_penalized: int = 0         # strikes when the press had an iterative penalty; 0 = the same
    per_natural: bool = False          # every natural attack once
    no_iterative: bool = False         # no iterative penalty
    no_advance: bool = False           # does not move the iteration
    extra_strikes: int = 0             # "if it hit"
    extra_to_hit: int = 0
    cost_mana: int = 0
    balance_all: bool = False          # the whole balance
    cost_pool: str = ""                # a resource of the character: its id, grant id or name
    cost_pool_amount: int = 0
    pool_all: bool = False
    give_pool: str = ""
    give_amount: int = 0
    give_balance: int = 0
    give_status: Dict[str, Any] = field(default_factory=dict)   # a status entry put on oneself
    save_kind: str = ""                # the enemy's save: fort / ref / will
    save_dc: str = ""                  # a number or a formula ("13 + style")
    text_hit: str = ""                 # said "if it hit"
    at_start: bool = False             # offered in the strip when a combat starts
    give_balance_max: int = 0          # package 86 F2: that much of the lost maximum of the balance comes back
    # package 87A M7
    iterative_step: int = 0            # the penalty of THIS press is taken with this step (-4); 0 = as usual
    first_free: bool = False           # its first press of a round is no attack of the series: no penalty, moves nothing
    first_free_kinds: Tuple[str, ...] = ()   # ... only with these weapon kinds; () = every one
    targets: bool = False              # the press asks for the number of targets: so many attacks and damages
    per_use_hit: int = 0               # +N to hit for every use of it in this round, this one too (+2, +4, +6)
    per_use_damage: int = 0
    auto_hit: bool = False             # package 87C: it hits without a roll and moves nothing in the row of attacks
    max_damage: bool = False           # every damage die at its maximum
    if_text: str = ""                  # a condition the program cannot know ("po lezhachemu")
    if_to_hit: int = 0                 # its numbers: written beside the roll, never added
    if_damage: int = 0
    only_way: str = ""                 # package 87A2: only with weapons used this way ("melee")
    die_set: str = ""                  # package 85: the weapon die becomes this one ("urona 1d12")
    # package 87B B-1.13: a technique with two weapons of one kind = a double attack
    pair_kinds: Tuple[str, ...] = ()   # both weapons are of one of these kinds; "unarmed" = both bare hands; "any" = any one kind
    pair_less: int = 0                 # the penalties of two weapons are N less, never above 0
    pair_free: bool = False            # no penalty at all
    pair_full_str: bool = False        # the second weapon with the whole Str
    heals: bool = False                # package 91: its own dice are a healing: nothing of the damage is added to them
    # package 87D
    count_damage: Tuple[int, ...] = ()     # damage by the number of the attack in the round (0, 2, 4), the last one stays
    dice_times: int = 1                # the dice of the weapon so many times
    base_dice: int = 0                 # queue task 65: the base dice of the weapon once more, so many times, as a part of their own
    if_dice_times: int = 0             # the same under the condition of if_text: written beside, never added
    if_formula: str = ""               # the damage under that condition as a formula ("2*str_mod")
    damage_double: bool = False        # the whole damage of this press x2
    damage_half: bool = False          # the whole damage of this press / 2, down
    maneuver: str = ""                 # a maneuver everybody has ("trip"): its number is rolled, before the attack or alone
    later_to_hit: int = 0              # to hit after its first use in this combat
    after: Tuple[After, ...] = ()      # the buttons under the last attack

    def __post_init__(self):
        freeze_fields(self, ("give_status",))


def of_rules(ch, module):
    """A group, a technique or a line with the mark of a rule set works only under it."""
    return not module or ch.mechanics.mid == module


@dataclass(frozen=True)
class Maneuver:
    """Character-level maneuver (combat.md "Maneuver list", package 12 B). Costs are RECORD ONLY:
    nothing is spent automatically. extra keeps unknown future keys on save/load, never read."""
    mid: str                           # stable id (made from the name)
    name: str
    description: str = ""
    required_tags: Tuple[str, ...] = ()   # weapon group ids, weapon kind ids, the special tag "unarmed"
    tag_mode: str = "any"              # "any" (default) / "all"
    to_hit: int = 0                    # added to the weapon's main attack, this maneuver only
    damage: int = 0
    effects: Tuple[Effect, ...] = ()   # typed effects on this maneuver's attack only
    cost_actions: int = 0
    actions: Optional[int] = None      # package 83 B2: the actions of a press; None = usual (model/press.py), 0 = none
    cost_balance: int = 0
    cost_spirit: int = 0
    cost_reactions: int = 0            # record + availability check (package 22 A2)
    required_feat: str = ""            # feat id; unavailable unless the feat is owned
    condition_tag: str = "none"        # display only
    favorite: bool = False
    source: str = ""                   # free label: style / class / feat
    notes: str = ""
    extra: Dict[str, Any] = field(default_factory=dict)
    usage: Optional[Usage] = None      # charges and cooldown (package 14 B)
    required_group: str = ""           # package 79b: a maneuver a weapon group / style brings (model/group_sources.py)
    required_level: int = 0            # the level of that group from which it works; 0 = at once
    counts_attack: Optional[bool] = None   # package 80: an attack of the round; None = yes with weapon tags or a to-hit
    special: Optional[Special] = None  # package 83 C
    until_level: int = 0               # package 85: from this level of the group it is offered no more; 0 = never
    moves: bool = False                # package 87A M3: a press is a movement too
    icon: str = ""                     # package 87B: its picture ("" = of its weapon)
    module: str = ""                   # package 87C C4: only under this rule set (a technique of a common group); "" = always

    def __post_init__(self):
        freeze_fields(self, ("extra",))


@dataclass(frozen=True)
class GroupStance:
    """A stance a weapon group / style brings (package 79b): on the sheet it is a stance feat."""
    fid: str
    title: str = ""
    text: str = ""
    effects: Tuple[Effect, ...] = ()
    price: Tuple[Tuple[str, int], ...] = ()     # package 83 D2: what taking it costs, one of: (resource, amount)
    level: int = 0                     # package 87D N7: the level of the group it needs; 0 = at once
    kinds: Tuple[str, ...] = ()        # only with these weapon kinds in the hands; () = whatever is held


@dataclass(frozen=True)
class StyleLine:
    """Package 83 D1 (RULES/combat.md "Styles"): a line of a level of a style / weapon group. It works by itself from
    its level while a weapon of the style is in use (model/style_lines.py)."""
    lid: str
    name: str = ""
    level: int = 0                     # the level of the group from which it works; 0 = at once
    kinds: Tuple[str, ...] = ()        # only with these weapon kinds; () = every weapon of the group
    stance_only: bool = False          # only in a stance of the style
    stance_free: bool = False          # not bound by "the style works only in a stance"
    effects: Tuple[Effect, ...] = ()
    text: str = ""
    triggers: Tuple[Trigger, ...] = ()  # reminders on events or by hand, while it works
    until_level: int = 0               # package 85: from this level it works no more; 0 = never
    module: str = ""                   # package 87C C4: only under this rule set (a line of a common group); "" = always
    # package 87D
    qualified: bool = False            # only with a weapon one is qualified with in this group (no -4)
    props: Dict[str, Any] = field(default_factory=dict)     # what the weapon becomes (model/weapon_props.py)
    switches: Tuple[LineSwitch, ...] = ()
    after: Tuple[After, ...] = ()      # buttons under the last attack made with its weapons

    def __post_init__(self):
        freeze_fields(self, ("props",))


@dataclass(frozen=True)
class WeaponEntry:
    """Weapon proficiency node. weapon.name is the STABLE ID (parents use ids)."""
    weapon: Weapon
    title: str = ""                    # display name
    picks: Tuple[Pick, ...] = ()
    style: bool = False                # package 79b: a combat style (only the word shown; RULES/combat.md)
    maneuvers: Tuple[Maneuver, ...] = ()        # what the group brings (its catalog entry, copied when taken)
    stances: Tuple[GroupStance, ...] = ()
    pools: Tuple[PoolGrant, ...] = ()
    lines: Tuple[StyleLine, ...] = ()           # package 83 D1
    stance_only: bool = False                   # package 83 D2: the style works only in one of its stances
    module: str = ""                            # package 85: works only in this rule set; "" = in every one
    unarmed: bool = False                       # package 85: the bare hand works in it
    arms: Tuple[Tuple[str, int], ...] = ()      # package 87B B-1.7: (kind of weapon, the level it needs HERE): its own list

    @property
    def gid(self):
        return self.weapon.name

    def arm_level(self, kind):
        """The level this group needs with a weapon of the kind; None = the kind is not in its list."""
        return dict(self.arms).get(kind) if kind else None

    def works_in(self, ch):
        """False: the group is of another rule set than the character's (RULES/modules.md)."""
        return of_rules(ch, self.module)

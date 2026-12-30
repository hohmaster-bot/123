"""Character sheet as frozen data. Only BASE values are stored (D6, D18); everything derived (HP max, AC, load ...) is computed on
read in derived_view.py. Every entity has a stable id (D7). Changes go only through wp.commands (D5): they return a NEW Character."""
from dataclasses import dataclass, field, replace
from typing import Any, Dict, Optional, Tuple

from wp.core.damage import Pool
from wp.core.rerolls import Reroll
from wp.core.natural import NaturalAttack
from wp.core.resource_types import OwnCounter, PoolGrant, ResourcePool
from wp.core.triggers import Trigger, TriggerNote
from wp.core.effects import Effect, OneShot, Status
from wp.core.frozen import freeze_fields
from wp.core.injuries import Injury
from wp.core.pain import PainEntry, PainProfile
from wp.core.rest import Charge
from wp.core.skills import Skill
from wp.core.statuses import NegativeTraits
from wp.core.weapons import Pick, Weapon
from wp.model.class_types import AbilityMagic, ClassInfo, ClassNumber, Metamagic, QualificationAbility, SpellDamage, SpellStatus
from wp.model.experience import LevelRecord, XpEntry
from wp.model.source_row import SourceRow
from wp.model.hand_sets import HandSet
from wp.model.training_taken import TrainingTaken
from wp.model.maneuver_records import GroupStance, Maneuver, Special, StyleLine, Usage, WeaponEntry
from wp.model.notebook import Court, Drive, Lens, Quest, Quirk, Story
from wp.model.rule_set import Mechanics
from wp.model.small_records import Language, Seed, SpellUpgrade  # noqa: F401
from wp.model.template import Template, group_steps
from wp.model.asleep import Asleep
from wp.model.org_types import Organisation
from wp.rules_data import rules as rd

NAMED = "named:"                       # + item id: the node of a weapon trained by its own name (mastery.py)

ABILITIES = ("str", "dex", "con", "int", "wis", "cha")
DICT_FIELDS = ("abilities", "slots", "resources", "save_base", "save_stats", "char_settings", "save_override",
               "attack_sources", "round_uses", "combat_uses", "target_counts")


@dataclass(frozen=True)
class Ability:
    """Score = base + race + other bonuses (by source). Damage lowers the current
    value, permanent damage lowers the max (stats.md). Price uses base + race."""
    base: int = 10
    race: int = 0
    bonuses: Tuple[Tuple[str, int], ...] = ()   # (source, value): items, quirks...
    damage: int = 0
    permanent: int = 0
    # package 62: the drain (permanent) entries of the Injuries tab (when, points, text); their sum is `permanent`
    drain_notes: Tuple[Tuple[str, int, str], ...] = ()

    @property
    def score_max(self):
        return self.base + self.race + sum(v for _, v in self.bonuses) - self.permanent

    @property
    def current(self):
        return self.score_max - self.damage


WEAPON = "weapon"
SHIELD = "shield"
MISC = "misc"
AMMO = "ammo"


@dataclass(frozen=True)
class Item:
    iid: str                           # stable id
    name: str
    kind: str = ""                     # WEAPON / SHIELD / MISC / AMMO / "" (worn gear, bag item)
    equipped: bool = False             # worn on the doll (armor, ring, belt...)
    in_hands: bool = False             # held in the hands slot (weapon, shield, special item)
    hands: int = 0                     # hands needed in the hands slot: 0, 1 or 2 (gear.md)
    hand: str = ""                     # chosen hand while held: "left" / "right" ("" = by order, model/hands.py)
    carried: bool = True               # False = left at the base (no weight)
    armor: int = 0                     # worn armor bonus
    shield: int = 0                    # shield bonus to AC: only while in hands (gear.md)
    shield_type: str = ""              # shield card: "light" / "heavy" / "tower" ("" = not a shield)
    natural: int = 0
    max_dex: Optional[int] = None
    skill_penalty: int = 0             # armor penalty to Str/Dex skills (gear.md "Armor"), e.g. -2
    armor_type: str = ""               # armor category: "light" / "medium" / "heavy" (proficiency rank 1/2/3)
    touch_bonus: int = 0               # armor bonus to TOUCH AC only (catalog column "touch AC"), worn armor
    spell_penalty_mana: int = 0        # extra mana cost of every mana spell while worn / held (>= 0)
    spell_failure_pct: int = 0         # spell failure chance while worn / held, 0..100
    speed_penalty_ft: int = 0          # armor slowdown in ft (body_view.armor_slowdown, gear.md)
    durable: Optional[bool] = None     # loses at most 1 HP per attack; None = default (armor/shield yes)
    condition_tag: str = "none"        # display only: none / combat_only / out_of_combat_only
    weight_l: float = 0                # the weight of one in balks (package 72; the old name stays in the files)
    quantity: int = 1                  # how many (weight = unit weight * quantity; gear.md "Consumables", pkg 13 D)
    consumable: bool = False           # its QUANTITY is used up; at 0 "spent" (grey, weight 0; items.expendable)
    on_use_status: str = ""            # status id activated when the consumable is used
    on_use: Tuple[OneShot, ...] = ()   # package 73: the one-time part of a use: any counter, up or down
    throws: Tuple[SpellDamage, ...] = ()   # package 91: the dice its use throws at somebody ("1d6 cold"), copied by the press
    aftermath: str = ""                # package 56: a status id applied after the use (when on_use_status ends, or at once)
    aftermath_ask: bool = False        # package 56: False = applied automatically, True = a reminder with a button
    aftermath_rule: str = ""           # package 57: the duration rule of the aftermath (effects.AFTER_RULES)
    aftermath_n: int = 0               # package 57: its rounds / factor
    usage: Optional[Usage] = None      # charges and cooldown of the item (package 14 B, Q94)
    effects_off: Tuple[Effect, ...] = ()   # tab "not activated" (D17)
    effects_on: Tuple[Effect, ...] = ()    # tab "activated" (D17)
    activated: bool = False
    activation_day: int = 0            # spirit price for "day" (until the short rest); 0 = not set
    activation_decade: int = 0         # spirit price for "decade" (until the long rest); 0 = not set
    active_until: str = ""             # state while activated: "short" / "long"
    groups: Tuple[str, ...] = ()       # the weapon card (owner's table): weapon groups this weapon belongs to (any number)
    wkind: str = ""                    # weapon kind id = the catalog card id (a maneuver tag, package 12 B)
    icon: str = ""                     # weapon picture (package 79b); "" = the one of its weapon group
    required_level: int = 0            # qualification level (weapons.md), from the card's qualification
    qualification: str = ""            # qualification as written in the owner's table
    qualification_n: int = 0           # item qualification "Qualification N" (gear.md); 0 = none needed
    qualified: bool = False            # bought up to N at once (package 15); level = qualification_n when set
    qualification_bought: int = 0      # package 43 P4: the qualification level bought for THIS item (one level a step)
    qualification_abilities: Tuple[QualificationAbility, ...] = ()   # by level (package 43 P4, owner decision 3)
    finesse: bool = False              # column "F." of the table: finesse AND light (one flag, owner)
    price_sp: float = 0                  # the price, a plain number (package 70; the old name stays in the files)
    damage_small: str = ""             # dice, small size
    damage_medium: str = ""            # dice, medium size
    crit_range: int = 20               # lowest d20 that threatens
    crit_mult: int = 2
    keen: bool = False                 # property "keen": doubles the BASE crit range (combat.md)
    range_ft: int = 0
    dmg_type: str = ""                 # P / S / B
    damage_parts: Tuple[SpellDamage, ...] = ()   # package 73: more damage of this weapon ("+ 1d6 fire"), shown only
    durability: int = 0                # hardness (HD) typed by the author (base)
    hp: int = 0                        # item HP typed by the author (base)
    masterwork: bool = False           # (activated or not): weapon +1 to hit (enhancement), armor / shield skill penalty -1
    enchant: int = 0                   # enchantment level N (gear.md): weapon +N attack/damage/lucky, armor/shield +N; all: hardness +2N, HP +N
    hp_current: Optional[int] = None   # CURRENT item HP (None = at max); see wp/model/items.py
    destroyed: bool = False            # HP went below 0: destroyed for good (grey, cannot be activated)
    damage_small2: str = ""            # double weapon: second row (the other end)
    damage_medium2: str = ""
    double: bool = False               # double weapon (quarterstaff): two damage rows, one per end
    no_parry: bool = False             # cannot parry with it (spiked gauntlets = parry with an empty hand)
    damage_text: str = ""              # damage as written in the table when it is not a simple small/medium pair
    variable: Tuple[str, ...] = ()     # fields the table gives as "Vary." (left empty on purpose)
    attack_kind: str = "melee"         # weapon card: melee / ranged / thrown (package 17, attack_kind.py)
    slot: str = ""                     # doll slot id (wp/catalog/data/doll_slots.json); "" = no slot (package 16 E)
    ilvl: Optional[int] = None         # item level ILVL (doll.md); None = not given (package 21, Q133)
    base_slot_cost: int = 1            # base slots taken while left at the base (gear.md "Base"; grey items 0)
    mana_missing: int = 0              # package 86: a tower bonus still being made (0 = finished)
    base_buff: bool = False            # the checkbox "Nematerial'nyj" (package 70 A; package 44): a buff of the base
    source: str = ""                   # where it came from (loot, shop, template:<id>...), a label
    tags: Tuple[str, ...] = ()         # free tags ("trophy"; package 36, decision 13): tagged_base_slots:<tag>
    triggers: Tuple[Trigger, ...] = ()   # reminders on events or by hand (package 36, decision 6)
    rerolls: Tuple[Reroll, ...] = ()   # package 38 (decision 7): reroll charges this carrier grants
    pools: Tuple[PoolGrant, ...] = ()  # package 68: the resources this carrier brings (model/pool_sources.py)
    natural_attacks: Tuple[NaturalAttack, ...] = ()   # package 76: claws, a tail ... (model/natural.py)
    brand: str = ""                    # package 47 (Ranniag): the item brand; elsewhere shown "<name> [<brand>]"
    org: str = ""                      # package 84 A: the oid of an organisation of the character (the brand)
    pouch: bool = False                # package 52: in the unload (RULES/gear.md "Belt (unload)"); carried, weighs
    text: str = ""                     # package 52: the description (a base item "by agreement with the master" too)
    requirements: str = ""             # package 52 (owner): the requirements, free text (hover, form); never blocks
    requirements_met: bool = False     # package 52: the player's tick "the character meets the conditions"
    worn_slot: str = ""                # package 69: the doll slot it is worn in when that is not its own (slot stays)
    for_others: bool = False           # package 102, C2 (Q731): its use may be for another: "To another" beside "Use"; off at the start
    delete_when_empty: bool = False    # package 69: removed by itself at quantity 0 (default: stays, grey)
    attack_stat: str = ""              # package 79b: the stat to hit of the weapon; "" = the rule of its kind
    damage_stat: Optional[str] = None  # package 79b: of its damage ("none" or a stat id) and the multiplier;
    damage_mult: Optional[float] = None   # None = the rule of the kind / by the grip
    continues: str = ""                # package 85: the group a weapon trained by name continues; "" = automatic
    reload: Optional[int] = None       # package 87D: the actions of loading it; None = by its group, 0 = never empty
    unloaded: bool = False             # shot and not loaded again (combat state)
    str_rating: Optional[int] = None   # a bow made for this Str modifier: less = -2, damage + Str up to it; None = none
    weak_str: bool = False             # package 93: a negative Str modifier counts to hit and damage (the bows of Ranniag)
    masterwork_crit: int = 0           # package 93: the crit of a masterwork one starts here; 0 = as usual
    parry_hardness: int = 0            # package 93: its hardness is so much higher against the damage of a parry
    twf_trained: bool = False          # package 93: its two ends need no feat for two weapons
    hidden_techniques: Tuple[str, ...] = ()   # package 94: its techniques the player put away (commands/main_cmds.py)
    maneuvers: Tuple[Maneuver, ...] = ()      # package 99: the special attacks it brings (model/thing_sources.py)
    maneuvers_on: bool = False                # ... only while it is activated


@dataclass(frozen=True)
class AttackRecord:
    """Attack record = weapon + chosen weapon group + grip + attack stat (owner)."""
    rid: str                           # stable id
    item: str                          # item iid, or "unarmed"
    group: str                         # weapon group (mastery node id) giving the bonuses
    grip: str = "one"                  # "one" / "off" / "two"
    stat: str = ""                     # attack stat; "" = default (Str, Finesse rules)
    primary: bool = False
    twf: bool = False                  # "combination of two attacks" toggle (two-weapon fighting)
    twf_off: str = ""                  # off-hand record id; "" = the other end of a double weapon
    main_hand: str = ""                # left / right: the hand this record is the MAIN hand for ("" = hands.main_default)
    usage: Optional[Usage] = None      # charges and cooldown (package 14 B)
    iterative_step: Optional[int] = None   # own iterative step (e.g. -3); None = rules_settings (package 16 C)
    cost_reactions: int = 0            # reactions spent by use_attack (attack of opportunity...; package 22 A2)
    cost_actions: int = 0              # > 0: what a press spends instead of the usual 1 (package 83 B)
    actions: Optional[int] = None      # package 83 B2: the actions of a press; None = usual (model/press.py), 0 = none
    kind: str = ""                     # melee / ranged / thrown; "" = the weapon card's attack_kind (package 17)
    damage_stat: Optional[str] = None  # "none" or a stat id; None = the kind's default (stat = the attack stat)
    damage_mult: Optional[float] = None   # multiplier of the damage stat; None = the kind's default / the grip


@dataclass(frozen=True)
class RulesSettings:
    """Rule switches as DATA (RULES/resources.md "Rule switches", package 14 G)."""
    ignore_pain: bool = False          # pain gives no penalties (the pain count itself stays)
    ignore_negative_morale: bool = False   # a negative morale scale counts as 0
    speed_multiplier: Any = 1          # derived speed = floor(speed * multiplier)
    rest_regen_multiplier: Any = 1     # HP regenerated by a rest: floor(gain * multiplier) + bonus
    rest_regen_bonus: int = 0
    hp_regen_per_tick: int = 0         # HP healed every zero-initiative tick
    overload_enabled: bool = True      # False: the overload counter is never applied and never blocks regen
    log_limit: int = 0                 # journal: keep the last N entries (0 = unlimited, package 14 H)
    iterative_step: int = -5           # iterative attack penalty per step (combat.md, package 16 C)
    ranged_attack_stat: str = "dex"    # attack kinds (combat.md, package 17): defaults per kind
    ranged_damage_stat: str = "none"
    ranged_damage_mult: Any = 1
    thrown_attack_stat: str = "dex"
    thrown_damage_stat: str = "str"
    thrown_damage_mult: Any = 1
    damage_order: Tuple[str, ...] = ("percent", "flat", "modifier")   # damage steps (defense.md, package 17)
    constants: Dict[str, Any] = field(default_factory=dict)   # rule constant overrides {id: value} (package 20, D23)

    def __post_init__(self):
        freeze_fields(self, ("constants",))


@dataclass(frozen=True)
class Spell:
    """A learned spell (package 15; a minimal record: the spell list itself is a later package)."""
    spid: str
    name: str
    circle: int = 0
    source: str = "training"
    cost: int = 0
    upgrades: Tuple[SpellUpgrade, ...] = ()
    damage: Tuple[SpellDamage, ...] = ()   # damage components (package 25 F)
    moves: bool = False                # package 87A M3: a press is a movement too
    cost_actions: int = 0              # > 0: what a cast spends instead of its casting time (package 83 B)
    actions: Optional[int] = None      # package 83 B2: the actions of a cast; None = usual, 0 = none
    classes: Tuple[str, ...] = ()      # package 42 P4: the classes of the catalog entry (text labels, no mechanics)
    text: str = ""                     # package 42 P4: the spell text (the catalog description)
    # package 53: the spell card (copied from the catalog entry, the player may change it: Edit) and an own mana cost
    school: str = ""
    casting_time: str = ""
    components: str = ""
    range: str = ""
    target: str = ""
    area: str = ""
    duration: str = ""
    save: str = ""
    sr: str = ""
    book: str = ""
    levels: str = ""                   # the class levels of the catalog spell, text ("sorcerer/wizard 2, magus 2")
    mana_cost: Optional[int] = None    # None = the circle table (classes_magic.md "Spell cost"); a typed own cost
    status_block: Tuple[SpellStatus, ...] = ()   # package 56: the statuses the spell gives (its own card)
    # package 80 (RULES/spells.md "Another cost"): "" = mana; "charges" (its own, usage) or "pool:<id>:<n>" /
    # "grant:<id>:<n>" (a resource of the sheet / the one the spell brings, pools)
    use_cost: str = ""
    usage: Optional[Usage] = None
    pools: Tuple[PoolGrant, ...] = ()
    counts_attack: Optional[bool] = None   # package 87B: the tag "attack" (the row of attacks); None = by its roll to hit
    hit: str = ""                      # package 87A2 C: the roll to hit: "" none / ranged_touch / melee_touch / ranged / melee


@dataclass(frozen=True)
class Feat:
    fid: str                           # catalog template id (stable)
    title: str = ""
    flags: Tuple[str, ...] = ()        # copied from the template, e.g. ("finesse",)
    source: str = "training"
    cost: int = 0
    condition_tag: str = "none"        # display only: none / combat_only / out_of_combat_only
    effects: Tuple[Effect, ...] = ()   # permanent while the feat is owned (same structure as statuses)
    triggers: Tuple[Trigger, ...] = ()   # package 36 (decision 6)
    rerolls: Tuple[Reroll, ...] = ()   # package 38 (decision 7): reroll charges this carrier grants
    pools: Tuple[PoolGrant, ...] = ()  # package 68: the resources this carrier brings (model/pool_sources.py)
    natural_attacks: Tuple[NaturalAttack, ...] = ()   # package 76: claws, a tail ... (model/natural.py)
    held_by: str = ""                  # package 36 (decision 14): feat:<id> / item:<id> / quirk:<id> / status:<id> / text:<what>; "" = nothing
    held_kept: bool = True             # a text holder: kept (the manual checkbox)
    text: str = ""                     # the ability text (race abilities; narrative rules are text only)
    needs: str = ""                    # package 36: the ability this one needs (a chain: fly -> good flight)
    usage: Optional[Usage] = None      # charges and cooldown (package 14 B)
    granted_maneuvers: Tuple[str, ...] = ()   # maneuver ids (used from package 12)
    is_stance: bool = False            # a stance: its effects apply only while it is the active stance (Q74)
    moves: bool = False                # package 87A M3: a press of its button is a movement too
    cost_reactions: int = 0            # reactions the feat's use costs: a record (package 22 A2)
    brought: Tuple[str, ...] = ()      # package 40 (decision 2): what taking this ability added: "<collection>:<id>"
                                       # (statuses, pools, quirks, languages, feats) and "base_speed:<old feet>"
    type_tags: Tuple[str, ...] = ()    # package 40 (decision 1): the type tags a race base ability gives
    # package 45 (RULES/classes.md): class abilities of the catalog; the app warns, never blocks
    group: str = ""                    # a choice group (approach, school, bond item, bond creature, secret)
    pick: str = ""                     # how many of the group: a formula over the level ("1", "3 + level / 2")
    min_level: int = 0                 # the lowest class level the option is for (warned below it)
    points: int = 1                    # package 89B: what the option takes of the pick of its group
    limit: str = ""                    # how many times a repeatable option may be taken (a formula; "" = no limit)
    class_level: int = 0               # the class level that gives the ability (0 = not tied to a level)
    numbers: Tuple[ClassNumber, ...] = ()   # formula numbers the ability shows (approach DC ...)
    excludes: Tuple[str, ...] = ()     # abilities this one takes away (Vostochny koldun -> Pryamoy kontakt): warned
    option: str = ""                   # package 46 (owner Q342 "rezh'"): the choice option the ability is cut from
                                       # (an approach, a school ...): every ability of one option counts once in its group
    choice_kind: str = ""              # package 48: what the player chooses for the ability ("skill"; "" = nothing)
    choice: str = ""                   # package 48: the pick (a skill name): effects "skill:@choice" aim at it
    choice_tier: str = ""              # package 49 (Q365): the tier the chosen skill counts as ("specialized")
    actives: Tuple[Any, ...] = ()      # package 49 (D-C3): ClassActive panel buttons (wp/model/class_types.py)
    metamagic: Optional[Metamagic] = None   # package 54 (owner decision 3): a metamagic feat (cast with it)
    magic: Optional[AbilityMagic] = None    # package 93: the slot / mana tables of a class ability
    at_start: bool = False             # package 83 (D3): offered in the strip when a combat starts
    stance_price: Tuple[Tuple[str, int], ...] = ()   # package 83 D2: what taking the stance costs, one of them
    grants: Tuple[Tuple[str, str], ...] = ()   # package 87A2: a given proficiency grade, ("armor", "light") (model/grades.py)
    choice_options: Tuple[str, ...] = ()   # package 87A2: what the player chooses from (choice_kind "list")
    rest_note: str = ""                # package 87B: a rule of the player at his rests, said in the windows of both rests
    creatures: Tuple[Any, ...] = ()    # package 89A A7: the cards it calls (summon_types.Creature, cid = the key)
    choice_was: int = -1               # package 87C G5: the level the chosen weapon had then (model/group_gift.py); -1 = not kept
    each_cycle: Tuple[str, ...] = ()   # package 87C: (the status that says "done in this cycle", the one that comes when it was not)
    on_still: Tuple[Tuple[str, str], ...] = ()   # package 88: ("status", its id), ("amount", a formula), ("condition", ...): what a
                                       # round without a movement gives at its end (model/gauge.py)
    choice_own: bool = False           # package 88: the player may write a word of his own instead of one of the list
    bond: Tuple[Tuple[str, str], ...] = ()   # package 88: what a bound animal has from it (model/creature_bond.py)
    names_choice: str = ""             # package 88: "Enemy": its statuses and buttons of that name are called "Enemy: <the choice>"
    after: Tuple[Any, ...] = ()        # package 88: its buttons under the last attack (maneuver_records.After)
    does: str = ""                     # package 87A2: counts / throws / casts / pays / text: what the program does with it


@dataclass(frozen=True)
class LogEntry:
    """Journal entry (package 14 H): ids and numbers only, no texts; package 64 (Q448): `names` = the names the player
    gave the records its id params name (an item, a status, a spell ...), kept so a removed record still reads by
    name (user data, not UI texts: the line words come from wp/i18n, wp/app/journal_text.py)."""
    seq: int = 0                       # order counter (Character.log_seq)
    command: str = ""                  # command id
    kind: str = ""                     # item / spell / damage / heal / status / charges / rest / injury / stance / combat / other
    params: Dict[str, Any] = field(default_factory=dict)
    result: Dict[str, Any] = field(default_factory=dict)
    round: int = 0                     # combat round (0 = not in combat)
    at: str = ""                       # time stamp of the Session clock (package 27 E; "" without a Session)
    names: Dict[str, Any] = field(default_factory=dict)   # package 64 (Q448): param -> the record's own name

    def __post_init__(self):
        freeze_fields(self, ("params", "result", "names"))


@dataclass(frozen=True)
class Character:
    level: int = 1
    bab: int = 0                       # base attack bonus (base value, class progression by hand)
    abilities: Dict[str, Ability] = field(default_factory=lambda: {a: Ability() for a in ABILITIES})
    # HP: hit die results entered by hand (progression.md)
    hp_rolls: Tuple[int, ...] = (rd.default("new.hit_die"),)   # hit-die HP per level: level 1 = the die max
    hit_die: int = rd.default("new.hit_die")   # class hit die (cap for each roll and for training HP)
    hp_race: int = 0                   # race bonus to max HP (may be 0)
    hp_bonus: int = 0                  # other bonuses to max HP (feats, class, quirks, items)
    hp_current: int = rd.default("new.hit_die")
    temp_hp: int = 0
    temp_hp_spent: int = 0             # own effect temp HP already used (target temp_hp, package 35)
    journal_notes: int = 0             # journal notes written (journal_note; the text is in its journal line, pkg 35)
    balance_current: int = 0           # balance / BP (maxima derived)
    balance_bonus: int = 0             # race, class, other
    balance_regen_bonus: int = 0
    bp_current: int = 0                # may be above max: "overcap" (narrative BP...), package 8 C
    bp_bonus: int = 0
    # spirit: max derived ((level + Cha mod) * 5, min 0, + bonuses by source; package 61)
    spirit_current: int = 0
    spirit_bonuses: Tuple[Tuple[str, int], ...] = ()
    # pools with a max typed by hand (class tables)
    mana: Pool = Pool(0, 0)
    mana_enabled: bool = False
    caster: Optional[str] = None       # magic.MAGE / magic.SLOTS / None
    divine_slots: bool = False         # slots are divine casts (short rest option "divine casts")
    spell_failure_mode: str = ""       # "cancel" / "zero_balance"; "" = default (divine: zero_balance)
    slots: Dict[int, Pool] = field(default_factory=dict)
    resources: Dict[str, Pool] = field(default_factory=dict)
    charges: Tuple[Charge, ...] = ()
    comfort_current: int = 0
    comfort_bonus: int = 0
    attention: int = 0                 # no maximum (narrative.md)
    attention_course: int = 0          # +1 per 200 training: adds to every attention conversion (package 15); since 87A only
                                       # what was bought before and is not shared out yet (model/attention.py)
    attention_courses: Dict[str, int] = field(default_factory=dict)     # package 87A: the course of each exchange
    drives: Tuple[Drive, ...] = ()     # narrative drives, level 0..5 (package 16 F)
    quests: Tuple[Quest, ...] = ()
    stories: Tuple[Story, ...] = ()
    courts: Tuple[Court, ...] = ()
    quirks: Tuple[Quirk, ...] = ()
    lenses: Tuple[Lens, ...] = ()
    templates: Tuple[Template, ...] = ()   # ability sources with effects, dice, feats, pools, statuses (pkg 16 G6)
    organisations: Tuple[Organisation, ...] = ()   # package 84 A: the brands taken, with the ticked lines
    base_points_tenths: int = 0        # fractional base points from attention option 4, in tenths (10 = 1 slot)
    # pain, trauma, overload
    pain: Tuple[PainEntry, ...] = ()
    pain_profile: PainProfile = PainProfile()
    trauma: int = 0
    overload: int = 0
    absorbers: Tuple[str, ...] = ()    # temp-HP analogs in order, e.g. ("mana",)
    statuses: Tuple[Status, ...] = ()  # states
    injuries: Tuple[Injury, ...] = ()
    injury_counter: int = 0            # last number used in an injury id; never goes down (Q75)
    negative_state: Optional[str] = None
    traits: NegativeTraits = NegativeTraits()
    in_combat: bool = False
    morale_scale: int = 0
    combat_ot_start: Optional[int] = None   # package 93: OT when this combat began; None = not known (a combat of an old file)
    combat_ot_gained: int = 0          # package 94 C3: the OT that came in this combat; spending never lowers it
    fight_morale: Optional[int] = None      # the morale the last combat ended with, until the next one begins
    fight_ot: Optional[int] = None          # the OT that came in the last combat
    combat_morale_peak: int = 0        # package 38: the largest |morale| of this combat (comfort per fight); 0 at start
    # gear, mastery, skills, training
    items: Tuple[Item, ...] = ()
    weapons: Tuple[WeaponEntry, ...] = ()
    skills: Tuple[Skill, ...] = ()
    feats: Tuple[Feat, ...] = ()
    attacks: Tuple[AttackRecord, ...] = ()
    maneuvers: Tuple[Maneuver, ...] = ()
    pools: Tuple[ResourcePool, ...] = ()   # resource pools (package 13 C)
    counters: Tuple[OwnCounter, ...] = ()  # package 68: the player's own counters, in his order
    rules_settings: RulesSettings = RulesSettings()   # rule switches as data (package 14 G)
    char_settings: Dict[str, Any] = field(default_factory=dict)   # character-bound settings (package 19, D13)
    balance_cap_hits: int = 0          # hits this combat that lowered the balance cap (homerule)
    balance_cap_start: Optional[int] = None   # balance cap taken at start_combat (snapshot); None = live
    ov_craft: int = 0                  # package 86: time points only for craft, drives and lenses (burn with OV)
    ov: int = 0                        # time points (OV), no cap
    languages: Tuple[Language, ...] = ()
    reactions: int = rd.default("new.reactions")   # +1 reaction for 200 * the new number (package 15)
    reactions_current: Optional[int] = None   # reactions left this round; None = all (package 22 A2)
    actions_current: Optional[int] = None     # actions left this turn; None = all (package 26 A)
    casting: Dict[str, Any] = field(default_factory=dict)   # package 99: a cast of one round: spid, name, left (actions), calls (JSON)
    seeds: Tuple[Seed, ...] = ()
    spells: Tuple[Spell, ...] = ()
    professionalism: int = 0           # professionalism purchases (package 45, owner Q105: at most <level> times)
    shield_grade: str = "none"
    armor_grade: str = "none"
    training: int = rd.default("training.start")
    base_slots: int = rd.default("training.base_start")
    size: str = "medium"               # race size: small / medium / large (mods derived, combat.md)
    base_speed: int = rd.default("speed.base_ft")   # race base speed in feet (derived = base + bonuses)
    save_base: Dict[str, int] = field(default_factory=lambda: {"fort": 0, "ref": 0, "will": 0})  # class table, by hand
    save_stats: Dict[str, str] = field(default_factory=lambda: {"fort": "con", "ref": "dex", "will": "wis"})
    active_stance: Optional[str] = None   # feat id of the active stance (combat.md "Stances", Q74)
    slots_spent: Dict[int, int] = field(default_factory=dict)   # package 93: spent slots of an ability table
    ignore_bag_weight: bool = False    # bag weight not counted (gear.md "drop bag" button, package 8 E)
    coins: float = 0                   # the line "Den'gi", one plain number (package 70, model/money.py; may be below 0)
    food_count: int = 0                # package 69: pieces of food in the bag
    food_weight_l: float = 0           # package 69: the weight of ONE piece (balks); load += count * this
    log: Tuple[LogEntry, ...] = ()
    log_seq: int = 0                   # last journal order number (package 14 H)
    combat_round: int = 0              # 1 at start_combat, +1 per tick in combat, 0 out of combat
    iterative_count: int = 0           # attacks used in this round's series (package 16 C); tick / end_combat: 0
    moves_round: int = 0               # package 87A M1: the movements of this round (model/movement.py); 0 out of combat
    moves_last_round: int = 0          # and of the round before
    round_uses: Dict[str, int] = field(default_factory=dict)      # technique id -> its presses in this round
    combat_uses: Dict[str, int] = field(default_factory=dict)     # package 87D N11: ... in this combat
    target_counts: Dict[str, int] = field(default_factory=dict)   # technique id -> the last number of targets asked for
    hand_sets: Tuple[HandSet, ...] = ()   # package 87B B-1.12: remembered hands (commands/arm_cmds.py)
    start_strip: bool = False          # package 83 D3: the strip "a battle starts" is open (model/start_strip.py)
    start_used: Tuple[str, ...] = ()   # the pressed buttons of that strip
    class_id: str = ""                 # one class (package 25 B); "" = no class: BAB / saves typed by hand as before
    class_info: Optional[ClassInfo] = None   # snapshot of the class catalog entry (set_class)
    bab_override: Optional[int] = None # with a class: a hand-typed BAB wins over the class value
    save_override: Dict[str, int] = field(default_factory=dict)   # with a class: hand-typed base saves win
    attack_sources: Dict[str, str] = field(default_factory=dict)  # melee / ranged -> stat id or "record:<rid>" (pkg 30)
    favorites: Tuple[str, ...] = ()    # favourite abilities "kind:id" (feat / item / attack / maneuver / spell, pkg 30)
    xp_log: Tuple[XpEntry, ...] = ()   # experience entries (package 26 C); the total is derived
    xp_counter: int = 0                # last experience / level history id number (never reused)
    level_history: Tuple[LevelRecord, ...] = ()   # written by level_up
    source_rows: Tuple[SourceRow, ...] = ()   # manual source rows of sheet numbers (package 34, model/sources.py)
    manual_conditions: Tuple[str, ...] = ()   # package 36 (decision 7): the ticked manual conditions (their texts)
    trigger_notes: Tuple[TriggerNote, ...] = ()   # package 36 (decision 6): fired triggers, kept until handled
    trigger_counter: int = 0           # last trigger note number (never reused)
    race_id: str = ""                  # package 36: the race taken (its entries carry source "race:<id>")
    race_info: str = ""                # package 36: the snapshot of the taken race entry (JSON text, model/races.py)
    race_name: str = ""                # package 40 (decision 4): the race is a free name the player writes
    name: str = ""                     # package 42 (decision 3): the character name; "" = not stored (old): the file name is shown
    bp_long_rest_only: int = 0         # package 37: BP spent with restore_only long_rest: the short rest leaves them
    trainings: Tuple[TrainingTaken, ...] = ()   # package 37: catalog trainings bought (units, model/trainings.py)
    mechanics: Mechanics = Mechanics()   # package 47: the rule set (default Classic; model/rule_set.py)
    energy_lost: int = 0               # package 47 (Ranniag exhaustion): balance max lost to combat hits, kept
    creatures: Tuple[Any, ...] = ()    # package 48: the summons (model/summon_types.Creature; RULES/summons.md)
    creature_counter: int = 0          # last creature id number (never reused)
    asleep: Asleep = Asleep()          # package 87C: what a style of another rule set keeps (model/asleep.py)
    hidden_techniques: Tuple[str, ...] = ()   # package 94: put away by the player (commands/main_cmds.py hide_technique)

    def __post_init__(self):
        # dict fields are read-only mappings (package 16 A7): no in-place change without a command
        freeze_fields(self, DICT_FIELDS)

    def ability(self, name):
        return self.abilities[name]

    def item(self, iid):
        for it in self.items:
            if it.iid == iid:
                return it
        raise KeyError("no item with id %r" % (iid,))

    def weapon_catalog(self):
        """{stable id: core Weapon} for wp.core.weapons functions. Package 85: the parents of a named weapon are the
        groups the thing has NOW (computed here and nowhere else); the stored ones count when the thing is gone."""
        out = {e.weapon.name: e.weapon for e in self.weapons}
        for it in self.items:
            wid = NAMED + it.iid
            if wid in out and out[wid].parents != tuple(it.groups):
                out[wid] = replace(out[wid], parents=tuple(it.groups))
        for wid in [w for w in out if w.startswith(NAMED) and "@" in w]:      # package 102, A12: the kind stands between the weapon and its one group
            key, _s, gid = wid[len(NAMED):].partition("@")
            it = next((x for x in self.items if x.iid == key), None)
            own = (it.wkind, it.source.removeprefix("catalog:")) if it is not None else ()
            kinds = tuple(dict.fromkeys(k for k in ("%skind:%s@%s" % (NAMED, x, gid) for x in own if x) if k in out))
            if out[wid].parents != kinds + (gid,):
                out[wid] = replace(out[wid], parents=kinds + (gid,))
        for wid in out if self.templates else ():            # package 87C G5: the steps a template gives count like trained ones
            more = group_steps(self, wid)
            if more:
                out[wid] = replace(out[wid], grades=out[wid].grades + more)
        return out

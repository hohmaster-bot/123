"""The summons records (package 48 P3, RULES/summons.md [OWNER]): base values only (D6).

A creature is a LIGHT card: no training, XP or levels. Every number of the card is a text: a plain number ("12") or a
formula of the owner's level ("2 * level", "lvl + 3"; wp/core/formula.py); it is computed on read by
wp/model/summons.py and never written back. The current HP is the one stored number (it may go to 0 or below: the
card is flagged, never removed).
- Creature: the card on the character (Character.creatures), id made by the program ("cr<N>").
- CreatureAttack: an attack line (text) with optional numbers (bonus, damage dice, the BAB of a companion).
- CreatureSkill: a skill name and its bonus. CreatureLine: another defence (DR, SR, resistance ...) or offensive
  ability set by hand (a name and a value text).
- Special abilities reuse the existing records: Feat (text, usage charges, effects) and Status (buffs with their
  duration); the companion inventory reuses Item (barding = an equipped item with an armor bonus).
Package 89A: a formula reads every number of the OWNER ("int_mod", "bab", "taken:<ability>") and the creature's own scores
("own:str_mod"); a formula stands in braces inside a dice text ("{level / 2}d6+{own:str_mod}").
A template is a catalog entry of the kind summon_templates (plain JSON, the same field names; wp/model/summons.py
converts both ways).
"""
from dataclasses import dataclass, field
from typing import Dict, Optional, Tuple

from wp.core.effects import Status
from wp.core.frozen import freeze_fields
from wp.model.character import Feat, Item

SIMPLE, COMPANION = "simple", "companion"
TIERS = (SIMPLE, COMPANION)
REFERENCE = "reference"                # package 89A A5: the small card of a thing that lives shortly (Creature.card)
ORIGINS = ("spell", "item", "race", "class", "own")
MELEE, RANGED = "melee", "ranged"
SAVES = ("fort", "ref", "will")


@dataclass(frozen=True)
class CreatureAttack:
    name: str = ""
    text: str = ""                     # the attack line as the player writes it ("Bite, 1d6+2")
    kind: str = MELEE                  # melee / ranged
    bonus: str = ""                    # optional attack number: a number or a formula ("" = text only)
    damage: str = ""                   # damage dice text (never rolled, D41)
    from_bab: bool = False             # companion add-on: the attack number = the creature BAB + bonus
    # package 89A A4: what a press needs to be a throw
    dtype: str = ""                    # the damage type ("" = not said)
    actions: int = 1                   # the actions of one press in combat
    touch: bool = False                # against the touch AC (said in the text of the throw)
    save: str = ""                     # fort / ref / will: the save of the enemy ("" = none)
    dc: str = ""                       # its DC: a number or a formula
    crit_range: int = 0                # 19 = 19-20; 0 = the default of the rules
    crit_mult: int = 0                 # 0 = the default of the rules
    note: str = ""                     # words after the damage
    spends: bool = False               # package 89B: one piece of the card is gone after this throw (a mine, an overload)
    bursts: bool = False               # package 89B: a piece is gone with the DAMAGE of it (a drone that hits once)
    when: str = ""                     # package 89B: a formula; the line is there only while it is above 0


@dataclass(frozen=True)
class CreatureSkill:
    name: str = ""
    bonus: str = "0"                   # a number or a formula


@dataclass(frozen=True)
class CreatureLine:
    name: str = ""                     # "DR", "SR", "fire resistance", "poison" ...
    value: str = ""                    # text or a number, shown as written
    when: str = ""                     # package 89B: a formula; the line is there only while it is above 0


@dataclass(frozen=True)
class Creature:
    cid: str = ""                      # made by the program
    name: str = ""
    picture: str = ""                  # an image path (the UI shows it)
    tier: str = SIMPLE                 # simple: text attacks, no inventory; companion: + the add-ons below
    origin_kind: str = "own"           # spell / item / race / class / own
    origin: str = ""                   # the LINK LABEL of the source (a spell / item / ability name), text
    template: str = ""                 # the template id it was summoned from ("" = an own creature)
    module: str = ""                   # the module of its template ("" = none)
    hp_max: str = "0"
    hit_dice: str = ""                 # package 94B: "3d8" ("" = not known): a beast throws them when it comes
    hp_current: int = 0                # may be 0 or below: flagged red, never removed
    ac: str = "10"                     # AC of every cell without its own value
    ac_cells: Dict[str, str] = field(default_factory=dict)   # AC cell id ("1".."9", not "5") -> its own value
    touch: str = ""
    flat_footed: str = ""
    saves: Dict[str, str] = field(default_factory=dict)      # fort / ref / will -> value
    cmd: str = ""
    cmb: str = ""
    speeds: Dict[str, str] = field(default_factory=dict)     # "land" / "fly" / "swim" ... -> feet
    attacks: Tuple[CreatureAttack, ...] = ()
    skills: Tuple[CreatureSkill, ...] = ()
    defences: Tuple[CreatureLine, ...] = ()   # other defences set by hand
    offences: Tuple[CreatureLine, ...] = ()   # other offensive abilities set by hand
    feats: Tuple[Feat, ...] = ()       # special abilities (text, charges, effects)
    statuses: Tuple[Status, ...] = ()  # buffs on the creature
    rounds: int = 0                    # lifetime in rounds (0 = none: active while it is active)
    rounds_left: int = 0
    active: bool = True                # the term ended -> inactive (kept, a reminder)
    # companion add-ons (tier companion; ignored for a simple creature)
    bab: str = ""                      # "" = none; a number or a formula of the owner's level
    inventory: Tuple[Item, ...] = ()   # equipped items give their armor / effects (barding)
    gear: bool = False                 # uses weapons / armor
    proficiency: str = ""              # text
    notes: str = ""
    # package 89A (RULES/summons.md "Playing a creature"): what was spent is stored, never what is left
    actions: Optional[int] = None      # its own actions a round; None = 3 like a player, 0 = the owner spends his own
    actions_used: int = 0
    reactions: Optional[int] = None    # package 93: its own reactions a round; None = 1 like a player
    reactions_used: int = 0
    attacks_made: int = 0              # its own row of attacks in this round
    throws_made: int = 0               # its other throws in this round (they stand in the combat log)
    stats: Dict[str, str] = field(default_factory=dict)      # optional scores ("str": "14"); formulas: own:str_mod
    balance: str = ""                  # its balance maximum ("" = it has none)
    balance_current: int = 0
    card: str = ""                     # "" = a creature, "reference" = a reference card (A5)
    count: int = 1                     # pieces of a reference card
    link: str = ""                     # "<ability id>/<key>": the card follows this ability (A7)
    # package 89B (RULES/summons.md "A creature with things and a shared mode")
    keeps: bool = False                # one creature: called again it is as it was; destroyed it is back after a long rest
    single: bool = False               # one at a time: called again the old one is replaced
    shares: str = ""                   # the tag of a mode of the owner: its effects always act on the creature
    weight_off: str = ""               # what it weighs in the bag while it is off (a formula)
    size: str = ""                     # "" = medium: the dice of the weapon it holds
    bigger: str = ""                   # a formula: so many categories larger than that
    gear_if: str = ""                  # a formula: above 0 = it may use the things of the owner
    apart: bool = False                # called again a new card comes, never one more piece (each has its own weapon)
    pay: Dict[str, str] = field(default_factory=dict)   # {"pool", "amount", "every"}: paid by itself after so many rounds
    lasted: int = 0                    # the rounds since it was called
    every_turn: bool = False           # a reminder at the start of every round of a combat
    most: str = ""                     # a formula: more pieces than that at once are marked on the card
    loses_dex: bool = True             # package 91: from behind, flanked, flat-footed it loses Dex and dodge; off = never
    cr: str = ""                       # package 88: its challenge rating, words of the player ("1/2"); "" = not said
    bond: str = ""                     # the ability of the owner it is bound to (model/creature_bond.py); "" = none
    changed: Tuple[str, ...] = ()      # the fields the player changed by hand over the ability
    morale_on: bool = False            # package 95: the morale of the owner acts on its rolls
    pain_on: bool = False              # package 95: its own pain acts on its rolls
    pain: int = 0                      # its own pain, a number of the player
    temp_hp: int = 0                   # package 96 (Q698): temporary HP a spell gave it by dice; till the short rest, like those of the hero
    temp_hp_spent: int = 0             # queue task 40: used up of the temporary HP its effects give by a plain number

    def __post_init__(self):
        freeze_fields(self, ("ac_cells", "saves", "speeds", "stats", "pay"))

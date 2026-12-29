"""Records of package 25 (stored on the Character; registered in wp/storage/character_io.py).

ClassInfo: the snapshot of a class catalog entry (kind "classes") taken by set_class (like add_feat copies a feat):
the character file keeps working without the catalog; set_class again picks up catalog edits (assumption Q168).
QualificationAbility: a "qualification ability" of an item (package 43 P4, owner decision 3; earlier "hidden property",
package 25 D): its text is always shown; it acts at its LEVEL once the item's qualification of that level is bought, only
while the item is worn or held, independently of the item's activation tabs (wp/model/items.py).
SpellDamage: one damage component of a spell (no dice rolled by the app).
ClassNumber: a named number a class ability shows (package 45, RULES/classes.md D-C1 "formula numbers"): a formula over
the sheet (level, stat modifiers, overload, professionalism, pool:<id> ...), computed on read, never stored.
"""
from dataclasses import dataclass, field
from typing import Any, Dict, Optional, Tuple

from wp.core.effects import Effect
from wp.core.frozen import freeze_fields

GOOD = "good"
MEDIUM = "medium"
POOR = "poor"
SAVES = ("fort", "ref", "will")


@dataclass(frozen=True)
class ClassInfo:
    cid: str
    name: str = ""
    hit_die: int = 0                   # 0 = keep Character.hit_die
    bab_growth: str = MEDIUM           # good / medium / poor (factor table: constant class.bab_factor)
    saves: Dict[str, str] = field(default_factory=lambda: {"fort": POOR, "ref": POOR, "will": POOR})
    spellbook: bool = False            # spells at half price by default (learn_spell)
    divine: bool = False               # divine caster: spell failure mode default zero_balance
    spell_failure_mode: str = ""       # "" = by the divine flag
    own_professionalism: bool = False  # the class has its own professionalism: the 300 option is refused
    notes: str = ""
    # package 45 (RULES/classes.md, owner D-C1): the class catalog of the owner texts
    typed_numbers: bool = False        # BAB / saves / mana are typed by the player (no level tables, D-C1)
    professionalism_text: str = ""     # the class professionalism text (its numbers are class numbers)
    module: str = ""
    spells_known: Dict[str, Tuple[int, ...]] = field(default_factory=dict)   # level -> known spells per circle 0..9
    # package 51 (owner Q380: "Mana - eto istochnik iz klassa. Kak i BBA, kak i bazovye spasbroski"): the numbers of the
    # class record the player types (D-C1); BAB / saves count for a typed_numbers class, mana / caster for any class
    bab: int = 0
    fort: int = 0
    ref: int = 0
    will: int = 0
    caster: str = ""                   # "" / magic.MAGE / magic.SLOTS
    mana: int = 0                      # the class mana (added to the mana max)
    cantrip_charge: str = ""           # "feat:<id>": the ability whose charges are the cantrips a day (cast_spell circle 0)
    # package 54 (owner: "volshebniku, koldunu i otstupniku daetsya raznyj prirost krugov i many s urovnem"): the level
    # tables of the class text (index 0 = level 1) and the player's own setup without the catalog (set_class_magic)
    circle_table: Tuple[int, ...] = ()       # the max spell circle per level (column "Krug zaklinanij")
    mana_table: Tuple[int, ...] = ()         # the class mana per level (column "Magicheskaya energiya")
    progression: str = ""              # "" = the class's own circle table; "<class id>" = that class's; "own" = typed
    progression_name: str = ""         # the name of the class whose table is used (shown as the source)
    progression_table: Tuple[int, ...] = ()  # the copied / typed circle table of the progression ("" = unused)
    progression_mana: Tuple[int, ...] = ()   # package 55 (Q393): the copied mana table of the chosen MANA progression
    mana_mode: str = ""                # "" = the own table, else typed > 0, else none; table / manual / progression / none
    mana_progression: str = ""         # package 55: the class id whose mana table is used (mana_mode "progression")
    mana_progression_name: str = ""    # its name (the source shown)
    caster_less: int = 0               # package 88: the caster level = the level less this (at least 1)

    def __post_init__(self):
        freeze_fields(self, ("saves", "spells_known"))


@dataclass(frozen=True)
class AbilityMagic:
    """Package 93: the level tables a class ability carries (RULES/classes.md "The class that casts by an ability").
    slots: a row per level (index 0 = level 1), a number per circle from 1; -1 = no slot of that circle, 0 = only
    the bonus slots of a high `stat`. mana: the class mana per level. With both, the rule set picks which counts."""
    slots: Tuple[Tuple[int, ...], ...] = ()
    mana: Tuple[int, ...] = ()
    stat: str = "wis"


def magic_from(entry):
    """The tables of a catalog ability ("slot_table", "mana_table", "slot_stat"), None without any."""
    slots = tuple(tuple(int(x) for x in row) for row in entry.get("slot_table", ()))
    mana = tuple(int(x) for x in entry.get("mana_table", ()))
    return AbilityMagic(slots, mana, str(entry.get("slot_stat", "wis"))) if slots or mana else None


@dataclass(frozen=True)
class ClassNumber:
    nid: str
    name: str = ""
    formula: str = "0"                 # wp/core/formula.py; a broken formula reads 0 (views never raise)
    note: str = ""


@dataclass(frozen=True)
class Metamagic:
    """Package 54 (owner decision 3: "Cherta pozvolyaet usilivat' zaklinaniya"): the metamagic a feat carries.
    circle_up: how many circles the spell rises (RULES/spells.md "Metamagic": +2 mana per circle); circle_up_max >
    circle_up: the player picks the rise up to it (Heighten); effect: the text shown on hover; damage_percent: the spell
    damage x percent / 100 (Empower 150); damage_max: the damage dice count at their maximum (Maximize)."""
    name: str = ""
    circle_up: int = 1
    circle_up_max: int = 0
    effect: str = ""
    damage_percent: int = 100
    damage_max: bool = False


@dataclass(frozen=True)
class QualificationAbility:
    aid: str
    text: str = ""
    effects: Tuple[Effect, ...] = ()
    level: int = 1                     # acts once the item's qualification of this level is bought (decision 3)


@dataclass(frozen=True)
class SpellStatus:
    """Package 56 (owner 2026-12-08): one status of the status block of a spell card ("name, text, buff / debuff,
    duration formula (like the damage formula, e.g. caster level rounds), escape DC (an ability or a number, can differ
    per status)"). A buff is put on oneself for the rounds the formula gives (spell_status); a debuff is on enemies:
    the player may add it as a timer only (no effects, the rounds and the text). status: a status catalog id whose
    effects and one-time part a buff gives ("" = the text only)."""
    name: str = ""
    text: str = ""
    kind: str = "buff"                 # "buff" / "debuff"
    rounds: str = ""                   # formula of rounds (wp/core/formula.py, e.g. "level"); "" = until ended
    escape_dc: str = ""                # text: an ability ("Sila") or a number ("15"); shown, never rolled
    status: str = ""                   # a status catalog id (effects of a buff on oneself)
    keep_on_long_rest: bool = False    # package 63 (Q444 changed): the status stays through the long rest
    pick: str = ""                     # queue task 40: of the rows with one word here the cast starts ONE, the player says which (an energy)


SCORES = ("str", "dex", "con", "int", "wis", "cha")
# what the dice of a spell are, "" = damage (package 91)
WHATS = ("", "heal", "temp_hp", "nonlethal", "bleed", "levels", "ability", "mental", "str_dex", "str_dex_con", "wis_cha",
         "heal_ability", "armor_ac") + SCORES
WITH = "too"


@dataclass(frozen=True)
class SpellDamage:
    dice_count: str = "0"              # formula (wp/core/formula.py), may use level, e.g. "level / 2"
    die_size: int = 6
    flat: str = "0"                    # formula
    damage_type: str = ""              # one of the 12 damage types (catalog damage_types)
    area: str = "single"               # an id of the constant spells.areas
    range: str = ""                    # feet as text ("100") or a text ("touch")
    save: str = "none"                 # fort / ref / will / none
    save_effect: str = ""
    # package 54 (owner decision 6: "neskol'ko kubov na uroven' ili +kub kazhdye 2 urovnya"): dice_per more dice for
    # every per_levels caster levels (added to dice_count), at most dice_cap dice (0 = no cap)
    dice_per: int = 0
    per_levels: int = 1
    dice_cap: int = 0
    # package 91: what the dice are (one of WHATS), for whom or when (an id of a word: "undead", "round"; WITH = thrown
    # together with the part before) and how many throws of it one cast makes (a formula: the rays)
    what: str = ""
    case: str = ""
    times: str = "1"


@dataclass(frozen=True)
class ClassActive:
    """An ACTIVE of a class ability (package 49, owner D-C3: "Esli eto aktivka, to ee nuzhno vynesti na panel' i imet'
    vozmozhnost' navesti myshkoj i uvidet' KS, uron tekushchij i tak dalee"): a panel button (command use_active) whose
    hover shows the live numbers. It does only what its data says, in this order:
    spend: "feat:<id>" (one charge of that ability's usage; refused at 0) or "" (nothing spent);
    drop_status: a status id switched off (the field mark of a one-shot school ability, kind (b));
    set_overload: the overload becomes this number (-1 = unchanged);
    add_status: a status id switched on for its own duration (the ability's own effect, kind (b));
    hover: the number ids of the ability shown on hover (with the charges of `spend`);
    min_overload: package 54: the condition "peregruzka ravna ili prevyshaet udvoennyj maksimal'nyj krug" as a formula;
    a lower overload warns (warn, never block).
    ask / ask_adds: package 55 (owner, Dozhd' magii): a number of the ENEMY side the program cannot know (ask = its
    prompt id, e.g. "vulnerabilities"): pressing the button asks the player (a number, default 0); the result is the
    number ask_adds of the ability (e.g. the max circle) + the typed number ("krug N + uyazvimosti"); package 57:
    ask_formula = the result as a formula of the typed number (variable "asked", e.g. "1 + asked / 5")."""
    aid: str
    name: str = ""
    text: str = ""
    spend: str = ""
    drop_status: str = ""
    set_overload: int = -1
    add_status: str = ""
    hover: Tuple[str, ...] = ()
    min_overload: str = ""             # package 54 (Q366): a formula ("2 * max_circle"); below it use_active WARNS
    ask: str = ""                      # package 55: the enemy-side number the player types (prompt id)
    ask_adds: str = ""                 # package 55: the number id the typed number is added to
    moves: bool = False                # package 87A M3: a press is a movement too
    ask_formula: str = ""              # package 57 (Q400): the result as a formula of the typed number "asked"
                                       # ("1 + asked / 5": Khaos bitvy); "" = ask_adds + asked
    # package 87A2 (RULES/classes.md "One press"): everything below is data of the ability, the defaults change nothing
    counts_attack: Optional[bool] = None   # package 87B: the tag "attack" (the row of attacks); None = by its roll to hit
    once_pool: str = ""                # package 88: "<resource>:<formula>": gained by the first press of a combat, when the resource is there
    rolls: str = ""                    # package 88: the id of a number of the ability: the press gives the roll 1d20 + it
    per_round: str = ""                # package 88: how many presses in one round of a combat (a formula); "" = as many as wanted
    actions: int = 0                   # the actions of the press in combat (pay_press: short = said, never refused)
    throw: Dict[str, Any] = field(default_factory=dict)     # a roll to hit and / or a damage (model/throws.py)
    choose: str = ""                   # asked before the press: "weapon" (held in the hands) / "list" (options)
    options: Tuple[Tuple[str, str], ...] = ()    # (id, the words said for it); an id is a damage type or a word
    status_amount: str = ""            # a formula: how much the one-time part of add_status gives, read before the price
    needs_status: str = ""             # works only while this status is on
    free_while: str = ""               # while this status is on the press is only the throw again (an attack, no price)
    ends_status: str = ""              # its damage thrown = this status is over
    ask_pool: str = ""                 # "give:<pool>:<formula of asked>" / "take:<pool>:<formula>": the resource the typed
                                       # number gives back (up to its max) or takes; nothing left = needs_status is over
    tells: bool = False                # the press shows the text of the ability
    toggle: bool = False               # package 89B: the button of a mode: pressed while add_status is on it goes off, free
    needs_cond: str = ""               # a condition (formula_vars.condition) the press needs ("wears_le:none"); refused else
    status_pay_every: str = ""         # a formula: the status of the press is paid after so many rounds
    status_rounds: str = ""            # a formula: its rounds
    ask_max: str = ""                  # a formula: the largest number that may be typed
    actions_by: str = ""               # a formula of the typed number: the actions of the press ("(asked + 19) / 20")
    reactions: int = 0                 # the reactions of the press in combat
    mend: Dict[str, int] = field(default_factory=dict)      # {"hardness": -1, "hp": 1}: what the press does to a chosen thing
    to_cards: str = ""                 # the status goes to the cards of this ability, not to the character
    summons: str = ""                  # package 89A: the key of the card (Feat.creatures) the press calls
    gives: Dict[str, str] = field(default_factory=dict)     # package 91: {target of commands/changes: a formula}: what the
                                       # press changes at once ({"overload": "asked / 20"}); "asked" = the typed number
    shortens: int = 0                  # package 91: so many rounds off the chosen status (choose = "debuff")
    lets_out: str = ""                 # package 91: the status that keeps a spell (at_cast "store"): the press casts it free
    back_actions: str = ""             # package 91: a formula: the actions that come back in this round
    # package 87C (RULES/classes.md "One press"): the presses of a family or an order
    spend_too: str = ""                # a second price, written like spend (a use of the combat beside the spirit)
    rest: str = ""                     # "short": the press gives what the short rest gives, without the rest
    injury: str = ""                   # choose = "injury": "halve" / "ignore" (until the end of the cycle)
    unless_status: str = ""            # add_status is not put on when this status was on before the press
    at_cast: Dict[str, Any] = field(default_factory=dict)   # a tick of the next cast: {"pool", "amount" ("circle" is
                                       # known), "dc", "from", "hit", "note", "always"; package 91:
                                       # commands/cast_more.py}

    def __post_init__(self):
        freeze_fields(self, ("throw", "at_cast", "gives"))

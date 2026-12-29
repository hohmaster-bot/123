"""Derived numbers of items: picks, the item view, armor / shield values, proficiency, the item effects (D6, D17).

Moved out of wp/model/derived_view.py in package 44 P2 (no behaviour change); derived_view re-exports every name.
"""
from dataclasses import dataclass

from wp.core import bonuses as bo
from wp.model import grades
from wp.model import items as itm
from wp.model import records as rec
from wp.model import rule_set as rs
from wp.model import sheet_targets as stg
from wp.model.cache import cached
from wp.rules_data import rules as rd

BROKEN_DIVISOR = rd.ref("items.broken_defense_divisor")   # a broken armor / shield bonus is divided by this


@cached
def picks(ch, it):
    """Mastery picks reaching this item (records.item_picks, package 8 R3) + effect bonuses "item_hp" /
    "item_hardness" (package 17: Effect.weapon = this item's id, or none = every item)."""
    return rec.item_picks(ch, it) + stg.item_bonuses(ch, it.iid)


def works(ch, it):
    """Not at HP 0, not destroyed. An item without HP needs no picks (package 69: many base items, the same answer)."""
    return itm.works(it, picks(ch, it) if itm.tracked(it) else ())


def _equipped(ch):
    """Worn on the doll (armor, rings...). An item at HP 0 or destroyed counts as taken off:
    no AC bonus, no armor skill penalty, no Dex cap, no tab (gear.md [OWNER pkg 7])."""
    return [it for it in ch.items if itm.on_doll(it) and works(ch, it)]


def _in_hands(ch):
    """Held in the hands slot (weapon, shield, special item)."""
    return [it for it in ch.items if itm.in_hand(it)]


def hands_used(ch):
    from wp.model import weapon_props
    return sum(weapon_props.hands(ch, it) for it in _in_hands(ch))


item_active = itm.item_active
enchant = itm.enchant
item_tab = itm.tab
item_durability = itm.durability
item_hp_max = itm.hp_max
item_hp_current = itm.hp_current
item_state = itm.state


@dataclass(frozen=True)
class ItemView:
    """Derived numbers of one item with the mastery picks that reach it (package 8, R3)."""
    iid: str
    state: str
    hp_current: int
    hp_max: int
    durability: int
    enchant: int
    masterwork: bool
    skill_penalty: int
    group: str                         # group whose picks count ("" = none)
    shield_proficient: bool = True     # kept name: True when the wearer is proficient (armor or shield)
    masterwork_active: bool = False
    masterwork_reason: str = ""        # items.MW_* id when masterwork is off ("" = active)
    touch_bonus: int = 0               # bonus to touch AC (worn armor)
    durable: bool = False              # at most 1 notch per attack
    spell_penalty_mana: int = 0
    spell_failure_pct: int = 0
    condition_tag: str = "none"        # display only (package 9 E)
    quantity: int = 1
    spent: bool = False                # consumable at quantity 0: grey, weight 0 (package 13 D)
    qualification: tuple = ()          # qualification abilities: (id, text, active, level) (package 43 P4)
    qualification_level: int = 0
    qualification_top: int = 0         # the highest qualification of the item (N or the highest ability level)
    equipped: bool = False             # worn (review 5 F16: equip_item must be visible in a view)
    in_hands: bool = False
    title: str = ""                    # package 47: the name as shown ("<name> [<brand>]" outside Ranniag)
    brand: str = ""                    # package 47: the brand line (Ranniag only; "" elsewhere)


def item_view(ch, iid):
    from wp.model import weapon_props
    it = weapon_props.held(ch, ch.item(iid)) if itm.in_hand(ch.item(iid)) else ch.item(iid)
    p = picks(ch, it)
    mw = itm.masterwork_state(it, p)
    return ItemView(iid=iid, state=itm.state(it, p), hp_current=itm.hp_current(it, p),
                    hp_max=itm.hp_max(it, p), durability=itm.durability(it, p),
                    enchant=itm.enchant(it, p), masterwork=it.masterwork,
                    skill_penalty=itm.skill_penalty(it, p), group=rec.pick_group(ch, it),
                    shield_proficient=proficient(ch, it),
                    masterwork_active=mw[0], masterwork_reason=mw[1], touch_bonus=touch_value(it, p),
                    durable=itm.is_durable(it), spell_penalty_mana=it.spell_penalty_mana,
                    spell_failure_pct=it.spell_failure_pct, condition_tag=it.condition_tag, quantity=it.quantity, spent=itm.spent(it),
                    qualification=itm.qualification_view(it), qualification_level=itm.qualification_level(it),
                    qualification_top=itm.top_level(it),
                    equipped=itm.on_doll(it), in_hands=itm.in_hand(it), title=rs.item_name(ch, it),
                    brand=it.brand if rs.brand_line(ch) else "")


def _defense_value(it, base, p=()):
    """Armor / shield bonus of one item: base + enchantment while activated; broken -> half (down);
    HP 0 or destroyed -> 0 (gear.md)."""
    if base <= 0 or not itm.works(it, p):
        return 0
    v = base + enchant(it, p)
    return v // BROKEN_DIVISOR if itm.broken(it, p) else v


def armor_value(it, p=()):
    return _defense_value(it, it.armor, p)


def touch_value(it, p=()):
    """Touch AC bonus of worn armor (package 9 H): like the armor bonus (0 at HP 0, broken halved
    down) but no enchantment (see OPEN_QUESTIONS)."""
    if it.touch_bonus <= 0 or not itm.works(it, p):
        return 0
    return it.touch_bonus // BROKEN_DIVISOR if itm.broken(it, p) else it.touch_bonus


def touch_armor(ch):
    """Armor layer of the touch AC: worn armor's touch bonus (as type armor) + effects with target
    "touch_armor" (statuses, spells, items; package 10, Q46), stacked by the normal rules, >= 0."""
    item = max([touch_value(it, picks(ch, it)) for it in _equipped(ch)] or [0])
    from wp.model import derived_view as dv     # lazy: derived_view imports this module
    effects = [b for b in dv.all_bonuses(ch) if b.target == bo.TOUCH_ARMOR]
    return max(0, bo.stack([bo.Bonus(item, bo.ARMOR, bo.TOUCH_ARMOR, source="armor touch")] + effects))


def shield_value(it, p=()):
    return _defense_value(it, it.shield, p)


def shield_base(it, p=()):
    """The bonus of the shield without its enchantment (queue task 65)."""
    if not itm.works(it, p):
        return 0
    return it.shield // BROKEN_DIVISOR if itm.broken(it, p) else it.shield


def shield_held(ch, it):
    """The bonus of the shield in the hand with the focus of its owner (queue task 65); a destroyed one gives nothing."""
    from wp.model import feat_marks as fm
    v = shield_value(it, picks(ch, it))
    return v + fm.shield_focus(ch, it) if v > 0 else v


def armor_bonus(ch):
    return max([armor_value(it, picks(ch, it)) for it in _equipped(ch)] or [0])


def shield_bonus(ch):
    """Shield bonus counts only while the shield is held in a hand (gear.md)."""
    return max([shield_held(ch, it) for it in _in_hands(ch)] or [0])


# Shield proficiency (training.md, package 8 D1): grade rank 0 none, 1 light, 2 heavy, 3 tower.
SHIELD_RANK = rd.ref("proficiency.shield_rank")
SHIELD_NEED = rd.ref("proficiency.shield_need")
BALANCE_SHIELDS = ("heavy", "tower")


def shield_rank(ch):
    return SHIELD_RANK[grades.shield(ch)]


def shield_proficient(ch, it):
    """True for a non-shield; a shield needs the grade of its type (light 1, heavy 2, tower 3)."""
    if not rec.is_shield(it):
        return True
    return shield_rank(ch) >= SHIELD_NEED.get(it.shield_type, 1)


# Armor proficiency (training.md): grade rank 0 none, 1 light, 2 medium, 3 heavy (package 9 B).
ARMOR_RANK = rd.ref("proficiency.armor_rank")
ARMOR_NEED = rd.ref("proficiency.armor_need")


def is_armor(it):
    return it.armor > 0 and not rec.is_shield(it)


def armor_proficient(ch, it):
    if not is_armor(it):
        return True
    return ARMOR_RANK[grades.armor(ch)] >= ARMOR_NEED.get(it.armor_type, 1)


def proficient(ch, it):
    return shield_proficient(ch, it) and armor_proficient(ch, it)


def non_proficient_penalties(ch):
    """((iid, penalty), ...) of worn armor and held shields the character is not proficient in:
    their skill penalty goes ALSO to every attack roll (package 9 B)."""
    worn = [it for it in _equipped(ch) if is_armor(it) or rec.is_shield(it)]
    held = [it for it in _in_hands(ch) if not itm.on_doll(it) and rec.is_shield(it) and works(ch, it)]
    return tuple((it.iid, itm.skill_penalty(it, picks(ch, it))) for it in worn + held if not proficient(ch, it))


def shield_balance_bonus(ch):
    """Heavy and tower shields add their shield bonus to the balance max while held in a hand,
    only with the proficiency grade of that type (heavy: rank 2, tower: rank 3); light never
    (training.md [OWNER, Q28, package 8 D1])."""
    return max([shield_value(it, picks(ch, it)) for it in _in_hands(ch)
                if it.shield_type in BALANCE_SHIELDS and shield_proficient(ch, it)] or [0])


def item_effects(ch, ctx=None):
    """Exactly one tab acts per worn or held item and per base buff at the base (D17; package 44 Q117). A weapon's own attack/damage
    effects belong to its attack records (attack_view), not to every roll."""
    out = []
    from wp.model import derived_view as dv     # lazy: derived_view imports this module
    ctx = dv.context(ch) if ctx is None else ctx
    for it in _equipped(ch) + [i for i in _in_hands(ch) if not itm.on_doll(i)] + dv.base_buffs(ch):
        for e in item_tab(it, picks(ch, it)):
            b = e.as_bonus(it.name, ctx)
            if rec.attack_groups(it) and b.target in (bo.ATTACK, bo.DAMAGE):
                continue
            out.append(b)
    return out

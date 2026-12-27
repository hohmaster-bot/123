"""Item activation, enchantment and item HP (RULES/gear.md, weapons.md). Computed on read (D6).

- Enchantment N counts only while the item is activated; an item with no activation price is
  an ordinary item, always off (Q30).
- Item HP is stored as the CURRENT number (`Item.hp_current`; None = at max). Max = base HP
  + weapon mastery HP + N (enchantment, only while activated).
- Switching ON an enchanted item: current HP +N (flat). Switching OFF: current * new max / old max,
  rounded to nearest; a positive value never rounds to 0.
- States: "ok"; "broken" = 0 < HP <= 50% of max; "not_working" = HP 0 (gives nothing);
  "destroyed" = HP went below 0 (stored flag, cannot be activated or healed).
- An item without HP (max 0, no stored current) is not tracked: always "ok".
- HP 0 (or destroyed): the item gives NOTHING, also no enchantment (+N attack/damage/lucky,
  armor/shield +N, hardness +2N) and no tabs (package 8, R2).
- `picks` = weapon mastery picks of the group the item is used with (records.item_picks):
  "weapon HP +1" raises max HP, "durability +30% / +70%" raises hardness (package 8, R3).
- Masterwork (flag): weapon +1 to attack as an ENHANCEMENT bonus, but it is OFF while the weapon's
  enchantment +1 or higher is active (masterwork_state gives the reason id); armor/shield skill
  penalty -1 smaller (never above 0) always, applied before the broken doubling (package 9 D).
- Order of item numbers (package 9 F): own base, then enchantment N (only while activated), then
  the mastery picks. Hardness = (base + 2N) * (100 + mastery percent) / 100, rounded down;
  "+30%" and "+70%" add up (both = +100%, x2). Max HP = base + N + "HP +1" picks.
- Where an item belongs (package 70, the owner's correction of Q482; RULES/items_tabs.md): slot_of(it) = its own doll
  slot: the typed one, else the hands (a weapon, a shield, anything that needs hands), the armor slot (an armor bonus) or
  the unload (expendable things). An item without a slot is an ordinary thing of the bag (the base may store it); it has
  nowhere to be worn. immaterial(it) = the checkbox "Nematerial'nyj" (Item.base_buff): weight 0, always at the base, never
  worn or carried, whatever the file says; ONLY such an item gives its bonuses from the base.
- expendable(it) = a thing with a QUANTITY that is used up ("Kolichestvo": the flag or ammunition); charged(it) = a thing
  with CHARGES that come back at their moment ("Zaryady", Usage.recharge). counter_of(it) = (current, max or None) of the
  one the item has; spent(it) = the quantity is 0 (charges at 0 never make a thing spent).
- Notches (package 9 G): 1 notch = 1 item HP; notches = floor(damage / final hardness); a durable
  item (default: armor and shields) loses at most 1 per attack; hardness 0 = no automatic notches.
"""
from dataclasses import replace

from wp.core import weapons as wpn
from wp.model.character import AMMO, SHIELD, WEAPON
from wp.rules_data import rules as rd

# rule numbers that were inline literals (package 20: data, wp/rules_data/constants.json)
BROKEN_AT = rd.ref("items.broken_at_fraction")   # broken at max HP / this and below
BROKEN_SKILL_MULT = rd.ref("items.broken_skill_mult")   # a broken armor's skill penalty is multiplied by
HARDNESS_PER_ENCHANT = rd.ref("items.hardness_per_enchant")   # hardness + this * enchantment N

OK = "ok"
BROKEN = "broken"
NOT_WORKING = "not_working"
DESTROYED = "destroyed"
BROKEN_PENALTY = rd.ref("items.broken_weapon_penalty")  # weapon: attack and damage with it
MASTERWORK_ATTACK = rd.ref("items.masterwork_attack")  # masterwork weapon: +1 attack, type enhancement
MASTERWORK_PENALTY_RELIEF = rd.ref("items.masterwork_penalty_relief")  # masterwork armor/shield: skill penalty 1 smaller
# masterwork_state reason ids (data for the UI, no text)
MW_NOT_MASTERWORK = "not_masterwork"
MW_NOT_WORKING = "not_working"
MW_ENCHANT_ACTIVE = "enchant_active"


MISC = "misc"
HANDS_SLOT, ARMOR_SLOT, POUCH_SLOT = "hands", "armor", "belt_pouch"   # ids of wp/catalog/data/doll_slots.json
BASE_KIND = "base"                     # read only: a catalog entry / an old file of this kind = immaterial
UNARMED, UNARMED_KIND = "unarmed", "unarmed_combat"   # the start card and its catalog card (copies share the card)


def unarmed(it):
    """The unarmed combat card or a copy of it: always ready, never in the bag (package 69 C)."""
    return it.iid == UNARMED or it.wkind == UNARMED_KIND


def _typed_slot(it):
    if it.slot:
        return it.slot
    if it.hands > 0 or it.kind in (WEAPON, SHIELD) or it.shield > 0 or it.shield_type:
        return HANDS_SLOT
    return ARMOR_SLOT if it.armor > 0 else ""


def charged(it):
    return it.usage is not None and it.usage.charges_max > 0


def expendable(it):
    """A thing with a quantity that is used up (package 70 B: arrows, potions, scrolls): see the module text."""
    return it.consumable or it.kind == AMMO


def stack(it):
    """A plain thing of the bag that lies there by the piece (three rations): using one makes it a consumable (87B B-1.11)."""
    return not expendable(it) and not charged(it) and it.kind in ("", MISC) and it.quantity > 1 and not _typed_slot(it) and not it.base_buff


def slot_of(it):
    """The doll slot the item belongs to; "" = none (an ordinary thing of the bag)."""
    return _typed_slot(it) or (POUCH_SLOT if expendable(it) else "")


def immaterial(it):
    """The checkbox "Nematerial'nyj" (package 70 A): a buff of the base, it never leaves the base."""
    return it.base_buff and not unarmed(it)


def wearable(it):
    """It has a place on the doll or in the hands."""
    return not immaterial(it) and bool(slot_of(it))


def on_doll(it):
    return it.equipped and wearable(it)


BESIDE_KINDS = ("cqb",)                # package 85: a weapon that takes no hand and leaves the bare hand free


def beside(it):
    return it.hands == 0 and it.wkind in BESIDE_KINDS


def takes_the_fist(it):
    """In the hands, this thing ends the unarmed attack."""
    return bool(it.groups or it.kind == WEAPON) and not beside(it)


def in_hand(it):
    return it.in_hands and wearable(it)


def worn_in(it):
    """The doll slot it is worn in: its own, or the other one the player chose."""
    return it.worn_slot or slot_of(it)


def at_base(it):
    """Lies at the base: base slots count there, the weight does not."""
    return immaterial(it) or (not worn(it) and not it.carried)


def counter_of(it):
    """(quantity, None) of a thing that is used up, (current, max) of the charges, None = nothing to count. A thing with
    a quantity counts its quantity, also when its form has charges (package 70 B)."""
    if expendable(it):
        return it.quantity, None
    return (it.usage.charges_current, it.usage.charges_max) if charged(it) else None


def with_counter(it, n):
    """The item with its quantity (or its charges) set to n."""
    if expendable(it):
        return replace(it, quantity=int(n))
    return replace(it, usage=replace(it.usage, charges_current=int(n)))


def spent(it):
    """A quantity at 0: the thing stays in the list, grey, weighs 0 and gives nothing (gear.md, package 13 D)."""
    return expendable(it) and it.quantity <= 0


def weight_l(it):
    """Weight of the item stack = unit weight * quantity (0 when spent or immaterial)."""
    return 0 if spent(it) or immaterial(it) else it.weight_l * max(0, it.quantity)


def item_active(it):
    """Activated AND activatable (Q30); a destroyed item is never active."""
    return it.activated and not it.destroyed and (it.activation_day > 0 or it.activation_decade > 0)


def enchant(it, picks=()):
    """Enchantment level N, only while the item is activated (Q30) AND works (HP > 0, R2)."""
    return it.enchant if item_active(it) and works(it, picks) else 0


def hp_max(it, picks=(), active=None):
    """Base HP + expert picks + N while activated. `active` overrides the item's own state."""
    on = item_active(it) if active is None else active
    return wpn.final_hp(it.hp, picks) + (it.enchant if on else 0)


def hp_current(it, picks=()):
    """The present HP: the stored number, never shown above the maximum (package 79: a bonus that does not count now,
    a pick of a weapon taken off, neither damages nor heals; the stored number stays)."""
    return hp_max(it, picks) if it.hp_current is None else min(it.hp_current, hp_max(it, picks))


def tracked(it):
    return it.hp_current is not None or wpn.final_hp(it.hp, ()) > 0


def state(it, picks=()):
    if it.destroyed:
        return DESTROYED
    if not tracked(it):
        return OK
    cur, mx = hp_current(it, picks), hp_max(it, picks)
    if cur <= 0:
        return NOT_WORKING
    if BROKEN_AT * cur <= mx:
        return BROKEN
    return OK


def works(it, picks=()):
    return state(it, picks) not in (NOT_WORKING, DESTROYED)


def defensive(it):
    """Armor or shield: at HP 0 it cannot be put on and a worn one counts as taken off (pkg 7)."""
    return it.armor > 0 or it.shield > 0 or it.kind == "shield" or bool(it.shield_type)


def broken(it, picks=()):
    return state(it, picks) == BROKEN


def masterwork_state(it, picks=()):
    """(active, reason id). Armor/shield: active whenever it works. Weapon: OFF while its
    enchantment +1 or more is active (package 9 D); an activated tab without enchantment N
    (an active ability like fire d6) does not switch it off."""
    if not it.masterwork:
        return False, MW_NOT_MASTERWORK
    if not works(it, picks):
        return False, MW_NOT_WORKING
    if not defensive(it) and enchant(it, picks) >= 1:
        return False, MW_ENCHANT_ACTIVE
    return True, ""


def masterwork_attack(it, picks=()):
    """Masterwork weapon (not a shield): +1 attack (enhancement) while masterwork is active."""
    if defensive(it) or not masterwork_state(it, picks)[0]:
        return 0
    return MASTERWORK_ATTACK


def skill_penalty(it, picks=()):
    """Str/Dex skill penalty of armor or a shield: masterwork -1 smaller (not above 0), then doubled
    while broken (gear.md); 0 at HP 0 (the item counts as taken off)."""
    if not works(it, picks):
        return 0
    p = min(0, it.skill_penalty)
    if it.masterwork:
        p = min(0, p + MASTERWORK_PENALTY_RELIEF)
    return BROKEN_SKILL_MULT * p if broken(it, picks) else p


def tab(it, picks=()):
    """The one acting tab (D17): "activated" while active, else "not activated"; nothing at HP 0. The qualification
    abilities that act (package 43 P4) come on top, whatever the tab: they are independent of the activation."""
    if not works(it, picks):
        return ()
    return (it.effects_on if item_active(it) else it.effects_off) + qualification_effects(it)


def worn(it):
    """In a slot: worn on the doll or held in the hands (an item at the base or in the bag is not)."""
    return bool(on_doll(it) or in_hand(it))


def qualification_level(it):
    """The qualification level bought for this item (package 43 P4): the level bought step by step, or N when it was
    bought at once (package 15: qualified = level N); 0 = none."""
    return max(int(it.qualification_bought), it.qualification_n if it.qualified else 0)


def top_level(it):
    """The highest qualification the item has: its N ("Qualification N", gear.md) or the highest ability level."""
    return max([int(it.qualification_n)] + [int(a.level) for a in it.qualification_abilities])


def ability_active(it, a):
    """Owner decision 3 (package 43): a qualification ability acts once its level is bought for THIS item and only
    while the item is in a slot (worn or held)."""
    return worn(it) and qualification_level(it) >= a.level


def qualification_effects(it):
    return tuple(e for a in it.qualification_abilities if ability_active(it, a) for e in a.effects)


def qualification_view(it):
    """((id, text, active, level), ...) for the item view: the text is ALWAYS shown (decision 3); an ability that does
    not act is marked inactive (the UI adds "needs qualification N" when the level is not reached)."""
    return tuple((a.aid, a.text, ability_active(it, a), a.level) for a in it.qualification_abilities)


def durability(it, picks=()):
    """Final hardness: (base + 2N while activated) * (100 + mastery percent) / 100, down (package 9 F)."""
    return wpn.final_durability(it.durability + HARDNESS_PER_ENCHANT * enchant(it, picks), picks)


def is_durable(it):
    """Durable = at most 1 notch per attack; default: armor and shields yes, others no (package 9 G)."""
    return defensive(it) if it.durable is None else bool(it.durable)


def notches(it, damage, picks=(), more=0):
    """Item HP lost to one attack: floor(damage / final hardness), at most 1 if durable;
    None when the hardness is 0 or not set (no automatic notches: use damage_item). more = hardness beside (a parry)."""
    h = durability(it, picks)
    h += max(0, int(more)) if h > 0 else 0
    if h <= 0:
        return None
    n = max(0, int(damage)) // h
    return min(1, n) if is_durable(it) else n


def crit_from(it):
    """The lowest d20 that threatens with the thing itself: a masterwork one may begin earlier (package 93)."""
    return min(it.crit_range, it.masterwork_crit) if it.masterwork and it.masterwork_crit else it.crit_range


def scale_off(cur, old_max, new_max):
    """Current HP when the maximum drops: cur * new / old, rounded to nearest (half up);
    a positive value never becomes 0."""
    if old_max <= 0 or cur <= 0:
        return cur
    v = (2 * cur * new_max + old_max) // (2 * old_max)
    return max(1, v)


def switch(it, on, picks=()):
    """The item with `activated` = on and its current HP adjusted (gear.md, package 6)."""
    new = replace(it, activated=on, active_until=it.active_until if on else "")
    if it.hp_current is None or not it.enchant:
        return new
    if on:
        return replace(new, hp_current=it.hp_current + it.enchant)
    old = hp_max(it, picks, active=True)
    over = max(0, it.hp_current - old)           # stored above a maximum that does not count now: kept (package 79)
    return replace(new, hp_current=over + scale_off(it.hp_current - over, old, hp_max(it, picks, active=False)))


def with_hp(it, value):
    """Item with current HP = value; below 0 -> destroyed for good (and switched off)."""
    value = int(value)
    if value < 0:
        return replace(it, hp_current=value, destroyed=True, activated=False, active_until="")
    return replace(it, hp_current=value)


def damaged(it, amount, picks=()):
    return with_hp(it, hp_current(it, picks) - int(amount))

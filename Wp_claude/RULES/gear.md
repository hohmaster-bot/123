# Gear

The tabs of the items, the place of an item, charges, money and food: items_tabs.md [OWNER, package 69].

[OWNER 2026-12-23] Words on screen (the glossary of package 60): item HP = «ХП» (en HP), hardness = «Прочность» (en hardness). Ids and field names in files keep their old English names (`durability` = hardness, `hp`).

## Doll [OWNER]
- Doll = worn or ready items. Two hands: items in hands needing > 2 hands total cannot be equipped. Rest of doll is worn.
- Hands [OWNER]: there is no separate shield slot. The two hands are one shared slot for everything that needs hands:
  weapon, shield, any special item (misc). An item has a field "hands" (0, 1 or 2); the hands of items held in the hands
  add up to at most 2 (a two-handed weapon takes both; shield + two-handed is impossible). Allowed: shield + weapon,
  weapon + weapon, two-handed weapon, special item + weapon. The shield bonus to AC (type shield) works only while the
  shield is held in a hand, not while it lies in the bag.
- Armor, helm, glasses, etc. Character slots: see doll.md.
- Magic items may need activation: 1 spirit per "day" (until the short rest) or 5 per "decade" (until the long rest,
  package 10 decision I); cost may scale or have an alternative.
- Requirements: "Qualification N" or Court level X.

## Qualification
Mechanism: ARCH/mechanisms.md#qualification-abilities.
- Tied to a specific item; does not work for other items (training.md). In levels, each level costs 50 training.
- [package 55, Q385 closed] The item field "Квалификация (нужный уровень)" = the qualification LEVEL this item needs.
  Fewer levels bought for it = the yellow mark and the warning on Надеть / В руки / Использовать / Активировать, never a
  block. Buy the next level from the Inventory: the row button "Квалификация +1"; the hover says "куплено X из N" and
  the price of the next level (50). Tests: level 1 = 50, level 3 = 150.
- [OWNER, package 43, decision 3] The levels unlock the item's QUALIFICATION ABILITIES ("способность квалификации" /
  "квалификация оружия X"; en "qualification ability"; NOT "hidden properties", NOT "specialization"). Most weapons
  have none. An item that has them may give them LEVELS with different bonuses (e.g. qualification 1 = the bonuses of
  feats with this weapon, qualification 2 = a damage bonus). A level acts when the qualification of that level is
  bought for THIS item (training, 50 per level, training.md). The text is ALWAYS visible (no "???"); a level not
  reached yet is shown inactive with "нужна квалификация N". It works ONLY while the item is in a slot (worn or held).
  It is like an activated magic item property, and a magic item may ALSO have qualification abilities: the two are
  independent (the activation tabs never switch them). (The package 25 text: ARCH/rules_archive.md.)
- Tests (tests/model/test_pkg43d.py): a sword held, level 1 = +1 attack, level 2 = +2 damage, training 1000:
  qualification 0 -> nothing, both texts shown, both inactive; 1 (50 -> 950) -> only +1 attack; 2 (50 more -> 900)
  -> both; put away -> nothing; a magic ring (activated deflection +1: AC 10 -> 11) with a level 1 ability (+1
  attack) -> both act independently; undo of the purchase -> 1000, nothing acts.

## Belt (unload) [OWNER]
- Consumables slots (potions, scrolls). Base 10 б (balks, package 72). Activation usually 1 spirit, can differ.
- Special slot, buffs or injuries can add bonus belt slots.
- [OWNER, package 55, closes Q384] "Разгрузка is part of the inventory, L is weight": the Разгрузка is a part of the
  inventory; its capacity 10 б is a WEIGHT in balks (not a count of slots). Built as package 52: the counter "Разгрузка:
  X из 10 б" sums the weight of the items in it; over the capacity = a warning, never a block; the items count in the
  load like the rest of the inventory.

## Bag
- Everything not worn and not a weapon. Button "drop bag" excludes its weight until picked up again.
- [OWNER, package 8] The button is the character flag ignore_bag_weight (default off, command set_ignore_bag_weight).
  While on, the bag weight (carried, not worn, not in the hands, not a weapon) is not counted in the carried weight;
  the weight view shows the flag. Tests: bag 30 + sword 20 + armor 50 + axe 15 = 115 L; flag on -> 85 L.

## Weight [OWNER]
- [OWNER 2026-12-17, package 72] The unit of weight is the BALK, shown «б» («балк»). The stored numbers are the same as before:
  what was called "L" everywhere in RULES is one balk (59 L = 59 б). The old big unit "B = 10 L" is not shown any more (Q501).
  A weight takes decimals, step 0.1; the exact value is stored (one arrow of 20 / 3 б = 0.15), one or two decimals are shown.
  Tests: 14 arrows of 0.15 = 2.1; 3 x 0.1 = 0.3; Str 10: 59 is light, 59.1 heavy.
- Load thresholds [OWNER confirmed; in the old unit B = 10 balks]: base light 0-5.9 B, heavy to 10.9 B, above = encumbrance (weight overload;
  package 22 B4: not the same thing as the spell overload of casting, resources.md).
  Both thresholds shift by Str MODIFIER (in B). Examples: +2 -> 7.9 / 12.9; -2 -> 3.9 / 8.9; +3 -> 8.9 / 13.9; -1 -> 4.9 / 9.9.
  Above heavy: drag only or drop something (encumbrance icon).
- Encumbrance effect: dodge bonus to AC capped at +2; Dex gives dodge; speed -10 ft. [package 11 C: the speed -10 ft is computed, combat.md "Size and speed"]
- HEAVY LOAD [OWNER 2026-12-10, package 61; the old document "Нагрузка": "максимум он может носить до 10+модификатор
  силы, но тогда он теряет 10 футов скорости, снижает свое максимальное уклонение до 2 и получает штраф доспеха +2"]:
  above the light threshold up to the maximum ("Нагрузка" of the load display) the character has: Dex + dodge to AC
  at most +2, speed -10 ft AND the armor check penalty worse by 2 (constant load.heavy_armor_penalty -2; only the
  skills that take the armor penalty). Until package 61 the dodge cap and the -10 ft started above the maximum
  only; now they start above the light threshold. Above the maximum (drag only) the same three apply, not twice
  (package 61; kept, Q441 closed in package 63). The heavy load part of the armor penalty is its own part: the reductions of the armor penalty
  (effect "armor_skill_penalty") reduce the items part only (package 61; kept, Q441 closed in package 63). Sources name it "Тяжёлая нагрузка"
  (skills, speed, the AC cells). Tests: Str 10, 80 L (light max 59) -> speed 20 - 10 = 10, Dex 18 (+4) -> dodge
  +2, a skill with the armor penalty -2 (with armor -3 -> -5), a skill without it unchanged; 59 L -> no change.
- [OWNER 2026-12-14, package 63, Q441 changed] The heavy load armor check penalty (-2) applies ONLY to the skills
  based on Сил and Лов: not to every skill that takes the armor penalty, not to crafting, not to the skills of the
  other abilities. The dodge cap +2 and the -10 ft stay. The items part of the armor penalty is unchanged (the
  skills that take it). A Сил / Лов skill gets the -2 by its ability alone (the shipped Сил / Лов skills all take
  the armor penalty, so both readings give the same numbers; assumption Q451). Tests: heavy load, no armor: Атлетика
  (Сил; the owner's "Climb", the climbing skill of this list) -2, Акробатика (Лов) -2, Восприятие (Муд) 0.
- Armor slowdown [OWNER, package 12, Q72]: a WORN armor (on the doll, not at 0 HP: the same items as the armor bonus)
  subtracts its speed_penalty_ft from the derived speed. Effect target "armor_slowdown_reduction" (feats, abilities,
  statuses, items): a positive value reduces the slowdown, never below 0 slowdown in total; the value "all" ignores it
  completely. The encumbrance -10 ft stacks with it. Assumptions (OPEN_QUESTIONS Q80): with several worn items the
  largest slowdown counts (like the armor bonus); a broken armor still slows fully.
  Tests: worn 5 ft -> 15, in the bag 20; broken 15, at 0 HP 20; reduction 3 -> 18, 10 -> 20; "all" -> 20;
  with encumbrance -> 5.
- Abilities may ignore slowdown from armor/encumbrance (editor/settings/doll section).

## Base (resource for strengthening) [OWNER]
- Blessings, immaterial and material things at player's home. Start 5 slots, max 10*level.
  [OWNER 2026-12-10, package 61] "Base slots start 5 (+3 Ranniag)": already so, no change (tested).
- Item = 1 slot normally, some items/buffs more. "Grey" items take 0 slots.
- Example: item "Strong" gives +2 Str and takes 10 slots.
- [OWNER package 45, Q330] "Strong works like this: it occupies X base slots, e.g. 10. It gives the character a bonus,
  e.g. +2 Str, until this buff is removed. It is just an example and is not needed in the catalog." A base buff is not
  an equipment item and needs no equipment slot: it takes base slots only (taken from a catalog it lies at the base;
  wearing it or taking it in the hands is refused). The shipped items catalog has no Strong.
- Base can temporarily exceed limit: player must carry something away or drop; show red indicator (like encumbrance).
- [package 22 B7] 1 base point = 1 base slot; attention base points are kept in tenths, every whole point is +1 slot.
- Buffs from base give abilities, permanent parameters, or improve modifiers.

## Armor [OWNER]
- Skill penalty (Str/Dex skills), arcane spell failure chance (slot magic & mana, NOT ki-like abilities).
- Weight, armor bonus. May slow. Mwk/special may reduce penalty (rarely give bonus).
- Touch AC bonus [OWNER, package 9 H]: armor may have a "touch AC" bonus (catalog column "touch AC"). It adds ONLY to
  the touch AC, as the armor layer of the touch AC; it gives NO balance and does not change other AC types. Worn armor
  only, same rules as the armor bonus (nothing at HP 0, halved down when broken); enchantment does NOT raise it
  [OWNER, package 10, closes Q46]. Other sources may: effects with target "touch_armor" (statuses, spells, items,
  feats) are typed bonuses to the armor layer of the touch AC only, stacked with the armor's touch bonus (type armor)
  by the normal rules. Tests: touch 2 + flat +1 -> 13 (front 14); touch 2 + armor-type +3 -> 13; no armor, +2 -> 12;
  +2 armor activated: front 16, touch 12. Tests: armor 4 touch 2: touch 12, front 14, balance 4; broken: touch 11, front 12; HP 0: 10/10.
- Spell casting penalties [OWNER, package 9 I]: armor and shields have spell_penalty_mana (extra mana cost, >= 0;
  set 1 column "magic") and spell_failure_pct (0-100; "divine" / "spell failure" column). The numbers of worn armor and
  held shields ADD UP, then effects with target "spell_penalty_mana" / "spell_failure_pct" (feats, class traits) change
  them like normal bonus entries (a value -2 lowers by 2; accepted Q47); never below 0; the chance at most 100.
  - Mana casters: the extra cost is added to every mana spell (circle 1+; not cantrips, accepted Q50), paid in any
    mix of mana and balance (the player says how much from balance; the spell's own cost stays mana = balance,
    accepted Q48). Mana level = the character's level [OWNER, package 10, closes Q49]: one spell (its cost + the armor
    penalty after reductions) can cost at most that much; above it the spell CANNOT be cast (clear refusal, no cut).
    Tests: level 5, cost 3 + 2 -> cast; level 4 -> refused; level 4, cost 5 -> refused; level 4, penalty lowered to 1
    -> cast. Source note: the "magic" penalty adds extra mana/balance cost in any combination.
  - [OWNER, package 54, decision 4; Q389 closed; RULE CHANGE] "Механика доспеха для арканных магов (мана) - повышает
    стоимость в мане для закла. А для божественных даёт шанс. Т.к. волшебник использует ману, у него нет шанса
    провала. В доспехе или без." MANA casters NEVER have the armor failure chance (only the extra mana cost above);
    slot / divine casters have the failure chance (their failure modes below). Tests: mana caster, penalty 2 / 20%:
    Sleep costs 1 + 2 = 3 mana, no chance; slot caster: chance 20%.
  - Failure: slot casters always have the failure chance (mana casters: none, package 54). The app rolls no dice:
    the player reports the roll (command resolve_spell_failure). Failure mode of the caster (data): "cancel" = the
    spell is not cast and nothing paid is refunded [OWNER, package 10, closes Q51]; "zero_balance" = the spell still
    works and the balance drops to 0 as an extra cost. A slot caster with chance 0 has nothing to roll (accepted Q52). Divine
    casters default to "zero_balance" (source note: the "divine" penalty does not cancel the spell on failure but
    zeroes all balance), others to "cancel".
  - Tests: armor 2/20% + shield 1/15% -> 3 / 35%; shield in the bag not counted; feat -2 / -50% -> 1 / 0; 60% + 60% ->
    100; mage cost 3 + 2: mana 10 -> 5, balance 6 -> 3; 2 paid with balance: mana 7, balance 1; mana level 4 -> refused (no cut, see above);
    failure modes.
- A shield counts as armor: a shield held in a hand applies its Str/Dex skill penalty too [OWNER, package 8 R4].
  Test: shield -2 in hand -> climb -2; in the bag -> 0; shield -2 + armor -3 -> -5.

## Masterwork [OWNER, package 8; package 9 closes Q39, Q40]
- An item flag "masterwork" (command set_item_masterwork). The flag is the ONLY way: masterwork is never written into
  the "not activated" tab.
- Masterwork weapon: +1 to attack, type enhancement. While the weapon is ACTIVATED with enchantment +1 or higher,
  masterwork is OFF and cannot turn on (the item view shows masterwork_active = False with the reason id
  "enchant_active"). Not activated, the weapon counts as masterwork. An activated tab without enchantment N (an active
  ability like fire arrow 3/day) does not switch it off. Opposite signs of equal size cancel (+1 masterwork and a -1
  enhancement penalty -> 0). No damage, no lucky attack. Tests: plain +1; +2 not activated +1; +2 activated: off, +2;
  fire tab only: +1.
- Masterwork armor / shield: its Str/Dex skill penalty is permanently 1 smaller, never above 0 (-1 -> 0, 0 -> 0),
  whether activated or not. Enchantment on armor does not lower the penalty; both apply (enchantment adds AC,
  masterwork lowers the penalty). Broken: masterwork -1 first, then x2 (-3 -> -2 -> -4). Test: +2 masterwork armor -3
  activated: penalty -2, AC 10 + 4 + 2.
- Item HP 0: masterwork gives nothing either.

## Enchantment [OWNER, package 5]
- An item has an enchantment level N (weapons, armor, shields).
- Weapon: +N to attack, damage and the lucky attack (type enhancement).
- Armor and shield: +N to the armor / shield bonus (raises the "armor" / "shield" layer).
- ALL three kinds: hardness (HD) +2*N, item max HP and current HP +1*N.
- Other enchantment effects (crit protection 25%, fire d6 on attacks, ...) are ordinary item effects in the common
  effect system (D14); no code per kind, the number of kinds is not limited. An effect may carry dice and a text note.
- Tests: sword +3 -> hardness +6, HP +3; armor +2 -> armor layer +2, hardness +4, HP +2; shield +1 -> shield bonus +1;
  "fire d6" stays an item effect.
- [OWNER, Q30] Enchantment is an ACTIVATION effect. All bonuses of the enchantment level N (attack, damage, lucky
  attack of a weapon; armor and shield bonus; hardness +2N; item max HP and current HP +N) count ONLY while the item is
  activated.
- A not activated item gives its base values (the item's own armor / shield bonus, weapon damage) plus its "not
  activated" tab (e.g. a special non-magic material writes its non-magic bonus there; masterwork is the item flag,
  see "Masterwork").
- An item with no activation price is an ordinary item: always off, it cannot be activated (soft refusal), and its
  enchantment never counts.
- Extra weapon effects (fire d6 and the like) go into the "activated" tab and work only while activated.
- Deactivation (the short rest for "day" items, the long rest for all) removes the enchantment bonuses.
- Order of item numbers [OWNER, package 9, closes Q38]: the item's own base first, then enchantment N (only while
  activated), then the mastery picks. Hardness = (base + 2N) * (100 + mastery percent) / 100, rounded down; the picks
  "+30%" and "+70%" are ADDITIVE (both = +100%, x2, not x1.3 x1.7). Max HP = base + N + "HP +1" picks.
  Tests: hardness 5, +2 activated, +30% -> (5 + 4) * 1.3 = 11; +30% and +70% -> 18; not activated -> 10.

## Item HP [OWNER, package 6, closes Q31]
- Item HP is stored as the CURRENT number (not as "damage taken"; no migrations, D1).
  Max = base max + HP from weapon mastery + N from enchantment (enchantment only while the item is activated).
- Switching an enchanted item ON: current HP +N (the enchantment bonus, flat, not proportional).
  Switching OFF: current HP * (new max / old max), rounded to nearest; a positive value is never rounded to 0
  (switching off never breaks the item by itself).
  Example: base 10, enchantment +3, active 13/13, damage 6 -> 7; off -> 7*10/13 = 5; on -> 8.
- Broken = item HP <= 50% of max (and > 0).
  Weapon: -2 to attack and damage with this weapon.
  Armor and shield (a shield counts as armor): the AC bonus is halved, rounded down; the armor skill penalty doubles.
- Item HP 0: the item does not work, no bonuses at all (no base values, no enchantment, no tabs). [OWNER, package 8
  R2] This includes an ACTIVATED item: +N attack/damage/lucky, armor/shield +N, hardness +2N and extra effects are all
  gone. Test: +3 sword activated at HP 8/13: +3/+3, lucky 17, hardness 16; at HP 0: 0/0, lucky 20, hardness 10.
- Mastery in item numbers [OWNER, package 8 R3]: the weapon mastery picks "weapon HP +1" and "durability +30% / +70%"
  of the item's group change its max HP and hardness (weapons.md).
  - A WEAPON [OWNER, package 79, Q524: "Эти бонусы действуют, если оружие надето и выбран правильный тип оружейной
    группы (который дает прочность и хп, например)"]: the picks of the way the weapon is used with now (chosen: its
    main attack record; else automatic, the way with the highest level) work while it is in the hands, with or without
    an attack record. Another way, or not in the hands = no such bonus. The stored HP stays when the weapon is taken
    off: the present HP is only shown limited by the maximum, so taking it off neither damages nor heals. Tests: base
    11 + HP pick, in hands the right way 12, another way 11, off 11, on again 12 and the notches unchanged.
  - A SHIELD (and a thing that is no weapon): the group of its main attack record (package 12: every record is a main
    record; with several, the primary one, else the first, Q76; no record -> no picks). A shield attacks through
    group Contact, so Contact picks reach a shield the same way.
  - Tests: base 11 + HP pick -> 12 (6 of 12 is broken, 6 of 11 is not); hardness 10 with +30% -> 13, with +30% and
    +70% -> 20.
- Item HP below 0: destroyed for good (state "destroyed": cannot be activated, cannot be healed; stays in the list,
  grey, removed only by hand).
- Commands: damage_item(iid, amount), set_item_hp(iid, value) (manual, edit mode).
- Repair [OWNER, Q32]: by hand in edit mode (set_item_hp), or for money ("The common shop" below, queue task 60).
- Notches [OWNER, package 9 G]: command hit_item(item, damage) (damage_item stays the raw HP change). 1 notch = 1 item
  HP lost; notches = floor(damage / FINAL hardness) (base + 2N while activated + mastery). A durable item (flag; default
  yes for armor and shields, no for others) loses at most 1 HP per attack (source note: armor and shields cannot take
  more than one notch per attack). Hardness 0 or not set: no automatic notches, a clear refusal (use damage_item).
  Tests: hardness 5: damage 4 / 5 / 9 / 10 -> 0 / 1 / 1 / 2; durable 10 -> 1; +2 activated (hardness 9): 17 -> 1,
  18 -> 2; broken 5/10 hit 10 -> 3, then 15 -> 0.
- [OWNER, package 7] Armor and a shield at item HP 0 cannot be put on: the equip command refuses with a clear message.
  If such an item is already worn (its HP fell to 0 after damage), it counts as taken off: no AC bonus and no armor
  skill penalty. A weapon at HP 0 can be held, but gives no bonuses and no damage dice.
- A destroyed item (HP below 0) stays in the list, grey, gives nothing, cannot be activated or healed. Only the player
  removes it by hand (command remove_item, works for any item). Items are never removed automatically.
- Tests: the example above; a positive HP is not rounded to 0 when switching off; broken at exactly 50% and below,
  not at 51%; broken sword -2 attack and damage; broken armor 5 -> 2, armor penalty x2; shield like armor; HP 0 gives
  nothing; HP -1 destroyed and cannot be activated; a broken weapon shows -2 in the attack table.
- An item without HP (no base HP and no current HP entered, e.g. a ring) is not tracked: always working.
- Tests (package 7): armor at 0 HP -> equip refused; worn armor that drops to 0 -> AC without armor and no skill
  penalty; a shield the same; a weapon at 0 HP is held without bonuses; a destroyed item stays in the list and is
  removed only by remove_item; remove_item works for an ordinary item.
- Tests: +5 masterwork sword not activated: attack +1 (masterwork flag), damage +0; activated: +5; no price -> cannot be
  activated, no enchantment; +2 armor not activated -> base armor only; fire d6 only while activated; the short rest
  switches a "day" item off and the enchantment is gone.

## Item codes / sharing [OWNER]
- Any item/ability/etc -> code copied to clipboard. Code -> import as item. [package 18] Built for catalog entries:
  store.export_entry / catalog_import_entry (catalog.md "Catalog files").
- [OWNER, package 78] "Paste a text into the catalog and it makes, in the user folder, an ability or an item. The item
  matters, abilities do not." Every item of the sheet has "Copy the code" (card, Inventory), also outside the editor
  mode; "Paste a code..." stands in the catalogs and in Inventory (there: "added to your catalog, put it into the bag?").
- An item becomes an entry of weapons (has groups or is a weapon), armor_shields (armor or a shield), else items, with
  every field except the state of one character: current charges, rerolls left and HP, worn / held / place, activated,
  bought qualification, "conditions met", the source label, the id and the picture.
- The code carries the OWN entries the entry names (wp/app/data/share_links.json: weapon groups and their parents,
  statuses and what they end into ...), followed to the end, loops safe; shipped entries do not travel. Import: a linked
  entry identical to an own one is reused, else it gets a new id and the links are rewritten; all or nothing.
- A status of use or aftermath of an item is chosen by name; a status from the catalog comes to the sheet (inactive)
  when the item is taken or the field is saved, so "Use" finds it.
- A code is found inside any text (chat quotes, ```, line breaks). Longer than 1900 characters: the copy window warns
  that one Discord message may not hold it and offers a file; "Paste a code..." also reads such a file.
- A code is data of a stranger: the limits of limits.json, the schema of every entry, the formula check; nothing is run.
- Tests: model/test_pkg78c, ui/test_p78c (every item shape -> code -> take gives the same item; broken codes write
  nothing).
- Whole character copy, PDF export. UI must not block copy.

## Enabled / disabled (activation) [OWNER]
Mechanism: ARCH/mechanisms.md#item-activation-tabs.
- "Enabled/disabled" mainly means activation of enchanted/special items.
- Passive requirements: Qualification, skill X with Y ranks, Court X level Y.
- Activation has two kinds [OWNER]: "day" (active until the end of the SHORT rest) and "decade" (until the end of the LONG rest).
  The item card has a spirit price for each kind (usually 1 for day, 5 for decade, any X possible); a kind without a
  price is not offered. An item with no price for day nor decade is NOT activatable: activation gives a soft refusal
  "activation price not set" and nothing changes. If only one price is set, that one works.
  Short rest switches "day" items off, long rest switches off all.
  Cost may also be stat damage, HP, etc.
- Consumables: usually 1 spirit to activate.
- Not activated items give fewer bonuses. Example: +5 magic sword (+5 attack, damage and lucky attack = enchant bonus):
  inactive it is only a masterwork sword (flag) giving +1 attack, nothing else.
- Item activation data [OWNER, simplified]: item has two tabs: "not activated" and "activated". Either one set of effects or the other, never both.
  (An additive item just repeats the base effects in the activated tab.) No mode flag.

## Consumables [OWNER, package 13 D]
- Item fields quantity (default 1) and consumable (bool). Weight counts unit weight * quantity (for every item).
- Command use_consumable(item_id, n=1): quantity -n, refused below 0 (and for a non-consumable). At quantity 0 the item
  stays in the list, greyed (derived flag spent) and weighs 0; only remove_item deletes it. Items are never removed
  automatically, except with the checkbox «Удалять, когда закончится» [OWNER, packages 69, 70] (items_tabs.md "«Количество»").
- Optional field throws (package 91): the dice the use throws at somebody ("1d6 cold", "healing 2d6", for the undead), the
  same rows as the damage of a spell. "Use" copies that throw with the press; HP given by dice (on_use, "1d8+2") too.
- Optional field on_use_status (a status id in the container): using the consumable activates that status; if the
  status cannot be activated (already active, no charge...) the whole use is refused (assumption Q87).
  Package 87B: a status that is not on the sheet does not refuse the use, the program only warns.
- Package 87B: a pile of plain things (quantity above 1, no charges) goes by the piece like a consumable when it is used;
  one plain thing only shows its text.
- [OWNER, package 87B] Changing the weapon never costs actions (commands arm, take_hands): the free hand first, else the
  hand it was last in; what is in the way goes into the bag. A remembered set of the hands (Character.hand_sets) is taken by
  one press; what is gone is left out with a warning.
- [OWNER, Q86] The older field count is removed; only quantity remains (old files: count is dropped on load; the
  weapon catalog uses quantity, e.g. bolts x10).
- Tests: 3 potions of 5 L -> 15 L, after one use 10; at 0: spent, weight 0, still in the list; refusals; the status
  starts; remove_item deletes a spent item.

## Charges and cooldown [OWNER, package 14 B; closes Q94]
Mechanism: ARCH/mechanisms.md#charges-usage-and-recharge.
- Anything usable may have charges and a cooldown: an item (and its abilities), a status entry, a feat, an attack
  record, a maneuver. Optional fields (Usage): charges_max, charges_current, recharge ("short_rest" | "long_rest" |
  "combat_start" | "combat_end" (package 17) | "cycle_end" (package 70) | "manual"), cooldown_rounds, cooldown_current. A status keeps its existing charges (rest rules as
  before, Q97) and gets cooldown_rounds / cooldown_current.
- Commands: spend_charge(owner_kind, owner_id, n=1) (refused below 0 or while cooldown_current > 0; with
  cooldown_rounds > 0 the spending starts the cooldown), set_charges, restore_charges.
- The tick lowers cooldown_current by 1 for every owner. Rests and start_combat restore by the recharge rule (a long rest
  also restores "short_rest" charges, like pools: assumption Q96).
- Item charges live on the item (Q94); the old by-name item charges (Character.charges kind "item") are dropped on
  load (D1). The active list shows charges only of worn / held items.
- There is no separate "class / race ability" entity: such abilities are resource pools or statuses.

## Base contents [OWNER text above; built in package 16 G7]
- An item left at the base = not carried, not worn, not held. It takes Item.base_slot_cost slots (default 1; grey
  items: spent or destroyed, 0) and gives the effects of its acting tab ("Strong": +2 Str, 10 slots). base_view =
  (used, max, over); max = base slots (+ whole attention base points + effects "base_slots"); over the max is shown red,
  never refused. Tests: Strong at the base -> Str 12, 10 of 5 red; two items + a spent potion -> 2 of 5.
- [OWNER package 44, decision 3, closes Q117] At the base only "base buff" items give bonuses: items that take base
  slots and give permanent bonuses while they lie at the base (flag Item.base_buff, editable in the item form; the
  owner example "Strong" is one; package 45: not a shipped catalog item). Ordinary weapons, armor, activated items and slot items give NOTHING at the base;
  their bonuses act only while worn / held. An item gives either its normal bonuses or, when activated, its activated
  bonuses. [OWNER, package 70] The flag is the checkbox «Нематериальный» of the item (items_tabs.md): the only mark of a base buff. Tests: Strong at the base -> Str 12; a longsword
  with +1 attack at the base -> attack unchanged, held -> +1.

## Load display (package 30) [OWNER; closes Q197; the numbers do not change]
- From 0 to the light limit: "light". Above light up to the maximum (the heavy limit): "load" (the old "heavy" state,
  shown as "Нагрузка"). Above the maximum: overload, shown as "you are overloaded and can only drag" (red).
- The view gives the carried weight, the category key (light / heavy / overload), both limits and the text "40 of X"
  (X = the maximum). Example: Str 14 (+2): light up to 7.9 B = 79 L, maximum 12.9 B = 129 L.

## Containers, requirements [OWNER package 52; built in package 52]
Mechanism: ARCH/mechanisms.md#containers-and-requirements.
- Owner: "The base, the inventory, Разгрузка, Кукла and База must be REAL, not stubs." An item is in ONE place: the
  bag, the Разгрузка (Item.pouch), the base (not carried), a doll slot (worn) or the hands. Moving is a command
  (move_item: bag / pouch / base); putting on an item from the base brings it along.
- Разгрузка (Q384, the safest version): consumables, capacity "Base 10 L" (constant items.pouch_capacity_l; effects
  pouch_capacity add); over it or a non-consumable = a warning, never a block; its items are carried (they weigh).
  Tests: potions 3 x 2 L = 6 of 10; + a rope 5 L = 11 of 10, two warnings; a worn belt pouch_capacity +5 -> 15.
- [OWNER, package 67] "Every item has a slot; no slot = a base bonus." Every armor of the catalog goes into the slot "armor"
  («Броня»), a shield into the hands; every worn item is visible on the doll (check: doll_layout.unseen). [OWNER, package 70] CHANGED for own items: no slot = an ordinary thing of the bag (items_tabs.md).
- Кукла: one item per slot (swap takes the old one off); an item put into ANOTHER slot goes in with the warning
  "обычно носят в другом слоте" (warn, never block); the bonuses of a worn item count while it is worn (D-SRC2).
- База: "занято X из Y" on the База tab (and the tower line "Башня: занято X из Y" on the База and Класс tabs,
  Q339 / Q386); a base item "by agreement with the master" is made by hand («Нематериальный»: name, description, slots,
  bonus in the effect editor, a button = charges); over the slots = a warning. Tests: 6 items of 1 slot on 5 slots ->
  6 of 5 with the warning; "Strong" made by hand: 10 slots, +2 Str at the base only.
- Requirements (owner: "requirements of an item can be ANYTHING, so they are written in the item DESCRIPTION"): the
  field "Требования" (free text), the checkbox "Я подхожу под условия" (the player ticks it), the field
  "Квалификация" (a name; the qualification is BOUGHT like a feat: a catalog training, price not set yet, Q385).
  Unticked requirements or a qualification not owned: a yellow mark and a warning, never a block (Q388).

## Armor and shields of Годбаунд [OWNER 2026-12-25, package 87C W]
- 10 armors and 5 shields of the document stand in the place of the common ones under this rule set. The only number that differs:
  Ламеллярка, max Dex 2.
- An attack with a shield in a combat: its bonus to AC does not count until the next round (a status by itself).
  Light shield 1d4, finesse; heavy 1d6; the tower shield: -2 to every attack while it is held, no blow with it.
- An effect may put other numbers in the place of the two base numbers of the load: Тилахун полнокровный 20 + Str and 30 + Str
  (in the old unit of 10 balks: 200 and 300 balks, +10 for every point of the modifier).
- An activation may cost less spirit («Артефактор» -3, never below 1), a consumable nothing.

## The common shop [OWNER 2026-12-27, package 93]
An entry with the field `shop` (`rn_common`) has no organisation: it neither gives nor disturbs the bonus of a brand.
- Price without a check (Appraise, Diplomacy, Knowledge (geography and economics)): 150 %. In the creation 100 %, no check.
- [Q673, queue task 60] The card of an own thing has "Sell" and "Repair" with the sum on the button. Selling gives 20 % of the price back
  and the thing leaves the sheet; repair costs 10 % of the price and makes the HP of the thing full (before: 10 % for each HP, words
  only). A pile goes as a whole: its share of the pack the shop sells. A destroyed thing is not repaired. Nobody knows the price = the
  player types the sum. A thing with charges is sold after a question. Money below 0 = a warning. Commands sell_item, repair_item.
  Tests: price 15 -> 3 and 1.5; 5 arrows of a pack of 10 for 0.2 -> 0.02; model/test_p98f_shop, ui/test_p98f_shop_ui.
- Class of access 1-5: 1 = may be bought anywhere, 5 = only from the makers, rare even there.
- Armor and shields of this shop take at most 1 damage at a time (`durable`). The tower shield: -2 to attacks, proficient or not.
  A penalty to attacks written on ANY shield counts for every attack, also when the shield names no weapon (package 94 C1).
- A thing with a range of a throw (TH) can always be thrown, the group «Метательное» on the sheet or not; who is below the level the
  list of that group asks pays the usual -4 (package 94 C4: every dagger of Ranniag, the ritual ones too).
- One rounding of every price: to hundredths, up from half (package 94 C10): food for a day 0.05 without a check = 0.075 = 0.08.
- Food: a ration 0.25, food for a day 0.05; it goes into the line "Food".
- A new hero of Ranniag has the fist of this shop: 1d3 / 1d4, B/P/S, Contact Amateur. Old sheets keep theirs.

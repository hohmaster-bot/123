# Item tabs: Inventory, Unload, Doll, Base; money and food [OWNER, package 69]

Mechanism: ARCH/mechanisms.md#item-places. Weight, item HP, activation: gear.md; the list of slots: doll.md.
Window: UI/TABS_INVENTORY.md.

## The slot decides where an item lives [OWNER, package 69, Q482 final]
- Owner: "An item WITHOUT a slot IS A BASE ITEM. It lives in «База», gives its bonuses as base buffs («бафы с базы»),
  takes base slots and can never be worn." No «Надеть» for it, no place on the doll, it never leaves the base.
- The slot is read from the card (derived, nothing is rewritten in a file): the typed slot; else the hands (a weapon, a
  shield, anything that needs hands), the armor slot (an armor bonus), the unload (a consumable). Nothing of this = no slot.
- Every item has a place: bag, unload, doll, hands or base. Unarmed combat is in none of them (below).
- An old file: an item without a slot stands at the base, whatever the file says about wearing it; give it a slot in its
  form and it can be worn again.
- Tests: a ring without a slot: place base, refused to wear and to move to the bag, +1 AC counts from the base; the same
  ring with the slot "fingers": in the bag it gives nothing, worn +1.

## Bag («Инвентарь»)
- Everything that is not worn. Shown: picture, readable name, effects in words, weight, charges, durability, state; only
  the buttons that fit the item. «Надеть» (an item of a slot goes to the doll), «В разгрузку» (a consumable), «На базу».
- «Сбросить сумку» = gear.md "Bag" (the weight of the bag and of the food does not count until it is picked up again).
- Durability: shown as "7 / 10"; the window sets it or takes damage (gear.md "Item HP").

## Item data never disappears [OWNER, package 69, Q487]
- "An item's resource exists while the item is owned (bag included); taking an item off / moving it between tabs keeps
  all its data (charges, durability, edits, resource values)."
- Worn in another slot than its own: the card keeps its own slot (Item.worn_slot remembers the chosen one).
- Tests: a wand with 3 of 5 charges, 4 of 6 HP, a resource 1 of 2: worn, taken off, to the base, back: the same card.

## Unload («Разгрузка»)
- A consumable = an item with CHARGES that are used up (a scroll 1 or 3, arrows 20: "arrows are just an item with 20
  charges"); a thing counted by pieces (3 potions) is the same with its quantity as the charges.
- −1 / +1 / a typed number change only the charges: below 0 and above the maximum of the item are refused. «Использовать»
  also starts the status of the use (gear.md "Consumables").
- At 0 the item is grey, weighs 0 and stays until it is deleted by hand. The checkbox «Удалять, когда закончится» (per
  item, off by default): at 0 it is deleted by itself, in the SAME undo step (undo brings the charge and the item back).
- Capacity in litres: over it a warning (gear.md "Belt (unload)").
- Tests: arrows 20 -> use -> 19; 1 -> 0: still there, spent, weight 0; with the checkbox 1 -> 0: gone, one undo -> 1.

## Doll («Кукла»)
- Every slot has a picture of its TYPE; a worn item with a picture of its own shows that one. The pictures are simple
  line drawings made for this program (wp/ui/data/slot_icons.json), no foreign licence.
- A click on an empty slot lists the fitting items of the bag (then the items of other slots: allowed with a warning); on
  a filled one: take off, the item card, change, the other hand.
- Wide tab: the tiles around a figure; narrow: a compact grid.
- «Рукопашный бой»: always ready, also with both hands busy; nothing can be put into it; not an item of the bag, cannot be
  moved or dropped. «Изменить» makes an own version BESIDE the base card: the copy is edited or deleted, the base card
  always stays.

## Base («База»)
- A second inventory. «Слоты базы: занято / всего» instead of the weight; over it a warning, never a block. A click on the
  counter opens the purchase of a base slot, the same window as on «Тренировка».
- ANY item has the number «Слоты базы» (Item.base_slot_cost, 1 unless typed). It matters only while the item lies at the
  base: there only the slots count (no weight, no load); in the bag, on the doll and in the unload only the weight.
- Only the base items (no slot) give bonuses at the base, and they cannot be moved to the bag. Any other item can be moved
  there and back; there it is only stored and gives no bonuses.
- Tests: a chest 100 L with 2 base slots: bag -> load +100, base 0; at the base -> load +0, base 2. A sword with +1 attack at
  the base: attack unchanged. A laboratory without a slot, skill +2: the skill has +2.

## Money («Деньги») [OWNER, package 69; replaces "money is narrative", packages 17 and 42]
- One number the player types and changes freely, in gold, parts allowed (stored in silver: 1 gold = 10 silver, constant
  items.silver_per_gold, the number of the weapon cards "price in silver (1 gp = 10 sp)").
- A catalog purchase takes the price of the card, if the card has one; without a price nothing can be bought for money
  («Добавить» takes it for free). Below 0: a warning, never a block.
- What the catalog has: weapons `price_sp` (silver), armor and shields `price` ("3 gp", "5 sp"). The first armor set writes
  its prices as "15 pr.": which money it is, is not known (Q489): not bought, only added. Other items have no price field.
- Tests: 25 gold, a dagger for 1 gold (10 silver) -> 24; 0 gold -> -1 and the warning; undo gives the money back and takes the item away.

## Food («Еда») [OWNER, package 69]
- The number of pieces and the weight of ONE piece; load += pieces x weight. "Nothing more complex." The food lies in the
  bag: a dropped bag takes its weight away too.
- Tests: 6 pieces of 2 L -> load +12; the bag dropped -> +0.

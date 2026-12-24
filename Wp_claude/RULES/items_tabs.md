# Item tabs: Inventory, Unload, Doll, Base; money and food [OWNER, packages 69, 70]

Mechanism: ARCH/mechanisms.md#item-places. Weight, item HP, activation: gear.md; the list of slots: doll.md.
Window: UI/TABS_INVENTORY.md.

Weights are in balks, «б» (gear.md "Weight", package 72); "L" in the lines below is the same unit.
## Where an item lives [OWNER, package 70: the correction, replaces Q482 of package 69]
- An item WITHOUT a slot is an ORDINARY item: it lives in the bag («Инвентарь»); it may be put on «База» and taken back. It
  cannot be worn: there is no place for it on the doll.
- The checkbox «Нематериальный» on the item = a base buff: weight 0, it MUST be on «База», cannot be moved out, cannot be
  worn. ONLY these items give bonuses from the base; any other item on the base is only stored and gives nothing.
- «База» is just a second bag from which some things (the «Нематериальный» ones) cannot be taken.
- The slot is read from the card (derived, nothing is rewritten in a file): the typed slot; else the hands (a weapon, a
  shield, anything that needs hands), the armor slot (an armor bonus), the unload (a thing with a quantity). Nothing = no slot.
- Every item has a place: bag, unload, doll, hands or base. Unarmed combat is in none of them (below).
- Tests: a ring without a slot: place bag, refused to wear, moves bag <-> base, +1 AC counts nowhere; the same ring
  «Нематериальный»: place base, weight 0, refused to wear and to move, +1 AC counts; a ring with the slot "fingers": in the
  bag it gives nothing, worn +1.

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

## «Количество» or «Заряды» [OWNER, package 70; replaces "a consumable = charges" of package 69, closes Q491]
- «Количество»: what is used up: arrows, potions, scrolls, bought things (the checkbox «Расходуется», Item.consumable, and
  ammunition). It changes only by hand (-1 / +1 / «Задать»: bought more arrows, no maximum, not below 0) and by «Использовать» (-1).
- At 0 the row turns grey and stays (weight 0). The checkbox «Удалять, когда закончится» (per item, off by default) exists
  ONLY for things with a quantity: at 0 the item is deleted by itself, in the SAME undo step (undo brings it back).
- «Заряды»: abilities and items like a wand: now / maximum. Each has a moment when they come back, chosen in its form: «Конец боя»,
  «Короткий отдых», «Длинный отдых», «Конец цикла», «Только вручную» (and «Начало боя», which the core already had:
  rest.md "What is restored when"). Charges at 0 never delete anything.
- A «Нематериальный» item may ALSO have a quantity (a base bonus with a finite supply): it stays on «База», never goes to
  «Разгрузка», gives its bonus while the quantity is above 0; -1 / +1 / «Задать» / «Использовать» work there; at 0 it is grey and
  gives nothing (or is deleted, with the checkbox).
- A thing with both the mark «Расходуется» and charges in its form counts its quantity.
- Tests: arrows 20 -> Use -> 19; 1 -> 0: still there, grey, weight 0; with the checkbox 1 -> 0: gone, one undo -> 1; a wand 1 of 3
  -> 0: still there, the checkbox refused; its charges come back at each chosen moment and at no other; a base item +1 AC with a
  quantity 1: 11; after Use 10, still on the base.

## Unload («Разгрузка»)
- The material things with a quantity live here: a bought or new one goes here by itself; it may be moved to the bag or to
  the base by hand (there it is only stored).
- «Использовать» also starts the status of the use (gear.md "Consumables").
- Capacity in balks («б»): over it a warning (gear.md "Belt (unload)").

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
- Only the «Нематериальный» items give bonuses at the base, and they cannot be taken from it. Any other item can be moved there
  and back; there it is only stored and gives no bonuses.
- Tests: a chest 100 L with 2 base slots: bag -> load +100, base 0; at the base -> load +0, base 2. A sword with +1 attack at
  the base: attack unchanged. A «Нематериальный» laboratory, skill +2: the skill has +2.

## Money («Деньги») [OWNER, packages 69, 70; replaces "money is narrative", packages 17 and 42]
- One plain number the player types and changes freely (Character.coins), a fraction too since package 72 (Q503). No silver, no gold, nothing is converted.
- [OWNER, package 70, closes Q489] "Prices are plain conditional units: "15" = 15, "15 пр." = 15." The number of the card is the
  price, the word after it is not read ("3 gp" = 3).
- [OWNER 2026-12-17, package 72] The weapon prices that were in silver are divided by 10 (the scale of the armor now): a
  dagger 1, a crossbow 1, a stiletto 0.5, spiked gauntlets 0.5, a staff 0.2, bolts 0.1. Nothing else changed. Q495: one unit
  later, owner.
- A catalog purchase takes the price of the card. Items without a price are loot: they can only be added for free
  («Добавить»). Below 0: a warning, never a block.
- Tests: 25, a dagger for 1 -> 24; 0 -> -1 and the warning; 1 - 3 x 0.1 = 0.7; undo gives the money back and takes the item away.

## Food («Еда») [OWNER, package 69]
- The number of pieces and the weight of ONE piece; load += pieces x weight. "Nothing more complex." The food lies in the
  bag: a dropped bag takes its weight away too.
- Tests: 6 pieces of 2 б -> load +12; 5 of 0.1 -> +0.5; the bag dropped -> +0. [OWNER, package 70, closes Q492: yes]

## Old files [OWNER, package 76; replaces the reading of old files of package 70]
"Нам плевать на старые сохранения и работу над их открытием. Мы приведём всё к общему знаменателю через каталог и связанные с
ним источники и возможность по образцу создавать свои." No code reads an old file in a special way: unknown fields are dropped,
the rest of the file is taken as it is.

## Brand of a thing [OWNER 2026-12-23, package 84]
The line «Бренд» of a thing is a list: «Без бренда», the organisations of the character, those of the catalog (choosing
one also gives the character its card), «Свой текст...» (the old plain word). An organisation removed while things have
it: the things keep its name as plain text. «Копировать код» carries an own-made organisation. The stamp stands in the
lower right corner of the thing's picture (lower left in a cell of the quick panel), beside the name in lists with small
icons; the strip of stamps at the top of «Инвентарь», «Кукла», «Разгрузка», «База». Count and bonuses: modules.md.

## Tower bonuses are not things [OWNER 2026-12-24, package 86]
- The list of items and the tab "Base" do not show them; they live in the tower section of the card (RULES/classes.md).
  Their ids stay; a character who has them keeps them, finished.

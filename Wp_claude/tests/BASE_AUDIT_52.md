# Package 52 Part 0: audit of the four containers (inventory, Разгрузка, Кукла, База)

How: the real window offscreen (MainWindow, Session; Character training 2000), every step through the UI handlers
(catalog page Buy / Add buttons, the Inventory page buttons, the Journal Undo), then by reading the code where the
window had no control at all. Date 2026-12-08, commit 3dd76ca (before the package).

Words: works = a window control does it and the numbers are right; stub = a tab / button that does nothing or shows a
placeholder; missing = the engine command exists (or not) but NO window control reaches it; broken = a control exists
and does the wrong thing.

## Inventory (tab "Инвентарь")

| function | state | fix (package 52) |
|---|---|---|
| Add an item from the catalog (Каталог > Предметы / Оружие / Броня > Взять бесплатно) | works (ring_of_guard, healing_potion, bolty, a tower item added) | none |
| Buy an item from the catalog | by design greyed: items have no training price ("money is narrative, Add only", catalog_schemas take_note, package 42 P4) | none (stays Add only) |
| Add a custom item by hand | missing: no button; only the editor form edits an EXISTING item | button "Новый предмет" (command add_own_item + the item form) |
| Edit an item | editor mode only (generic form, ~30 fields); the player cannot edit even his own hand-made item | "Изменить": own items (source own) in play mode, every item in the editor mode; short form items_own |
| Remove an item | editor mode only (remove_taken); the play command remove_item has no button | button "Выбросить" (remove_item, play, undo) |
| Equip (Надеть) | works for a slot item (ring -> fingers); a weapon / ammo is "worn" without a slot instead of held | Надеть keeps equip_item; new "В руки" (equip_hands) |
| Take into the hands | missing (equip_hands has no control) | "В руки" on Inventory and the two hand rows of the Кукла |
| Unequip (Снять) | works | none |
| Where an item is (bag / doll / hands / base / Разгрузка) | missing: columns "worn" / "in hands" only; a base item looks like a bag item | column "Где" |
| Move to / from the base | missing (Item.carried has no command; GAPS GP23) | command move_item(place base / bag / pouch); buttons "На базу", "В сумку" |
| Use a consumable | missing (use_consumable has no control) | button "Использовать" (consumable: use_consumable; an item with charges: spend_charge) |
| Activate / deactivate an item | missing (activate_item has no control) | buttons "Активировать" / "Деактивировать" |
| Item hover | broken: empty for an ordinary item (only qualification abilities / links show); no description, no source | hover: description, requirements, source, place, effects |
| Load "X из Y" | works (0 of 109 L light; the base item weighs 0) | none |
| Undo | works (Журнал > Отменить, the Session stack) | none (new commands are undoable) |
| Save / reload | works for the stored fields (Item.carried, equipped, slot) | new fields saved by the dataclass writer (tested) |

## Разгрузка (unload / belt pouch)

| function | state | fix |
|---|---|---|
| Container "Разгрузка" | missing: only a doll slot belt_pouch (ONE item); RULES/gear.md "Belt (unload)": "Consumables slots (potions, scrolls). Base 10 L." and doll.md "base 10 L slots" | Item.pouch + move_item(place pouch); capacity 10 L (constant items.pouch_capacity_l) + effects target pouch_capacity; "Разгрузка: X из Y л" in the Inventory summary; over = a warning (Q384) |
| What it holds | not checked | a non-consumable put in it: a warning, never a block |
| Effect on load | n/a | items in the Разгрузка are carried: they count in the load (Q384) |

## Кукла (paper doll)

| function | state | fix |
|---|---|---|
| A view of the slots | missing: the items view has "doll" / "layout" data, NO window shows it | tab "Кукла": 22 slots + the two hands, what each holds |
| Put an item into a chosen slot | missing (equip_to_slot has no control) | "Надеть в слот" (the item list of the bag) |
| Wrong slot | equip_to_slot REFUSES (item_not_fit_slot): a block, against "warn, never block" | allowed with the warning wrong_slot ("обычно носят в слоте X"); the item's slot becomes the chosen one |
| One item per slot | works (slot_occupied refused; swap takes the other off) | "Надеть в слот" swaps (the old item goes to the bag) |
| Bonuses while worn | works (D-SRC2: the item's acting tab, Sources name the item) | none |
| Unequip removes the bonus | works | "Снять" on the slot row |

## База (base)

| function | state | fix |
|---|---|---|
| A view of the base | missing (base_view exists, nothing shows it; GAPS GP23 / GP31) | tab "База": the items at the base, "занято X из Y", the tower line |
| Put an item at the base / take it back | missing | "На базу" (Inventory), "Забрать в сумку" (База) |
| Base buff gives its bonus at the base | works in the engine (Лаборатория +1 skills) | shown in the hover |
| Over the slots | engine: red mark, never refused; the window shows nothing | warning base_over on the move + the summary in red |
| Tower slots "занято X из Y" | missing (GAPS GP02 / GP31) | tower line: used = base slots of the items tagged tower at the base (tagged_base_slots), max = the class number tower_slots; on the База and Class tabs |
| A base item "by agreement with the master" | missing | "Новый предмет базы": kind base, a short form (name, description, slots, base buff, charges = a button), bonuses in the effect editor |

## Class tab and own abilities

| function | state | fix |
|---|---|---|
| Class tab | stub: "Класс: эта вкладка появится на следующих шагах" | tab "Класс": the class record as Sources, professionalism, tower "занято X из Y" |
| Own ability | missing: no form | "Добавить свою способность": permanent / on-off (a status of the ability) / active (a panel button with a hover) |

## Item requirements and qualification (Part 2)

| function | state | fix |
|---|---|---|
| Requirements text | missing (Item has no field; RULES gear.md "Requirements: Qualification N or Court level X") | Item.requirements (form + hover) |
| "Я подхожу под условия" | missing | Item.requirements_met (checkbox on the Inventory tab); unticked with requirements = a yellow mark |
| Named qualification of the character | missing (the existing qualification is PER ITEM, 50 per level: a different mechanism) | Item.needs_qualification; the qualification is a catalog training (flag qualification, price empty: Q385); not owned = a hover warning |

Other stubs seen (not this package): the shell placeholder blocks of wp/ui/blocks.py (shell.placeholder) for blocks
without content, the Godbound / Ranniag trainings files are empty (no entries).

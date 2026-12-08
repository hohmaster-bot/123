# Package 52 report: the base and the inventory really work

Branch `Rework`. Owner text: "PACKAGE 52 - THE BASE AND THE INVENTORY MUST REALLY WORK". The four containers
(Инвентарь, Разгрузка, Кукла, База), item requirements and the qualification, the Class tab, the player's own
abilities. Class ability packs were not added (owner: "the player creates his own").

## Part 0: audit (Wp_claude/tests/BASE_AUDIT_52.md)
Run in the real window offscreen (catalog buttons, Inventory buttons, Journal Undo) and by reading the code where the
window had no control. Before the package:

| what | before |
|---|---|
| Inventory | catalog Add, Надеть / Снять, load, undo, save worked; NO add by hand, no hands, no use, no activation, no place column, the hover empty, Remove only in the editor |
| Разгрузка | did not exist (only the doll slot belt_pouch, one item) |
| Кукла | no window at all (the doll data existed); a wrong slot was REFUSED (against "warn, never block") |
| База | no window, no command to put an item at the base or take it back (GAPS GP23) |
| Класс | stub: "Класс: эта вкладка появится на следующих шагах" |
| Requirements / qualification | did not exist |

Stubs / missing controls found: 30 rows (the audit table), every one fixed below or sent to a question.

## Done (Part 1-3)
- **Инвентарь** (wp/ui/tab_gear.py, rebuilt): columns Имя / Где / Вес L / Кол-во / Состояние; the summary "Нагрузка X из
  Y; Разгрузка: X из 10 L; База: занято X из Y"; buttons Надеть, В руки, Снять, В разгрузку, На базу, В сумку,
  Использовать (a consumable or a charge), Активация (day / decade asked when both prices are set), Новый предмет (name
  prompt + a short form), Изменить (own items in play, every item in the editor mode), Эффекты, Выбросить (asks; undo
  in the Journal); the checkbox "Я подхожу под условия"; the hover: description, requirements and their warnings,
  source, place, base slots / base buff, effects, charges, the qualification abilities, the links.
- **Разгрузка**: Item.pouch + move_item(place pouch); capacity 10 L (constant items.pouch_capacity_l; effects
  pouch_capacity add); over it / a non-consumable: warnings; the items are carried and weigh (Q384).
- **Кукла** (new tab): the 21 slots and two hands with what each holds; "Надеть в слот" (the chosen item; swap puts the
  old one into the bag); a wrong slot goes in with the warning "Этот предмет обычно носят в другом слоте"; "Снять"
  removes the item and its bonus.
- **База** (new tab): the items at the base, "База: занято X из Y", "Башня: занято X из Y" (tower items carry the tag
  tower; Y = the class number 0 / 4 / 6, Q339 / Q386); "Новый предмет базы" (kind base: name, description, slots,
  base buff, a button = charges, the tag tower by the checkbox "В слоты башни"; the bonus in the effect editor);
  "Забрать в сумку", "Использовать", "Эффекты", "Изменить". Over the slots: a warning, never a block.
- **Requirements** (Part 2): Item.requirements (form + hover), Item.requirements_met (the checkbox), Item.needs_qualification
  ("Квалификация"); unticked / not owned: a yellow name and ⚠ in the state column, a warning in the hover and on
  Надеть / В руки / Использовать / Активация; never a block.
- **Qualification**: a catalog training with the field qualification (wp/catalog/data/trainings/qualifications.json,
  one sample "Квалификация (образец)"), price EMPTY: Buy refused "нет цены", Add (free) gives it; owned = a training or
  an ability of that name. The Training tab got a name search box ("Поиск по названию") that finds it.
- **Класс** (Part 3, new page): the class record (name, level; BAB, base saves, class mana, caster type, each "(источник:
  <класс>)"), "Профессионализм: N", "Башня: занято X из Y", the list of own abilities and "Добавить свою способность"
  (name, description, kind: постоянный эффект / вкл-выкл (баф) / активка (кнопка), charges, recharge, a hover number:
  name + formula), "Изменить" (short form), "Эффекты" (of the ability, or of its status for an on / off one). An active
  is a panel button (use_active) with the charges and the number on hover; saved and reloaded.
- Commands: move_item, add_own_item, set_requirements_met, add_own_ability (wp/commands/container_cmds.py); warnings in
  equip_item, equip_hands, equip_to_slot, use_consumable, activate_item; buy_training refuses an empty price.
- Model: wp/model/gear_view.py (place, the unload, the tower, the requirement marks), view items["gear"].
- Data: forms items_own / items_base / feats_own (forms.json, a form may name its collection), item kind base, the
  tag tower on the 10 shipped tower items, the catalog item fields text / requirements / needs_qualification / tags,
  the target pouch_capacity, the constant items.pouch_capacity_l; Russian and English texts (gear.*, class_tab.*,
  warning.*, tabs_page.*).
- Docs: RULES/gear.md "Containers, requirements" (the package text as consent), DESIGN.md 4, ARCH/mechanisms.md
  "Containers and requirements", ARCH/history.md, GAPS_50 (GP02, GP23 fixed; GP31 partly), STATUS.md, CLAUDE.md Now,
  ARCH/view_contract.md and REVIEW_PACK regenerated. Screenshots (dark): tab_inventory, tab_doll, tab_base, tab_class.

## Tests and breaks
- `python Wp_claude/tests/run_all.py` (run in this session after the last change): suites 170, passed 170, failed 0
  (168 before + model/test_pkg52a.py 15 cases + ui/test_p52.py 7 cases).
- New tests: container add / move / remove / save-reload (move-base, base-over, pouch, pouch-capacity, base-buff,
  save-reload, undo, refusals), slots (doll-wrong-slot, doll-one-per-slot, base-to-doll, tower), the requirements
  checkbox and the qualification warning (requirements, qualification), own abilities; in the window: inventory,
  requirements, doll, base-tower, training-search, class-tab, shots.
- Old tests updated (expectations changed by this package, reasons in the case texts): model/test_pkg24 (a wrong slot
  warns), test_pkg37a / test_pkg39b / ui/test_p37a / ui/test_p39b (+1 shipped training entry), ui/test_combat34 /
  ui/test_race36 (15 tabs, the Class tab has content), ui/test_tabs35 (the column Где, the summary).
- `python Wp_claude/tests/break_check.py <ids>`: AFFECTED mode (owner: item requirements and containers are not
  mechanics, no FULL run): breaks/pkg52.py (12 new) + every entry on a file this package changed = 95 entries, 95
  caught. Retargeted (text moved): p21-ilvl-dropped, p24-doll-fit, p35-tab-equip, p37-show-locked, p41-ui-gate,
  p41-record-one-step, p42-ui-spells-tab, p43-qual-hover, p44-base-convert, p50-training-taken; retired:
  p34-placeholder-tab (no tab shows a placeholder any more). A first run found p52-qual-no-price missed: the test
  now also presses the Training tab Buy (buy_training), caught.

## Changes to old rules
- pkg 24 C1 "an item must fit the slot" (refusal item_not_fit_slot) became a WARNING (wrong_slot): the owner's
  "Warn, never block" of this package; test_pkg24 d-commands now expects slot_occupied for a head item into the taken
  fingers; break p24-doll-fit retargeted (it is caught by test_pkg24 / test_pkg52a).
- Putting on / taking in the hands an item from the base brings it along (carried again, out of the Разгрузка).
- "Сбросить сумку" (ignore_bag_weight) no longer drops the Разгрузка items (they are worn on the body, Q384).
- Shipped catalog: +1 trainings entry (the qualification sample): test_pkg39b counts 485 -> 486 / 487, test_pkg37a lists
  it in the trainings view.

## Assumptions
Q386 (the tower counter by the tag), Q387 (own items / abilities made and edited in play; Выбросить in play; the wrong
slot), Q388 (requirements = text + checkbox, never a block; Q374 covered the same way). Item Buy stays greyed: items
have
no training price ("money is narrative", package 42).

## Open questions (ids)
Q384 (Разгрузка: L or slots, weight, access), Q385 (the qualification price), plus the assumptions Q386-Q388.

## Still open / not done
- Sources window of the base slots (GAPS GP31, P54); ROADMAP P52 "undoing a class / pack" was not in the package
  text: not done; the Разгрузка access cost (Q384); the 25 mana of a tower bonus
  stays manual; the doll is a list (the picture doll layout exists as data, not drawn).

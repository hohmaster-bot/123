# Package 60 report: the Russian interface (no spell translation)

Owner decision 2026-12-10: ONLY THE INTERFACE IS TRANSLATED. The spell catalog (2905 PF spells, 287 psionic powers,
their names and descriptions) stays English and was not touched. No mechanics changed: texts, names, layout only.

## Part 0: look (before the package)
- `python Wp_claude/tools/i18n_report.py` before: keys the program needs 1257; missing in ru **923**, missing in en
  **735** (689 missing in both). By area (ru / en): rules constants 328 / 328, reason 212 / 0, settings 160 / 160,
  catalog fields and kinds 121 / 121, status 44 / 41, panel 33 / 33, damage 12 / 0, skill 0 / 45, resource 3 / 0,
  theme 3 / 3, ui 3 / 0, warning 3 / 3, slot 1 / 0, tier 0 / 1.
- Keys in en.json but not in ru.json: 243; in ru.json but not in en.json: 46. Unused keys (texts no code asks for by
  the required() list; most are UI keys built at run time): 1427.
- Hard-coded UI strings: 66 string literals passed to widgets outside tr(); all 66 were id-like key fragments
  (column ids, object names), so **0 user-visible** English strings. A phrase scan of wp/ found 49 English phrases,
  all developer messages (CommandError English text, whose shown text is the reason key), class names or HTML formats.
  One tr() key literal had no ru text (reason.file_corrupt).
- ru texts containing Latin words: 44 (HP, Temp HP, Classic, Id, ROADMAP, PF, combat.md Actions ...).
- Owner terminology: six older Google Docs downloaded as text into `Wp_claude/RULES/owner_docs/` (README: older than
  RULES, terms only): character_creation, sheet_template, pain_rest_balance_injuries, combat_inventory, eastern_magic,
  crafting_doll_items. Where a number differs from RULES, RULES wins (listed below, nothing changed).

## Done
- **P1 keys** (commit "Package 60 P1"): every missing ru and en key filled: 212 refusal texts (reason.*), 328 rule
  constant labels / descriptions (ru written from the constant meaning, en = the constant description), 160 settings
  texts, catalog fields and kinds (copied from the matching form.field.* text or written), panels, damage, resources,
  themes, statuses (their catalog names), the English skill names, the choice.* words of the catalog values. After:
  **missing ru 0, missing en 0** (keys 1257). The package glossary applied everywhere (94 key texts switched, the
  table below): ББМ (was БМ / БМН / КМБ), БЗМ (was ЗМ / ЗМН / ЗБМ), ББА (was БМА), ХП (was HP / ПЗ; item ПЗ -> прочность),
  КД / Класс доспеха (was КБ / Класс брони), Рефлекс (was Реакция), кубик хитов / КХП (was кость хитов), Вещмешок
  (was Сумка), Вын / Лвк in formulas (was Тел / Лов), L in volumes, the doll slot words, Классик / Лайт / Годбаунд /
  Псионика for the modes, идентификатор for "id".
- **P2 hard-coded strings**: nothing user-visible was hard-coded (Part 0); the one tr() key without ru got its text.
  The enforcement test keeps it so (P5).
- **P3 refusals with numbers** (commit "Package 60 P3"): `wp/i18n/i18n.py` `shown()`: an id inside a refusal (a
  resource, a stat, a parameter, a damage type, a slot, a tier, a shield side, a grip, an attack type, a size, a mode,
  a catalog kind or field, a status) is shown by its name; a list by its names joined by ", "; `text_for` passes every
  value through it. Example: "Не хватает: Мана — нужно 5, есть 3" (was "mana"), "слот «Голова»" (was "head"). Every
  reason code of the code (CommandError calls) has a ru text with the same {values[i]} placeholders and no Latin
  word; every one formats.
- **P4 Russian names** (commit "Package 60 P4"): the shipped non-spell entries got Russian names with the English
  kept in `name_en` and shown in EN through `name_i18n.en` (68 names, the table below): armor and shields 23 (+ the
  set titles Страна 1 / Страна 2), items 3, the 22 doll slots (the owner document words exactly), damage types 12,
  the sample classes 3, statuses 3 (Ярость, Аура ки, Проклятая тьма). Skill tiers, size words and the catalog choice
  values are shown by choice.* keys (the catalog tab `value_text` uses them). Feat "Me Liquescit" kept (Q430). Spell
  statuses keep their Russian names; spells untouched.
  - The ids the program makes when an entry is taken (an item, a status) or an entry code is imported are made from
    `name_en` when the entry has one (`wp/commands/catalog_take_cmds.py` `_id_name`, `wp/catalog/catalog_cmds.py`
    `_add`), so a taken rope is still `rope`, not `verevka`: saved characters and old tests keep their ids.
  - The catalog list is sorted by the shown name, so the 3 items now come after the "Башня волшебника" buffs.
- **P5 enforcement** (commit "Package 60 P5"): `Wp_claude/tests/storage/test_i18n_p60.py` (22 cases): ru.json and
  en.json have the same keys, every required key has both texts, no ru text has a Latin word outside the allowlist
  (each allowed word with its reason), no new hard-coded literal reaches a widget outside tr() (AST scan; empty
  allowlist), every tr() key literal exists, all reasons / warnings Russian with placeholders kept, the glossary words
  and none of the old words, the P4 names. The RU / EN switch: test_shell s-language (retargeted to "Класс доспеха")
  and test_i18n (21 cases) pass in both languages.
- **P6 Russian screens** (commit "Package 60 P6"): `Wp_claude/tests/ui/test_p60.py` opens Klementin in Russian, dark,
  shoots every tab (`tests/ui_shots/ru_tab_<tab>_dark.png`) and 13 main dialogs / page windows
  (`ru_dlg_<name>_dark.png`), measures every visible label, button, table header and tab bar for cut-off text and
  looks for raw keys / English words. Found and fixed (by widths / wrapping, never by a shorter meaning):
  - the page button bars (Training, Base, Inventory, Notebook ... pages): the Russian buttons were squeezed in the
    narrow right column; now a wrapping row (`wp/ui/flow_layout.py` FlowLayout) keeps each full word;
  - the purchase dialog structured bar: the same wrapping row;
  - the combat tab top buttons: the Russian words made the window 40 px wider; now they wrap (the window is still
    wider than 1280 for Klementin, as it was in EN before the package: identity / resources columns, see "Still open");
  - table headers: the first run reported cut Russian headers; a check showed the measure was wrong (the style
    padding not counted), the widths were fine; `fit_columns` (style applied, then fit to contents) is used by the
    tables as a safeguard but changes no width today (no break entry for it).
  - After: no cut-off text, no raw key, no English word on the tabs and dialogs (besides the spell texts).

## Before / after counts
| | before | after |
|---|---|---|
| keys the program needs | 1257 | 1257 |
| missing in ru.json | 923 | 0 |
| missing in en.json | 735 | 0 |
| user-visible hard-coded UI strings | 0 (66 id-like literals) | 0 (enforced by h-no-hard-coded) |
| tr() key literals without a ru text | 1 | 0 |
| ru texts with Latin words | 44 | 0 outside the allowlist (each with its reason) |

## Tests and breaks
- `python Wp_claude/tests/run_all.py` (run in this session, on the final code): **suites 190, passed 190, failed 0**.
  New suites: tests/storage/test_i18n_p60.py (22 cases), tests/ui/test_p60.py (3 cases).
- Retargeted old tests (texts or names changed, the checks kept): test_i18n (fallback cases use temporary keys; a
  Russian refusal case), test_shell (Класс доспеха; the identity shows «Образец: воин»), test_p58 (ББА +0),
  test_catalogs w-list (the 3 items sorted after the tower buffs by their Russian names). TRANSLATION_TODO.md and
  REVIEW_PACK/RULES_PACK.md regenerated (the doll slot table has the owner words). The UI gap number is allowlisted
  in constants.json as a UI number (not a rule).
- `python Wp_claude/tests/break_check.py` mode: affected entries only (package 60 changes no mechanics): breaks/pkg60.py
  (10 entries: shown id / list / text_for / slot prefix, glossary key, slot key, name_en, id from name_en, imported id
  from name_en, button row wrap) + 99 old entries on the changed files: **entries 109, caught 109, missed 0**.
  No entry for fit_columns (it changes no width today, see P6).

## The term switches (P1, 94 key texts)
| key | before -> after |
|---|---|
| `form.field.hit_die` | Кость хитов -> Кубик хитов (КХП) |
| `catalog.field.hit_die` | Кость хитов -> Кубик хитов (КХП) |
| `hint.ac_block` | Сетка КБ показывает защиту со всех сторон; сторона щита отмечена. -> Сетка КД показывает защиту со всех сторон; сторона щита отмечена. |
| `levelup.roll` | Бросок кости хитов -> Бросок кубика хитов |
| `number.cmb` | БМН -> ББМ |
| `number.cmd` | ЗМН -> БЗМ |
| `number.hp_max` | Макс. HP -> Макс. ХП |
| `number.ref` | Реакция -> Рефлекс |
| `number.temp_hp` | Временные HP -> Временные ХП |
| `panel.ac_block` | Класс брони -> Класс доспеха |
| `panel.ac_block.desc` | КБ по зонам 3x3 вокруг персонажа -> КД по зонам 3x3 вокруг персонажа |
| `panel.parameters.desc` | Атаки, инициатива, БМ, ЗБМ, нагрузка, спасброски -> Атаки, инициатива, ББМ, БЗМ, нагрузка, спасброски |
| `param.cmb` | БМ -> ББМ |
| `param.cmd` | ЗМ -> БЗМ |
| `param.ref` | Реакция -> Рефлекс |
| `resource.hp` | HP -> ХП |
| `resource.temp_hp` | Temp HP -> Временные ХП |
| `resources.edit_temp` | Временные HP -> Временные ХП |
| `slot.armor` | Броня / Одежда -> Броня |
| `slot.gloves` | Перчатки -> Руки (перчатки) |
| `slot.companion` | Спутник -> Боевой спутник |
| `source.hit_dice` | кости хитов с Тел -> кубики хитов с Вын |
| `source.hp_bonus` | бонус HP -> бонус ХП |
| `source.pain_hp` | боль от HP ниже 0 -> боль от ХП ниже 0 |
| `sources.external` | плюс {n} временных HP от статусов (см. блок статусов) -> плюс {n} временных ХП от статусов (см. блок статусов) |
| `ui.temp_hp` | Temp HP -> Временные ХП |
| `warning.hp_controls_hidden` | Все элементы HP скрыты -> Все элементы ХП скрыты |
| `rules.mechanics.wear_hp` | Конец миссии: ПЗ предмета - -> Конец миссии: прочность предмета − |
| `rules.mechanics.wear_hp.desc` | Ранниаг: каждый предмет на персонаже теряет столько ПЗ (не ниже 0) -> Ранниаг: каждый предмет на персонаже теряет столько прочности (не ниже 0) |
| `combat.mission_hint` | Износ снаряжения: всё, что на персонаже, теряет 1 ПЗ, заряды -1 -> Износ снаряжения: всё, что на персонаже, теряет 1 прочности, заряды −1 |
| `catalog.field.hp_max` | ПЗ максимум -> Макс. ХП |
| `catalog.field.cmd` | CMD -> БЗМ |
| `catalog.field.cmb` | CMB -> ББМ |
| `hp_rolls.hint` | Бросок кости хитов (d{die}) каждого уровня. Хиты 1-го уровня вводятся, пока персонаж 1-го уровня; позже броски меняются только в режиме редактора. -> Бросок кубика хитов (d{die}) каждого уровня. Хиты 1-го уровня вводятся, пока персонаж 1-го уровня; позже броски меняются только в режиме редактора. |
| `reason.hit_die_hp_must` | Бросок кости хитов должен быть от 1 до {values[0]} -> Бросок кубика хитов должен быть от 1 до {values[0]} |
| `form.field.ref` | Реакция (база класса) -> Рефлекс (база класса) |
| `catalog.field.ref` | Реакция (база класса) -> Рефлекс (база класса) |
| `tabs_page.inventory.to_bag` | В сумку -> В вещмешок |
| `tabs_page.base.take` | Забрать в сумку -> Забрать в вещмешок |
| `gear.place.bag` | Сумка -> Вещмешок |
| `class_tab.n.ref` | Реакция (база) -> Рефлекс (база) |
| `pressure.tip.rolls` | Броски: навыки, спасброски, атаки, маневры, КМБ, урон, инициатива; не к КД, не к кубу крита и кубу удачи -> Броски: навыки, спасброски, атаки, маневры, ББМ, урон, инициатива; не к КД, не к кубу крита и кубу удачи |
| `gear.quick.place_hint` | Сумка — несёте с собой; Разгрузка — расходники, вместимость по умолчанию 10 л (сверх — предупреждение); База — не несёте, веса нет -> Вещмешок — несёте с собой; Разгрузка — расходники, вместимость по умолчанию 10 L (сверх — предупреждение); База — не несёте, веса нет |
| `attack.maneuver_weapon` | {name}: {hit}, урон {dmg}, КМБ {cmb} -> {name}: {hit}, урон {dmg}, ББМ {cmb} |
| `attack.maneuver_tip` | Числа маневра с каждым подходящим оружием (попадание, урон, КМБ); бросает игрок. -> Числа маневра с каждым подходящим оружием (попадание, урон, ББМ); бросает игрок. |
| `sources.ac_cell` | КБ: {cell} -> КД: {cell} |
| `sources.place.bag` | сумка -> вещмешок |
| `sources.place.dropped` | сумка сброшена, не считается -> вещмешок сброшен, не считается |
| `tip.rule.hp_max` | Сумма костей хитов (каждая + Тел, не меньше 1) + раса + бонусы; не меньше 1 -> Сумма кубиков хитов (каждый + Вын, не меньше 1) + раса + бонусы; не меньше 1 |
| `tip.rule.pain` | Сумма записей боли + боль от HP ниже 0; −1 ко всем броскам за единицу -> Сумма записей боли + боль от ХП ниже 0; −1 ко всем броскам за единицу |
| `tip.rule.temp_hp` | Отдельный пул поверх HP; урон сначала снимает его -> Отдельный пул поверх ХП; урон сначала снимает его |
| `tip.rule.fast_healing` | HP за каждую фазу нулевой инициативы -> ХП за каждую фазу нулевой инициативы |
| `tip.rule.regeneration` | HP за каждую фазу нулевой инициативы -> ХП за каждую фазу нулевой инициативы |
| `defense_row.state.dying` | При смерти (HP ниже 0) -> При смерти (ХП ниже 0) |
| `defense_row.state.resting` | Без сознания (HP ниже 0) -> Без сознания (ХП ниже 0) |
| `defense_row.tip_state.dying` | Действует при HP ниже 0: −2 HP за тик; 2-е и 3-е действие стоят боли -> Действует при ХП ниже 0: −2 ХП за тик; 2-е и 3-е действие стоят боли |
| `defense_row.tip_state.resting` | Отдыхает при HP ниже 0: не действует, −1 HP за тик; d100 от 90 стабилизирует -> Отдыхает при ХП ниже 0: не действует, −1 ХП за тик; d100 от 90 стабилизирует |
| `defense_row.tip_state.stabilized` | Стабилизирован и без сознания: HP не теряет -> Стабилизирован и без сознания: ХП не теряет |
| `source.pain_hp_cost` | цена HP сверх баланса -> цена ХП сверх баланса |
| `status.rage` | None -> Ярость |
| `status.ki_aura` | None -> Аура ки |
| `status.cursed_darkness` | None -> Проклятая тьма |
| `mode.classic` | Classic -> Классик |
| `mode.lite` | Lite -> Лайт |
| `catalog_module.classic` | Classic -> Классик |
| `catalog_module.godbound` | Godbound -> Годбаунд |
| `catalog_module.psionics` | Psionics (SRD 3.5, OGL) -> Псионика (SRD 3.5, OGL) |
| `rules_dialog.col.id` | Id -> Идентификатор |
| `tabs_page.col.id` | Id -> Идентификатор |
| `rules_dialog.search` | Поиск по названию или id -> Поиск по названию или идентификатору |
| `form.field.ilvl` | Уровень предмета -> Уровень предмета (илвл) |
| `catalog.field.ilvl` | Уровень предмета -> Уровень предмета (илвл) |
| `layer.dodge` | Лов и уклонение -> Лвк и уклонение |
| `source.bab` | БМА -> ББА |
| `source.stat_con` | Тел -> Вын |
| `source.stat_dex` | Лов -> Лвк |
| `class_tab.n.bab` | БМА -> ББА |
| `attack.line.bab` | БМА -> ББА |
| `tip.rule.attack_melee` | БМА + Сил (или выбранная характеристика) + боль + мораль + бонусы -> ББА + Сил (или выбранная характеристика) + боль + мораль + бонусы |
| `tip.rule.attack_ranged` | БМА + Лов (или выбранная характеристика) + боль + мораль + бонусы -> ББА + Лвк (или выбранная характеристика) + боль + мораль + бонусы |
| `tip.rule.initiative` | Лов + бонусы инициативы + боль + мораль (в бою) -> Лвк + бонусы инициативы + боль + мораль (в бою) |
| `tip.rule.cmb` | БМА + Сил (с «Фехтованием» лучшая из Сил / Лов) + размер + бонусы + боль + мораль -> ББА + Сил (с «Фехтованием» лучшая из Сил / Лвк) + размер + бонусы + боль + мораль |
| `tip.rule.cmd` | 10 + БМА + Сил + Лов + размер + бонусы; без боли и морали -> 10 + ББА + Сил + Лвк + размер + бонусы; без боли и морали |
| `tip.rule.fort` | База класса + Тел + бонусы спасбросков + боль + мораль -> База класса + Вын + бонусы спасбросков + боль + мораль |
| `tip.rule.ref` | База класса + Лов + бонусы спасбросков + боль + мораль -> База класса + Лвк + бонусы спасбросков + боль + мораль |
| `rules.attention.ov_min.desc` | 1 внимание даёт max(это, мод. Тел) ОВ -> 1 внимание даёт max(это, мод. Вын) ОВ |
| `catalog.field.ability_id` | Способность (id) -> Способность (идентификатор) |
| `reason.id_needed` | Узлу оружия нужен id (оружие.название) -> Узлу оружия нужен идентификатор (оружие.название) |
| `rules.spells.areas.desc` | Id областей частей урона заклинаний (пакет 25 F) -> Идентификаторы областей частей урона заклинаний (пакет 25 F) |
| `rules.class.bab_factor.desc` | ДОПУЩЕНИЕ (как в PF, Q167): ББА = уровень × множитель, вниз -> ДОПУЩЕНИЕ (как в Pathfinder, Q167): ББА = уровень × множитель, вниз |
| `rules.class.save_good_base.desc` | ДОПУЩЕНИЕ (ROADMAP): хороший спасбросок = база + уровень / делитель, вниз -> ДОПУЩЕНИЕ (план): хороший спасбросок = база + уровень / делитель, вниз |
| `rules.class.save_good_divisor.desc` | ДОПУЩЕНИЕ (ROADMAP): делитель хорошего спасброска -> ДОПУЩЕНИЕ (план): делитель хорошего спасброска |
| `rules.class.save_poor_divisor.desc` | ДОПУЩЕНИЕ (ROADMAP): плохой спасбросок = уровень / делитель, вниз -> ДОПУЩЕНИЕ (план): плохой спасбросок = уровень / делитель, вниз |
| `rules.actions.cost_presets.desc` | Цены действий (combat.md Actions): заготовки для cost_actions -> Цены действий (combat.md, «Действия»): заготовки для cost_actions |

## The renamed shipped entries (P4, English kept in name_en)
| id | English (name_en) -> Russian |
|---|---|
| `moss_garment` | Moss garment -> Моховое одеяние |
| `leather_armor` | Leather armor -> Кожаный доспех |
| `savanna_studded_leather` | Savanna studded leather -> Клёпаная кожа саванны |
| `sail_cloak` | Sail cloak -> Парусный плащ |
| `ethereal_vest` | Ethereal vest -> Эфирный жилет |
| `griffin_scale` | Griffin scale -> Грифонья чешуя |
| `cobweb_chainmail` | Cobweb chainmail -> Паутинная кольчуга |
| `lamellar_armor` | Lamellar armor -> Ламеллярный доспех |
| `padded_reinforced_clothing` | Padded/reinforced clothing -> Стёганая / усиленная одежда |
| `leather` | Leather -> Кожаная броня |
| `studded_leather` | Studded leather -> Клёпаная кожа |
| `chain_shirt` | Chain shirt -> Кольчужная рубаха |
| `hide` | Hide -> Шкурный доспех |
| `lamellar_scale` | Lamellar (scale) -> Ламеллярный (чешуйчатый) доспех |
| `breastplate` | Breastplate -> Кираса |
| `chainmail` | Chainmail -> Кольчуга |
| `half_plate` | Half-plate -> Полулаты |
| `full_plate` | Full plate -> Полные латы |
| `light_wooden_shield` | Light wooden shield -> Лёгкий деревянный щит |
| `buckler` | Buckler -> Баклер |
| `heavy_wooden_shield` | Heavy wooden shield -> Тяжёлый деревянный щит |
| `heavy_steel_shield` | Heavy steel shield -> Тяжёлый стальной щит |
| `tower_shield` | Tower shield -> Ростовой щит |
| set_title Country 1 -> Страна 1 (8) | |
| set_title Country 2 -> Страна 2 (15) | |
| `rope` | Rope -> Верёвка |
| `healing_potion` | Healing potion -> Зелье лечения |
| `ring_of_guard` | Ring of guard -> Кольцо защиты |
| `hands` | Hands -> Две руки |
| `armor` | Armor / clothes -> Броня |
| `belt` | Belt -> Пояс |
| `body` | Body -> Тело |
| `chest` | Chest -> Грудь |
| `eyes` | Eyes -> Глаза |
| `gloves` | Hands (gloves) -> Руки (перчатки) |
| `head` | Head -> Голова |
| `neck` | Neck -> Шея |
| `fingers` | Fingers -> Пальцы |
| `back` | Back -> Спина |
| `shoulders` | Shoulders -> Плечи |
| `legs` | Legs -> Ноги |
| `feet` | Feet -> Ступни |
| `belt_pouch` | Belt pouch (unload) -> Разгрузка |
| `companion` | Combat companion / squire -> Боевой спутник |
| `pet` | Pet / familiar -> Питомец |
| `modifier` | Modifier -> Модификатор |
| `craft_tools` | Craft tools -> Инструменты ремесленные |
| `camp_tools` | Camp tools -> Инструменты походные |
| `magic_components` | Magic components -> Магические компоненты |
| `worship_item` | Worship item -> Предмет поклонения |
| `piercing` | piercing -> колющий |
| `slashing` | slashing -> рубящий |
| `bludgeoning` | bludgeoning -> дробящий |
| `fire` | fire -> огонь |
| `cold` | cold -> холод |
| `lightning` | lightning -> электричество |
| `acid` | acid -> кислота |
| `sound` | sound -> звук |
| `force` | force -> силовой |
| `positive` | positive -> позитивная энергия |
| `negative` | negative -> негативная энергия |
| `pure` | pure -> чистый |
| `sample_fighter` | Sample fighter -> Образец: воин |
| `sample_mage` | Sample mage -> Образец: маг |
| `sample_cleric` | Sample cleric -> Образец: жрец |
| `rage` | Rage -> Ярость |
| `ki_aura` | Ki aura -> Аура ки |
| `cursed_darkness` | Cursed darkness -> Проклятая тьма |


## Changes to old rules
- None. No RULES file and no constant changed; no calculation changed. Only texts, names (the English kept) and the
  layout of button rows.
- Owner docs vs RULES (RULES kept, Q439): comfort max «равно 10» in the old doc vs RULES 5 + 5 × level; parry «2 при
  владении доспехом» vs RULES light 2 / medium 4 / heavy 6; ББМ = ББА + Сил and БЗМ = 10 + ББА + Сил + Лвк in the
  doc vs RULES with size (and Finesse). Matching: БП = 25 % of ХП rounded up (bp.cap_divisor 4); the eastern magic
  mana table and overload.

## Assumptions
- Terms the glossary does not name were chosen by me and asked: Q430-Q435, Q437, Q438 (the table of Open questions).
- The skill «Знание (IT)» was switched to «Знание (ИТ)» and switched back: skills are found by their name in a save
  (no migrations).
- Rule constant and settings texts written from the code meaning (Q435).

## Open questions (ids)
- Q430 Me Liquescit; Q431 Знание (IT); Q432 Вын / Лвк; Q433 ОВ (очки внимания); Q434 my armor / item / damage /
  sample class names; Q435 constant and settings texts; Q436 the English race / feat / class note texts; Q437 СУ /
  СЗ; Q438 rule_refused without detail; Q439 owner docs numbers vs RULES.

## Still open / not done
- Still English on screen (besides the spells and psionic powers, owner decision): 84 race ability texts (about
  10.6k characters), 5 feat descriptions (finesse_training, two_weapon_fighting, me_liquescit, endurance, toughness),
  the class notes / tables notes, the bleeding status description: catalog content without owner Russian words (Q436).
- The main window is wider than 1280 px for Klementin in both languages (the identity and resources columns:
  342 / 260 and 404 / 260 px); Russian adds nothing more after the wrap fix (ru 124 px over vs EN 150 before).
- The regenerated light / grey-blue screenshots of older tests are not committed (owner package 39: dark only).

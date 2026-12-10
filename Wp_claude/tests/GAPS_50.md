# Package 50: what the player cannot reach (GAPS_50)

## Коротко (по-русски)

1. Играть Клементин от начала до конца через окно пока нельзя: нет кнопки «Сотворить» (заклинания, заговоры,
   мана, перегрузка — G4), вкладка «Класс» — заглушка (способности класса, профессионализм, строка башни — G5).
2. Создать персонажа как в сценарии нельзя: в меню нет «Новый персонаж» (только демо); в форме листа нет БАБ,
   спасбросков, кастера и маны класса (G1); нет броска хитов 1-го уровня (G2); нет выбора характеристики (G3).
3. В каталоге тренировок только «Тренировка маны» (G6); текста «Грамотности» нет (Q356) — не добавлена.
4. Сломано: щелчок по числу «Комфорт» роняет окно (исключение); «Добавить драйв» серая, пока драйвов нет;
   список тренировок на вкладке «Тренировки» не обновляется после покупки; заклинание профессионализма стоит 13
   (в окне нет «бесплатно от профессионализма»), из-за этого к концу 1.11 остаётся 2 тренировки, а не 0.
5. Нет кнопок в окне: давление (шкала морали) — только ручной строкой источников; лечение травмы; добавить
   предмет в инвентарь; база (положить предмет на базу, «занято X из Y»); убрать навык; убрать класс.
6. Источники не по дизайну: мана Клементин +2 записана числом в листе без записи-источника; нагрузка, КМБ,
   числа от расовых способностей и классов в «Источниках» не называют запись; в таблице видно «source.…».
7. Тексты: навыки из каталога показаны по-английски («acrobatics», «normal»), размер small / medium / large,
   «unarmed +0», отказ «rule_refused» без русского текста, «invalid value» вместо «не хватает ОТ».
8. Подсказки при наведении: у 9 чисел параметров и 8 строк ресурсов нет подсказок; у заклинаний нет чисел.
9. Мелкие S-строки без решения владельца исправлены в Части 5 (см. PACKAGE50_REPORT.md, раздел «Fixed»).
10. Вопросы владельцу: Q376-Q381 (OPEN_QUESTIONS.md).

Sources of the proof: WT = Wp_claude/tests/WALKTHROUGH_50.md (step id), CS = CATALOG_SWEEP_50.md, SRC =
SOURCES_50.md, VC = the view check below (view_contract.md against wp/ui). Size: S = a small fix of one place,
M = a package part, L = a package. "P50 fixed" = fixed in Part 5 of this package.

## Blockers (playing the scenario stops)

| id | what | where | proof | size | proposed package |
|---|---|---|---|---|---|
| GP01 | No cast: no "Cast" button anywhere (spells, cantrips, mana, overload, balance, OT, concentration DC); the views `spells` (failure, mana penalty) and the cast numbers are not used by the window (G4 CONFIRMED) | Spells tab, combat tab | WT 4.4, 4.5; VC spells | L | P51 fixed (Spells tab Cast / Cantrip, WALKTHROUGH_51 4.4, 4.5) |
| GP02 | The Class tab is a placeholder: class abilities only as Feats rows; professionalism number and "Башня: занято X из Y" shown nowhere (G5 CONFIRMED) | Class tab | WT 3.1-class, 5.1, 7.3; SRC tower line, professionalism | L | P52 fixed (Class tab: the class record with sources, professionalism, tower "занято X из Y", own abilities) |
| GP03 | The sheet form has no BAB, saves, caster, class mana (G1 CONFIRMED) | Character > Sheet editor | WT 1.9 | M | P51 fixed (the class card: BAB, saves, caster, class mana; Q380) |
| GP04 | No HP roll of level 1 (G2 CONFIRMED) | experience strip / resources | WT 1.10 | M | P51 fixed (experience strip "Level HP" button, WALKTHROUGH_51 1.10) |
| GP05 | No choice of the ability for a choice-ability (race +2 to one stat) (G3 CONFIRMED) | Feats / Race tab | WT 1.8 | M | P51 fixed (the choice window; the race "+2 to a stat" entries: Q382) |
| GP06 | No "New character" in the Character menu (only "New demo character") | Character menu | WT 1.1 | S | P51 fixed (Character > New character, Q376) |
| GP07 | The training catalog has only "Тренировка маны"; "Грамотность" has no owner text (G6 CONFIRMED, Q356) | Training tab | WT 1.11a | M | owner data, then a data package |

## Broken (works wrong)

| id | what | where | proof | size | proposed package |
|---|---|---|---|---|---|
| GP10 | A click on the "Комфорт" number raises an exception (no Sources number "comfort") | resources block | SRC resources comfort | S | P50 fixed |
| GP11 | "Добавить драйв" (editor mode) is grey while there are no drives (Page.NEEDS_ROW greys every button of an empty table) | Drives tab | WT 10.1 | S | P50 fixed |
| GP12 | The Training tab hid a taken training that is locked (Add of Тренировка маны without Магическое тело: shown nowhere, no Remove), and its Remove was grey while the qualification table was empty | Training tab | CS trainings | S | P50 fixed |
| GP12b | The Training tab list does not refresh after a catalog FILE change (an own training entry appears only after 'show locked' off / on) | Training tab | WT 1.11b | S | P53; DONE package 58 |
| GP13 | The professionalism spell costs 13 in the window: the learn-spell dialog has no "free from professionalism"; the scenario ends 1.11 with 2 training (owner: 0) and the 3rd rank is refused | Training tab > Learn a spell | WT 1.11f, 1.11h, 2.4 | M | P51 fixed (learn-spell source professionalism = free, Q377; 1.11 ends 0) |
| GP14 | The learn-spell offer ignores the bond book discount (the same 13 for every choice) | Training tab > Learn a spell | WT 4.1 | M | open: Q377 (the book discount not answered, the price kept) |
| GP15 | "Bleeding 1d4": the catalog status has HP per tick 0 and no dice field; Zero initiative changes nothing | Catalog > Statuses | WT 6.2 | M | P51 fixed (the status form dice field, Q378; WALKTHROUGH_51 6.2) |
| GP16 | Mechanics: changing a chosen rule set needs the editor mode, but Add is enabled without a hover and only the click says so | Catalog > Mechanics | CS mechanics (by hand) | S | P50 fixed |
| GP17 | Closing the window saves silently and asks nothing (owner: "программа спрашивает") | window close | WT 2.2 | S | P51 fixed (autosave setting; off: Save / Do not save / Cancel, Q379) |

## Missing UI (the core has it, the window does not)

| id | what | where | proof | size | proposed package |
|---|---|---|---|---|---|
| GP20 | Pressure (= the morale scale, RULES/races.md "Combat pressure"): no control; only a manual Sources row in the editor mode | combat tab / bottom strip | WT 6.1 | S | P53; DONE package 58 |
| GP21 | No heal / remove of an injury (remove_injury exists) | Injuries tab | WT 10.3 | S | P53; DONE package 58 |
| GP22 | No "add an item" in the Inventory: an own item needs the catalog editor | Inventory tab | WT 1.12 | M | P53; DONE package 58 |
| GP23 | The base: no control to put an item at the base or take it (Item.carried), "used X of Y" not shown | Inventory / Class tab | WT 7.4 | M | P52 fixed (move_item, the База tab, "занято X из Y") |
| GP24 | Skills tab: no Remove (SkillsPage is not removable) and no Sources of a skill bonus | Skills tab | CS skills (45); SRC skills | M | P53; DONE package 58 |
| GP25 | A class, a race pack (race name, speed), a professionalism pack cannot be undone in the window | Catalog / Race / Class | CS classes, packs | M | P52 (with the class tab) |
| GP26 | Trigger notes brought by packs are shown nowhere and have no Remove | reminders / Feats | CS packs (12) | M | P53; DONE package 58 |
| GP27 | The views `attacks` (attack list with to-hit / damage lines, crit) and `maneuvers` are not used by the window; the combat tab has one weapon button | combat tab | VC attacks, maneuvers; WT 6.3 | L | P53; DONE package 58 |
| GP28 | Hover hints: parameters 0 of 9 numbers, resources 0 of 8 rows (UI_WISHES 11: "reference numbers by click / hover with the source breakdown") | parameters, resources | WT 3.2, 3.3 | M | P54; DONE package 59 |
| GP29 | Spells on hover show only the stored text, no circle / mana / DC numbers | Spells tab | WT 4.2 | M | P51 fixed (the spell hover: circle, DC, mana, balance, overload, failure) |
| GP30 | Choice warnings after a pack Add are not shown in the window | Catalog > Packs | WT 1.7 | S | P51 partly: the choice window opens after an Add / pack Add of a choice ability; the class view warnings list stays for P52; DONE package 58 |
| GP31 | Base slots have no Sources; the professionalism number is shown nowhere | Training / Class tab | SRC base slots, professionalism | S | P52 partly; DONE package 59 (the base slots Sources) |

## Sources not by design (D-SRC / D-SRC2)

| id | what | where | proof | size | proposed package |
|---|---|---|---|---|---|
| GP40 | Klementin's mana +2 is a number stored in the sheet ("mana_base") with no source record (the class mana belongs to the class: G1) | resources mana | SRC resources mana | M | P51 fixed (class numbers in the class record, Sources = the class; Klementin migrated) |
| GP41 | Load: Sources name only the formula row (gear.md), not the items that weigh | parameters / bottom strip load | CS weapons, armor, items | M | P54; DONE package 59 |
| GP42 | CMB after Finesse: Sources name only formula rows, not the feat | parameters cmb | CS feats | S | P54; DONE package 59 |
| GP43 | Numbers changed by race abilities (21 presses) and classes (3) do not name the record in Sources | Sources dialog | CS race_abilities, classes | M | P54; DONE package 59 |
| GP44 | Class data: "Магия в доспехах" (volsh_bond_armor_2) removes the balance penalty by text, nothing counts it; "Отбросить материалы" (koldun_discard_materials) grants a bonus trait by text, nothing is granted | class abilities data | SRC class data | S | P51: Magiya v dospekhah = effect spell_balance_free (reading Q383); Otbrosit' materialy stays text |

## Missing feature (not built)

| id | what | where | proof | size | proposed package |
|---|---|---|---|---|---|
| GP50 | Summons windows (creature cards) | - | WT 10.5; CS summon_templates | L | ROADMAP Next (out of scope here) |
| GP51 | A dice tick of a status (1d4 per tick) | statuses | WT 6.2 | M | P51 fixed (with GP15) |
| GP52 | Quirks in the catalog (the narrative tab adds them by hand) | Catalog | WT 10.2 | M | later |

## Texts and hints

| id | what | where | proof | size | proposed package |
|---|---|---|---|---|---|
| GP60 | "reason.rule_refused" has no Russian text (English fallback) and hides the cause ("not enough training") | any refusal | WT 1.11h | S | P50 fixed: the Russian text; the cause (own reason codes for "not enough training") stays for P53 (5 tests name rule_refused); DONE package 58 |
| GP61 | The sheet form shows the size choices in English (small / medium / large) | Sheet editor | WT 1.4 | S | P50 fixed |
| GP62 | The unarmed weapon shows as "unarmed +0 (0)" on the combat tab | combat tab | WT 6.3 | S | P53; DONE package 58 |
| GP63 | Catalog skills show the id and tier in English ("acrobatics", "normal"; Klementin: "magic_art", "craft_3:кулинария") | Skills tab | CS skills; SRC skills | S | P50 fixed |
| GP64 | The Sources dialog shows the raw prefix "source." before effect labels and the raw key "source.training:ragmal_mana" | Sources dialog | SRC load / fort / balance / mana; CS trainings | S | P50 fixed |
| GP65 | [DONE package 60] Shipped sample entries have English names only (armor and shields 23, items 3, spells 2, feats 1): Russian names, English in name_en; spells stay English (owner 2026-12-10); feat Me Liquescit kept (Q430) | catalog | CS (latin text) | S | TRANSLATION_TODO |
| GP66 | The first-run hint is out of date ("Остальные блоки — позже") | first run | WT 0.5 | S | P50 fixed |
| GP67 | The grey Buy hover names the id, not the name ("у adaptation нет цены ...") | Catalog | CS refusals | S | P50 fixed |
| GP68 | "Take an injury" at OT 0 says "invalid value", not "not enough OT" | Injuries tab | WT 10.3 | S | P50 fixed |
| GP69 | The Training tab shows the module id ("ranniag") and the locked hover names ids ("тренировка ragmal_mana закрыта (нужно magic_body)") | Training tab, Catalog | CS trainings | S | P53; DONE package 58 |
| GP69b | "reason.invalid_value" had no Russian text | any refusal | WT 10.1 (before the fix) | S | P50 fixed |

## Docs out of date

| id | what | where | proof | size | proposed package |
|---|---|---|---|---|---|
| GP70 | STATUS "Known gaps" lists only weapon picks / multiclass / PDF; the gaps above are missing | STATUS.md | this file | S | P50 fixed (STATUS updated) |
| GP71 | ROADMAP "Next" has no cast UI, character creation, combat details, hovers | ROADMAP.md | this file | S | P50 fixed (ROADMAP updated) |
| GP72 | view_contract.md does not say which views have no window yet (attacks, maneuvers, spells, editor, settings, log) | ARCH/view_contract.md (generated) | VC | S | P54; DONE package 59 |

## The view check (VC)

Each view of ARCH/view_contract.md against wp/ui (a `view("name")` call, then every top-level field name as a
string or attribute): views not read by the window: attacks, maneuvers, spells, catalogs, editor, log, settings
(catalogs / editor / log / settings are read through other Session calls). Fields of used views never referenced
in wp/ui: combat 20 (dr, resist, spell_resistance, stances, next_iterative ...), defense 17 (dr, resist, flank ...),
items 28 (the doll slots, bag, base), sheet 21 (bab, balance_energy, heal_percent, pain_reduction ...), resources 7,
statuses 3, training 3, notebook 2. Rough (a name may be read through a helper), so only the unused VIEWS are
counted as gaps (GP01, GP27); the fields are a list for the next UI packages.

## Docs compared

ARCH/history.md and decision_log.md (packages 34-49: Sources everywhere, actives with hover, tower as base buff
items, professionalism by number), decisions.md (D5, D25, D40 editor mode), mechanisms.md (Actives, Base, Sources),
surfaces.md and UI_WISHES.md (Classic v2: attack list, hovers 11, class tab 9), view_contract.md (VC above),
RULES [OWNER] lines of the scenario domains (races.md "Combat pressure", resources.md comfort, classes_magic.md
professionalism, buffs.md ticks; 348 [OWNER] lines in RULES, the ones of other domains are not checked one by one),
START.md (owner guide), ROADMAP.md, STATUS.md "Known gaps".

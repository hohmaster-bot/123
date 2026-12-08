# Package 55 report: qualification, training catalog, Грамотность, class mana, metamagic, Дождь магии, heals

Branch `Rework`. Owner text: "PACKAGE 55" (parts 0-8). This package changes mechanics (the zero-initiative tick, the
class mana, the catalog purchase path), so the FULL break_check was run once at the end.

## Part 0: look (before the package)
1. Training purchases: every purchase was a command (`buy_ability`, `buy_reaction`, `buy_hp`, `learn_spell` ...)
   opened from the purchase windows (`wp/app/data/purchases.json`, the form engine `purchase_forms`); the training
   CATALOG (kind trainings) held only two entries: Тренировка маны (`ragmal_mana`, Ragmal, 200 per unit) and the
   package 52 sample "Квалификация (образец)" (`trainings/qualifications.json`, empty price). The GP07 / Q356 gap: the
   Training tab search did not find the purchases of RULES/training.md.
2. Klementin's literacy: a catalog training entry "Грамотность" taken by make_clementine.py (training 100).
3. Qualification: the item field `needs_qualification` named a qualification, owned when the character had the catalog
   training of that name (package 52); separately the per-item qualification LEVELS (`buy_item_qualification`, 50 per
   level, gear.md, package 43) - two meanings of one word.
4. A class without a mana table: package 54 `set_class_magic(progression=...)` copied the mana table of the chosen
   circle progression class into `progression_mana`, and "по таблице класса" read it (Q393).
5. Fast healing / regeneration: no sheet number; Неостановимое чудовище "быстрое лечение, равное удвоенному кругу"
   was a hover number only (Q396). Heals per tick existed only as statuses with `per_tick_hp > 0`, applied AFTER the
   damage of the tick.
6. Zero initiative (`wp/core/tick.py zero_initiative`): durations, then the balance regen (overload 0) and the DoT /
   dying / resting loss in the order with the lowest overflow (ОТ, then pain, then the highest balance; up to 6 items
   tried, greedy above), then the per-tick heals. The overflow of a hit past HP and balance gives ОТ and +1 pain.
7. Metamagic (package 54): +2 mana per raised circle, the cantrip included; the DC from the spell's own circle; a
   slot caster spends a slot of the raised circle - already as the owner states; only tests were missing.
8. Дождь магии (volsh_school_evocation_2, "drop_mark"): the hover number `rain_missiles = max_circle` read 0 (the
   active hover used the short formula context without max_circle: a package 54 bug); the vulnerabilities were text.

## Done
- **Part 1, qualification (Q385 closed)** (commit "Package 55 P1/P2"): the sample entry "Квалификация (образец)" and
  its file are removed; the item field is now `qualification_n` = the qualification LEVEL that THIS item needs (form
  "Квалификация (нужный уровень)"); fewer levels bought = the yellow mark and the warning (never a block). The
  Inventory row button **"Квалификация +1"** buys the next level (`buy_item_qualification`, 50); the item hover says
  "Квалификация этого предмета: куплено X из N" and "Следующий уровень (X+1): 50 очков тренировки".
- **Part 2, training catalog (GP07, Q356)** (same commit): `wp/catalog/data/trainings/core.json`, 23 catalog trainings
  of module core, one per purchase of RULES/training.md (ability, skill rank / advanced / specialized, +1 max HP, base
  point, reaction, attention course, weapon / shield / armor grade, combat basics, language / native / make native,
  seed, sprout, maneuver, spell, spell upgrade, professionalism, comfort exchange, item qualification). Each entry
  names its command (`purchase`), fixed parameters, the inputs of its window and the rule text (`price_text`). Buy
  (Training tab or Catalog) runs THE SAME command (DESIGN.md 7); an entry with inputs opens the purchase window of that
  command; the price column shows the dry-run price or the rule text; prices unchanged. Add of a purchase entry is
  refused ("это покупка"). Not built as a catalog training: "Новая черта ... 200+ по договоренности с ДМом" (Q399).
- **Part 3, Грамотность** (commit "Package 55 P3"): the catalog feat `gramotnost` ("Грамотность", 100). Klementin's
  file rebuilt by make_clementine.py: the feat (cost 100), no training entry; paid once (training left 0, as before).
- **Part 4, class mana (Q393 changed, closed)** (commit "Package 55 P4"): the package 54 fallback is removed; a class
  without its own mana table has NO class mana by default ("нет маны класса"); the player chooses "вручную" or
  "прогрессия" (a separate combo "Таблица маны класса": Волшебник / Колдун / Отступник); the circle progression gives
  no mana; an own class offers only "вручную" / "нет" (a table / progression refused "own_class_mana").
- **Part 5, metamagic cost (Q395 closed)** (commit "Package 55 P5/P6"): no code change needed; tests: cantrip +1 =
  circle 1, 2 mana; +3 = circle 3, 6 mana; Sleep Empower (+2) = circle 3, 5 mana; the DC stays the original circle;
  the hover shows 6; a slot caster spends a slot of circle 3.
- **Part 6, Дождь магии** (same commit): the hover "Выпускает на каждую враждебную цель: круг N + уязвимости цели
  (спросит при нажатии)" (N filled automatically); the button asks "Сколько уязвимостей у этой цели?" (a number
  prompt, default 0) and reports "Стрел на эту цель: круг N +
  уязвимости M = X"; a negative number refused. Data: `ClassActive.ask` / `ask_adds`. The active hover numbers now read
  the full sheet (max_circle: the package 54 bug fixed). Other class abilities that depend on an enemy-side number
  (listed, unchanged): Облако цераномансии (Колдун, the target's vulnerability bonuses to damage), Хаос битвы
  (Волшебник evocation 1, the vulnerabilities per 5 of the failure margin) - Q400.
- **Part 7, heals at zero initiative** (commit "Package 55 P7"): fast healing and regeneration are sheet numbers
  (effect targets `fast_healing`, `regeneration`; second strip, Sources, manual source rows); Неостановимое чудовище
  gives fast healing 2 x max circle. The tick computes both orders - (A) heals after the balance regen / DoT / dying
  loss, (B) heals first (the dying / resting loss only if HP is still below 0) - and keeps the lower ОТ, then pain,
  then the higher balance, then HP; a tie keeps (A). RULES/resources.md, assumption Q398.
- Commits: "Package 55 P1/P2 ...", "Package 55 P3 ...", "Package 55 P4 ...", "Package 55 P5/P6 ...", "Package 55
  P7 ...", "Package 55 tests ...", "Package 55 docs ..." (a file shared by several parts, e.g. the i18n files and
  gear_data.py, went into the first commit that needed it).
- **Part 8, closures** (commit "Package 55 docs"): Q384 (owner text in gear.md "Belt (unload)": the Разгрузка is part
  of the inventory, 10 L is a weight), Q385, Q386-Q388, Q393, Q395 closed and moved word for word to
  ARCH/questions_archive.md "Closed in package 55"; Q377 was already closed in package 53 (confirmed); Q396 updated.

## Numbers (tested, by hand from RULES)
| case | expected |
|---|---|
| item qualification level 1 / level 3 from 0 | 50 (1000 -> 950) / 150 (1000 -> 850) |
| item needs 2, 2 levels bought | 100, the warning gone |
| catalog +1 реакция (1 reaction) | 200 x 2 = 400 |
| catalog Str +1 (10 -> 11) / language of 3 projects / armor grade / shield grade | 150 / 90 / 250 / 100 |
| catalog base point / seed | 100 / 200 |
| buy_reaction vs catalog tr_reaction, training 2000 | both: reactions 2, training 1600 |
| Грамотность | 100; Klementin paid once |
| own class, progression Отступник, level 5 | circle 2, class mana 0 ("нет"); by hand 7 = 7 |
| sample class + Колдун mana progression, level 5 | 19 |
| cantrip +1 / +3; Sleep Empower | 2 / 6 mana; circle 3, 5 mana |
| Дождь магии, circle 3, 2 vulnerabilities | 3 + 2 = 5 (none: 3) |
| HP 10, balance 0, bleed 3, fast healing 5 | HP 12, ОТ 3, pain 1 (tie: heals after) |
| HP 20/20, same | 20 (heals first would give 17) |
| dying HP -4, same | heals first: ОТ 3, pain 1 (after: ОТ 5, pain 2) |
| regeneration 2 + fast healing 3, bleed 3, HP 10 | 12 |
| Неостановимое чудовище, circle 3 | fast healing 6 |

## Tests and breaks
- `python Wp_claude/tests/run_all.py` (run in this session after the last change): suites 176, passed 176, failed 0.
- New suites: tests/model/test_pkg55a.py (21 cases), tests/ui/test_p55.py (4 cases; dark screenshots
  tests/ui_shots/tab_training_catalog_dark.png and inventory_item_hover_dark.png).
- Old tests retargeted to the owner decisions (not weakened): test_pkg52a / ui test_p52 (the qualification level of
  this item; the search finds "Квалификация с предметом"), test_pkg37a / ui test_p37a (the 23 core trainings are open
  to everyone), the catalog counts (test_pkg39b, test_pkg40e, test_pkg46b, ui test_p39b: - 1 sample + 23 + 1 feat;
  the feat counts 14 -> 15: test_ui_logic35c, ui test_p36a, test_tabs35), ui test_p35b (the second strip lists fast
  healing and regeneration, hidden at 0), test_topics (a purchase changes the trainings view: topic added).
- `python Wp_claude/tests/break_check.py` FULL run (this package changes mechanics: the tick, the class mana, the
  catalog purchase path): entries 956, caught 929, missed 27. 22 of them (p25-*) were not applied because the temp
  copy was taken before test_pkg25 was retargeted (the trainings topic): rerun, caught 22. 5 had their search text
  moved by this package and their patterns were updated: p35-morale-target (source_row TARGETS line), p52-qual-missing
  (the qualification level line), p52-qual-no-price (now caught by test_pkg55a "no-price": a catalog training without
  a price and without a purchase is refused), p54-mana-table, p54-class-tab-source; rerun, caught 5. New:
  breaks/pkg55.py (18 entries, all caught; p55-purchase-fixed / p55-no-mana-fallback / p55-active-numbers were missed
  in the first pkg55 run and got test cases: catalog-fixed, sample-mana refusal, rain hover numbers).

## Changes to old rules
- classes.md: Q393 changed by the owner (no class mana without a table; the progression fallback removed).
- gear.md / training.md: the item qualification field is the level of THIS item (the package 52 named qualification and
  its sample entry removed).
- resources.md "Zero initiative phase" step 3: the heals are no longer always after the damage: the order with the
  lower ОТ (Q398).
- Klementin's file rebuilt (the literacy feat instead of the training entry).

## Assumptions
Q398 (heal order; regeneration heals like fast healing), Q399 ("Новая черта 200+" not a catalog training), Q401
(Грамотность: a core feat without an effect). The catalog purchase entries have no price of their own (the command's
dry run).

## Open questions (ids)
New: Q398, Q399, Q401 (assumptions), Q400 (open: Дождь магии per target; other enemy-side abilities).
Closed: Q384, Q385, Q386, Q387, Q388, Q393, Q395 (Q377 already closed in package 53).

## Still open / not done
- Облако цераномансии and Хаос битвы do not ask the enemy-side number (Q400: the package said list only).
- The roadmap P53 (combat and tab details) is not started.

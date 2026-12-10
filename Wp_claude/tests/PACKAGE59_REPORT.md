# Package 59 report: Sources and hovers (roadmap P54)

Branch `Rework`. Owner text: "PACKAGE 59 — SOURCES AND HOVERS" (the roadmap P54 of GAPS_50). Display and Sources only:
no calculation line was changed (every total is still the same sheet function; the Sources rows only explain it), so
the break check ran for the AFFECTED entries, not the full registry (CLAUDE.md, owner 2026-12-07).

## Part 0: look (before the package)
1. GP28 hovers: the 9 parameter numbers had no hover except the situational star lines; the 8 resource rows (HP,
   balance, spirit, mana, comfort and Klementin's 3 class pools) had none; the bottom strip had one (speed: the moves).
   The comfort row opened nothing on a click (it had no Sources number).
2. GP41 load: the Sources of "Нагрузка" had the Str row and the load bonuses only; no item, no unload, no limits.
3. GP42 CMB with Finesse: the row "Лов" said nothing about the feat that chose it.
4. GP43 race / class numbers: the effect rows showed the record NAME (since package 50) but every kind column said
   "эффект": nothing said "расовая способность" / "класс" / "предмет" / "тренировка" / "набор правил". Rows of the
   engine pain entries showed English ("balance damage overflow", "spell: balance short"); the dialog title of a pool
   showed "pool:<id>", of an AC cell "ac:<n>".
5. GP31 base slots: no Sources at all (the Training tab showed the number in a text line); the База tab "занято X из
   Y" had no hover; the professionalism / tower part shown only on the Класс tab.
6. P6 view fields never read by the window: combat dead, negative_state, stance, next_iterative, morale_active,
   morale_bonus; the defense part (dr, resist, percent, spell_resistance and their entries: shown nowhere); defense
   cell_lines; resources flasks; sheet bab_override, save_override, switches; notebook journal_notes, lenses.
   (The GAPS_50 list named sheet bab / balance_energy / heal_percent / pain_reduction: bab is read by the class card;
   the other three are rule switches inside sheet.switches, see the decision below.)
7. GP72: view_contract.md did not say which views have a window.
8. Already fixed before this package: GP10 (comfort crash, package 50), GP64 (the "source." prefix, package 50),
   GP40 (class mana, package 51); GP27 the attack list (package 58).

## Done
- P1 GP28: `wp/app/number_tips.py` builds every hover from the SAME Sources view as the dialog: "<name>: <value>", the
  one-line rule (i18n `tip.rule.<number>`), the breakdown "Волшебник (класс) 2 + Рагмал: мана (расовая способность) 6
  = 8" (one source: "источник: <name>"), the load items / the base part, "Щелчок — все источники". Set on the 9
  parameters (with the situational lines kept), the 8 resource rows (+ the overload chip of mana), every bottom strip
  number. A click still opens the Sources dialog; the comfort row now opens "Макс. комфорт". The hover is a normal
  tooltip like the attack / spell lists (no new widget).
- P2 GP41: the load Sources: the total "Сдвиг порогов нагрузки: +N Б (N×10 L)", then "Несёт X L — <category>; лёгкая
  до A L, предел B L", every item that weighs with its L and its place (в руках / надето / сумка / разгрузка / сумка
  сброшена), the unload "Разгрузка: X из 10 L", the formula row (59 / 109 L, 10 L per point), then the rows (Str, the
  load bonuses by record). The parameter hover names the four heaviest items.
- P3 GP42: a formula row changed by a feat names it: CMB (and the melee number of a finesse weapon record) with Dex
  through the Finesse flag shows "Лов (через «<feat>»)".
- P4 GP43: `wp/model/source_names.py`: every effect row carries its record kind (race ability = Feat.source race:,
  class ability = class:, feat, item, status, injury, quirk, template, training, rule set, manual); the kind column and
  the hovers say it in words. Engine pain entries by i18n keys. The dialog title of a pool / status / AC cell by its
  name. A sweep (all 270 race and class abilities of the catalog, taken one by one on an empty character): 90 number
  changes, every counted effect row names its record, no raw key.
- P5 GP31: new Sources numbers `base_slots` (stored start + bought, base points of attention, every effect base_slots
  by record: the rule set Ранниаг +3, a race ability, Магическая башня 2 × professionalism; under it the items at the
  base and the tower part "из них башня: X из Y (профессионализм N)") and `comfort_max` (5 + 5 × level, the stored
  bonus, the effects). The Training tab and the База tab got "Источники слотов базы"; the База summary, the Training
  summary and the Класс tab text hover with the parts of Y.
- P6: the combat tab defense line (`wp/ui/combat_defense.py`): "СУ N", "Сопр. <type> N", "<type> ±N%", "СЗ N" with
  hovers naming every record; "Следующая атака: −5" in combat while a series runs; the stance choice (set_active_stance,
  RULES/combat.md "Stances") when the character has stance feats; the state below 0 HP / "Мёртв" read-only. Every part
  hidden at 0 / none. Decisions per unread field: below.
- P7 GP72: `tools/make_view_contract.py` writes per view "window: <files>" or "NOT CALLED; shown by <helper>" (attacks,
  maneuvers, spells, catalogs, log, settings) or "NONE" (editor), and "fields no window reads"; regenerated.
- P8 Q421: RULES/weapons.md: the weapon card has "damage small and medium (dice)" only; RULES say nothing of a large
  column. Kept as is (a large character sees the medium dice); the damage hover now says which column it shows ("Кости
  урона по размеру: средний столбец (для крупного в правилах отдельного столбца нет)").

## P6 decisions (view fields)
| view.field | decision |
|---|---|
| combat.defense dr / dr_entries | shown: "СУ N", the hover names each record and its bypass note |
| combat.defense resist / resist_entries | shown per type, hover by record |
| combat.defense percent | shown per type ("огонь +50%") |
| combat.defense spell_resistance / sr_entries | shown "СЗ N", hover by record |
| combat.next_iterative, iterative_count | shown in combat when not 0 ("Следующая атака: −5") |
| combat.stance | shown as a choice when the character has stance feats |
| combat.dead, negative_state | shown read-only (Q426: no command sets the state yet) |
| combat.morale_active, morale_bonus | not shown on purpose: the pressure row (package 58) shows the same numbers |
| defense.cell_lines | not shown on purpose: the AC Sources dialog shows the same layers |
| resources.flasks | not shown on purpose: the look settings of the tubes (the app settings) |
| sheet.bab_override, save_override | not shown on purpose: the class card of the sheet editor edits them |
| sheet.switches (heal_percent, pain_reduction, balance_energy ...) | not shown on purpose: Catalog > Механики shows the rule set; balance_energy already renames the balance row "Энергия" |
| notebook.journal_notes, lenses | not shown on purpose: no notebook window part for them yet (left for a later package) |

## Numbers (tested, by hand from RULES)
| Case | Expected |
|---|---|
| Klementin mana max | Волшебник 2 + Рагмал: мана 6 = 8 (the hover = the Sources rows) |
| Base slots: start 5; 20 tenths; + race base_slots +3 | 5; 7 (training.md 5 -> 7); 10; Strong at the base 3 of 10 |
| Comfort max level 1 / 3 / 3 with bonus 2 | 10 / 20 / 22 |
| Load: bag 30 + sword 20 + armor 50 + axe 15, Str 14 | 115 L, light 79, maximum 129; bag dropped 85 |
| Unload 3 potions × 2 L | 6 of 10 |
| CMB BAB 3, Str 10, Dex 18 with / without Finesse | 7 (Dex row names the feat) / 3 |
| Klementin 15 L staff + 3 × 2 L potions | "Несёт 21 L", staff 15 L (сумка), potions 6 L (разгрузка), 6 of 10 L |

## Tests and breaks
- `python Wp_claude/tests/run_all.py` (run in this session after the last code change): suites 188, passed 188,
  failed 0. New suites: tests/model/test_pkg59a.py (16 cases: record kinds, base slots, comfort, load, the unload,
  Finesse, the engine pain names, the rows add up), tests/ui/test_p59.py (7 cases: 9 of 9 parameter hovers, 8 of 8
  resource rows, the bottom strip, the load dialog, the race-ability Fort row and no raw key in any Sources dialog of
  Klementin, the base slots button / hover, the defense line, the dice column). Dark screenshots:
  tests/ui_shots/parameters_hover_dark.png, resources_hover_dark.png, sources_load_dark.png, sources_race_dark.png.
- A first run_all found test_rule_literals (two UI layout numbers: added to the allowlist; a slice replaced by
  unpacking); the first break run found three old UI tests that the new behaviour changed (below), retargeted.
- `python Wp_claude/tests/break_check.py <ids>` AFFECTED entries only (no calculation line touched: every total is
  the same sheet function): the 46 old entries whose file this package changed + new breaks/pkg59.py (24) = 70
  entries. First run: 62 caught, 8 "not applied" because test_p35b / test_p36b / test_p50 failed on the clean copy
  (the load total text, the hover order, comfort now opening its Sources); after the retargets the 8 were rerun:
  caught 8. All 70 caught. p50-source-prefix was moved to the code it guards (number_tips.row_name).
- Retargeted tests (not weakened): test_p35b (the load dialog total says "Load limits shift: +2 B (20 L)"),
  test_p36b (the situational line is the last line of the number hover; the fly line is inside the speed hover),
  test_p50 (comfort opens "comfort_max"; a number without Sources, an unknown pool, still opens nothing).

## Changes to old rules
- None of RULES/. New Sources numbers `base_slots` and `comfort_max` (source_row.TARGETS: manual rows feed the existing
  effect targets, Q427). The Sources row dict has two new keys (`record`, `via`); old keys unchanged.
- The break entry p50-source-prefix follows the code it guards (moved from sources_dialog.row_label to
  number_tips.row_name).

## Assumptions
Q425 (three hover rule lines written from the formula: [проверить автору]: Макс. мана, a class pool, fast healing /
regeneration), Q426 (the state below 0 HP read-only), Q427 (manual rows on the new numbers), Q428 (the load total is
the shift of the limits), Q429 (the view fields not shown on purpose). Q421 kept (RULES silent).

## Open questions (ids)
New: Q425, Q426, Q427, Q428, Q429 (assumptions). Closed: none.

## Still open / not done
- Package 60 (the Russian package) and 61 (the final check) not started, as asked.
- The walkthrough (tests/walkthrough/run_walkthrough.py) was not re-run in this package.

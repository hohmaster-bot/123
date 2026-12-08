# Package 54 report: magic (class progression, manual class setup, metamagic, spell damage, owner fixes)

Branch `Rework`. Owner text: "PACKAGE 54 — MAGIC: CLASS PROGRESSION, MANUAL CLASS SETUP, METAMAGIC, SPELL DAMAGE,
OWNER FIXES". This package changes mechanics (the cast, the armor failure, the class mana), so the FULL break_check was
run once at the end.

## Part 0: look (before the package)
1. Class records: `wp/catalog/data/classes.json` (Колдун, Волшебник, Отступник + 3 samples); no level tables (D-C1:
   "do not build level tables"); the Колдун known-spells table only.
2. Class mana / caster type: typed numbers of the class record (`ClassInfo.mana`, `caster`; `set_class_numbers`,
   the editor-mode class card); Клементин: mana 2 typed, caster mana.
3. Max circle: not a sheet number (Q366); the wizard texts "по кругу" were text only.
4. `cast_spell` (wp/commands/combat_cmds.py): the circle table / own cost, the armor penalty, the mana level refusal;
   package 53 `_payable` spent the mana to 0 and warned `cast_short` when short.
5. Armor failure: `spell_view.failure_applies`: slot casters always, mana casters when the chance > 0.
6. Metamagic: only the spell mastery upgrade field `metamagic` (slots); no metamagic feats, no feat field.
7. Spell damage: `SpellDamage` (dice_count formula, die, flat, type, area, range, save), set by `set_spell_damage`
   only; not in any form, not in the catalog spells, not shown on the Spells tab.
8. Catalog Buy of a spell: the catalog circle only (sorcerer / wizard level, Q390).
9. Бункерная защита: number "overload", the cap text only (Q367).
10. The class tables in the texts: all three classes have the columns "Круг заклинаний" and "Магическая энергия".

## Done
- **Decision 1, class progression** (commit "Package 54 P1"): the three class entries carry `circle_table` and
  `mana_table` read from THEIR OWN level tables (volshebnik.txt, koldun.txt, otstupnik.txt; numbers in RULES/classes.md
  "Owner decisions package 54") and caster "mana". The wizard check of the owner text matches (circle 1-2 = 1 ...
  17-20 = 9; mana 2, 4, 7, 11, 16, 24, 33, 44, 56, 72, 88, 104, 120, 136, 152, 168, 184, 200, 216, 232).
  Колдун: circle 1,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,9; mana 3,5,8,14,19,29,37,51,63,81,97,115,131,149,165,183,199,217,
  233,249. Отступник: circle 1,1,1,2,2,2,3,3,3,4,4,4,5,5,5,6,6,6,6,6; mana 1,2,3,5,6,9,14,17,22,29,34,41,50,57,67,81,95,
  113,133,144.
  - Class tab, without the catalog: button **"Магия класса..."**: "Прогрессия кругов" (по таблице своего класса /
    Волшебник / Колдун / Отступник / Своя: 20 boxes "ур. N" the player fills) and "Мана класса" (по таблице класса /
    вручную + the number); command `set_class_magic`; the chosen table is copied into the character (the file works
    without the catalog). Button **"Свой класс..."** (`set_own_class`): a class record made by hand; its progression
    and mana are set the same way.
  - **Max circle** = a sheet number: on the Class tab "Максимальный круг: 1 (источник: Волшебник, таблица класса)"
    ("прогрессия: Отступник" / "своя прогрессия"); the mana line names "таблица класса" or "вручную"; formula
    variable `max_circle`.
  - Q366 wired: the 8 wizard school one-shot buttons check "перегрузка ... равна или превышает его удвоенный
    максимальный круг" (a lower overload warns "Перегрузка ниже удвоенного максимального круга ...", never blocks);
    numbers Взрыв барьера 3 x circle (twice) and 2d6 x circle, Шаг через измерения 30 ft x circle, Предсказанная
    фортуна circle d20, Подавление боли 3 x circle / circle, Дождь магии circle, Поход по кошмарам 2 x circle rounds,
    Старение 2 x circle / circle, Неостановимое чудовище (the status: +2 x circle to the six stats, DR /серебро
    2 x circle; fast healing a number); Магический клинок min(overload, circle), min(overload / 2, circle); a spell
    above the max circle (learn, catalog Buy / Add, the professionalism spell) warns.
  - Клементин (Волшебник 1): max circle 1, class mana 2 + Ragmal 6 = 8 (clementine.json rebuilt by its builder).
- **Decision 2, not enough mana** (commit "Package 54 P2"): the package 53 short cast is reverted: `cast_spell`
  refuses, nothing spent: "Не хватает маны: нужно 1, есть 0"; a slot caster without a slot: "Нет ячейки этого круга
  (1)". Q392 closed. The hover of a spell the character cannot pay shows the refusal.
- **Decision 3, upgrades vs metamagic feats** (commit "Package 54 P3"): learned upgrades change no cost (as built,
  Q391 closed). A feat may carry a metamagic (`Feat.metamagic`: name, circle_up, circle_up_max, effect,
  damage_percent, damage_max). The feats catalog is now a folder: `feats/core.json` (the 5 old feats) +
  `feats/classic.json` (module "classic", 9 PF1e metamagic feats, Russian name + English name_en, the owner's names
  where the Отступник text uses them): Усилить заклинание (Empower +2, damage x1.5), Максимизировать заклинание
  (Maximize +3), Продлить заклинание (Extend +1), Ускоренное заклинание (Quicken +4), Безмолвное заклинание (Silent
  +1), Неподвижное заклинание (Still +1), Увеличить дальность заклинания (Enlarge +1), Расширить заклинание (Widen +3),
  Повысить круг заклинания (Heighten +1..up to circle 9). The own-ability form (Класс > "Добавить свою способность")
  has "Метамагия: +кругов / эффект / урон %".
  - The known spell row: **"Произнести"** and **"Метамагия"** right next to the name; "Метамагия" only when the
    character has a metamagic feat. Its menu lists the metamagics (each Heighten rise); the hover of each computes the
    cast: "Усилить заклинание: круг +2", Круг 3, "Мана −5, баланс −5, перегрузка +2", the effect, the changed damage
    ("5d6 огонь x150%" / "5d6 огонь: максимум 30"). Choosing one casts it (`cast_spell metamagic=<feat>`): mana = the
    spell cost + 2 per circle (constant magic.metamagic_mana_per_circle), the raised circle (a slot of that circle for a
    slot caster), the mana level limit, not enough mana = refused. "Изменить" and "Усиления" are the bottom buttons of
    the selected row.
- **Decision 4, armor** (commit "Package 54 P4"): RULE CHANGE in gear.md "Armor": mana casters NEVER have the armor
  failure chance (only the extra mana); slot / divine casters keep the chance and their failure modes. Q389 closed.
- **Decision 5, the circle of a database spell** (commit "Package 54 P5"): the class levels stay in the card ("Круги
  по классам: sorcerer/wizard 3, magus 3"); Buy / Add opens "Каким кругом занести" (circle picker, default = the
  catalog circle, the price and the cast cost of the chosen circle shown); `catalog_buy / catalog_add circle=N`; the
  circle is stored on the character's spell; never refused by class. Q390 closed.
- **Decision 6, spell damage** (commit "Package 54 P5"): `SpellDamage` + dice_per, per_levels, dice_cap; the Edit
  form (both forms) has the table "Урон" (кубов (формула), куб, + кубов, за уровней, макс. кубов, + число, тип урона,
  спасбросок); the catalog entry field damage (the same table in the catalog form) is copied on Buy / Add. Shown
  computed for the caster level (= the character level, Q170) in the new column "Урон" and the hover ("5d6 огонь").
  Shipped with damage: Fireball, Lightning Bolt, Cone of Cold, Burning Hands, Shocking Grasp, Magic Missile
  (build_spells.py DAMAGE, written into classic.json). Magic Missile "1d4+1 за ракету, +1 ракета за 2 уровня после
  1-го, макс 5" fits the formulas (dice and flat `min(1 + (level - 1) / 2, 5)`): no open question needed.
- **Decision 7, Q367**: formula variable `armor_ac` (the worn armor AC bonus); Бункерная защита number "максимум
  скопленных временных хитов (2 x бонус КД доспеха)" = 2 * armor_ac. Q367 closed.

## Numbers (tested, by hand from RULES and the class texts)
| case | expected |
|---|---|
| Клементин (Волшебник 1) | max circle 1, class mana 2, mana max 8 |
| Волшебник 5 / 17 | circle 3 / 9, mana 16 / 184 |
| Колдун 5 | circle 2, mana 19 |
| Отступник 5 | circle 2, mana 6 |
| own class, progression Отступник, mana by hand 7, level 5, saved + reloaded | circle 2, mana 7, "вручную" |
| own table 1, 1, 2 | level 3 = circle 2 |
| wizard 5 (circle 3), school button | overload 5 warns (needs 6), 6 no warning; 3 x circle = 9; blade min(5, 3) = 3 |
| Неостановимое чудовище, circle 3 | Str 10 -> 16 |
| Sleep with 0 mana / slot caster without slot | refused (1 needed, 0 there) / refused "no slot 1" |
| Empower on Sleep, level 5 | circle 3, mana 5, balance 5, overload 2; the cast spends 5 |
| Heighten on Sleep | 8 options (+1 .. +8) |
| Maximize Fireball level 5 | 5d6, maximum 30 |
| learned metamagic upgrade (2 slots) on Sleep | cast still 1 mana |
| armor penalty 2 / 20%: mana caster / slot caster | 3 mana, no chance / chance 20% |
| Fireball bought as circle 3 / 4 | price 110 / 180, cast 5 / 7 mana |
| Fireball damage level 5 / 12 | 5d6 / 10d6 (cap); Magic Missile level 9 = 5d4+5 |
| Бункерная защита cap, armor 4 | 8 |

## Tests and breaks
- `python Wp_claude/tests/run_all.py` (run in this session after the last code change): suites 174, passed 174,
  failed 0. New suites: tests/model/test_pkg54a.py (15 cases), tests/ui/test_p54.py (5 cases, the screenshots
  tests/ui_shots/tab_class_magic_dark.png and tab_spells_metamagic_dark.png, dark only).
- Old tests retargeted to the owner decisions (not weakened): test_pkg53a / ui test_p53 (a short cast is refused,
  the row buttons, the damage column), test_pkg9 (mana casters have no armor failure chance), the feat counts +9
  (test_pkg39b, test_pkg40e, test_pkg46b, test_ui_logic35c, ui test_p36a, test_p39b, test_tabs35), test_pkg41c and
  test_catalogs (feats is a folder), test_pkg14 (formula variables max_circle, armor_ac), ui test_p42e / test_p52
  (the damage column, the class mana source text). test_fuzz: the invariants are now read under the character's own
  rule settings, like the command itself (a fuzz sequence set the modifier base to 1: the long rest healed to the
  max HP of that setting, 59, and the check read the default max 39; no game bug).
- `python Wp_claude/tests/break_check.py` FULL run (this package changes mechanics): entries 938, caught 931,
  missed 7 = entries whose search text the package moved (p16-circle-check, p25-spell-level,
  p27-r5-spell-dice-negative, p38-reroll-store, p42-table-keepid, p45-kol-hd, p51-same-class-keeps); their
  patterns were updated and the 7 rerun: caught 7. New: breaks/pkg54.py (17 entries, all caught in the full run).

## Changes to old rules
- gear.md "Armor": mana casters no longer have the armor failure chance (decision 4).
- classes_magic.md / spells.md: a cast short of mana / slot is refused again (decision 2; package 53 reverted).
- classes.md D-C1: the max circle and the class mana are level tables of the class (decision 1); BAB / saves stay typed.
- The feats catalog file `feats.json` became the folder `feats/` (core.json + classic.json).
- Klementin's file rebuilt by tests/characters/make_clementine.py (the class tables, the spell cards, the feat
  metamagic field).

## Assumptions
Q393 (the mana table of a class without one comes from the progression class), Q394 (Quicken / Extend / Enlarge /
Widen / Silent / Still: effect text only; the DC stays the spell circle), Q395 (a metamagic cantrip is a circle 1+
spell: mana, no cantrip charge, overload X), Q396 (Неостановимое чудовище fast healing a number; the clinok cap;
Дождь магии vulnerabilities by hand). The class tables above level 20: the last row.

## Open questions (ids)
New: Q393, Q394, Q395, Q396 (assumptions), Q397 (open: the Колдун minimum caster level for spell damage).
Closed: Q366, Q367, Q389, Q390, Q391, Q392.

## Still open / not done
- Russian spell texts (the Russian package); damage data for the other classic spells (Edit, or a later data pass).
- The roadmap P53 (combat and tab details) is not started.

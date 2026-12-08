# Package 53 report: spells (database, list, cast, edit, upgrades)

Branch `Rework`. Owner text: "PACKAGE 53 - SPELLS: DATABASE, LIST, CAST, EDIT, UPGRADES". This package changes
mechanics (the cast cost: the focus armor, the short cast), so the FULL break_check was run once at the end.

## Part 0: look (before the package)
1. Catalog: `wp/catalog/data/spells.json`, 2 test samples (Light, Fire dart); fields circle, school, mana_cost,
   damage, description, classes.
2. Character: `Spell` (spid, name, circle, source, cost = the training paid, upgrades, damage, classes, text).
3. Learn: `learn_spell` / catalog Buy at the price `new_spell_price` (20 + 10 x circle^2, book half, discount); Add free.
4. Cast: `cast_spell` (combat_cmds) on the core `magic.cast_cost`: mage mana = balance = circle table, slots, cantrip
   charges, overload, the armor spell penalty (spell_view), the mana level.
5. Upgrades: `buy_spell_upgrade` (25 x (1 + circle^2), 3 slots, metamagic = its circles) as a Training purchase only.
6. Spells tab: the known spells by circle, Cast / Cantrip buttons, the text + the cast numbers on hover.
7. No spell list of the catalog in the tab; no card fields (range, duration ...); no edit in play.
8. Магия в доспехах (package 51): effect spell_balance_free: the whole balance of the cast was 0 (owner: WRONG).
9. Race stat choice: the choice kind "stat" existed; Mordon used six manual boxes "Mordon +2 ...".
10. Not enough mana / slot: the cast was refused.

## Done
- **Part 1, database**: `Wp_claude/tools/build_spells.py` downloads the OGL Pathfinder 1e "Spells DB"
  (`spell_full.tsv` of github.com/SoongJr/spellcards-latex; GitHub raw was reachable) or reads `--file PATH`, and
  writes `wp/catalog/data/spells/classic.json` (module "classic", English texts). The spell catalog is now a folder
  (`spells/core.json` = the 2 old samples, `spells/classic.json`); source, licence (OGL 1.0a), commit and date in
  `wp/catalog/data/spells/SOURCE.md`. **Imported: 2905 spells** (2905 rows, 0 skipped); circles 0-9.
  Fields: name, circle, school (with the subschool), classes (class names, for the filter), levels (the class levels
  as text), casting_time, components, range, target, area (area or effect), duration, save, sr, book, description.
- **Spot check (10 spells, read from the file against the source rows)**:

  | spell | circle | school | range | save |
  |---|---|---|---|---|
  | Acid Arrow | 2 | conjuration (creation) | long (400 ft. + 40 ft./level) | none |
  | Fireball | 3 | evocation | long (400 ft. + 40 ft./level) | Reflex half |
  | Wish | 9 | universal | see text | none; see text |
  | Lightning Arc | 5 | evocation | long (400 ft. + 40 ft./level) | Reflex half |
  | Darkvision | 2 (sor/wiz; ranger 3) | transmutation | touch | Will negates (harmless) |
  | Raging Rubble | 3 | transmutation | close (25 ft. + 5 ft./2 levels) | none |
  | Sky Steed | 3 (paladin) | transmutation (polymorph) | touch | Will negates (harmless) |
  | Fungal Infestation | 3 (druid) | necromancy | touch | Fortitude negates |
  | Healing Flames | 4 (cleric/oracle) | conjuration (healing) | - | Reflex half; see text |
  | Stave Off Corruption | 2 (cleric/oracle) | abjuration | touch | Will negates (harmless) |

- **Part 2, the spell list** (Spells tab, `wp/ui/tab_spells.py`, data `wp/app/spell_data.py`): filters "Известные /
  Все (каталог)", circle, school, "Поиск по названию"; known rows by circle: name, row buttons **Произнести /
  Изменить / Усиления**, circle, school, the live cast cost ("мана 1, баланс 1, перегрузка 2"), upgrades; the hover =
  description, the class levels, casting time, components, range, target, area, duration, save, SR, book, the live
  cast numbers (spell DC, mana, balance, overload, the armor penalty after the focus-armor rule), a short-cast
  warning, the taken upgrades, the source (`catalog:<id>` or training). All rows: name (✓ = already known), the new
  spell price ("выучить: 53 очк."), circle, school, cost; **Купить** (catalog_buy at the learn_spell price) and
  **Добавить** (free, editor mode only).
  - Произнести: `cast_spell(spid)`; the result window lists the numbers and the warnings.
  - Изменить: in play the short form `spells_own` (name, circle, school, description, casting time, components, range,
    target, area, duration, save, SR, own mana cost: empty = the circle table); the editor mode: the full form.
    The own mana cost is the cast cost (`cast_spell` uses `Spell.mana_cost`).
  - Усиления: the existing upgrade purchase (`buy_spell_upgrade`) with the spell chosen and, before buying, "Цена
    усиления: 50 ... занято 0 из 3, это усиление займёт 1, станет 1 из 3. Уже взято: -".
  - The spell record keeps the card (school, levels, casting_time, components, range, target, area, duration, save,
    sr, book, mana_cost): copied on Buy / Add, saved with the character.
- **Not enough resources** (owner "warns (never blocks)"): `cast_spell` no longer refuses; the mana goes to 0, no slot
  is spent when none is left, warning `cast_short` "Не хватает маны или ячейки: заклинание произнесено ..." (the
  cost of the missing part: Q392). The mana level refusal (a spell above the level) stays.
- **Part 3, Q383 (decision 4)**: Магия в доспехах = effect target `spell_armor_penalty_free` (manual condition "в
  своём доспехе-фокусе"); while on, the armor spell penalty (extra mana) is 0 and the NORMAL cost is paid (mana / slot,
  balance). Removed: spell_balance_free (no balance at all). RULES/classes.md, buffs.md, mechanisms.md updated.
- **Part 3, Q382 (decision 5)**: Mordon: stats = choice "stat", effects Int -2 and `stat:@choice` +2 (source the
  race); the choice window (Character > Choices / the Race tab) picks the stat. Every race text searched
  (RACES_SOURCE.md, the race catalogs, English and Russian): Mordon is the only "+2 any characteristic".
- **Q377** closed as built (decision 6); the prices unchanged (Клементин circle 0 = 8, circle 1 = 13: tested).

## Tests and breaks
- New: `model/test_pkg53a.py` (9 cases): Клементин cast circle 0 (0 / 0 / overload 4) and circle 1 (1 / 1 / 2),
  prices 8 / 13; the focus armor (penalty 2: off 3 mana, on the normal 1 mana + 1 balance); no double charge; a short
  cast warns and spends to 0; catalog Buy copies the card and pays 60; edit (range, own cost 2) + upgrade saved and
  reloaded; upgrade prices 25 / 50; Mordon (Int 8, Str 10 -> 12 after the pick, source race:mordon); the import count
  (2907 = 2905 + 2, circles 0-9, Fireball 3, Wish 9).
  `ui/test_p53.py` (6 cases, in the window): the list and filters, Cast on the row (and the short-cast warning),
  Edit (play form / editor form), Upgrades (price and slots before buying), All + search + Buy 53 + Add only in the
  editor mode, the dark screenshot `tests/ui_shots/tab_spells_list_dark.png`.
- Old tests updated (reasons in the case texts): test_pkg51a armor-magic (the normal cost, Q383), test_races36 mordon
  (the stat pick), test_pkg39b / test_pkg46b / ui test_p42e catalog counts (+2905 classic spells, label classic),
  test_pkg42e filters (counted on the sample + user labels), test_catalogs (spells is a folder; the classic database is
  not a sample), ui test_p42e (the new columns).
- `python Wp_claude/tests/run_all.py` (run in this session after the last change): suites 172, passed 172, failed 0
  (170 before + model/test_pkg53a.py + ui/test_p53.py). A first run found 8 old suites with the old numbers (catalog
  counts, the Mordon box, TRANSLATION_TODO, rule literals of the new code): fixed, then the run above.
- `python Wp_claude/tests/break_check.py` FULL run (this package changes the cast cost mechanics): entries 923, caught 921, missed 2 on the first run: p51-armor-magic (its suite no longer has an armor penalty case: the package 53 suite added) and p53-circle-filter (the pattern had an old index): both fixed and rerun alone: caught 1 of 1 each. New entries: breaks/pkg53.py (10).

## Changes to old rules
- Q383: Магия в доспехах no longer makes the whole cast balance 0 (package 51); it removes only the armor extra cost.
- A cast with too little mana / no slot is no longer refused (DESIGN.md 4): it warns and spends what there is.
- Mordon: the six manual boxes "Mordon +2 ..." are replaced by the stat pick (old saved Mordons keep their stored
  effects until the race is taken again: no migration, D1).
- The spell catalog file `spells.json` moved to the folder `spells/` (core.json + classic.json).

## Assumptions
Q389 (the focus armor keeps the failure chance), Q390 (the circle of a classic spell), Q391 (a metamagic upgrade does
not change the cast cost), Q392 (a short cast takes nothing more). "Known" = the character's spells (the existing
rule: the spells in the book / chosen list are the Spell records).

## Open questions (ids)
Q389, Q390, Q391, Q392 (new); closed: Q377, Q382, Q383.

## Still open / not done
- Russian spell texts (the Russian package); the classic spells carry no damage components (set_spell_damage by hand).
- The roadmap P53 (combat and tab details) and P54 are not started (the owner gave the spells package as 53).

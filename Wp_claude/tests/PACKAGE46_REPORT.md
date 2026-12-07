# Package 46 report - class options cut into abilities + packs, owner answers on 45, catalog search / tabs / per-type filters / module field

Parts P1-P4; one section per part under each fixed heading. Choices not in RULES / the package text are open questions
Q345-Q348.

## Done
- P1 (commits 1e7b412, 4644ae5, e36ef0c):
  - Q342 superseded, owner "режь": every ability of a choice option is its own catalog entry (field `option` on the
    entry and on Feat), plus one ready pack per option (new pack kind `class_option`, section "Опции классов"):
    9 approaches x 2 named abilities ("Щит тауматургии", "Барьер тауматургии" ...); 5 bond items and 3 bond creatures
    = the bond itself (its shared text and numbers) + 3 abilities each; 8 schools = the school (mark status, its
    button, school DC) + its 2-3 quoted abilities (Превращение «Нечеловеческая мощь» has its own mark button with the
    bonus); the Волшебник professionalism = 4 entries; Восточный колдун = 5 line entries. 76 -> 134 class abilities,
    27 option packs (+ the 4 level packs). Pools / numbers / triggers / statuses moved to the ability whose text names
    them (Q345).
  - The group / pick warnings count OPTIONS: an option counts once when any of its abilities is taken (a repeated
    copy of an Отступник secret still counts as one more); never a block; the class option pack result lists the
    warnings like a level pack.
  - Q337, owner "СПИСОК КЛАССОВЫХ НАВЫКОВ, ОРУЖИЯ, БРОНИ, СКП НЕ НУЖНЫ В КЛАССАХ": class_skills, skill_points,
    proficiency removed from the 6 class entries (the 3 SAMPLE ones too), ClassInfo, the catalog schema and the class
    view; the source texts classes_src/ unchanged. The only other reader was buy_professionalism (the package 25 B
    check "the chosen skills must be class skills", refusal not_class_skill): removed with the lists (Q346); the
    SAMPLE class test pkg25 c-professionalism now expects both skills bought.
  - Q339: Магическая башня base slots 2 x (professionalism - 1) once professionalism >= 2 (1 -> +0, 2 -> +2, 3 -> +4).
  - Q333 confirmed (300); Q334, Q335, Q336, Q338, Q340, Q341, Q343, Q344 as is: the 12 entries moved word for word to
    ARCH/questions_archive.md "Moved in package 46"; RULES/classes.md "Owner answers", decision_log.
  - Fixed on the way: the locale had no "tabs_page.catalog_kind.class_abilities" (the type column showed the key).
- P2 search (commits 7744a46, 40dffaf, 889c4bb; P2-P4 share the files catalog_index.py / tab_catalogs.py, so one
  code, one test and one docs commit): a search box in the catalog, in the Entries and the Ready packs tabs (the text
  is kept when the tab changes); case-insensitive substring of the id, name, name_en and name_i18n texts; live
  (textChanged); together with the source, type and field filters.
- P3 type tabs: a tab bar of the types (All first, then every kind; the old type chooser stays hidden as the state);
  each tab shows only its filters, declared in `wp/catalog/data/catalog_filters.json` (`wp/catalog/catalog_filters.py`):
  race abilities race + module; class abilities class + level range from - to (the level = the larger of the class
  level and the minimum level); spells circle + class (package 42 P5 kept); every other kind (classes, feats,
  weapons, weapon groups, styles ...) module; the All tab and the Ready packs tab module (Q347). The "filters" table
  left catalog_schemas.json.
- P4 module field: `module` is a common catalog field (every entry and pack; trainings keep their own required line);
  the module list is data (`wp/catalog/data/modules.json`: classic, godbound, ranniag; names via catalog_module.<id>);
  an entry without a module is not found by a module choice ("All" shows it); the 77 race abilities without a module
  got the module of their file (godbound 12, ranniag 65; packs already had theirs); classes, class abilities and
  class packs have none; the entry forms have the module chooser (forms.json "catalog.module": code:modules). The
  module tag / file label warning of package 39 stays (Q348). Module mechanics: package 47.
- Docs: RULES/classes.md, progression.md, catalog.md; ARCH/mechanisms.md (Class catalog, Catalog kinds), classes.md,
  rules_archive.md (retired texts), questions_archive.md, decision_log.md, history.md; STATUS, ROADMAP,
  OPEN_QUESTIONS; generated view contract, translation todo, review pack, RULES/index.md.

## Tests and breaks
- P1: model/test_pkg46a 9 cases (the "Тауматургия" pack gives both, "Барьер тауматургии" alone, two approaches warn,
  bond options, tower 1 / 2 / 3 -> +0 / +2 / +4, no skills / proficiency / skill points in view, record or data,
  27 option packs = their abilities, save-load, the Восточный колдун pack); test_pkg45b-e, pkg25, pkg39b, ui p39b / p40b
  moved to the cut catalog (134 abilities, 458 rows, 43 packs).
- P2-P4: model/test_pkg46b 8 cases (search ru / en / case, together with class and level, the filters of each tab,
  level range 1-3 125 / 4-6 5 / from 6 4 / Koldun 1-1 25, modules 27 / 109 / 119 / classes 0, packs module 9 / 3 / 0,
  a user Classic feat, the form chooser); ui/test_p46 3 cases (search in both tabs, type tabs and their filters,
  shots catalog_search_dark.png and catalog_class_filters_dark.png); pkg42e / p42e: feats now have the module filter.
- Breaks: 19 new (p46-*: option count / feat / pack warn / Tauma pack / tower / no skill points; search en / case /
  together / UI; declaration range / race; range max / from; type tab; module missing / list / form / common schema);
  retargeted p45-kol-hd, p45-vol-tower, p42-filter-match, p42-filter-list, p42-filter-data. break_check p46: entries
  19, caught 19, missed 0.
- Final: run_all: suites 157, passed 157, failed 0. break_check (full): entries 796, caught 793, missed 3; the 3:
  p39-banner-max (the module line added to the data) and p39-ui-filter (the page reads the search now) retargeted and
  run again by id: caught; p25-class-skill removed (its rule, the class skill list check, is retired by owner Q337,
  Q346): break_check p25 entries 22, caught 22. Result: entries 795, caught 795, missed 0 (the 3 by id). run_all
  after that: suites 157, passed 157, failed 0.

## Changes to old rules
- RULES/classes.md: Q342 one entry per option -> one entry per ability + one pack per option; the class entry has no
  class skills / skill points / proficiency (Q337); the tower slots from the tower (Q339: +0 / +2 / +4 instead of
  +0 / +4 / +6).
- RULES/progression.md: the package 25 B "the chosen skills must be in the class skill list" retired (Q337, Q346;
  text in ARCH/rules_archive.md).
- RULES/catalog.md: new section "Search, type tabs, module"; the class abilities filter "group" (package 45) replaced
  by the owner list (class + level range).

## Assumptions
- Q345 how the options were cut (the bond / creature / school entry itself, Восточный колдун by lines, the
  professionalism 4 entries, where the numbers sit).
- Q346 professionalism skills are not checked against a class list any more.
- Q347 the filters of the All and Ready packs tabs (module), no group filter, level 0 abilities hidden by a range,
  "Ready packs" also a type tab.
- Q348 the module tag / file label warning kept; the "core" tags kept (never found by a module choice); nothing
  shipped is Classic yet.

## Open questions (ids)
Q345, Q346, Q347, Q348 (OPEN_QUESTIONS.md: 12 entries before the package, 4 after).

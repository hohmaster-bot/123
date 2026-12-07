# Package 45 report - owner answers (Q330, Q105, Q309 ...), the class catalog: Koldun, Volshebnik, Otstupnik (levels 1-6)

Parts P0-P5; one section per part under each fixed heading. Owner away: choices not in RULES / the package text /
the class texts are written as open questions (Q333 and later). Only 3 of the 6 class texts were pasted (Koldun,
Volshebnik, Otstupnik); Reindzher, Skaut, Mekhanik: next packages.

## Done
- P0: the owner class texts word for word, UTF-8: Wp_claude/RULES/classes_src/koldun.txt, volshebnik.txt,
  otstupnik.txt (commit 05ee4d9). Note: the trailing tabs of tab-only lines were not kept (the text is the same).
- P1 (owner answers, commits 11b79cc, d56e118):
  - Q330: the sample Strong left items.json (291 -> 290); a base buff is never worn or held (refused
    base_buff_not_equipment) and a catalog base buff lies at the base (carried False).
  - Q105: professionalism at most <character level> times (Character.professionalism replaces the old flag; refused
    professionalism_limit); a class with its own professionalism buys it without skills for the 300 (Q333).
  - Q309: the race packs hold the priced traits (tools make_race_packs.py --priced; Rahim, Skerde); Buy pays them.
  - Q102, Q150, Q303 closed; Q313, Q314, Q315, Q317, Q321, Q323, Q331, Q332 as is: the 14 moved word for word to
    ARCH/questions_archive.md "Moved in package 45"; decision_log paragraph.
- P2 (the structure, commits b6eb4df, 3a79faa): RULES/classes.md with D-C1 / D-C2 [OWNER 2026-12-07];
  ARCH/mechanisms.md "Class catalog" (+ Pools / Effects / Catalog updates); ARCH/classes.md.
  - Kind classes is taken now (catalog_add or a pack): one class (another refused class_other, the same skipped);
    ClassInfo + typed_numbers (BAB / saves stay the typed values, D-C1), skill_points, proficiency,
    professionalism_text, module, spells_known.
  - Kind class_abilities (wp/catalog/class_catalog.py): feats with the source class:<id> taken like a race ability,
    with group / pick / min_level / class_level / numbers (ClassNumber, formula numbers computed on read) / excludes;
    repeatable options get <id>_2, <id>_3.
  - Pack kind class_level: "<Class>, level 1 (base)" and "Koldun, level 2"; the Ready packs tab shows the section
    "Class levels".
  - wp/model/class_view.py, view `class`: head, abilities, groups, numbers, warnings; warnings (group over / left,
    below level, needs, excludes) also in the results of catalog_add / catalog_buy / pack_add / pack_buy. Never a
    refusal.
  - Formula variables pool:<id>, professionalism, overload; counter pools (max ""); commands gain_pool (number or
    formula, up to the max; a counter just grows; in the trigger run_command allowlist) and transfer_pool_mana.
  - learn_spell / spell Buy: over the class table of known spells the price doubles (class.over_limit_spell_factor).
  - Bug found by the fuzz suite (the new commands changed its random walk): edit_sheet accepted an empty abilities
    dict and every later formula crashed; now refused abilities_incomplete (+ break p45-fuzz-abilities).
- P3 Koldun, P4 Volshebnik, P5 Otstupnik (commit 48e2307; the three classes share one data file, so one commit):
  - Koldun: d4, class skills, "2 + Int", proficiency, own professionalism numbers (odd purchase DC +1, even a spell a
    circle up), Otbrosit' materialy, Regeneracija many, 9 approaches (one entry each, group koldun_approach, pick 1;
    pools: barrier charges, temporary mana by the combat start, echo / passion / waves / harvest counters, hate tokens
    with the beast status; approach DC numbers), Prjamoj kontakt (level 2 pack), Vostochnyj koldun (excludes Prjamoj
    kontakt), the known spells table (20 x 10).
  - Volshebnik: d4, spellbook, 5 cantrip charges (long rest), bonus language; bond items 5 categories (jewelry luck
    AC / CMD min(overload, level), staff saves + overload and the reservoir, armor, weapon, book numbers), bond
    creatures (familiar spell discount 2 x level, muse, avatar max HP + level), 8 schools with the field mark status
    and the school DC 10 + Int + overload, professionalism with the tower (base slots, 10 tower statuses).
  - Otstupnik: d6, class skills, "2 + Int", spellbook, 5 cantrips; unstable energy pool (level + Int, the once a day
    + Int button, transfer from / to mana), SR 10 + pool:unstable; 41 secrets with a minimum level <= 6 (group
    otstupnik_secret, pick 3 + level / 2), spend buttons, statuses (precision, shield, veil), needs / min level.
  - The 3 SAMPLE classes stay: older tests (pkg25 ...) use them.
- Docs: OPEN_QUESTIONS (Q335-Q344), decision_log (D-C1 / D-C2), history, STATUS, ROADMAP, view contract, translation
  todo, review pack, RULES/index.md.

## Tests and breaks
- P1: test_pkg45a 12 cases; 7 breaks (p45-q330 / q105 / q309) caught (in package 45 P1).
- P2-P5: test_pkg45b 12 cases (structure), test_pkg45c 9 (Koldun), test_pkg45d 10 (Volshebnik), test_pkg45e 8
  (Otstupnik), each case quoting the owner line; older suites updated to the new catalog (pkg14 formula variable list,
  pkg39b / p39b 373 entries, races36 race packs only, pkg42d / p42d classes taken, p40b 16 packs).
- break_check p45: entries 43, caught 43, missed 0.
- Final: run_all: suites 154, passed 154, failed 0. break_check (full): entries 777, caught 767, missed 10; the 10
  were old entries whose text moved in this package (formula-unknown-names, p36-race-effects, p37-race-usage,
  p38-reroll-race, p38-reroll-store, p39-add-journal, p40-ability-statuses, p40-pack-skip, p42-filter-data,
  p43-doc-template): retargeted to the new text and run again by id: all caught (777 of 777); run_all after that:
  suites 154, passed 154, failed 0.

## Changes to old rules
- RULES/gear.md (Q330), RULES/training.md (Q105: at most <level> times), RULES/catalog.md (Q309) - P1, owner answers.
- RULES/classes.md new (owner D-C1 / D-C2); RULES/index.md row.
- ARCH/mechanisms.md: the catalog limit "classes are not taken yet" is gone (classes are taken now); Pools gain
  counters, gain_pool, transfer_pool_mana; Effects gain the formula variables.
- edit_sheet: the abilities dict must keep the six abilities (a refusal where there was none).

## Assumptions
- Q333 own class professionalism 300 without skills; Q334 priced traits exclude buy-outs (P1).
- Q335 a transfer above the max is refused; Q336 the double price is the final price x 2; Q337 Professija is not a
  catalog skill, the Volshebnik text has no skills / skill points / proficiency; Q338 no pack for a pick-only level;
  Q339 tower slots from the second professionalism; Q340 Prevrashchenie "zarjad polja" = the overload; Q341 "a day" =
  until the long rest; Q342 one entry per option; Q343 durations of the secrets and the beast; Q344 implicit needs.
- The class texts of Reindzher, Skaut, Mekhanik were not in the package: nothing built for them.

## Open questions (ids)
Q333, Q334, Q335, Q336, Q337, Q338, Q339, Q340, Q341, Q342, Q343, Q344 (OPEN_QUESTIONS.md: 14 entries before the
package, 12 after).

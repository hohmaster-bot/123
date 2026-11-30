# Package 43 report - cleanup: one mechanisms reference, docs merged and archived, code duplicates listed, the weapon qualification fix

Parts P1-P5; one section per part under each fixed heading. Owner away: choices not in RULES / UI_WISHES / the package
text are written as open questions (Q326 and later).

## Done
- P1 (the mechanisms reference, owner decision 1):
  - New Wp_claude/ARCH/mechanisms.md: 24 sections, each in ONE template (What | Data | Commands | Views | Numbers |
    Rules | Tests | Limits): AC ladder, AC cells and variants, effects and targets, rule constants as targets (const:),
    conditions, situational bonuses, rule switches, sources of a number, item activation tabs, qualification
    abilities (the state before P4), charges / usage / recharge, statuses and ticks, triggers and reminders, held by,
    catalog kinds / sources / Buy / Add / packs, training purchases, pools, rerolls, comfort per fight, the generic
    form engine, rest, injuries and pain, notes ("!" notes and the notebook), layout and themes data. Built from the
    module docstrings, the commands, the views (view contract) and RULES / ARCH; nothing invented, no rule changed.
  - CLAUDE.md "what to read": a row that sends any engine mechanism to mechanisms.md FIRST.
  - New check Wp_claude/tests/storage/test_doc_links.py: every link "mechanisms.md#<section>" in CLAUDE.md and the
    Wp_claude docs resolves to a heading of the reference; every section has the eight template lines; at least 20
    sections; a made-up broken link is caught.
- P2 (docs merged, archived, linked; owner decisions 1, 2):
  - New Wp_claude/ARCH/rules_archive.md: 13 passages MOVED word for word with their origin, a one-line pointer left in
    place: decision D3 (superseded by D20); RULES/races.md: the intro "kind races", the RETIRED race change rule
    (package 40), the package 37 Northerner placeholder note, the package 39 text on taking / changing a whole race;
    RULES/training.md: the package 15 notes on the comfort rate bonus (Q107, superseded by package 16) and on
    professionalism without class data (Q104, superseded by package 25); merged into the reference: ARCH/ac_variants.md
    (the whole file; its details are now in mechanisms.md "AC cells and variants"), RULES/catalog.md "Catalog files"
    (the format and the commands bullets), RULES/buffs.md "Effect targets of every sheet number" (sources / stacking,
    stored maxima); STATUS.md "Where things are" (now two lines pointing to the reference).
  - 23 "Mechanism: ARCH/mechanisms.md#<section>." lines under the RULES / ARCH sections that use a mechanism (buffs,
    defense_layers, ac_zones, catalog, gear, resources, rest, injuries, training, constants, doll_hands); every game
    number and owner word stays where it was.
  - CLAUDE.md "what to read": mechanisms.md first (P1 row + the ARCH topic row); ac_variants.md dropped (merged); a
    row for the archive (search by origin, never whole).
  - RULES/index.md sections and the review pack rebuilt.
  - The "as is" assumptions of OPEN_QUESTIONS.md are NOT closed; they are listed by topic below ("As is assumptions by
    topic"): 175 entries whose recommendation column says "as is" (the package text said 173; the count here is by
    that column after Q325, + Q326 of P1 not counted).
  - Sizes before / after: the table "Sizes before / after" below (final numbers after P5).
- P3 (code: list first, fix only small): the table "Code cleanup table" below (15 rows). Fixed (small, one module or
  one function, covered by tests, every hand number kept): three dead functions removed (ac_zones.cell_ac,
  damage.reduce_hit, derived_view.ability_max: no caller in wp/, tests or tools); the weapon qualification levels of
  the weapons catalog meta are read by ONE function weapons_catalog.qualification_levels(layers) (before: three
  readers in ui_data, weapons_catalog.load_default, catalog_take_cmds._levels). Everything else stays listed with a
  suggestion.
- P4 (the weapon qualification fix, owner decision 3):
  - "Hidden properties" are now QUALIFICATION ABILITIES (ru "Способности квалификации", en "Qualification
    abilities") in data, code, i18n, RULES and the item form: record QualificationAbility (aid, text, effects, level),
    Item.qualification_abilities, Item.qualification_bought (the level bought); commands add_qualification_ability /
    remove_qualification_ability (were add_hidden_property / remove_hidden_property); the item form table
    qualification_abilities (text, level 1..100; the tab column is gone).
  - A level acts once the qualification of that level is bought for THIS item: buy_item_qualification(iid, to_level)
    pays 50 a level (to_level 0 = up to the top at once, 50 x N as before); refused above the top
    (qualification_above_top) and at or below the level bought. The Training tab rows show "level of top" and buy the
    NEXT level.
  - The text is ALWAYS shown (no "???"): the items view gives (id, text, active, level) and the Inventory tab hover
    lists every ability, an inactive one in the muted colour with "нужна квалификация N" (or "не в слоте" when the
    level is bought but the item is not worn / held).
  - An ability acts ONLY while the item is in a slot (worn or held; not at the base) and independently of the item's
    activation tabs (on top of the acting tab; a magic item's own effects and its abilities act independently).
  - Old files load: a stored HiddenProperty / hidden_properties is READ as a qualification ability of its level
    (character_io READ_AS / READ_FIELDS: hid -> aid, min_qualification -> level, the tab dropped); nothing is
    converted or written back.
  - RULES/gear.md "Qualification" (owner decision 3 text + tests), RULES/training.md (Qualification,
    buy_item_qualification); the package 25 texts moved word for word to ARCH/rules_archive.md ("Moved in package 43
    P4", 4 passages); ARCH/mechanisms.md "Qualification abilities" rewritten (the P1 text archived); ARCH/classes.md
    pointer; view contract, RULES index, review pack, TRANSLATION_TODO.md regenerated.
  - Shot: tests/ui_shots/tab_training_dark.png (the Training tab qualification column now "level of top"); the
    Inventory change is a hover only (no shot).
- P5 (docs and report): decision D43 (the mechanisms reference and the rules archive; decision 3 linked);
  ARCH/decision_log.md (Q169 closed by decision 3, Q109 superseded); Q169 moved word for word to
  ARCH/questions_archive.md "Moved in package 43"; OPEN_QUESTIONS Q326-Q329; ARCH/history.md; ROADMAP.md (package 43
  line, the cleanup suggestions not done); STATUS.md; TRANSLATION_TODO.md and the view contract regenerated (no change
  after P4); this report: the size table (final), the grouped "as is" list (174 open), the code cleanup table.

## Tests and breaks
- P1: run_all: suites 142, passed 142, failed 0 (new suite storage/test_doc_links.py, 6 cases). break_check: no
  entry (docs only; the doc link check gets its break in P2, when RULES link to the reference). The UI suites
  regenerate the shots tests/ui_shots/journal_* and settings_* on every run (no visible change; committed as in
  earlier packages).
- P2: run_all: suites 142, passed 142, failed 0 (run twice: the link lines were shortened after the first run). break_check p43-doc: entries 2, caught 2, missed 0 (new: a heading
  renamed -> the RULES link breaks; a template line removed -> caught).
- P3: run_all: suites 143, passed 143, failed 0. New suite model/test_pkg43c.py (3 cases: the shipped table 12 words, Master = 12;
  the user file on top: Master 13 + one word; catalog_add without levels reads the same function). break_check p43:
  entries 4, caught 4, missed 0 (new p43-levels-user, p43-levels-take). No existing break targeted the changed lines
  (checked by text); the entries of the changed modules: break_check p42-take p39-add p42-ui-take p24 p22-dmg: entries 27, caught 27, missed 0.
- P4: run_all: suites 145, passed 143, failed 2 (ui/test_shell: tab_logic imported wp.model -> the rows now come from
  the items view; test_rule_literals: the row index 3 -> unpacked) -> run again: suites 145, passed 145, failed 0.
  New suites model/test_pkg43d.py (12 cases: qualification 0 -> nothing, texts shown, both inactive, top 2;
  1 -> +1 attack only, 950; 2 -> both, 900; put away -> nothing; the UI lines "not in a slot" / "needs
  qualification 2"; the magic ring: (AC 10, attack 0), (10, 1), (11, 1), (11, 0); undo 950 / 1 -> 1000 / 0; refusals
  above the top / twice / no qualification; the rest at once 900; an old file with hidden properties -> abilities of
  levels 1, 2, AC 11 without activation; save / load; the form table level 2, level 0 refused), ui/test_p43d.py (1:
  the Training tab buys level 1, the hover shows both texts, level 2 muted). Updated to decision 3:
  model/test_pkg25 D (q-locked: texts shown, inactive; q-unlocked: to_level 2 = 100 as before; q-tab: acts off and
  on, 12 / 12), test_pkg42a "hidden" (the form row), storage/test_ui_logic35c r-qualification (top 3, level 0),
  ui/test_tabs35 t-training (two clicks: 300 -> 250 -> 200, "0 of 2" -> "2 of 2"), tests/review5/common.py (the new
  field). break_check p43-qual + every entry of the changed modules: entries 52, caught 52, missed 0; 7 new
  entries (p43-qual-worn, -text, -step, -top, -read, -hover, -next); retargeted because the code they break changed:
  p25-hidden-lock, p25-hidden-tab (now: the abilities act whether activated or not), p25-qual-level,
  p35-tab-qualify, p35-qualification-rows.
- P5: docs only; see "Final".
- Final (the whole package): run_all: suites 145, passed 145, failed 0. break_check (full run, once at the end,
  Q314): entries 712, caught 712, missed 0.

## Changes to old rules
- P1: none (a new ARCH file; CLAUDE.md one row).
- P2: no rule changed (owner consent: same meaning). RULES text reorganised: superseded sentences moved to
  ARCH/rules_archive.md with pointers (races.md, training.md), mechanism bullets moved to the reference (catalog.md,
  buffs.md), link lines added; D3 marked X (superseded by D20, as decisions.md line 8 said).
- P3: none (code only; the numbers are unchanged).
- P4 (owner decision 3, consent: the package text): RULES/gear.md "Qualification": hidden properties -> qualification
  abilities with levels, text always shown, inactive levels marked, only in a slot, independent of the magic tabs;
  RULES/training.md: 50 per level step, the to_level parameter (the package 25 D "???" and "tab" rule and the package
  15 line archived). Q109 / Q169 (package 25) superseded by decision 3. Model: Item.hidden_properties ->
  qualification_abilities, new Item.qualification_bought, record HiddenProperty -> QualificationAbility (old files
  read as the new record); commands renamed; reasons bad_tab, qualification_negative -> qualification_level_low,
  new qualification_above_top.
- P5: none (D43 is a docs decision; Q169 closed by owner decision 3 of P4).

## Assumptions
- P1: Q326 (which mechanisms are sections, the template order, the anchors = GitHub-style heading slugs; "notes" =
  the "!" layout notes and the narrative notebook).
- P2: Q327 (what counts as retired / superseded / duplicated; the start-reading set measured = CLAUDE.md, STATUS.md,
  GOTCHAS.md, RULES/index.md, ARCH/decisions.md; the "as is" groups and their topics).
- P3: Q328 (what is "small and safe"; dead = no caller in wp/, the tests and the tools; the legacy reads stay (D1:
  old files load)).
- P4: Q329 (50 per level step; the default still buys the top at once; the Training tab buys the next level;
  "in a slot" = worn or held; the top = max(N, ability levels); level >= 1; the inactive texts; hover only; the old
  tab dropped).
- P5: none new.

## Open questions (ids)
- P1: new Q326.
- P2: new Q327; the 175 "as is" assumptions stay open (listed by topic below).
- P3: new Q328.
- P4: new Q329; Q169 (a hidden property's tab) is superseded by owner decision 3 (the tab is gone; closed in P5,
  moved to ARCH/questions_archive.md).
- P5: closed Q169 (owner decision 3; moved to ARCH/questions_archive.md); new in the package: Q326, Q327, Q328, Q329.

### Sizes before / after (measured at the START of package 43 and after P5)

| file | bytes before | bytes after | lines before | lines after |
|---|---|---|---|---|
| CLAUDE.md | 6758 | 7138 | 87 | 89 |
| STATUS.md | 2967 | 2294 | 40 | 32 |
| GOTCHAS.md | 2554 | 2554 | 27 | 27 |
| RULES/ac_zones.md | 4966 | 5019 | 74 | 75 |
| RULES/buffs.md | 21348 | 21423 | 251 | 254 |
| RULES/catalog.md | 12498 | 11638 | 142 | 135 |
| RULES/classes_magic.md | 4516 | 4516 | 59 | 59 |
| RULES/combat.md | 20043 | 20043 | 228 | 228 |
| RULES/crafting.md | 1125 | 1125 | 17 | 17 |
| RULES/defense.md | 6269 | 6269 | 82 | 82 |
| RULES/defense_layers.md | 4397 | 4438 | 53 | 54 |
| RULES/doll.md | 2686 | 2686 | 32 | 32 |
| RULES/gear.md | 19195 | 20788 | 223 | 239 |
| RULES/index.md | 12068 | 12070 | 83 | 83 |
| RULES/injuries.md | 3648 | 3697 | 43 | 44 |
| RULES/narrative.md | 7320 | 7320 | 91 | 91 |
| RULES/progression.md | 5324 | 5324 | 59 | 59 |
| RULES/races.md | 7776 | 7722 | 99 | 98 |
| RULES/resources.md | 19220 | 19351 | 224 | 227 |
| RULES/rest.md | 6490 | 6526 | 80 | 81 |
| RULES/skills.md | 3583 | 3583 | 43 | 43 |
| RULES/skills_list.md | 16710 | 16710 | 71 | 71 |
| RULES/spells.md | 1293 | 1293 | 16 | 16 |
| RULES/stats.md | 783 | 783 | 10 | 10 |
| RULES/training.md | 17933 | 18073 | 193 | 195 |
| RULES/weapons.md | 9006 | 9006 | 105 | 105 |
| ARCH/ac_variants.md | 1362 | 187 | 14 | 3 |
| ARCH/app_layer.md | 5328 | 5328 | 55 | 55 |
| ARCH/classes.md | 1509 | 1515 | 16 | 16 |
| ARCH/constants.md | 2158 | 2215 | 29 | 30 |
| ARCH/decision_log.md | 16220 | 16642 | 76 | 77 |
| ARCH/decisions.md | 18013 | 18591 | 47 | 48 |
| ARCH/doll_hands.md | 1301 | 1380 | 14 | 15 |
| ARCH/history.md | 14227 | 14948 | 118 | 119 |
| ARCH/i18n.md | 1612 | 1612 | 18 | 18 |
| ARCH/mechanisms.md | 0 | 32937 | 0 | 419 |
| ARCH/panels.md | 2736 | 2736 | 32 | 32 |
| ARCH/questions_archive.md | 5310 | 5553 | 27 | 30 |
| ARCH/rule_audit.md | 3400 | 3400 | 37 | 37 |
| ARCH/rules_archive.md | 0 | 9499 | 0 | 139 |
| ARCH/settings.md | 4858 | 4858 | 63 | 63 |
| ARCH/surfaces.md | 12085 | 12085 | 130 | 130 |
| ARCH/themes.md | 2991 | 2991 | 29 | 29 |
| ARCH/ui_gaps.md | 13948 | 13948 | 77 | 77 |
| ARCH/view_contract.md | 42913 | 43036 | 930 | 930 |
| OPEN_QUESTIONS.md | 54923 | 57308 | 192 | 195 |
| UI_WISHES.md | 16626 | 16626 | 219 | 219 |
| ROADMAP.md | 11726 | 12334 | 138 | 144 |
| total | 453722 | 501118 | | |

Start-reading set (CLAUDE.md + STATUS.md + GOTCHAS.md + RULES/index.md + ARCH/decisions.md): 42360 bytes before, 42647 bytes after (STATUS.md "Where things are" -> two lines; CLAUDE.md +2 rows; decisions.md + D43). The search for a mechanism through several RULES / ARCH files is now ONE section of ARCH/mechanisms.md (about 1.3 KB of 33 KB; read by heading, never whole). The total grows by the two new files (mechanisms.md, rules_archive.md): the archive is read only by origin, the reference only by section.

### As is assumptions by topic (not closed; for a bulk confirmation by the owner)

| topic | count | ids |
|---|---|---|
| Combat, damage, pain, resources, tick (the numbers of a hit and of a round) | 22 | Q23, Q98, Q99, Q116, Q119, Q120, Q121, Q126, Q127, Q128, Q129, Q153, Q161, Q185, Q186, Q239, Q262, Q266, Q267, Q279, Q281, Q286 |
| Effects, formulas, conditions, situational, held by, triggers | 14 | Q100, Q117, Q118, Q230, Q259, Q260, Q261, Q263, Q264, Q265, Q275, Q278, Q292, Q300 |
| Charges, usage, rerolls | 5 | Q96, Q282, Q284, Q285, Q296 |
| Training, progression, experience, class v0 | 13 | Q106, Q112, Q114, Q167, Q168, Q172, Q173, Q175, Q187, Q225, Q226, Q277, Q288 |
| Items, hands, doll, AC cells | 9 | Q123, Q135, Q160, Q162, Q163, Q164, Q165, Q233, Q243 (Q169 closed in P5 by decision 3) |
| Narrative, drives, notebook, comfort | 7 | Q124, Q191, Q192, Q193, Q194, Q195, Q293 |
| Races and race abilities | 8 | Q206, Q268, Q269, Q270, Q273, Q291, Q295, Q308 |
| Catalogs, packs, Buy / Add | 13 | Q131, Q132, Q134, Q136, Q152, Q302, Q304, Q306, Q310, Q311, Q312, Q318, Q324 |
| Spells | 3 | Q170, Q178, Q325 |
| Journal, undo, files, sources, editor mode, forms | 16 | Q101, Q171, Q181, Q182, Q183, Q184, Q190, Q218, Q228, Q231, Q241, Q247, Q248, Q316, Q319, Q322 |
| Settings, layout, themes, the Classic UI (display only, no game number) | 64 | Q137, Q138, Q139, Q140, Q141, Q142, Q143, Q144, Q146, Q148, Q149, Q166, Q174, Q176, Q177, Q179, Q180, Q189, Q196, Q199, Q200, Q201, Q202, Q203, Q204, Q205, Q207, Q208, Q209, Q210, Q211, Q212, Q213, Q214, Q215, Q217, Q219, Q220, Q221, Q222, Q223, Q227, Q232, Q234, Q235, Q236, Q237, Q238, Q240, Q242, Q244, Q246, Q249, Q250, Q251, Q252, Q253, Q254, Q255, Q256, Q257, Q258, Q297, Q298 |

Total: 174 open entries with the recommendation "as is" (175 counted in P2 by that column; Q169 closed in P5 by owner decision 3). New in package 43, also "as is": Q326-Q329.

### Code cleanup table (P3)
| # | kind | where | what | done / suggestion |
|---|---|---|---|---|
| 1 | dead code | wp/core/ac_zones.py `cell_ac` | the package 23 one-shield API; no caller since package 24 (cell_variants) | removed |
| 2 | dead code | wp/core/damage.py `reduce_hit` | whole-hit sum of steps 1-2; take_damage reduces per part | removed |
| 3 | dead code | wp/model/derived_view.py `ability_max` | no caller (stats_view computes the max) | removed |
| 4 | data read in two ways | weapon qualification levels (weapons catalog meta): ui_data.take_params, weapons_catalog.load_default, catalog_take_cmds._levels (shipped only) | fixed: one reader weapons_catalog.qualification_levels (P3) |
| 5 | duplicated logic | "worn or held": `it.equipped or it.in_hands` in model/blocks.py, container_view.py, attack_view.py; derived_view `_equipped` + `_in_hands` | one items.worn(it) for all (P4 adds it in items.py for the qualification abilities); 4 modules: not done here |
| 6 | duplicated logic | refill by a recharge rule: usage.recharge, rerolls.refill / reroll_view.refill, pool_cmds.restore_by, the status charges in core/rest | one table rule -> refill used by the rests and the combat events; several modules, rests heavily tested: not small |
| 7 | duplicated logic | refill of actions / reactions: action_cmds.refill, reaction_cmds.refill (one line each, same shape) | leave: a shared helper would not be shorter |
| 8 | legacy read | storage/character_io.py DROPPED fields (mana_level, size_mod, size_cmb, cost_resource, ...) | keep (D1: old files load, unknown fields dropped); remove when the owner says the old files are gone |
| 9 | legacy read | character_io `_skipped`: item-bound maneuver records (packages 9-11), by-name item charges (package 14) | keep, as 8 |
| 10 | legacy read | character_io.loads: injuries saved before package 12 get ids (Q70) | keep, as 8 |
| 11 | legacy read | model/races.py, commands/race_cmds.py: the race snapshot race_id / race_info of characters saved before package 40 | keep, as 8 |
| 12 | legacy read | Item.hidden_properties / HiddenProperty (package 25) | P4: read as qualification abilities (read compatibility in character_io) |
| 13 | module > 450 lines | wp/model/derived_view.py 476 (480 before P3) | move the item part (item_effects, ItemView, the items view) to model/item_view.py before the next change there |
| 14 | module > 450 lines | wp/app/session.py 462 | move the catalog / theme command routing to app/session_catalog.py |
| 15 | module > 450 lines (test) | Wp_claude/tests/test_rules_baseline.py 929 | the legacy baseline, run apart: leave |

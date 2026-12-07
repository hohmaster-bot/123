# Package 50 report: the player walkthrough, the catalog sweep, sources by design, the gap hunt

## Done
- Part 0: the owner scenario word for word: Wp_claude/tests/PLAYER_WALKTHROUGH.md; Q375 closed (decision_log,
  questions_archive); D-SRC / D-SRC2 word for word in RULES/catalog.md "Sources by design" and CLAUDE.md.
- Part 1: Wp_claude/tests/WALKTHROUGH_50.md by the driver Wp_claude/tests/walkthrough/run_walkthrough.py (sections
  0-10 except 8a, every step through menus, buttons, fields and hovers of the real window; WORKAROUND marks a step
  the window cannot reach); screenshots tests/ui_shots/wt_*.png.
- Part 2: Wp_claude/tests/CATALOG_SWEEP_50.md by catalog_sweep.py + sweep_kit.py (the demo character in a temp
  folder, never Klementin; every kind, entry and pack: Add / Buy, the tab, Sources, actives, Remove in the editor
  mode, the state compared).
- Part 3: Wp_claude/tests/SOURCES_50.md by sources_check.py (a copy of Klementin opened in the window; every number
  with Sources clicked, each contribution classified; the class ability data read against D-SRC2; the tower line).
- Part 4: Wp_claude/tests/GAPS_50.md (Russian summary on top; 50 rows in 7 groups; the view check of
  view_contract.md against wp/ui; proposed packages P51-P54 in ROADMAP Phase 5 item 12).
- Part 5: the small fixes below; STATUS, ROADMAP, history, OPEN_QUESTIONS updated.

## Walkthrough (OK / failed)
- 77 steps: works 56, partly 5, does not work / not reachable 16; driver errors 0.
- G1-G6 all CONFIRMED with proof: G1 sheet form without BAB / saves / caster / class mana (WT 1.9); G2 no level 1 HP
  roll (1.10); G3 no ability choice (1.8); G4 no cast, no cantrip cast (4.4, 4.5); G5 the Class tab is a placeholder
  (3.1-class, 5.1); G6 the training catalog has only Тренировка маны, Грамотность has no owner text (1.11a, Q356).
- Other failed steps: 1.1 no New character; 1.11f / 1.11h the professionalism spell costs 13 (1.11 ends with 2, not
  0); 1.14 magic_art +5 (owner +6, from 1.11h); 2.4 the window-made file differs from the test file (the same
  cause); 4.2 spell hover without numbers; 6.2 bleeding 1d4 cannot be set; 7.4 the base cannot be reached; partly:
  2.2 close asks nothing, 3.2 no parameter hovers, 4.1 no book discount, 6.3 one weapon button, 10.3 no injury heal.

## Catalog sweep (OK / failed)
- 763 presses: ok 301, grey with a reason 315, problems 144 (grouped in the file; the causes read by hand).
- Main problems: catalog skills cannot be removed (45); Sources of load / CMB / race abilities / classes do not name
  the record; classes and race / professionalism packs cannot be undone; trigger notes of packs shown nowhere;
  English-only sample names. The saved file after the sweep equals the file before: yes.

## Sources check (OK / findings)
- 35 rows: 12 findings (the class mana +2 stored in the sheet without a record; 7 skills, base slots,
  professionalism without Sources; the tower line not shown; comfort opens no Sources), the rest OK. Class data: 2
  findings (Магия в доспехах, Отбросить материалы: Q381), the tower and Нестабильная энергия OK by D-SRC2.
- Fixed in this package: the click on Комфорт raised an exception; effect rows showed the raw "source." prefix.

## Gaps by group (counts)
- Blockers 7, Broken 9, Missing UI 12, Sources not by design 5, Missing feature 3, Texts and hints 11, Docs out of
  date 3 (50 rows).

## Fixed
- GP10 the click on Комфорт no longer raises (wp/ui/resources_block.py: a number without a sources view opens nothing).
- GP11 the editor Add of an empty table is enabled (Добавить драйв with no drives; wp/ui/tab_pages.py).
- GP12 a taken training is listed even when locked, and the Training tab Remove follows the catalog list
  (wp/ui/tab_training.py).
- GP16 switching a chosen rule set: the catalog Add is grey outside the editor mode with the reason
  (wp/app/ui_data.py catalog_offer, the same check as the Session).
- GP60 / GP69b "reason.rule_refused" and "reason.invalid_value" in Russian; GP68 an injury at OT 0 gives
  "мало ОТ: нужно 2, есть 0" (reason not_enough_ot, wp/commands/resource_cmds.py).
- GP61 form choices by locale text (choice.size.*, choice.tier.*); GP63 the Skills tab shows the skill names and tiers
  in Russian (skill.<id>, tier.<tier>; a family skill "<name>: <sub>"); GP64 Sources rows without "source." and the
  training row by its name; GP66 the first-run hint text; GP67 the grey Buy hover names the entry name.
- GP70 / GP71 STATUS "Known gaps" and ROADMAP "Next" brought up to date.
- Re-run after the fixes: walkthrough 10.1 (drive added), 10.3 (the reason in Russian), 1.14 (skills by id); the
  sweep (mechanics 3 / 3 ok, the training removed); the sources check (no exception, no "source.").

## Tests and breaks
- `python Wp_claude/tests/run_all.py`: suites 166, passed 166, failed 0 (new: tests/ui/test_p50.py, 6 cases; updated:
  tests/ui/test_p39b.py "take" expects the entry name in the no-price hover).
- break_check NOT full (no new engine mechanics: UI, texts, one refusal reason): the entries whose file was changed
  (62, by file match) + the new tests/breaks/pkg50.py (9): 71 entries, all caught. p37-show-locked retargeted to the
  moved line (`if ok or show or units]`).
- The new p50 entries: p50-comfort-click, p50-editor-add-empty, p50-training-taken, p50-training-remove,
  p50-mechanics-grey, p50-skill-name, p50-form-choice, p50-source-prefix, p50-injury-reason.

## Changes to old rules
- RULES/catalog.md: the new section "Sources by design" (D-SRC, D-SRC2 word for word, the package text is the
  consent). No other RULES change.

## Assumptions
- The catalog sweep runs on the demo character (the only test character besides Klementin); classes and packs on a
  character without a class made by factory.new_character() (WORKAROUND: no New character in the menu).
- Buy: the training paid is not given back by Remove (not counted as a difference). Mechanics: "Remove" = Add the
  start rule set again in the editor mode.
- The class data D-SRC2 check is a heuristic; only the rows read by hand carry OK / FINDING.
- "reason.rule_refused" got only its Russian text; its own reason codes for "not enough training" are left for P53
  (5 tests name rule_refused).

## Open questions (ids)
- Q376 New character, Q377 learn-spell sources and the book discount, Q378 dice ticks, Q379 close asks, Q380 class
  numbers from the class (D-SRC) against the sheet editor, Q381 two class data texts. Still open: Q366-Q374.

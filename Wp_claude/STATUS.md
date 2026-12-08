# Status (update at the end of every package; at most 40 lines; the short form is the "Now" block of CLAUDE.md)

Branch: `Rework`. Phase: 5 (UI) Classic steps 1-8 DONE; races, classes (3) DONE; Lite not started.
Last finished package: 54 (magic: the class level tables of the max circle and the class mana, Магия класса /
Свой класс on the Class tab, max circle = a sheet number (Q366 wired), a short cast is refused again, 9 metamagic
feats + the Метамагия row button, mana casters without the armor failure chance, Buy / Add asks the circle, spell damage).
Last report: `Wp_claude/tests/PACKAGE54_REPORT.md`. Walkthrough re-run: `Wp_claude/tests/WALKTHROUGH_51.md`.

## Tests (last run in package 54)
- `python Wp_claude/tests/run_all.py`: suites 174, passed 174 (package 54).
- `python Wp_claude/tests/break_check.py` FULL run (package 54 changes the cast, the armor failure, the class mana): entries 938, caught 931 + the 7 moved entries fixed, rerun and caught.
- UI suites tests/ui/*.py run headless inside run_all; screenshots tests/ui_shots/. Discovery drivers (not in
  run_all): tests/walkthrough/ run_walkthrough.py, catalog_sweep.py, sources_check.py.
- Legacy baseline (separate): 105 examples, 69 pass, 17 fail, 19 not built (BASELINE_REPORT.md).

## Open questions (OPEN_QUESTIONS.md; closed ones word for word: ARCH/questions_archive.md)
- Open: 17 entries (Q368-Q374 package 49; package 52: Q384 Разгрузка, Q385 the qualification price, Q386-Q388;
  package 54: Q393-Q396 assumptions (table of a class without one, metamagic effects, metamagic cantrip, school
  numbers), Q397 the Колдун caster level). Closed in package 54: Q366, Q367, Q389-Q392. Russian texts: TRANSLATION_TODO.md.

## Next (ROADMAP.md, Phase 5 item 12)
1. The owner: Q368-Q397. 2. Russian spell texts (the Russian package). 3. P53 combat and tab details, P54 Sources and hovers (the base slots Sources)
   (Wp_claude/tests/GAPS_50.md); the classes Рейнджер, Скаут, Механик.

## Known gaps (the full list: Wp_claude/tests/GAPS_50.md, the P51 rows closed)
- The training catalog has only Тренировка маны (G6, Q356); the race "+2 to a stat"
  entries (Q382); no combat tab spell list (casting is on the Spells tab).
- Missing UI: pressure, injury heal, skills Remove / Sources, attack list; the doll picture (the doll is a list). Not built: summons
  windows, multiclass, PDF export; on purpose: money, session start / end; XP is a log.

## Where things are
- Principles: DESIGN.md. Every engine mechanism: ARCH/mechanisms.md (by section). Old material: Wp_claude/archive/.
- Plan: ROADMAP.md. Finished packages: ARCH/history.md. Closed questions: ARCH/decision_log.md.
- Window shell: ARCH/surfaces.md (D32, D33), wp/ui, run_wp.py. Session, undo, journal: ARCH/app_layer.md (D25, D29);
  views: ARCH/view_contract.md (generated). Prompt template: Wp_claude/PROMPT_TEMPLATE.md.

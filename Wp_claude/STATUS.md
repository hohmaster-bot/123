# Status (update at the end of every package; at most 40 lines; the short form is the "Now" block of CLAUDE.md)

Branch: `Rework`. Phase: 5 (UI) Classic steps 1-8 DONE; races, classes (3) DONE; Lite not started.
Last finished package: 55 (the item qualification level + "Квалификация +1" (Q385), every training purchase of
RULES/training.md in the catalog (GP07), the feat Грамотность, no class mana without a table (Q393 changed), metamagic
cost tests (Q395), Дождь магии asks the vulnerabilities, fast healing / regeneration at zero initiative (Q398)).
Last report: `Wp_claude/tests/PACKAGE55_REPORT.md`. Walkthrough re-run: `Wp_claude/tests/WALKTHROUGH_51.md`.

## Tests (last run in package 55)
- `python Wp_claude/tests/run_all.py`: suites 176, passed 176 (package 55).
- `python Wp_claude/tests/break_check.py` FULL run (package 55 changes the tick, the class mana, the catalog purchase path): entries 956, caught 929 + 27 rerun and caught (22 a stale test copy, 5 moved patterns updated).
- UI suites tests/ui/*.py run headless inside run_all; screenshots tests/ui_shots/. Discovery drivers (not in
  run_all): tests/walkthrough/ run_walkthrough.py, catalog_sweep.py, sources_check.py.
- Legacy baseline (separate): 105 examples, 69 pass, 17 fail, 19 not built (BASELINE_REPORT.md).

## Open questions (OPEN_QUESTIONS.md; closed ones word for word: ARCH/questions_archive.md)
- Open: 14 entries (Q368-Q374 package 49; package 54: Q394 metamagic effects, Q396 school numbers, Q397 the Колдун
  caster level; package 55: Q398 heal order, Q399 "новая черта 200+", Q400 Дождь магии per target, Q401 Грамотность).
  Closed in package 55: Q384-Q388, Q393, Q395. Russian texts: TRANSLATION_TODO.md.

## Next (ROADMAP.md, Phase 5 item 12)
1. The owner: Q368-Q401. 2. Russian spell texts (the Russian package). 3. P53 combat and tab details, P54 Sources and hovers (the base slots Sources)
   (Wp_claude/tests/GAPS_50.md); the classes Рейнджер, Скаут, Механик.

## Known gaps (the full list: Wp_claude/tests/GAPS_50.md, the P51 rows closed)
- The race "+2 to a stat"
  entries (Q382); no combat tab spell list (casting is on the Spells tab).
- Missing UI: pressure, injury heal, skills Remove / Sources, attack list; the doll picture (the doll is a list). Not built: summons
  windows, multiclass, PDF export; on purpose: money, session start / end; XP is a log.

## Where things are
- Principles: DESIGN.md. Every engine mechanism: ARCH/mechanisms.md (by section). Old material: Wp_claude/archive/.
- Plan: ROADMAP.md. Finished packages: ARCH/history.md. Closed questions: ARCH/decision_log.md.
- Window shell: ARCH/surfaces.md (D32, D33), wp/ui, run_wp.py. Session, undo, journal: ARCH/app_layer.md (D25, D29);
  views: ARCH/view_contract.md (generated). Prompt template: Wp_claude/PROMPT_TEMPLATE.md.

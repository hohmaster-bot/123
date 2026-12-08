# Status (update at the end of every package; at most 40 lines; the short form is the "Now" block of CLAUDE.md)

Branch: `Rework`. Phase: 5 (UI) Classic steps 1-8 DONE; races, classes (3) DONE; Lite not started.
Last finished package: 51 (character creation in the window: New character, the class card, the level HP roll, the
choice window; Cast / Cantrip with the hover numbers; the free professionalism spell; autosave on / off; the status
dice; DESIGN.md; the docs diet and CLAUDE.md as the one start file).
Last report: `Wp_claude/tests/PACKAGE51_REPORT.md`. Walkthrough re-run: `Wp_claude/tests/WALKTHROUGH_51.md`.

## Tests (last run in package 51)
- `python Wp_claude/tests/run_all.py`: suites 168, passed 168, failed 0 (re-run after the docs moves: the same)
- `python Wp_claude/tests/break_check.py` (FULL: package 51 changed engine mechanics): 902 entries,
  900 caught + 2 retargeted (lines moved by package 51) and caught: Final 902 / 902.
- UI suites tests/ui/*.py run headless inside run_all; screenshots tests/ui_shots/. Discovery drivers (not in
  run_all): tests/walkthrough/ run_walkthrough.py, catalog_sweep.py, sources_check.py.
- Legacy baseline (separate): 105 examples, 69 pass, 17 fail, 19 not built (BASELINE_REPORT.md).

## Open questions (OPEN_QUESTIONS.md; closed ones word for word: ARCH/questions_archive.md)
- Open: 12 entries (Q366-Q374 package 49; Q377 the book discount; Q382 which race entries ask "+2 to a stat";
  Q383 the reading of Magiya v dospekhah). Russian texts: TRANSLATION_TODO.md.

## Next (ROADMAP.md, Phase 5 item 12)
1. The owner: Q366-Q383. 2. P52 the Class tab (G5, tower, base), P53 combat and tab details, P54 Sources and hovers
   (Wp_claude/tests/GAPS_50.md); the classes Рейнджер, Скаут, Механик.

## Known gaps (the full list: Wp_claude/tests/GAPS_50.md, the P51 rows closed)
- Class tab placeholder (G5); the training catalog has only Тренировка маны (G6, Q356); the race "+2 to a stat"
  entries (Q382); no combat tab spell list (casting is on the Spells tab).
- Missing UI: pressure, injury heal, add item, the base, skills Remove / Sources, attack list. Not built: summons
  windows, multiclass, PDF export; on purpose: money, session start / end; XP is a log.

## Where things are
- Principles: DESIGN.md. Every engine mechanism: ARCH/mechanisms.md (by section). Old material: Wp_claude/archive/.
- Plan: ROADMAP.md. Finished packages: ARCH/history.md. Closed questions: ARCH/decision_log.md.
- Window shell: ARCH/surfaces.md (D32, D33), wp/ui, run_wp.py. Session, undo, journal: ARCH/app_layer.md (D25, D29);
  views: ARCH/view_contract.md (generated). Prompt template: Wp_claude/PROMPT_TEMPLATE.md.

# Status (update at the end of every package; at most 40 lines)

Branch: `Rework`. Phase: 5 (UI) Classic steps 1-8 DONE; races DONE (packages 36, 37); Lite not started.
Last finished package: 45 (the owner answers Q330 / Q105 / Q309 and 11 more, archived; the class catalog D-C1 / D-C2:
Koldun, Volshebnik, Otstupnik abilities of levels 1-6 as catalog entries, class level packs, choice group warnings,
counters, gain / transfer of pools). Last report: `Wp_claude/tests/PACKAGE45_REPORT.md`.

## Tests (last run in package 45)
- `python Wp_claude/tests/run_all.py`: suites 154, passed 154, failed 0.
- `python Wp_claude/tests/break_check.py`: entries 777, caught 777, missed 0 (10 retargeted, rerun by id).
- UI suites tests/ui/*.py run headless inside run_all (skipped without PySide6); screenshots tests/ui_shots/.
- Legacy baseline (separate): 105 examples, 69 pass, 17 fail, 19 not built (BASELINE_REPORT.md).

## Open questions (OPEN_QUESTIONS.md; closed / bulk-confirmed ones word for word: ARCH/questions_archive.md)
- Waiting for the owner: the overlay spike test; nothing blocking. Russian texts to fill: Wp_claude/TRANSLATION_TODO.md.
- Open: 12 entries (Q333, Q334 of package 45 P1; Q335-Q344 the class catalog assumptions). The bulk-confirmed and
  closed ones are in the archive (not read in normal work; by id on request).

## Next (ROADMAP.md)
1. The owner: Q333-Q344 (package 45 assumptions); the class texts Reindzher, Skaut, Mekhanik.
2. Then a class tab (view class) in Classic, Lite, weapon groups (owner); future: the spell database.

## Known gaps (rule exists, no code)
- Stored-only weapon picks are flags without mechanics (package 25 E). Multiclass, reverting an arbitrary journal
  line, PDF export (Qt, UI phase) are not built.
- Not built on purpose: money, start / end of session (narrative, owner package 17). XP is a log (package 26).

## Where things are
- Every engine mechanism (data, commands, views, numbers, tests): ARCH/mechanisms.md (D43). Retired text:
  ARCH/rules_archive.md. Plan: ROADMAP.md. Finished packages: ARCH/history.md. Closed questions: ARCH/decision_log.md.
- Window shell: ARCH/surfaces.md (D32, D33), wp/ui, run_wp.py. Session, undo, journal: ARCH/app_layer.md (D25, D29);
  views: ARCH/view_contract.md (generated). Prompt template: Wp_claude/PROMPT_TEMPLATE.md.

# Status (update at the end of every package; at most 40 lines)

Branch: `Rework`. Phase: 5 (UI) Classic steps 1-8 DONE; races DONE (packages 36, 37); Lite not started.
Last finished package: 43 (cleanup, D43: the mechanisms reference ARCH/mechanisms.md, the rules archive
ARCH/rules_archive.md, the "as is" list grouped, the code cleanup table; weapon qualification abilities by level,
owner decision 3). Last report: `Wp_claude/tests/PACKAGE43_REPORT.md`.

## Tests (last run in package 43)
- `python Wp_claude/tests/run_all.py`: suites 145, passed 145, failed 0.
- `python Wp_claude/tests/break_check.py`: entries 712, caught 712, missed 0.
- UI suites tests/ui/*.py run headless inside run_all (skipped without PySide6); screenshots tests/ui_shots/.
- Legacy baseline (separate): 105 examples, 69 pass, 17 fail, 19 not built (BASELINE_REPORT.md).

## Open questions (OPEN_QUESTIONS.md; closed ones word for word: ARCH/questions_archive.md)
- Waiting for the owner: the overlay spike test; nothing blocking. Russian texts to fill: Wp_claude/TRANSLATION_TODO.md.
- Assumptions to confirm: every "assumption" entry (Q23 ... Q329); the "as is" ones grouped by topic in
  PACKAGE43_REPORT.md for a bulk confirmation; new in package 43: Q326-Q329 (Q169 closed by decision 3).

## Next (ROADMAP.md)
1. The owner: the grouped "as is" list (PACKAGE43_REPORT.md); Q326-Q329; shot tab_training_dark.png.
2. Then classes / class level packs, Lite, weapon groups (owner); future: status dice (D41), the spell database.

## Known gaps (rule exists, no code)
- Stored-only weapon picks are flags without mechanics (package 25 E). Multiclass, reverting an arbitrary journal
  line, PDF export (Qt, UI phase) are not built.
- Not built on purpose: money, start / end of session (narrative, owner package 17). XP is a log (package 26).

## Where things are
- Every engine mechanism (data, commands, views, numbers, tests): ARCH/mechanisms.md (D43). Retired text:
  ARCH/rules_archive.md. Plan: ROADMAP.md. Finished packages: ARCH/history.md. Closed questions: ARCH/decision_log.md.
- Window shell: ARCH/surfaces.md (D32, D33), wp/ui, run_wp.py. Session, undo, journal: ARCH/app_layer.md (D25, D29);
  views: ARCH/view_contract.md (generated). Prompt template: Wp_claude/PROMPT_TEMPLATE.md.

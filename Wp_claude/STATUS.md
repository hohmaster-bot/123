# Status (update at the end of every package; at most 40 lines)

Branch: `Rework`. Phase: 5 (UI) Classic steps 1-8 DONE; races DONE (packages 36, 37); Lite not started.
Last finished package: 42 ("edit anything" finished, D42: list / table fields in forms, the skill form, the character
name, structured training purchases, weapons / armor / spells from the catalog, the Spells tab and field filters; the
dice rule D41). Last report: `Wp_claude/tests/PACKAGE42_REPORT.md`.

## Tests (last run in package 42)
- `python Wp_claude/tests/run_all.py`: suites 141, passed 141, failed 0.
- `python Wp_claude/tests/break_check.py`: entries 701, caught 701, missed 0.
- UI suites tests/ui/*.py run headless inside run_all (skipped without PySide6); screenshots tests/ui_shots/.
- Legacy baseline (separate): 105 examples, 69 pass, 17 fail, 19 not built (BASELINE_REPORT.md).

## Open questions (OPEN_QUESTIONS.md; closed ones word for word: ARCH/questions_archive.md)
- Waiting for the owner: the overlay spike test; nothing blocking. Russian texts to fill: Wp_claude/TRANSLATION_TODO.md.
- Assumptions to confirm: every "assumption" entry (Q23 ... Q325); new in package 42: Q321-Q325 (Q320 closed; Q304,
  Q316 narrowed).

## Next (ROADMAP.md)
1. The owner: shot tab_spells_dark.png; Q321-Q325; the table "cannot be edited in the UI yet" of PACKAGE42_REPORT.md.
2. Then Lite, classes / class level packs, weapon groups (owner); future: status dice (D41), the spell database.

## Known gaps (rule exists, no code)
- Stored-only weapon picks are flags without mechanics (package 25 E). Multiclass, reverting an arbitrary journal
  line, PDF export (Qt, UI phase) are not built.
- Not built on purpose: money, start / end of session (narrative, owner package 17). XP is a log (package 26).

## Where things are
- Every engine mechanism (data, commands, views, numbers, tests): ARCH/mechanisms.md (D43). Retired text:
  ARCH/rules_archive.md. Plan: ROADMAP.md. Finished packages: ARCH/history.md. Closed questions: ARCH/decision_log.md.
- Window shell: ARCH/surfaces.md (D32, D33), wp/ui, run_wp.py. Session, undo, journal: ARCH/app_layer.md (D25, D29);
  views: ARCH/view_contract.md (generated). Prompt template: Wp_claude/PROMPT_TEMPLATE.md.

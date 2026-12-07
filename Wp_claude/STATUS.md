# Status (update at the end of every package; at most 40 lines)

Branch: `Rework`. Phase: 5 (UI) Classic steps 1-8 DONE; races DONE (packages 36, 37); Lite not started.
Last finished package: 48 (class data fixes: the familiar skill effect, Клементин Кулинария +9, the Ранниаг long
rest restores the energy, the self-review of the 3 classes; ARCH/class_playbook.md + tools/class_check.py; the
summons core (RULES/summons.md, no windows) and the UI memo ARCH/summons_ui_memo.md).
Last report: `Wp_claude/tests/PACKAGE48_REPORT.md`.

## Tests (last run in package 48)
- `python Wp_claude/tests/run_all.py`: suites 162, passed 162, failed 0
- `python Wp_claude/tests/break_check.py`: entries 850, caught 850, missed 0 (Final: the full run at the end of the package: mechanics added).
- break_check mode (CLAUDE.md, owner 2026-12-07): FULL only when engine mechanics are added / changed, else the
  affected entries; the report says which.
- UI suites tests/ui/*.py run headless inside run_all (skipped without PySide6); screenshots tests/ui_shots/.
- Legacy baseline (separate): 105 examples, 69 pass, 17 fail, 19 not built (BASELINE_REPORT.md).

## Open questions (OPEN_QUESTIONS.md; closed / bulk-confirmed ones word for word: ARCH/questions_archive.md)
- Waiting for the owner: the overlay spike test; nothing blocking. Russian texts to fill: Wp_claude/TRANSLATION_TODO.md.
- Open: 12 entries (Q345-Q348 package 46; Q358-Q360 the class self-review; Q361-Q365 package 48 readings).

## Next (ROADMAP.md)
1. The owner: Q345-Q348, Q358-Q365; the class texts Рейнджер, Скаут, Механик (package 49 by ARCH/class_playbook.md).
2. Next: the summons windows (ARCH/summons_ui_memo.md), a class tab (view class), Lite, weapon groups (owner); the
   Ranniag pursuit counter (not built); future: the spell database.

## Known gaps (rule exists, no code)
- Stored-only weapon picks are flags without mechanics (package 25 E). Multiclass, reverting an arbitrary journal
  line, PDF export (Qt, UI phase) are not built.
- Not built on purpose: money, start / end of session (narrative, owner package 17). XP is a log (package 26).

## Where things are
- Every engine mechanism (data, commands, views, numbers, tests): ARCH/mechanisms.md (D43). Retired text:
  ARCH/rules_archive.md. Plan: ROADMAP.md. Finished packages: ARCH/history.md. Closed questions: ARCH/decision_log.md.
- Window shell: ARCH/surfaces.md (D32, D33), wp/ui, run_wp.py. Session, undo, journal: ARCH/app_layer.md (D25, D29);
  views: ARCH/view_contract.md (generated). Prompt template: Wp_claude/PROMPT_TEMPLATE.md.

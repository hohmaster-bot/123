# Status (update at the end of every package; at most 40 lines)

Branch: `Rework`. Phase: 5 (UI) Classic steps 1-8 DONE; races DONE (packages 36, 37); Lite not started.
Last finished package: 49 (owner decisions on the 3 built classes: class actives with a live hover D-C3, the field
mark kinds a / b / c, the tower bonuses as base buff items, Контроль поля, professionalism BY NUMBER packs; the logic
audit Wp_claude/tests/AUDIT_49.md: 37 OK, 11 fixed, 2 questions).
Last report: `Wp_claude/tests/PACKAGE49_REPORT.md`.

## Tests (last run in package 49)
- `python Wp_claude/tests/run_all.py`: suites 165, passed 165, failed 0
- `python Wp_claude/tests/break_check.py` (owner: NOT full in package 49): the touched entries 285, all caught after
  the fixes (report). Last full run: package 48, 850 / 850.
- break_check mode (CLAUDE.md, owner 2026-12-07): FULL only when engine mechanics are added / changed, else the
  affected entries; the report says which.
- UI suites tests/ui/*.py run headless inside run_all (skipped without PySide6); screenshots tests/ui_shots/.
- Legacy baseline (separate): 105 examples, 69 pass, 17 fail, 19 not built (BASELINE_REPORT.md).

## Open questions (OPEN_QUESTIONS.md; closed / bulk-confirmed ones word for word: ARCH/questions_archive.md)
- Waiting for the owner: the overlay spike test; nothing blocking. Russian texts to fill: Wp_claude/TRANSLATION_TODO.md.
- Open: 9 entries (Q366-Q372 package 49 readings; Q373, Q374 the audit).

## Next (ROADMAP.md)
1. The owner: Q366-Q374; the class texts Рейнджер, Скаут, Механик (next package, by ARCH/class_playbook.md).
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

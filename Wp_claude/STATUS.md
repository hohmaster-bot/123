# Status (update at the end of every package; at most 40 lines)

Branch: `Rework`. Phase: 5 (UI) Classic steps 1-8 DONE; races DONE (packages 36, 37); Lite not started.
Last finished package: 46 (owner answers on 45: the class options cut into single abilities + one pack per option,
no class skills / proficiency / skill points, the tower +0 / +2 / +4; the catalog search by name, the types as tabs
with their own filters (data), the module field). Last report: `Wp_claude/tests/PACKAGE46_REPORT.md`.

## Tests (last run in package 46)
- `python Wp_claude/tests/run_all.py`: suites 157, passed 157, failed 0.
- `python Wp_claude/tests/break_check.py`: entries 795, caught 795, missed 0 (full run 793 of 796; 2 retargeted, 1
  retired with its rule, rerun by id).
- UI suites tests/ui/*.py run headless inside run_all (skipped without PySide6); screenshots tests/ui_shots/.
- Legacy baseline (separate): 105 examples, 69 pass, 17 fail, 19 not built (BASELINE_REPORT.md).

## Open questions (OPEN_QUESTIONS.md; closed / bulk-confirmed ones word for word: ARCH/questions_archive.md)
- Waiting for the owner: the overlay spike test; nothing blocking. Russian texts to fill: Wp_claude/TRANSLATION_TODO.md.
- Open: 4 entries (Q345-Q348, package 46 assumptions: how the options were cut, professionalism skills without class
  lists, the tab filters not named, the module tags). Q333-Q344 answered / confirmed in package 46 (archive).

## Next (ROADMAP.md)
1. The owner: Q345-Q348 (package 46 assumptions); the class texts Reindzher, Skaut, Mekhanik.
2. Package 47: the module MECHANICS (Godbound mana casting, Ranniag wear / exhaustion); then a class tab (view class),
   Lite, weapon groups (owner); future: the spell database.

## Known gaps (rule exists, no code)
- Stored-only weapon picks are flags without mechanics (package 25 E). Multiclass, reverting an arbitrary journal
  line, PDF export (Qt, UI phase) are not built.
- Not built on purpose: money, start / end of session (narrative, owner package 17). XP is a log (package 26).

## Where things are
- Every engine mechanism (data, commands, views, numbers, tests): ARCH/mechanisms.md (D43). Retired text:
  ARCH/rules_archive.md. Plan: ROADMAP.md. Finished packages: ARCH/history.md. Closed questions: ARCH/decision_log.md.
- Window shell: ARCH/surfaces.md (D32, D33), wp/ui, run_wp.py. Session, undo, journal: ARCH/app_layer.md (D25, D29);
  views: ARCH/view_contract.md (generated). Prompt template: Wp_claude/PROMPT_TEMPLATE.md.

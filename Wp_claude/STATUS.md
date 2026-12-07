# Status (update at the end of every package; at most 40 lines)

Branch: `Rework`. Phase: 5 (UI) Classic steps 1-8 DONE; races DONE (packages 36, 37); Lite not started.
Last finished package: 47 (the tower +0 / +4 / +6; the rule sets as a catalog tab "Механики": Классик / Годбаунд /
Ранниаг (RULES/modules.md); the owner's character Клементин built through the commands and tested).
Last report: `Wp_claude/tests/PACKAGE47_REPORT.md`.

## Tests (last run in package 47)
- `python Wp_claude/tests/run_all.py`: suites 160, passed 160, failed 0.
- `python Wp_claude/tests/break_check.py`: entries 821, caught 821, missed 0 (Final: the full run at the end of the package; before it 4 entries were retargeted / refixed after an earlier full run: p34-editor-gate, p40-remove-editor, p38-reroll-store, p45-fuzz-abilities -> new case fz-abilities).
- UI suites tests/ui/*.py run headless inside run_all (skipped without PySide6); screenshots tests/ui_shots/.
- Legacy baseline (separate): 105 examples, 69 pass, 17 fail, 19 not built (BASELINE_REPORT.md).

## Open questions (OPEN_QUESTIONS.md; closed / bulk-confirmed ones word for word: ARCH/questions_archive.md)
- Waiting for the owner: the overlay spike test; nothing blocking. Russian texts to fill: Wp_claude/TRANSLATION_TODO.md.
- Open: 13 entries (Q345-Q348 package 46; Q349-Q353 rule set readings; Q354-Q357 Клементин: Кулинария sheet +9 vs
  app +6, the hand-typed class numbers, Грамотность, the other readings).

## Next (ROADMAP.md)
1. The owner: Q345-Q357; the class texts Reindzher, Skaut, Mekhanik; check Клементин against the sheet.
2. Next: a class tab (view class), Lite, weapon groups (owner); the Ranniag pursuit counter (not built); future: the
   spell database.

## Known gaps (rule exists, no code)
- Stored-only weapon picks are flags without mechanics (package 25 E). Multiclass, reverting an arbitrary journal
  line, PDF export (Qt, UI phase) are not built.
- Not built on purpose: money, start / end of session (narrative, owner package 17). XP is a log (package 26).

## Where things are
- Every engine mechanism (data, commands, views, numbers, tests): ARCH/mechanisms.md (D43). Retired text:
  ARCH/rules_archive.md. Plan: ROADMAP.md. Finished packages: ARCH/history.md. Closed questions: ARCH/decision_log.md.
- Window shell: ARCH/surfaces.md (D32, D33), wp/ui, run_wp.py. Session, undo, journal: ARCH/app_layer.md (D25, D29);
  views: ARCH/view_contract.md (generated). Prompt template: Wp_claude/PROMPT_TEMPLATE.md.

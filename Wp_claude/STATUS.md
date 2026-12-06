# Status (update at the end of every package; at most 40 lines)

Branch: `Rework`. Phase: 5 (UI) Classic steps 1-8 DONE; races DONE (packages 36, 37); Lite not started.
Last finished package: 44 (the bulk confirmation of the "as is" assumptions, archived; the derived_view split;
Q117 base buffs; Q286 Heavy swing / Dragon tail until the next turn with refresh on reuse; the status damage dice,
D44; the skill family sub-skill on Add / Buy). Last report: `Wp_claude/tests/PACKAGE44_REPORT.md`.

## Tests (last run in package 44)
- `python Wp_claude/tests/run_all.py`: see the "Final" line of PACKAGE44_REPORT.md.
- `python Wp_claude/tests/break_check.py`: see the "Final" line of PACKAGE44_REPORT.md.
- UI suites tests/ui/*.py run headless inside run_all (skipped without PySide6); screenshots tests/ui_shots/.
- Legacy baseline (separate): 105 examples, 69 pass, 17 fail, 19 not built (BASELINE_REPORT.md).

## Open questions (OPEN_QUESTIONS.md; closed / bulk-confirmed ones word for word: ARCH/questions_archive.md)
- Waiting for the owner: the overlay spike test; nothing blocking. Russian texts to fill: Wp_claude/TRANSLATION_TODO.md.
- Open: 14 entries (Q102, Q105, Q150, Q303, Q309, Q313, Q314, Q315, Q317, Q321, Q323; new in package 44:
  Q330-Q332). The 176 bulk-confirmed ones are in the archive (not read in normal work; by id on request).

## Next (ROADMAP.md)
1. The owner: Q330-Q332 (package 44 assumptions); the older open entries.
2. Then classes / class level packs, Lite, weapon groups (owner); future: the spell database.

## Known gaps (rule exists, no code)
- Stored-only weapon picks are flags without mechanics (package 25 E). Multiclass, reverting an arbitrary journal
  line, PDF export (Qt, UI phase) are not built.
- Not built on purpose: money, start / end of session (narrative, owner package 17). XP is a log (package 26).

## Where things are
- Every engine mechanism (data, commands, views, numbers, tests): ARCH/mechanisms.md (D43). Retired text:
  ARCH/rules_archive.md. Plan: ROADMAP.md. Finished packages: ARCH/history.md. Closed questions: ARCH/decision_log.md.
- Window shell: ARCH/surfaces.md (D32, D33), wp/ui, run_wp.py. Session, undo, journal: ARCH/app_layer.md (D25, D29);
  views: ARCH/view_contract.md (generated). Prompt template: Wp_claude/PROMPT_TEMPLATE.md.

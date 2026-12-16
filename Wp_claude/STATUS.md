# Status (update at the end of every package; at most 40 lines; the short form is the "Now" block of CLAUDE.md)

Branch: `Rework`. Phase: 5 (UI). Classic: RELEASE CANDIDATE (package 62), waiting for the owner's decision
(the owner declares v1.0; nothing is called v1.0 before that). Lite not started.
Last finished package: 70 (the item rule corrected: no slot = a bag item, «Нематериальный» = a base buff; «Количество» vs
«Заряды»; plain money; ОТ by click; the test runners in parallel; design stage 4: the new main window).
Report: `Wp_claude/tests/PACKAGE70_REPORT.md`.
Walkthrough: `Wp_claude/tests/WALKTHROUGH_62.md`; buttons: `BUTTON_SWEEP_62.md`; owner questions: `QUESTIONS_RC.md`.

## Tests (last run in package 70)
- See PACKAGE70_REPORT.md "Tests and breaks" (run_all and the FULL break_check run once at the end of package 70; both
  are parallel now, --serial for debugging).
  The journal of the full window walkthrough: Wp_claude/tests/walkthrough/journal_check.py (not in run_all).
## Open questions (OPEN_QUESTIONS.md; closed ones word for word: ARCH/questions_archive.md)
- Open: 57; each in one Russian line with a recommendation: Wp_claude/tests/QUESTIONS_RC.md (the group
  "нужно ответить до игры" is empty). Package 70 closed Q471-Q473, Q483, Q484, Q489-Q492. New: Q493-Q496.
  Russian texts: TRANSLATION_TODO.md (0 missing keys; spells, psionic powers and OGL statuses stay English).

## Next (ROADMAP.md)
1. The owner looks at the new window (ui_shots/main_*), Q493-Q496; then design stage 3 (gallery) or 5.
2. A trial session with Klementin, the decision on v1.0. 3. After the release: the list «После выпуска» in ROADMAP.md.

## Known gaps (the full list: Wp_claude/tests/GAPS_50.md, the P51 rows closed)
- The race "+2 to a stat"
  entries (Q382); no combat tab spell list (casting is on the Spells tab).
- Not built: summons
  windows, multiclass, PDF export; on purpose: session start / end; XP is a log.

## Where things are
- Principles: DESIGN.md. Every engine mechanism: ARCH/mechanisms.md (by section). Old material: Wp_claude/archive/.
- Plan: ROADMAP.md. Finished packages: ARCH/history.md. Closed questions: ARCH/decision_log.md.
- Window shell: ARCH/surfaces.md (D32, D33), wp/ui, run_wp.py. Session, undo, journal: ARCH/app_layer.md (D25, D29);
  views: ARCH/view_contract.md (generated). Prompt template: Wp_claude/PROMPT_TEMPLATE.md.

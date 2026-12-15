# Status (update at the end of every package; at most 40 lines; the short form is the "Now" block of CLAUDE.md)

Branch: `Rework`. Phase: 5 (UI). Classic: RELEASE CANDIDATE (package 62), waiting for the owner's decision
(the owner declares v1.0; nothing is called v1.0 before that). Lite not started.
Last finished package: 65 (the design system UI/DESIGN_SYSTEM.md, stages 0 and 1: Klementin's bond item is the staff
(L4); the interface inventory UI/INVENTORY.md + its check; the layout spec wp/ui/layout_spec.py and the wireframes
UI/WIREFRAMES.md; the window itself is unchanged). Report: `Wp_claude/tests/PACKAGE65_REPORT.md`.
Walkthrough: `Wp_claude/tests/WALKTHROUGH_62.md`; buttons: `BUTTON_SWEEP_62.md`; owner questions: `QUESTIONS_RC.md`.

## Tests (last run in package 65)
- See PACKAGE65_REPORT.md "Tests and breaks" (run_all and the FULL break_check run once at the end of package 65).
  The journal of the full window walkthrough: Wp_claude/tests/walkthrough/journal_check.py (not in run_all).
## Open questions (OPEN_QUESTIONS.md; closed ones word for word: ARCH/questions_archive.md)
- Open: 62 (Q370-Q467); each in one Russian line with a recommendation: Wp_claude/tests/QUESTIONS_RC.md (the group
  "нужно ответить до игры" is empty). Closed in package 65: none. New: Q457-Q467 (the new screens, before stage 4).
  Russian texts: TRANSLATION_TODO.md (0 missing keys; spells, psionic powers and OGL statuses stay English).

## Next (ROADMAP.md)
1. The owner looks at UI/WIREFRAMES.md and confirms its list (+ Q457-Q467); then design stage 2 (tokens, settings).
2. A trial session with Klementin, the decision on v1.0. 3. After the release: the list «После выпуска» in ROADMAP.md.

## Known gaps (the full list: Wp_claude/tests/GAPS_50.md, the P51 rows closed)
- The race "+2 to a stat"
  entries (Q382); no combat tab spell list (casting is on the Spells tab).
- Missing UI: the doll picture (the doll is a list). Not built: summons
  windows, multiclass, PDF export; on purpose: money, session start / end; XP is a log.

## Where things are
- Principles: DESIGN.md. Every engine mechanism: ARCH/mechanisms.md (by section). Old material: Wp_claude/archive/.
- Plan: ROADMAP.md. Finished packages: ARCH/history.md. Closed questions: ARCH/decision_log.md.
- Window shell: ARCH/surfaces.md (D32, D33), wp/ui, run_wp.py. Session, undo, journal: ARCH/app_layer.md (D25, D29);
  views: ARCH/view_contract.md (generated). Prompt template: Wp_claude/PROMPT_TEMPLATE.md.

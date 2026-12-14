# Status (update at the end of every package; at most 40 lines; the short form is the "Now" block of CLAUDE.md)

Branch: `Rework`. Phase: 5 (UI). Classic: RELEASE CANDIDATE (package 62), waiting for the owner's decision
(the owner declares v1.0; nothing is called v1.0 before that). Lite not started.
Last finished package: 63 (the owner answers 2026-12-14 to QUESTIONS_RC.md: ability damage / drain -> ОТ and pain,
the heavy load only on Сил / Лов skills, the short rest options once, round statuses end at the long rest, the zero
parts in Sources, the state below 0 HP in play). Report: `Wp_claude/tests/PACKAGE63_REPORT.md`.
Walkthrough: `Wp_claude/tests/WALKTHROUGH_62.md`; buttons: `BUTTON_SWEEP_62.md`; owner questions: `QUESTIONS_RC.md`.

## Tests (last run in package 63)
- See PACKAGE63_REPORT.md "Tests and breaks" (run_all and the FULL break_check run once at the end of package 63).
## Open questions (OPEN_QUESTIONS.md; closed ones word for word: ARCH/questions_archive.md)
- Open: 50 (Q370-Q453); each in one Russian line with a recommendation: Wp_claude/tests/QUESTIONS_RC.md (groups
  "нужно ответить до игры": Q448, Q453 / "можно потом"). Closed in package 63: Q368, Q369, Q371, Q394, Q426, Q439,
  Q440, Q441, Q443, Q444, Q446, Q449. New: Q450-Q453.
  Russian texts: TRANSLATION_TODO.md (0 missing keys; spells, psionic powers and OGL statuses stay English).

## Next (ROADMAP.md)
1. The owner: QUESTIONS_RC.md ("нужно ответить до игры" first) and the decision on v1.0.
2. After the release: the list «После выпуска» in ROADMAP.md.

## Known gaps (the full list: Wp_claude/tests/GAPS_50.md, the P51 rows closed)
- The race "+2 to a stat"
  entries (Q382); no combat tab spell list (casting is on the Spells tab).
- Missing UI: the doll picture (the doll is a list); the Journal lines in Russian (Q448). HP below 0 with no state
  chosen loses no HP per tick (Q453). Not built: summons
  windows, multiclass, PDF export; on purpose: money, session start / end; XP is a log.

## Where things are
- Principles: DESIGN.md. Every engine mechanism: ARCH/mechanisms.md (by section). Old material: Wp_claude/archive/.
- Plan: ROADMAP.md. Finished packages: ARCH/history.md. Closed questions: ARCH/decision_log.md.
- Window shell: ARCH/surfaces.md (D32, D33), wp/ui, run_wp.py. Session, undo, journal: ARCH/app_layer.md (D25, D29);
  views: ARCH/view_contract.md (generated). Prompt template: Wp_claude/PROMPT_TEMPLATE.md.

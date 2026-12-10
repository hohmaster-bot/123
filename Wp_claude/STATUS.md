# Status (update at the end of every package; at most 40 lines; the short form is the "Now" block of CLAUDE.md)

Branch: `Rework`. Phase: 5 (UI) Classic steps 1-8 DONE; races, classes (3) DONE; Lite not started.
Last finished package: 58 (combat and tab details, roadmap P53: pressure, injury heal, add an item, skills
Remove / Sources, reminder notes, the attack list, the Training tab, pack warnings; owner 2026-12-09: a spell
status of more than 20 rounds is until ended).
Last report: `Wp_claude/tests/PACKAGE58_REPORT.md`. Walkthrough re-run: `Wp_claude/tests/WALKTHROUGH_51.md`.

## Tests (last run in package 58)
- `python Wp_claude/tests/run_all.py`: suites 186, passed 186 (package 58).
- `python Wp_claude/tests/break_check.py` FULL run (package 58: the attack list, maneuvers, the 20-round rule): entries 1032, caught 1028; 3 moved patterns updated and 1 real miss (p47-ui-ask) fixed by a tighter test, rerun: caught.

## Open questions (OPEN_QUESTIONS.md; closed ones word for word: ARCH/questions_archive.md)
- Open: Q368-Q374 package 49; package 54: Q394, Q396, Q397; package 55: Q398, Q399, Q401; package 56: Q402, Q403,
  Q406-Q411; package 57: Q412-Q419 (aftermath at 0 rounds, psionics circle / mana, Foundry data, enemy numbers,
  own sources, the spell status tool, aftermath fields); package 58: Q420-Q424 (assumptions). Closed in package 57: Q400, Q404, Q405. Russian texts:
  TRANSLATION_TODO.md (+ the psionic powers and OGL statuses in English).

## Next (ROADMAP.md, Phase 5 item 12)
1. The owner: Q368-Q424 and the review list Wp_claude/tools/spell_status_review.md. 2. Russian spell texts (the Russian package). 3. P54 = package 59 Sources and hovers (the base slots Sources)
   (Wp_claude/tests/GAPS_50.md); the classes Рейнджер, Скаут, Механик.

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

# Status (update at the end of every package; at most 40 lines; the short form is the "Now" block of CLAUDE.md)

Branch: `Rework`. Phase: 5 (UI) Classic steps 1-8 DONE; races, classes (3) DONE; Lite not started.
Last finished package: 60 (the Russian interface: 0 missing keys, the glossary words, refusals with names and
numbers, Russian names of shipped non-spell entries, enforcement tests, Russian screens; spells stay English).
Last report: `Wp_claude/tests/PACKAGE60_REPORT.md`. Walkthrough re-run: `Wp_claude/tests/WALKTHROUGH_51.md`.

## Tests (last run in package 60)
- `python Wp_claude/tests/run_all.py`: suites 190, passed 190 (package 60).
- `python Wp_claude/tests/break_check.py` affected entries only (package 60 changes no mechanics): 109 entries
  (pkg60 10 + 99 old entries on the changed files), all caught; last FULL run: package 58 (1032 entries).

## Open questions (OPEN_QUESTIONS.md; closed ones word for word: ARCH/questions_archive.md)
- Open: Q368-Q374 package 49; package 54: Q394, Q396, Q397; package 55: Q398, Q399, Q401; package 56: Q402, Q403,
  Q406-Q411; package 57: Q412-Q419 (aftermath at 0 rounds, psionics circle / mana, Foundry data, enemy numbers,
  own sources, the spell status tool, aftermath fields); package 58: Q420-Q424 (assumptions); package 59:
  Q425-Q429 (assumptions; Q425 = hover rule lines to check); package 60: Q430-Q439 (terms; Q436 = the English
  race / feat texts). Closed in package 57: Q400, Q404, Q405. Russian texts: TRANSLATION_TODO.md (0 missing keys;
  spells, psionic powers and OGL statuses stay English, owner decision 2026-12-10).

## Next (ROADMAP.md, Phase 5 item 12)
1. The owner: Q368-Q439 and the review list Wp_claude/tools/spell_status_review.md. 2. Package 61: the final
   check; then the classes Рейнджер, Скаут, Механик.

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

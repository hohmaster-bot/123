# Status (update at the end of every package; at most 40 lines; the short form is the "Now" block of CLAUDE.md)

Branch: `Rework`. Phase: 5 (UI) Classic steps 1-8 DONE; races, classes (3) DONE; Lite not started.
Last finished package: 57 (statuses follow-up: the aftermath x rounds lasted, own sources in the shared user
catalog; the spell status tool for circles 0-3 + review list; 287 SRD psionic powers; Хаос битвы / Облако
цераномансии ask the enemy-side number).
Last report: `Wp_claude/tests/PACKAGE57_REPORT.md`. Walkthrough re-run: `Wp_claude/tests/WALKTHROUGH_51.md`.

## Tests (last run in package 57)
- `python Wp_claude/tests/run_all.py`: suites 182, passed 182 (package 57).
- `python Wp_claude/tests/break_check.py` FULL run (package 57: the aftermath duration rule, the rounds-lasted counter, the psionic import): entries 998, caught 973; 24 not applied (suites still failing at the start) rerun: caught; 1 real miss fixed by a new test, rerun: caught.

## Open questions (OPEN_QUESTIONS.md; closed ones word for word: ARCH/questions_archive.md)
- Open: Q368-Q374 package 49; package 54: Q394, Q396, Q397; package 55: Q398, Q399, Q401; package 56: Q402, Q403,
  Q406-Q411; package 57: Q412-Q419 (aftermath at 0 rounds, psionics circle / mana, Foundry data, enemy numbers,
  own sources, the spell status tool, aftermath fields). Closed in package 57: Q400, Q404, Q405. Russian texts:
  TRANSLATION_TODO.md (+ the psionic powers and OGL statuses in English).

## Next (ROADMAP.md, Phase 5 item 12)
1. The owner: Q368-Q419 and the review list Wp_claude/tools/spell_status_review.md. 2. Russian spell texts (the Russian package). 3. P53 combat and tab details, P54 Sources and hovers (the base slots Sources)
   (Wp_claude/tests/GAPS_50.md); the classes Рейнджер, Скаут, Механик.

## Known gaps (the full list: Wp_claude/tests/GAPS_50.md, the P51 rows closed)
- The race "+2 to a stat"
  entries (Q382); no combat tab spell list (casting is on the Spells tab).
- Missing UI: pressure, injury heal, skills Remove / Sources, attack list; the doll picture (the doll is a list). Not built: summons
  windows, multiclass, PDF export; on purpose: money, session start / end; XP is a log.

## Where things are
- Principles: DESIGN.md. Every engine mechanism: ARCH/mechanisms.md (by section). Old material: Wp_claude/archive/.
- Plan: ROADMAP.md. Finished packages: ARCH/history.md. Closed questions: ARCH/decision_log.md.
- Window shell: ARCH/surfaces.md (D32, D33), wp/ui, run_wp.py. Session, undo, journal: ARCH/app_layer.md (D25, D29);
  views: ARCH/view_contract.md (generated). Prompt template: Wp_claude/PROMPT_TEMPLATE.md.

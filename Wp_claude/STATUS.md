# Status (update at the end of every package; at most 40 lines; the short form is the "Now" block of CLAUDE.md)

Branch: `Rework`. Phase: 5 (UI) Classic steps 1-8 DONE; races, classes (3) DONE; Lite not started.
Last finished package: 53 (spells: the classic spell catalog of 2905 OGL spells, the Spells tab as the spell list
with filters and Cast / Edit / Upgrades on the row, the hover card with the live cost; Магия в доспехах = the
normal cost (Q383), the Mordon stat pick (Q382)). Package 52: the containers (BASE_AUDIT_52.md).
Last report: `Wp_claude/tests/PACKAGE53_REPORT.md`. Walkthrough re-run: `Wp_claude/tests/WALKTHROUGH_51.md`.

## Tests (last run in package 53)
- `python Wp_claude/tests/run_all.py`: suites 172, passed 172 (package 53).
- `python Wp_claude/tests/break_check.py` FULL run (package 53 changes the cast cost): entries 923, caught 921 + the 2 fixed entries rerun and caught.
- UI suites tests/ui/*.py run headless inside run_all; screenshots tests/ui_shots/. Discovery drivers (not in
  run_all): tests/walkthrough/ run_walkthrough.py, catalog_sweep.py, sources_check.py.
- Legacy baseline (separate): 105 examples, 69 pass, 17 fail, 19 not built (BASELINE_REPORT.md).

## Open questions (OPEN_QUESTIONS.md; closed ones word for word: ARCH/questions_archive.md)
- Open: 18 entries (Q366-Q374 package 49; package 52: Q384 Разгрузка, Q385 the qualification price, Q386-Q388;
  package 53: Q389 the focus armor failure chance, Q390 the circle of a classic spell, Q391 metamagic upgrades,
  Q392 the cost of a short cast). Closed in package 53: Q377, Q382, Q383. Russian texts: TRANSLATION_TODO.md.

## Next (ROADMAP.md, Phase 5 item 12)
1. The owner: Q366-Q392. 2. Russian spell texts (the Russian package). 3. P53 combat and tab details, P54 Sources and hovers (the base slots Sources)
   (Wp_claude/tests/GAPS_50.md); the classes Рейнджер, Скаут, Механик.

## Known gaps (the full list: Wp_claude/tests/GAPS_50.md, the P51 rows closed)
- The training catalog has only Тренировка маны (G6, Q356); the race "+2 to a stat"
  entries (Q382); no combat tab spell list (casting is on the Spells tab).
- Missing UI: pressure, injury heal, skills Remove / Sources, attack list; the doll picture (the doll is a list). Not built: summons
  windows, multiclass, PDF export; on purpose: money, session start / end; XP is a log.

## Where things are
- Principles: DESIGN.md. Every engine mechanism: ARCH/mechanisms.md (by section). Old material: Wp_claude/archive/.
- Plan: ROADMAP.md. Finished packages: ARCH/history.md. Closed questions: ARCH/decision_log.md.
- Window shell: ARCH/surfaces.md (D32, D33), wp/ui, run_wp.py. Session, undo, journal: ARCH/app_layer.md (D25, D29);
  views: ARCH/view_contract.md (generated). Prompt template: Wp_claude/PROMPT_TEMPLATE.md.

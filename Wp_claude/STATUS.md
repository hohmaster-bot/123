# Status (update at the end of every package; at most 40 lines)

Branch: `Rework`. Phase: 5 (UI) Classic steps 1-8 DONE; races DONE (packages 36, 37); Lite not started.
Last finished package: 50 (the owner scenario walked through the window: WALKTHROUGH_50, CATALOG_SWEEP_50,
SOURCES_50, GAPS_50 in Wp_claude/tests; D-SRC / D-SRC2 sources by design; small window fixes).
Last report: `Wp_claude/tests/PACKAGE50_REPORT.md`.

## Tests (last run in package 50)
- `python Wp_claude/tests/run_all.py`: suites 166, passed 166, failed 0
- `python Wp_claude/tests/break_check.py` (NOT full: no new engine mechanics): the entries of the changed files 62 +
  the new p50 9 = 71, all caught (p37-show-locked retargeted). Last full run: package 48, 850 / 850.
- UI suites tests/ui/*.py run headless inside run_all; screenshots tests/ui_shots/. Discovery drivers (not in
  run_all): tests/walkthrough/ run_walkthrough.py, catalog_sweep.py, sources_check.py.
- Legacy baseline (separate): 105 examples, 69 pass, 17 fail, 19 not built (BASELINE_REPORT.md).

## Open questions (OPEN_QUESTIONS.md; closed / bulk-confirmed ones word for word: ARCH/questions_archive.md)
- Open: 15 entries (Q366-Q374 package 49; Q376-Q381 package 50: New character, learn-spell sources / discount,
  dice ticks, close asks, class numbers by the class, two class data texts). Russian texts: TRANSLATION_TODO.md.

## Next (ROADMAP.md, Phase 5 item 12)
1. The owner: Q366-Q381. 2. P51 character creation + cast (G1-G4), P52 the Class tab (G5, tower, base), P53 combat
   and tab details, P54 Sources and hovers (Wp_claude/tests/GAPS_50.md); the classes Рейнджер, Скаут, Механик.

## Known gaps (the full list: Wp_claude/tests/GAPS_50.md, blockers first)
- Blockers: no cast (G4), Class tab placeholder (G5), no New character, sheet form without BAB / saves / caster (G1),
  no level 1 HP roll (G2), no ability choice (G3), the training catalog has only Тренировка маны (G6, Q356).
- Missing UI: pressure, injury heal, add item, the base, skills Remove / Sources, attack list. Not built: summons
  windows, multiclass, PDF export; on purpose: money, session start / end; XP is a log.

## Where things are
- Every engine mechanism (data, commands, views, numbers, tests): ARCH/mechanisms.md (D43). Retired text:
  ARCH/rules_archive.md. Plan: ROADMAP.md. Finished packages: ARCH/history.md. Closed questions: ARCH/decision_log.md.
- Window shell: ARCH/surfaces.md (D32, D33), wp/ui, run_wp.py. Session, undo, journal: ARCH/app_layer.md (D25, D29);
  views: ARCH/view_contract.md (generated). Prompt template: Wp_claude/PROMPT_TEMPLATE.md.

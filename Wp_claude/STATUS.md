# Status (update at the end of every package; at most 40 lines; the short form is the "Now" block of CLAUDE.md)

Branch: `Rework`. Phase: release. The owner named it «1.0 Демо» (package 81); the inner version stays the date.
Last finished package: 87A2 (the renegade's secrets in one press, gifts of the GM, spells with a roll to hit, the ways of
moving, broken settings, the trace of a crash; report `Wp_claude/tests/PACKAGE87A2_REPORT.md`).
Before it: 87A (the damage as a throw of its own, switches of the damage, movements of the round, the wheel
of the attacks with the repeat, new fields of a technique; repairs of 86; report `Wp_claude/tests/PACKAGE87A_REPORT.md`).
Before it: 86 (throws into Roll20, names of a rule set, module filter, «Даунтайм», the professionalism card), 85 (named
weapons, three styles of Ranniag, goods of six shops), 84 (combat log, organisations), 83 (special attacks), 82, 81, 80.
How it is built: `Wp_claude/ARCH/build.md`. For the player: `README.md`.
Walkthrough: `Wp_claude/tests/walkthrough/p77_*.py`, `p81_lite.py`; live steps: `tests/live/installed_story.ps1`.

## Tests (last run in package 87A)
- run_all once: 327 suites, 322 passed; the 5 fallen repaired and passed alone; after the later change of the combat block
  26 suites of the main window passed (no second full run). break_check: the 12 entries of pkg87, all caught. The live
  check with the real mouse is done (tests/live/p87_live.ps1). NOT done: Setup over an installed program, the real Roll20.
## Open questions (OPEN_QUESTIONS.md; closed ones word for word: ARCH/questions_archive.md)
- Open: OPEN_QUESTIONS.md; the older ones in one Russian line each with a recommendation:
  Wp_claude/tests/QUESTIONS_RC.md. Q532-Q543 closed; open from 85-87A: Q564-Q600 (Q582, Q583, Q589, Q591 archived).
  Russian texts: TRANSLATION_TODO.md (spells, psionic powers and OGL statuses stay English).

## Next (ROADMAP.md)
1. The owner installs «WipeFinder 1.0 Демо», tries copying into the real Roll20 chat, gives it to friends.
2. A trial session with Klementin. 3. After the release: the list «После выпуска» in ROADMAP.md.

## Known gaps (the full list: Wp_claude/tests/GAPS_50.md, the P51 rows closed)
- The race "+2 to a stat"
  entries (Q382); no combat tab spell list (casting is on the Spells tab).
- Not built (sizes: PACKAGE77_REPORT.md section 3): summons
  windows, recipes, PDF export, a whole character as a code; no multiclass; on purpose: session start / end; XP is a log.

## Where things are
- Principles: DESIGN.md. Every engine mechanism: ARCH/mechanisms.md (by section). Old material: Wp_claude/archive/.
- Plan: ROADMAP.md. Finished packages: ARCH/history.md. Closed questions: ARCH/decision_log.md.
- Window shell: ARCH/surfaces.md (D32, D33), wp/ui, run_wp.py. Session, undo, journal: ARCH/app_layer.md (D25, D29);
  views: ARCH/view_contract.md (generated). Prompt template: Wp_claude/PROMPT_TEMPLATE.md.

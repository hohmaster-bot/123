# Status (update at the end of every package; at most 40 lines; the short form is the "Now" block of CLAUDE.md)

Branch: `Rework`. Phase: release. The owner named it «1.0 Демо» (package 81); the inner version stays the date.
Last package: 93, only stage 1, 3.1, 3.4, 3.6, 6.1 (build 2026.12.26.3 holds stage 1; the branch is 2026.12.26.4; report
`Wp_claude/tests/PACKAGE93_REPORT.md`; open Q664-Q666). Not done: stage 2, 3.2, 3.3, 3.5, stages 4 and 5, 6.2-6.4.
Before it: 92 (the full test as a player, repairs only, version 2026.12.26.2; report `Wp_claude/tests/PACKAGE92_REPORT.md`).
Before it: 88 (the classes Skaut and Rejndzher, levels 1-6; report `Wp_claude/tests/PACKAGE88_REPORT.md`), 87D (all weapon groups of Godbound: 10 groups, 34 weapons, 101 techniques and lines, loading, buttons after an attack; report `Wp_claude/tests/PACKAGE87D_REPORT.md`).
Before it: 87C (Godbound: families and orders, own armor, switching of the rule sets; report `Wp_claude/tests/PACKAGE87C_REPORT.md`).
Before it: 91 (damage of the spells, long rest, AC of a creature, texts, small screens; report `Wp_claude/tests/PACKAGE91_REPORT.md`).
Before it: 90 (crash test and four heroes played from zero), 89B (the class Mekhanik and his machines; report `Wp_claude/tests/PACKAGE89B_REPORT.md`), 89A (creatures are played: portraits, card, small window of Lite, reference cards, cells; report
`Wp_claude/tests/PACKAGE89A_REPORT.md`). Before it: 87B (gifts of the GM only in the creation, the new wheel of the attacks, the double attack from either
weapon, one dagger for all styles, the quick panel holds anything, sets of the hands, + experience; report
`Wp_claude/tests/PACKAGE87B_REPORT.md`). Before it 87A2 (the renegade's secrets in one press, spells with a roll to hit).
Before it: 87A (the damage as a throw of its own, switches of the damage, movements of the round, the wheel
of the attacks with the repeat, new fields of a technique; repairs of 86; report `Wp_claude/tests/PACKAGE87A_REPORT.md`).
Before it: 86 (throws into Roll20, names of a rule set, module filter, «Даунтайм», the professionalism card), 85 (named
weapons, three styles of Ranniag, goods of six shops), 84 (combat log, organisations), 83 (special attacks), 82, 81, 80.
How it is built: `Wp_claude/ARCH/build.md`. For the player: `README.md`.
Walkthrough: `Wp_claude/tests/walkthrough/p77_*.py`, `p81_lite.py`; live steps: `tests/live/installed_story.ps1`.

## Tests (last run in package 92)
- run_all, the full break_check, random presses with the real mouse in the built program: numbers in the report of 92.
## Open questions (OPEN_QUESTIONS.md; closed ones word for word: ARCH/questions_archive.md)
- Open: OPEN_QUESTIONS.md; the older ones in one Russian line each with a recommendation:
  Wp_claude/tests/QUESTIONS_RC.md. Q532-Q543 closed; open from 85-91: Q564-Q663 (Q582, Q583, Q589, Q591-Q593 archived).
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

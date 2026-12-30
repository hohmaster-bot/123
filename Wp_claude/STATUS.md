# Status (update at the end of every package; at most 40 lines; the short form is the "Now" block of CLAUDE.md)

Branch: `Rework`. Phase: release. The owner named it «1.0 Демо» (package 81); the inner version stays the date.
Now: 102, done (queue task 84: the creation of a hero and the catalog after the owner tried them, a weapon learned inside one group, "Things" as one page; version 2026.12.30.4, no installer; report `Wp_claude/tests/PACKAGE102_REPORT.md`; open Q741-Q746). Next: the queue.
Before it: 101, done (queue task 82: the faults found by hand, the main screen after the owner tried it; version 2026.12.30.3, no installer; report `Wp_claude/tests/PACKAGE101_REPORT.md`; open Q737-Q740). Next: the queue.
Before it: 100, done (queue task 80: Drives and Narrative as drawn, the second look at the painted styles, good and bad statuses; version 2026.12.30.2, no installer; report `Wp_claude/tests/PACKAGE98_REPORT.md`; open Q733-Q736). Next: the queue.
Before it: 99, done (queue task 70: a cast of one round and the overload of a cast; the builder of own things: the traps of the forms, the page "Mine", copies that follow, the live card; version 2026.12.30.1, no installer; report `Wp_claude/tests/PACKAGE99_REPORT.md`; open Q725-Q732).
Before it: 98G, done (queue task 65: the feats that were text count; version 2026.12.29.7, no installer; report `Wp_claude/tests/PACKAGE98G_REPORT.md`; open Q720-Q724).
Before it: 98F, done (queue task 60: the tree of 156 feats, "Sell" and "Repair", Q705-Q710; version 2026.12.29.6, no installer; report `Wp_claude/tests/PACKAGE98F_REPORT.md`; open Q715-Q718, Q720).
Before it: 97, done (queue task 50: six styles, three of them painted; the window of the first setup; no cut words; version 2026.12.29.5, no installer; report `Wp_claude/tests/PACKAGE97_REPORT.md`; open Q711-Q714). AT THE NEXT INSTALLER: check that the fonts and pictures of the skins (wp/theme/data/fonts, skins) are really in the packed program.
Before it: 96R (task 40: the rules behind the buttons; Q705-Q710 answered in 98F), 96 (task 30: Lite as small parts, wheels; open Q703, Q704). Reports `Wp_claude/tests/PACKAGE96R_REPORT.md`, `PACKAGE96_REPORT.md`.
Before it: 95, done (queue task 20; version 2026.12.29.2; report `Wp_claude/tests/PACKAGE95_REPORT.md`; open Q701, Q702). Before it: 95R, done (queue task 15: one look of every roll, the own throw read from Roll20, crit confirmation, miss chance, True Strike; version 2026.12.28.5, no installer; not tried in the real Roll20; report `Wp_claude/tests/PACKAGE95R_REPORT.md`; open Q689-Q695). Next: tasks 20, 30, 40 of the queue. Before it: 94B, done (queue task 10: the main screen repaired, skills, abbreviations, three rules; version 2026.12.28.4, no installer; report `Wp_claude/tests/PACKAGE94B_REPORT.md`; open Q682-Q688). Before it: 94 (the new main screen and ten repairs of 93; version 2026.12.28.3, no installer; report `Wp_claude/tests/PACKAGE94_REPORT.md`; open Q678-Q681). Next: 95 (the tabs), 96 (Lite, wheels); the random mouse on the new screen goes with them. Before it: 93 (version 2026.12.28.2; report `Wp_claude/tests/PACKAGE93_REPORT.md`; open Q667-Q677), 92 (the full test as a player, repairs only, version 2026.12.26.2; report `Wp_claude/tests/PACKAGE92_REPORT.md`).
Before it: 88 (the classes Skaut and Rejndzher, levels 1-6; report `Wp_claude/tests/PACKAGE88_REPORT.md`), 87D (all weapon groups of Godbound: 10 groups, 34 weapons, 101 techniques and lines, loading, buttons after an attack; report `Wp_claude/tests/PACKAGE87D_REPORT.md`). Before it: 90 (crash test and four heroes played from zero), 89B (the class Mekhanik and his machines; report `Wp_claude/tests/PACKAGE89B_REPORT.md`), 89A (creatures are played: portraits, card, small window of Lite, reference cards, cells; report
`Wp_claude/tests/PACKAGE89A_REPORT.md`). Before it: 87B (gifts of the GM only in the creation, the new wheel of the attacks, the double attack from either
weapon, one dagger for all styles, the quick panel holds anything, sets of the hands, + experience; report
`Wp_claude/tests/PACKAGE87B_REPORT.md`). Before it 87A2 (the renegade's secrets in one press, spells with a roll to hit).
Before it: 87A (the damage as a throw of its own, switches of the damage, movements of the round, the wheel
of the attacks with the repeat, new fields of a technique; repairs of 86; report `Wp_claude/tests/PACKAGE87A_REPORT.md`).
Before it: 86 (throws into Roll20, names of a rule set, module filter, «Даунтайм», the professionalism card), 85 (named
weapons, three styles of Ranniag, goods of six shops), 84 (combat log, organisations), 83 (special attacks), 82, 81, 80.
How it is built: `Wp_claude/ARCH/build.md`. For the player: `README.md`.
Walkthrough: `Wp_claude/tests/walkthrough/p77_*.py`, `p81_lite.py`; live steps: `tests/live/installed_story.ps1`.

## Tests (last run in package 94)
- run_all and the touched break entries: numbers in the report of 94. Random presses with the real mouse: last in the build of 93.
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

# Status (update at the end of every package; at most 40 lines; the short form is the "Now" block of CLAUDE.md)

Branch: `Rework`. Phase: release. The owner named it «1.0 Демо» (package 81); the inner version stays the date.
Last finished package: 86 (throws into Roll20, names of a rule set, module filter, one training table and «Даунтайм»,
the professionalism card with the wizard's tower, boxes of the top strip, two themes; report
`Wp_claude/tests/PACKAGE86_REPORT.md`). Before it: 85 (a named weapon continues its style, three styles of Ranniag, «Малефикус», goods of six
shops). Before it: 84 (the combat log with the undo of one line, organisations / brands of Ranniag, the end of a
mission with a chance not to lose item HP, a status for N attacks, groups that follow the catalog). Before it: 83
(special attacks, styles), 82 (the window «Создание персонажа»), 81, 80.
How it is built: `Wp_claude/ARCH/build.md`. For the player: `README.md`.
Walkthrough: `Wp_claude/tests/walkthrough/p77_*.py`, `p81_lite.py`; live steps: `tests/live/installed_story.ps1`.

## Tests (last run in package 85)
- run_all: 314 suites, 313 passed, the view contract regenerated and passed alone. break_check: only the new and
  changed entries, all caught; the FULL run is not done. Real mouse / keys: brand filter, buying, style, stance,
  a special attack on the outer circle (tests/live/p85_live.ps1 gives the hands).
  Not in run_all: the player of package 77 and the Lite walk of 81 (tests/walkthrough), live keys (tests/live).
## Open questions (OPEN_QUESTIONS.md; closed ones word for word: ARCH/questions_archive.md)
- Open: OPEN_QUESTIONS.md; the older ones in one Russian line each with a recommendation:
  Wp_claude/tests/QUESTIONS_RC.md. Q532-Q543 closed; open from 85: Q564-Q575 (Q551-Q563 archived).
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

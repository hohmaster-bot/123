# Status (update at the end of every package; at most 40 lines; the short form is the "Now" block of CLAUDE.md)

Branch: `Rework`. Phase: 5 (UI). Classic: RELEASE CANDIDATE (package 62), waiting for the owner's decision
(the owner declares v1.0; nothing is called v1.0 before that). Lite: parts 1 and 2 done (packages 75, 76).
Last finished package: 79 (owner answers Q522-Q524; big tabs take a small window by themselves; radial menus: hold F1 /
F2, a wheel round the mouse; Settings > quick access; four new quick cell kinds).
Before it: 78 (weapon mastery, item codes, characters window), 77 (the final check), 76, 75, 74, 73, 72, 70 (no package 71).
Report: `Wp_claude/tests/PACKAGE79_REPORT.md`. Lite for the player: `Wp_claude/LITE.md`.
Walkthrough: `Wp_claude/tests/WALKTHROUGH_62.md`; buttons: `BUTTON_SWEEP_62.md`; owner questions: `QUESTIONS_RC.md`.

## Tests (last run in package 79)
- run_all once at the end; break_check for the entries of package 79 and two changed ones (the last FULL one: package 78).
  Live keys on a real Windows (tests/live/live_keys.py): the menus over a text field and over a browser.
  The player of package 77: Wp_claude/tests/walkthrough/p77_*.py (not in run_all).
  The journal of the full window walkthrough: Wp_claude/tests/walkthrough/journal_check.py (not in run_all).
## Open questions (OPEN_QUESTIONS.md; closed ones word for word: ARCH/questions_archive.md)
- Open: OPEN_QUESTIONS.md; the older ones in one Russian line each with a recommendation:
  Wp_claude/tests/QUESTIONS_RC.md. Package 79 closed Q522-Q524, new Q525, Q526.
  Russian texts: TRANSLATION_TODO.md (spells, psionic powers and OGL statuses stay English).

## Next (ROADMAP.md)
1. The owner tries the radial menus and answers Q525, Q526; then the icons. Before the program is given to other people: an
   install note.
2. A trial session with Klementin, the decision on v1.0. 3. After the release: the list «После выпуска» in ROADMAP.md.

## Known gaps (the full list: Wp_claude/tests/GAPS_50.md, the P51 rows closed)
- The race "+2 to a stat"
  entries (Q382); no combat tab spell list (casting is on the Spells tab).
- Not built (sizes: PACKAGE77_REPORT.md section 3): summons
  windows, recipes, icons, an installer, PDF export, a whole character as a code; no multiclass; on purpose: session start / end; XP is a log.

## Where things are
- Principles: DESIGN.md. Every engine mechanism: ARCH/mechanisms.md (by section). Old material: Wp_claude/archive/.
- Plan: ROADMAP.md. Finished packages: ARCH/history.md. Closed questions: ARCH/decision_log.md.
- Window shell: ARCH/surfaces.md (D32, D33), wp/ui, run_wp.py. Session, undo, journal: ARCH/app_layer.md (D25, D29);
  views: ARCH/view_contract.md (generated). Prompt template: Wp_claude/PROMPT_TEMPLATE.md.

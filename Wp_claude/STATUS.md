# Status (update at the end of every package; at most 40 lines; the short form is the "Now" block of CLAUDE.md)

Branch: `Rework`. Phase: 5 (UI). Classic: RELEASE CANDIDATE (package 62), waiting for the owner's decision
(the owner declares v1.0; nothing is called v1.0 before that). Lite: parts 1 and 2 done (packages 75, 76).
Last finished package: 79b (the chooser «Создать...» and a form per type; own styles and weapon groups; the catalog
list by kind; small icons; copying rolls for Roll20; the iteration +0 / -5 / -10 / -20 and the free attack).
Before it: 79 (big tabs, radial menus), 78 (weapon mastery, item codes, characters window), 77 (the final check), 76, 75, 74, 73, 72, 70 (no package 71).
Report: `Wp_claude/tests/PACKAGE79B_REPORT.md`. Lite for the player: `Wp_claude/LITE.md`.
Walkthrough: `Wp_claude/tests/WALKTHROUGH_62.md`; buttons: `BUTTON_SWEEP_62.md`; owner questions: `QUESTIONS_RC.md`.

## Tests (last run in package 79b)
- run_all once at the end (271 suites; the 5 that failed were fixed and re-run by themselves); break_check for the new
  and changed entries only, 35 of 35 caught (the last FULL one: package 78).
  Live keys on a real Windows (tests/live/live_keys.py): the menus over a text field and over a browser.
  The player of package 77: Wp_claude/tests/walkthrough/p77_*.py (not in run_all).
  The journal of the full window walkthrough: Wp_claude/tests/walkthrough/journal_check.py (not in run_all).
## Open questions (OPEN_QUESTIONS.md; closed ones word for word: ARCH/questions_archive.md)
- Open: OPEN_QUESTIONS.md; the older ones in one Russian line each with a recommendation:
  Wp_claude/tests/QUESTIONS_RC.md. Open from 79 / 79b: Q525-Q530.
  Russian texts: TRANSLATION_TODO.md (spells, psionic powers and OGL statuses stay English).

## Next (ROADMAP.md)
1. The owner tries copying into the real Roll20 chat and the new forms; answers Q525-Q530. Before the program is given to other people: an
   install note.
2. A trial session with Klementin, the decision on v1.0. 3. After the release: the list «После выпуска» in ROADMAP.md.

## Known gaps (the full list: Wp_claude/tests/GAPS_50.md, the P51 rows closed)
- The race "+2 to a stat"
  entries (Q382); no combat tab spell list (casting is on the Spells tab).
- Not built (sizes: PACKAGE77_REPORT.md section 3): summons
  windows, recipes, an installer, PDF export, a whole character as a code; no multiclass; on purpose: session start / end; XP is a log.

## Where things are
- Principles: DESIGN.md. Every engine mechanism: ARCH/mechanisms.md (by section). Old material: Wp_claude/archive/.
- Plan: ROADMAP.md. Finished packages: ARCH/history.md. Closed questions: ARCH/decision_log.md.
- Window shell: ARCH/surfaces.md (D32, D33), wp/ui, run_wp.py. Session, undo, journal: ARCH/app_layer.md (D25, D29);
  views: ARCH/view_contract.md (generated). Prompt template: Wp_claude/PROMPT_TEMPLATE.md.

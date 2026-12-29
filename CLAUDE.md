# WIPEFINDER - instructions for Claude (the ONE start file: read nothing else before the task needs it)

Character sheet + desktop overlay for a homebrew PF1-based TTRPG. Python 3, Windows, PySide6. Branch `Rework` only
(never edit `main`). Legacy tkinter code at the repo root is reference only.
Owner is not a programmer: plain Russian words. NEVER ask the owner in the chat (owner, package 40): open questions go
only to `Wp_claude/OPEN_QUESTIONS.md` (new id) and the package report.

## Now
Package 96R (queue task 40, rules) is done, version 2026.12.29.4, no installer. Price of a cast: `wp/model/cast_time.py`; temporary HP:
`wp/core/temp_hp.py`; size and weapon dice: `wp/model/size_view.py`, `core/weapon_dice.py`; statuses of the spells: `statuses/spells_hand*.json`.
Lite of 96: `wp/ui/lite_corner.py`; wheels `beast_wheel.py`; a grey button `cp.grey`. Not tried in the real Roll20 nor with a real mouse.
Open Q701-Q710. Next: the queue (`.claude/queue.md`), task 50.
Older: `Wp_claude/ARCH/history.md` (grep the package). Here at most 5 lines; what is replaced goes there, a rule to work_rules.md.

## Hard rules (principles with sources: `Wp_claude/DESIGN.md`)
- Every file of a released version opens in every later one (D1, package 80): ONLY ADD fields, ids, keys; a format
  change = a step in `wp/storage/upgrades.py` and nowhere else; no code for files made before the release.
  Read `Wp_claude/ARCH/compat.md` before changing anything that is saved.
- Code files ASCII only (tests and tools too: test_ascii_code). Every UI text in `wp/i18n/ru.json` + `en.json` (D4).
- UI changes the character only through commands (D5, D25). Store base values; derived values computed on read (D6).
- Every rule number in `wp/rules_data/constants.json`, read via rd.ref / rd.const (D23); no literals (test_rule_literals).
- Game rules live in `Wp_claude/RULES/`; numbers there are tests. Change RULES only with the owner's consent (the
  package text is consent for what it asks). Code vs RULES disagree, or the owner said nothing: do NOT choose or invent
  a formula, write an open question quoting the owner line ("Не додумывать, спрашивать").
- Sources by design (D-SRC / D-SRC2, word for word in RULES/catalog.md "Sources by design"): every change of the sheet
  lives in its source (race, class, item, quirk ...); temporary changes are statuses; on / off = a conditional buff.
- Every new function must be reachable from the WINDOW. Warn, never block. The program does not roll dice (only the
  status damage ticks, D41).
- At every fault: is it wider than one place? The seven questions and the search by analogy: `Wp_claude/PROBLEM_LEVELS.md`.
- An entry of a class / race ability or a feat has a mechanic or the field `text_only` with the reason (test_p87b_text).
- UI wishes only to `Wp_claude/UI_WISHES.md`. Data contract = the storage dataclasses (`wp/storage/character_io.py`,
  `wp/model/character.py`, `wp/core/*`); do not copy field lists into docs.
- Temporary files only in `E:\WpClaude_tmp` (`tests/core/wp_tmp.py`), screenshots in `shots\<package>` there.
- Never claim tests ran unless run in this session. Never run commands that could discard uncommitted work.

## Reading discipline (token diet, package 51)
- Start: this file + the package text. STATUS.md only if "Now" above is not enough; GOTCHAS.md before code changes.
- Big files: NEVER read whole. `grep -n "^#" <file>` or grep the id, then read only that section (offset / limit).
  Never whole: ARCH/mechanisms.md, ARCH/decision_log.md, ARCH/questions_archive.md, ARCH/history.md,
  ARCH/view_contract.md, ARCH/rules_archive.md, TRANSLATION_TODO.md, REVIEW_PACK/*, RULES/skills_list.md, old reports.
- Do not re-read a file you just wrote. Of the package reports read only the last one. Never paste long logs.
- Screenshots (`Wp_claude/tests/ui_shots/`, owner package 39): only in a part that changed the UI, only that part's,
  dark theme only.
- Closed questions: `ARCH/questions_archive.md` by id only when the owner asks. Old material: `Wp_claude/archive/`.

## Where to look
- **Before you change** a stored field, a shipped entry, a key, a window or a shown text: the first table of
  `Wp_claude/ARCH/work_rules.md`. The full table "task -> what to read" stands there too.
- Engine: `Wp_claude/ARCH/mechanisms.md#<section>` first, then the RULES file it links. Rules: `Wp_claude/RULES/index.md` + one
  domain file; in force: `RULES/CURRENT.md`. UI: `Wp_claude/UI/DESIGN_SYSTEM.md` (by section), `ARCH/surfaces.md`.

## Testing
- Anything with numbers or state gets a test; expected numbers by hand from RULES, never copied from the code output.
- All suites: `python Wp_claude/tests/run_all.py` (parallel, one summary line, exit 1 on a failure; `--serial` for
  debugging, `--jobs N`, `--times`).
- Break check: `python Wp_claude/tests/break_check.py [id-prefix ...]`: the affected entries; FULL only when engine MECHANICS
  change; the report says which. A new rule gets a breaks/*.py entry (more: work_rules.md).
- Walkthrough through the window (not in run_all): `python Wp_claude/tests/walkthrough/run_walkthrough.py`.
- Legacy baseline separately: `python Wp_claude/tests/test_rules_baseline.py`.

## Package procedure
1. Read this file and the package text; `git status` clean or understood.
2. Code: ASCII, modules <= 500 lines, commands only, base stored / derived on read, ids made by the program, line
   endings of edited files unchanged.
3. Tests + breaks (above). 4. Docs: new questions to OPEN_QUESTIONS.md; closed ones to the END of
   ARCH/decision_log.md (word for word to ARCH/questions_archive.md); one line to ARCH/history.md; STATUS.md and the
   "Now" block above. 5. Logical commits on Rework, `git push origin Rework`.
6. Report `Wp_claude/tests/PACKAGE<N>_REPORT.md`: Done / Tests and breaks / Changes to old rules / Assumptions /
   Open questions (ids) (+ the sections the package asks).
7. Final chat message: exactly ONE line "Готово: <report file>" ("Остановлено: <report file>" if a part failed).

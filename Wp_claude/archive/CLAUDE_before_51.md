# WIPEFINDER - instructions for Claude

Goal: a correct, fully tested rules core for the WipeFinder character sheet, then a Qt (PySide6) UI with two modes, Classic and
Lite (the overlay lives in Lite, D20).
Character sheet + desktop overlay for a homebrew PF1-based TTRPG. Python 3, Windows.
Owner is not a programmer: plain Russian words. Never ask the owner questions in the chat (owner, package 40):
open questions go only to `Wp_claude/OPEN_QUESTIONS.md` and the package report.

## Status
Branch `Rework`: architecture rework before the Qt UI. Where we are now: `Wp_claude/STATUS.md` (read it first).
Plan: `Wp_claude/ROADMAP.md`. Legacy tkinter code at repo root is reference only until replaced. Do not edit `main`.

## Hard rules
- No migrations; on load unknown fields are dropped; anything not working is unfinished work or a bug.
  Never write migration or legacy-conversion code.
- Code files are ASCII only. All UI text lives in locale files (`wp/i18n/ru.json`, `wp/i18n/en.json`; RU / EN switch,
  D4; Russian only until Phase 3 or later).
- UI never mutates the character directly; only through commands (`Wp_claude/ARCH/decisions.md` D5).
- Store base values only; derived values are computed on read, never written back.
- Game rules live in `Wp_claude/RULES/`. If code and RULES disagree, ask the owner; do not guess.
- Numbers in RULES/ are tests. Never change RULES/ without the owner's consent.
- UI wishes go only to `Wp_claude/UI_WISHES.md`, never into RULES/.
- The data contract is the storage dataclasses: `wp/storage/character_io.py` and the types it registers
  (`wp/model/character.py`, `wp/core/*`). Do not duplicate field lists in docs.
- Do not claim tests ran unless you ran them in this session.
- Branch Rework only. Never run commands that could discard uncommitted work.
- Anything not stated by the owner and not in RULES: do NOT choose silently and do not invent formulas;
  put it in OPEN_QUESTIONS.md (new id) and in the report.
- D-SRC (owner, package 50): "Поскольку все изменения чарника у нас имеют конкретный источник, крайне важно, чтобы они (источники) располагались в расе, классе, предметах, квирках и так далее (по списку). И чтобы изменения были именно там. ПО ДИЗАЙНУ."
- D-SRC2 (owner, package 50): "В крайнем случае статусы. Если способности дают временные изменения, то они создают статус (баф) при применении. Если постоянный бонус, то он просто учитывается. Если включить / выключить, то это по сути баф, который при условиях работает."
  (RULES/catalog.md "Sources by design".)
- Every rule number goes into data: wp/rules_data/constants.json, read via rd.ref / rd.const (ARCH/constants.md, D23).

## Read only what the task needs
| Task | Read |
|---|---|
| any | this file + `Wp_claude/STATUS.md` + `Wp_claude/GOTCHAS.md` |
| any engine mechanism (effects, AC ladder, charges, triggers, catalog, forms, rest ...) | `Wp_claude/ARCH/mechanisms.md` FIRST (one section per mechanism, e.g. `mechanisms.md#effects-and-targets`), then the RULES file it links |
| game mechanics | `Wp_claude/RULES/index.md` (Sections block) + one domain file |
| effects, buffs, durations, charges | `RULES/buffs.md` |
| AC, typed bonuses, morale / attacks, crit, maneuvers | `RULES/defense.md` / `RULES/combat.md` |
| AC ladder (which layer a roll hit) | `RULES/defense_layers.md` |
| HP, balance, pain, mana, overload, comfort | `RULES/resources.md` |
| rest, BP / injuries, OT | `RULES/rest.md` / `RULES/injuries.md` |
| classes, spells cost / gear, weight, base, items | `RULES/classes_magic.md` / `RULES/gear.md` |
| adding a class from an owner text | `Wp_claude/ARCH/class_playbook.md` (steps, checklist, self-review: `Wp_claude/tools/class_check.py`) |
| summons (creature cards, templates) | `RULES/summons.md`, `mechanisms.md#summons`, UI sketch `ARCH/summons_ui_memo.md` |
| training, skills, weapon mastery | `RULES/progression.md`, `RULES/training.md`, `RULES/skills.md`, `RULES/weapons.md` |
| AC cells / doll, slots / spells / stats / crafting | `RULES/ac_zones.md` / `RULES/doll.md` / `RULES/spells.md` / `RULES/stats.md` / `RULES/crafting.md` |
| quirks, courts, lenses / catalogs | `RULES/narrative.md` / `RULES/catalog.md` |
| UI design | `Wp_claude/UI_WISHES.md` + `Wp_claude/ARCH/surfaces.md` |
| architecture, new module | `Wp_claude/ARCH/decisions.md` + topic file in `Wp_claude/ARCH/` |
| ARCH topic files | `mechanisms.md` (every engine mechanism, read first), `app_layer.md` (Session), `view_contract.md` (views, generated), `settings.md`, `constants.md`, `i18n.md`, `panels.md`, `themes.md`, `classes.md`, `doll_hands.md`, `ui_gaps.md` (core gaps of the Classic v2 spec) |
| retired / superseded rules and notes | `Wp_claude/ARCH/rules_archive.md` (search by origin; never load whole) |
| known code vs rules gaps | `Wp_claude/tests/BASELINE_REPORT.md` |
| unresolved choices / closed ones | `Wp_claude/OPEN_QUESTIONS.md` / `Wp_claude/ARCH/decision_log.md` |
| what to do next / finished packages | `Wp_claude/ROADMAP.md` / `Wp_claude/ARCH/history.md` |

Reading rules:
- Big files: search by heading (`grep -n "^#"`) or by id, then read only that section.
- Never load `AUDIT.md` or old docs whole; search by finding id (`A0xx`).
- Of the package reports read only the LAST `Wp_claude/tests/PACKAGE*_REPORT.md`.
- `RULES/skills_list.md` only for catalog work.
- Do not re-read a file you just wrote or edited.
- Screenshots (`Wp_claude/tests/ui_shots/`, owner package 39): in a part that changed the UI open only the shots of
  THAT part, dark theme only, only the ones needed; in a part without UI changes open none.
- During a part run break_check only by id prefix (the full / affected choice at the end: "Testing").
- Never paste long logs into messages or reports, only the summary lines.
- Closed and bulk-confirmed questions: `Wp_claude/ARCH/questions_archive.md` (word for word). It is NOT read in
  normal work; find an entry by id only when the owner asks about it (never load it whole).

## Testing
Anything with numbers or state (formulas, effects, ticks, rest, purchases, save/load) gets a test.
Expected numbers are computed by hand from RULES, never copied from the code's output.
Visual and UX checks are done by the owner by hand.
- All suites of the new code: `python Wp_claude/tests/run_all.py` (one summary line, exit 1 on any failure).
- Break check: `python Wp_claude/tests/break_check.py [id-prefix]` breaks each rule in `Wp_claude/tests/breaks/*.py`
  on a temp copy and confirms a test fails (the working tree is never touched).
- Which break_check run (owner 2026-12-07, replaces the Q314 habit: "если новой механики не было, то нет смысла
  тестировать все, только то что затронуто"): the FULL `break_check.py` only in a package that adds or changes
  engine MECHANICS (new rules / commands / formulas); otherwise (data, catalog entries, docs, UI only, fixes) only
  the affected entries (by id prefix plus every changed entry) and run_all. The report states the mode and why.
- Review scripts (`Wp_claude/tests/review*/`) are ASCII only too: `test_ascii_code.py` scans every file under
  `Wp_claude/tests/`, so a Cyrillic comment there fails run_all.
- The legacy baseline is run separately: `python Wp_claude/tests/test_rules_baseline.py` (known failures in BASELINE_REPORT.md).

## Standard package procedure
1. Start: read STATUS.md, the package text, the RULES sections it names; `git status` must be clean or understood.
2. Code: ASCII only, modules <= 500 lines (split before a file gets near it), commands are the only mutation path,
   base values stored / derived on read, ids made by the program, line endings of edited files unchanged.
3. Tests: numeric tests for every rule (numbers by hand); add a break_check entry for every new rule;
   `run_all.py` shows 0 failures and `break_check.py` shows all caught.
4. Docs: RULES only with the owner's consent (the package text is consent for what it asks); new questions to
   OPEN_QUESTIONS.md; closed ones to the END of ARCH/decision_log.md; one line to ARCH/history.md; update STATUS.md.
5. Commits: logical commits on Rework (code, tests, docs, report), then `git push origin Rework`.
6. Report `Wp_claude/tests/PACKAGE<N>_REPORT.md`, fixed sections:
   Done / Tests and breaks (run_all and break_check lines) / Changes to old rules / Assumptions / Open questions (ids).
7. Final chat message of a package: exactly ONE line, "Готово: <report file name>" (or "Остановлено: <report file
   name>" if a part failed); nothing else (owner, package 40).

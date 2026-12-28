# WIPEFINDER - instructions for Claude (the ONE start file: read nothing else before the task needs it)

Character sheet + desktop overlay for a homebrew PF1-based TTRPG. Python 3, Windows, PySide6. Branch `Rework` only
(never edit `main`). Legacy tkinter code at the repo root is reference only.
Owner is not a programmer: plain Russian words. NEVER ask the owner in the chat (owner, package 40): open questions go
only to `Wp_claude/OPEN_QUESTIONS.md` (new id) and the package report.

## Now
Last package: 94: the new main screen (drawings `Wp_claude/UI/ergo/`, where everything went `Wp_claude/UI/SCREEN_PLACES.md`): blocks `wp/ui/ns_*.py` over
data/layout_spec.json, which screen `wp/ui/screen_pick.py` (setting `screen`, profile field `panels_new`; the former arrangement stays), main mechanics
`wp/app/data/main_mechanics.json`, the card of a number `ns_card.py` / `ns_number.py`, a hit into a thing `wp/app/hit_where.py` (a parry: `rc.thing_ways`),
the setting of a throw `wp/app/throw_way.py`; ten repairs of 93: a shown card follows its number (`hover_card.renew`), a thing is thrown without the group
(`weapon_props.uses`), prices `dc.price`. Quiet windows: WP_SCREEN=new. NO installer unless a task says so; `Посмотреть.bat` (not in git) runs the source with
test heroes. Version 2026.12.28.3. Report `Wp_claude/tests/PACKAGE94_REPORT.md`; open Q678-Q681.
Before it 93: all classes common, a class ability carries slot / mana tables (`Feat.magic`, `wp/model/classes.py`,
`Character.slots_spent`), loading of every crossbow, the dice of this hero (one function for all places), the AC hover as a table, small cards of a hit and
a damage (`wp/app/number_cards.py`), creatures with three actions and a reaction, a parry goes into the weapon (`hit_item`), the common shop of Ranniag
(a script checks its document line by line), a file older than two changes of one entry gets both. Version 2026.12.28.2. Report
`Wp_claude/tests/PACKAGE93_REPORT.md`; open Q667-Q677.
Before it 92: the full test as a player, repairs only (version 2026.12.26.2): a held Ctrl+Z / Ctrl+Y makes every step and draws once
(`wp/ui/undo_keys.py`, `undo(times)`); the creation offers the classes of the rule set; a set of abilities to choose from needs its words
`creation.group.<id>`; `cw.pair` = a word with its field. Tools `tests/walkthrough/p92_five.py`, `tests/live/p92_mouse.py`, `tests/live/p92_heroes.py`. Report
`Wp_claude/tests/PACKAGE92_REPORT.md`; open Q663. The day: `Wp_claude/tests/DAY_2026-12-26.md`.
Before it 88: the classes Skaut and Rejndzher (levels 1-6): extra damage of an attack (`wp/model/strike.py` `addon`, `strikes.label`), a pool the
fight changes (`wp/model/gauge.py`, `wp/ui/combat_gauge.py`, `wp/commands/gauge_cmds.py`), the bound animal (`wp/model/creature_bond.py`,
`wp/ui/bond_block.py`); ARCH/mechanisms.md (section of package 88), RULES/classes.md. A page of the tabs keeps its scroll (`work_tabs.in_place`). Report
`Wp_claude/tests/PACKAGE88_REPORT.md`; open Q650-Q662.
Before it 87D: the weapon groups of Godbound (`wp/catalog/data/weapon_groups__godbound.json`, `weapons__godbound.json`; documents word for word
`RULES/classes_src/weapons_godbound.txt`): a line changes its weapon (`wp/model/weapon_props.py`), loading and the buttons after an attack
(`wp/commands/weapon_cmds.py`, `strikes.after_buttons`, `wp/ui/weapon_ask.py`), new fields of a technique (`wp/model/maneuver_records.py`; ARCH/mechanisms.md
"Weapon groups with mechanics of their own"). The list of the owner is a test (`tests/model/test_p87d_weapons.py`, `tests/data/p87d_list.txt`). Report
`Wp_claude/tests/PACKAGE87D_REPORT.md`; open Q642-Q649.
Before it 87C: the base of Godbound: templates (a family and an order, tiers paid by EXPERIENCE: `wp/catalog/data/templates__godbound.json`,
`wp/model/template.py`, `template_build.py`, `wp/app/template_data.py`, `wp/ui/template_block.py`; RULES/creation.md "Templates"); a group as a gift = ONE rule
`wp/model/group_gift.py`; what the catalog shows + `instead_of` (`wp/app/module_view.py`); styles sleep over a switch of the rule set (`wp/model/asleep.py`);
the size in the dice (`body_view.die_steps`); questions of a press `wp/ui/press_ask.py`. A reminder is given by its FULL i18n key. Report
`Wp_claude/tests/PACKAGE87C_REPORT.md`; open Q635-Q641.
Before it 91: the damage and the healing of the spells (`wp/app/spell_throws.py` = the one place that knows the throws of a spell;
data made by `tools/make_spell_damage.py`, every sentence in `tests/data/spell_damage.json`); the long rest fills every RESOURCE; the AC of a
creature (`wp/model/creature_ac.py`, `loses_dex`); no words of the makers in a shown text (`wp/catalog/maker_words.py`); ticks of a cast
(`at_cast`, `wp/commands/cast_more.py`); the head in two rows; a technique with "no roll" throws only its own dice. A shipped class / race
ability changed = `tools/make_entry_changes.py`. Report `Wp_claude/tests/PACKAGE91_REPORT.md`; open Q629-Q634.
Before it 90: the crash test and four heroes played from zero with the mouse, repairs only (data files are read once; the whole catalog of the spells tab is drawn only when it changed; closed windows
are deleted; `tests/live/p90_*`, `fast_series.py`, `creation_sweep.py`; an entry that pays = `actives.spend`, never a free trigger beside it;
two of one name in a list to choose from = `quick_more.numbered`). Report `Wp_claude/tests/PACKAGE90_REPORT.md`; closed.
Before it 89B: the class Mekhanik (Godbound): options by points (`wp/app/options_view.py`, `wp/ui/options_dialog.py`,
`wp/app/data/option_groups.json`), a mode shared with a creature, things in its hands (`wp/model/creature_gear.py`), cards that keep themselves /
pay / name their most; the factory of the professionalism; entries `wp/catalog/data/class_abilities/mekhanik.json`. A message
line goes with the next change of the hero (`cp.outdated`). RULES/classes.md "Mekhanik", RULES/summons.md. Report
`Wp_claude/tests/PACKAGE89B_REPORT.md`; open Q617-Q620, Q622-Q624.
Before it 89A: creatures are played (portraits `wp/ui/creature_strip.py`, card `creature_card.py`, presses `creature_play.py`,
short things `creature_ref.py`, cells `wp/app/creature_cells.py`; a card that follows its ability `wp/model/creature_live.py`; commands
`wp/commands/creature_cmds.py`; RULES/summons.md "Playing a creature"). Report `Wp_claude/tests/PACKAGE89A_REPORT.md`; open Q611-Q615.
Before it 87B: gifts of the GM ONLY in the creation (`wp/app/creation_gifts*.py`, the mark gm of the draft; a ready hero is changed
in the editor mode); the wheel of the attacks in three parts (`wp/app/strike_wheel.py`); the double attack from either weapon
(`wp/model/twf.py`); a style = a list of weapons (`wp/model/mastery.py`); the quick panel holds anything (`wp/app/quick_more.py`),
hands and sets (`wp/commands/arm_cmds.py`); `Status.standing`; the tag "attack" of a spell / ability (`counts_attack`,
`wp/model/throws.py`); a NEW STORED FIELD = `python Wp_claude/tools/make_full_samples.py`; names a module uses:
`tests/test_known_names.py`. Report `Wp_claude/tests/PACKAGE87B_REPORT.md`; open Q604-Q610.
Before it 87A2: an ability works by ONE press and gives data, never code by its name (`wp/model/grades.py`, `throws.py`,
`wp/commands/press_cmds.py`; a changed shipped entry needs its old form in `wp/rules_data/entry_changes.json`, read by
`wp/storage/entry_fill.py`); gifts of the GM in the creation (`wp/app/creation_gm.py`); `Spell.hit` = two throws and two cells
of the wheel; the ways of moving = `wp/rules_data/moves.json`; settings are repaired in ONE place (`wp/settings/heal.py`, a
sample per release in `tests/samples_settings/`); the trace of a crash `wp/app/crash_trace.py`; random presses
`tests/live/random_press.py`. Report `Wp_claude/tests/PACKAGE87A2_REPORT.md`; open Q584-Q588, Q590, Q592-Q600.
Before it 87A: the damage is a throw of its own (`wp/app/strikes.py`, `wp/model/strike.py`), movements of the round
(`wp/model/movement.py`), the wheel of the attacks (`wp/app/strike_wheel.py`). Before it 86: throws into Roll20 by a click (`wp/roll20/`, own browser window), words of a rule set
(`wp/i18n/names.py`, marks `{~balance.gen}`), the module filter (`wp/app/module_view.py`), «Тренировка» = one table and
the tab «Даунтайм» (`wp/app/actions.py`, `wp/ui/action_table.py`), the card «Профессионализм» with the tower
(`wp/ui/prof_card.py`, `wp/app/data/prof_card.json`, `wp/model/tower.py`), themes Light / Grey-blue. Report
`Wp_claude/tests/PACKAGE86_REPORT.md`; open Q576-Q581 (+ Q564-Q575). Before it 85: a weapon with its own name continues its style (`wp/model/mastery.py`), the three styles of Ranniag,
the organisation «Малефикус», goods of six shops (files `wp/catalog/data/<kind>__ranniag.json` beside the main file of
the kind, `wp/catalog/store.py`; entry field `organisation` = the brand comes with the thing). Report
`Wp_claude/tests/PACKAGE85_REPORT.md`; open Q495, Q564-Q575. Before it 84: the combat log with the undo of ONE line
(`wp/commands/fight_turn.py`, `wp/app/steps.py`, `wp/ui/fight_log_window.py`), organisations of Ranniag
(`wp/model/organisations.py`, `wp/ui/stamp.py`; RULES/modules.md), a status for N attacks, a group that follows its
catalog (`wp/app/group_follow.py`). A NEW library module in wp/ makes the update installer refuse (ARCH/build.md).
Before it 83: special attacks (`wp/model/special.py`, `wp/commands/special_cmds.py`), style level lines + stance
price + the start-of-combat strip, actions spent by the press, the aimed / aggressive attack and ten maneuvers for
everybody (`wp/model/standard.py`), the outer circle of the wheels (never «кольцо»; `wp/app/radial_ways.py`,
`wp/ui/radial_ring.py`; ARCH/mechanisms.md "Ways of a wheel item").
Before it 82: the window «Создание персонажа» (RULES/creation.md, ARCH/creation.md: a draft = a list of choices
built by the program's own commands `wp/app/creation.py`; `wp/ui/creation_*.py`; preview on a copy; drafts in
`characters/drafts/`; «Создать» burns the training left). Before it 81: small rule corrections, the AC hover (`wp/app/ladder_text.py`),
stacks of a status and «Уязвимость», six wheels F1-F6, the name «1.0 Демо» (`wp/legal/build.json`, never call anything
else v1.0), the two setups. Before it 80: installable program (`Wp_claude/tools/build_exe.py --installer`,
ARCH/build.md), data beside the exe (`wp/app/paths.py`), log, `--selftest`, files of a released version open later
(ARCH/compat.md).
Before it 79b: «Создать...» (a chooser, a form per type: `wp/app/create.py`, `wp/ui/create_dialog.py`), own styles = weapon
groups (`wp/model/group_sources.py`), the catalog list by kind, small icons (`wp/app/icons.py`; game-icons CC BY 3.0 in
`wp/legal/`), copying rolls for Roll20 (`wp/app/roll_text.py`, `wp/ui/roll_copy.py`; in combat copying an attack IS the
attack, out of combat only a copy), iteration +0 / -5 / -10 / -20 and the last stays (`wp/model/iterative.py`), a free
attack on a reaction square. Before it 79: radial menus («Круговое меню», data per character, `wp/app/radial.py`,
`wp/ui/radial_window.py`, `hold_keys.py`, NO keyboard hook; `menu:<id>` in the one key table; ARCH/settings.md), big tabs
take a small window by themselves (`wp/ui/big_tabs.py`). Before it 78: weapon mastery (-4 or nothing,
`wp/model/mastery.py`), items shared by code (RULES/gear.md "Item codes"), the characters window, licenses (`wp/legal/`).
Never say «кольцо» about the menu.
Before it 77: the FINAL CHECK. Every requirement with its state: `Wp_claude/tests/CHECK77_MATRIX.md`; the player who
uses everything through the window: `CHECK77_PLAY.md` (scripts tests/walkthrough/p77_*.py, live keys tests/live/live_keys.py). A natural
attack is configured like a weapon attack (RULES/combat.md "Natural attacks"); the keys of the cells are Ctrl+Shift+digit (Ctrl+Alt =
AltGr); a form never changes what it did not touch. Before it 76 (old saves are not read; ONE table of keys: `wp/settings/keys.py`,
ARCH/settings.md "Hotkeys"; LITE pages: `wp/ui/lite_pages.py`, ARCH/surfaces.md "Lite", `Wp_claude/LITE.md`; natural attacks:
`wp/model/natural.py`), 75 (design profiles by character: `wp/settings/designs.py`; a
cast and its status in one record, NO macros: RULES/buffs.md "How a status starts"), 74 (the quick panel: ARCH/surfaces.md; DR
bypass by type), 73 (the damage window, `take_hit`: ARCH/mechanisms.md#hits-and-one-time-changes), 72 (statuses by source kind,
«балк»), no package 71, 70 (the main window: board.py over data/layout_spec.json).
The owner declared the name of the release: «1.0 Демо» (package 81); no other version name.
The look: `Wp_claude/UI/DESIGN_SYSTEM.md` is the source of truth; where they differ,
`UI/DESIGN_DECISIONS_2026-12-22b.md`, `_2026-12-22.md`, `_2026-12-21b.md`, `_2026-12-21.md`, `_2026-12-17b.md`, `_2026-12-17.md`, `_2026-12-15.md` and `UI/DESIGN_ADDENDUM_1.md` win; stages 0-2 and 4 done; a block is placed by
layout_spec.json and measures itself. Sizes: `tools/ds_look_shots.py --check` (no text < 12 px, no
control < 24, no cut word). A NEW button / window / command needs a row in `UI/inventory_rules.json` +
tools/make_ui_inventory.py (test_p65a). Next: the owner installs it, makes a style and fights; stage 3 (component gallery) is not started on its own. Update this block every package.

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

## Where to look (by task; read the named SECTION)
| Task | Read |
|---|---|
| any engine mechanism | `Wp_claude/ARCH/mechanisms.md#<section>` first, then the RULES file it links |
| which rule is in force | `Wp_claude/RULES/CURRENT.md` |
| game rules | `Wp_claude/RULES/index.md` (Sections block) + one domain file (buffs, defense, combat, resources, rest, injuries, classes_magic, classes, gear, progression, training, skills, weapons, spells, stats, narrative, catalog, modules, summons, items_tabs, creation) |
| adding a class | `Wp_claude/ARCH/class_playbook.md`, `Wp_claude/tools/class_check.py` |
| UI | `Wp_claude/UI/DESIGN_SYSTEM.md` (by section) + `UI_WISHES.md` + `Wp_claude/ARCH/surfaces.md`; views: `ARCH/view_contract.md` (generated, by view) |
| architecture | `Wp_claude/ARCH/decisions.md` (D1-D44) + topic file (app_layer, settings, constants, i18n, panels, themes, classes, doll_hands) |
| open / closed questions | `Wp_claude/OPEN_QUESTIONS.md` / `ARCH/decision_log.md` (grep the id) |
| plan / done packages | `Wp_claude/ROADMAP.md` / `ARCH/history.md` (grep the package) |
| build, installer, where data is | `Wp_claude/ARCH/build.md`; saved files: `ARCH/compat.md` |
| player walkthrough, gaps | `Wp_claude/tests/PLAYER_WALKTHROUGH.md`, `WALKTHROUGH_51.md`, `GAPS_50.md` |
| legacy gaps | `Wp_claude/tests/BASELINE_REPORT.md` |

## Testing
- Anything with numbers or state gets a test; expected numbers by hand from RULES, never copied from the code output.
- All suites: `python Wp_claude/tests/run_all.py` (parallel, one summary line, exit 1 on a failure; `--serial` for
  debugging, `--jobs N`, `--times`).
- Break check: `python Wp_claude/tests/break_check.py [id-prefix ...]` (parallel, `--serial`; temp copies; the tree is never touched). FULL run only
  in a package that adds or changes engine MECHANICS (owner 2026-12-07); otherwise the affected entries (id prefix +
  every changed entry) and run_all; the report says which mode and why. A new rule gets a breaks/*.py entry.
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

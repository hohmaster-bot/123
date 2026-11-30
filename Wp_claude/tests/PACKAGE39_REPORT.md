# Package 39 report - catalog take / buy / filters, race abilities as entries, small fixes, UI audit

Parts P1-P4; one section per part under each fixed heading. Owner away: choices not in RULES / UI_WISHES / the
package text are written as open questions (Q301 and later).

## Done
- P1 (small fixes; decisions 1, 6, 7, 8, 9):
  - Screenshots (decision 1): .claude/settings.json no longer denies Read of tests/ui_shots/** (the denies of
    TRANSLATION_TODO.md and AUDIT.md stay); CLAUDE.md "Reading rules": in a part that changed the UI only the shots
    of that part, dark theme, only the needed ones; none in a part without UI changes.
  - Notes without the editor mode (decision 6): View > "Заметки «!»..." (menu.notes, ru / en) opens the notes part
    alone (wp/ui/notes_dialog.py, a SizedDialog "notes" around the same NotesPanel); the layout editor keeps its own.
  - Banner of Blood (decision 7): the Mordon type 3 history has the two const effects of Wall of Bones
    (comfort.fight_minus +1, comfort.fight_max -1); its buy-out (400) has the reverse pair. Texts unchanged.
  - UI_WISHES 13a: the menu item and the future wish "a note on any element of the screen, never on empty space";
    new 13b "Edit anything" (decision 8, future wish, pointing at the P4 audit tables).
  - Questions: Q289, Q290 (decision 9: stay as they are), Q294 (decision 7), Q299 (decision 8) closed in
    ARCH/decision_log.md; their entries moved word for word to ARCH/questions_archive.md "Moved in package 39 P1".
- P2 (catalog sources and filters; decisions 2, 3; D38):
  - Every shipped catalog file has a top field source {id, name, name_i18n}: the single-file kinds "Базовые" (core),
    the module files of races / trainings "Ранниаг" (ranniag) and "Godbound" (godbound). store.Catalog keeps the
    label of the file (source), of every module file of a folder kind (entry_sources, labels); a user file keeps its
    label on save; a user file without one is "user" ("Свои"); catalog_create takes the label name (source).
  - wp/catalog/catalog_index.py (Qt-free): rows with their source (an override keeps its shipped label), the labels
    found in the loaded files, the two filters (source, type; "" = All) plus a text search, the warnings (module tag
    vs file label). The view catalogs takes source / kind / text; ui_data.catalog_index for the window.
  - The catalog window: two combos SOURCE ("All sources" + the labels) and TYPE ("All types" + every kind); columns
    id, name, type, source, layer; warnings under the summary.
- P3 (race abilities as entries, Buy / Add; decisions 4, 5; D38):
  - Data move by Wp_claude/tools/move_race_abilities.py (kept as the record; it checks that every race resolves back
    to exactly the old entry before it writes): 77 abilities (Ranniag 65, Godbound 12) in
    wp/catalog/data/race_abilities/<module>.json, each with race = its race; a race lists its abilities by
    reference. Two ids were used by several races (vanguard: moon / silver elf; universality: three Godbound races):
    the later races got the catalog id <id>_<race> with ability_id = the old id (the character gets the same id).
  - wp/catalog/race_catalog.py resolves a race (ui_data.catalog_entry), so take_race / change_race, the snapshot and
    the Race tab are unchanged; an inline ability (older user race file) still works. The effect editor edits race
    abilities in the catalog too.
  - Commands catalog_buy / catalog_add (wp/commands/catalog_take_cmds.py): Buy pays the training price (race
    abilities price, feats cost, trainings price per unit) and checks needs / limit / unlock; Add is free with no
    conditions (journal result added=free). Kinds and price fields are data (catalog_schemas.json "take"). Sources
    race:<race> for a race ability, catalog:<id> otherwise. Topics all; journal kinds purchase / edit.
  - The catalog window: Buy / Add / Effects; Buy / Add greyed with the reason on hover by a dry run
    (ui_data.catalog_offer); a race ability shows its race in the name ("... (раса: Мордон)"). Shot
    tests/ui_shots/catalog_dark.png (dark only).
  - A saved character fixture made at the start of P3 with the old data (tests/model/data/saved_p38_mordon.json).
  - Found by the new random order of test_topics: set_charges can change the rest panel; topic rest added.
- P4 (UI audit; report only, two one-line fixes): a headless walk (a script in the session scratchpad, not
  committed) clicked every menu item, every block button and every tab button of the Classic window on the demo
  character and on a fuller one (race, feat, item, status, skill, training, drive), recording exceptions, refusals
  and journal changes: no exception anywhere. Two broken things with a one-line cause were fixed (tests
  app/test_audit39.py): the unarmed attack button of the combat block (use_attack looked only at stored records:
  "no attack record unarmed"), and the drive +1 / -1 refusal that showed the raw key reason.not_enough_comfort (no
  text in any language; now ru / en, and a scan checks every refusal reason has a text). The tables follow.

### Audit table 1: menu items, buttons, tabs (Classic window)
| place | button / item | works / stub / broken | why / what it needs |
|---|---|---|---|
| menu Character | New demo character, Open..., Save, Save as..., Exit | works | file dialogs (Open, Save as) checked in code (not clicked headless) |
| menu View > Theme | Dark, Light, Grey-blue, Follow the system | works | |
| menu View > Language | Russian, English | works | |
| menu View > Scale | 80 ... 150 % | works | |
| menu View | Theme editor..., Editor mode | works | |
| menu View | Layout editor... | works | greyed outside the editor mode (as designed) |
| menu View | "!" notes... | works | new in P1 |
| top menu | Settings, Catalog | works | own windows |
| menu Help | Show hints again | works | |
| experience strip | Level up | works | asks first (1000 xp), then the HP roll dialog |
| experience strip | Experience log | works | greyed while the log is empty |
| resources | Take damage, Heal, Damage to balance | works | amount from the field |
| resources | -1 / +1 per resource, overload - / + | works | |
| resources | a click on a tube | works | the value editor |
| resources | Understood! | works | one-time hints |
| statuses | All, Active, Favourites | works | filters |
| combat | Start combat, Zero initiative, End of cycle | works | |
| combat | action / reaction squares, restore | works | |
| combat | attack buttons | was broken, fixed | the default unarmed attack was refused (P4 fix) |
| combat | quick cells | stub (empty) | empty cells until a quick action is set (custom buttons) |
| identity / parameters / AC / reminders / favourites / rerolls | cells, reminder buttons, reroll spend | works | a cell click = Sources dialog (editor mode: manual rows) |
| tabs bar | + row, - row, Pin rows | works | |
| tab Combat | - | works | the combat block itself (no page) |
| tab Journal | Undo, Redo, Add note, kind filter, text filter | works | Add note refuses an empty text (message) |
| tab Skills | +1 rank, Expand | works | no button to ADD a skill here: only through the catalog (Add) |
| tab Feats | To favourites, Trigger, Link to the holder, Effects, condition switches | works | Trigger does nothing on a feat without triggers |
| tab Race | Take race, Change race, Take the ability | works | resolved race entries (P3) |
| tab Class | - | stub | placeholder (the Class tab is not built: package boundary) |
| tab Injuries | Take an injury, Effects | works, vague message | with too little OT the refusal says only "invalid value" (core raises a ValueError without a reason id; not a one-line fix) |
| tab Drives | +1 level, -1 level | was broken (text), fixed | raw key reason.not_enough_comfort (P4 fix) |
| tab Drives | add / edit / remove a drive | missing | no button: drives only from the demo / commands |
| tab Narrative | Add, Set the text, Close / reopen, Remove | works | |
| tab Inventory | Wear, Take off, Effects, Expand | works | no Remove / Edit of an item, no doll view of the slots here |
| tab Training | Buy the item qualification, Show locked, Buy units, Expand | works | the other purchases (stats, skills ranks, HP, base slots, grades, languages ...) have commands but no buttons |
| tab Rest | Short rest, Long rest | works | |
| window Settings | Theme editor..., Layout editor..., Restore the default profile, Show all hints again, the setting fields | works | |
| window Catalog | Source, Type, Buy, Add, Effects, Expand | works | new in P2 / P3; no text search field, no new / edit / delete / import / export of entries |
| dialogs | Sources, value editor, layout editor, notes, theme editor, effect editor | works | (packages 34-38, P1) |
| look | disabled buttons in the dark theme | works, hard to see | a greyed Buy looks almost like an enabled one (theme tokens of disabled buttons) |

### Audit table 2: cannot be edited in the UI yet
| value | where it would be edited | what is missing |
|---|---|---|
| comfort (current) | resources block | NOT shown and NOT editable in the resources block of the default profile (the block shows HP, balance, spirit, mana and pools; resources.json order); only a number in the Training tab summary; the core can set it (restore / set_value "comfort") but no row / button calls it |
| comfort max, attention, OT, training points, XP | resources block / Training tab / strips | read-only numbers; no editor field (commands exist: set_value, edit_sheet, add_experience) |
| character name, level, stats, size, speed, languages | identity block / a sheet editor | no sheet editor dialog (edit_sheet / edit_ability exist) |
| names, texts, short names of taken records (feats, items, statuses, quirks, injuries, drives) | the tabs | no rename / text edit (edit_entry exists), except Narrative notes |
| prices, charges, usage, rerolls of taken records | Feats / Inventory tabs | only effects are editable (effect editor); charges are spent / restored, not their max |
| catalog entries: any field but effects (name, text, price, cost, needs, race, weights, damage ...) | catalog window | catalog_edit_entry exists; no form; no new / duplicate / remove / reset / import / export buttons |
| race entry fields (speed, type tags, languages, abilities list) | catalog window / Race tab | no editor |
| item fields (weight, slot, hands, quantity, hp, durability) | Inventory tab | no editor; no remove of an item |
| feat fields (flags, stance, granted maneuvers) | Feats tab / catalog | no editor |
| rule constants (constants.json, const:<id>) | Settings / Sources dialog | only as effects (const targets) and manual Sources rows; no list editor of the rules settings (set_rule_setting exists) |
| skill catalog templates, weapons, weapon groups, armor / shields, spells, classes | catalog window | listed only (Add not possible for most: Q304) |
| attack records, maneuvers, stances | combat tab | no editor (add_attack, add_maneuver exist) |
| pools (create / edit / remove) | resources block | own pools from data; no editor (add_pool / edit_pool exist) |
| the d20 history table and other texts of the owner | catalog | read-only text |
| layout | layout editor | works (blocks, columns, sizes, tab rows, notes); free placement only in Lite (not built) |
| notes on single elements | layout / any element | future wish (UI_WISHES 13a) |
| themes, fonts, scale, language | theme editor / settings | works |

## Tests and breaks
- P1: run_all: suites 109, passed 109, failed 0. break_check (full run): entries 582, caught 582, missed 0. New
  suites model/test_pkg39a.py (4 cases), ui/test_p39a.py (2); 4 breaks in tests/breaks/pkg39.py. Updated break entry:
  p38-data-wall-minus (its pattern was no longer unique: Banner of Blood now has the same effect lines).
- P2: run_all: suites 111, passed 111, failed 0. break_check (full run on the P2 tree): entries 593, caught 592, missed 1 (p18-unknown-top-kept, see below). New suites
  model/test_pkg39b.py (13 cases), ui/test_p39b.py (1); 11 breaks. Updated break entry: p18-unknown-top-kept (P2
  really changed its target line, store.to_data; found by the full run, fixed in P4).
- P3: run_all: suites 112, passed 112, failed 0. break_check (full run on the P3 tree): entries 609, caught 608, missed 1 (the same p18 entry, fixed in P4). New suite
  model/test_pkg39c.py (21 cases), ui/test_p39b.py +2 cases (take, shot); 16 breaks. Updated: the 17 data entries of
  packages 36-39 whose ability lines moved to race_abilities/*.json (same lines, 2 spaces less indent); the P2
  counts (231 entries with the race abilities); the race tests of packages 36-38 load the races resolved
  (rcat.shipped()) with the same numbers; test_p38a reads the ability from race_abilities.
- P4: run_all: suites 113, passed 113, failed 0. break_check (full run, final): entries 611, caught 611, missed 0. New suite app/test_audit39.py (4 cases); 2 breaks.

## Changes to old rules
- P1 (owner consent): RULES/races.md "Package 39" (Banner of Blood comfort per fight). No other RULES change.
- P2 (owner consent): RULES/catalog.md "Sources and filters". New top field source of a catalog file (unknown top
  fields are still dropped); the view catalogs has params.
- P3 (owner consent): RULES/races.md "Package 39" (race abilities as entries), RULES/catalog.md "Buy and Add". New
  catalog kind race_abilities; a race entry's abilities are references; new commands catalog_buy / catalog_add.
- P4: none in RULES. use_attack accepts the default unarmed record; a new refusal text.

## Assumptions
- P1: the Banner buy-out gives the normal comfort per fight back (as the Wall of Bones buy-out does; decision 7
  "exactly like Wall of Bones"); the owner's texts of the two abilities are not reworded.
- P2: Q301 (one user file per kind; "user" label; override keeps the shipped label), Q302 (All types; no text field).
  The P2 tests count "Ranniag + races" (9) because the race abilities became entries only in P3; P3 adds
  "Ranniag + race abilities" = 65.
- P3: Q303 (type 5 has no price: Buy is tested on its buy-out), Q304 (the kinds that can be taken, training points
  only), Q305 (a single ability does not bring the race statuses; feat source catalog:<id>; shared ids), Q306 (race
  abilities editable in the catalog).
- P4: "works" = no exception and the intended command or a clear refusal; dialogs with a file chooser were checked in
  the code only.

## Open questions (ids)
- P1: none new; closed Q289, Q290, Q294, Q299.
- P2: new Q301, Q302.
- P3: new Q303, Q304, Q305, Q306.
- P4: none new (the audit tables are the list of what is missing).

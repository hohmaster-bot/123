# Package 41 report - "edit anything": the generic form editor, the sheet, taken records, catalog entries, rule constants, pools / attacks, training buttons

Parts P1-P5; one section per part under each fixed heading. Owner away: choices not in RULES / UI_WISHES / the package
text are written as open questions (Q315 and later).

## Done
- P1 (the generic form engine and the sheet editor; decisions 1-4, D40):
  - wp/app/forms.py (Qt-free): the fields of a form come from data (wp/app/data/forms.json: the field names of the
    sheet and of each record form, enum / catalog-reference sources, long texts, limits; catalog_schemas.json for
    catalog entries); the kind from the stored type (typecheck hints): int with limits, number, text, long text,
    formula (the formula checker), bool, list of texts, enum, reference (a chooser of catalog ids). parse() checks a
    field and gives the message key; plan() checks EVERY field first and turns the changed ones into commands;
    apply() runs them (journal, undo).
  - wp/ui/form_dialog.py: one dialog for every form (the widget by the field kind; a bad field shows its message,
    nothing is saved). Menu Character > "Лист персонажа..." (only in the editor mode): the name (the file name), the
    six stat bases, level, size, base speed, training points, OT, attention, comfort max bonus, base slots, hit die,
    HP / balance / BP bonuses, reactions, OV, add experience, languages. Shot tests/ui_shots/sheet_editor_dark.png.
  - Q307 closed (decision 4; the data has Azana HP +12).
- P2 (taken records; decision 1): forms.json lists the editable fields of feats / abilities, items, statuses, quirks,
  injuries, drives (and pools, attacks, maneuvers for P4); nested fields of an optional record (usage.charges_max,
  usage.recharge) build the record when set; an optional yes / no (item durable) has the choice "not set"; the
  current value of an enum is always kept; one edit of a record = one edit_entry (one undo step). UI: "Изменить" in
  the Feats, Inventory, Race, Narrative, Injuries and Drives tabs and per status in the statuses block (editor mode
  only); the Drives tab has "Новый драйв" (add_drive, then its form) and Remove (remove_drive). A skill is added by
  the catalog Add (package 39, catalog_add kind skills): no new button.
- P3 (catalog entries; decision 1): the catalog window (editor mode only) has Edit (the generic form of the
  entry: the fields of catalog_schemas.json, effects excluded), New entry (the type of the filter, into the user file
  of the chosen source: catalog_add_entry path), Duplicate (the copy stays in the file of its source), Delete (user
  entries only: catalog_remove_entry user_only; a shipped entry: refusal shipped_entry), Reset, Export file / Import
  file (wp/app/catalog_files.py: the user file of the chosen source copied out; a file read in becomes a new user
  file <kind>__<label>.json, ids already present renamed and listed). RULES/catalog.md "Editing the catalog".
- P4 (rule constants, pools, attacks; decision 1): Settings window > "Константы правил..." (editor mode, with a
  character): wp/ui/rules_dialog.py over the Qt-free wp/app/rule_constants.py: every rule setting of the character
  (181: rule switches and the numeric constants) with its default, value and "changed", a search by name or id, Set
  (the value checked like a form field, then set_rule_setting) and Default (reset_rule_setting). Character > "Пулы,
  атаки, приёмы..." (editor mode): wp/ui/records_dialog.py: a list per kind with Add (add_pool / add_attack unarmed /
  add_maneuver, then the generic form), Edit (the form; pool max is a formula checked by the formula checker) and
  Remove (remove_pool / remove_attack / remove_maneuver). Stances are feats: the Feats form has "stance".
- P5 (the training purchase buttons; decision 1; normal play): the Training tab has a purchases row
  (wp/ui/purchase_bar.py over the Qt-free wp/app/purchases.py and the data list wp/app/data/purchases.json): every
  training purchase that has a command (stat +1, skill rank +1, promote a skill, HP +1, base slot, reaction,
  attention course, weapon grade, combat basics, shield / armor grade, learn a language, make a language native, a
  new seed, sprout a seed) with its choice (a stat, a skill, a weapon, a language, a seed or a typed name), the price
  (a dry run of the command: the rule stays only in the command) and Buy, greyed with the refusal on hover.

## Tests and breaks
- P1: run_all: suites 123, passed 121, failed 2 (TRANSLATION_TODO.md not regenerated; a
  number 4 (text box lines) in form_dialog.py -> moved to forms.json long_text_lines) -> run again: suites 123,
  passed 123, failed 0. break_check p41: entries 8, caught 8, missed 0. New suites model/test_pkg41a.py (12 cases),
  ui/test_p41a.py (3); 8 breaks.
- P2: run_all: suites 125, passed 125, failed 0. break_check p41-record p41-ui-edit p41-ui-drive: entries 5, caught 5, missed 0. New
  suites model/test_pkg41b.py (8 cases: rename -> sheet and Sources rows, charges 3 -> 5 and the long rest refill,
  load 10 -> 60 L, drive add / edit / limits, status / quirk, an optional yes / no, every form saved unchanged runs
  nothing), ui/test_p41b.py (2); 5 breaks.
- P3: run_all: suites 127, passed 127, failed 0. break_check p41-cat p41-ui-cat: entries 7, caught 7, missed 0; two older entries whose
  lines changed in P2 were found by the pattern check and retargeted (p40-ui-remove-visible: the Remove / Edit
  visibility loop; p41-form-enum: the enum check keeps the current value): entries 2, caught 2. New suites
  model/test_pkg41c.py (6 cases), ui/test_p41c.py (2); 7 breaks.
- P4: run_all: suites 129, passed 129, failed 0. break_check p41-rules p41-ui-records: entries 6, caught 6, missed 0. New suites
  model/test_pkg41d.py (4 cases: comfort per fight 4 -> 3 -> 4 by the constant, a bad value, the pool Ki 3 -> 0 ->
  3 by the short rest and a bad formula, an attack record and a maneuver), ui/test_p41d.py (3); 6 breaks.
- P5: run_all: suites 131, passed 131, failed 0. break_check p41-buy p41-ui-buy: entries 4, caught 4, missed 0. New suites
  model/test_pkg41e.py (5 cases: the hand prices 150 / 400 / 100 / 30 / 200, buy and undo, not enough points, a
  choice needed, every purchase is an existing command), ui/test_p41e.py (2); 4 breaks.
- Final (the whole package): run_all: suites 131, passed 131, failed 0. break_check (full run, once at the end,
  Q314): entries 665, caught 665, missed 0.

## Changes to old rules
- P1: none in RULES. New data file wp/app/data/forms.json; new decision D40.
- Docs: STATUS, ROADMAP, ARCH/history.md, D40, decision_log (Q307 closed; moved word for word to
  ARCH/questions_archive.md "Moved in package 41"), OPEN_QUESTIONS Q315-Q320, TRANSLATION_TODO.md, view contract,
  REVIEW_PACK. Commits: one per part (P1-P5) plus this docs / report commit.
- P2: none in RULES.
- P3 (owner consent): RULES/catalog.md "Editing the catalog". catalog_add_entry takes path, catalog_remove_entry
  user_only; catalog_duplicate_entry keeps the file of its source.
- P4: none in RULES.
- P5: none in RULES.

## Assumptions
- P1: Q315 (the new editors only in the editor mode; the gate is in the UI), Q316 (the name = the file name, no undo;
  "add experience"; languages as a list; one undo step per changed command; enum values show their ids).
- P2: Q317 (which fields of each record are in its form; a renamed record keeps its id; the Sources rows of an
  effect use the record name; drive Remove = remove_drive; injuries have Edit only: their removal stays the healing
  flow).
- P3: Q318 (New entry goes to the user file of the chosen source, else <kind>.json; an imported file keeps its own
  label, two files may share a label; the renamed ids follow the program id rule <id>_2; Export needs a user source
  chosen; the effects of a new entry are added afterwards with the effect editor).
- P4: Q319 (the constants list shows every rules-domain setting, switches included; lists / tables are typed as data
  text; a new attack record starts unarmed with Unarmed combat and is then edited in its form; the pool form edits
  through edit_entry, its restore rule from the list of the core).
- P5: Q320 (the purchases with a structured input are not in the row: professionalism, spell learning and upgrades,
  a maneuver purchase, the comfort exchange and the attention conversions; the language purchase is one project and
  not native; the price is what the dry run spends).

## Open questions (ids)
- P1: new Q315, Q316; closed Q307.
- P2: new Q317.
- P3: new Q318.
- P4: new Q319.
- P5: new Q320.

### Cannot be edited in the UI yet (after package 41; the audit table 2 of package 39 updated)
| value | where it would be edited | what is still missing |
|---|---|---|
| comfort (current), HP, balance, spirit, mana, pools (current) | resources block | done (value editor; comfort since package 40) |
| comfort max, attention, OT, training points, XP, name, level, stats, size, speed, languages | sheet editor | done (P1; XP as "add experience", the name = the file name) |
| names, texts, prices, charges, flags of taken feats / items / statuses / quirks / injuries / drives | the tabs, Edit | done (P2); the triggers and rerolls of a record are not in the form (data lists) |
| catalog entries: every field but effects; new / duplicate / delete / reset / import / export | catalog window | done (P3); list and table fields (abilities of a pack, triggers, usage) are typed as data text, no dedicated widget |
| race entry fields | catalog window | done through the race abilities / packs entries (P3) |
| rule constants (const:<id>) | Settings > Rule constants | done (P4) |
| pools, attack records, maneuvers, stances | Character > Pools, attacks, maneuvers / Feats form | done (P4) |
| the training purchases with a command | Training tab | done for the simple ones (P5); professionalism, spells, spell upgrades, maneuver purchase, comfort exchange, attention conversions still have no button (Q320) |
| triggers, rerolls, held-by links of a record | a record form | rerolls / triggers have no form (only data); held by is set in the Feats tab (Link) |
| items: hidden properties, damage dice, weapon groups of an item | Inventory Edit | not in the form (the item form has no list widgets for them) |
| skills: tier, ranks by hand | Skills tab | ranks only by purchase; the record has no form (skills are keyed by name) |
| spells | Spells | no spell tab / form yet |
| class, BAB / save overrides | Class tab | the Class tab is a placeholder (classes are out of this package) |
| skill catalog templates, weapons, weapon groups, armor / shields, spells, classes | catalog window | editable as entries (P3); taking them onto a character is still not possible for most (Q304) |
| layout, themes, fonts, scale, language, notes | layout / theme editors, settings | done (earlier packages); notes on single elements: future wish (UI_WISHES 13a) |

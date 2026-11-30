# Package 42 report - finish "edit anything": list fields in forms, skills, structured training purchases, taking weapons / armor / spells, the Spells tab, the character name

Parts P1-P6; one section per part under each fixed heading. Owner away: choices not in RULES / UI_WISHES / the package
text are written as open questions (Q321 and later).

## Done
- P1 (list / table fields in the form engine, D40):
  - wp/app/form_tables.py (Qt-free): a field declared in wp/app/data/forms.json "tables" is a table: rows of a frozen
    record on a character (Trigger, Reroll, HiddenProperty: the column kinds come from the record type), rows of dicts
    in a catalog entry (declared column types), a list of values (one column: weapon groups, pack entries) or one
    optional record (the usage of a catalog entry). Every cell is checked like a form field (enum / reference choices,
    whole numbers with limits); the trigger rows also go through the trigger vocabulary check of the core (event,
    action, the run_command allowlist). A row keeps its id and its other fields (trigger params); a new row gets an id
    made by the program from its text / name. A bad cell: FormError form.bad_row (field, row, column, value), nothing
    saved.
  - wp/ui/form_table.py: the table widget of the form dialog (a chooser per enum / reference cell, "+ row" with the
    defaults of the row record, "- row"); wp/ui/form_dialog.py uses it for every table field.
  - The forms of feats, items, statuses, quirks and injuries have the tables Triggers and Rerolls; the item form also
    the damage texts (small / medium / second row / as text: text only), Weapon groups and Hidden properties. Catalog
    entries: triggers, rerolls, usage, pack entries, weapon groups, group parents are tables (before: data text).
  - Fixed in passing (found by the new "unchanged" test): a catalog form saved untouched used to write values (a
    whole number from a list of allowed values was stored as a text "1"; an absent field became false / empty; a
    stored tuple differed from the list of the form). Now an untouched form runs nothing for every shipped entry.
  - The core edit_entry refuses a trigger outside the vocabulary (reason unknown_event / unknown_action /
    command_not_allowed).
- P2 (skills and the character name; decision 3):
  - The skill record form (forms.json "skills": tier, ranks by hand, key stat, the armor penalty flag) opens from the
    Skills tab Edit (editor mode only); one edit = one edit_entry (journal, undo).
  - The character name is a stored field Character.name, set by the new command set_character_name (journal, undo;
    refused empty / too long); the sheet form has "name" instead of the file name (the file keeps its name; Save as
    renames it). An old file without a name loads with name "" and shows its file name (forms.character_name, the
    sheet view "name", the window title "name (file)" when they differ). Package 41's file rename from the form is
    gone (Q316 narrowed).
- P3 (structured training purchases, Q320):
  - wp/app/purchase_forms.py (Qt-free): the purchases with a structured input are data (purchases.json
    "structured": the fields, their kinds, defaults and input limits) and go through the generic form engine (form
    purchase:<command>, D40): professionalism (class skill points, a list of skills), learn a spell (name, circle,
    discount yes / no / not set), a spell upgrade (spell, name, metamagic), a new maneuver (name), the comfort exchange,
    the OT removal by comfort, the attention conversions (training, base points, OV, OT, healing rating). Only
    existing commands (a test checks it); every rule stays in its command. offer() = a dry run: what is paid and
    gained (training, attention, comfort, OV, OT, base point tenths) or the refusal.
  - wp/ui/purchase_dialog.py: the Training tab has a button grid (normal play); a button refused by its dry run with
    the default inputs is greyed with the reason on hover; the dialog (the generic form dialog) re-runs the dry run on
    every change, shows the price / gain and greys Buy with the refusal. The table widget emits "changed"; the form
    dialog shows the names of chosen records (skills, spells, injuries).
- P4 (take weapons / armor / shields / spells from the catalog, Q304):
  - catalog_schemas.json "take" gains weapons, armor_shields, spells (price_rule learn_spell); catalog_add /
    catalog_buy (wp/commands/catalog_take_cmds.py) make an inventory item from a weapon card (weapons_catalog
    make_item: weight, damage dice as text, crit, hands, groups as a stored field; the qualification level from the
    catalog meta, given by ui_data.take_params) or an armor / shield row (armor_catalog make_item), source
    catalog:<id>; a spell becomes a Spell (name, circle, classes, text, source; Buy pays new_spell_price, the price
    of learn_spell, now one function). Weapons / armor have no training price: Buy greyed "no price", Add on.
    Classes and weapon groups stay greyed. The catalog window needed no change (generic Buy / Add).
  - The Spell record gains classes and text; the spells schema gains classes. RULES/catalog.md "Taking weapons,
    armor, shields and spells"; RULES/index.md sections rebuilt; the review pack rebuilt.
  - Fixed in passing: the item form enum of the kind listed WEAPON / SHIELD ... (upper case); the code uses weapon /
    shield / misc / ammo.
- P5 (the Spells tab):
  - wp/ui/tab_spells.py: the tab "Заклинания" (tab id spells in screen_blocks.json tabs / implemented_tabs, so the
    layout keeps it like any tab): the taken spells grouped by circle (tab_logic.spell_rows: a title row per circle,
    then name, classes, upgrades with their slots), the text on hover and under the table; Edit (forms.json
    "spells": name, circle, price, actions, classes, text) and Remove (remove_taken now takes spells) only in the
    editor mode; journal, undo. No new spell rule.
  - Catalog window: field filters by data (catalog_schemas.json "filters": spells circle and classes; generic, any
    kind adds a line): catalog_index.field_values / filtered(fields), ui_data.catalog_index(fields); the window builds
    one chooser per filter field of the chosen type (All + the values found). Shot tests/ui_shots/tab_spells_dark.png.
- P6 (docs, the dice check, the future):
  - Decision 1 (dice): RULES/combat.md "Dice: who rolls" and D41: the program never rolls dice, except the damage of
    statuses (bleeding d4 ...), which it may roll; item / attack damage dice are text only.
  - What status damage does TODAY (checked in wp/core/tick.py and the status data): a status deals a FIXED number
    per tick (Status.per_tick_hp: below 0 = HP lost each tick, paid in the tick order of the balance items, above 0
    = heal); nothing is rolled anywhere in wp/ (no random module is used); the shipped Bleeding has per_tick_hp 0 and
    its text says the player sets the number. The status dice roll is NOT built: a ROADMAP item ("Future items":
    a die field in the status data, the roll in the tick, a journal line, a test with a fixed seed).
  - Decision 2 (the spell database): ROADMAP "Future items" and UI_WISHES 13c (a future wish, not built); the spells
    kind, the Spells tab and the field filters of P4 / P5 are generic: such a base only adds data.
  - D42 (edit anything finished), STATUS, ROADMAP, ARCH/history.md, decision_log (Q320 closed and moved word for word
    to ARCH/questions_archive.md "Moved in package 42"; Q304 and Q316 narrowed), OPEN_QUESTIONS Q321-Q325,
    TRANSLATION_TODO.md, the view contract (regenerated in P2 and P5).

## Tests and breaks
- P1: run_all: suites 133, passed 131, failed 2 (TRANSLATION_TODO.md not regenerated; the index 2 of the row error
  in form_dialog.py counted as a rule number -> unpacked) -> run again: suites 133, passed 133, failed 0.
  break_check p42 p41-form p41-sheet p41-ui-gate p41-cat p41-record: entries 26, caught 26, missed 0. New suites model/test_pkg42a.py
  (7 cases: trigger rows add / edit / remove and undo, bad event / action / command / amount refused, a reroll 2 / 2
  in the Rerolls view and spent to 1, weapon groups and damage text saved, a hidden property, a catalog race ability
  trigger -4 -> -5 + a new row + usage 3 long_rest, every shipped catalog entry saved untouched runs nothing),
  ui/test_p42a.py (3: the reroll row shows in the Rerolls block; the bad event message; a group row saved and
  removed); 9 breaks.
- P2: run_all: suites 135, passed 134, failed 1 (the view contract not regenerated: the sheet view name) -> run
  again (view contract regenerated): suites 135, passed 135, failed 0. break_check p42-skill p42-name p42-ui-skill p42-ui-title p41-sheet p41-form: entries 15,
  caught 15, missed 0. New suites model/test_pkg42b.py (5 cases: ranks 2 -> 4 -> bonus 4 -> 6 and undo; advanced 9,
  the armor flag 7, a bad tier refused; rename Hilda with the file Hero, undo, an empty name refused; the name saved
  and loaded; an old file without a name shows the file name), ui/test_p42b.py (2); 8 breaks. The package 41 case
  test_pkg41a "name" follows decision 3 now (the form sets the name, the file keeps its name).
- P3: run_all: suites 137, passed 137, failed 0. break_check p42-buy p42-ui-buy p42-ui-table p41-buy p41-ui-buy:
  entries 12, caught 12, missed 0. New suites model/test_pkg42c.py (8 cases: professionalism 300 (2000 -> 1700,
  specialized, undo); spells 60 / a book 30 / an upgrade 125 (1 slot), undo; a maneuver 250; 2 comfort -> +20
  training, 1 comfort -> OT -3, undo; attention -> training +10 / base points +4 tenths / OV +2 / OT -2 / RL +2;
  refused with 100 training, without attention, 0 comfort; every purchase is an existing command; the default dry
  runs), ui/test_p42c.py (2: greyed with the refusal on hover / open for a typed input; the spell dialog: Buy greyed
  without a name, "training -60", bought -> 1940); 7 breaks.
- P4: run_all: suites 139, passed 138, failed 1 (the review pack not rebuilt after the RULES section) -> run again:
  suites 139, passed 139, failed 0. break_check p42-take p39 p40-take: entries 37, caught 36, missed 1 (p39-add-free: the line changed by
  the new levels parameter, pattern retargeted) -> p39-add-free: entries 1, caught 1. New suites model/test_pkg42d.py
  (5 cases: a test Longsword 1d6 / 1d8, crit 19, 40 L -> the inventory, load +40, Buy no_price, undo; leather armor
  AC 10 -> 12, a light shield -> 13; Fire dart Add (circle 2, its text), twice refused, Light Buy 20, undo; Fire dart
  Buy 60; classes / weapon groups not taken), ui/test_p42d.py (1); 6 breaks.
- P5: run_all: suites 141, passed 139, failed 2 (the index 5 of a row counted as a rule number -> unpacked; the
  package 36 count of 12 tabs -> 13 with Spells, test_combat34 c-tabs updated) -> run again: suites 141, passed
  141, failed 0; break_check p39-ui-filter p34 p35-tab p42-ui: entries 36, caught 36, missed 0.
  break_check p42-filter p42-spell p42-ui-spells p39-ui p40-ui-remove p41-ui-cat: entries 13, caught 12, missed 1
  (p39-ui-filter: the line of the source filter changed, retargeted). New suites model/test_pkg42e.py (5 cases: the
  test file circle 1 + wizard -> 2, circle 1 -> 4, wizard -> 3, all 7, the values found; a kind without filters;
  the tab rows by circle with an upgrade; Remove refused outside the editor mode, removed, undo; the spell form),
  ui/test_p42e.py (3: the tab rows, hover text, Edit / Remove gate, Remove + undo; the catalog filters circle 2 ->
  fire_dart; the shot); 6 breaks.

- P6: see "Final".
- Final (the whole package): run_all: suites 141, passed 141, failed 0. break_check (full run, once at the end,
  Q314): entries 701, caught 701, missed 0.

## Changes to old rules
- P1: none in RULES. forms.json: "tables", "table_lines", the trigger / reroll enums and limits; edit_entry checks the
  triggers of a record.
- P2: none in RULES. New field Character.name (an old file loads without it: the file name is shown; no migration);
  new command set_character_name; the sheet form field file_name (package 41: the file renamed from the form) is
  replaced by name (owner decision 3).
- P3: none in RULES. purchases.json "structured", "deltas", "structured_columns"; purchases.source_choices (spells,
  injuries added).
- P4 (owner consent: the package text): RULES/catalog.md new section "Taking weapons, armor, shields and spells".
  Spell gains classes / text; the catalog take kinds gain weapons, armor_shields, spells; catalog_buy / catalog_add
  take levels; learn_spell's price is the function new_spell_price (same numbers).
- P5: none in RULES. New tab spells (13 tabs: test_combat34 c-tabs updated); catalog_schemas.json "filters";
  remove_taken takes spells.
- P6 (owner consent: decision 1): RULES/combat.md new section "Dice: who rolls" (the exception for status damage);
  RULES/index.md sections rebuilt; new decisions D41, D42.

## Assumptions
- P1: Q321 (which list fields are tables and their columns; trigger params kept, not shown; a catalog row gets no
  default key it did not have; spell damage and hidden property effects are not tables).
- P2: Q322 (the skill form fields and no rule limits in it; the name refused empty; the title "name (file)").
- P3: Q323 (which purchases, their inputs and defaults; the OT removal by comfort included; professionalism skill
  points typed by hand; a button with a needed input stays open).
- P4: Q324 (weapons / armor Add only; qualification levels from the catalog meta; no attack record; the spell Buy
  price; a spell entry taken once; the item kind enum fixed).
- P5: Q325 (the tab place and rows; the spell form fields; the filter values and list matching).
- P6: none (the dice rule and the future items are the owner's words).

## Open questions (ids)
- P1: new Q321.
- P2: new Q322; Q316 narrowed (the name part closed by owner decision 3).
- P3: new Q323; Q320 narrowed (the purchases it listed now have buttons).
- P4: new Q324; Q304 narrowed (weapons, armor / shields, spells are taken now).
- P5: new Q325.
- P6: closed Q320 (moved to ARCH/questions_archive.md); narrowed Q304, Q316; no new question.

### Cannot be edited in the UI yet (after package 42; the table of package 41 updated)
| value | where it would be edited | what is still missing |
|---|---|---|
| comfort (current), HP, balance, spirit, mana, pools (current) | resources block | done (value editor) |
| name, comfort max, attention, OT, training points, XP, level, stats, size, speed, languages | sheet editor | done; the name is a journaled field apart from the file name (P2, decision 3) |
| names, texts, prices, charges, flags of taken feats / items / statuses / quirks / injuries / drives | the tabs, Edit | done (package 41) |
| triggers, rerolls of a record | the record form | done (P1: tables; the run_command params of a trigger row are kept, not shown) |
| items: hidden properties, damage dice (text), weapon groups | Inventory Edit | done (P1); the effects of a hidden property: not in the form (effect editor per carrier only) |
| catalog entries: list / table fields (triggers, rerolls, usage, pack entries, groups, parents) | catalog window Edit | done (P1); other dict fields (a weapon node, class saves, effects) stay data text / the effect editor |
| skills: tier, ranks by hand, stat, armor flag | Skills tab Edit (editor mode) | done (P2) |
| professionalism, spells, spell upgrades, maneuver purchase, comfort exchange, attention conversions | Training tab | done (P3) |
| weapons, armor / shields, spells from the catalog | catalog window Add / Buy | done (P4: weapons / armor Add only, money is narrative) |
| spells of the character | Spells tab (Edit / Remove in the editor mode) | done (P5); spell damage components have no form (set_spell_damage exists, no dialog) |
| class, BAB / save overrides, classes / weapon groups from the catalog | Class tab / catalog | not built (classes, weapon group mechanics: out of this package) |
| rule constants, pools, attack records, maneuvers, stances | Settings / Character menu | done (package 41) |
| layout, themes, fonts, scale, language | editors, settings | done; notes on single elements: future wish (UI_WISHES 13a) |
| a skill family sub-skill name in the catalog Add | catalog window | still no field (Add refused without one, Q304) |

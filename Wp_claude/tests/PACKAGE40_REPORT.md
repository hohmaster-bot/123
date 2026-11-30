# Package 40 report - abilities-only catalog, ready packs, free race name, remove in editor mode, player catalog files, comfort

Parts P1-P5; one section per part under each fixed heading. Owner away: choices not in RULES / UI_WISHES / the
package text are written as open questions (Q307 and later).

## Done
- P1 (process, comfort; decisions 7, 8):
  - CLAUDE.md and Wp_claude/PROMPT_TEMPLATE.md (decision 8, permanent): never ask the owner questions in the chat
    (open questions only to OPEN_QUESTIONS.md and the report); the final chat message of a package is one line
    "Готово: <report file name>" ("Остановлено: <report file name>" if a part failed).
  - Comfort (decision 7, audit table 2 of package 39): the resources block has a comfort row (wp/ui/data/resources.json:
    order hp, balance, spirit, mana, comfort; theme token comfort; buttons -1 / +1). A click on its tube opens the
    value editor ("+N" / "-N" = adjust_value, a number = set_value), no temp field. The row list is UI data, not a
    profile field, so old profiles show it at once ("Restore the default profile" is not needed for it).
- P2 (abilities-only data; decisions 1, 2):
  - Wp_claude/tools/split_race_bases.py (one-time, kept as the record): the base of every race of both modules is
    split into ability entries "<race>: <part>" (stats, HP, other race effects = Ragmal mana, speed, languages with
    the race text, type tags; ids <race>_<part>; Ranniag 44, Godbound 15; field race, same source file), placed first
    in the race's list; a race entry is now only id, names, module and the list of its abilities. Every race status /
    pool / quirk moved onto the ability that owns it (source_ref, the trigger that turns it on, or the owner's race
    text: Azana "confused" -> Unkillable monster, static pool -> Dynamo, maiden principle -> Principledness,
    Adrenaline -> Adrenaline). The script compares the parts of every old race (race fields + the abilities taken with
    the race) with the new abilities before it writes: equal for all 12 races.
  - Code: races.take_ability (wp/model/races.py) takes ONE ability with everything it carries (feat, statuses, pools,
    quirks, languages, speed, type tags); the feat records what it added (new Feat fields brought, type_tags).
    catalog_add / catalog_buy of a race ability and the old take_race / buy_race_ability use it. Race view: speed =
    the character's base speed, type tags from the race abilities. Schema race_abilities: the new fields.
- P3 (ready packs, the free race name; decisions 3, 4; D39):
  - Data: Wp_claude/tools/make_race_packs.py (one-time, kept as the record) turned every shipped race into a pack of
    the new catalog kind packs (wp/catalog/data/packs/<module>.json, same source labels; pack_kind "race", entries
    "race_abilities:<id>" = the abilities the race gave when taken: base parts + free abilities); the kind races is
    retired (its files removed, schema / take kinds updated).
  - Commands pack_add / pack_buy (wp/commands/pack_cmds.py): Add = every entry free; Buy = the sum of the priced
    entries, each entry's conditions checked in pack order, refused with nothing added; an entry already held is
    skipped; a race pack sets the race name. set_race_name (wp/commands/race_cmds.py). take_race / change_race /
    buy_race_ability removed (the change-race rule retired). wp/catalog/packs.py resolves a pack; a training unlocked
    by race:<id> opens with any ability of that race.
  - Character.race_name (new field); races.race_name / races.view: the name (a character saved before shows its
    snapshot race name), the abilities grouped by race:<id>, speed, type tags, languages.
  - UI: the Race tab = a name field with "Записать имя" + the race abilities under a title row per race; the catalog
    window (moved to wp/ui/tab_catalogs.py) has two tabs "Записи" / "Готовые наборы" (sections by pack kind, "N
    записей; цена X", Buy / Add). Shot tests/ui_shots/catalog_packs_dark.png.
  - The older race tests (packages 36-39) take races through the packs and buy abilities through the catalog (test
    helper tests/core/race_packs.py) with their hand numbers unchanged; model/test_pkg36c.py and ui/test_race36.py
    were rewritten for the retired change-race rule (same test race Testling).
- P4 (Remove in the editor mode; decision 5): remove_taken(collection, oid) (wp/commands/remove_cmds.py) removes a
  taken ability, item, status, quirk or training with what it brought (Feat.brought: granted feats, statuses, pools,
  quirks, languages; the replaced base speed comes back; an item's attack records); no refund; editor mode only
  (the Session refuses outside it: editor_mode_needed). Buttons "Удалить" in the Feats, Inventory, Race, Training,
  Narrative (quirks) tabs and on every status of the statuses block, visible only in the editor mode.
- P5 (player catalog files; decision 6, closes Q301): store.load_user loads catalogs/<kind>.json and every
  <kind>__<name>.json with its own label (entry_sources, labels, entry_files, parts); save() writes every entry back
  into its own file (an edited entry keeps its file; new entries go to <kind>.json); the index counts entries per
  label. Session.new_catalog_file(kind, label) and the catalog window button "Новый файл..." (asks the label) make
  catalogs/<kind>__<label>.json. A file without a label = "user" ("Свои").
- Docs: STATUS, ROADMAP, ARCH/history.md, ARCH/decisions.md D39, decision_log (Q301, Q305 closed; moved word for word
  to ARCH/questions_archive.md "Moved in package 40"), OPEN_QUESTIONS Q307-Q314, TRANSLATION_TODO.md
  (tools/i18n_report.py), ARCH/view_contract.md, REVIEW_PACK.

## Tests and breaks
- P1: run_all: suites 115, passed 115, failed 0. break_check p40 (the part's entries): entries 2, caught 2, missed 0.
  The full break_check of the P1 tree was stopped after 316 entries (316 caught, 0 missed) when later trees
  superseded it (a full run takes hours; Q314).
- P2: run_all: suites 116, passed 115, failed 1 (test_review_pack: the REVIEW_PACK was stale after the RULES change;
  rebuilt with tools/make_review_pack.py, then the suite passed). break_check of the part's entries and of every
  changed entry (p40, p36-skerde-hp, p36-mordon-choice, p37-data-dance / swing / hunt, p38-reroll-race, p38-grant,
  p39-take-source, p39-take-grants): entries 17, caught 17, missed 0. The full run of the P2 tree was stopped after
  158 entries (158 caught, 0 missed). New suite model/test_pkg40b.py (11 cases); 5 breaks.
- P3: run_all: suites 118, passed 116, failed 2 (test_i18n: the catalog kind / fields of packs had no Russian text;
  test_topics: set_base_speed now also changes the race view) -> both fixed, the two suites pass. break_check of the
  part's and the changed entries: entries 20, caught 19, missed 1 (p36-race-auto: its target races.auto became dead
  code; removed, the entry now breaks the pack data and is caught). New suites model/test_pkg40c.py (10 cases),
  ui/test_p40b.py (3, with the P5 case); 11 breaks.
- P4: break_check p40-remove p40-ui-remove: entries 7, caught 6, missed 1 (p40-remove-attacks: no test removed an
  item with an attack record; case item-attacks added, then caught). New suites model/test_pkg40d.py (9 cases),
  ui/test_p40c.py (2); 7 breaks.
- P5: break_check p40-files: entries 5, caught 5, missed 0. New suite model/test_pkg40e.py (4 cases); 5 breaks.
- Final (the whole package): run_all: suites 121, passed 120, failed 1 (test_ascii_code: a Cyrillic letter in the
  new test file; escaped) -> run again: suites 121, passed 121, failed 0. break_check (full run, final): entries 635, caught 633, missed 2
  (p34-editor-gate and p38-eff-catalog-save: "not applied", their lines in wp/app/session.py changed in P4 / P5: the
  editor gate now also lists remove_cmds.EDITOR_ONLY, and cs.save(result.state.user) appears twice; both entries
  retargeted) -> rerun of the two: entries 2, caught 2, missed 0. So all 635 entries are caught.

## Changes to old rules
- P1: none in RULES. CLAUDE.md "Standard package procedure" step 7 and the chat rule (owner decision 8).
- P2 (owner consent): RULES/races.md "Package 40", RULES/catalog.md "Single entries". The race data shape changed
  (race = name + ability list); no number or owner text changed. Test counts of package 39 updated by hand (all
  entries 231 -> 290; race abilities 77 -> 136; Mordon 18 -> 23 references); 5 data break entries of packages 36-37
  follow their lines into race_abilities/ranniag.json; 3 code break entries (p38-reroll-race, p38-grant,
  p39-take-source / p39-take-grants) follow the changed lines.
- Final: break entries p34-editor-gate, p38-eff-catalog-save retargeted (their code lines changed).
- P3 (owner consent): RULES/races.md "Taking and changing a race" (the change rule marked RETIRED) and "Package 40"
  (the free race name, race packs); RULES/catalog.md "Ready packs" and "Buy and Add" (races are packs). The kind
  races and the commands take_race / change_race / buy_race_ability are gone; break entries retired with the rule:
  p36-race-confirm, p36-race-remove, p36-race-ask (change race), p38-grant (buy_race_ability; the grant is covered by
  p39-take-grants), p39-resolve-ref, p39-ui-race-resolve (race resolution); retargeted (their code moved):
  p36-race-effects, p36-race-needs, p36-race-price, p36-race-auto, p39-data-label, p39-ui-filter, p39-take-kinds,
  p39-ui-take.
- P4 (owner consent): RULES/catalog.md "Remove in the editor mode". New command remove_taken.
- P5 (owner consent): RULES/catalog.md "Player catalog files" (the user layer loads several files per kind).

## Assumptions
- P1: the comfort row sits under mana, before the class pools; its sources dialog is not opened (comfort max has no
  sources view number yet: a click opens the value editor as for every resource). With one more row the auto-switch
  of the default block height makes the tubes thinner (HP 21 -> 10 px in the 380 px test block): the owner checks the
  look (shot resources_dark.png).
- P2: Q307 (part names, the race text goes with the languages part, Azana's HP stays a base part although the owner
  text names it under Unkillable monster, Unkillable monster alone has no static pool: the pool is Dynamo's), Q308 (a
  status / pool / quirk id the character already has is not added twice: Dance with blades of both elves = one status;
  removing a speed ability gives the speed it replaced back).
- P3: Q309 (a race pack = the abilities the race gave when taken; races kind retired), Q310 (held entries skipped;
  Buy of a 0 sum allowed; the name = the pack name; old characters show the snapshot race name; race unlocks), Q311
  (the packs tab and its columns; the name field saved by a button).
- P4: Q312 (only what Feat.brought lists is removed; the Narrative Remove of notes / quests stays; a status Remove
  deletes the record).
- P5: Q313 (a new file for the chosen type; new entries go to <kind>.json; an id in two files loads once).
- Process: Q314 (the full break_check once at the end; per part the part's entries by prefix). Commits: P1 alone;
  P2-P5 share files (races.py, the catalog take code, the tests, breaks/pkg40.py), so they are one code commit plus
  the docs / report commits.

## Open questions (ids)
- P1: none new.
- P2: new Q307, Q308. Closed: Q305 (decision 2).
- P3: new Q309, Q310, Q311.
- P4: new Q312.
- P5: new Q313; closed Q301 (decision 6). Process: Q314.

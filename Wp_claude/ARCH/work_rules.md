# Rules of the work that do not fit into CLAUDE.md (package ENV 2.1)
Every session reads CLAUDE.md, so it holds only what every task needs. Read here what your task touches.

## Rules that stood in the block "Now" (its text word for word: the end of `ARCH/history.md`)
| Rule | Package |
|---|---|
| A new stored field = `python Wp_claude/tools/make_full_samples.py` | 87B |
| A shipped class / race ability or entry changed = `tools/make_entry_changes.py`: its old form goes into `wp/rules_data/entry_changes.json`, read by `wp/storage/entry_fill.py`; a file older than two changes of one entry gets both | 87A2, 91, 93 |
| A reminder is given by its FULL i18n key | 87C |
| A set of abilities to choose from in the creation needs its words `creation.group.<id>` | 92 |
| A new button / window / command needs a row in `UI/inventory_rules.json` + `tools/make_ui_inventory.py` (test_p65a) | 65 |
| A new library module in `wp/` makes the update installer refuse (`ARCH/build.md`) | 84 |
| An ability works by one press and gives data, never code by its name | 87A2 |
| An entry that pays = `actives.spend`, never a free trigger beside it | 90 |
| Two of one name in a list to choose from = `quick_more.numbered` | 90 |
| `wp/app/spell_throws.py` is the one place that knows the throws of a spell; its data: `tools/make_spell_damage.py` | 91 |
| No words of the makers in a shown text (`wp/catalog/maker_words.py`) | 91 |
| Settings are repaired in ONE place (`wp/settings/heal.py`), a sample per release in `tests/samples_settings/` | 87A2 |
| Gifts of the GM ONLY in the creation; a ready hero is changed in the editor mode | 87B |
| A group as a gift = ONE rule `wp/model/group_gift.py` | 87C |
| ONE table of keys `wp/settings/keys.py`; the keys of the cells are Ctrl+Shift+digit (Ctrl+Alt = AltGr); NO keyboard hook | 76, 77, 79 |
| A form never changes what it did not touch | 77 |
| NO macros: a cast and its status are one record (RULES/buffs.md "How a status starts") | 75 |
| A message line goes with the next change of the hero (`cp.outdated`) | 89B |
| A page of the tabs keeps its scroll (`work_tabs.in_place`) | 88 |
| In combat copying an attack IS the attack, out of combat only a copy | 79b |
| Names a module uses: `tests/test_known_names.py` | 87B |
| Never say «кольцо» about the menu or the outer circle of a wheel | 78, 83 |
| The name of the release is «1.0 Демо» (`wp/legal/build.json`); no other version name, nothing else is called v1.0 | 81 |
| No installer unless a task says so; `Посмотреть.bat` (not in git) runs the source with test heroes | 94 |
| Quiet windows of the new screen: `WP_SCREEN=new` | 94 |
| A button of the new screen has ONE of six looks (`nk.Button(look=...)`, `wp/ui/ns_look.py`); signs are drawn, never letters | 94B |
| What the screen remembers for a hero: `wp/ui/hero_memory.py` (char_settings), no step of the undo | 94B |
| Abbreviations only from `wp/i18n/abbreviations.json`; a text of the catalog shown outside `nk` widgets goes through `abbreviations.shown` | 94B |
| A cast goes through `cast_ui.cast(win, run, spid, who)`; who = the hero, another, ids of creatures: one command, one undo | 95 |
| The end of a window = `ok_box.buttons(tr, word)`: a button names its action, never "OK" (test_p95_cast "no OK") | 95 |
| A page of the new screen = `ns_tabs.PAGES_OWN`; the former page stays for the former screen | 95 |
| What is remembered for a hero (`hero_memory`) needs its row in `wp/settings/data/settings_schema.json`, else the command is refused silently | 95 |
| A purchase line = `wp/app/training_lines.py` (a dry run of the command, "14 -> 15", the reason); a page of rows with folded texts = `ns_rows.HeroRows`; a button that asks by itself = `ns_confirm.Confirm`; the card at the right of a whole-window page = `ns_side.SideCard` | 95 |
| The name of an injury is shown through `injury_words`, a duration through `catalog_words.lasts` | 95 |
| A message with line breaks for Roll20 is made by `roll_lines.finish` alone | 95 |
| Every throw goes through `roll_copy.put`; its look is made in `wp/app/roll_line.py` / `roll_text.py` (`d20`, `number_box`), never a "/r" by hand; a new place = a line in `tests/ui/test_p95r_look.py` EVERY | 95R |
| A suite with exact lines of the old look imports `tests/core/old_rolls.py` | 95R |
| Signs of the page of Roll20 only in `wp/roll20/data/page.json`; what leaves the page are numbers (`page.py` READER) | 95R |
| A button is switched off by `cp.grey(button, on, "<reason>")` with a text `why.<reason>`; an arrow at the end of its number says it by itself (test_p96_grey) | 96 |
| What deletes: `cp.deletes(key)` = red and apart, made by the cards and rows themselves | 96 |
| The price of a cast: `wp/model/cast_time.py` alone (words: `rules_data/cast_times.json`), never a fixed 2 | 96R |
| Temporary HP: `wp/core/temp_hp.py` (what counts), `commands/status_temp.py` (what a status gives), `app/temp_given.py` (where a throw goes); never `ch.temp_hp + ...` | 96R |
| The size and a weapon die: `wp/model/size_view.py` + `core/weapon_dice.py`; a status never writes "-1 to hit" beside a step of size | 96R |
| A status that counts events uses the formula word `events` (from 0), not `stacks` (from 1); a spell with a choice = `pick` in its rows | 96R |
| Tests of the new Lite: `WP_LITE=corners`, `tests/ui/_p96_kit.py` | 96 |
| A frame with a background = `skins.sheet.Sheet`, a button outside the grid = `ns_button.Word` (never a bare QPushButton in a new window); a part of a wheel = `menu.wedge`; after a change of a painter or a skin colour `tools/make_skin_images.py`; look at a new window in one special style too | 97 |
| The price of a feat = `wp/model/feat_needs.py` (the entry + 50 for each need not met), never the bare `cost`; a feat brings `statuses`, `maneuvers`, `actives` by `commands/feat_take.py`; a new feat of the tree = its entry + a line in `feats_tree_catalog.json` | 98F |
| What a feat gives beyond a plain bonus = a flag or a target read in `wp/model/feat_marks.py`, never the id of the feat; a feat that asks something = `choice` in its entry; the strikes of the other hand = `attack_rows.offs(rows, i)`, never "the next row" | 98G |
| Every window is a `SizedDialog` and calls `setup_size` last; no size of the screen anywhere else (`dialog_size.room`); a content that is too wide wraps, it never scrolls sideways (test_p102_sizes) | 102 |
| A way node `named:<item / fist / kind:id>@<group>` = a weapon in ONE group: ask `mastery.in_way` / `way_group`, never cut the id by hand | 102 |
| A page of the creation is not made anew while a field has the cursor (`cw.Page.typing`); a field that makes other fields has the property `cw.STRUCTURE` | 102 |
| The name of a race ability is shown without the race where the race is said (`race_words.short`); a status of a spell by `status_names.shown` | 102 |
| An address in a text can be pressed: `nk.label` / `cw.label` do it (`link_text.py`) | 102 |
| A new field of an entry that becomes a record: is it STATE of the hero? Then its name goes into `entry_follow.STATE`, else an edit of the entry wipes it (test_p99_follow "state") | 99 |
| An edit of an own entry = ONE `catalog_edit_entry` through `Session.catalog_command`: the copy follows there, one undo step | 99 |
| The card of a form = `own_card.card` (a copy of the hero, the commands, the views); a new check = a row of `own_card.check` + its words `own.check.<id>` | 99 |
| A condition is chosen by `condition_box.ConditionBox`, its words `condition.<id>`; a new condition of the core = `effect_form` + `condition_words` | 99 |
| What a thing puts on the sheet by itself = `model/thing_sources.py` (like `group_sources.py`), never by the command that wears it | 99 |
| The overload of a cast = `cast_time.overload_actions`, 0 outside a fight; a test of the overload starts a fight first | 99 |
| Good, bad or neutral = `status_kinds.tone_of` (the field `tone`, else the kind); a button of a status gets `b.mood`, the skin paints the plate | 100 |
| A sign a skin draws in its own way (heading line, menu, portrait, marks of the resources) = `wp/ui/skins/signs.py`; words in a cell = `nk.CellWord`, a heading = `nk.label(text, "title")` | 100 |
| A field that is kept when the focus leaves = `NewDrives.field` (a press of the mouse goes first, never into another hero) | 100 |
| What a thing cost = `gear_data.worth`; what the shop does with it now = `gear_data.trade` | 98F |
| A style is offered through `theme_logic.names / fill`, never a list of its own | 97 |
| Presses of one control within 1.5 s are one step: `session.join_next(key)` before the command | 94B |
| A block is placed by `layout_spec.json` and measures itself; `tools/ds_look_shots.py --check`: no text < 12 px, no control < 24, no cut word | 70 |
| The look: `UI/DESIGN_SYSTEM.md` is the source of truth; where they differ these win: `UI/DESIGN_DECISIONS_2026-12-22b.md`, `_2026-12-22`, `_2026-12-21b`, `_2026-12-21`, `_2026-12-17b`, `_2026-12-17`, `_2026-12-15`, `UI/DESIGN_ADDENDUM_1.md` | 65-79 |
| Stage 3 of the look (component gallery) is not started on its own | 65 |

## Moved from CLAUDE.md word for word

### Where to look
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

### Break check
- Break check: `python Wp_claude/tests/break_check.py [id-prefix ...]` (parallel, `--serial`; temp copies; the tree is never touched). FULL run only
  in a package that adds or changes engine MECHANICS (owner 2026-12-07); otherwise the affected entries (id prefix +
  every changed entry) and run_all; the report says which mode and why. A new rule gets a breaks/*.py entry.

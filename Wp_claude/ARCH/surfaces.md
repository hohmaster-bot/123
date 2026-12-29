# Modes (D3, D20)

Exactly TWO modes: Classic and Lite (D20). There is no split mode. The overlay is not a separate mode:
it lives inside Lite (Lite = overlay; it is switched on there).
Two exclusive modes over the same core state. Exactly one is active. Enabling one disables the other.
Each mode has its own settings (separate profiles, nothing shared except language/theme if the owner wants).
Both modes have an edit mode; it works differently in each.

## Classic
- Normal window, in taskbar, reachable by Alt-Tab, full screen. Whole character sheet, easy to read.
- Editors open inside the window (pages/tabs), not as floating windows.
- Global hotkey shows/hides it: Ctrl+Shift+W.
- Edit mode: forms and lists inside the sheet.
- Screen layout v2 (owner approved, package 29, binding): `UI_WISHES.md` section "Classic screen v2"; gaps of the
  core for it: `Wp_claude/archive/ui_gaps.md`. Regions: a full-width experience strip (top); the left column = avatar + resources;
  the middle = the AC block and the Parameters block on one row, then buffs / statuses, favourites, reminders; the
  right column = tabs (Combat by default); a full-width bottom strip (+ an optional second strip). Classic uses
  columns and grid-snapped cells; free placement only in Lite. Adaptation to a small window never rewrites the saved
  layout (D31).

## The new Lite: small parts at the corners (package 96)
- Which Lite: `wp/ui/lite_pick.py`, the setting `lite_look` ("" = by itself: an untouched lite profile gets the corners, a changed one keeps its
  panels and is told once; "corners" / "left" / "panels"). Quiet windows show the panels; `WP_LITE=corners` turns it round.
- `lite_corner.py` CornerLite (a LiteWindow): the places, dragging, the mask (only what is really there), the clicks through. A part =
  `lite_parts.py` (resources, statuses, buttons, message), `lite_fight.py` (actions, AC with saves, class row, creatures, keys),
  `lite_rest.py` (the window with all tabs), `lite_beast.py` (the card of a creature). Numbers: layout_spec.json `lite_corners`.
- `lite_engine.py`: the blocks of the new main screen, built once more and never seen. They hold the data, the commands and the cards; while
  this Lite is on `win.blocks` IS their dictionary, so a card finds its block in either window. `near(win, at, do)` = its card beside the part.
- The place of a moved part: `plates["<look>@<monitor><w>x<h>/<part>"]` of the lite profile. No pages here: `session.lite_corners` takes their keys out
  of the table (`key_table.actions`) and puts `lite_rest` in.
- Something just made measures 0 px till the next event: `Part.want` calls `blocks.fresh` first.

## Wheels of package 96
- Sources `skills` and `creature` (`place` = which one of the strip) in `radial_menus.json`; `beast_wheel.py` (app: geometry, ui: drawing and SkillWheel).
- Whom a spell is cast on = the outer places of a spell (`radial_ways._whom`, `radial.places`); the inner part = on the hero.
- `wheel_row.py`: the stance and the class row OVER the wheel of the attacks (`lite_fight.class_cells`, the same cells everywhere).
- The number that was read stands in the middle (`strike_paint.thrown`).

## Two panels of tabs (package 96)
- `ns_second.py`: from width / scale 1738 (`two_tabs_from`) the board splits the place of the tabs; block `tabs_second`, never the same tab in both.

## The former Lite (packages 75 and 76; for the player: `Wp_claude/LITE.md`)
- `wp/ui/lite_mode.py` LiteMode (one per main window, `lite_mode.of(win)`): enter / leave / toggle, fold, through, page, exit,
  the global keys, the message about a taken key. D20: enter() puts the main window to sleep (`MainWindow.sleep`: hidden, its
  blocks are not refreshed), leave() wakes it. Start in Lite: the app setting default_mode.
- `wp/ui/lite_window.py` LiteWindow: ONE frameless, always-on-top, see-through window over the free area of the primary screen;
  its mask = the union of the plates, so empty space belongs to the program underneath. A Plate = a block + (editor mode only) a
  head to drag and a corner to resize; it sticks to the edge; dropped = the command lite_place.
- `wp/ui/lite_blocks.py`, `lite_panels.py`: the plates ARE the blocks of the main window (subclasses that hide what Lite does not
  show): life, fight, statuses, quick, attacks, defense, parameters, resources, favorites, reminders, bar, pill, and PageBlock = a
  tab page of the main window. So every action is the same command.
- Pages (package 76): a page = a list of kinds; `lite_places.flow` puts the plates that were not moved in columns; the quick panel
  has one place for all pages. Editor mode: the bar shows «+ Панель» and «Страницы...», a plate has a cross (off this page).
- `wp/ui/lite_pages.py` PagesDialog: the page editor (pages, their keys, panels, order, place and size in numbers); from Lite, the
  tray menu and Settings > «Лайт»; outside the editor mode it only shows and offers to switch it on.
- Package 80: the shipped fourth page «Заклинания» (F5, `lite_data.SPELL_PAGE`) is shown only to a character who has
  spells (the editor mode shows it). The radial menu source «Страницы» offers the pages in Lite and the visible tabs
  in the full window (`radial_data.items(lite=False, tabs=...)`, cell id `tab:<id>`).
- Package 81: the hover of a side of the AC (sheet and Lite) is the list of the enemy's roll ranges
  (`wp/app/ladder_text.py`, `ac_layers.hover_ranges`). The menu of a status has the row 1-9 of its stacks and, in
  combat, "take one off" for a status tagged `shed_by_action`; from 2 the box says "name xN" everywhere.
- Sizes: `qss.lite_qss` + the "lite" rules of qss_template.json over the usual style; numbers in layout_spec.json "lite".
- `wp/ui/overlay_win.py`: the Win32 part taken from the spike (tools/overlay_spike.py imports it now): RegisterHotKey, clicks
  through, lifting a dialog over Lite, the tray picture. A quiet window (tests) registers nothing real (NoKeys).
- `wp/ui/lite_tray.py` the icon and its menu; `wp/ui/lite_settings.py` Settings > «Лайт»; `wp/app/lite_data.py` the names for the UI.
- Keys: one table (ARCH/settings.md "Hotkeys"). The switch and the exit always; fold and clicks-through while Lite is on; the pages
  and the cells of the quick panel only while it is unfolded. Where a key is typed in the settings all of them wait.
- Everything of Lite but the keys is in the lite profile, so in the design of the character (ARCH/settings.md "Design profiles").
- Tests: ui/test_p75e.py, test_p75f.py, test_p76a.py, test_p76b.py; pictures ui_shots/lite_*.png, lite2_*.png, keys_*.png.

## Panel contract
- A panel type = id + factory + config schema, registered in a panel registry.
- Reads state from core, emits commands only (D5). Re-renders on the core `changed` signal.
- Panel types may be reused by both modes; placement and config are per mode.

## UI profile
Package 75: the look (theme, sizes, `classic` and `lite`) is a design profile and every character has its own
(ARCH/settings.md "Design profiles"); the language (RU / EN, D4) is one for the program.

## Limits of the overlay
- Exclusive-fullscreen games draw above any overlay; borderless/windowed are fine.
- Multi-monitor and DPI scaling; positions must survive monitor changes.
- Global hotkey needs Win32 `RegisterHotKey` (Qt has no built-in global hotkey).

## Classic window shell (package 32, D32)
- Start: `python run_wp.py [--data DIR]` (wp/ui/app.py). Data folder <home>/WipeFinder (characters/, settings/; Q214).
  On start: the last character (app setting last_character), else the demo character (wp/ui/demo.py: plain Session
  commands from wp/ui/data/demo.json; name "Demo", "Demo 2" ...).
- wp/ui/window.py MainWindow: regions from the classic profile panel items: dock top = the experience strip, left /
  center / right = the three columns, bottom = the bottom strip; inside a region by position y then x; center items
  with the same y share a row (Q215). Column blocks keep their saved size; strips have the saved height and the full
  width; a too small window scrolls for now (the adaptation of UI_WISHES point 12 comes later, Q219).
- wp/ui/blocks.py: a block = a frame with its translated title (registry title); real data so far: the experience strip
  (training.experience: glass bar progress_pct, total, goal; the "Experience log" button is disabled until the journal
  tab) and the identity block (sheet: name, class, level; a portrait frame). Every other block names the views it
  will read (registry.reads).
- Menus (wp/ui/menus.py): Character (New demo character, Open, Save, Save as, Exit), View (Theme: the theme list +
  Follow the system; Language RU / EN; Scale 80-150 %), Help (Show hints again). Package 66: Rules beside Settings (the
  links of wp/app/data/rule_links.json, opened in the browser); View > Character sheet (F2) = the read-only sheet, an
  own window (wp/ui/sheet_window.py; its rows wp/ui/sheet_page.py: only the views of the game screens, no own maths). Save as into the characters folder
  makes a new character; elsewhere it exports a copy (Q218). Open from another folder imports the file first.
- Live settings: theme, language, scale and follow-the-system go through session.settings (saved at once); the
  Session sends the topic "settings" and the window re-applies the style sheet (qss.build_qss), the texts and the gaps.
- The first-run hint (hints.json first_run) shows until "Understood!" (hint_dismiss); Help > Show hints again =
  hints_reset. The window geometry is the app setting window_classic (saved on close).
- Errors: a refusal is shown as its i18n text (a damaged file offers the newest valid backup); an unexpected error
  prints the traceback to the console and shows the short text shell.unexpected.
- Tests: tests/ui/test_shell.py (offscreen; screenshots of each shipped theme in tests/ui_shots/).
- Package 33 (D33): the RESOURCES block (wp/ui/resources_block.py, tube.py, tube_logic.py without Qt, dialogs.py,
  data/resources.json): HP, balance, spirit, mana, then the class pools (first three large, the rest compact in their
  own scroll area). A row: label (mana: the overload chip), "cur / max" (over the max in the warning colour, never
  clamped), the horizontal tube (glass / flat; segment ticks by resource_segments; HP: the temp HP strip along the
  bottom third, segments of 5), buttons. Tube size = resource_size (w, h px at 100 %) times ui_scale; the auto-switch
  shrinks the height to fit the block and picks big / medium / thin (thin = the number inside). A click on a tube =
  the value editor ("+N" / "-N" -> adjust_value, a number -> set_value; a pool number -> adjust_value by the
  difference; HP: a second field -> set_temp_hp). Buttons: HP Take damage (amount + one of the 12 damage types) and
  Heal (restore), balance Damage to balance, spirit / mana / pools -1 / +1, mana overload - / +; own buttons = app
  quick buttons with group "resource:<id>" (Session.run_quick). Refusals, warnings and reminders show as i18n text
  in the message line of the block. The experience strip got the Level up button (enabled at 1000 xp: ask, roll
  dialog with minimum 1, level_up, the reminders in a message box). Fonts: app settings font_family,
  font_family_numbers, font_size (qss.fonts; ui_scale on top). Tests: tests/ui/test_resources.py (shots
  tests/ui_shots/resources_<theme>.png), storage/test_ui_logic33.py (no Qt).
- Package 68 (RULES/resources.md "Resources from sources"; the final layout is stage 4): the resources block shows only the
  resources whose place is "resources"; under the pools stand the reroll rows (only when there are some: the block
  "rerolls" of package 38 is gone; an old saved layout that names it opens without it) and the group «Учёт»
  (wp/ui/account_block.py: comfort, the resources of the place "account", training, attention, own counters; a click on a
  counter types a number, «Ещё» edits / moves / deletes). A pool row has one button per action of its source (a transfer
  of more than one point asks how many). The Class tab lists the resources of its place (wp/ui/pool_rows.py), the Feats
  tab has «Ресурс...» (the actions of the resource the selected ability gives). Tests: ui/test_p68 (shot account_dark).
- Package 34 part 1 (D34): the SOURCES dialog (wp/ui/sources_dialog.py) fed by session.view("sources", number=...):
  total, rows (name, kind + rule file, value, on; "does not stack" for a bonus that loses), read-only outside the
  editor mode (View > Editor mode = Session.set_editor_mode, topic "editor"); in it a manual row's value / on can be
  changed or removed and a new manual row added (source_* commands; journal + undo). Opened by a click on any
  Parameters cell, any AC cell and the "cur / max" text of a tube. PARAMETERS block (wp/ui/screen_blocks.py,
  params_logic.py without Qt, data/screen_blocks.json; the layout item may carry its own "cells"): melee, ranged,
  initiative / CMB, CMD, load ("X of max" + light / load / overload, overload in the danger colour) / Fort, Ref, Will.
  AC block: 3x3 zones (cell 5 = you, naming the shield side), primary variant large, secondary small, zone labels;
  shield cells get the border token ac_shield and the mark "[shield]"; flat-footed / touch line. Small window
  (window.adapt): halve the gaps, hide block captions, hide details, then scroll; the saved layout is never touched.
  Tests: model/test_pkg34.py, storage/test_ui_logic34.py, ui/test_screen34.py (shots parameters_*, ac_*, sources_*).
- Package 34 part 2: STATUSES block (REPLACED in package 72, see "Statuses" below): filter All / Active /
  Favourites, a row per container entry (name = its effects in the Sources dialog, "status:<sid>", read-only; the
  rounds / until the end of combat / no end / off and charges; On = activate_status, End = remove_status; the star =
  set_status_favorite). FAVOURITES block: favourite statuses (chips) and abilities (a click removes the star:
  set_favorite). REMINDERS block: Session.reminders_view = the standing reminders + the one-shot reminders of command
  results (Session.notes, not saved; topic "reminders"; dismiss = Session.dismiss_note). TABS block: the 13 planned
  tabs (data/screen_blocks.json or the layout item's "tabs"); only Combat has content, any other tab shows its
  placeholder in the combat block. COMBAT tab (wp/ui/combat_tab.py): Start / End combat, Zero initiative (the tick:
  pressed when every character has acted and the circle ends; package 35), End of cycle, the round; numbered action
  squares (a click on a free one spends one, the core spends the smallest free number; spent ones grey; a click on a
  spent one returns one: return_action), Restore = restore all; reaction squares (return_reaction); the attacks (statuses.active, a click = use_attack); the quick grid
  (Session.quick_view: profile quick_cells clamped 4-16, quick_columns; app quick buttons without a resource group;
  a click = Session.run_quick). Tests: storage/test_ui_logic34b.py, ui/test_combat34.py (shots statuses_*, combat_*).
- Package 35 P1 (owner review of package 34): the tab bar wraps onto further rows inside the tabs block (TabFlow;
  the profile field tab_rows pins the rows, editor mode); the Sources dialog hides rows of value 0 unless "show all"
  (app setting sources_show_all; ON in the editor mode), names the AC variants and the buff temp HP; every dialog
  takes its content's size or the size the owner dragged it to (app setting dialog_sizes, wp/ui/dialog_size.py), never
  larger than the screen; a resource whose max is 0 without sources shows the one-time hint no_sources. Qt-free:
  wp/ui/dialog_logic.py. Tests: storage/test_ui_logic35.py, ui/test_p35a.py, model/test_pkg35a.py.
- Package 35 P2 (step 6): the BOTTOM STRIP (wp/ui/bottom_strip.py; Qt-free strip_logic.py): OT, pain, morale (only in
  combat, its sources total), speed, load; every cell opens the Sources dialog (new numbers ot / pain / morale);
  "+ strip" / "- strip" (profile field strips); "Journal" opens the Journal tab. The right column tabs build their
  pages on first use (combat_tab.PAGES): JOURNAL (tab_journal.py: newest first, kind / text filter, Undo / Redo,
  short / full mode, journal_note) and SETTINGS (tab_settings.py: every control a settings command). The UI reads
  core data it may not import through wp/app/ui_data.py (D25). Tests: model/test_pkg35b.py,
  storage/test_ui_logic35b.py, ui/test_p35b.py (shots strip_*, journal_*, settings_*).
- Package 35 P3 (step 1b): the THEME EDITOR (wp/ui/theme_editor.py, Qt-free theme_logic.py; View > Theme editor
  or the Settings tab): the theme list, Copy / Reset to the shipped one / Remove, every colour token (a click picks a
  colour of an own theme: Session.theme_command theme_edit, saved at once, live restyle), the contrast warnings (4.5:1,
  never a refusal), the own background picture (none by default) with dimming and the readable overlay (the central
  Backdrop of window.py). Tests: storage/test_themes35.py, ui/test_themes35_ui.py (shots themes_*).
- Package 35 P4 (step 7): the CONTENT TABS (wp/ui/tab_pages.py: Injuries, Drives, Rest; tab_pages2.py: Inventory,
  Training, Skills, Feats, Catalogs; Qt-free tab_logic.py): a table of the view, a summary line, the empty state, one or
  two actions through existing commands; heavy tabs Expand (window.expand_block: never saved). Race and Class stay
  placeholders (game-module neutrality). Tests: storage/test_ui_logic35c.py, ui/test_tabs35.py (shots tab_*_dark).
- Package 35 P5 (step 8): the LAYOUT EDITOR (wp/ui/layout_editor.py, Qt-free layout_logic.py; View > Layout
  editor in the editor mode, or the Settings tab): move / column / resize with grid snap, show / hide, the tab rows
  pin, restore the default profile, the warnings; every change is layout_edit / profile_set / profile_reset; the
  window rebuilds its regions when the panels change (window.rebuild); in the editor mode the blocks get the
  block_border_edit border. Tests: ui/test_layout35.py (shots layout_editor_*).
- Package 67 (design stage 2): the SETTINGS window = the sections on the left, the page on the right (wp/ui/tab_settings.py:
  Внешний вид, Режимы, Лайт, Быстрый доступ, Значки и картинки, Язык, Дополнительно; the three not built ones say «Появится
  позже»), the live preview (look_preview.py), the background picture moved there from the theme editor
  (background_box.py). Every block measures itself with its border (blocks.fit_content, fresh) at every step of a small
  window; a window too low scrolls down at the first step whose WIDTH fits. Numbers: wp/i18n/numbers.py (the minus sign).
  Tests: storage/test_p67a.py, ui/test_p67b.py, ui/test_p67d.py.
- Package 69 (the item tabs): «Инвентарь» (tab_gear.py: the money and food lines, only the buttons that fit the row),
  «Разгрузка» (tab_pouch.py: −1 / +1 / set, the checkbox of the row), «Кукла» (tab_doll.py: slot tiles with line pictures
  from data/slot_icons.json, the figure on a wide tab, the grid on a narrow one, a click opens the list of fitting
  items), «База» (tab_base.py: the counter opens the purchase dialog); the dialogs in item_dialogs.py. The comfort tube
  draws the part above its maximum like temporary HP (tube_logic.above_max, resources.json overflow_strip).
  Tests: ui/test_p69.py (shots tab_inventory / tab_pouch / tab_doll / tab_base, dark and light).

## The main window since package 70 (design stage 4; replaces the regions, tabs and adaptation described above)
- `wp/ui/window.py` holds a Board (`board.py`) in a scroll area. Board = the header + the body + the hint line + the bottom strip.
  Where the blocks stand: `data/layout_spec.json` (breakpoints 1024 / 1366 / 1920 / 2560 by the width WITHOUT the program
  scale); the arithmetic: `layout_spec.Plan`; the sizes: `board.LivePlan` asks the real widgets (Block.least_width,
  least_height, want_height). Nothing is measured by estimates any more (layout_need / layout_facts serve the wireframe tool).
- Order of giving way: the blocks stand 16 px apart from 1920 while it fits (step "air"), 8 px below; then smaller gaps; then
  the secondary things fold (attacks, filters; favourites, reminders, «Учёт»); then the next narrower scheme when the WIDTH
  does not fit; only then the window scrolls. Texts, buttons and flasks never shrink.
- Package 91: below 920 (1024 at 125 % and 150 %, 1366 at 150 %) two columns: resources, КД / Параметры, statuses, favourites,
  reminders | tabs, actions, quick panel. The header stands in two rows when one has no room (`header_block.Header.stack`).
- Schemes: 1024: resources | КД or Параметры (switch), statuses, favourites, reminders, actions | tabs, quick access;
  1366: resources | КД + Параметры, statuses, quick access, favourites + reminders | tabs, actions; from 1920 the actions
  stand in the middle column and the tabs take the whole right column. Package 74: the quick panel is the LAST block of the
  middle column (at 1024 of the right one: the middle is too narrow for a row) and stands at its bottom ("low" of the spec).
- Package 80: below 1920 the list of attacks (title, list, the four buttons) is a part of the board of its own under the
  statuses (`wp/ui/attacks_part.py`, spec key `attacks_part`); from 1920 it stays in the actions while five attacks fit.
  Not done for a screen the player arranged by hand.
- The quick panel (package 74, DESIGN_SYSTEM 10.4; replaces the grid of package 34). `wp/app/quick_cells.py` (Qt-free) = the
  cells: kinds command, macro (an old quick button), status, spell, ability, item, skill, bonus; view, choices, state (name,
  picture, corner number, dimmed and why). `wp/ui/quick_panel.py` = the ONE widget (the Lite mode will take it with another
  host), `quick_cell.py` a painted cell, `quick_run.py` the press by kind, `quick_chooser.py` the chooser, `quick_block.py`
  the block of the main window (= the host). `wp/ui/run_action.py` = cast / use / switch on, shared with the tabs: no
  mechanics of its own. Commands offered: `wp/app/data/quick_commands.json`.
  Saved in the classic profile: quick_cells (4-24), quick_columns, quick_layout ([{kind, id, name}] or {}). No quick_layout
  yet = the old quick buttons in their order, computed on reading. The number of cells hides the last ones, never drops them.
  Keys: 1..0 the first row, Ctrl+1..0 the second; not while a text field has the focus.
- Sizes only in the editor mode (owner, package 74): the edges and the gear of the quick panel, the layout editor, the pinned
  tab rows, the size fields of the settings (quick_cells, quick_columns, resource_size). Tables and dialog windows keep
  their own mouse sizes. Tests: ui/test_p74a.py, test_p74d.py; breaks/pkg74.py.
- FlowLayout.addWidget shows a new widget at once when its parent is on the screen (package 75): Qt does it one event later, and
  until then a rebuilt list measured as empty, so its block fell to one line.
- A widget taken out of a layout: hide() BEFORE setParent(None): a queued "show" of the layout would make it a window.
- `header_block.py`: portrait, name, `state_line.py` (ОТ, Боль, Мораль, Вес), the abilities (six / 3 + 3 / numbers), the
  experience, the button of the sheet. No room for the state line -> `bottom_strip.py` shows it, never both. A click:
  `state_line.press` (ОТ -> «Травмы», morale in combat -> typed, else the sources), the right button = the sources;
  `number_click.open_number` for every other place that shows ОТ (sheet, strip, resources).
- `work_tabs.py`: one row of tabs by `tab_order`, the rest under «Ещё» (only on overflow; `layout_need.fit_tabs`), with Каталог
  and Настройки. The old tabs «Бой» and «Отдых» are gone: the actions panel (`combat_tab.py`) is always there, Отдых is
  a page window (`page_window.py`) opened from the panel and the menu. Pages: PAGES of work_tabs; `tab_rows` pins rows.
- `combat_tab.py`: as many squares as the pools of actions and reactions hold; «Прочее» = end of cycle, end of mission, rules.
- `resources_block.py` + `resource_row.py`: flasks of the size in the settings by group (package 75: HP 20, the others 14;
  no auto-shrink, Q484); in the dark themes a
  marker of the flask's colour before a bold name and larger numbers (the light theme as before).
- Statuses (package 72, replaces the rows of package 34): `wp/ui/status_list.py`: one box per running status in a flow; the
  filter by source kind + «Свои» + «Базовые» (a small window: one button with a list), «+ Статус», the switched off ones under one
  line. All boxes are full (picture, name, what is left, the cross) or all show the name alone: by the height the board
  gives (`_fit`). The right button = the menu. UI/DESIGN_DECISIONS_2026-12-17.md.
- The layout profile: `layout_profile.py` compares the player's profile with the shipped one and applies only the
  differences (hidden, column, order, size); an old profile gets the new blocks by itself. The window never writes it.
- Tests: ui/test_p70e.py, test_p67b.py (sizes), test_p66a.py (the spec); breaks/pkg70.py; pictures ui_shots/main_*.png.

## The new main screen (package 94)
- Two arrangements of the full window: NEW (`layout_spec.json` "screen_new", the blocks `wp/ui/ns_*.py`) and the FORMER one (the section
  above). Which one: `wp/ui/screen_pick.py`, the setting `screen` ("" = by itself: an arrangement the player never changed gets the new
  screen, a changed one stays and a strip asks once; "new" / "old" = the menu «Вид»). The places of each are kept apart in the profile
  (`panels` / `panels_new`), so switching loses neither. Tests of former packages run on the former one (a quiet window; `WP_SCREEN=new`
  turns it round).
- Blocks: `ns_board` (the places), `ns_head`, `ns_resources`, `ns_cells` (AC, saves and parameters), `ns_statuses`, `ns_attacks` +
  `ns_techniques` + `ns_abilities`, `ns_combat`, `ns_tabs`, `ns_quick`, `ns_reminders`, `ns_strip` + `ns_creature` (the strip of the
  creatures and the page of one). Shared parts: `ns_kit` (buttons, columns, cut words), `ns_card` (the one small card), `ns_number`
  (the card of a number, instead of the window «Источники»).
- What stands in the rows of the class comes from data: `wp/app/data/main_mechanics.json` (switches = one of several; presses =
  "attack" or "combat"), read by `wp/app/main_rows.py`. A new class adds rows there, no code.
- The window asks the sheet through `wp/app/main_facts.py`, `main_rows.py`, `hit_where.py` (where a hit goes), `throw_way.py` (the one
  setting of the throws). Commands: `wp/commands/main_cmds.py` (`switch_one`, `hide_technique`, `change_state`), `source_correct`,
  `source_reset`.
- `UI/screen_places.json` -> `tools/make_screen_places.py` -> `UI/SCREEN_PLACES.md`: every control of the former screen and its new place.

## The creation window (package 82)
One separate window beside the main one (`wp/ui/creation_window.py`); its preview is a `MainWindow(preview=True)`.
The whole description: ARCH/creation.md.

## The window of the first setup (package 97 B)
`wp/ui/setup_window.py`: comes before the first creation when nobody has stored a setting (`app.main` fresh -> `creation_start.first_start(setup=True)`),
later from View > "Set up for me...". It owns no setting: style, font_size, ui_scale (Auto = the setting is absent), abbreviations, roll_target,
roll_read. Skip / Esc puts back what was stored when it opened. The example is a real MainWindow (preview, never shown) with the demo hero in
`example-tmp` beside the settings, removed on leaving. Its size is not remembered: a stored size would be a setting. Tests: ui/test_p97_setup.py.
- Package 99: the top menu "Mine" = the page `own` (`wp/ui/ns_own.py`) in a PageWindow: search, all / the hero has / from friends, the kinds with counts, the list, the card. The forms of things, spells, statuses and feats and the window of a special attack have the live card at the right (`wp/ui/live_card.py`) on a screen from 1000 px at 100 %; on a narrower one the form stands alone. The line over the board (`hint_bar.py`) offers old copies when a hero is opened.

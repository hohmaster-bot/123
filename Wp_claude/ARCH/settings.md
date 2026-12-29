# Settings (D13, D22, package 19)

Settings are DATA with a schema: `wp/settings/data/settings_schema.json` (id, domain, type, default, allowed / min /
max, group, i18n label and description ids). Code never lists setting keys by hand.

## Domains
| Domain | Where it lives | Changed by |
|---|---|---|
| rules | `Character.rules_settings` (character file) | character commands `set_rule_setting`, `reset_rule_setting`, `reset_settings_group` |
| character | `Character.char_settings` (character file) | `set_char_setting`, `reset_char_setting`, `reset_settings_group` |
| app | `<user data folder>/app_settings.json` (global) | settings commands (`settings_set`, `settings_reset`, `settings_reset_group`, `settings_export`, `settings_import`) |

## Layers (like catalogs, D21)
- Shipped: schema defaults and `default_profiles.json` (read-only, install folder).
- User: `app_settings.json` keeps only what the user changed, plus profiles, quick buttons, images. Unknown keys and
  record fields are kept, unknown top-level fields dropped. Atomic save (temp file + replace). Files of later
  versions: ARCH/compat.md.

## Layout profiles (per mode: classic, lite; many each, one active)
- Classic profile: panels (id, visible, size, position / dock, tab order) and cells (id, source, kind number / bar /
  icon / text / button, label, size, grid or position, colour rules, click action, icon, visible).
- Lite profile (packages 75 / 76, `wp/settings/lite.py`): pages [{id, name, panels}] (panels = kinds of KINDS in their order: blocks
  of the main window or tab pages; name "" = the name of the program), plates {place id: [x, y, w, h]} (place id "<page>/<kind>";
  the quick panel, the bar and the pill have one place for all pages; h 0 = by the content; not there = `wp/ui/lite_places.py`),
  scale 80-150, opacity 30-100 (absent = the theme's overlay_opacity). Commands lite_page_add / rename / move / remove (the last
  page stays), lite_panels, lite_place, lite_place_reset. No keys here: see "Hotkeys".
- Commands: profile_create / duplicate / rename / delete / set_active / set / export / import; layout_add / edit /
  remove for panels, cells, elements.
- A cell source is a reference resolved by the model (`wp/settings/layout.py`): resource:, ability:, status:, pool:,
  skill:, value:. A broken reference gives a warning, never a crash.

- Package 38 (decision 8): the classic profile field notes = [{"id", "target", "text"}] holds the "!" notes
  (wp/settings/notes.py Qt-free, settings commands note_add / note_edit / note_move / note_remove in
  wp/settings/note_cmds.py; target = a block id of the profile or tab:<tab id>; ids note_<n> made by the program);
  profile_reset keeps the notes; the window draws them (wp/ui/note_marks.py).

## Design profiles (package 75, owner; closes Q511)
- `wp/settings/designs.py`: a design = the app settings marked `"design": true` in the schema (theme, density, text, flask sizes
  ...) + both layout profiles (blocks, tabs, strips, the size of the quick panel, all of Lite). Every character has its own;
  opening a character (`Session` -> `designs.enter`) makes it live. The rule set (Механики) stays in the character file.
- Stays with the character and is never copied: the cells of the quick panel, the "!" notes, the order of the pools.
- AppSettings keeps `designs`, `design` (the live one), `owners` {character: {design, own}}, `owner`. The live design is the
  usual values and profiles, so every reader and command works on them as before; its record has no content (one place only).
- A character without a record starts with the SHIPPED look (package 76, Q516): `adopt` gives an empty content (SHIPPED = nothing
  changed). Only while nobody owns a design (the first character of the program) it takes the look that is live.
- A new character: `wp/ui/new_character.py` asks the name and, when there are designs, the look: the shipped one is chosen, the
  others are the designs there are. `Session.new_player(name, look)` -> `designs.given`: a copy, without cells and notes.
- Commands: design_choose (share a profile), design_copy (keep one under a name), design_rename, design_delete (refused while a
  character uses it), design_load (copy into the open character's; a shared one becomes its own first).
- Window: View > «Профили дизайна...», «Загрузить профиль персонажа...», Settings > Внешний вид (`wp/ui/design_dialog.py`).
- Not in a design: window and dialog sizes, language, program hotkeys, default_mode, quick buttons, images.
- Thickness of the bars (B2): resource_size has six groups (`wp/app/bar_sizes.py`: hp, balance, spirit, mana, pool, account);
  `wp/ui/bar_tools.py` over the resources, the editor mode only.
- Tests: storage/test_pkg75a.py, ui/test_p75a.py, test_p75d.py; breaks/pkg75.py.

## Quick buttons
- id, label, icon, action (a command id + params) or macro (a plain list of existing commands, run in order, all or
  nothing), hotkey, group, order. Usable in both modes.

## Images
- Registry records (id, name, file under `<user folder>/images/`, kind icon / picture / background, tags) and
  `image_for` ("kind:id" -> image id). A missing file gives a placeholder + warning. image_add / image_remove /
  image_rename / image_set_for; extensions and the size limit are app settings.

## Hotkeys
- Package 76 (owner): ONE table for the whole program, the app setting `hotkeys` {action: key}, only what differs from the schema
  default; "" = no key (`wp/settings/keys.py`; commands key_set, key_reset, keys_reset). Actions: toggle_mode, exit, fold, through,
  sheet, page:<page id>, cell:<row>:<column>, menu:<id> (package 79). Defaults: Ctrl+Shift+W, Ctrl+Alt+Q / H / O, F2-F5 the pages (F5 = «Заклинания», package 80), Ctrl+Shift+1..0 the first
  row of the quick panel; the second row has none. Package 77: not Ctrl+Alt+digit (Ctrl+Alt is AltGr on the European layouts: AltGr+2 = @
  could not be typed while Lite was unfolded); a Ctrl+Alt key that types a sign on a layout of this Windows warns (`overlay_win.altgr`).
- A key used twice is a WARNING, never refused; the first action of the table works. `wp/app/key_table.py`: the rows (groups modes,
  pages, cells, menus, full), `double`, `wanted` = what must be registered now. A page or a cell that is gone leaves no key behind.
- Window: Settings > «Клавиши» (`wp/ui/keys_box.py`, `key_edit.py`), the pages also in Settings > «Лайт» and in the page editor.
  A key held by another program and a plain letter / digit are named under the row.
- Quick buttons keep their own `hotkey` field. Tests: storage/test_pkg76a.py, ui/test_p76a.py; breaks/pkg76.py.

- [package 26 B] resource_display allows "flask"; resource_segments[resource] = the tick step of a flask (0 = none).
- [package 27] Type folder_name (backups_folder): one folder name, not "", ".", "..", no separator. Rule constants
  carry min / max (dividers >= 1), map key sets and value types from constants.json; NaN / inf are refused; a character
  file with a constant outside its limits is damaged. New app settings: journal_mode (short | full, default full),
  journal_short_max 100, journal_archive_at 1000, journal_archive_keep 100. image_add checks the file content
  (png / jpg / gif / webp / svg); profile_set takes only the profile fields; settings_import refuses image records
  outside images/ and deep nesting.
- [package 31] Hints: hints_seen (dismissed ids), hints_off; hint_dismiss(hint_id), hints_reset;
  screen_settings.hint_visible / hints_view (ids in wp/settings/data/hints.json, texts hint.<id>). Layout:
  screen_settings.layout_warnings(app, mode, pid, window) -> block_under_minimum / hp_controls_hidden /
  block_outside_window (never refusals); profile_reset(mode, pid). Tubes: resource_style (glass | flat),
  resource_size {resource: [w, h]}, pool_order, pools_large (max_items 3). Background:
  background_image, background_dim 0-100, background_readable. A list key may carry max_items.
- [package 33] resource_size defaults are horizontal tubes (w, h px at 100 %): HP [240, 26], balance / spirit / mana
  [240, 20], pools [240, 18] (Q222). Fonts: font_family ("" = the theme family, then the system UI font),
  font_family_numbers ("" = the family), font_size (the base size, USED since package 33: closes Q216); ui_scale
  multiplies on top. Own buttons under a resource: a quick button with group "resource:<id>" (Q223).

- [package 70] resource_autoswitch is gone (Q484): a flask has the size of resource_size; the width is the most it takes in a
  wide column. An old settings file that names it opens, the field is dropped.

Package 96: `lite_rest` Ctrl+Alt+B (the window with the tabs of the new Lite), `menu:skills` F8, `menu:creature_1..3` F9, F10, Shift+F9 (F11 is the full
screen of a browser, F12 cannot be registered); the former keys stay (Q703).

## Radial menus and big tabs (package 79)
- Radial menus: the classic profile field `radial_menus` = [{id, name, source, items}], source list | pages | attacks |
  maneuvers | spells | stances; absent = the shipped ones (`wp/settings/data/radial_menus.json`, with the times and the items per wheel). It stays
  with the CHARACTER, like the cells (`designs.OWN_FIELDS`). Commands menu_add / rename / source / move / items / delete,
  menus_reset, menus_add_shipped (`wp/settings/radial_menus.py`). Items of a list = cells of the quick panel (`quick_cells.KINDS`, new: page,
  attack, maneuver, stance): one press for both (`wp/ui/quick_run.py`).
- Six shipped wheels (package 81): pages F1, attacks F2, actions F3, maneuvers F4, spells F5 (favourites, the last cast from
  the journal, by circle), stances F6. An EMPTY wheel takes no key (the key goes to other programs; Settings says «пусто»).
  The keys that came in package 81 (`late_keys`) are not taken from a menu the player gave them to: the wheel stands without a
  key, with a note.
- Key of a menu = action `menu:<id>` of the ONE key table (group "menus"). A short action and a menu on
  one key are a normal pair; two menus on one key warn, the first works.
- Holding: `wp/ui/hold_keys.py` (no keyboard hook: RegisterHotKey, then GetAsyncKeyState of that key while it is held; in the
  full window the key events of Qt, not while a text field has the focus). Window `wp/ui/radial_window.py` (a wheel of equal
  sectors), geometry Qt-free `wp/app/radial.py`, settings `wp/ui/radial_box.py` (Settings > quick access).
- App setting `big_tabs` (small default / always / never; not part of a design): the tabs of `shell.json` "big_tabs" take the
  whole window by themselves below its width in units of ui_scale (`wp/ui/big_tabs.py`); never saved, never in combat.
- Tests: model/test_pkg79*, ui/test_p79a-e, ui/test_p81d; live: tests/live/live_keys.py; breaks/pkg79.py.

## Autosave and closing (package 51, owner Q379)
- `autosave` (app, bool, default on; Settings window check box). On: closing the window or the character saves the
  changes (no question). Off: closing with unsaved changes asks Save / Do not save / Cancel (`MainWindow.unsaved_answer`,
  `Session.close(save=...)`, `Session.close_question()`); Cancel keeps the window and the character. Opening another
  character or a new one asks the same.

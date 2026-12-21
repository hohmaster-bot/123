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
  record fields are kept, unknown top-level fields dropped, no migrations. Atomic save (temp file + replace).

## Layout profiles (per mode: classic, lite; many each, one active)
- Classic profile: panels (id, visible, size, position / dock, tab order) and cells (id, source, kind number / bar /
  icon / text / button, label, size, grid or position, colour rules, click action, icon, visible).
- Lite profile (package 75, `wp/settings/lite.py`): pages [{id, kind, key}] (kind = "combat" or a tab page), plates {plate id:
  [x, y, w, h]} (h 0 = by the content; not there = layout_spec.json "lite"), scale 80-150, opacity 30-100 (absent = the theme's
  overlay_opacity), show_hotkey, click_through_hotkey, exit_hotkey; elements stays for part 2. Commands lite_page_add / set /
  remove (the last page stays), lite_place, lite_place_reset. A stored lite profile without pages is older than the mode and
  gives way to the shipped one.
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
- A character without a record gets a copy of what is live: so the one layout of the versions before became the profile of
  every existing character, with a copy of the old cells too.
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
- Two actions on the same key (modifier order does not matter) are refused: app hotkeys, quick buttons and each
  Lite profile's own hotkeys are checked together.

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

## Autosave and closing (package 51, owner Q379)
- `autosave` (app, bool, default on; Settings window check box). On: closing the window or the character saves the
  changes (no question). Off: closing with unsaved changes asks Save / Do not save / Cancel (`MainWindow.unsaved_answer`,
  `Session.close(save=...)`, `Session.close_question()`); Cancel keeps the window and the character. Opening another
  character or a new one asks the same.

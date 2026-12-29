# Themes (D24, package 21)

- A theme is token data: colors (`#rrggbb` or `#rrggbbaa`: background, surface, text, muted, accent, accent_text, border,
  success, warning, danger, info; resources hp, balance, mana, spirit, comfort, pain, ot, morale; AC layers ac_*),
  fonts (family, base, small, large > 0), radius, spacing, border_width (>= 0), icon_style, overlay_opacity (0..100).
  The token list is data: `wp/theme/data/theme_schema.json`.
- Two layers like catalogs (D21): shipped `wp/theme/data/themes.json` ("light", "dark"; sample values) and the user
  file `<user folder>/themes.json` (overrides, tombstones, own themes); catalog store format, ids, atomic save.
- Commands (`wp/theme/themes.py`): theme_add, theme_edit (colors / fonts merged key by key; a shipped theme gets a
  user override), theme_remove, theme_duplicate, theme_set_active (the app setting `theme`), theme_export /
  theme_import (a text code). Refusals: missing_token, bad_color, bad_size, not_found, wrong_kind.
- `wp/theme/qss.py` builds the QSS text from the tokens with the template `wp/theme/data/qss_template.json`
  (selector -> declarations with `{token}`); pure Python, no PySide6 import anywhere (a test checks).
- [package 31] Shipped: dark (the default; an unknown active id falls back to it), light (soft, never pure white),
  grey_blue (low contrast). Tokens for the whole Classic screen v2 (pool, overload_chip, temp_hp, bp, tube_*, chip_*,
  threshold_*, action_square / action_spent / reaction_square, strip / editor / hidden / hint / background overlay;
  scalar tube_gloss). theme_copy, theme_reset (drops the user override of a shipped theme), active(app, layers,
  system_dark) with theme_follow_system / theme_light / theme_dark; contrast_ratio (WCAG 2) and warnings(theme)
  (low_contrast below theme_schema contrast_min 4.5, never a refusal); view(app, layers).
- [package 32] qss.build_qss(theme, scale=1.0, fallback=None): the window shell style sheet = the template rules + the
  "shell" rules of qss_template.json; a token the theme lacks comes from the dark theme; fonts at least min_font_px 11
  (before the scale), fonts and spacing times the scale (Python round); #rrggbbaa -> rgba(r, g, b, a) because Qt reads
  8-digit hex as #aarrggbb. qss.scaled(theme, scale) gives the same tokens to the UI (layout gaps).
- [package 33] qss.fonts(theme, family, numbers, size, installed, system) -> font_family / font_numbers / font_base /
  font_small / font_large: the app setting family (if installed) over the theme fonts.family over the system UI font;
  the numbers family (app setting font_family_numbers) over the OPTIONAL theme token fonts.numbers (theme_schema
  fonts_optional) over the family; the base = the app setting font_size, small / large keep the theme ratio; the
  scale and the 11 px minimum apply after. build_qss / scaled take fonts=; the token font_numbers styles the numbers
  (QLabel#value, #big, #over_max). tube_gloss is a flat token too (the tube highlight).
- [package 67, UI/DESIGN_ADDENDUM_1.md] Where the lines above differ, this one wins. `wp/theme/contrast.py`: WCAG with alpha
  composited (a half-transparent background over black and white); the pairs, their limits (4.5 / 3) and the element
  each makes unreadable are data (theme_schema.json "pairs"); a shipped theme must pass all (a test), an own theme is warned
  with the NAME of the element. `vision.py`: protanopia / deuteranopia / tritanopia (Machado 2009) + CIEDE2000, the signs
  beside the colours = theme_schema.json "marks". `system_contrast.py` + `wp/ui/look.py`: a Windows contrast theme replaces
  every theme by the five system colours. The type scale 12 / 13 / 14 / 18 / 24 / 28 with line heights; font_small is gone;
  min_font_px = 12 AFTER the scale. qss_template.json: spaces space_1 .. space_8 times the density (compact 0.75, normal 1,
  roomy 1.25; app setting `density`), controls 28 / 32 px, min_target 24 (never times the density), the states and the three
  kinds of buttons (`wp/ui/components.py`, `wp/ui/data/button_kinds.json`). No Lite plate yet: it must use overlay_opacity
  (contrast.overlay_contrast checks the text on it). Tables: `tools/theme_check.py`; literal paddings: `tools/ui_spacing.py`
  (a list only; stage 4 enforces); pictures and the size checks: `tools/ds_look_shots.py`.
- [package 97] SIX shipped styles in ONE list with groups (`themes.STYLES`, `themes.groups`, `theme_logic.names / fill`): plain light, dark, grey_blue
  (shown "Blue"); special gold, neon, parchment; own themes below. Over package 67: the empty bar of the light style is sand (#cfc6b4), not dark.
  A SKIN = a theme with the field `skin` + one class in `wp/ui/skins` (`PAINTERS`); an unknown name = calm. `overlay` = its colours for Lite and
  the wheels (`themes.over_game`, `look.over_game`), `overlay_through` = how pale the glass of "Through" may be (every text stays 4.5 : 1).
  The tokens of the skins (`skin_tokens` of the schema) are `derived`: an own theme without them opens. `fonts.title`, `fonts.title_size`.
  Who paints: `skins.now()` (None = calm) gets a rectangle and a `State`; it never leaves the rectangle. A frame = `skins/sheet.py Sheet`
  (blocks, cards, plates; painted once per size), nk.Button / Cell / Strip / Counter / Tube / the parts of a wheel (`radial_paint.wedge`) ask it
  themselves; every other QPushButton takes the pictures of `wp/theme/data/skins/<skin>` through qss_template.json "skin" (made by
  `tools/make_skin_images.py`: run it after a change of a painter or a colour). A fault while painting ENDS the program: test_p97_skins "sizes".
  A fourth skin = an entry of themes.json, a class, a line in PAINTERS, its name in STYLES and i18n. Contrast of the real pixels:
  `tools/skin_contrast.py`. The drawings: `UI/skins/`.

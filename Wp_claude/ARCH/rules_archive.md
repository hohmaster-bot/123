# Rules archive (D43, package 43)

Retired and superseded rules, replaced decisions, old package notes a later package changed, and text that was
merged into the mechanisms reference: MOVED here word for word with their origin; a one-line pointer stays where
they were. Nothing here is a current rule. Search by origin (`grep -n "^### "`); never load the file whole.
Closed open questions are archived separately: ARCH/questions_archive.md.

## Moved in package 43 P2

### ARCH/decisions.md, row D3 (superseded by D20)

| D3 | A | Two exclusive modes: Classic (full-screen sheet, Alt-Tab/hotkey) and Overlay (light, always-on-top panels). Never shown together: enabling one disables the other. Each has its own independent settings. Both have an edit mode that works differently. Split removed. Superseded by D20 (Classic and Lite). | Owner, 2026-11-17. See `surfaces.md`. |

### RULES/races.md, the intro line (the kind races was retired in package 40)

a race is catalog data (kind races), every entry names its module.

### RULES/races.md "Taking and changing a race" (retired in package 40, decision 4)

- [RETIRED in package 40, decision 4] Changing a race (the list of everything with the old race source, confirmed,
  removed, the new race added): replaced by the free race name and the ready packs ("Package 40" below).

### RULES/races.md "Package 37" (the Northerner placeholder feats, replaced by "Package 38")

 Northerner: Endurance and Toughness are placeholder
    feats (the owner's text is needed) - replaced by "Package 38": real feats.

### RULES/races.md "Package 39 [decision 4]" second bullet (taking / changing a race: superseded by package 40, decisions 3, 4)

- The player takes all abilities of a race (taking the race, as before) or only the ones he wants from the catalog
  (e.g. only Mordon type 5); abilities of another race may be taken too (Copying / Universality). A taken ability has
  the source race:<its race>; changing the own race removes only what has the old race source.

### RULES/training.md "Purchase and progression commands", exchange_comfort (superseded by package 16 G2, Q107)

 An
  item / class bonus to the rate has no field yet (Q107).

### RULES/training.md "Purchase and progression commands", buy_professionalism (superseded by package 25 B, Q104)

 "Only classes without their own professionalism" and "skills from the
  class list" cannot be checked yet: there is no class data (Q104).

### ARCH/ac_variants.md, the whole file (merged into ARCH/mechanisms.md "AC cells and variants")

# AC cell variants (D26, package 24; RULES/ac_zones.md "Variants and settings")

- Data: `wp/rules_data/ac_zones.json` (cells with presets, mirror, variants melee / melee_parry / ranged).
  Cell rules: constants of group `ac_zones` (parry_cells, dex_loss_cells, shield_cells by type,
  ranged_ignores_parry, ranged_keeps_shield, dex_loss_chance_pct) and `hands.default_shield_side`; per character via
  `set_rule_setting`; listed by the defense view (`settings`).
- Effects change them: targets parry_cells / shield_cells / dex_loss_cells (effect cells, value sign = add / remove),
  dex_loss_chance_pct; `Effect.cells` scopes any AC bonus or the parry layer to cells (`Bonus.cells`).
- Code: `wp/core/ac_zones.py` (ZoneRules, cell_variants), `wp/model/ac_zones_view.py` (rules from the character,
  held shields with sides, parry per cell, display hints from the app settings ac_cell_primary / secondary / slash).
- `core/ac.layer_parts(..., cell)`: cell-scoped bonuses count only in their cell; the old modes use their preset
  cell (front / parry / touch 2, flank 6, flat-footed 8). Package 27 (owner, review 5 F15): the defense view takes
  the modes FROM the cells (`ac_zones_view.modes`): flank = the cell of the side without a shield (6, or 4 when every
  held shield is in the right hand); with the shield in the left hand the old numbers do not change.

### RULES/catalog.md "Catalog files", the Format bullet (mechanism -> ARCH/mechanisms.md)

- Format: {"kind", "format": 1, "title", "counter", "retired", "meta", "entries": [...]}. Every entry: a stable id (made
  by the program from the name: transliteration, a number from the file's counter on a collision; a deleted id goes
  to "retired" and is never given again), name (free text), sample (bool), the fields of its kind. Unknown entry
  fields are KEPT on edit and save and never interpreted; unknown top-level fields are dropped on load (no
  migrations). The fields of each kind (name, type, required, allowed values) are DATA: catalog_schemas.json.

### RULES/catalog.md "Catalog files", the commands bullet (mechanism -> ARCH/mechanisms.md)

- Catalog commands are the ONLY way to change a catalog (like character commands, D5): catalog_add_entry,
  catalog_edit_entry, catalog_rename_entry (id stays), catalog_remove_entry, catalog_duplicate_entry,
  catalog_reset_entry, catalog_import_entry, catalog_create. Refusals carry a reason id + params. Saving is atomic
  (temp file + replace; a failed save keeps the old file). The UI later reads catalogs through the catalog view (list
  with a filter text and a sort; get, with the layer shipped / user / override) and writes them only through these
  commands.

### RULES/buffs.md "Effect targets of every sheet number", the Sources bullet (mechanism -> ARCH/mechanisms.md)

- Sources: active statuses, owned feats (stance feats while active), injuries, quirks not burned, templates, the
  acting tab of worn / held items and of items at the base. Typed bonuses stack by the normal rules (same type ->
  larger wins; flat and dodge add); block_bonus applies.

### RULES/buffs.md "Effect targets of every sheet number", stored maxima (D6; GOTCHAS.md; ARCH/mechanisms.md)

- Stored maxima stay base values (mana Pool, slots): the effect is added on read; rests and casts write back the
  current only.

### STATUS.md "Where things are" (after package 42; replaced by the mechanisms reference)

## Where things are
- Plan: ROADMAP.md. Finished packages: ARCH/history.md. Closed questions: ARCH/decision_log.md.
- Window shell, resources block: ARCH/surfaces.md "Classic window shell" (D32, D33); wp/ui, run_wp.py; tests/ui.
- Prompt template for new packages: Wp_claude/PROMPT_TEMPLATE.md.
- Settings: ARCH/settings.md (D22), wp/settings/. Rule constants: ARCH/constants.md (D23), wp/rules_data/.
- Texts, themes, panels: ARCH/i18n.md, themes.md, panels.md (D24); wp/i18n, wp/theme, wp/panels.
- Session layer for the UI: ARCH/app_layer.md (D25, D29: input checks, undo, journal archive), ARCH/view_contract.md
  (tools/make_view_contract.py); wp/app. Parameter kinds: wp/commands/data/params.json; app limits: wp/app/data/limits.json.
- Hands, doll layout, AC cell variants: ARCH/doll_hands.md, ARCH/ac_variants.md (D26). Classes, undo: ARCH/classes.md (D27).
- Catalogs: wp/catalog/data/<kind>.json, packs / race_abilities / trainings one file per module (D21, D36, D38, D39:
  source label per file, catalog_index filters, catalog_buy / catalog_add, pack_buy / pack_add, several user files
  per kind); rule data: sheet_targets.json,
  defense_layers.json, catalog_schemas.json.

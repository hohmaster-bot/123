# Catalog [OWNER]

- The catalog is a DATABASE of everything: items, weapons, weapon groups, feats, class/race abilities, spells, injuries, recipes...
  Loaded from files dropped into a folder on the PC (and later maybe from a shared link, e.g. cloud drive: give a link, others get the data).
- Any character can buy or copy (get) anything from it: feat, class ability, race ability, etc.
- Filters COMBINE: category + sub-filter + source/country.
  Examples: Items = all items; Items + Weapons = weapons only; Items + country X = items of X; Weapons + country X;
  Weapon groups + country X = all groups of X (add at level 0, then train); filter by class name "wizard" = all its class abilities
  (take those needed for the level).
- Sort/filter axes: weapons, armor and shields, source (tag = player name or module), magic items, spells, feats, "other".
- Users create their own catalogs and entries; players share files. Anything a player creates can be put into a catalog.
- Enabled catalogs: one list for the user (global), not per character.
- Weight in catalog rows [OWNER]: "L" = 1 L; a plain number N = N * 10 L (1 = 10 L = 1 B). The unit "B" is not
  written in the rows.
- Skills: the default skill catalog ships with the app as data (skills_list.md, 45 templates); see skills.md "Skill catalog".
- Armor and shields [OWNER, package 9]: two example data sets ship as data (since package 18 both live in the
  catalog file armor_shields.json, field "set": set_1 "Country 1", 8 rows; set_2 "Country 2", 15 rows). They are tables from a game, rules may differ per game: plain
  selectable data sets, not hard rules; another value of "set" is one more set. Row fields: id, name, kind
  (armor / shield), category (armor light / medium / heavy; shield light / heavy / tower), weight, price (text as
  written), access_class (set 1 only), ac_bonus, touch_bonus, max_dex, skill_penalty (positive = penalty),
  speed_penalty_ft, spell_penalty_mana, spell_failure_pct, special ("+" column of set 2), hardness, hp, durable.
  English names for now; the owner adds Russian names later. [OWNER, package 10, closes Q53] Set 1 "magic" numbers
  are a positive extra mana cost (source -1 -> 1); weight "(1)" = 1 = 10 L as usual; access class and set 2 "+" are
  data; rules per game may change.
- Shop is just a layer on the catalog [OWNER]: taking an item from the catalog can buy it at once (gold deducted automatically);
  taking a feat can buy it for training (only if the checkbox "pay with training" is on). Items only for gold.
  [OWNER, package 17] Money is NARRATIVE: the app keeps no money and deducts nothing (Q122 closed); the shop layer
  only copies an item from the catalog.
  Old characters are not migrated (D1).

## Feats [OWNER, package 38, decisions 2, 3]
- Toughness: +3 HP; for every Hit Die beyond 3, +1 HP: HP bonus = max(3, Hit Dice); Hit Dice = the character level.
  Tests: level 1 -> +3, level 3 -> +3, level 7 -> +7.
- Endurance: +4 situational (with a note each, never in a total) on Swim checks vs nonlethal damage from exhaustion;
  Con checks to continue running, vs nonlethal damage from a forced march, to hold breath, vs nonlethal damage from
  starvation or thirst; Fort saves vs nonlethal damage from hot or cold environments and vs suffocation damage.
  "May sleep in light or medium armor without becoming fatigued" is text only.

## Two names [OWNER]
- Everything can store two names: the list name and a short name (used on chips and buttons).
- Plan (not rule): button label may be replaced by an image.

## Catalog files [OWNER, package 18, D21]
- Every catalog is ONE self-contained JSON file that the program (and later the UI) loads, lists, edits, adds to,
  deletes from and creates from scratch with no code change. One shipped file per kind in wp/catalog/data/:
  weapons, armor_shields, items, spells, statuses, skills, weapon_groups, feats, damage_types, doll_slots. A user can
  create more catalog files of a kind.
- Format: {"kind", "format": 1, "title", "counter", "retired", "meta", "entries": [...]}. Every entry: a stable id (made
  by the program from the name: transliteration, a number from the file's counter on a collision; a deleted id goes
  to "retired" and is never given again), name (free text), sample (bool), the fields of its kind. Unknown entry
  fields are KEPT on edit and save and never interpreted; unknown top-level fields are dropped on load (no
  migrations). The fields of each kind (name, type, required, allowed values) are DATA: catalog_schemas.json.
- Two layers: shipped catalogs (read-only, the install folder) and user catalogs (a folder next to the characters,
  catalogs/<kind>.json; more user files of the same kind are named <kind>__<name>.json, package 22 B9, Q152).
  A user entry with the same id wins ("override"); removing a shipped entry writes a
  tombstone into the user file; reset drops the override or the tombstone. The program never writes into the
  shipped folder. The program's own loaders (weapons, groups, armor, feats, skills, damage types, doll slots) read
  through this layer.
- Catalog commands are the ONLY way to change a catalog (like character commands, D5): catalog_add_entry,
  catalog_edit_entry, catalog_rename_entry (id stays), catalog_remove_entry, catalog_duplicate_entry,
  catalog_reset_entry, catalog_import_entry, catalog_create. Refusals carry a reason id + params. Saving is atomic
  (temp file + replace; a failed save keeps the old file). The UI later reads catalogs through the catalog view (list
  with a filter text and a sort; get, with the layer shipped / user / override) and writes them only through these
  commands.
- [package 26 C] Experience is not a catalog: it is a log on the character (narrative.md "Experience").
- Sharing: one entry -> a text code (export) and back (import as a new entry, gear.md "Item codes"); a whole
  catalog file can be exported / imported as it is.
- The rows shipped in package 18 for weapons, armor / shields, items, spells and statuses are TEST SAMPLES
  (sample = true) [OWNER]: the owner replaces them through the future UI.

## Sources and filters [OWNER, package 39, decisions 2, 3; D38]
- The source of a catalog entry is its catalog FILE: every file carries a source label (top field "source": id, name,
  name_i18n). Shipped: "Базовые" (core: the single-file kinds), "Ранниаг" (ranniag), "Godbound" (godbound) for the
  module files of a folder kind (races, trainings, race abilities). A user-made file gets its own label when it is
  created (catalog_create source = the label name); a user file without one has the label "user" ("Свои").
- Entries inherit the label of their file; an edited shipped entry (override in the user file) keeps the label of its
  shipped file. An entry's own module tag must agree with its file label: a conflict is a load warning (listed in the
  catalog window), never a refusal.
- The catalog window has two filters that work together: SOURCE ("All" + every label found in the loaded files, built
  from the files, never a hand-kept list) and TYPE ("All" + every catalog kind). Example: "Ранниаг" + races = the 9
  races of the file ranniag.json; "All" + "All" = every entry (154 shipped in package 39 P2).

## Buy and Add [OWNER, package 39, decision 5; D38]
- Every catalog entry a character can hold has two buttons. "Купить" (Buy) pays its price and checks its conditions
  (needs, limits, unlock); "Добавить" (Add) is free with no conditions, the journal says "added free". Both are
  commands (journal, undo). Buy is greyed with the reason on hover when the entry has no price or a condition fails.
- Prices are training points: race abilities (price), feats (cost), trainings (price per unit; one unit per Buy). Any
  other currency only if the entry data names it (none does yet: items, statuses, skills, races are Add only).
- The source of what was taken is recorded as usual: a race ability race:<its race>, anything else catalog:<id>.
- Kinds a character takes: feats, race abilities, trainings, items, statuses, skills, races (Add a race = take it;
  a character with a race changes it in the Race tab). Tests: Add Mordon type 5 alone -> that ability only, training
  unchanged; Add type 5 then Buy its buy-out (500): training 2000 -> 1500; 400 training -> refused; Add Toughness ->
  HP + max(3, level).

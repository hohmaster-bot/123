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
- Weight in catalog rows [OWNER; unit: package 72]: "L" = 1 б (балк); a plain number N = N * 10 б (1 = 10 б). The old
  big unit "B" is not written in the rows.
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
  [OWNER, package 69; replaces package 17 "money is narrative", Q122] the line «Деньги»: a purchase takes the price of the
  card when it has one, below 0 = a warning (items_tabs.md "Money").
  Old characters are not migrated (D1).

## Own things [OWNER 2026-12-29, package 99: "a beta of the builder exists, it only has to be finished"; ergo/ux3_prompt.txt]
- The page "Mine" (the top menu) shows every entry of the player's own catalogs: all / the hero has / from friends, by kind. Own
  entries are edited in the play too; shipped ones only in the editor mode.
- A copy on the hero FOLLOWS its entry: after an edit it changes with it, one undo step. Its STATE stays: charges left, HP of the
  thing, its place, how many, the picks, what was paid. A field the player changed by hand on the sheet stays as he made it.
  A full thing stays full: 3 of 3 -> 5 of 5; 2 of 3 -> 2 of 5; 3 of 3 -> 1 of 1. Trainings, spells, statuses, things, feats and
  abilities follow; weapon groups as before (weapons.md "A group follows its catalog"); creatures, classes, skills do not (Q729).
- A hero who was not open then: at his opening a line offers "Update on the hero" (everything the entry says is taken) or "Leave".
- An entry that came by a code has the mark "from a friend"; the mark does not travel on.
- "Into mine": an own ability of the tab "Class" and a special attack made for one hero become a feat of the own catalog; the one of the
  sheet stays apart. An own weapon made after a pattern counts as that weapon ("Counts as").
- The card at the right of a form is computed on a copy of the hero with the commands of the program (`wp/app/own_card.py`): never a
  second calculation. The crit is said as the throw that confirms (combat.md "Crit"). The checks warn, they never forbid.
  Tests: model/test_p99_follow, ui/test_p99_forms, ui/test_p99_own, ui/test_p99_card.
- The button of an own ability, and a special attack, may put a status on: on oneself (its effects count) or on somebody else (the text and
  the timer only, no number of the hero changes). A thing that is used gives its status to the hero as before (Q731).
- A thing (worn, held, or a base buff) may bring special attacks: they are on the sheet while it is, and only while it is activated when
  it says so. Taken off = they go; the star and the uses left stay while they are there.
- A growing number is an ordinary formula said in words: "from level N so much" = at(level, ...), "+1 for every 4 BAB" = bab / 4 rounded
  down. Any other formula stays the text it is. Tests: model/test_p99_gives, ui/test_p99_gives_ui.

## Sources by design [OWNER, package 50, D-SRC / D-SRC2]
- D-SRC (owner, package 50): "Поскольку все изменения чарника у нас имеют конкретный источник, крайне важно, чтобы они (источники) располагались в расе, классе, предметах, квирках и так далее (по списку). И чтобы изменения были именно там. ПО ДИЗАЙНУ."
- D-SRC2 (owner, package 50): "В крайнем случае статусы. Если способности дают временные изменения, то они создают статус (баф) при применении. Если постоянный бонус, то он просто учитывается. Если включить / выключить, то это по сути баф, который при условиях работает."
- Reading: every change of the sheet is a record of its own list (race ability, class ability, item, quirk, feat, status, injury, drive, training, rule set, or a typed sheet value) and shows under that record in Sources; temporary = a status put on use; permanent = an effect counted always; on / off = a conditional buff (a status or an effect with a condition).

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
Mechanism: ARCH/mechanisms.md#catalog-kinds-sources-buy-add-packs.
- Every catalog is ONE self-contained JSON file that the program (and later the UI) loads, lists, edits, adds to,
  deletes from and creates from scratch with no code change. One shipped file per kind in wp/catalog/data/:
  weapons, armor_shields, items, spells, statuses, skills, weapon_groups, feats, damage_types, doll_slots. A user can
  create more catalog files of a kind.
- Format, ids, layers and commands of a catalog file: ARCH/mechanisms.md#catalog-kinds-sources-buy-add-packs (the package 18
  text: ARCH/rules_archive.md).
- Two layers: shipped catalogs (read-only, the install folder) and user catalogs (a folder next to the characters,
  catalogs/<kind>.json; more user files of the same kind are named <kind>__<name>.json, package 22 B9, Q152).
  A user entry with the same id wins ("override"); removing a shipped entry writes a
  tombstone into the user file; reset drops the override or the tombstone. The program never writes into the
  shipped folder. The program's own loaders (weapons, groups, armor, feats, skills, damage types, doll slots) read
  through this layer.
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

## Search, type tabs, module [OWNER, package 46 P2-P4, 2026-12-07]
- Search: a box in the catalog, in both the Entries and the Ready packs tabs; it filters by name: case-insensitive
  substring, Russian and English names (name, name_en, name_i18n; the id too), live as you type, TOGETHER with every
  other filter.
- Types as TABS (owner wish): "All" first, then one tab per catalog type; each tab shows only ITS filters (data:
  wp/catalog/data/catalog_filters.json, not hard-coded per kind): race abilities: race, module; class abilities: class
  and a level range from - to (the level of an ability = the larger of its class level and its minimum level);
  spells: circle and class; classes, feats, weapons, weapon groups, styles and any other kind: module; the All tab and
  the Ready packs tab: module (assumption Q347).
- Module: an optional field "module" of every catalog entry and pack; the values are the module list (data:
  wp/catalog/data/modules.json: Classic, Godbound, Ranniag; a new module = one more line). Owner: "an entry WITHOUT a
  module is NOT found by the module filter" ("All modules" still shows it). The shipped race abilities and race packs
  carry the module of their file; owner: "Классы вне модуля работают": the classes, class abilities and class packs
  have no module. The entry forms have the module field (a chooser: none + the list). Switching module MECHANICS is
  package 47. The module tag / file label load warning stays as above (Q348).
- Package 47: the kind mechanics is the tab "Механики" (the rule sets; RULES/modules.md); it has no filters; its
  entries carry no module field.

## Buy and Add [OWNER, package 39, decision 5; D38]
- Every catalog entry a character can hold has two buttons. "Купить" (Buy) pays its price and checks its conditions
  (needs, limits, unlock); "Добавить" (Add) is free with no conditions, the journal says "added free". Both are
  commands (journal, undo). Buy is greyed with the reason on hover when the entry has no price or a condition fails.
- Prices are training points: race abilities (price), feats (cost), trainings (price per unit; one unit per Buy). Any
  other currency only if the entry data names it (none does yet: items, statuses, skills, races are Add only).
- The source of what was taken is recorded as usual: a race ability race:<its race>, anything else catalog:<id>.
- Kinds a character takes: feats, race abilities, trainings, items, statuses, skills (package 40: races are ready
  packs, below). Tests: Add Mordon type 5 alone -> that ability only, training
  unchanged; Add type 5 then Buy its buy-out (500): training 2000 -> 1500; 400 training -> refused; Add Toughness ->
  HP + max(3, level).

## Single entries [OWNER, package 40, decisions 1, 2]
- The catalog is a catalog of SINGLE abilities, feats, items, statuses, trainings ...: no sets inside an entry; every
  entry is added on its own and carries everything it needs (races.md "Package 40").

## Ready packs [OWNER, package 40, decision 3; D39]
- A ready pack is a catalog entry of the kind packs: a list of catalog entry refs and a pack kind (race now;
  class_level later, e.g. "Mage, level 3" = only the level 3 abilities; levels 1 and 2 have their own packs).
- The catalog window has a separate tab "Готовые наборы" (sections by pack kind). A pack has Add (all its entries
  free) and Buy (pays the sum of the prices of its entries that have a price; the others come free; the conditions of
  every entry are checked in the pack order; refused with nothing added when one fails or the training is short).
  An entry the character already holds is skipped (not paid). One command, one journal line, one undo step.
- Taking a race pack sets the race name of the character to the pack name. Tests: Add pack Mordon -> its 11
  abilities, race name Mordon, training unchanged; a pack Flight 600 + Good flight 300: Buy 2000 -> 1100, with 800
  refused.
- [OWNER package 45, closes Q309] A shipped race pack ALSO holds the priced traits of its race (Rahim Flight 600 and
  Good flight 300, Skerde Sea dweller 100 and Hold breath 100); Buy of such a pack pays their prices, Add takes them
  free. The Mordon histories and their buy-outs stay single entries (Wp_claude/tools/make_race_packs.py --priced).
  Tests: Buy Rahim 2000 -> 1100 (800 refused); Buy Skerde 2000 -> 1800.

## Remove in the editor mode [OWNER, package 40, decision 5]
- In the Editor mode only ("Режим редактора") every taken ability, feat, item, status, quirk and training has a
  "Удалить" button (a command: journal, undo). Removing it removes all its bonuses and changes: its effects, and what
  taking it added (granted feats, statuses, charges, pools, quirks, languages, rerolls; the base speed it replaced
  comes back). No refund of training points (undo is the way to fix a mistake). Not visible outside the Editor mode.
- Tests: remove Wall of Bones -> Toughness gone, CMD back, comfort per fight back to the general rule; remove an item
  -> its effects gone; training points unchanged; undo restores all.

## Player catalog files [OWNER, package 40, decision 6; closes Q301]
- The user layer loads SEVERAL files per kind (catalogs/<kind>.json and every catalogs/<kind>__<name>.json), each with
  its own source label; every label appears in the source filter (entries counted per label). An id already loaded
  from an earlier file is not loaded twice.
- Creating a new file asks its label (catalog window "Новый файл..." for the chosen type; the file
  <kind>__<label>.json). An entry edited keeps its file; a new entry and an edited shipped entry go to <kind>.json.
- A file without a label has the label "user" ("Свои").

## Editing the catalog [OWNER, package 41, decision 1; D40]
Mechanism: ARCH/mechanisms.md#generic-form-engine.
- In the Editor mode the catalog window has Edit (the generic form: every field but effects; effects keep their own
  editor), New entry (for the chosen type, into the user file of the chosen source), Duplicate (the copy stays in the
  file of its source), Delete (user entries only; a shipped entry can only be overridden), Reset (drops the user
  override of a shipped entry), Export / Import of a whole user file. An import never asks: an id already present is
  renamed (<id>_2 ...) and listed in the result. Every change goes to the user files; the shipped files never change.

## Taking weapons, armor, shields and spells [OWNER, package 42 P4; Q304]
- Weapons, armor and shields are taken from the catalog into the inventory as items with the stored fields of their
  card (weight, damage dice as TEXT, crit, hands, weapon groups as a stored field, armor / shield bonus, max Dex,
  penalties, hardness, HP). The groups of the item decide its mastery (weapons.md "Training any group"); no training
  price for the item. [OWNER, package 69] Buy takes
  the MONEY price of the card, its number as written (items_tabs.md "Money"); a card without a price: Add only, Buy is greyed.
- Spells are taken into the spell list of the character (name, circle, classes, text, source catalog:<id>). Buy pays
  the new spell price of the training rules (20 + 10 * circle^2, half with a book); Add is free. A spell already
  taken from the same entry is refused.
- Classes: classes.md. Weapon groups [OWNER, package 78]: «Добавить» puts the group on the sheet at level 0 (weapons.md
  "Training any group"); Buy is not offered.
- Tests: Add a longsword -> an item with its weight and damage text; wear leather armor -> AC 10 -> 12; Add a spell
  -> the spell list; Buy a circle 0 spell -> 20 training; undo.

## Spell statuses by the tool [OWNER, package 57 P3; Q418]
- The status block of a catalog spell of circles 0-3 is made by `python Wp_claude/tools/build_spell_statuses.py` from
  the OGL English text (re-runnable; `--check` counts only). Every generated row has made "auto" and its text starts
  with "[авто, проверить]"; the owner checks the list `Wp_claude/tools/spell_status_review.md`.
- kind: the save line says "harmless" -> buff; a named condition or a penalty -> debuff; a lasting "+N ... bonus" ->
  buff; else no block. Rounds from the duration line (1 round/level -> level, 1 min./level -> 10 * level, 1 hour/level
  -> 600 * level). Escape DC from the saving throw line ("Воля, КС заклинания").
- Effects ONLY when the text names one number for a sheet target the program has (AC, attack, a save, a stat, speed,
  fixed temporary HP) and no doubt word; anything else is the text only. A debuff naming exactly one seeded condition
  gets that catalog status.
- A block with any row not made "auto" is hand-made and never touched (the package 56 seeds, Mage Armor: AC +4 armor,
  600 * level rounds; Shield: AC +4 shield, 10 * level rounds; Color Spray: debuff, Воля, text only).
- Psionic powers (package 57 P4; Q413, Q414): the SRD 3.5 powers are catalog spells of the module psionics, the
  discipline is the school, the circle the lowest level of the Level line, the mana from the circle table.
- Tests: model/test_pkg57b (Mage Armor 1800 rounds at level 3 and AC +4, Bull's Strength level 5 -> 50 rounds, a spell
  with no status, the counts, an idempotent re-run), model/test_pkg57c.

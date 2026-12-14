# Questions archive (append-only)
Closed, answered or superseded entries of OPEN_QUESTIONS.md, moved here word for word with their ids (package 38 P1).
Where the answer lives: ARCH/decision_log.md. Add new moved entries at the END; never edit old lines.

## Moved in package 38 P1 (closed by the owner decisions of package 38)
- Q280 | Mordon drawbacks: "no wound penalty" = no pain penalty (pain_penalty_per_pain -1); the bleeding loss and the comfort per fight have no rule in RULES, so no number to expose: text until the owner writes them. | write the rules if they should count | proposal (package 37)
- Q283 | Mordon type 5: the history's 5 charges are the -4 counter (spent by hand per attack, spend_charge; the -4 counts in combat while a charge is left: condition charges_left:feat:<id>); the reroll once per long rest and the 10 HP once per short rest stay text (the ability has one charge counter). | say if the reroll needs its own counter | proposal (package 37)
- Q287 | Northerner: Endurance and Toughness are placeholder feats (sample, price 0, no effects) until the owner writes them; the player takes them and links them to the Northerner. | write the two feats | proposal (package 37)

## Moved in package 38 P5
- Q276 | There is no effect editor in the UI yet: the target list is the view effect_targets (for the editor when it comes); a constant gets manual rows in the Sources dialog (editor mode). | as is | assumption (package 37)

## Moved in package 39 P1
- Q289 | Toughness: Hit Dice = the character level (decision 2 assumption); a class or race with extra or fewer hit dice would need its own rule. | as is until classes come | assumption (package 38)
- Q290 | Endurance: Swim = the skill Athletics (skill:athletics); the four Con checks have the new target check:con (the sheet has no Con check number, so they show only on the feat and in the effect list); the two Fort rows show in the Sources of Fort. | as is | assumption (package 38)
- Q294 | Mordon type 3 Banner of Blood says "1 comfort less for fights" too; the owner named only Wall of Bones, so Banner keeps its text (the same two const effects would do it). | add the effects if Banner should count | proposal (package 38)
- Q299 | Effect editor: it is open to the player in play (not only in the editor mode, "everything editable for free"); the race abilities of a race catalog entry keep their effects inside the race and are edited on the character (the taken ability), not in the race catalog; a shipped catalog entry edited gets an override copy in the user file (catalog.md, D21). | as is | assumption (package 38)

## Moved in package 40 (closed by the owner decisions of package 40)
- Q301 | Catalog sources: the user layer is still ONE file per kind (catalogs/<kind>.json, Q152): extra user files <kind>__<name>.json are not loaded, so a shared file of another player has to be imported entry by entry for now; a user file without a label has the label "user" ("Свои"), and the implicit empty user file adds no label to the list; an edited shipped entry keeps the label of its shipped file; a module / label conflict is listed under the catalog window summary. | say if dropped-in files should be loaded as their own source | assumption (package 39)
- Q305 | A race ability taken from the catalog alone brings its granted feats (Wall of Bones -> Toughness) but not the race's statuses / pools / quirks (Dance with blades, static pool ...): those come with the race entry; a taken feat has the source catalog:<id> (add_feat keeps "training"); an ability id shared by two races (vanguard, universality) has the catalog id <id>_<race> for the later races and keeps its id on the character. | as is | assumption (package 39)

## Moved in package 41 (closed by the owner decisions of package 41)
- Q307 | Race base parts (package 40 P2): the parts are stats (every stat:* effect, the Mordon manual +2 choices included), HP (hp_max), other race effects by target (Ragmal mana_max -> "mana"), speed, languages (the race text "choose two languages of the region" goes with it) and type (type tags); ids <race>_<part>, names "<race>: <part>" in Russian (характеристики, хиты, мана, скорость, языки, тип). Azana HP +12 stays the base part "HP" (decision 1) although the owner text names it under Unkillable monster; the static pool goes to Dynamo (its text), so Unkillable monster taken alone has its regeneration status but no pool to pay from. | say if a part should be split / joined differently | assumption (package 40)

## Moved in package 42 (closed by the package 42 text)
- Q320 | Training purchase buttons (package 41 P5): the row has every purchase with a simple choice (stat, skill rank, promote a skill to advanced, HP, base slot, reaction, attention course, weapon grade, combat basics, shield / armor grade, learn a language (1 project, not native), make a language native, new seed, sprout a seed); the purchases with a structured input (professionalism with its skill list, learn a spell with its circle, spell upgrades, buy a maneuver, the comfort exchange, the attention conversions) are not in the row yet. The price shown is the training a dry run of the command spends. | say which of the others are needed | assumption (package 41)

## Moved in package 43 (closed by the owner decisions of package 43)
- Q169 | A hidden item property with tab "base" joins the "not activated" tab; "activated" joins the activated tab (one tab acts, D17). | as is | assumption (package 25)

## Confirmed by the owner in bulk 2026-12-06 (may be revised on request)
- Q23 | Temp HP spend order. ASSUMPTION (owner, package 4): first the "by button" temp HP, then buff temp HP in order (resources.md). Stacking flag: a non-stacking buff adds only up to its amount over the current total. | as is | assumption
  status: confirmed in bulk
- Q96 | Usage charges (items, feats, attack records, maneuvers): a long rest also restores "short_rest" charges, like pools (Q88). | as is | assumption (package 14)
  status: confirmed in bulk
- Q98 | block_restore: the restore and restore_pool commands REFUSE with a reason (they do not silently do nothing); rests and start_combat just keep the old value. | as is | assumption (package 14)
  status: confirmed in bulk
- Q99 | rest_regen_multiplier / rest_regen_bonus act on the HP gained by ONE rest command (the long rest heals to max, so the switch changes nothing there); no HP gained -> no bonus. | as is | assumption (package 14)
  status: confirmed in bulk
- Q100 | Formula numbers may be decimals (0.5); + - * are exact, / rounds down, the result rounds down. | as is | assumption (package 14)
  status: confirmed in bulk
- Q101 | Journal kinds are a fixed table by command id (commands/journal.py); a new command falls into "other" until it is added there. | as is | assumption (package 14)
  status: confirmed in bulk
- Q106 | Spell mastery: a third identical upgrade would take 3 slots (1 more than the second); the text names only the second (2 slots). | as is (it never fits anyway) | assumption (package 15)
  status: confirmed in bulk
- Q112 | buy_maneuver: its `source` parameter is the purchase source (training / race...), so the maneuver's own free source label is set with edit_maneuver. | as is | assumption (package 15)
  status: confirmed in bulk
- Q114 | Attention option 2: training = floor(comfort * rate) (fractions of training dropped) and the attention course is added to the Dex mod before / 2. | as is | assumption (package 16)
  status: confirmed in bulk
- Q116 | Iterative: a step never goes above 0 (reduction 7 on step -5 -> 0); a record's own step is reduced by iterative_penalty effects too; Effect.when_iterative is stored only. | as is | assumption (package 16)
  status: confirmed in bulk
- Q118 | Ability-score effects whose value is a formula or a stat modifier read the STORED scores (no loops: +Str from Str). | as is | assumption (package 16)
  status: confirmed in bulk
- Q119 | One flat reduction per damage part: the larger of the total DR (physical; Q115 rule) and resist:<type> (resistances never stack) and a typed value; then the signed percent modifier (defense.md order, data); the old default damage type "physical" counts as physical; "pure" has no special rule. | as is | assumption (packages 16, 17)
  status: confirmed in bulk
- Q120 | extra_hit_dice: one die per effect, the effect value = the HP of that die (not a die size), counted max(1, value + Con mod) like every die; dice do not stack by type. | as is | assumption (package 16)
  status: confirmed in bulk
- Q121 | The short rest option "restore charges" (2 BP) still refills ANY status chosen by the player (also without a source), since it is the player's spend. | as is | assumption (package 16)
  status: confirmed in bulk
- Q123 | Doll: an item without a slot is not slot-checked (old sheets keep working); an item with slot "hands" is refused by equip_item (use equip_hands). | as is | assumption (package 16)
  status: confirmed in bulk
- Q124 | Notebook: drives are now records (id, name, level); an old save with the old drive map loads with no drives (dropped field). Quests / courts / stories have no mechanics. | as is | assumption (package 16)
  status: confirmed in bulk
- Q126 | pain_penalty_per_pain: the effect value is added to the penalty PER pain point (default 1): +1 -> 2 per pain (more penalty), -1 -> 0 (no penalty); never below 0. | as is | assumption (package 17)
  status: confirmed in bulk
- Q127 | item_hp / item_hardness effects come from statuses, feats, injuries, quirks and templates only (not from item tabs, which depend on item HP), are read without stat modifiers, and block effects do not apply to them. | as is | assumption (package 17)
  status: confirmed in bulk
- Q128 | restore_all_balance is refused while a block_restore effect covers the balance (the block wins over the master pick). | as is | assumption (package 17)
  status: confirmed in bulk
- Q129 | Attack kinds: the attack-stat override is the existing record field "stat" (not a new field attack_stat); the weapon catalog has no kind column yet, so every catalog weapon is melee until its card gets attack_kind. | as is | assumption (package 17)
  status: confirmed in bulk
- Q131 | Catalog ids: the user file keeps a counter AND a "retired" list; a colliding name gets slug_N with N from the counter, a deleted user id is never given again. | as is | assumption (package 18)
  status: confirmed in bulk
- Q132 | catalog_duplicate_entry makes a copy with sample = false (it is the user's entry). | as is | assumption (package 18)
  status: confirmed in bulk
- Q134 | The user catalog folder: "catalogs/" next to "characters/" (git-ignored like it); the program takes the folder as a parameter. | as is | assumption (package 18)
  status: confirmed in bulk
- Q135 | Weapon qualification levels (owner words -> level) live in the weapons catalog file under "meta"; sheet_targets.json and defense_layers.json are rule data, not catalogs, and keep their own format. | as is | assumption (package 18)
  status: confirmed in bulk
- Q136 | The feats catalog got the sample stance feat "Me Liquescit" (block dodge on AC, cannot be flanked, combat.md). | as is | assumption (package 18)
  status: confirmed in bulk
- Q137 | The character-bound settings domain holds only char_portrait (an image id) for now; concrete keys come with the UI. | as is | assumption (package 19)
  status: confirmed in bulk
- Q138 | Deleting the ACTIVE layout profile (or the last one of a mode) is refused: switch to another profile first. | as is | assumption (package 19)
  status: confirmed in bulk
- Q139 | Hotkeys: two actions on the same key are REFUSED (the modifier order does not matter); app hotkeys, quick buttons and each Lite profile's own hotkeys are checked together. | as is | assumption (package 19)
  status: confirmed in bulk
- Q140 | Cell colour rules: the FIRST rule that matches wins (below / above a number). | as is | assumption (package 19)
  status: confirmed in bulk
- Q141 | A quick-button macro is all or nothing: if one command is refused, the character stays as it was and the refusal names the step. | as is | assumption (package 19)
  status: confirmed in bulk
- Q142 | Defaults chosen by Claude (the owner may change them): confirmations on for remove_item, long_rest_end_combat, catalog_remove_entry, image_remove, profile_delete; resource display hp / balance both, mana bar, others number; log_kinds empty = all kinds (log_max removed in package 28, Q188); autosave every 120 s; 5 backups; images up to 2048 KB. | as is | assumption (package 19)
  status: confirmed in bulk
- Q143 | The app settings file and the images folder live in the user data folder (next to characters/ and catalogs/): app_settings.json, images/. | as is | assumption (package 19)
  status: confirmed in bulk
- Q144 | Rule constants that are defaults of NEW records (pain.death_cap, new.hit_die, new.reactions, training.start, training.base_start, speed.base_ft, narrative.lens_start, training.feat_default_cost) change only new records; the character's own value stays in its record (e.g. pain_profile.cap). | as is | assumption (package 20)
  status: confirmed in bulk
- Q146 | The review pack includes RULES/ac_zones.md as an appendix marked DRAFT (not built), so the reviewer sees the owner's plan; training_costs_draft.md no longer exists. | as is | assumption (package 20)
  status: confirmed in bulk
- Q148 | Panel registry: Lite panels = resources, combat, attacks, statuses, log, notebook, settings (surfaces.md names chip groups, action buttons, log, mini-stats); spells requires "caster"; sheet, spells, injuries, editor are id + title only. | as is | assumption (package 21)
  status: confirmed in bulk
- Q149 | The default of the app setting "theme" is now "light" (a shipped theme id); an unknown active theme falls back to light. Theme colours are samples. | as is | assumption (package 21)
  status: confirmed in bulk
- Q152 | User catalog files: the program reads catalogs/<kind>.json as the user layer; more files of the same kind named <kind>__<name>.json are only a naming convention: catalog_create accepts any path and nothing loads them automatically yet. | as is | assumption (package 22)
  status: obsolete, package 40
- Q153 | Reactions: an attack record with cost_reactions spends them in use_attack (refused when not enough); a maneuver with cost_reactions is shown unavailable; a feat keeps cost_reactions as a record (feats have no use command). | as is | assumption (package 22)
  status: confirmed in bulk
- Q160 | Hands: an item other than a shield taken up without a side goes to the right hand first, then the left (constant hands.default_weapon_sides); the main hand of an attack record is the right one (hands.main_default). | as is | assumption (package 24)
  status: confirmed in bulk
- Q161 | Two-weapon combination: set_twf without an off record (and not a double weapon) takes the record of the weapon in the other hand than the record's main hand; refused when there is none or several weapons there. The penalties are unchanged. | as is | assumption (package 24)
  status: confirmed in bulk
- Q162 | AC cells: shield-type bonuses without cells count where a held shield covers the cell; with no shield held, in the cells of the default coverage ("" type) of the default shield hand (so the old flank / flat-footed still drop them). | as is | assumption (package 24)
  status: confirmed in bulk
- Q163 | AC cell effects: parry_cells / shield_cells / dex_loss_cells add the effect cells (value >= 0) or remove them (value < 0); a removal wins over an addition; shield_cells effects name absolute cells (not mirrored for the right hand). | as is | assumption (package 24)
  status: confirmed in bulk
- Q164 | Doll layout: the shared hands slot is drawn as its two hands (left_hand, right_hand): 21 single slots + 2 hands = 23 rectangles; the basic view shows only the hands. Coordinates are samples. | as is | assumption (package 24)
  status: confirmed in bulk
- Q165 | Doll commands: an item fits only its own slot (Item.slot): swapping two different single slots is always refused (item_not_fit_slot); only the two hands swap. | as is | assumption (package 24)
  status: confirmed in bulk
- Q166 | AC cell display hints (primary, secondary, slash list) are APP settings (UI), not character rules. | as is | assumption (package 24)
  status: confirmed in bulk
- Q167 | Class BAB growth factors good 1, medium 0.75, poor 0.5 (PF-like; rounded down) and the save formulas good 2 + level / 2, poor level / 3 are ASSUMPTION constants (class.*). | as is | assumption (package 25)
  status: confirmed in bulk
- Q168 | set_class copies the class entry into the character (a snapshot, like add_feat); a later catalog edit reaches the character when set_class is run again. | as is | assumption (package 25)
  status: confirmed in bulk
- Q170 | Spell damage formulas use the character level as the caster level (no separate caster level yet). | as is | assumption (package 25)
  status: confirmed in bulk
- Q171 | Undo: character-bound UI settings (set_char_setting / reset_char_setting) are not on the undo stack (wp/app/data/undo.json); every game command is. Undo depth default 50 (app setting undo_depth). | as is | assumption (package 25)
  status: confirmed in bulk
- Q172 | The class hit die also caps the training HP purchase and the hit-die HP cap (die * level); level 1 HP stays the stored roll. | as is | assumption (package 25)
  status: confirmed in bulk
- Q173 | Professionalism with a class: the chosen skills are compared by skill id (Skill.name, e.g. athletics) with the class skill list. | as is | assumption (package 25)
  status: confirmed in bulk
- Q174 | Flask segments (app setting resource_segments): HP 10, balance 5, spirit 5, mana 5, class pools 5 (key pool or pool:<id>), BP and comfort 0 (no ticks). | as is | assumption (package 26)
  status: confirmed in bulk
- Q175 | Experience: the total is derived from the log (base values only); the time stamp of an entry / a level is the Session clock (files.stamp, UTC), "" without a Session. | as is | assumption (package 26)
  status: confirmed in bulk
- Q176 | UI/sketches/README.md names the subjects of A1-A6 by Claude's reading of the package text; the owner may rename them. | as is | assumption (package 26)
  status: confirmed in bulk
- Q177 | Classic screen tabs Feats, Race, Class have no panel of their own in the registry: they read the sheet panel for now; a later package may add panels. | as is | assumption (package 26)
  status: confirmed in bulk
- Q178 | cost_actions on spells and quick buttons (a profile field) is shown only, like on attack records and maneuvers; nothing spends actions automatically. | as is | assumption (package 26)
  status: confirmed in bulk
- Q179 | Input limits that are not game rules live in wp/app/data/limits.json (not the constants table, so a player cannot change them): a name up to 100 characters, an entry code up to 200 000 characters and 1 MB unpacked, a flask bar with more than 200 ticks drawn as one segment, 100 journal lines per history page. | as is | assumption (package 27)
  status: confirmed in bulk
- Q180 | Rule constant limits (review 5 F6): min 0 when the shipped value has no negative number, else -1 000 000; max 1 000 000; dividers min 1 (ability.mod_divisor, bp.cap_divisor, morale.divisor, training.tenths_per_point, ac.odd_level_step, training.attention_comfort_divisor, attack.grip_factor); a map keeps exactly its shipped keys. Safety limits, not rules. | as is | assumption (package 27)
  status: confirmed in bulk
- Q181 | Journal full mode: after archiving, the newest journal_archive_keep = 100 lines stay in memory (a new app setting; the owner named only journal_archive_at = 1000). | as is | assumption (package 27)
  status: confirmed in bulk
- Q182 | The history index is by date (YYYYMMDD of the line's time stamp); lines are appended in time order. A clock set backwards may hide a few lines from a date filter (they stay in the full log). Lines without a stamp (before package 27, or commands run without a Session) count as date 00000000. | as is | assumption (package 27)
  status: confirmed in bulk
- Q183 | Journal short mode: the dropped lines are gone (not archived). | as is | assumption (package 27)
  status: confirmed in bulk
- Q184 | An export holds the whole journal (archive + file); importing and opening it moves the old lines into a new archive at once. | as is | assumption (package 27)
  status: confirmed in bulk
- Q185 | hit_item with 0 notches changes nothing (before it wrote the full item HP as a number, an invisible change). | as is | assumption (package 27)
  status: confirmed in bulk
- Q186 | set_value refuses a negative value for every resource except HP (owner F19 named balance, mana, spirit "and other resources"). | as is | assumption (package 27)
  status: confirmed in bulk
- Q187 | Attention -> training: comfort rounded to tenths half up with training.tenths_per_point; Dex mod / 2 is always a whole or a half, so no number changes. | as is | assumption (package 27)
  status: confirmed in bulk
- Q189 | profile_set takes only the fields of the profile kind (classic: name, panels, cells, doll; lite: its list); a panel field like dock is set on the panel (layout_edit). | as is | assumption (package 27)
  status: confirmed in bulk
- Q190 | A TypeError / AttributeError / OverflowError / RecursionError / ZeroDivisionError inside a command becomes the refusal invalid_value (a safety net; the fuzz suite test_fuzz.py keeps them at zero). | as is | assumption (package 27)
  status: confirmed in bulk
- Q191 | The Russian texts of the drive levels and reminders and the Russian type names (Рост, Знание ...) are Claude's translation of the owner's English wording (wp/i18n/ru.json, keys drive_level.*, drive.*, drive_type.*); the owner may edit them. The descriptions are the owner's text verbatim (catalog drive_types). | as is | assumption (package 28)
  status: confirmed in bulk
- Q192 | Buying a drive level with comfort: the player pays 3 comfort for +1 and 2 comfort for -1 (drive_buy_up / drive_buy_down); the level stays 0-5. | as is | assumption (package 28)
  status: confirmed in bulk
- Q193 | The drive thresholds are constants: the taboo from narrative.principle_min_level 2, a quest allowed from drives.quest_allowed_level 3, mandatory from drives.quest_mandatory_level 4, obsessed at narrative.drive_max 5; the spirit hint drives.spirit_bonus {2: 1, 3: 2, 4: 3, 5: 4}. | as is | assumption (package 28)
  status: confirmed in bulk
- Q194 | Reminders are (text key, values) pairs (drive.remind.*) shown by the UI; the drive view gives text keys for the obligation and the penalty (drive_level.<n>.*), no numbers of story power. | as is | assumption (package 28)
  status: confirmed in bulk
- Q195 | add_drive(dtype) names the drive by its type id when no name is given; a custom drive has dtype "" and a name; a second drive of the same type is allowed. | as is | assumption (package 28)
  status: confirmed in bulk
- Q196 | The overlay spike lives at the repository root tools/overlay_spike.py (as the package text names it), outside wp/ and the test suites; its state file tools/overlay_spike.json is git-ignored. | as is | assumption (package 28)
  status: confirmed in bulk
- Q199 | The tube editor maps "+N / -N / number" to set_value with the computed number (a correction: no heal blocks, no pain); temporary HP to set_temp_hp; class pools and the mana overload need a new correction command adjust_value (ARCH/ui_gaps.md). | as is | assumption (package 29)
  status: confirmed in bulk
- Q200 | Class pool colours: one theme token `pool` as the default and an optional colour in the pool record (a hex or a token name); the theme stays the source of every shipped colour. Recommendation: as written. | as is | assumption (package 29 amendment)
  status: confirmed in bulk
- Q201 | The 4.5:1 contrast warning compares the main number colour (token text, and each resource token on the tube) against its background (surface; the tube empty colour); it is a warning in the theme view, never a refusal. | as is | assumption (package 29 amendment)
  status: confirmed in bulk
- Q202 | adjust_value("pool") without an id corrects the FIRST class pool; "pool:<id>" names one. | as is | assumption (package 30)
  status: confirmed in bulk
- Q203 | The quick access grid defaults: 8 cells (owner) and 4 columns (not stated; 2 rows of 4); quick_cells 4-16, quick_columns 1-16 are classic profile fields; a second bottom strip is the profile field strips (a list of cell lists). | as is | assumption (package 30)
  status: confirmed in bulk
- Q204 | The reminders row shows the STANDING reminders (drive principle missing, drive quest missing, open drive quests with their penalty text); one-shot reminders (level_up "distribute drive points") stay in the command result for the UI to show once. | as is | assumption (package 30)
  status: confirmed in bulk
- Q205 | Favourite abilities are Character.favorites ("kind:id", kinds feat / item / attack / maneuver / spell), set_favorite(kind, oid, on); favourite statuses keep their Status.favorite flag. | as is | assumption (package 30)
  status: confirmed in bulk
- Q206 | No race view: the core has no race record (only race numbers on abilities, HP and speed); the class view is the sheet field class (the class snapshot). A race panel waits for the owner's race rules. | as is | assumption (package 30)
  status: obsolete, package 40
- Q207 | The list of cell sources is a Session function (session.cell_sources()), not a panel view field, so status / pool / skill changes do not refresh the sheet panel. | as is | assumption (package 30)
  status: confirmed in bulk
- Q208 | A general attack number with a weapon source shows that attack record's to-hit (all its lines); with a stat source: BAB + the stat modifier + pain + morale (no typed attack bonuses, as the owner wrote). | as is | assumption (package 30)
  status: confirmed in bulk
- Q209 | The shipped hint ids (wp/settings/data/hints.json): first_run, tube_editor, custom_buttons, ac_block, cell_block, expand_tab, layout_editor, quick_access; their en / ru texts are Claude's wording (the owner may edit them). | as is | assumption (package 31)
  status: confirmed in bulk
- Q210 | The contrast check compares text on background, text on surface and chip_text on chip_neutral (threshold 4.5, theme_schema contrast_min); the result is a warning in themes.view, never a refusal. | as is | assumption (package 31)
  status: confirmed in bulk
- Q211 | The colours of the three shipped themes are Claude's first values (resource colours as the owner listed: HP red, balance muted orange, spirit teal, mana blue, overload chip magenta); the owner tunes them in the theme editor. | as is | assumption (package 31)
  status: confirmed in bulk
- Q212 | Tube sizes default (px at 100%): replaced by Q222 (package 33); pools_large holds at most 3 pool ids; pool_order [] = the character order. | as is | assumption (package 31)
  status: confirmed in bulk
- Q213 | Layout warning "block outside the window" needs the window size from the UI (layout_warnings(window=(w, h))); without it only the other two warnings are checked. profile_reset keeps the profile id and name. | as is | assumption (package 31)
  status: confirmed in bulk
- Q214 | The data folder of run_wp.py is <home>/WipeFinder (characters/ and settings/); `--data DIR` moves both. | as is | assumption (package 32)
  status: confirmed in bulk
- Q215 | Classic regions come from the dock of each profile panel item (top = experience strip, left / center / right = columns, bottom = bottom strip); inside a region by position y, then x; center items with the same y share a row; positions are region-relative (the warning "block outside the window" still compares them with the window size). | as is | assumption (package 32)
  status: confirmed in bulk
- Q217 | The minimum font 11 px is applied before the scale (at 80 % a small font is 9 px); sizes are rounded with Python round (16.5 -> 16). | as is | assumption (package 32)
  status: confirmed in bulk
- Q218 | Save as into the characters folder makes a new character file and opens it; Save as into another folder exports a copy (the open character stays); Open from another folder imports the file into the characters folder first. | as is | assumption (package 32)
  status: confirmed in bulk
- Q219 | Column blocks have a fixed size (the saved one) and a too small window scrolls; the adaptation order of UI_WISHES point 12 (gaps, captions, details, compact mode) comes with the real blocks. | as is | assumption (package 32)
  status: confirmed in bulk
- Q220 | The first-run hint text (hint.first_run) was rewritten by Claude for the shell (blocks are placeholders; where the theme, the language and the scale are). The "Experience log" button is disabled until the journal tab exists. | as is | assumption (package 32)
  status: confirmed in bulk
- Q221 | The overlay spike tray icon: green disc = shown, grey = hidden, an orange corner = click-through on; a click on the icon shows / hides; Ctrl+Alt+Q exits. | as is | assumption (package 32)
  status: confirmed in bulk
- Q222 | Tube sizes are now horizontal (w, h px at 100 %): HP 240 x 26, balance / spirit / mana 240 x 20, pools 240 x 18 (replaces the Q212 values that were vertical); the auto-switch shrinks the height to fit the block: (block height - 52) / rows - 44 px per row, then big >= 18 px, medium >= 10 px, else the thin bar (at least 12 px, the number inside). | as is; the owner tunes the numbers in wp/ui/data/resources.json | assumption (package 33)
  status: confirmed in bulk
- Q223 | Own buttons under a resource = the app quick buttons with group "resource:<id>" (e.g. resource:mana, resource:pool:ki); a pool editor number becomes adjust_value by the difference (set_value has no pools); the temp HP field accepts a plain number only. | as is | assumption (package 33)
  status: confirmed in bulk
- Q225 | Experience: the level history keeps the XP BEFORE the level-up cost; edit_experience_entry uses the same 1999 cap; removing the level-up cost entry by hand (edit mode) may leave the total above 1999 (a correction, not refused). | as is | assumption (package 33)
  status: confirmed in bulk
- Q226 | A roll below 1 counts 1 with the warning hit_die_min_used (the result says "the roll is below 1: 1 taken"); a roll above the die is still refused. | as is | assumption (package 33)
  status: confirmed in bulk
- Q227 | Fonts: an empty font_family = the theme family (Segoe UI in the shipped themes, the Windows UI font), then the system UI font; small / large follow font_size with the theme ratio (10 / 12, 16 / 12). | as is | assumption (package 33)
  status: confirmed in bulk
- Q228 | Sources: a derived row (class / level / stat) has no on / off switch of its own; the owner corrects it with a manual row (the "or" of the package text), so no derived value is ever recomputed without itself. Manual rows are FLAT bonuses (they always add). | as is | assumption (package 34)
  status: confirmed in bulk
- Q230 | New effect targets attack_melee / attack_ranged feed only the general attack numbers of the sheet (also when the source is a weapon record); the target "attack" keeps working on every attack roll. Manual rows of "load" are load_mod (they act on the Str modifier of the load limits). | as is | assumption (package 34)
  status: confirmed in bulk
- Q231 | The editor mode is a Session state (not saved, off at every start), switched in View > Editor mode; only the source_* commands need it so far (other edit commands keep working as before). | as is | assumption (package 34)
  status: confirmed in bulk
- Q232 | Small window steps: level 1 halves the gaps, 2 hides block captions, 3 hides the small notes (details), then the area scrolls; blocks keep their saved sizes (the compact sizes come with the layout editor, step 8). | as is | assumption (package 34)
  status: confirmed in bulk
- Q233 | AC block: the primary number = the display primary variant (melee), the small one = the secondary (melee with parry) when it differs; the "you" cell names the shield side; the base row of an AC cell is the rule constant ac.base (10). | as is | assumption (package 34)
  status: confirmed in bulk
- Q234 | One-shot reminders (level_up, the xp excess, ...) are kept by the Session until dismissed and are NOT saved (a restart forgets them); the standing reminders come from the character. The spec's "reminders_seen" char setting is not used. | as is | assumption (package 34)
  status: confirmed in bulk
- Q235 | The statuses, favourites and reminders are three blocks of the layout profile (as the v2 default profile has them), not one block with three rows. | as is | assumption (package 34)
  status: confirmed in bulk
- Q236 | A click on any free action square spends ONE action (spend_actions n=1); the core takes the smallest free number, so the clicked number does not matter. The attacks list is the active list of the statuses view (records and unarmed); a click = use_attack. | as is | assumption (package 34)
  status: confirmed in bulk
- Q237 | The quick grid shows the app quick buttons without a "resource:" group, by their "order" then id; empty cells are disabled; cost_actions is not spent by the grid (Session.run_quick runs only the button's steps). | as is | assumption (package 34)
  status: confirmed in bulk
- Q238 | A click on an injury in the statuses list opens nothing yet (an injury has no effects view in the Sources dialog). | as is | assumption (package 34)
  status: confirmed in bulk
- Q239 | Own effect temp HP (target temp_hp, Q229 closed): added on read; damage spends the "by button" pool first, then the own effect temp HP (counted in the stored temp_hp_spent), then the buff temp HP; the short rest clears all of it (spent = the effect total then); a later new own row adds its value again. Buff temp HP is shown in the statuses block; the Sources dialog of temp HP names it in one line, not as a row. | as is | assumption (package 35)
  status: confirmed in bulk
- Q240 | A click on a spent action / reaction square returns ONE (return_action / return_reaction n=1); the squares stay derived smallest-first, so after "spend 1, 2, return 1" square 1 is shown spent and 2 free. Restore = restore all. The round counter text "Round N" stays (it is the core's round number, not an "end of turn" wording). | as is | assumption (package 35)
  status: confirmed in bulk
- Q241 | Sources dialog: "show all" is the app setting sources_show_all; in the editor mode the toggle starts ON and a change there is not saved. Dialog sizes: app setting dialog_sizes (one [w, h] per dialog id: sources, edit, amount, level_up), saved on close only when the owner changed the size. | as is | assumption (package 35)
  status: confirmed in bulk
- Q242 | Tab bar: the tabs wrap inside the tabs block width (the block height follows the rows); the pin is the classic profile field tab_rows (0 = automatic), set in the editor mode by Pin rows / - row / + row under the tab bar; the pinned position is the block's position in the layout (P5 layout editor). | as is | assumption (package 35)
  status: confirmed in bulk
- Q243 | AC audit cause: the numbers never disagreed in the core; the cell showed its secondary variant (melee WITH parry, 14 after a level-up raised the parry layer) as a bare small number, while the Sources total and the header line use the melee variant (13). Fix: the small number is named ("with parry 14"), the cell tooltip and the Sources dialog list every variant. | as is | assumption (package 35)
  status: confirmed in bulk
- Q244 | The no-sources hint shows under every resource whose max is 0 with no non-zero counted source (also balance of an empty hero, max 0 from 0 BP); one hint id no_sources: "Understood!" hides it everywhere. | as is | assumption (package 35)
  status: confirmed in bulk
- Q246 | Bottom strip: OT, pain (read-only sources: no effect target), morale = the scale with its sources (stored scale + effects / manual rows of morale_scale), shown only in combat; speed; load "X of max" + the category and both limits. "+ strip" adds a second strip of the cells temp HP, attention, initiative (data second_strip; any sheet number shows its sources total); "- strip" removes it. | as is | assumption (package 35)
  status: confirmed in bulk
- Q247 | Journal note: a new command journal_note(text) writes a journal line of kind "note" with the player's text; the character counts the notes (journal_notes, shown in the notebook view) so the note is a real change (undo works). | as is | assumption (package 35)
  status: confirmed in bulk
- Q248 | Journal tab: the short mode shows the lines in memory (the Session keeps journal_short_max), the full mode the whole journal with the archive (Session.full_log); a line = time, kind, "seq. command (params) -> result" (ids and numbers only: the journal stores no texts). | as is | assumption (package 35)
  status: confirmed in bulk
- Q249 | Settings tab: language, theme, follow the system, font / numbers font / size, scale, hints off / show all again, journal mode, quick grid cells / columns, tube style, editor mode, restore the default profile; other app settings stay in the menus / files for now. | as is | assumption (package 35)
  status: confirmed in bulk
- Q250 | Theme editor: only own themes are edited (a colour click = theme_edit, saved at once, the window restyles live); the three shipped themes are locked (copy first; the Session refuses shipped_theme); "Reset to the shipped one" drops an old user override of a shipped theme; Remove is for own themes. | as is | assumption (package 35)
  status: confirmed in bulk
- Q251 | Background picture: an image of the registry with kind background ("Add picture..." copies the file: image_add); it covers the central area, a black dimming of alpha background_dim x 255 / 100 (half up); "keep numbers readable" puts the token background_overlay behind the blocks and strips; none by default. | as is | assumption (package 35)
  status: confirmed in bulk
- Q252 | Content tabs: each tab shows its view and has one or two actions through existing commands: Injuries take an injury (add_injury), Drives +1 / -1 level (drive_buy_up / drive_buy_down), Rest short / long rest, Inventory wear / take off, Training buy the item qualification, Skills +1 rank (buy_skill_rank), Feats to favourites (set_favorite), Catalogs read-only (every catalog kind of the data, classes and weapon groups included as plain data). A drive marked "!" misses its principle or its quest. | as is | assumption (package 35)
  status: confirmed in bulk
- Q253 | Expand to full screen (Skills, Inventory, Training, Catalogs): the other blocks except the tab bar are hidden and the tab content takes the visible area; Collapse brings the layout back; nothing is saved. | as is | assumption (package 35)
  status: confirmed in bulk
- Q254 | Layout editor: a table of the blocks with Up / Down (swap the places in a column), a column choice (left / middle / right: the block goes under the last one there), width / height - / + by the grid step (data layout_grid 10 px, half up; never below one step), Shown, the tab rows pin (tab_rows), Restore the default profile and the warnings (never forbidding). No drag handles yet (the buttons resize). The window rebuilds its regions when the profile panels change. | as is | assumption (package 35)
  status: confirmed in bulk
- Q255 | Found and fixed in P5: the filter buttons of the statuses block were connected through lambdas that kept the block alive after a rebuild of the window; after a few rebuilds the program crashed when it closed. The buttons now use a bound slot. | as is | assumption (package 35)
  status: confirmed in bulk
- Q256 | Settings and Catalog are top menu entries (a click opens the own window of the existing page; Expand is hidden there); their tabs are gone from the right column. | as is | assumption (package 36)
  status: confirmed in bulk
- Q257 | Narrative tab: kinds quests / courts / stories / quirks; Add = add_note, Set the text = edit_entry (court: its note), Close / reopen a quest = edit_entry done, Burn / restore a quirk = burn_quirk, Remove = remove_entry; a court quest is a quest whose giver is the court id (shown with the court name). Lenses and drives stay in their tabs. | as is | assumption (package 36)
  status: confirmed in bulk
- Q258 | Font / scale fit: after a font or scale change every block grows to at least the minimum its content needs (the saved size is the lower bound, nothing is saved), measured again after the new style is polished; the small-window steps and the scroll still apply. | as is | assumption (package 36)
  status: confirmed in bulk
- Q259 | Formula variables: level / lvl, stat mods, bab and the sheet numbers hp_max, mana_max, base_slots, pain, morale, balance_max, spirit_max, bp_max, comfort_max, tagged_base_slots:<tag>; computed lazily from the real derived values; a value read while it is computed counts 0 (one pass). The cycle warning is a static check over the active formulas (a variable maps to the targets that feed it; hp_max also reads Con). | as is | assumption (package 36)
  status: confirmed in bulk
- Q260 | Conditions: pressure = the morale scale with its effects; pain_ge reads the effective pain; a manual condition is one global text (the same text on two abilities is one checkbox, Character.manual_conditions). | as is | assumption (package 36)
  status: confirmed in bulk
- Q261 | Situational bonuses are listed per sheet number by their target (rolls -> every roll number, save -> the three saves, ac -> the AC cells, scoped by cells); their value is the nominal value; never in a total. | as is | assumption (package 36)
  status: confirmed in bulk
- Q262 | at_negative_hp "status:<id>" turns on a status the character already has (the race copies it inactive); the switch is set by an effect switch:at_negative_hp whose note is the value; "dying" stays the usual manual state. | as is | assumption (package 36)
  status: confirmed in bulk
- Q263 | Trigger notes are stored on the character (trigger_notes) and never deleted; handled ones leave the reminders block; the action add_status turns on the character's own status by id; run_command runs only the allowlist of triggers.json. | as is | assumption (package 36)
  status: confirmed in bulk
- Q264 | Held by: an item holder counts while the item is in the character's items (anywhere); the effects of a not-backed ability keep counting (nothing changes automatically) until the player acts on the reminder. | as is | assumption (package 36)
  status: confirmed in bulk
- Q265 | Movement modes: per mode the largest value counts and its note is the quality; a mode effect may carry a condition. | as is | assumption (package 36)
  status: confirmed in bulk
- Q266 | Typed absorbers: the effects absorber:<resource> (note = damage types) follow Character.absorbers; temp HP stays first; a pool absorber writes the pool current back. | as is | assumption (package 36)
  status: confirmed in bulk
- Q267 | heal_percent acts only on restore(hp) (the Heal button); exp_percent only on positive experience. | as is | assumption (package 36)
  status: confirmed in bulk
- Q268 | Taking a race: the race's own effects become one feat "race_<id>" (source race:<id>); abilities without a price are taken at once unless marked "auto": false (Mordon histories, taken by choice for 0); the race speed is written as the base speed (the race field "base speed" of combat.md), back to the default when changed; the entry is kept as a JSON snapshot (race_info) so a catalog change never changes the copy; the languages the race gave are remembered and removed on change. | as is | assumption (package 36)
  status: obsolete, package 40
- Q269 | Race tab: the race is chosen from the races catalog (all modules); "Change race" asks with the list of everything the old race gave (the refusal race_change_confirm carries it) and needs Yes; a priced ability has "Take the ability". | as is | assumption (package 36)
  status: obsolete, package 40
- Q270 | Race data: names in Russian with name_en (as feats.json); the ability texts are the English texts of RACES_SOURCE.md (the owner may translate them later in the catalog). | as is | assumption (package 36)
  status: confirmed in bulk
- Q273 | White maiden: the smoke form is PARKED (needs the creature card); "temporary HP 2 x level at the start of each combat" = own temp HP 2 x level while in combat (the spent part resets at the short rest); "natural regeneration to the minimum" is text. | as is | assumption (package 36)
  status: confirmed in bulk
- Q275 | const:<id> effects take numbers or formulas over the level only (a constant is read while the other sheet numbers are computed); a conditioned or situational effect on a constant does not count; several adds add up, the last "replace" wins and the adds come on top; a non-numeric constant (a table) is not a target. | as is | assumption (package 37)
  status: confirmed in bulk
- Q277 | Catalog trainings: units counted on the character with a snapshot of the unit effects; price and limit formulas read the sheet numbers at the purchase; repeatable false = one unit; the lock reason names the unlock id (the ability may not be on the character yet). | as is | assumption (package 37)
  status: confirmed in bulk
- Q278 | Links: the holder may be a feat, item, quirk, status, training or a text; dependents are feats, statuses, quirks and trainings; an item holder counts while the item is anywhere on the character; a link cycle is still listed. | as is | assumption (package 37)
  status: confirmed in bulk
- Q279 | damage_per_pain scope: melee / ranged match the attack kind exactly (a thrown attack is neither); the base value of the pain profile has no scope. | as is | assumption (package 37)
  status: confirmed in bulk
- Q281 | Adrenaline: spend_bp(restore_only=long_rest) marks the BP (bp_long_rest_only); the short rest never brings the character above max - marked; the long rest clears the mark. | as is | assumption (package 37)
  status: confirmed in bulk
- Q282 | Charged racial statuses: the race ability holds only the recharge rule (usage without charges of its own; Dance combat_start, Shadow / Eradication long_rest), the status keeps the count; the status's source_ref points to the ability of that race. | as is | assumption (package 37)
  status: confirmed in bulk
- Q284 | Mordon type 6: one manual charge (once per adventure, restored by hand); the six-session first-death rule is text. | as is | assumption (package 37)
  status: confirmed in bulk
- Q285 | Hunt for incarnations: two buttons (spend 4 mana; +1 stack): the first use turns the status on with 1 stack, each next adds one; the bonus is the general damage bonus with the note fire or acid (spells: text); it ends with the combat. | as is | assumption (package 37)
  status: confirmed in bulk
- Q288 | Decision 6: Ragmal mana is a catalog training (repeatable units, 200 each); the Skerde swim and the Rahim flight stay one-time race abilities bought with training (buy_race_ability, needs chain): they are bought once, have no units and belong to the race, so a training adds nothing. | as is | assumption (package 37)
  status: confirmed in bulk
- Q291 | Endurance and Toughness cost the default feat price 200 and carry the module tag "core"; the Northerner takes them without paying (source race) and links them; Wall of Bones adds Toughness itself (cost 0). | as is | assumption (package 38)
  status: confirmed in bulk
- Q292 | "A bleeding status" = an active status with the tag bleeding; the catalog has a sample status Bleeding (tag bleeding, per_tick_hp 0: the player sets the loss). | as is | assumption (package 38)
  status: confirmed in bulk
- Q293 | Comfort per fight: the morale counted is the scale with its effects (the Sources number); the peak is raised after every changing command in combat (a morale set and set back inside ONE command is not seen); the gain is not cut at the comfort max (Over max: spent down by the next session); "Handled" without the button forgets the gain at the next combat start. | as is | assumption (package 38)
  status: confirmed in bulk
- Q295 | Wall of Bones and Toughness taken before: the feat is not added twice and its link is not changed; without the Toughness catalog entry the purchase is refused (grant_entry_needed). | as is | assumption (package 38)
  status: confirmed in bulk
- Q296 | Rerolls: the carriers are feats (race abilities), items anywhere on the character, ACTIVE statuses, quirks not burned, injuries and trainings; a reroll is addressed by "<kind>:<carrier id>:<reroll id>"; a long rest also refills short_rest rerolls (like usage charges, Q96). | as is | assumption (package 38)
  status: confirmed in bulk
- Q297 | The Rerolls block is in the default classic profile (right column, under the combat tab); a profile saved before package 38 does not list it: "Restore the default profile" in the layout editor brings it (no migration). | as is | assumption (package 38)
  status: confirmed in bulk
- Q298 | "!" notes sit on a whole block or a tab page (a mark in its top right corner), not on a free point inside it; a note on a block that is later hidden or removed from the layout is kept but not shown; the layout reset keeps all notes. | as is | assumption (package 38)
  status: confirmed in bulk
- Q300 | Effect editor form: a whole number is a number, anything else is a formula; "replace" only for const:<id>; the bonus type list is the core list (flat first); the target may also be a prefix target with its id typed (stat:str, skill:athletics, resist:fire). | as is | assumption (package 38)
  status: confirmed in bulk
- Q302 | The catalog window TYPE filter has "All types" too (rows then show their type); the source list is the same for every type (every label of every loaded file); the text search exists only in the view (param text), the window has none (as before). | as is | assumption (package 39)
  status: confirmed in bulk
- Q304 | Buy / Add (narrowed in package 42 P4: weapons, armor / shields and spells are taken now, see RULES/catalog.md "Taking weapons, armor, shields and spells"): the kinds a character takes are feats, race abilities, trainings, items, statuses, skills, weapons, armor / shields, spells (data: catalog_schemas.json "take"); classes, weapon groups, damage types, doll slots, drive types are greyed (no conversion to a sheet record). Only training points are a price (money is narrative); a training Buy / Add is one unit; Add of a race = take_race (refused when the character has a race); a skill family needs a sub-skill name (Add refused without one: the window has no field for it yet). | as is | assumption (package 39)
  status: confirmed in bulk
- Q306 | The effect editor now edits race abilities in the catalog too (kind race_abilities, an override in the user file); the abilities already taken keep their copy (a catalog change never changes the copies, races.md). This replaces the Q299 note "race catalog abilities are edited on the character". | as is | assumption (package 39)
  status: confirmed in bulk
- Q308 | Taking one ability (package 40 P2): a status / pool / quirk / language the character already has (same id; a language by name) is not added a second time (moon and silver elf Dance with blades = one status); the speed of a base speed ability replaces the base speed and the feat keeps the old one ("base_speed:<feet>" in Feat.brought) so removing it (P4) gives it back. Old characters taken before package 40 have no such list: removing their race abilities removes only the ability. | as is | assumption (package 40)
  status: confirmed in bulk
- Q310 | Pack Add / Buy (package 40 P3): an entry the character already holds (same feat / ability / skill id) is skipped and not paid (listed as skipped in the journal result); a pack Buy with a sum of 0 is allowed (it still checks the conditions). The race name set by a race pack is the pack's name (the Russian name). A character saved before package 40 shows the name of its taken race entry (its snapshot), not the bare id, until the player writes a name. A training unlocked by race:<id> is open when the character has any ability of that race. | as is | assumption (package 40)
  status: confirmed in bulk
- Q311 | The catalog window (package 40 P3): packs are listed in their own tab "Готовые наборы" (a title row per pack kind; the column "type" shows "N entries; price X"; X = the catalog prices, a training's real price shows in the Buy dry run) and also as the type "Ready packs" in the entries tab (the counts of package 39 stay: All 290). The Race tab: a name field with the button "Записать имя" (no auto-save while typing) and title rows per race. | as is | assumption (package 40)
  status: confirmed in bulk
- Q312 | Remove in the editor mode (package 40 P4): remove_taken removes the record and what Feat.brought lists (granted feats, statuses, pools, quirks, languages, the replaced base speed); abilities taken before package 40 have no such list, so only the record itself goes (with its own effects). In the Narrative tab the Remove of notes, quests, stories ... stays as before (not editor-only); for quirks it is the editor-mode Remove. Removing an item also removes its attack records (as remove_item). A status Remove deletes the status record (not only ends it). | as is | assumption (package 40)
  status: confirmed in bulk
- Q316 | Sheet editor (package 41 P1; narrowed in package 42: the name part is closed by owner decision 3, the name is a journaled sheet field apart from the file name): experience is a log, so the sheet has "add experience" (add_experience) instead of a total; languages are edited as a comma list (new names added, removed names removed; a new language is not native); every changed field is its own command (an edit of several fields = several undo steps: edit_sheet takes all plain fields at once, a stat, the size, the speed, each language are one step each). Enum values show their data ids (small / medium / large ...). | as is | assumption (package 41)
  status: confirmed in bulk
- Q318 | Catalog editing (package 41 P3): New entry is made for the type chosen in the filter and goes into the user file of the source chosen in the filter (a user label), else into <kind>.json; its effects are added afterwards with the effect editor; Duplicate keeps the file of its source (its id by the catalog counter, <id>_1); an imported file becomes a new user file with its own label (two files may then share one label) and an id already present is renamed by the program id rule (<id>_2, <id>_3 ...) and listed in the result message; Export copies the user file of the chosen source (a source must be chosen). | as is | assumption (package 41)
  status: confirmed in bulk
- Q319 | Rule constants and own records (package 41 P4): the constants list shows every rules-domain setting of the character (the rule switches and the numeric constants, 181), a list / table value is typed as data text ([1, 2] / {"2": 1}); it opens from the Settings window only in the editor mode with a character. Pools, attack records and maneuvers are managed in one dialog (Character > Pools, attacks, maneuvers...); a new attack record starts as an unarmed Unarmed-combat record and is then edited in its form (item, group, grip ...); stances are feats with the "stance" box of the Feats form. | as is | assumption (package 41)
  status: confirmed in bulk
- Q322 | Skill form and the character name (package 42 P2): the skill form (editor mode, the Skills tab Edit) edits the tier, the ranks, the key stat and the armor penalty flag with no rule limits (the editor mode is "no limits": ranks above the level, a tier without its price); the skill id (its name) never changes. The character name (decision 3) is a stored field Character.name set by set_character_name (journal, undo; refused empty or longer than the name limit); the window title shows "name (file name)" when the two differ; the sheet form has the name instead of the file name (renaming the file = Save as). | as is | assumption (package 42)
  status: confirmed in bulk
- Q324 | Taking weapons, armor and spells (package 42 P4): weapons, armor and shields have no training price (Add only; money is narrative); a weapon gets its qualification level from the weapons catalog meta (the user file meta wins); a weapon item gets no attack record (one is added in Character > Pools, attacks, maneuvers); Buy of a spell pays the learn_spell price (20 + 10 * circle^2, the class book discount by default), Add is free; the same spell entry twice is refused (by its source catalog:<id>); the Spell record gained classes and text (the catalog classes / description). The item form enum of the item kind had upper-case values (WEAPON ...) that the code never uses: now weapon / shield / misc / ammo. | as is | assumption (package 42)
  status: confirmed in bulk
- Q325 | The Spells tab and the catalog field filters (package 42 P5): the tab "Заклинания" comes after Feats in the default tab list (a layout item with its own tab list keeps it; the tab ids are data, screen_blocks.json); a title row per circle, then its spells in the order taken (name, classes, upgrades with their slots); the text on hover and under the table for the selected spell; Edit (the spell form: name, circle, price, actions, classes, text; upgrades are shown, bought in the Training tab) and Remove (remove_taken, no refund) only in the editor mode. Catalog window: the filter fields of a kind are data (catalog_schemas.json "filters": spells circle and classes); a chooser per field (All + the values found in the rows of the source and type filters, numbers in number order); a list field matches each of its values. | as is | assumption (package 42)
  status: confirmed in bulk
- Q326 | The mechanisms reference (package 43 P1, D43): which mechanisms got a section (24: the 20 the package names + rule switches, sources of a number, item activation tabs, qualification abilities), the template order What / Data / Commands / Views / Numbers / Rules / Tests / Limits, the links as GitHub-style heading anchors (mechanisms.md#effects-and-targets); "notes" covers both the "!" layout notes and the narrative notebook. | as is | assumption (package 43)
  status: confirmed in bulk
- Q327 | Docs cleanup (package 43 P2, D43): retired / superseded = text marked RETIRED or REPLACED, a decision marked superseded (D3), a package note a later package changed (races.md package 37 / 39 notes, training.md package 15 notes on Q107 / Q104); duplicated = a mechanism described in code terms in RULES / ARCH (ac_variants.md, the catalog file format / commands, the effect target sources / stored maxima) -> moved to ARCH/rules_archive.md word for word, the mechanism kept in ARCH/mechanisms.md; owner words and game numbers stay in RULES. The start-reading set = CLAUDE.md, STATUS.md, GOTCHAS.md, RULES/index.md, ARCH/decisions.md. The "as is" list is grouped into 11 topics by Claude. | as is | assumption (package 43)
  status: confirmed in bulk
- Q328 | Code cleanup (package 43 P3): "small and safe" = one module or one function, under about 60 lines, covered by a test; dead = no caller in wp/, Wp_claude/tests or Wp_claude/tools (three removed); the legacy read paths (dropped fields, skipped old records, injury ids, the race snapshot) stay (D1: old files load); the rest is listed with a suggestion in PACKAGE43_REPORT.md. | as is | assumption (package 43)
  status: confirmed in bulk
- Q329 | Qualification abilities (package 43 P4, owner decision 3): the price is 50 training per level STEP (level 1 = 50, then level 2 = 50 more; reaching N costs 50 * N in all, as gear.md "each level costs 50" and package 15); buy_item_qualification without to_level still buys up to the top at once (the package 15 / 33 numbers stay); the Training tab buys the NEXT level; "in a slot" = worn on the doll or held in the hands (not at the base, not in the bag; nothing at item HP 0 like every item effect); the top level = max(the item N, the highest ability level); an ability level starts at 1; an inactive ability says "нужна квалификация N" when the level is not bought and "не в слоте" when it is bought but the item is not worn / held; the abilities are shown on the Inventory hover (no new column); an old hidden property tab is dropped (the ability acts in both tabs). | as is | assumption (package 43)
  status: confirmed in bulk

## Moved in package 44 (closed by the owner decisions of package 44)
- Q117 | Base: an item at the base gives its acting tab's effects (gear.md "Strong" +2 Str); grey = spent or destroyed (0 slots). Should a not-activated item at the base give its "not activated" tab (as coded) or nothing? | as is | assumption (package 16)
- Q286 | Heavy swing and the Rahim tail last one zero-initiative tick (the package wording; the source says until the start of the next turn). | as is | assumption (package 37)

## Moved in package 45 (closed by the owner answers of package 45)
- Q102 | Attention course "+1 ... adds to the stat bonus" (training.md, "transformation of attention into OV and others"): the code adds it to EVERY attention conversion (OV, OT removal, RL raise). Only OV? | all, as the text says "and others" | assumption (package 15)
  status: closed: as built (the course adds to every attention conversion)
- Q105 | Professionalism can be bought only once (assumption). Is a second purchase allowed? | once | assumption (package 15)
  status: closed: at most <character level> purchases (code, RULES/training.md, tests)
- Q150 | Tick order (package 22 A4): the text says "highest final balance, ties: smallest overflow", but the owner's second example (balance 3, regen +1, damage -4 -> 0 with no OT) needs the overflow FIRST (damage first would end at balance 1 with OT 1). Built: smallest overflow (OT, then pain), then the highest balance. | as built (matches both examples) | assumption (package 22)
  status: closed: as built (always in the player's favour)
- Q303 | Mordon type 5 (and every history) has no price in the data, so it can only be Added; the package text's "Buy the same" is tested on its buy-out (500 training): Add type 5, then Buy the buy-out 2000 -> 1500; 400 -> refused. A price of 0 or none = no price (Buy greyed). | give the histories a price if they should be bought | assumption (package 39)
  status: closed: no price means no price (Add only)
- Q309 | Race packs (package 40 P3): a shipped race pack lists the abilities the race gave when it was taken (the base parts and the free abilities, as take_race did); the priced traits (Flight 600 ...), the buy-outs and the Mordon histories stay single entries, so Buy of a shipped race pack costs 0 (the pack Buy is tested on a pack Flight + Good flight). The kind races is retired (its files became data/packs/<module>.json, tools/make_race_packs.py): a user catalog file races.json is no longer read. | say if a race pack should hold its priced traits too | assumption (package 40)
  status: closed: the race packs also hold the priced traits (tool + data; Buy pays them)
- Q313 | Player catalog files (package 40 P5): a new file is made by "Новый файл..." for the type chosen in the filter (not for All types), named <kind>__<label slug>.json; new entries and overrides of shipped entries still go to <kind>.json (there is no "add to file X" yet: the catalog has no new-entry form, package 41); an id present in two user files is loaded from the first file only. | say if new entries should go to a chosen file | assumption (package 40)
  status: closed: as is (owner, package 45)
- Q314 | Process (package 40): the full break_check takes hours (about 700 entries); it ran once at the end of the package on the final tree; during P1-P5 the entries of each part (and every changed entry) ran by id prefix, and the full run_all ran after P1, P2, P3 and at the end. | say if a full break_check after every part is wanted anyway | assumption (package 40)
  status: closed: as is (owner, package 45)
- Q315 | Editor mode only (package 41, decision 2 "assumption of the chat assistant"): every NEW editor of package 41 (the sheet editor, the record / catalog / rule-constant / pool / attack forms) opens only in the editor mode, like Remove; the effect editor stays open in play (Q299); the training purchase buttons (P5) are normal play. The gate is in the UI (the menu item / buttons); the commands themselves (edit_sheet, edit_entry ...) stay as they were (used by older code and tests). | say if any of these editors should be open in play | assumption (package 41)
  status: closed: as is (owner, package 45)
- Q317 | Taken-record forms (package 41 P2): the fields of each form are listed in wp/app/data/forms.json (feats: name, text, price, flags, condition tag, needs, stance, reactions, charges max / recharge / cooldown; items: name, kind, weight, quantity, slot, hands, HP, hardness, durable, armor / shield fields, consumable, item level, base slots, tags, charges; statuses: name, note, duration, ticks, HP per tick, cost per round, condition tag, tags; quirks: name, text, seedling, court, focus, story; injuries: name, severity, heal rating, permanent; drives: name, type, level 0..5, principle, text); ids never change; effects stay in the effect editor. A drive has Remove (remove_drive) in the editor mode; an injury has Edit only (its removal stays the healing flow). A skill is added by the catalog Add (no new button). | say which fields are missing | assumption (package 41)
  status: closed: as is (owner, package 45)
- Q321 | List / table fields of the forms (package 42 P1): the tables are declared in wp/app/data/forms.json "tables": triggers (event, text, action, target, amount; the run_command params of a row are kept but not shown) and rerolls (name, charges max / left, recharge) in the forms of feats, items, statuses, quirks, injuries; item hidden properties (text, qualification from, tab; their effects stay in the effect editor), item weapon groups (a chooser of the weapon group catalog) and the item damage texts (small / medium / second row / as text: text only, never rolled); catalog entries: triggers, rerolls, usage (charges, recharge: one optional row), pack entries, weapon groups, group parents. A new row gets an id made from its text / name; a catalog row never gets a key it did not have when the value is the default (0, empty). The core edit_entry now refuses a trigger outside the vocabulary (it was accepted before). Spell damage components and the effects of a hidden property are not tables (spells: P5; effects: the effect editor). | say which other list fields need a table | assumption (package 42)
  status: closed: as is (owner, package 45)
- Q323 | Structured training purchases (package 42 P3; closes Q320): the Training tab has one button per purchase with a structured input (wp/app/data/purchases.json "structured"): professionalism (class skill points typed by hand: no class data gives them, Q104; the skills as a list), learn a spell (name, circle typed, discount yes / no / not set = the class spellbook default), a spell upgrade (spell, name, metamagic circles), a new maneuver (its name; tags and numbers later in its form), the comfort exchange (n), the OT removal by comfort (n; a comfort conversion, not a training purchase), the attention conversions (training, base points, OV, OT, healing rating). Each opens the generic form; the dry run shows what is paid and gained (training, attention, comfort, OV, OT, base point tenths); a button refused with its default inputs is greyed (a purchase that needs a typed input stays open: "choose in the purchase window"). Normal play, not the editor mode. Nothing without a command was built. | say if a purchase is missing or should not be there | assumption (package 42)
  status: closed: as is (owner, package 45)
- Q330 | Base buffs and refresh on reuse (package 44 P2, owner decisions 2, 3): the shipped items catalog had no "Strong" item, so the sample "Strong" (10 base slots, +2 Str in the normal tab, base_buff) was ADDED to wp/catalog/data/items.json (the catalog counts in the tests go 290 -> 291); a base buff at the base gives its acting tab (normal, or activated when activated) and its block effects; a base buff worn / held acts as any item. Refresh on reuse: the second use pays a charge if the status has charges, applies its one-shot part again, the temp HP go up to the amount by the non-stacking rule (Q23: total temp HP, 1 left -> 2, never 1 + 2), the duration = full_ticks again; the existing On / Off button of the status is the "remove" button (remove_status). | as is | assumption (package 44)
  status: closed: Strong is not a catalog item (removed, 291 -> 290); a base buff is not equipment, takes base slots only; the rest as is
- Q331 | Status damage dice (package 44 P3, owner decision 4): the text forms are NdM, dM (= 1dM), NdM+K, NdM-K (spaces allowed, N and M >= 1; no other forms such as 1d4x2 or 1d4+1d6); a total below 0 counts as 0; the dice and the fixed per_tick_hp of ONE status make one damage of their sum (one reduction, as one hit); only an acting status rolls (inactive / expired: nothing); the roll is never kept on the status (each tick rolls again, the journal line "<status id> 1d4 = 3 (3)" keeps it); the hover of the status chip shows "Damage per tick: 1d4"; the Sources dialog is for sheet numbers and does not list a DoT, so it shows nothing new; the random source is Python random.Random (unseeded) unless a test sets one. | as is | assumption (package 44)
  status: closed: as is (owner, package 45)
- Q332 | Skill family sub-skill (package 44 P4, owner decision 5): the name is asked by a one-line text dialog on the click of Add or Buy (the buttons are not greyed for a family: their dry run uses a probe name); spaces around the name are dropped; an empty name or Cancel -> the command refuses (skill_needs_sub, the usual refusal message); the same sub-skill twice -> refused (skill_already_sheet); Buy of a skill is still refused afterwards because the skills catalog has no training price (Add only; the ranks are bought in the Training tab). | as is | assumption (package 44)
  status: closed: as is (owner, package 45)

## Moved in package 46 (closed by the owner answers of package 46)
- Q333 | Own class professionalism (package 45 P1, Q105): a class with its own professionalism (Колдун, Волшебник) buys it with the same buy_professionalism for the same 300 training (training.professionalism_cost; the owner text of the class gives no price), takes no skills (what the class text gives, e.g. Колдун "2 продвинутых навыка ... 1 ранг ... 1 заклинание", is done by the player with the usual purchases / by hand), at most <character level> times; the count `professionalism` is a formula variable the class numbers read (Колдун spell DC +1 on every odd purchase, Магическая башня +2 base slots per purchase from the second). | say the price if it is not 300 | assumption (package 45)
  status: confirmed: 300 (owner, package 46)
- Q334 | Race packs with priced traits (package 45 P1, Q309): "the race's priced traits" = every priced race ability of that race that is not a Mordon history (auto: false) and not the buy-out of one (Rahim Flight, Good flight; Skerde Sea dweller, Hold breath); the buy-outs stay single entries (a buy-out without its history makes no sense); the older race tests take the pack without the priced traits (tests/core/race_packs.base_params) and buy the trait after. | as is | assumption (package 45)
  status: closed: as is (owner, package 46)
- Q335 | Отступник: перенос маны в нестабильную энергию и обратно (package 45 P5, transfer_pool_mana): the owner text says "любое количество"; a transfer that would put the target above its max (the unstable energy max уровень + Инт, or the mana max) is refused (transfer_over_max), not cut. | say if the extra should be lost instead | assumption (package 45)
  status: closed: as is (owner, package 46)
- Q336 | Колдун: "Превысив этот лимит, колдун тратит в два раза больше очков тренировок" (package 45 P3): a spell of a circle whose known spells already reach the table number at the character level costs the FINAL price (after a book / teacher half and the discounts) x 2 (constant class.over_limit_spell_factor = 2); the limit counts the spells of that circle in the spell list. | as is | assumption (package 45)
  status: closed: as is (owner, package 46)
- Q337 | Class skills (package 45): "Профессия" in the Колдун / Отступник lists is not a skill of the skills catalog, so it is left out of class_skills (the text keeps it); the Волшебник text gives no class skills, no skill points per level and no weapon / armor proficiency: those fields are empty. | give the Волшебник lists; say if Профессия should become a catalog skill | assumption (package 45)
  status: closed: owner "СПИСОК КЛАССОВЫХ НАВЫКОВ, ОРУЖИЯ, БРОНИ, СКП НЕ НУЖНЫ В КЛАССАХ": the fields are removed from the classes (package 46)
- Q338 | Class level packs (package 45 P2): a pack "<Класс>, уровень N" exists only where the level gives a fixed ability (Колдун 2 = Прямой контакт); a level that gives only a pick (Отступник 2, 4, 6: one more secret; Волшебник: nothing fixed above 1) has no pack: the player takes the option from the catalog. | as is | assumption (package 45)
  status: closed: as is (owner, package 46)
- Q339 | Волшебник, Магическая башня (package 45 P4): "+2 слота базы за каждый вложенный профессионализм" is counted from the second professionalism (the tower is built by the first): 2 x professionalism once professionalism >= 2 (1 -> +0, 2 -> +4, 3 -> +6); the tower bonuses are statuses the player turns on while in the tower (Лаборатория +1 to linguistics / magic devices / art of magic, Серебряная магия +1 to saves; the others are text). | say if the first professionalism already gives +2 | assumption (package 45)
  status: closed: owner "professionalism 1 -> +0, 2 -> +2, 3 -> +4" = 2 x (professionalism - 1) from the second (package 46)
- Q340 | Волшебник, Превращение (package 45 P4): "заряд поля" of the mark is read as the current overload: attack + overload while the mark is on; the natural attack damage + overload is situational (listed, never in a total). | as is | assumption (package 45)
  status: closed: as is (owner, package 46)
- Q341 | "В день" / "раз в день" in the class texts (package 45): read as "until the long rest": 5 cantrips (charges 5, long rest), Отступник "раз в день ... восстановить нестабильную энергию" (1 charge, long rest; the + Инт button), Волшебник Захват маны (pool, long rest); Тауматургия barrier charges "держатся сутки" stay manual with a long rest reminder. | as is | assumption (package 45)
  status: closed: as is (owner, package 46)
- Q342 | One catalog entry per choice option (package 45): each approach of Колдун, each bond item category, bond creature and school of Волшебник is ONE entry holding all its abilities (the player picks the option, not its parts); Восточный колдун is one optional entry; the Волшебник professionalism (Научное колдовство, Контроль поля, Магическая башня) is one entry not tied to a level. | as is | assumption (package 45)
  status: superseded: owner "режь": every ability of an option is its own entry, plus one ready pack per option (package 46)
- Q343 | Durations of the Отступник secrets (package 45 P5): Магическая точность 1 tick ("до конца хода"), Магический щит 2 ticks ("до конца следующего хода", refreshed on reuse), Теневая вуаль 1 tick; Зверь элдримансии 10 ticks ("десять раундов"); every one may be turned off by hand. | as is | assumption (package 45)
  status: closed: as is (owner, package 46)
- Q344 | Implicit prerequisites (package 45 P5): Желчь needs Нестабильный удар; Изучение магии продвинутое needs Изучение магии; Упрощение заклинаний продвинутое needs Упрощение заклинаний (the text names them; a missing one only warns). | as is | assumption (package 45)
  status: closed: as is (owner, package 46)

## Moved in package 48 (closed by the owner answers of package 48)
- Q349 | Годбаунд "запрещает брать слоты в классы" (package 47 P2): RULES has no slot purchase; built set_slots(circle, value) = take the class slots of a circle (the slot max of the class table typed by hand, a new circle starts full), refused in Годбаунд (slots_forbidden); the stored slots are hidden there (not shown, not paid, kept), so a Годбаунд slot caster has no circle-0 slot and casts cantrips without limit (classes_magic.md "Cantrips"); edit_sheet still sets the slots by hand (the player fixes values by hand). | say if "taking slots" is another purchase | assumption (package 47)
  status: closed: as is (owner, package 48)
- Q350 | Годбаунд "учить всем классам все заклинания" (package 47 P2): Классик has no class-list check (package 42 P4: the class list of a spell is a label, nothing checked), so the Годбаунд switch spell_classes = any changes nothing visible today. | say if Классик should refuse or warn a spell outside the class list | assumption (package 47)
  status: closed: as is (owner, package 48)
- Q351 | Ранниаг exhaustion reading (package 47 P2): "энергия" = the balance MAX; the combat hits that lower the max (the homerule cap, 1 per hit) stay lost after the combat (Character.energy_lost); the tick still restores the current balance up to the energy; a short rest gives back 1 lost point; "1 BP restores it to max" = restore_energy (any time, 1 BP; the spent BP lowers the max by 1 since the current BP is part of the max, rest.md); the long rest does NOT restore the energy (only the two named ways); the label Энергия replaces Баланс in the resources block. | say if the long rest restores the energy and if the energy is the max or the current | assumption (package 47)
  status: closed (owner, package 48): "Длинный полностью регенит все": the long rest restores the Ранниаг energy fully (energy_lost 0); the rest of the reading as is
- Q352 | Ранниаг gear wear details (package 47 P2): "on the character" = every carried item (worn, held, in the bag; not at the base, not destroyed); HP only for items that track HP; a charged item (charges) loses 1 charge; a consumable without charges loses 1 unit of its quantity; the "Конец миссии" button is in the combat block, usable any time; a base buff (at the base) is untouched. | as is | assumption (package 47)
  status: closed: as is (owner, package 48)
- Q353 | Rule set switching (package 47 P2): "later" = after a rule set was taken once (the first choice is free, also outside the editor mode; an old file counts as Классик not yet chosen); in the editor mode the window asks "Правила изменятся ... Сменить?" first and the result carries the warning; the brand line is the item form field "Бренд" and a line of the item hint in the inventory (Ранниаг only; elsewhere the field is hidden and the name shows "[бренд]"); the mechanics entries carry no module and the tab has no filters. | as is | assumption (package 47)
  status: closed: as is (owner, package 48)
- Q354 | Клементин, Кулинария (package 47 P3): sheet +9, app +6 (specialized rank 1 = level + Int 2 + 3). The familiar's "Компетенция фамильяра" +3 (circumstance) to the chosen skill is a class number (3 + level / 3) shown by the class view, not an effect on the skill the player chose, so it is not in the skill total. | say if the chosen skill should get the bonus as an effect (the skill picked when the familiar is taken) | difference (package 47)
  status: closed: a BUG, fixed (owner, package 48): the familiar +3 is an effect on the chosen skill (Feat.choice, set_ability_choice); Клементин Кулинария +9
- Q355 | Клементин, numbers typed by hand from the sheet (package 47 P3): the Волшебник entry has no mana / BAB / save table (typed_numbers), so the builder types the class mana 2 (sheet 8 - Ragmal 6), BAB 0, base saves Fort 0 / Ref 0 / Will 2 (Fort +2 = the Ragmal racial +2), the mana caster flag; the base stats before the race Con 9 / Cha 13 (owner gives the stats after the race: Ragmal Con +2, Cha -2); the level 1 hit die roll 4 (d4); the current HP set to the max by hand (a new sheet starts at 8 of the default die), then a long rest fills the rest. | confirm the class mana 2 at level 1 and Will 2 | assumption (package 47)
  status: closed: as is (owner, package 48)
- Q356 | Клементин, "Особое: Грамотность 100" (package 47 P3): no catalog holds it; the builder buys a catalog training made of the owner's line only (name Грамотность, price 100, module ranniag, no effects, text "что дает - вопрос"). | say what Грамотность gives and where it belongs (a training, a feat, a language skill) | assumption (package 47)
  status: closed: as is (owner, package 48)
- Q357 | Клементин, other readings (package 47 P3): Ragmal is a Ranniag race (its pack is in packs/ranniag.json), so the rule set is Ранниаг (base 5 + 3 = 8); the advanced skills are bought in the table order (40, 60, 80, 100: skills.md "40 + 20 per other advanced") and only THEN the familiar makes Кулинария specialized for free (source class; bought first it would make them 60 / 80 / 100 / 120, a free specialized counts as an other one); the ranks I go to Обработка дерева, Магия, Искусство магии (the +6 skills; Концентрация +3 = 0 ranks); the Волшебник professionalism pack (4 abilities, the tower +0 at 1) is added with the purchase; the professionalism spell Expeditious Retreat is free (source class; its record keeps the price 13); the bond item Книга заклинаний with the bond creature Фамильяр (two groups, no warning); Мордон (native) and Лютц are the two Ragmal region languages, free (source race); the stick, the mage's book and the magic components are items with names only (no club / quarterstaff card chosen); the sheet's drives, courts and quirks are not in the package data and are left out. | as is | assumption (package 47)
  status: closed: as is (owner, package 48)

## Moved in package 49 (closed by the owner answers of package 49)
- Q345 | How the class options were cut (package 46 P1, owner Q342 "режь"): an approach = its 2 named abilities; a bond item category, a bond creature and a school = the option entry itself (the shared text: the "Связь с предметом" head with its focus checks number, the creature description, the school mark status with its button and the school DC) + one entry per named ability (the tab lines of a bond / creature, the quoted names of a school); Превращение «Нечеловеческая мощь» carries its own mark status with the bonus (its own button); Восточный колдун = 5 entries, one per line of the text (the last line, levels 4 and 6, is one entry of level 4); the Волшебник professionalism = 4 entries (a spell of the max circle, Научное колдовство, Контроль поля, Магическая башня); the pools / numbers / triggers / statuses sit on the ability whose text names them; the approach DC number on the abilities whose own text has a save. | as is | assumption (package 46)
  status: closed: as is (owner, package 49)
- Q346 | Professionalism skills without class lists (package 46 P1, owner Q337): with no class skill list in the classes, buy_professionalism (300, a class without its own professionalism) no longer checks that the chosen skills are class skills (the package 25 B rule "the chosen skills must be in the class skill list" and the refusal not_class_skill are gone); how many skills still follows the class skill points typed in the purchase (2+ / 4+ / 6+ / 8+). | say if the professionalism skills should be limited another way | assumption (package 46)
  status: closed: as is (owner, package 49)
- Q347 | Catalog tab filters not named by the owner (package 46 P3): the All tab and the Ready packs tab filter by module (as every kind not listed); the class abilities tab drops the package 45 'group' filter (the owner list says class + level range); a class ability not tied to a level (the Волшебник professionalism, level 0) is hidden by any chosen level range; the type 'Ready packs' is also one of the type tabs of Entries (as it was one of the type choices); the range ends offer the levels found (0 1 2 4 6). | as is | assumption (package 46)
  status: closed: as is (owner, package 49)
- Q348 | Module field and the old module tags (package 46 P4): the package 39 load warning 'an entry module tag disagrees with its file label' is kept, so a Classic entry in a file labelled otherwise (core, a user file) shows that warning; the shipped tags 'core' (feats Выносливость, Живучесть; status Кровотечение) are kept as they are: 'core' is not in the module list, so a module choice never finds them; no shipped entry is Classic yet; the module names shown: Classic, Godbound, Ранниаг (ru) / Ranniag (en). | say which shipped entries are Classic; say if the warning should go | assumption (package 46)
  status: closed: as is (owner, package 49)
- Q358 | Элдримансия hate tokens (package 48 self-review): RULES/classes.md (package 45) gives the pool max = level and reads "over the max = the beast condition", but the owner text names no max ("Если число жетонов ненависти колдуна превышает его уровень ... вызывает зверя") and gain_pool never raises a pool above its max, so the beast condition cannot be reached in the app. | make the hate tokens a counter without a max (the beast condition shown as a number: level) | open (package 48)
  status: closed (owner, package 49, a bug): "Если число жетонов ненависти колдуна превышает его уровень … вызывает зверя": a counter without a max
- Q359 | Отступник secret «Фамильяр» (package 48 self-review): "отступник получает фамильяра, аналогичного фамильяру мага": the data is text only; it is not clear whether the Волшебник familiar abilities (Голос фамильяра: spell discount 2 x level; Компетенция фамильяра: +3 to a chosen skill; Захват маны: pool) come with it. | say if the secret brings the 3 Волшебник familiar abilities | open (package 48)
  status: closed (owner, package 49): "Если сказано аналогично, значит тот же бонус": the Волшебник familiar from the Отступник level
- Q360 | Волшебник «Поле защиты» (Отказ, package 48 self-review): "Все союзники в ней получают бонус отражения к КД, равный перегрузке": the data is text (the aura is for the allies); it is not clear whether the wizard also gets the deflection AC (Превращение «Нечеловеческая мощь» has its own mark status with the bonus). | say if the wizard gets the bonus as well (then a mark status with deflection AC = overload like Превращение) | open (package 48)
  status: closed (owner, package 49): "Да, поэтому когда активна перегрузка и он не снимал метку магии, он будет получать бонус АЦ"
- Q361 | Summons reminder (package 48 P3): "when its term ends ... a reminder appears" = a trigger note (tid summon_ended, source creature:<id>, text = the creature name) in the reminders of the statuses block and of the view summons; it is handled like any trigger note. | as is | assumption (package 48)
  status: closed: as is (owner, package 49)
- Q362 | Summons switched on again (package 48 P3): creature_toggle_active on a creature with a lifetime and no rounds left gives it the full lifetime again (a new term); a creature switched on with rounds left keeps them; HP is not touched. | as is | assumption (package 48)
  status: closed: as is (owner, package 49)
- Q363 | Save as template (package 48 P3): a catalog command into the user catalog (summon_templates, like the other catalog edits: no character journal line, not undone by the character undo); the template keeps the card fields (HP max, AC, numbers, attacks, abilities, companion add-ons) but not the current HP, the rounds left, the active flag, the statuses or the template id. | as is | assumption (package 48)
  status: closed: as is (owner, package 49)
- Q364 | Summons numbers (package 48 P3): the card sources (its abilities' effects, its active statuses, a companion's equipped items: armor bonus + item effects) count only on the card, never on the owner's sheet; typed stacking as on the sheet; touch and flat-footed AC are as typed (no sources); a template inventory item has a name, an armor bonus and the equipped flag; the formula variables are only level and lvl (the owner's level; a broken formula reads 0). | as is | assumption (package 48)
  status: closed: as is (owner, package 49)
- Q365 | Ability choice (package 48 P1): an ability that asks a target (choice skill: Компетенция фамильяра) gets it by the command set_ability_choice (a skill of the character; "" clears it); until then the class view warns choice_needed and the bonus counts nowhere; making the chosen skill specialized / advanced stays the player's purchase with the source class (package 47 reading); the class number "competence" is still shown. | as is | assumption (package 48)
  status: closed (owner, package 49, a bug): "позволяет считать его специализированным и продвинутым": the chosen skill counts as specialized and advanced; the rest as is

## Moved in package 50 (closed by the owner: the scenario was pasted with the package restart)
- Q375 | Package 50 Part 0: "The owner pastes the scenario text («Полная проверка глазами игрока»). Save it word for word as Wp_claude/tests/PLAYER_WALKTHROUGH.md. It is the checklist for Parts 1-2." The package message did not contain the scenario text, and no file in the repository holds it. Parts 1-4 depend on it (sections 0-10, 8а, the expected numbers of 1.14 from the owner's sheet), so the package was stopped after Part 0. Needed: the scenario text, pasted together with the package.
  Closed (owner, package 50 restart): "Q375 is closed: the scenario is right here." Saved word for word as Wp_claude/tests/PLAYER_WALKTHROUGH.md.

## Moved in package 51 (closed by the owner answers of package 51, 2026-12-08)
- Q376 | Package 50 (GAPS_50 GP06): the owner scenario "1. Персонаж → Новый. Понятно, что делать дальше." The Character menu has only "Новый демо-персонаж"; the core start state differs: Session.new gives an empty Character (no unarmed weapon record, no default skills), factory.new_character() has Восприятие, Поиск and Безоружный бой. | add Character > New (asks the name) that starts from factory.new_character(); say if the start state should be something else | open (package 50)
  Closed (owner, package 51, 2026-12-08): Character > "Новый персонаж" (asks the name) starts from factory.new_character() (Восприятие, Поиск, Безоружный бой).
- Q377 | Package 50 (GP13, GP14): the scenario "Expeditious Retreat за профессионализм" and "Выучить (цена, скидка книги 50 %)". The learn-spell dialog offers 13 for circle 1 in every case: no "free (professionalism)" choice, the bond book discount is not applied; so 1.11 ends with 2 training (owner: 0). | the dialog gets the source of the spell (training / professionalism = free, counted against the professionalism spells) and applies the book discount when the bond book is held; say how many spells a professionalism gives free and how 50 % rounds (13 -> 6 or 7) | open (package 50)
  Partly closed (owner, package 51, 2026-12-08): "Клем получает в свою книгу ОДНО заклинание макс. круга за то, что взял себе профессионализм. Оно ничего не стоило (300 за профессионализм уплачено)." The book discount is not answered: the price stays, the discount part stays open as Q377.
- Q378 | Package 50 (GP15, GP51): the scenario "статус с тиками (кровотечение 1d4)". The catalog Кровотечение has HP per tick 0 (the player types the number); a dice tick has no field. | the per-tick field accepts dice (1d4), rolled by the program at each tick and shown in the journal; or the program asks the rolled number at each tick: say which | open (package 50)
  Closed (owner, package 51, 2026-12-08): the status form gets the damage dice field. D41 / Q331 are already decided: the program rolls the status damage at the tick. Кровотечение 1d4 must be settable in the window.
- Q379 | Package 50 (GP17): the scenario "Изменить, закрыть без сохранения: программа спрашивает, ничего не теряется молча." Now closing the window saves silently (autosave) and asks nothing. | autosave on: no question (nothing is lost); autosave off: ask Сохранить / Не сохранять / Отмена; say if a question is wanted with autosave on too | open (package 50)
  Closed (owner, package 51, 2026-12-08): autosave becomes a GENERAL SETTING, on / off (default on). Off: on closing with changes, ask "Сохранить / Не сохранять / Отмена".
- Q380 | Package 50 (GP40): the scenario "Редактор листа: ББА 0, спасброски ..., тип кастера «маг», мана класса 2 (итого 8)" against D-SRC "чтобы изменения были именно там [в расе, классе, предметах, квирках]. ПО ДИЗАЙНУ." Klementin's class mana 2 is a number of the sheet ("записанная база") with no record. | the class mana, BAB, saves and caster type come from the class record (the class / its level pack), the sheet editor keeps only a base correction; say if the sheet editor fields of G1 should be built at all | open (package 50)
  Closed (owner, package 51, 2026-12-08): "Мана — это источник из класса. Как и ББА, как и базовые спасброски (от класса + модификаторы статов + остальное)." The Ragmal mana absorber order temp HP -> mana -> HP confirmed (kept).
- Q381 | Package 50 (GP44): class data read against D-SRC2: Магия в доспехах "Волшебник не получает штрафа к балансу от произнесения заклинаний в своем доспехе-фокусе" is counted by nothing (no effect: it needs the cast, G4); Отбросить материалы "получает черту «отбросить материалы» в качестве бонусной" grants nothing (no such feat in the feats catalog). | Магия в доспехах: an effect with the cast package; Отбросить материалы: send the feat text, then the Колдун pack brings it | open (package 50)
  Closed (owner, package 51, 2026-12-08): Магия в доспехах becomes an effect with the cast (no balance penalty from casting in the focus armor). Отбросить материалы: if the feat has no text in the owner data, it stays text in the class ability.

## Closed in package 53 (owner, 2026-12-08)
- Q377 | Package 51 note (owner 2026-12-08 answered the professionalism spell, the book discount not): "Выучить (цена, скидка книги 50 %)". The learn-spell dialog keeps the price 20 + 10 * circle^2 (circle 1: 13) whatever the bond book; the discount check box halves it only when ticked. | say whether holding the bond book halves the price by itself and how 50 % rounds (13 -> 6 or 7) | open (the discount part only; the free professionalism spell is closed: ARCH/decision_log.md package 51)
  Closed (owner, package 53, 2026-12-08): "Q377 is closed as built." (the price 20 + 10 * circle^2, book / teacher half, then the spell price discount; Клементин circle 0 = 8, circle 1 = 13).
- Q382 | Package 51 (G3): the package text "The ability-choice window for every choice ability: race +2 to a stat ...". No shipped race entry asks "+2 to a stat" (the race abilities carry fixed numbers). Built: a race / class ability may ask the choice kind "stat" (catalog field choice: skill / stat), the choice window lists the six stats; nothing yet applies +2 to the picked stat. | name the race entries (or the race packs) whose +2 is the player's pick, and confirm that the pick gives +2 to that stat as an effect of the ability | open (package 51)
  Closed (owner, package 53, 2026-12-08): "Races where the player chooses '+X to a stat': Mordon has '+2 any characteristic, -2 Int' ... must apply +X to the picked stat as a permanent effect with the race as source. Find EVERY race text with 'any characteristic'." Built: Mordon: stats (choice stat, effect stat:@choice +2, Int -2); Mordon is the only race text with "any characteristic" (RACES_SOURCE.md).
- Q383 | Package 51 (Q381): "Магия в доспехах becomes an effect with the cast (no balance penalty from casting in the focus armor)". Built as: the ability Магия в доспехах carries the effect spell_balance_free 1 with the manual condition "в своём доспехе-фокусе"; while the condition is on, cast_spell takes no balance at all (the circle balance cost too, not only the armor penalty). | confirm the reading, or say it removes only the armor penalty part (then the cast still costs the circle balance) | open (package 51)
  Closed (owner, package 53, 2026-12-08): "NO extra mana cost for casting in that armor. You pay the NORMAL cost anyway. Package 51 built it as 'whole balance 0': that is WRONG. Fix: the armor only removes the extra cost / penalty caused by wearing the armor; the normal circle cost (mana or slot, and balance if the circle needs it) is paid as usual." Built: effect target spell_armor_penalty_free (the failure chance: Q389).

## Closed in package 54 (owner, 2026-12-08)
- Q366 | The max spell circle is not a number of the sheet (D-C1: the level tables are typed, the circle is not a formula variable), so the Волшебник numbers "by the circle" stay text: Поход по кошмарам "аналогично эффекту “Greater invisibility” на Вас на число раундов, равное удвоенному кругу" (no status: its duration cannot be computed), Неостановимое чудовище "бонус ко всем характеристикам, DR /серебро и быстрое лечение, равное удвоенному кругу" (the 5-round status is built, the bonus is text), Взрыв барьера "3*круг", Магический клинок "Максимальный бонус зачарования равен кругу волшебника", the (b) condition "перегрузка ... равна или превышает его удвоенный максимальный круг" (not checked). | say if the max circle should be a typed number (then these become numbers / durations / caps) | open (package 49)
  Closed (owner, package 54, 2026-12-08, decision 1): "волшебнику, колдуну и отступнику дается разный прирост кругов и маны с уровнем ..." The max circle is a sheet number of the class progression (formula variable max_circle); the texts are wired (RULES/classes.md "Owner decisions package 54").
- Q367 | Бункерная защита cap "Максимальное число скопленных таким образом временных хитов равно удвоенному бонусу к КД от доспеха": the armor bonus is not a formula variable, so the cap stays text (the number "временные хиты за ход" = overload is shown). | say if the armor AC bonus should be a formula variable for this cap | open (package 49)
  Closed (owner "да", package 54, decision 7): the armor AC bonus is the formula variable armor_ac; Бункерная защита cap = 2 x armor_ac.
- Q389 | Package 53 (owner decision 4, Магия в доспехах): "the armor only removes the extra cost / penalty caused by wearing the armor". Built: in the focus armor (the condition ticked) the armor EXTRA MANA cost is 0; the normal circle cost (mana / slot, balance) is paid. The armor spell FAILURE chance (gear.md "Armor") is not removed. | confirm: the failure chance of the focus armor stays (recommended: it stays, the class text speaks only of the cost), or say it is removed too | open (package 53)
  Closed (owner, package 54, decision 4): "Механика доспеха для арканных магов (мана) - повышает стоимость в мане для закла. А для божественных даёт шанс. Т.к. волшебник использует ману, у него нет шанса провала. В доспехе или без." Mana casters never have the failure chance (gear.md "Armor").
- Q390 | Package 53 (spell database): a classic spell has a level per class (sorcerer/wizard 2, cleric 3 ...); the catalog keeps ONE circle. Built: the circle = the sorcerer / wizard level, else the lowest class level; the class levels stay as text (field classes). | confirm, or name the class whose level is the circle for a cleric / druid / bard caster | open (package 53)
  Closed (owner, package 54, decision 5): "В закле укажи в описании, какие классы на каком круге могут брать, и всё. Не запрещай брать, но не удаляй описание. Если добавляешь себе спелл, просто выбирай, каким кругом его занести." Buy / Add asks the circle.
- Q391 | Package 53 (Усиления): a bought spell upgrade with metamagic circles (buy_spell_upgrade, progression.md "Spell mastery") takes slots; RULES/spells.md "Metamagic" says "+1 circle raises the spell cost by 2 mana". Built: the upgrade does NOT change the cast cost (a bought upgrade = the mastery is already paid). | confirm (recommended), or say a metamagic upgrade raises every cast by 2 mana per circle | open (package 53)
  Closed (owner, package 54, decision 3): "Разделяем источники. Есть заклинания, которые знает персонаж. Они могут быть с улучшениями (например, +3 к концентрации или метамагия). Это значит, что заклинание не меняет стоимость в мане ..." Learned upgrades change no cost; metamagic FEATS are cast with the Метамагия button.
- Q392 | Package 53 (owner: "shows a Russian message if resources are not enough and warns (never blocks)"). Built: a cast with too little mana spends the mana down to 0, a slot caster without a slot spends no slot; the warning "Не хватает маны или ячейки"; nothing more is taken for the missing part. | name the cost of the missing part (recommended: the missing mana is paid with balance like the mage balance rule: balance -> OT, pain, concentration DC), or confirm nothing more | open (package 53)
  Closed (owner, package 54, decision 2): "Если маны не хватает, каст невозможно использовать. Должно писать «не хватает маны»." The package 53 warning reverted: the cast is refused, nothing spent.

## Closed in package 55 (owner, 2026-12-08)
- Q384 | Package 52 (Разгрузка). The rules say only: gear.md "Belt (unload)": "Consumables slots (potions, scrolls). Base 10 L." and "Special slot, buffs or injuries can add bonus belt slots"; doll.md "Belt pouch / unload (consumables): base 10 L slots". Built (the safest simple version): the Разгрузка is a list of items with a capacity counter in L ("Разгрузка: X из 10 L", constant items.pouch_capacity_l = 10, effects pouch_capacity add); over the capacity and a non-consumable item = warnings, never a block; the items in it are carried and count in the load (they are on the body; "сбросить сумку" does not drop them); nothing about access (actions to take a potion) is built. The doll slot "Разгрузка" (belt_pouch) stays a normal slot (one worn item, e.g. the vest itself). | say: is "10 L" a weight in L or 10 slots (one item per slot)? does the Разгрузка weigh? does taking an item from it cost an action? | open (package 52)
  Closed (owner, package 55 Part 8): "Разгрузка is part of the inventory, L is weight". RULES/gear.md "Belt (unload)": the capacity 10 L is a weight; built as package 52.
- Q385 | Package 52 (qualification): the owner "Qualification must be BOUGHT like a feat". The item field "Квалификация" names a qualification; the character owns it when he has the catalog training (or an ability) of that name. A qualification is a catalog training (wp/catalog/data/trainings/qualifications.json, field qualification, one SAMPLE entry "Квалификация (образец)"); its price is EMPTY (Buy refused "no price", Add free in the catalog); the Training tab finds it by the name search. Not the same as the per-item qualification levels (gear.md "Qualification", 50 per level). | name the price of a qualification (one price for all, or per qualification?) and whether it is bought once or in levels | open (package 52)
  Closed (owner, package 55 Part 1): "Remove the duplicate catalog entry “Квалификация (образец)”. The item field means: the required qualification LEVEL of THIS item (RULES gear.md / training.md: price 50 × N per level, package 43). Buying the next qualification level of an item must be reachable from the item's hover / row in the inventory." Built: field qualification_n, the Inventory button "Квалификация +1".
- Q386 | Package 52 (tower "занято X из Y"): used = the base slots of the items tagged "tower" lying at the base (the 10 shipped "Башня волшебника: ..." items carry the tag; a base item made by hand gets it with the checkbox "В слоты башни" on the База tab); Y = the class number tower_slots (0 / 4 / 6, Q339). The tower slots are part of the base slots (owner text "Вы все еще можете использовать эти слоты базы как обычные"), so the base counter counts everything and the tower line counts the tower items only. The 25 mana for creating a bonus stays manual. | as is | assumption (package 52)
  Closed (owner, package 55 Part 8): closed as built.
- Q387 | Package 52 (free changes): a hand-made item (Инвентарь > "Новый предмет", База > "Новый предмет базы") and the player's own ability (Класс > "Добавить свою способность") are created and edited in play mode (short forms; the owner: "the player creates his own", base items "by agreement with the master"); every other item is edited only in the editor mode (DESIGN.md 5). "Выбросить" (remove_item) works in play (asks first, undo in the Journal). A doll item put into another slot goes in with the warning "обычно носят в другом слоте" (its slot becomes the chosen one): warn, never block (pkg 24 refused it). | say if creating own items / abilities should need the editor mode | assumption (package 52)
  Closed (owner, package 55 Part 8): closed as built.
- Q388 | Package 52 (item requirements, owner Part 2): requirements are free text (field "Требования", hover, form); the checkbox "Я подхожу под условия" is the player's; unticked requirements or a missing qualification give a yellow mark and a warning on Надеть / В руки / Использовать / Активировать, never a block. Q374 (a professionalism requirement for activation) is covered the same way: write it in "Требования". | as is (then Q374 closes as "text + checkbox") | assumption (package 52)
  Closed (owner, package 55 Part 8): closed as built; the requirement is the qualification level of THIS item (Q385).
- Q393 | Package 54 (owner decision 1, "ставить, например, ману вручную и выбрать прогрессию кругов"). Built: "Мана класса: по таблице класса" reads the class's own mana table; a class without one (a class made by hand, "Свой класс...") reads the mana table of the class whose circle progression it chose (Отступник progression -> Отступник mana); "Своя" progression has no mana table (by the table = 0, so the mana is typed "вручную"). | as is (recommended), or say the mana table never comes from the progression | assumption (package 54)
  Closed (owner changed it, package 55 Part 4): "A class WITHOUT a mana table has NO class mana by default; the player chooses at creation (mana by hand, or a progression). Package 54 took the mana table from the chosen progression class: remove that fallback (the circle progression stays separate from mana). Own class: mana by hand or none." RULES/classes.md.
- Q395 | Package 54: a cantrip (circle 0) cast with metamagic becomes a circle 1+ spell: it costs mana (0 + 2 per circle, spells.md "A cantrip with +1 circle costs 2"), the mage overload X (not 2X) and spends no cantrip charge. | as is (recommended), or say it still spends a cantrip charge / the 2X overload | assumption (package 54)
  Closed (owner, package 55 Part 5): "Metamagic raises the RESOURCE cost only, never the spell DC: +2 mana per raised circle for any spell including a cantrip (cantrip +1 circle = +2 mana, +3 circles = +6 mana); a slot caster uses a slot of the raised circle." The package 54 code already did this; tests added.
- Q377 | already closed in package 53 (see "Closed in package 53"); package 55 Part 8 confirms it (closed by the rules: RULES/training.md "Новое заклинание").

## Closed in package 57 (owner, 2026-12-09)
- Q400 | Package 55 (Дождь магии): the button asks the vulnerabilities of ONE target (one number per press; several targets = press once per target? the mark is dropped at the first press). Other class abilities that depend on an enemy-side number were only listed, unchanged (package text): Облако цераномансии (koldun, damage + vulnerability bonuses of the target), Хаос битвы (volshebnik evocation 1, the vulnerabilities per 5 of the failure margin). | say if they should ask too, and how several targets are counted | open (package 55)
  Closed (owner, package 57 Part 5): "Хаос битвы" and "Облако цераномансии" ask the enemy-side number like "Дождь магии" (ClassActive.ask) and show the formula in the hover; built (ask_formula "1 + asked / 5" and ask_adds); the counting assumptions are Q416.
- Q404 | Package 56 (aftermath duration): the aftermath status runs for ITS OWN duration; the seed "Утомлён" lasts until ended by hand (the OGL rage fatigue "2 rounds per round of rage" is not built: the owner gave no number). How long is the rage fatigue? | until ended by hand | assumption (package 56)
  Closed (owner, package 57 Part 1): the aftermath lasts TWICE the rounds the source status actually lasted (rage 6 rounds -> Утомлён 12; ended by hand after 3 -> 6). Built: Status.rounds_lasted, the aftermath rule own / N rounds / until ended / x lasted (factor, default 2), RULES/buffs.md "Aftermath"; Q412, Q419.
- Q405 | Package 56 (own saved source "Союзники"): an own source lives in the character file (the status entry keeps own_source); it is not shared between characters (a shared one = a user catalog file, editor mode). | as is | assumption (package 56)
  Closed (owner, package 57 Part 2): own status sources live in the catalog shared by all characters (the user catalog of statuses); "сохранить как источник" writes there; a character whose own source is missing warns on open. RULES/buffs.md "Status window"; Q417.
- Q432 | Package 60 (P1): the short stat words in hovers and Sources are Сил / Лвк / Вын / Инт / Мдр / Хар (old texts had Тел and Лов); Вын and Лвк follow the owner docs (Выносливость, Ловкость). | as is | assumption (package 60)
  Closed (owner, package 62 2026-12-14): the abbreviations are Сил, Лов, Вын, Инт, Муд, Хар (Лвк -> Лов, Мдр -> Муд).

# History of finished packages
Moved here from ROADMAP.md (package H, unchanged text). Append-only: add a line per finished package.

- Done in package 8: final item hardness/HP from mastery in the model (records.item_picks); max HP +1 for 50 (buy_hp);
  attack availability (records.attack_available, attack_view.all_records); masterwork flag; bag weight flag;
  BP overcap; shield proficiency ranks. Report: tests/PACKAGE8_REPORT.md.
- Done in package 9: balance cap snapshot, spend_balance, pay_hp_cost; non-proficient armor/shield attack penalty;
  masterwork rules; condition tag; main / maneuver record kinds; item number order; notches (hit_item, durable);
  touch AC bonus; armor spell penalties and failure; armor / shield data sets. Report: tests/PACKAGE9_REPORT.md.
- Done in package 10: saves, initiative, CMB/CMD (stats_view), size in attack, racial damage per pain, lucky-attack
  effects, crit range display, touch_armor effects, mana level = level, circle cost table. Report:
  tests/PACKAGE10_REPORT.md. Open details: OPEN_QUESTIONS Q55-Q68.
- Done in package 11: status container (active only, no toggle / pause; activate / remove / delete / hidden /
  favorite; container_view), stat-mod effect values, race size (small / medium / large) and base speed with derived
  speed, feats with effects (+ granted_maneuvers, remove_feat), character.schema.json reviewed
  (tests/SCHEMA_REVIEW.md) and deleted. Report: tests/PACKAGE11_REPORT.md.
- Done in package 12: a status has no cost (Q69); armor slowdown with reduction (Q72); stable injury ids (Q70);
  stances = feats with is_stance and active_stance (Q74); item-bound maneuver records removed; character-level
  maneuver list by tags (maneuver_view); CMB per attack record (Q58). Report: tests/PACKAGE12_REPORT.md.
- Done in package 13: block effects (block_balance_regen, block_bonus, block_stat_bonus, cannot_be_flanked; Q82),
  resource pools and per-round status payment, consumables (quantity, use_consumable), active_list view, injury id
  counter (Q75) and remove_injury, weight/load views split out of derived_view, LEGACY_FEATURES.md, ac_zones.md
  draft. Report: tests/PACKAGE13_REPORT.md.
- Done in package 14: per-round payment at activation (Q83/Q91), count -> quantity (Q86), long rest restores short
  pools (Q88), charges and cooldown for items / statuses / feats / attack records / maneuvers (item charges on the
  item, Q94), a safe formula evaluator (effect values, pool max), injury effects (Q89), action / restore blocks and
  restore by effect, rule switches as data (rules_settings), the long journal; body_view split out of derived_view.
  Report: tests/PACKAGE14_REPORT.md.
- Done in package 15: Q95 (a D-round status pays for D rounds), the missing commands: level_up, exchange_comfort,
  remove_ot_comfort, remove_ot_attention, raise_heal_rating, buy_attention_course, buy_reaction, buy_seed, sprout_seed,
  make_language_native, promote_skill, buy_professionalism, learn_spell, buy_spell_upgrade, buy_combat_basics,
  buy_maneuver, buy_item_qualification; minimal Spell / SpellUpgrade / Seed records. Report: tests/PACKAGE15_REPORT.md.
- Deferred (from REVIEW_REPORT, not done yet): spell mastery cost
  25 * (1 + circle^2); level-up command (+100 * level training, HP roll); comfort -> training command;
  OT removal commands (comfort, attention, injury removal, RL raise); weapon card data from the owner's table.
- Done in package H (housekeeping, no behavior change): tests/run_all.py, tests/break_check.py + tests/breaks/ (43 entries),
  CLAUDE.md procedure, STATUS.md, history.md, ARCH/decision_log.md, tools/rules_index.py, PROMPT_TEMPLATE.md.
  Report: tests/PACKAGEH_REPORT.md.
- Done in package 16: review 4 fixes (refusal reason ids, no-op journal, circle and two-weapon bugs, long rest in combat,
  pools over max, read-only dicts, unknown fields dropped on load), effect targets for sheet numbers, edit commands,
  iterative attacks, DR / resist / SR, doll slots, notebook, templates, hit dice per die, Q108, attention 2 and 4,
  spell price, base contents. Report: tests/PACKAGE16_REPORT.md.
- Done in package 17: the remaining effect targets (pain, item HP / hardness, morale, short rest, spell cost /
  overload, mana level), level_up default die 1 with a warning, DR stacks flag, percent modifiers per element and the
  damage order as data, attack kinds melee / ranged / thrown, master counters as charges. Report: tests/PACKAGE17_REPORT.md.
- Done in package 18: catalogs as single JSON files per kind (weapons, armor_shields, items, spells, statuses,
  skills, weapon_groups, feats, damage_types, doll_slots), shipped + user layers (override, tombstone, reset),
  catalog commands, schema table, atomic save, entry codes; old loaders moved onto it; medicine = Int; break_check
  checks suites pass without a break. Report: tests/PACKAGE18_REPORT.md.
- Done in package 19: settings structure: schema in data, three domains (rules, character, app), app settings
  file with two layers and atomic save, settings / profile / layout / quick-button / image commands, cells resolved
  against the character, colour rules, macros of existing commands, hotkey conflicts. Report: tests/PACKAGE19_REPORT.md.
- Done in package 20: all game-rule numbers into data (134 constants, wp/rules_data/constants.json; code reads them
  through rules.py; per-character overrides; scan test), the rules pack for an independent reviewer
  (REVIEW_PACK/RULES_PACK.md). Report: tests/PACKAGE20_REPORT.md.
- Done in package 21: i18n (ru / en key files, fallback, refusal texts, TRANSLATION_TODO.md), themes as token
  data with a QSS builder (no Qt), the panel registry and profile checks, Item.ilvl, the old iterative helper removed.
  Report: tests/PACKAGE21_REPORT.md.
- Done in package 22: restore_mana, reactions as a resource, balance clamped to the cap in combat, the most favourable
  tick order, paired attack = one use, RULES text fixes (pipeline, rest table, encumbrance vs spell overload), ru.json
  names. Report: tests/PACKAGE22_REPORT.md.
- Done in package 23: session layer wp/app (views by panel, topics, files with backups / trash / corrupt recovery,
  autosave), read cache (dispatch + all views 4631 -> about 29 ms on the heavy character), perf budgets, generated
  ARCH/view_contract.md, AC zones as data. Phase 3 done. Report: tests/PACKAGE23_REPORT.md.
- Done in package 24: hands with sides (equip side, move / swap, sides by order for old files, main / off hand),
  AC cell variants (melee / parry / ranged, Dex-loss cancel chance), defence rules as per-character constants and
  effects (cells), cell-scoped bonuses, doll layout data (basic / body) with slot commands. Report: tests/PACKAGE24_REPORT.md.
- Done in package 25: undo / redo in the Session (bounded stack of shared states), class system v0 (catalog
  kind classes, derived BAB / saves / hit die, professionalism checks, spellbook and divine defaults), drives with
  level notes and principles, hidden item properties by qualification, stored-only picks as flags, spell damage as
  data. Report: tests/PACKAGE25_REPORT.md.
- Done in package 26: actions as a resource (base 3 + effects, tick / end of combat refill, cost presets), flask
  bars with segments, experience log with notes, goal and level history, the Classic screen v1 description
  (UI_WISHES.md, UI/sketches/README.md). Report: tests/PACKAGE26_REPORT.md.
- Done in package 27: fixes of independent review 5 (F1-F30): backups and names, image paths, bounded entry codes,
  declared parameter kinds with a type check of results and files, constant limits, topics checked by a test, undo
  keeps settings and journal, journal modes with a history archive, flank by cells, English refusal texts, 15 rule
  tests. Report: tests/PACKAGE27_REPORT.md.
- Done in package 28: log_max removed; drives with 10 types, quests, flags, reminders and buying a level with comfort;
  the overlay spike tools/overlay_spike.py (Wp_claude/OVERLAY_SPIKE.md). Report: tests/PACKAGE28_REPORT.md.
- Done in package 29: Classic screen v2 recorded as the binding UI spec (UI_WISHES.md, wireframe, D31), surfaces and
  panels updated, gap audit ARCH/ui_gaps.md with Phase 5 steps in ROADMAP.md; break_check reruns a clean-copy
  failure once, perf budgets best of 3. Report: tests/PACKAGE29_REPORT.md.
- Package 29 amendment: themes (dark default, light, grey-blue, own themes, background picture, contrast warning)
  and numbered action squares added to the Classic v2 spec; theme token gaps in ARCH/ui_gaps.md; ROADMAP step 1b.
- Done in package 30: core data of the Classic screen v2: load limits and names, general attack numbers with a
  source, adjust_value, Session.run_quick (one undo step), shield side and cell lines, AC zone labels, cell sources,
  status notes, favourite abilities, reminders, numbered action / reaction squares, quick grid and strip fields.
  Report: tests/PACKAGE30_REPORT.md.
- Done in package 31: one-time hints, three layout warnings and profile_reset, tube settings (style, size, auto-switch,
  pool order, three large pools), three shipped themes with all Classic tokens, theme_copy / theme_reset, follow the
  system, background settings, WCAG contrast warnings. Report: tests/PACKAGE31_REPORT.md.
- Done in package 32: the Classic window shell in PySide6 (wp/ui, python run_wp.py): regions from the classic profile,
  layout blocks in the panel registry, the three themes live (qss.build_qss with scale and dark fallback), RU / EN,
  scale, follow the system, the first-run hint, window geometry, the experience strip and the identity block with real
  data, the demo character; headless UI tests with screenshots; the overlay spike tray icon. Report:
  tests/PACKAGE32_REPORT.md.
- Done in package 33: experience and level-up rules (1000 xp cost, 1999 cap, roll minimum 1, two reminders), the
  resources block (glass / flat tubes, value editor, temp HP strip, mechanics buttons, pools, own buttons), the Level
  up button, font settings, the "what changes with the level" suite (base_at_max refusal fixed, spend_charge topic
  rest added). Report: tests/PACKAGE33_REPORT.md.
- Done in package 34: sources of every number (view, manual rows in the editor mode, Sources dialog; Q224 closed),
  the Parameters and AC blocks, the small-window steps (part 1); the statuses / favourites / reminders blocks, the tab
  bar and the combat tab with action squares and the quick grid (part 2). Report: tests/PACKAGE34_REPORT.md.
- Done in package 35: fixes of the owner review (Zero initiative, squares one by one, Sources zero rows, dialog sizes,
  wrapping tabs, the AC audit, the no-sources hint, own temp HP: Q229 closed), the bottom strip, the Journal and
  Settings tabs, the theme editor and the background, the content tabs, the Classic layout editor. Report:
  tests/PACKAGE35_REPORT.md.
- Done in package 36: owner fixes (the package 35 report rebuilt + a report check, untyped bonuses, Settings / Catalog
  menus, the Narrative tab, the font fit), the engine "anything can change anything" (D35: formulas over sheet
  numbers, conditions, situational, rule switches, triggers, tags, held-by, moves, typed absorbers), races in the
  character (take / change / buy, the Race tab) and the owner's 12 races as data. Report: tests/PACKAGE36_REPORT.md.
- Done in package 37: universal mechanisms (D36: every numeric rule constant is an effect target const:<id>, catalog trainings with units and the Training tab catalog, links shown both ways with set_held_by, level offsets, a damage_per_pain scope, BP restored only by the long rest) and the 12 races done properly (charges follow the race ability, one-tick statuses, cumulative stacks, the Mordon -4 counter, effect-less Copying / Universality, placeholder feats, language texts). Report: tests/PACKAGE37_REPORT.md.
- Done in package 38: token rules (CLAUDE.md, .claude/settings.json, ARCH/questions_archive.md); Toughness / Endurance real feats, Mordon Wall of Bones (free Toughness, bleeding x2 reminder, comfort per fight -1 / max 3), the general comfort per fight; rerolls on any carrier with the Rerolls block (Mordon type 5 own charge); the "!" notes of the layout editor; the effect editor (D37). Report: tests/PACKAGE38_REPORT.md.
- Done in package 39: screenshots rule, View > "!" notes, Banner of Blood comfort per fight; catalog source labels per file and the two filters source / type; race abilities as catalog entries (77, moved unchanged, races by reference); Buy / Add of any catalog entry (catalog_buy / catalog_add, D38); the UI audit (two one-line fixes: the unarmed attack button, the drive comfort refusal text). Report: tests/PACKAGE39_REPORT.md.
- Done in package 40: process rules (no questions in the chat, one-line final message); comfort in the resources block; the catalog of single entries (race bases split into "<race>: <part>" abilities, statuses / pools / quirks on their abilities, Feat.brought); ready packs (kind packs replaces races, pack_add / pack_buy, the catalog tab "Готовые наборы"), the free race name (set_race_name, the reworked Race tab, D39); remove_taken in the editor mode; several player catalog files with labels.
- Done in package 41: "edit anything": one generic data-driven form model and dialog (D40, forms.json); the sheet editor; Edit of taken records (feats, items, statuses, quirks, injuries, drives; New drive); catalog Edit / New entry / Duplicate / Delete / Reset / Import / Export of a user file; the rule constants list editor; pools / attacks / maneuvers dialog; the training purchase row. New editors only in the editor mode (Q315).
- Done in package 42: "edit anything" finished (D42): list / table fields of the forms (triggers, rerolls, hidden properties, weapon groups, damage texts; catalog triggers / rerolls / usage / pack entries); the skill form; the character name apart from the file name (decision 3); the structured training purchases (Q320 closed); weapons / armor / shields / spells taken from the catalog (Q304 narrowed); the Spells tab and the catalog field filters (circle, class); the dice rule (D41: status damage may be rolled; today a fixed per_tick_hp, no roll); the spell database and status dice as future items (ROADMAP).
- Done in package 43: cleanup (D43): the mechanisms reference ARCH/mechanisms.md (24 mechanisms, one template, link check), the rules archive ARCH/rules_archive.md (17 passages moved word for word: D3, retired race change, superseded package notes, merged ac_variants.md, the hidden property texts), 23 mechanism links in RULES / ARCH, CLAUDE.md read table, the 175 "as is" assumptions grouped by topic (not closed); code: a cleanup table (15 rows), three dead functions removed, one reader of the weapon qualification levels; weapon qualification abilities by level (decision 3: 50 a level, text always shown, only in a slot, independent of the magic tabs; old files read compatible). Report: tests/PACKAGE43_REPORT.md.
- Done in package 44: the bulk confirmation (176 "as is" entries to ARCH/questions_archive.md; OPEN_QUESTIONS keeps 11 + new); the derived_view split (model/item_view.py); Q117 base buffs (Item.base_buff, sample Strong); Q286 Heavy swing / Dragon tail 2 ticks + refresh on reuse (Status.refresh_on_reuse); status damage dice (D44, wp/core/dice.py); the skill family sub-skill asked on Add / Buy.
- Done in package 45: owner answers (Q330 Strong out of the catalog, a base buff never worn; Q105 professionalism at most <level> times; Q309 race packs with the priced traits; 14 questions archived); the class catalog (D-C1 / D-C2, RULES/classes.md, ARCH/mechanisms.md#class-catalog): kinds classes + class_abilities, pack kind class_level, choice group warnings (view class), formula variables pool:<id> / professionalism / overload, counter pools, gain_pool / transfer_pool_mana, the Колдун known spells table (double price); Колдун (14 abilities), Волшебник (19), Отступник (43); fuzz found edit_sheet accepting an empty abilities dict (refused now).
- Done in package 46: owner answers on package 45 (Q342 'режь': every ability of a class option is its own entry + one pack per option, 134 class abilities, 27 class option packs, groups count options; Q337 no class skills / proficiency / skill points, the professionalism class-skill check gone (Q346); Q339 tower 2 x (professionalism - 1); Q333 confirmed; 12 questions archived); the catalog search by the Russian / English name (both tabs, with every filter); the types as tabs with their own filters (catalog_filters.json: race + module, class + level range, circle + class, module); the module field (modules.json Classic / Godbound / Ranniag; race entries filled; classes without a module); Q345-Q348.
- Done in package 47: the tower +0 / +4 / +6 (owner correction); the rule sets as data (catalog kind mechanics: Classic default, Godbound any spell / no slots / slot casters on mana, Ranniag brand line / base +3 / end of mission wear / energy; editor-only switch with the warning, nothing converted, RULES/modules.md, mechanisms.md#rule-sets); Klementin built through the commands with numeric tests (Q349-Q357).
- Done in package 48: owner fixes of the built classes (Q354 bug: the familiar +3 is an effect on the chosen skill: Feat.choice / set_ability_choice, Клементин Кулинария +9; Q351: the Ранниаг long rest restores the energy; Q349-Q357 archived; self-review of the 3 classes: Золотая магия reroll, Защита от школы situational save, Изучение магии продвинутое situational -5; Q358-Q360 open); the owner break_check rule in CLAUDE.md; ARCH/class_playbook.md + tools/class_check.py; the summons core (RULES/summons.md, model/summon_types.py, model/summons.py, commands/summon_cmds.py, catalog kind summon_templates with 3 samples, view summons, mechanisms.md#summons) and the UI memo ARCH/summons_ui_memo.md.
- Done in package 49: owner decisions on the built classes (Q358 hate counter without max; Q359 the Отступник familiar = the Волшебник familiar; Q360 Поле защиты deflection = overload while the field mark is on; Q365 the familiar skill counts as specialized and advanced, Клементин Кулинария +9; Q345-Q348, Q361-Q364 archived as is); D-C3: class actives are panel buttons with a live hover (ClassActive, use_active; 35 actives incl. the 25 Отступник secrets); the field mark kinds a / b / c; the tower bonuses = 10 base buff items; Контроль поля; professionalism BY NUMBER (packs Профессионализм <Класс> N, Buy 300 / Add free, warnings not blocks, the Training tab uses the same path); summons rows in the statuses block; the logic audit Wp_claude/tests/AUDIT_49.md (50 rows: 37 OK, 11 fixed, 2 to Q373 / Q374). Report: tests/PACKAGE49_REPORT.md.
- Done in package 50: the owner scenario PLAYER_WALKTHROUGH.md walked through the window (77 steps: 56 work, 5 partly, 16 not; G1-G6 confirmed), the catalog sweep (763 presses: 301 ok, 315 grey with a reason, 144 problems), the sources check of Klementin (35 rows, 12 findings; class data 2 findings), GAPS_50 (blockers first, proposed P51-P54); D-SRC / D-SRC2 in RULES/catalog.md and CLAUDE.md; small fixes: comfort click, empty-table editor Add, taken trainings listed and removable, the mechanics switch grey outside the editor, Russian texts (sizes, skills, tiers, refusals, Sources rows, first-run hint); Q376-Q381.
- Done in package 51: owner answers Q376-Q381 (Q377 discount part still open); character creation in the window (Character > New character, the class card with BAB / saves / caster / class mana by the class record, Sources name the class, the level HP roll button, the choice window for skill / stat choices); cast in the window (Spells tab Cast / Cantrip with the hover numbers of the core, the cantrip charge, Magiya v dospekhah = spell_balance_free); the free professionalism spell; autosave on / off with Save / Do not save / Cancel; the status dice in the window; Klementin migrated (mana 8 = 6 + 2; caster "mage" was no caster type); WALKTHROUGH_51; DESIGN.md; the docs diet (archive/, CLAUDE.md the one start file); report tests/PACKAGE51_REPORT.md.
- Done in package 52: the base and the inventory really work (audit tests/BASE_AUDIT_52.md: 30 stubs / missing controls); new tabs Кукла and База, the Inventory rebuilt (where an item is, Разгрузка 10 L, move_item bag / pouch / base, hands, use, activation, own items, drop), the Class tab trimmed (the class record with sources, professionalism, tower "занято X из Y", own abilities: permanent / on-off / active), item requirements + "Я подхожу под условия" + a named qualification (catalog training, price open Q385), the Training tab name search; Q384-Q388 new
- Done in package 53: spells: the classic spell catalog built by Wp_claude/tools/build_spells.py from the OGL Pathfinder 1e Spells DB (2905 spells, module classic, wp/catalog/data/spells/ folder + SOURCE.md); the Spells tab is the spell list (known / all, circle, school, name search; Cast / Edit / Upgrades on the row; the hover card with the live cost; catalog Buy, Add in the editor mode); the spell record keeps the card (school, levels, casting time, components, range, target, area, duration, save, SR, book) and an own mana cost; a short cast warns cast_short (never refused); Q383 fixed (Magiya v dospekhah removes only the armor extra cost, target spell_armor_penalty_free); Q382 fixed (Mordon +2 to the picked stat, choice stat); Q377, Q382, Q383 closed; Q389-Q392 new. Report: tests/PACKAGE53_REPORT.md.
- Done in package 54: magic: the class level tables (Волшебник / Колдун / Отступник max circle + class mana from the class texts), the Class tab "Магия класса..." (circle progression: class / another class / own table; class mana by the table / by hand "вручную") and "Свой класс..."; the max circle a sheet number and formula variable max_circle (Q366 wired: the school condition warns, 3 x circle numbers, Неостановимое чудовище status, Магический клинок cap, spell above the max circle warns); a cast short of mana / slot is refused (owner decision 2, the package 53 warning reverted); metamagic feats (9 PF1e feats, feats catalog folder core + classic; own ability form; the Метамагия row button with the computed hover); mana casters have no armor failure chance (gear.md change); Buy / Add of a catalog spell asks the circle; spell damage dice per caster levels with a cap (Fireball 5d6 / 10d6); armor_ac formula variable (Бункерная защита cap). Report tests/PACKAGE54_REPORT.md.
- Done in package 55: the qualification field = the level THIS item needs (50 per level; "Квалификация +1" in the Inventory, the hover; the sample entry removed, Q385 closed); every training purchase of RULES/training.md is a catalog training (trainings/core.json, 23 entries, Buy runs the same command: GP07 / Q356); the feat Грамотность (100; Klementin rebuilt, paid once); Q393 changed (a class without a mana table has no class mana: by hand or a chosen mana progression; own class by hand / none); metamagic cost confirmed by tests (Q395); Дождь магии asks the vulnerabilities (круг N + уязвимости); fast healing / regeneration are sheet numbers healed at zero initiative in the order with the lower ОТ (Q398); Q384-Q388, Q393, Q395 closed; Q398-Q401 new. Report: tests/PACKAGE55_REPORT.md.
- Done in package 56: statuses: the status window (Character > "Окно статусов..."; sources Класс / Раса / Заклинания / Квирк / Предмет / by hand / own sources "Союзники" / the status catalog / the spell catalog statuses; apply with rounds typed, timer only, save as source, rounds, end, edit), the status catalog folder (core + the OGL seed of 9 conditions, "семя, автор заполнит"; the owner's rage example), Status kind / escape DC / aftermath (automatic or asked, after the tick / a manual end / a consumable), the spell status block (buff "На себя" for the formula rounds, debuff "Просто таймер", hover, copy), the Class tab on / off of an own ability (one record with the window); Q402-Q411.
- Done in package 57: statuses follow-up: the aftermath x rounds lasted (Status.rounds_lasted, rule own / N rounds / until ended / x lasted, Q404 closed); own status sources in the shared user catalog (Q405 closed, warning on open); the spell status tool build_spell_statuses.py (circles 0-3: buff 325 / debuff 210 / 33 with effects, mark "[авто, проверить]", review list tools/spell_status_review.md, hand-made Mage Armor / Shield / Color Spray kept), 5 OGL condition seeds; spell coverage by class (tools/spell_coverage.py); 287 SRD 3.5 psionic powers (module psionics, discipline = school); Хаос битвы / Облако цераномансии ask the enemy-side number (ask_formula, Q400 closed); the rage example says its numbers are fixed. Report tests/PACKAGE57_REPORT.md.
- Done in package 58: combat and tab details (roadmap P53): the pressure control in combat (set_morale, GP20), "Травма вылечена" (GP21), the short "Добавить предмет" form (GP22), skills Remove and Sources (GP24), reminder notes removable with the source (GP26), the attack list from the views attacks / maneuvers with hover sources (GP27, GP62), the Training tab refresh / names / not_enough_training (GP12b, GP69, GP60), pack warnings in the window (GP30); owner 2026-12-09: a spell status of more than 20 rounds is until ended (RULES/buffs.md). Q420-Q424. Report: tests/PACKAGE58_REPORT.md.
- Done in package 59: Sources and hovers (roadmap P54): hovers of the 9 parameters, the 8 resource rows and the bottom strip (name, value, the RULES line, the breakdown of the Sources rows, wp/app/number_tips.py, GP28); every Sources row names its record and its kind (race ability, class, feat, item, status, training, rule set: wp/model/source_names.py, GP43; the engine pain entries by i18n keys); Finesse named on CMB (GP42); the load Sources name the items with L and place, the unload and the formula (GP41); new Sources numbers base_slots and comfort_max with the base items and the tower part (GP31; Training / Baza / Klass tabs); the combat tab defense line (DR, resistances, percent, SR, next iterative, the stance choice, the state below 0 HP / death, P6); the damage hover names the dice column (Q421 kept); view_contract marks windowless views and unread fields (GP72). Assumptions Q425-Q429. PACKAGE59_REPORT.md.
- Done in package 60: the Russian interface (owner 2026-12-10: only the interface, the spell catalog stays English): owner term docs in RULES/owner_docs (older, terms only); 923 missing ru keys and 735 missing en keys filled (0 / 0 now); the package glossary words (ББМ, БЗМ, ББА, ХП, КД, Рефлекс, Вещмешок, Вын / Лвк, the 22 doll slot names); refusal values shown by their names (wp/i18n/i18n.py shown()); Russian names of the shipped armor, items, doll slots, damage types, sample classes, statuses with the English in name_en; choice words in the catalog tab; enforcement tests (tests/storage/test_i18n_p60.py); wrapping button rows and fitted table columns (wp/ui/flow_layout.py) after the Russian screenshots (tests/ui/test_p60.py). Q430-Q439. PACKAGE60_REPORT.md.

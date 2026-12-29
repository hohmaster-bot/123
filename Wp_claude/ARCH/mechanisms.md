# Engine mechanisms reference (D43, package 43)

ONE place per engine mechanism. Each section has the same template: What | Data | Commands | Views | Numbers | Rules |
Tests | Limits. RULES / ARCH files keep the game-specific numbers and the owner's words and link here for the
mechanism (`mechanisms.md#<section>`; the link check is `tests/storage/test_doc_links.py`). Built from the code and
RULES / ARCH as they are after package 42; nothing here is a new rule. Retired text: `ARCH/rules_archive.md`.

Common to every mechanism (not repeated below): the UI changes the character only by `Session.dispatch` commands
(D5, D25: journal, undo, topics); base values are stored, derived values are computed on read (D6); every rule
number is in `wp/rules_data/constants.json` read by `rd.ref / rd.const` (D23) and is also an effect target
`const:<id>` (see [Rule constants as targets](#rule-constants-as-targets)); every refusal is a `CommandError` with a
reason id (text in `wp/i18n/*.json`); a view never raises on a broken formula (it counts 0).

Sections: [AC ladder](#ac-ladder) | [AC cells and variants](#ac-cells-and-variants) |
[Effects and targets](#effects-and-targets) | [Rule constants as targets](#rule-constants-as-targets) |
[Conditions](#conditions) | [Situational bonuses](#situational-bonuses) | [Rule switches](#rule-switches) |
[Sources of a number](#sources-of-a-number) | [Item activation tabs](#item-activation-tabs) |
[Qualification abilities](#qualification-abilities) | [Charges usage and recharge](#charges-usage-and-recharge) |
[Statuses and ticks](#statuses-and-ticks) | [Triggers and reminders](#triggers-and-reminders) | [Actives](#actives) |
[Held by](#held-by) |
[Catalog kinds sources Buy Add packs](#catalog-kinds-sources-buy-add-packs) |
[Training purchases](#training-purchases) | [Pools](#pools) | [Resources from sources](#resources-from-sources) | [Rerolls](#rerolls) |
[Comfort per fight](#comfort-per-fight) | [Generic form engine](#generic-form-engine) | [Rest](#rest) |
[Injuries and pain](#injuries-and-pain) | [Notes](#notes) | [Layout and themes data](#layout-and-themes-data) |
[Class catalog](#class-catalog) | [Rule sets](#rule-sets) | [Summons](#summons) |
[Containers and requirements](#containers-and-requirements) | [Item places](#item-places)

## AC ladder
- What: which AC layer an attack roll landed in. base = 10 + every negative part; then the layers in a fixed order
  (size, dodge, insight, morale, competence, luck, circumstance, deflection, shield, armor incl. parry, flat, natural);
  a layer covers the rolls from base + earlier layers to base + itself - 1; a zero layer is skipped; roll < base =
  "position", roll == AC = "exact", roll > AC = "hit". The layer TYPE carries the owner text.
- Data: `wp/catalog/data/defense_layers.json` (owner texts per layer type); layer parts from the typed bonuses.
- Commands: none (read only).
- Views: `defense` (`ladders` per cell: the parts of the melee and of the parry number, `touch_parts`; package 81),
  `sources` number `ac:<cell>`. The window: the hover of a side (`wp/app/ladder_text.py`, `ac_layers.hover_ranges`).
- Numbers: constants group `ac` and `ac.vulnerability_margin`; layer order in `wp/core/ac_layers.py`.
- Code: `wp/core/ac_layers.py`, `wp/core/ac.py` (`layer_parts`), `wp/model/defense_view.py`.
- Rules: RULES/defense_layers.md (texts, examples), RULES/defense.md "Typed bonus pools".
- Tests: core/test_ac_layers, core/test_ac, model/test_pkg4, test_pkg5, test_pkg24.
- Limits: nothing is rolled (the player types the roll); "exact" is a hint, never a maneuver by itself.

## AC cells and variants
- What: AC per 3x3 cell around the character; each cell gives a list of variants (melee, melee_parry, ranged, and
  "<id>_dex" with a cancel chance in Dex-loss cells). Shields cover the cells of their type (left hand; the right hand
  mirrors 1<->3, 4<->6, 7<->9); two shields: the larger value per cell. The old modes (front, flank, flat-footed,
  touch, parry) are preset cells.
- Data: `wp/rules_data/ac_zones.json` (cells, presets, mirror, variants); constants group `ac_zones` and
  `hands.default_shield_side`; `Effect.cells` scopes any AC bonus or the parry layer to cells.
- Commands: `set_rule_setting` / `reset_rule_setting` (per character); effects via the effect editor.
- Views: `defense` (cells, variants, settings), display hints from app settings `ac_cell_primary / secondary / slash`.
- Numbers: constants group `ac_zones` (parry_cells, dex_loss_cells, shield_cells by type, ranged_ignores_parry,
  ranged_keeps_shield, dex_loss_chance_pct); effect targets parry_cells / shield_cells / dex_loss_cells (value sign =
  add / remove; removals win), dex_loss_chance_pct.
- Code: `wp/core/ac_zones.py` (ZoneRules, cell_variants), `wp/model/ac_zones_view.py` (rules from the character,
  held shields with sides, parry per cell, display hints), `wp/model/hands.py`; `core/ac.layer_parts(..., cell)`:
  cell-scoped bonuses count only in their cell; the old modes use their preset cell (front / parry / touch 2, flank 6,
  flat-footed 8). The defense view takes the modes FROM the cells (`ac_zones_view.modes`, package 27): flank = the
  cell of the side without a shield (6, or 4 when every held shield is in the right hand).
- Rules: RULES/ac_zones.md (cells, owner values), Wp_claude/archive/ac_variants.md, ARCH/doll_hands.md.
- Tests: model/test_ac_zones, test_pkg24, test_pkg35a.
- Limits: the cancel chance is shown, never rolled (D41). Q163 (removals win).

## Effects and targets
- What: ONE effect system for every carrier (D14): race / class ability (feat), feat, item (acting tab), status,
  injury, quirk (not burned), template, training taken, manual source row. An Effect = target, value (number or
  formula), bonus type, optional condition, optional situational text, optional cells / scope, note. Stacking: same
  bonus type -> the larger wins, untyped / dodge / flat add (`bonuses.stack`); block_bonus effects remove a type.
- Data: `wp/core/effects.py` (Effect, Status), `wp/catalog/data/sheet_targets.json` (every sheet number has a target;
  ids ending in ":" take an id: stat:, skill:, pool:, move:, resist:, reminder:, switch:, const:);
  roll targets in `wp/core/bonuses.py`.
- Commands: `effect_add`, `effect_change`, `effect_remove` (character carriers, D37); `catalog_edit_entry` (catalog
  entries); carriers themselves by their own commands (add_feat, equip_item, add_status ...).
- Views: `effect_targets` (the searchable target list), `sources`, `sheet`, every number view.
- Numbers: the values live in the carriers' data (catalog JSON / the character file); formulas over the real sheet
  numbers (`wp/model/formula_vars.py`: one pass, a cycle reads 0 and is warned, decision 12).
- Code: `wp/core/effects.py`, `wp/core/bonuses.py`, `wp/core/formula.py`, `wp/model/sheet_targets.py`,
  `wp/model/derived_view.py` (`item_effects`, `feat_bonuses`, `effect_bonuses`), `wp/model/blocks.py`,
  `wp/model/effect_form.py` (the editor form), `wp/ui/effect_dialog.py`.
- Rules: RULES/buffs.md (what an effect can change, durations, formulas, stacking flags, block effects, effect targets
  of every sheet number), RULES/defense.md "Typed bonus pools", RULES/index.md "Cross-cutting".
- Tests: core/test_effects, core/test_bonuses, model/test_pkg14, test_pkg16a, test_pkg36b, test_pkg38a.
- Limits: morale and pain are roll bonuses, never sheet-target values; a stat:<id> effect reads the STORED scores
  (no loops, Q118). Package 45: formulas also read overload, professionalism (the purchases count) and pool:<id>
  (the current of a pool), e.g. Otstupnik SR 10 + pool:unstable, Volshebnik luck AC min(overload, level).
  Package 48 (chosen target, Q354 was a bug): a catalog ability with `choice: "skill"` asks the player a target
  (Feat.choice_kind; the pick Feat.choice, command `set_ability_choice`); its effects name it with the placeholder
  `skill:@choice`, put together on read (`wp/model/ability_choice.py`: derived_view.feat_bonuses, blocks,
  sheet_targets); nothing chosen = the placeholder effects count for nothing and the class view warns
  choice_needed. Example: Kompetenciya famil'yara 3 + level / 3 circumstance on the chosen skill. Package 49 (owner
  Q365): the entry field `choice_tier` ("specialized") makes the chosen skill COUNT as that tier on read
  (`ability_choice.skills`: the roll, the free ranks up to the level, the tier prices, the skills view; the stored
  tier is never written).

- Package 96R (queue task 40): the targets `size_step`, `weapon_die_step` (Effect.scope), `natural_armor_enhancement`, `natural_armor_bonus` (Q710); a switch `strike.flat_by` = the number by the grip (queue task 60), `strike.confirm`, `triple_names`, `turn_actions` and the targets `shield_bonus`, `cmd_shield:`, `crit`, `crit_double:`, `base_dice_damage`, `base_dice_confirm`, `heal_taken` (queue task 65, `wp/model/feat_marks.py`); `temp_hp` with dice
  (value text "1d10 + level" or {"dice", "plus", "max_plus"} in the data -> Effect.dice + a formula: `core/dice.split`, `catalog/item_fields.effect`).
  Code: `model/size_view.py`, `core/weapon_dice.py`, `core/temp_hp.py`, `commands/status_temp.py`. Rules: combat.md "Size and speed", "The size
  and the dice", resources.md "HP and temp HP", defense_layers.md, spells.md "The statuses of the spells". Tests: test_p96r_*.

## Rule constants as targets
- What: every numeric constant of constants.json is the effect target `const:<id>`: an effect adds its value
  (several add up) or, with the note "replace", replaces it (the last replacing source wins; the adds come on top).
  A per-character override (`rules_settings.constants`) is the base; effects come on top.
- Data: `wp/rules_data/constants.json` (id, value, limits, group), `Character.rules_settings.constants`.
- Commands: `set_rule_setting`, `reset_rule_setting`, `reset_settings_group`; effects via `effect_add`.
- Views: `settings` (rule constants), `effect_targets`, `sources` (const rows and warnings for unknown ids).
- Numbers: constants.json only (a test forbids rule literals in code: tests/test_rule_literals.py).
- Code: `wp/rules_data/rules.py` (ref / const / default / using), `wp/model/const_effects.py` (installed as
  rules.EFFECTS), `wp/app/rule_constants.py`.
- Rules: RULES/buffs.md "Rule constants as targets", ARCH/constants.md (D23, D36).
- Tests: model/test_pkg37a, test_pkg38c, ui/test_p38c, test_rule_literals.
- Limits: values are numbers or formulas over the level only; a conditioned or situational effect does not count on a
  constant (a constant has no context). The UI must read inside `with rd.using(ch):`.

## Conditions
- What: an effect counts only while its condition holds: automatic `cond:<id>` (hp_full, bp_full, in_combat,
  pressure_eq / ge / le:N, pain_ge:N, charges_left:<kind>:<id>, status_tag:<tag>) or `manual:<text>` (a checkbox).
- Data: `Effect.condition`; `Character.manual_conditions` (the ticked manual texts).
- Commands: `set_manual_condition`.
- Views: `situational` (conditions per number), `sources` (condition and "holds now").
- Numbers: the N inside the condition id (data of the carrier).
- Code: `wp/model/formula_vars.py` (Context, conditions), `wp/model/situational.py` (`conditions`).
- Rules: RULES/buffs.md "Formulas over sheet numbers, conditions, situational" and "Condition".
- Tests: model/test_pkg36b, test_races36.
- Limits: a condition is checked on read; no event is raised when it changes.

## Situational bonuses
- What: an effect with a situational text ("+2 vs magic") is NEVER in a total: hovering the number lists it, a star
  marks the cell, the Sources dialog shows a "situational" row.
- Data: `Effect.situational` (text) on any carrier.
- Commands: as effects (`effect_add` / `effect_change`).
- Views: `situational` (by number), `sources`.
- Numbers: the value of the effect (shown, never added).
- Code: `wp/model/situational.py` (`targets_of`, `by_number`).
- Rules: RULES/buffs.md "Formulas over sheet numbers, conditions, situational".
- Tests: model/test_pkg36b, test_pkg38a, test_pkg38c, ui/test_p36b, ui/test_p38c.
- Limits: none known.

## Rule switches
- What: declared switches read through ONE function `switches.value(ch, sid)`: a choice switch is set by an effect
  `switch:<id>` whose note is the value (the last active one wins, else the default); a target switch is the stacked
  number of its sheet target (heal_percent, exp_percent, pain_reduction, natural_regen_percent, pain_cap); an action
  switch is a trigger action.
- Data: `wp/rules_data/switches.json` (id, kind, allowed, default).
- Commands: none of its own (effects).
- Views: `sheet` (switches), `sources`.
- Numbers: switches.json defaults; `percent(n, pct) = floor(n * (100 + pct) / 100)`, never below 0.
- Code: `wp/model/switches.py`.
- Rules: RULES/resources.md "Rule switches", "Rule switches of races and abilities".
- Tests: model/test_pkg36b.
- Limits: none known.

## Sources of a number
- What: every derived sheet number lists its rows (rule / stored / effect / manual; on; counted; the RULES file of a
  derived row) and the REAL total (never stored; the counted rows add up to it). Manual rows are flat effects on the
  number's target; a derived row is corrected by a manual row, never written.
- Data: `Character.source_rows` (SourceRow), `wp/model/source_row.py` (TARGETS).
- Commands: `source_add`, `source_edit`, `source_toggle`, `source_remove` (editor mode only, refusal
  editor_mode_needed).
- Views: `sources` (param number: NUMBERS, pool:<id>, ac:<cell>; read-only: skill:<name>, sheet:<id> = the numbers only
  the character sheet shows, `wp/model/sheet_sources.py`, package 66).
- Numbers: none of its own (reads the same functions as every view).
- Code: `wp/model/sources.py`, `wp/ui/sources_dialog.py`.
- Rules: D34; ARCH/surfaces.md "Classic window shell".
- Tests: model/test_pkg34, test_pkg35a, test_pkg35b, test_pkg37a, ui/test_screen34.
- Limits: mana max is never a typed number (Q224 closed).

## Item activation tabs
- What: an item has two effect tabs, "not activated" (`effects_off`) and "activated" (`effects_on`); exactly ONE acts
  (D17), nothing at HP 0. Item effects count while the item is worn (`equipped`) or held (`in_hands`); at the base
  only a base buff (`Item.base_buff`, package 44 Q117) gives its acting tab. A weapon's attack / damage effects go to
  its attack records, not to every roll.
- Data: `Item.effects_off`, `Item.effects_on`, `Item.activated`, `Item.active_until`, `Item.base_buff`.
- Commands: `activate_item`, `deactivate_item`, `equip_item`, `unequip_item`, `equip_to_slot`, `equip_hands` ...
- Views: `items`, `attacks`, `sources`.
- Numbers: constants group `items` (enchant hardness, masterwork).
- Code: `wp/model/items.py` (`tab`, `works`), `wp/model/item_view.py` (`item_effects`; split from derived_view in
  package 44), `wp/model/sheet_numbers.py` (`at_base`, `base_buffs`), `wp/model/attack_view.py`.
- Rules: RULES/gear.md "Enabled / disabled (activation)", "Item HP".
- Tests: model/test_pkg6, test_pkg8, test_pkg9, test_pkg14, test_attack, test_pkg44a.
- Limits: an additive item repeats its base effects in the activated tab (no mode flag).

## Qualification abilities
- What: (package 43 P4, owner decision 3) "способность квалификации" / "qualification ability": an item may hold
  abilities with a LEVEL; a level acts when the item's qualification of that level is bought for THIS item (50
  training per level). The text is always shown; an ability that does not act is marked inactive (the UI says
  "нужна квалификация N", or "не в слоте" when the level is bought but the item is not worn or held). It acts only
  while the item is in a slot (worn or held; not at the base, not in the bag), on top of the acting tab and
  independently of the activation (D17 tabs never switch it); nothing at item HP 0 (like every item effect).
- Data: `Item.qualification_abilities` (QualificationAbility: aid, text, effects, level), `Item.qualification_n` (the
  "Qualification N" of the card), `Item.qualification_bought` (the level bought step by step), `Item.qualified`
  (package 15: bought at once = level N). Level = max(bought, N if qualified); top = max(N, the highest ability
  level).
- Commands: `buy_item_qualification(iid, to_level)` (0 = the top at once), `add_qualification_ability(iid, text,
  effects, ability_level)`, `remove_qualification_ability(iid, aid)`, the item form table `qualification_abilities`
  (text, level).
- Views: `items` (ItemView.qualification = (id, text, active, level), qualification_level, qualification_top); the
  Inventory tab hover (tab_logic.qualification_lines), the Training tab rows (id, name, top, level; buys the next level).
- Numbers: constant `training.qualification_step` (50 per level).
- Code: `wp/model/items.py` (`worn`, `qualification_level`, `top_level`, `ability_active`, `qualification_effects`,
  `qualification_view`, `tab`), `wp/model/class_types.py`, `wp/commands/item_cmds.py`, `wp/commands/training_cmds.py`,
  `wp/storage/character_io.py`, `wp/ui/tab_logic.py`, `wp/ui/tab_pages2.py`, `wp/ui/tab_training.py`.
- Rules: RULES/gear.md "Qualification", RULES/training.md "Qualification", "Purchase and progression commands".
- Tests: model/test_pkg43d, ui/test_p43d, model/test_pkg25 (D), test_pkg15, test_pkg33, test_pkg42a.
- Limits: Q329 (50 per level step, "in a slot" = worn or held, the top level, the UI lines).
- Package 55 (Q385): Item.qualification_n = the level THIS item needs (gear_view.requirement_marks: fewer bought = the mark and the warning); gear_data.qualification_offer (level, top, need, the dry-run price of buy_item_qualification); the Inventory button "qualify" (to level + 1) and the hover lines (gear_logic.hover_lines). The named qualification (needs_qualification) and its sample catalog entry are gone.

## Charges usage and recharge
- What: anything usable (item, feat, attack record, maneuver, status) may have charges and a cooldown; spending is
  refused at 0 or while the cooldown runs; the tick lowers every cooldown by 1; rests and the combat events restore
  charges by their recharge rule (short_rest, long_rest, combat_start, combat_end, manual; a long rest also restores
  "short_rest" ones).
- Data: `Usage` (charges_max, charges_current, recharge, cooldown_rounds, cooldown_current) on items / feats / attack
  records / maneuvers; a status uses its `charges` Pool + cooldown fields; catalog entries `usage` (one record).
- Commands: `spend_charge`, `set_charges`, `restore_charges`, `use_consumable`.
- Views: `items`, `combat`, `statuses`, `attacks`, `maneuvers` (charges left).
- Numbers: in the carrier data.
- Code: `wp/model/usage.py`, `wp/commands/usage_cmds.py`, `wp/core/rest.py` (status charges).
- Rules: RULES/gear.md "Charges and cooldown", "Consumables"; RULES/buffs.md "Charges and activation".
- Tests: model/test_pkg14, test_pkg17, test_pkg25, test_pkg38b, test_pkg41b, test_races37.
- Limits: Q96 (a long rest also restores short_rest charges).

## Statuses and ticks
- What: status = buff = debuff; ACTIVE or not (no pause); duration N ticks / until end of combat / infinite /
  instant; per-tick HP change (DoT < 0, heal > 0); one-shot part on activation; charges; flags (refresh_on_reuse,
  package 44: used again while active -> the full duration again, no stack). The tick
  (zero-initiative phase): active statuses lose 1 duration (expired -> inactive, the entry stays), balance regen and
  the damage items in the order most favourable for the player, then the per-tick heals; overload -1; cooldowns -1;
  per-round costs; triggers of zero_initiative. Negative HP states (dying / resting / stabilized) are statuses set by
  hand.
- Data: `Status` (wp/core/effects.py), `Character.statuses`; catalog kind `statuses`.
- Commands: `add_status`, `activate_status`, `set_status_duration`, `remove_status`, `delete_status`,
  `set_status_hidden`, `set_status_favorite`, `tick`, `start_combat`, `end_combat`, `end_cycle`.
- Views: `statuses`, `combat`, `resources`.
- Numbers: constants groups `tick`, `dying`; `per_tick_hp` and `per_tick_dice` (package 44) in the status data.
- Code: `wp/core/effects.py`, `wp/core/tick.py`, `wp/core/dice.py` (the one random source), `wp/core/statuses.py`,
  `wp/commands/combat_cmds.py`,
  `wp/model/container_view.py`, `wp/model/restores.py` (restore by effect).
- Rules: RULES/buffs.md "Duration kinds", "Status container", "Per-round cost", "Action and restore blocks";
  RULES/resources.md "Zero initiative phase", "Pain" (negative HP states); RULES/combat.md "Dice: who rolls".
- Tests: core/test_effects, core/test_tick, core/test_statuses, model/test_pkg11, test_pkg13, test_pkg14,
  test_pkg22, test_cap_cycle.
- Limits: only the status damage dice are rolled (D41, package 44 decision 4; tests through dice.using with a fake
  roller: model/test_pkg44b); item / attack dice stay text. Q150 (the order).
- Package 55 (owner, Q398): TickState.fast_healing / regeneration (sheet numbers, bridge.to_tick, effect targets fast_healing / regeneration); tick._heals_after (A) and _heals_first (B: the dying / resting loss only if HP < 0 after the heal) are both computed; _order_key (ОТ, pain, -balance, -HP) picks; a tie keeps (A); TickReport.heal_first.
- Package 56 (owner 2026-12-08, the status window): Status.kind (buff / debuff / timer: a timer gives no bonus), escape_dc (text), aftermath + aftermath_ask, own_source (the player's own source); one_shot of a catalog status (convert.one_shots). The aftermath: wp/model/aftermath.py, run by commands/base.dispatch for every command (a status active before and inactive after: automatic = combat_cmds._start, asked = a TriggerNote add_status, text status.aftermath_note); Item.aftermath / aftermath_ask (use_consumable). Commands: apply_status (a catalog entry, rounds typed, timer), spell_status (Spell.status_block: SpellStatus name, text, kind, rounds formula, escape_dc, status catalog id), set_status_group (status_cmds.py). The status catalog is a folder (statuses/core.json + classic.json: the OGL seed). Window: wp/app/status_window.py (sources, rows, actions), wp/ui/status_window.py (PageWindow page statuses), wp/ui/spell_status_ui.py (the Spells tab menu, hover, copy), tab_class toggle / status_edit, form statuses_own. Tests: model/test_pkg56a, ui/test_p56; breaks/pkg56.py.
- Package 57 (owner 2026-12-09): Status.rounds_lasted (counted by effects.tick_duration for every active status, reset on activation), aftermath_rule / aftermath_n (own / rounds / until_ended / lasted; constant tick.aftermath_lasted_factor = 2; model/aftermath.rounds_of; 0 rounds -> no aftermath, Q412); own sources in the user catalog of statuses (field own_source; status_window.save_as_source, catalog_groups, missing_notes on session open; convert.entry_from_status); the spell status tool Wp_claude/tools/build_spell_statuses.py (statuses/spells_auto.json, made auto / hand); psionic powers spells/psionic.json (module psionics); ClassActive.ask_formula (actives.asked_total, the variable asked). Tests: model/test_pkg57a, test_pkg57b, test_pkg57c, app/test_p57; breaks/pkg57.py.
- Package 72 (owner 2026-12-17; RULES/buffs.md "Filters and colours", "How a status starts", "When a status ends"): the KIND of a status: `wp/model/status_kinds.py` kind_of (the source ref, else the catalog word Status.source_kind, else own). The END: effects.PICKED_ENDS (infinite, end_of_combat, short_rest, long_rest) + ticks; effects.end_at(statuses, duration) is called by end_combat and by both rests (resource_cmds); apply_status / spell_status take `end`; edit_entry of duration / full_ticks restarts a running one (edit_cmds._status_end). One field: `wp/app/status_end.py` (text <-> duration + full_ticks), `wp/ui/end_field.py` (EndField, ask_end), used by the forms, the status window, "+ Статус". The START: `wp/app/spell_self.py` (statuses of a catalog spell on the character; on_cast = the buffs; quick_steps for a quick button), `wp/model/spell_blocks.py` (the block of a known spell, else of the catalog spell of its name), tab_spells.start_statuses (its own undo step). The block: `wp/app/status_list.py` (items, filters, hover), `wp/ui/status_list.py` (StatusBox, StatusesBlock), `wp/app/status_add.py` + `wp/ui/status_add.py` (the dialog). Colours: theme tokens status_<kind>, signs in theme_schema marks. Tests: model/test_pkg72a, ui/test_p72; breaks/pkg72.py. Limits: Q497-Q500, Q502.

## Hits and one-time changes
- What: (package 73) a hit made of parts (one balance loss, one overflow, one pain, one journal line, one undo) and a one-time
  change of any counter of the sheet, up or down, from any source.
- Data: the rows of a hit are tuples (number, tag, ...), a tag = a damage type or "str:damage|drain|other";
  `OneShot` (wp/core/effects.py: resource, amount, dice) in `Status.one_shot` and `Item.on_use`; trigger actions
  change_resource, change_typed, add_injury_points (wp/rules_data/triggers.json); `Item.damage_parts` (`SpellDamage`).
- Commands: `take_hit(rows, skip, note)`, `take_damage` (its one-row case), `use_consumable`, `activate_status`, `apply_status`,
  `run_trigger_action(nid, typed)`. Their result carries "changes": {target: the real change} for the journal.
- Views: `attacks` (types, parts), `statuses` (triggers: the notes that wait for a number), `effect_targets` (damage_part:<type>).
- Numbers: balance.per_ability_damage, balance.per_ability_drain (constants.json); the amounts inside the data of the sources.
- The order of a hit: hit_parts.parse -> reduced (one reduction per row, defense_view.best_flat) -> core/damage.land (HP, then
  balance for HP and stats together, overflow, pain) -> the stat rows. The window runs the same command dry (hit_data.offer).
- The typed number: a row with dice leaves a TriggerNote (tid one_time, action change_typed); Session asks the window
  (typed_ask.ask -> session.ask_typed) before the undo step is closed; no answer = the note stays among the reminders.
- Code: `wp/model/hit_parts.py`, `wp/commands/hit_cmds.py`, `wp/app/hit_data.py`, `wp/ui/damage_window.py`;
  `wp/commands/changes.py`, `wp/app/change_text.py`, `wp/app/typed_ask.py`, `wp/app/form_enums.py` (the choice lists of the forms);
  the damage parts of an attack: `wp/model/damage_parts.py` (effect target damage_part:<type>), `wp/app/attack_rows.py`,
  `wp/ui/attack_list.py`; "1d6+2" as the value of an effect: `wp/model/effect_form.py`.
- Rules: RULES/resources.md "A hit from parts", RULES/buffs.md "One-time changes", RULES/weapons.md "Damage parts".
- DR and its bypass (package 74): `defense_view.dr_for(ch, types)` = the DR of one part without the entries its type goes
  through (bypass_types(note)); `dr_fates` = what became of every entry, shown by `hit_data`. HP by hand:
  `resources_block.apply_edit(as_hit)`: a loss = take_hit of one untyped row, else adjust_value / set_value.
- Tests: model/test_pkg73a, test_pkg73b, test_pkg73c, test_pkg74c, ui/test_p73, test_p73b, test_p74b, test_p74c;
  breaks/pkg73.py, pkg74.py.
- Limits: a bypass text with several types lets each named one through (Q510, closed).

## Triggers and reminders
- What: a carrier (feat / race ability, item, active status, quirk not burned, injury) may hold triggers on an event
  (cycle_end, combat_start, combat_end, zero_initiative, level_up, short_rest, long_rest, hp_below_one) or manual (a
  button). A fired trigger never acts by itself: it becomes a TriggerNote (text + optional action button + handled
  mark). Standing reminders: an effect `reminder:<key>` makes the text `reminder.<key>` stand while the sum of the
  active ones is above 0 (a buy-out adds -1).
- Data: `Trigger`, `TriggerNote` (wp/core/triggers.py), `Character.trigger_notes`; the event / action vocabulary and
  the run_command allowlist: `wp/rules_data/triggers.json`; the event of a command: `trigger_view.EVENT_OF`.
- Commands: `fire_trigger`, `run_trigger_action`, `set_trigger_handled`; trigger rows via `edit_entry` (checked
  against the vocabulary: unknown_event / unknown_action / command_not_allowed).
- Views: `statuses` ("reminders", "triggers", "manual_conditions", "not_backed"), `effect_targets` (reminder:<key>).
- Numbers: the amounts inside the trigger data.
- Code: `wp/core/triggers.py`, `wp/model/trigger_view.py`, `wp/commands/trigger_cmds.py`,
  `wp/model/effect_reminders.py`.
- Rules: RULES/buffs.md "Triggers", "Reminders from effects".
- Tests: model/test_pkg36b, test_pkg38a, test_races36, test_races37, test_pkg42a.
- Limits: no "end of session" event (Q122, narrative).

## Actives
- What: (package 49, owner D-C3) an ACTIVE of a class ability is a panel button; a buff an option gives is a standard
  status (never an active). Pressing it (`use_active`) does only what its data says, in this order, as one command:
  spend one charge of an ability usage ("feat:<id>", refused at 0 / on cooldown), switch a status off (an id or
  "tag:<tag>": "tag:field_mark" = every school mark), set the overload, drop the field marks at overload 0, switch a
  status on for its own duration. The hover shows the live numbers the active names (ability numbers), the charges
  left of what it spends and the refusal of a dry run. Field mark kinds (the Volshebnik texts): (a) continuous while
  the mark is on (effect condition `status_tag:field_mark`, e.g. Pole zashchity) or while the overload lasts, with
  the cap the text names; (b) one-shot: a button drops the mark (+ the ability's own status with the duration the
  text names); (c) per-time limits as charges (usage / pools). Every school mark status has the tag field_mark and is
  switched off when the overload is 0 (the tick, an active).
- Data: `ClassActive` (wp/model/class_types.py: aid, name, text, spend, drop_status, set_overload, add_status,
  hover), `Feat.actives` (catalog entry field `actives` of class_abilities); status `tags` of ability statuses.
- Commands: `use_active`.
- Views: `statuses` ("actives": (feat id, active id, name, text, hover {numbers, charges, refused})).
- Numbers: in the active data (the overload value) and the ability numbers.
- Code: `wp/model/actives.py` (rows, hover, drop_marks), `wp/commands/active_cmds.py`, `wp/model/races.py`
  (`_actives`), `wp/commands/combat_cmds.py` (tick -> drop_marks).
- Rules: RULES/classes.md "Owner decisions [OWNER 2026-12-07, package 49]" (D-C3, field mark, Kontrol' polya).
- Tests: model/test_pkg49a (kinds a / b / c, Kontrol' polya, the hover), test_pkg49b (hover).
- Limits: the buttons are on the reminders panel (wp/ui/status_blocks.py, hover = the live numbers); the conditions the texts name
  (the overload at least twice the max circle, "the first round") are the player's (Q366, owner: the GM polices).
- Package 55 (Дождь магии): ClassActive.ask / ask_adds: the button asks a number (window.ask_int, default 0; quiet tests: answer_int); use_active(asked=N) reports info["asked"] = (base, N, base + N), base = the hover number (asked_base); a negative number is refused out_of_range. The hover numbers read class_view.formula_value (max_circle).

## Held by
- What: an ability (feat), a status, a quirk or a training may be held by another ability, an item, a quirk, a
  status or a text holder (a manual kept / lost checkbox). When the holder is gone, the dependent gets a "not backed"
  mark and a reminder; nothing is removed or switched off. Shown both ways (holder lists what it holds).
- Data: `held_by` (ref "<kind>:<id>" or a text), `held_kept` on the dependent records.
- Commands: `set_held_by`, `set_held_kept`.
- Views: `links`, `statuses` (not_backed), the Feats tab nesting, hover.
- Numbers: none.
- Code: `wp/model/links.py`, `wp/commands/trigger_cmds.py`.
- Rules: RULES/buffs.md "Held by", "Rule constants as targets, links shown both ways".
- Tests: model/test_pkg36b, test_pkg37a, test_pkg38a, test_pkg39c, ui/test_p37a.
- Limits: none known.

## Catalog kinds sources Buy Add packs
- What: one JSON file per kind (or one file per module for packs / race_abilities / trainings) with two layers
  (shipped read-only, user overrides and tombstones); the SOURCE label of an entry is its file; two filters (source,
  type) plus field filters; package 46: a search by the Russian / English name (case-insensitive part, both tabs, with
  every filter), the types as tabs (All first) each with its own filters from data (choice or a from - to range), the
  optional common field module (the module list; an entry without one is not found by a module choice); Buy pays the price and checks the conditions, Add is free (only impossible records are
  refused); a pack (kind packs) lists "<kind>:<id>" entries and is taken whole (Buy = sum of priced entries); what is
  taken is a snapshot with source `catalog:<id>` or `race:<id>`. A skill family entry (`param`) asks the sub-skill
  name on Add and Buy (package 44 P4: ui_data.needs_sub; the parameter `sub` of catalog_add / catalog_buy; refused
  without a name; several sub-skills of one family allowed).
- Data: `wp/catalog/data/<kind>.json`, `packs/`, `race_abilities/`, `trainings/`; `catalog_schemas.json` (fields of
  each kind: name, type, required, allowed values; module is a common field (package 46); "take" kinds and price
  fields); `catalog_filters.json` (the filters of each tab, package 46 P3), `modules.json` (the module list, P4); user
  files in the
  data folder `catalogs/<kind>.json` and `catalogs/<kind>__<name>.json`. File format {"kind", "format": 1, "title",
  "counter", "retired", "meta", "source", "entries"}; an entry: a stable id made by the program from the name (a
  number from the counter on a collision; a deleted id goes to "retired", never given again), name, sample, the
  fields of its kind; unknown entry fields are kept and never interpreted, unknown top-level fields dropped on load;
  a user entry with the same id overrides, a tombstone hides a shipped entry, reset drops either; the shipped folder
  is never written; saving is atomic (temp file + replace).
- Commands: `catalog_buy`, `catalog_add`, `pack_buy`, `pack_add`, `set_race_name`, `remove_taken`; catalog edits
  `catalog_add_entry`, `catalog_edit_entry`, `catalog_rename_entry`, `catalog_remove_entry`,
  `catalog_duplicate_entry`, `catalog_reset_entry`, `catalog_import_entry`, `catalog_create` (Session.catalog_command).
- Views: `catalogs` (params source, kind, text), `race`, ui_data.catalog_index / catalog_offer / catalog_entry.
- Numbers: prices in the entries (formulas allowed); the price rules of a kind in catalog_schemas.json "take".
- Code: `wp/catalog/store.py`, `catalog_index.py`, `catalog_filters.py`, `catalog_cmds.py`, `packs.py`, `race_catalog.py`, `convert.py`,
  `wp/commands/catalog_take_cmds.py`, `wp/commands/pack_cmds.py`, `wp/app/catalog_files.py`, `wp/ui/tab_catalogs.py`.
- Rules: RULES/catalog.md (files, sources, Buy and Add, single entries, packs, remove, player files, editing, taking
  weapons / armor / spells), RULES/races.md.
- Tests: storage/test_catalogs, model/test_pkg39b, test_pkg39c, test_pkg40b .. test_pkg40e, test_pkg42d, test_pkg42e,
  test_pkg46b, test_pkg47a, ui/test_p40c, ui/test_p46, ui/test_p47.
- Limits: weapon groups (package 78): Add puts the group on the sheet at level 0; the training is wp/commands/mastery_cmds.py +
  training_cmds (RULES/weapons.md "Training any group"). Classes: see [Class catalog](#class-catalog). A skill family needs
  a sub-skill name (Q304).

## Training purchases
- What: every purchase that spends training points (source training; race / class / loot / quirk / template never
  pay) is a command; the UI buttons are data and greyed by a dry run (price or refusal on hover); structured
  purchases (professionalism, spells, upgrades, maneuver, comfort exchange, OT by comfort, attention conversions) go
  through the generic form engine; catalog trainings (kind trainings) are bought by units with a snapshot.
- Data: `wp/app/data/purchases.json` (buttons, "structured", "deltas"); catalog kind trainings; `TrainingTaken`.
- Commands: `buy_ability`, `buy_skill_rank`, `buy_hp`, `buy_weapon_grade`, `buy_base_slot`, `buy_shield_grade`,
  `buy_armor_grade`, `buy_language`, `buy_combat_basics`, `buy_maneuver`, `buy_item_qualification`, `buy_training`,
  `buy_professionalism`, `learn_spell`, `buy_spell_upgrade`, `exchange_comfort`, `remove_ot_comfort`,
  `attention_to_training`, `attention_to_base_points`, `convert_attention` ...
- Views: `training`, `trainings`.
- Numbers: constants group `training` (37), `proficiency`, `weapons`, `attention`.
- Code: `wp/core/training.py`, `wp/commands/training_cmds.py`, `progression_cmds.py`, `catalog_training_cmds.py`,
  `spell_cmds.py`, `wp/model/trainings.py`, `wp/app/purchases.py`, `wp/app/purchase_forms.py`,
  `wp/ui/tab_training.py`, `wp/ui/purchase_dialog.py`.
- Rules: RULES/training.md, RULES/weapons.md "Cost of +1 grade", RULES/skills.md "Training cost",
  RULES/progression.md.
- Tests: core/test_training, model/test_pkg15, test_pkg37a, test_pkg41e, test_pkg42c.
- Package 51 (owner Q377): `learn_spell(source="professionalism")` costs 0, one per professionalism purchase
  (`spell_cmds.prof_spells_left`), none left -> learned with the warning prof_spell_none_left (shown by the purchase
  dialog); the learn-spell dialog has the field source (training / professionalism).
- Limits: no refund of a training; Q320 closed, Q323.
- Package 55 (GP07, Q356): every purchase is also a catalog training (trainings/core.json: purchase = the command id, params = fixed parameters, fields = the window inputs, price_text = the rule). catalog_take_cmds.run_purchase calls REGISTRY[purchase](**params) (DESIGN.md 7); catalog_buy / buy_training delegate; catalog_add of a purchase entry is refused purchase_entry; purchase_forms "catalog:<id>" opens the window of the same command; views._purchase_price = the dry run when no input is needed.

## Pools
- What: class / race resource pools: max is a number or a formula over the current sheet; current is stored, never
  below 0, above max shown as "over max" (no clamp); restored by rests / ticks by their rule. Package 45: a COUNTER
  is a pool with max "" (no max: its max reads as its current, never over max; echo points, wave / harvest charges);
  gain_pool adds an amount (a number or a formula, e.g. int_mod) up to the max; transfer_pool_mana moves mana into a
  pool and back (refused above the target max, Q335); the current of a pool is the formula variable pool:<id>.
- Data: `ResourcePool` (Character.pools).
- Commands: `add_pool`, `edit_pool`, `remove_pool`, `spend_pool`, `restore_pool`, `gain_pool`, `transfer_pool_mana`
  (package 45; gain_pool is in the run_command allowlist of triggers).
- Views: `resources` (pools), `sources` number `pool:<id>`.
- Numbers: in the pool record (max formula).
- Code: `wp/model/pool_view.py`, `wp/commands/pool_cmds.py`.
- Rules: RULES/resources.md "Resource pools", "Over max", "Class resources".
- Tests: model/test_pkg13, test_pkg14, test_pkg16a, test_pkg33, test_pkg41b, ui/test_resources, test_pkg45b, test_pkg45e.
- Limits: transfer_pool_mana stays for triggers; the window uses the actions of the resource (the next section).

## Resources from sources
- What: a resource knows its place (`where`: resources / account / class_tab / reminder), its order, an icon id (a
  placeholder), `remind` (a line in the reminders beside another place) and its `actions` (spend / restore / transfer as
  data). Class / race abilities bring pools by take_ability; an item, a feat and a status list `pools` (PoolGrant) and
  the live pool is kept equal to that list after every command. The player's own counters are `Character.counters`.
- Data: `ResourcePool`, `PoolAction`, `PoolGrant`, `OwnCounter` (`wp/core/resource_types.py`). Catalog: "pools": [{"id",
  "name", "max", "start", "restore", "where", "order", "remind", "actions": [{"id", "kind", "from", "to", "ratio",
  "both_ways", "amount", "cost_actions"}]}] of a class / race ability, an item, a feat, a status.
- Old saves: no `where` = resources; `actions` None = the shipped class entry says (nothing is written into the file).
- Commands: `pool_action` (pid, action, n, back), `add_counter`, `edit_counter`, `change_counter`, `move_counter`,
  `remove_counter`; `add_pool` / `edit_pool` take `where`; `remove_pool` refuses a pool of a carrier (pool_from_source).
- Views: `resources`: pools (ordered), pool_info (where, origin, feat, restore, actions with `possible`), account,
  counters; the standing reminders (reminder.pool).
- Numbers: in the data of the source (max, start, amount: a number or a formula; ratio).
- Code: `wp/model/pool_sources.py` (sync in commands/base.dispatch), `wp/model/pool_actions.py`, `wp/model/pool_view.py`,
  `wp/commands/pool_action_cmds.py`, `wp/commands/counter_cmds.py`, `wp/app/pool_texts.py` (the words),
  `wp/ui/account_block.py` (reroll rows, the group, counters), `wp/ui/pool_rows.py` (Class tab, the menu of the Feats tab).
- Rules: RULES/resources.md "Resources from sources". The model note: ARCH/resources_model_68.md.
- Tests: model/test_pkg68a, ui/test_p68, breaks/pkg68.
- Limits: an own ability (the short form) lists its resources in the form field "pools"; quirks and injuries bring none.

## Rerolls
- What: any carrier (feat / race ability, item, status, quirk, injury, training) may grant reroll charges with a
  recharge rule (the usage rules); the program never rolls, it counts what is left.
- Data: `Reroll` (rrid, name, charges_max, charges_current, recharge) on the carriers; catalog data {"id", "name",
  "charges", "recharge"}.
- Commands: `spend_reroll`, `restore_reroll`; rows via `edit_entry` (form table).
- Views: `rerolls` (ref "<kind>:<carrier id>:<reroll id>").
- Numbers: in the carrier data.
- Code: `wp/core/rerolls.py`, `wp/model/reroll_view.py`, `wp/commands/reroll_cmds.py`, `wp/ui/account_block.py` (package 68: a resource row).
- Rules: RULES/buffs.md "Rerolls".
- Tests: model/test_pkg38b, test_pkg42a, ui/test_p38a.
- Limits: none known.

## Comfort per fight
- What: during a combat the largest absolute morale reached is kept (`combat_morale_peak`); at the combat end the gain
  is offered as a reminder with a button, never added silently: gain = min(fight_max, max(0, min(|peak|, fight_cap) -
  fight_minus)).
- Data: `Character.combat_morale_peak` (combat state).
- Commands: `gain_fight_comfort` (tracking runs in `commands/base.py dispatch`).
- Views: `statuses` reminders, `resources`.
- Numbers: constants group `comfort` (fight_max, fight_cap, fight_minus; const:<id> targets).
- Code: `wp/model/fight_comfort.py`, `wp/commands/comfort_cmds.py`.
- Rules: RULES/resources.md "Comfort per fight".
- Tests: model/test_pkg38a, test_pkg39a, test_pkg40d, test_pkg41d.
- Limits: none known.

## Generic form engine
- What: ONE data-driven form model and ONE dialog for every editor: fields from data (forms.json for the sheet and the
  taken records, catalog_schemas.json for catalog entries), the kind from the stored dataclass type or the schema
  (int, number, text, long text, formula, bool, list, enum, reference, table); every field is checked before anything
  runs; only the CHANGED fields become commands. Tables: rows of records, a list of values, one optional record.
  Purchase forms: `purchase:<command>` with a dry run.
- Data: `wp/app/data/forms.json` (forms, enums, limits, "tables"), `wp/catalog/data/catalog_schemas.json`,
  `wp/app/data/purchases.json` "structured".
- Commands: `edit_sheet`, `edit_ability`, `set_size`, `set_base_speed`, `add_experience`, `add_entry`, `edit_entry`,
  `remove_entry`, `set_character_name`, `catalog_add_entry`, `catalog_edit_entry`.
- Views: none of its own (forms.fields reads the session).
- Numbers: field limits in forms.json / limits.json (input limits, not rules).
- Code: `wp/app/forms.py`, `wp/app/form_tables.py`, `wp/app/purchase_forms.py`, `wp/ui/form_dialog.py`,
  `wp/ui/form_table.py`, `wp/ui/purchase_dialog.py`.
- Rules: D40, D42; RULES/catalog.md "Editing the catalog".
- Tests: model/test_pkg41a .. test_pkg41e, test_pkg42a .. test_pkg42c, test_pkg42e, ui/test_p41a .., ui/test_p42a ..
- Limits: editors open only in the editor mode (Q315); effects of a record are edited in the effect editor.

## Rest
- What: short rest = a small session (free gains: +1 BP and the free heal, then BP spends on options, BP above max
  lost at the end unless kept); long rest = everything back except OT, comfort, injury charges, permanent pain; BP
  exactly to max; overload 0; balance to max; items off; refused in combat (long_rest_end_combat ends it first).
  Rests restore charges, rerolls and pools by their recharge rule and fire the short_rest / long_rest triggers.
- Data: the character resources; `bridge.to_rest` / `from_rest`.
- Commands: `short_rest`, `long_rest`, `long_rest_end_combat`, `spend_bp`.
- Views: `rest` (options).
- Numbers: constants groups `rest`, `bp`; effect targets short_rest_bp, short_rest_heal.
- Code: `wp/core/rest.py`, `wp/commands/resource_cmds.py`, `wp/model/bridge.py`.
- Rules: RULES/rest.md (owner text and "What is restored when"), RULES/classes_magic.md "Restore".
- Tests: core/test_rest, model/test_pkg11, test_pkg13, test_pkg14, test_pkg16a, test_pkg17, test_commands2.
- Limits: rest never touches OT (GOTCHAS).

## Injuries and pain
- What: OT (trauma points) change only by player actions; an injury (light / medium / heavy) removes OT and carries
  effects while it exists; the healing rating (RL). Pain = list of entries (permanent / temporary) + pain from HP
  below 0 (derived); -1 per pain to all rolls except the lucky attack; death at the cap; +1 pain per hit with balance
  overflow.
- Data: `Injury`, `Character.injuries` (ids by the program), `Character.trauma`; `PainEntry`, `PainProfile`.
- Commands: `add_injury`, `remove_injury`, `remove_ot_comfort`, `remove_ot_attention`, `raise_heal_rating`,
  `take_damage`, `edit_entry`.
- Views: `injuries`, `resources` (pain, ot), `combat`.
- Numbers: constants groups `injuries`, `pain`, `dying`.
- Code: `wp/core/injuries.py`, `wp/core/pain.py`, `wp/core/damage.py`.
- Rules: RULES/injuries.md, RULES/resources.md "Pain", "Damage pipeline", RULES/defense.md "Damage pipeline".
- Tests: core/test_injuries, core/test_pain, core/test_damage, model/test_balance_damage, test_pkg12, test_pkg25.
- Limits: none known.

## Notes
- What: two kinds. (1) The "!" notes of the Classic layout: a text placed on a block or a tab page, shown on hover /
  click; UI settings, never in the character. (2) The narrative notebook of the character (quests, stories, courts,
  quirks, lenses, drives): notes with no mechanics unless stated (a quirk's effects act while not burned; drives give
  attention at the cycle end).
- Data: (1) the classic profile field "notes" = [{"id", "target", "text"}] in app_settings.json; (2) `Quest`, `Story`,
  `Court`, `Quirk`, `Lens`, `Drive` (wp/model/notebook.py).
- Commands: (1) `note_add`, `note_edit`, `note_move`, `note_remove` (settings commands); (2) `add_note`,
  `change_lens`, `add_drive`, `edit_drive`, `remove_drive`, `set_drive_level`, `burn_quirk`, `drive_buy_up` ...
- Views: (1) settings / profile; (2) `notebook`.
- Numbers: constants groups `drives`, `narrative`.
- Code: `wp/settings/notes.py`, `wp/settings/note_cmds.py`, `wp/ui/note_marks.py`; `wp/model/notebook.py`,
  `wp/commands/notebook_cmds.py`, `wp/commands/drive_cmds.py`.
- Rules: RULES/narrative.md; UI_WISHES.md "Notes"; ARCH/settings.md.
- Tests: app/test_notes38, ui/test_p38b; model/test_pkg16b, test_pkg25, test_pkg28.
- Limits: notes on single elements: future wish (UI_WISHES 13a).

## Layout and themes data
- What: the layout is data: profiles per mode (Classic, Lite; many each, one active) place panels / blocks (dock =
  region) checked against the panel registry; cell sources are references resolved by the model; colour rules; quick
  buttons are macros of existing commands. Themes are token data in two layers (like catalogs); the QSS is built by a
  pure function; fonts from app settings.
- Data: `wp/panels/data/panels.json` (panels, blocks), `wp/settings/data/default_profiles.json`,
  `settings_schema.json`, `wp/ui/data/screen_blocks.json` (tabs), `wp/theme/data/themes.json`, `theme_schema.json`,
  `qss_template.json`; user app_settings.json / themes.json.
- Commands: settings commands `profile_*`, `layout_add / edit / remove`, `quick_add / edit / remove`,
  `settings_set / reset`; themes `theme_copy`, `theme_edit`, `theme_reset`, `theme_remove`.
- Views: `settings`, Session.settings, theme tokens.
- Numbers: none of the rules (sizes, scale: app settings).
- Code: `wp/panels/registry.py`, `wp/settings/*.py`, `wp/theme/themes.py`, `wp/theme/qss.py`, `wp/ui/layout_editor.py`,
  `wp/ui/theme_editor.py`.
- Rules: D20, D22, D24, D31, D32; ARCH/settings.md, panels.md, themes.md, surfaces.md; UI_WISHES.md.
- Tests: storage/test_settings, test_themes_panels, test_themes35, test_qss_shell, test_pkg31, ui/test_layout35,
  ui/test_themes35_ui.
- Limits: a layout warning never forbids (block under min size, HP controls hidden).

## Class catalog
- What: the classes of the owner texts (package 45, D-C1 / D-C2) as catalog entries like races: a class entry (kind
  classes: hit die (package 46, owner Q337: no class skills, skill points, proficiency), own professionalism text, typed_numbers = BAB
  and saves typed by the player, spellbook, the Koldun known spells table) and its abilities of levels 1-6 (kind
  class_abilities: the race ability fields + class, level, group, pick, min_level, needs, excludes, repeatable,
  numbers, option), taken like a race ability with the source class:<class id>; package 46 (owner Q342 "rezh'"): every
  ability of a choice option is its own entry (field option = the option id) and every option has one ready pack
  (pack kind class_option: an approach, a bond, a school, the Volshebnik professionalism, Vostochnyj koldun); a group
  counts OPTIONS (an option counts once when any of its abilities is taken); level packs (pack kind class_level:
  "<Class>, level 1 (base)" = the class entry + the fixed level 1 abilities, "<Class>, level N" where the level has a
  fixed ability). Choice groups WARN and never block: view class and the result of catalog_add / catalog_buy /
  pack_add / pack_buy list the warnings (group over / left, below level, needs, excludes). Formula numbers (ClassNumber)
  are named numbers of an ability computed on read. Taking a class sets Character.class_id / class_info (another
  class is refused: no multiclass; the same is skipped). Professionalism: bought at most <level> times
  (Character.professionalism; own class professionalism without skills, Q333); the formula variable professionalism.
  Learning a spell over the class table of known spells costs double (constant class.over_limit_spell_factor).
  Package 49 (owner): a class with its own professionalism buys it BY NUMBER: packs of pack_kind class_prof
  ("Professionalizm <Klass> N": fields class, number, reminder, the abilities of number N); Buy pays 300, Add is
  free, the count +1, the reminder becomes a trigger note; warnings, never refusals: prof_number (N is not count + 1),
  prof_over_level (also in the class view); `buy_professionalism` of such a class = `pack_cmds.prof_take` of the next
  number (the same code path). The Volshebnik tower bonuses are base buff items (RULES/gear.md "Base").
  Package 54 (owner decision 1): the class entries carry circle_table / mana_table (the class text level tables);
  ClassInfo keeps them and the player's setup (progression "" / <class id> / "own" with its copied table,
  progression_mana, mana_mode table / manual; command `set_class_magic`, the Class tab "Magiya klassa..."; a class
  made by hand: `set_own_class`, id own_class). `classes.max_circle` / `classes.mana` read the row of the level
  (index 0 = level 1, above the table = the last row); the formula variables max_circle and armor_ac
  (formula_vars._sheet). ClassActive.min_overload (a formula) warns in use_active (active_overload_low). A cast short
  of mana / slot is refused (combat_cmds._refuse_short); cast_spell metamagic=<feat id> (Feat.metamagic, the
  Metamagic record: circle_up, circle_up_max, effect, damage_percent, damage_max) raises the circle and the cost by
  magic.metamagic_mana_per_circle per circle. SpellDamage dice_per / per_levels / dice_cap (spell_damage.dice).
  Package 51 (owner Q380): the class record numbers typed by the player in the class card (Character > Class card,
  editor mode; form "class"; command `set_class_numbers`): mana and caster type (any class), BAB and Fort / Ref /
  Will (typed_numbers classes); they add to the stored sheet base; Sources name the class (`sources.class_row`);
  the same class taken again keeps them. Cast (G4): the Spells tab Cast / Cantrip = `cast_spell(spid=...)`; a
  cantrip spends the class cantrip charge (classes.json cantrip_charge "feat:<id>"); the effect target
  spell_armor_penalty_free > 0 removes the armor extra cost only (Magiya v dospekhah, package 53, Q383); the hover and result numbers are the
  dry run `ui_data.cast_offer`. Ability choices (stat / skill): the choice window (Character > Choices, the Race /
  Feats tab "Choice...", after a catalog Add); view `choices`.
- Data: `wp/catalog/data/classes.json`, `class_abilities/core.json`, `packs/core.json` (texts word for word from
  Wp_claude/RULES/classes_src/); `ClassInfo` (+ typed_numbers, professionalism_text, module, spells_known),
  `ClassNumber`, Feat (+ group, pick, min_level, class_level, numbers, excludes, option).
- Commands: `catalog_add` / `catalog_buy` (kinds classes, class_abilities), `pack_add` / `pack_buy`, `set_class`,
  `set_class_numbers`, `set_ability_choice`, `cast_spell`, `buy_professionalism`, `learn_spell`, `gain_pool`,
  `transfer_pool_mana`.
- Views: `class` (class entry, abilities, groups, numbers, warnings), `catalogs`, `resources` (the pools), `sheet`.
- Numbers: in the catalog data (pool max formulas, effect formulas, numbers); constants class.*.
- Code: `wp/catalog/class_catalog.py`, `wp/model/class_view.py`, `wp/model/classes.py`, `wp/commands/class_cmds.py`,
  `wp/commands/catalog_take_cmds.py`, `wp/commands/pack_cmds.py`, `wp/model/races.py` (take_ability with a source).
- Rules: RULES/classes.md, RULES/training.md "Professionalism".
- Tests: model/test_pkg45b (structure, warnings, packs), test_pkg45c (Koldun), test_pkg45d (Volshebnik), test_pkg45e
  (Otstupnik), test_pkg46a (the cut options, option packs, Q337 / Q339), test_pkg51a (class numbers, cast, cantrip,
  the professionalism spell), ui/test_p51.
- Limits: no UI tab for the class view yet (the catalog, packs, pools, statuses and effects show as before); no
  multiclass, no level tables, no levels 7+; class abilities grant no catalog feats yet; the sample classes stay
  (tests use them).
- Package 55 (Q393 changed): classes.mana_mode default = the own table, else "manual" if a typed mana > 0, else "none"; mode "progression" reads ClassInfo.progression_mana copied from the chosen mana_progression (set_class_magic mana_progression=...); the circle progression gives no mana; own class: manual / none (refused own_class_mana).

## Rule sets
- What: the catalog kind mechanics (tab "Mekhaniki", package 47) holds the rule sets Classic / Godbound / Ranniag;
  exactly one is active (Character.mechanics, a snapshot of the taken entry: id, name, effects, chosen; default
  Classic = no effects = every rule unchanged). A rule set is data: its effects set the declared choice switches
  spell_classes, slots, slot_casting, item_brand, gear_wear, balance_energy (switches.json; read only from the active
  rule set by `rule_set.value`, never from a feat) and other targets (Ranniag base_slots +3, counted through
  derived_view.other_sources). Nothing is converted on a switch: slots, mana, brands and the lost energy stay stored;
  Godbound hides the slots (sheet_numbers.slot_pools empty; the bridge keeps a stored circle the state does not hold)
  and a slot caster casts by the mage rules (`rule_set.caster`); Ranniag: the item brand line (Item.brand; elsewhere
  the name "<name> [<brand>]"), end_mission (gear wear), the energy (Character.energy_lost: the combat cap hits stay
  lost after end_combat, short rest +1, restore_energy for BP).
- Data: `wp/catalog/data/mechanics.json`, `wp/rules_data/switches.json`; `Character.mechanics` (`Mechanics`),
  `Character.energy_lost`, `Item.brand`.
- Commands: `catalog_add` / `catalog_buy` kind mechanics (the Session refuses a switch of a chosen rule set outside
  the editor mode: editor_mode_needed; the result warns rules_change), `set_slots`, `end_mission`, `restore_energy`;
  hooks in `short_rest` and `end_combat`.
- Views: `resources` and `combat` ("mechanics": id, name, energy, wear, slots_forbidden, brand_line ...), `items`
  (ItemView title, brand), the item form (field brand only where the rule set has the brand line).
- Numbers: constants mechanics.wear_hp, mechanics.wear_charges, mechanics.energy_short_rest, mechanics.energy_bp_cost;
  the effects of the entries (base_slots 3).
- Code: `wp/model/rule_set.py`, `wp/commands/mechanics_cmds.py`, `wp/commands/catalog_take_cmds.py`,
  `wp/model/sheet_numbers.py`, `wp/model/bridge.py`, `wp/commands/combat_cmds.py`, `wp/model/derived_view.py`
  (balance max), `wp/app/session.py` (the editor gate), `wp/app/forms.py`, `wp/ui/resources_block.py` (Energy, its
  button), `wp/ui/combat_tab.py` (End of mission), `wp/ui/tab_catalogs.py` (the warning).
- Rules: RULES/modules.md.
- Tests: model/test_pkg47a, ui/test_p47, model/test_pkg47b (Clementine).
- Limits: not built: the pursuit counter; narrative only: level-up ritual, loot identification, merchants, clan help;
  open readings Q349-Q353.

## Summons
- What: creature cards on the character (package 48, RULES/summons.md [OWNER]): a light card (name, picture, HP, AC
  by cell, touch, flat-footed, saves, CMD, CMB, speeds, attacks, skills, other defences / offences, special
  abilities, statuses, lifetime, origin LINK LABEL, tier simple / companion, module); a companion adds inventory
  (barding), gear use, proficiency, BAB. Every card number is a text: a number or a formula of the OWNER's level
  (level, lvl), computed on read, never stored; the current HP is stored and may go to 0 or below (red, never
  removed). Templates are catalog data (kind summon_templates; the catalog Add = "Prizvat'").
- Data: `wp/model/summon_types.py` (Creature, CreatureAttack, CreatureSkill, CreatureLine; abilities reuse Feat,
  buffs reuse Status, the inventory reuses Item), `Character.creatures`, `Character.creature_counter`;
  `wp/catalog/data/summon_templates.json` (3 SAMPLE entries).
- Commands: `summon_from_template`, `create_creature`, `edit_creature`, `remove_creature` (editor mode only:
  summon_cmds.EDITOR_ONLY), `creature_damage`, `creature_heal` (stops at the max), `set_creature_hp`,
  `creature_toggle_active` (on again with no rounds left: the full lifetime, Q362); `catalog_add` kind
  summon_templates; `Session.save_as_template(cid, name)` (a catalog command into the user layer, Q363); the
  `tick` lowers the lifetime of the active cards (at 0: inactive + a trigger note summon_ended, Q361).
- Playing (package 89A): `wp/model/creature_live.py` (the card as its ability describes it NOW; `stand` / `back`: the
  creature as a character, so that damage, statuses and ticks are the character's own code), `wp/commands/creature_cmds.py`
  (attack, throw, actions, row, statuses, pieces, dismiss, follow), `wp/app/creature_view.py` (what the windows show),
  `creature_rolls.py` (texts for the chat), `creature_cells.py` (cells of the quick panel and the wheels). Windows:
  `wp/ui/creature_*.py`, `wp/ui/tab_summons.py`; `win.creatures` keeps the strip, the page in place of the sheet, the own
  windows and the small ones of Lite. An ability brings cards by the field `creatures` and calls one by an active with `summons`.
- Views: `summons` (creatures: head + defence / attack / skills + abilities, statuses, companion, notes;
  status_rows; reminders), `statuses` ("summons": the rows of the statuses block).
- Numbers: the card data only (no rule constant).
- Code: `wp/model/summons.py` (value, bonuses, numbers, view, from_entry / entry_of, tick),
  `wp/commands/summon_cmds.py`, `wp/commands/combat_cmds.py` (tick), `wp/commands/catalog_take_cmds.py`,
  `wp/app/views.py`, `wp/app/session.py`.
- Rules: RULES/summons.md; UI sketch ARCH/summons_ui_memo.md.
- Tests: model/test_pkg48b.
- Limits: no windows yet (Classic tab, Lite window: the memo); no automation (charges / mana spent by hand); the
  card effects count only on the card (never on the owner's sheet); touch / flat-footed are as typed (no sources).

## Containers and requirements
- What: (package 52, owner "must be REAL, not stubs") one place per item: bag / pouch (Разгрузка) / base / doll slot /
  hands (gear_view.place); the base is not carried, the pouch is carried (Q384); warnings, never blocks: base_over,
  pouch_over, pouch_not_consumable, wrong_slot, requirements_unmet, qualification_missing (Result.info["warnings"],
  i18n warning.<id>, shown in the message line of the tabs). Item requirements: free text + the player's checkbox + a
  named qualification (a catalog training with the field qualification; owned = a training or an ability of that
  name). The tower line: the base slots of the items tagged tower of the class number tower_slots. Own records: a
  hand-made item (source own; kind base = an immaterial item) and an own ability (permanent / toggle = a feat +
  its status / active = a ClassActive with charges and a hover number).
- Data: `Item.pouch`, `Item.text`, `Item.requirements`, `Item.requirements_met`, `Item.needs_qualification`, the item
  tag tower, catalog trainings field `qualification` (wp/catalog/data/trainings/qualifications.json), constant
  `items.pouch_capacity_l`, effect target `pouch_capacity`, forms items_own / items_base / feats_own (forms.json,
  field collection).
- Commands: `move_item`, `add_own_item`, `set_requirements_met`, `add_own_ability`; `equip_to_slot` (a wrong slot
  warns), `equip_item` / `equip_hands` (from the base: carried again; requirement warnings; an immaterial item or one without a slot refused:
  [Item places](#item-places)), `use_consumable`,
  `activate_item`, `buy_training` (an empty price refused: no_price).
- Views: `items` ("gear": places, marks, pouch, base, tower), `trainings` (an empty price shown empty).
- Numbers: constant items.pouch_capacity_l (10 L); the tower number of the class data.
- Code: `wp/model/gear_view.py`, `wp/commands/container_cmds.py`, `wp/ui/tab_gear.py` (Inventory), `tab_pouch.py`,
  `tab_doll.py`, `tab_base.py`,
  `wp/ui/gear_logic.py`, `wp/ui/tab_class.py` (Класс), `wp/ui/tab_training.py` (name search).
- Rules: RULES/gear.md "Containers, requirements", "Base contents", "Belt (unload)"; RULES/classes.md Q339.
- Tests: model/test_pkg52a, ui/test_p52; breaks/pkg52.py.
- Limits: Q384 (the unload), Q385 (the qualification price), Q386 (the tower counter), Q387, Q388.

## Item places
- What: (package 69, corrected in 70) where an item lives, derived on read from the card: worn -> the doll / the hands;
  `Item.base_buff` (the checkbox «Нематериальный», items.immaterial) -> ALWAYS the base, weight 0, the only items whose
  bonuses act from there; everything else bag / unload / base as the player put it. The slot of a card: the typed one, else
  hands / armor / unload by its kind (items.slot_of); no slot = an ordinary item that cannot be worn. Weight counts
  everywhere except the base, base slots only at the base.
- Quantity and charges are two things: a QUANTITY (consumable or ammunition: items.expendable) goes down by Use and by hand,
  at 0 the item is grey, weighs and gives nothing; CHARGES (Item.usage) come back at their `recharge` moment and never
  delete anything. A consumable with charges in its form counts its quantity.
- Data: `Item.base_buff`, `Item.consumable`, `Item.quantity`, `Item.worn_slot` (worn in another slot; the own slot stays),
  `Item.delete_when_empty` (off; only with a quantity), `Character.coins` (one plain number), `Character.food_count`,
  `Character.food_weight_l`; catalog `price_sp` / `price` (money.price_of: the number as written).
- Files of older versions are not read in any special way (owner, package 76; `read_compat.py` is gone).
- Commands: `change_item_charges`, `set_item_charges` (the quantity or the charges of the item), `set_delete_when_empty`
  (refused without a quantity), `set_money`, `set_food`, `copy_unarmed`; `move_item` (refuses an immaterial item and unarmed
  combat); `catalog_buy` takes the price (no price: no_money_price). After EVERY command `item_tab_cmds.delete_empty`
  removes the ticked items at 0, inside the same undo step. The end of a cycle restores the charges "cycle_end".
- Views: `items` ("gear": places, slots, charges; "load": the food inside carried_l; "money", "food").
- Numbers: on the cards (weight, base slots, price); no constant.
- Code: `wp/model/items.py`, `gear_view.py`, `load_view.py`, `money.py`, `usage.py`, `wp/commands/item_tab_cmds.py`; window:
  `wp/ui/tab_gear.py`, `tab_pouch.py`, `tab_doll.py`, `tab_base.py`, `item_dialogs.py`, `slot_icons.py`,
  `wp/app/effect_text.py` (effects in words), `wp/app/favorite_names.py`.
- Rules: RULES/items_tabs.md.
- Tests: model/test_pkg69a, test_pkg70a, ui/test_p69, test_p70a; breaks/pkg69.py, pkg70.py.
- Package 72: weights and money are numbers with a fraction (`wp/core/decimals.py`: number = exact, stored; tidy = 2 decimals,
  summed and shown; parse takes a comma); the field `wp/ui/weight_box.py` (step 0.1). Tests: model/test_pkg72b.
- Limits: one price scale (Q495, Q503); Q475 (drag an item).

## Special attacks and the maneuvers everybody has
- What: (package 83 B-E) a maneuver record with its own way of pressing; the ten standard maneuvers and the aimed /
  aggressive attack shipped as data; actions spent by the press.
- Data: `Maneuver.special` (maneuver_records.Special; None = an old record, an attack with the weapon as before);
  `StyleLine`, `WeaponEntry.lines` / `stance_only`; `GroupStance.price`, `Feat.stance_price`; `Status.attacks`;
  `Character.start_strip`, `start_used`; wp/rules_data/maneuvers.json. Code: wp/model/special.py, standard.py,
  style_lines.py, stance_price.py, start_strip.py; wp/app/special_rows.py, standard_rows.py, press_data.py, roll_text.py;
  wp/ui/special_dialog.py, attack_list.py, start_strip.py, stance_pick.py.
- Commands: special_cmds (one press: price, actions, iteration, statuses, what it gives), standard_cmds.use_standard,
  start_cmds (mark_start, close_start_strip), action_cmds.pay_press (actions of every press).
- Views: "maneuvers" (rows, grey with the reason), "statuses" (start_strip), "attacks".
- Numbers: constants way.*, actions.*; standard.number() (CMB + maneuver:<id> + the armed thing).
- Rules: RULES/combat.md "Special attacks", "Standard attacks and maneuvers", "Styles", "Start of combat", "Actions";
  buffs.md "When a status ends" (after N attacks).
- Tests: model/test_p83c, d, g; ui/test_p83e, f (the acceptance style), h; breaks/pkg83.py.
- Limits: an unarmed special attack needs empty weapon hands; a special attack that cannot be paid is refused (the one
  exception to "warn, never block").

## Ways of a wheel item (the outer circle)
- Mark (package 87A): the menu "attacks" is a wheel of its own now (wp/app/strike_wheel.py, wp/ui/strike_wheel.py; kinds,
  weapons, small circles); this section is about the items of all the other menus.
- What: (package 83 F) an item of a radial menu may have "ways": the cells of an outer circle. Attacks, maneuvers and
  (package 87A2) spells with a roll to hit have them, in any menu (own ones too). The word "ring" is only ours; on screen: "outer circle".
- Data: none saved: wp/app/radial_ways.py builds Way(..., do) from the character; numbers of the circle in
  wp/app/radial.py (reach, per_page, row, cell_at, move: Qt-free). Code: radial_ways.of(session, tr, cell) - a new kind of
  item gets ways by one function there and one branch in radial_ring.press; wp/ui/radial_ring.py (drawing, the press),
  radial_window.py (hold, pages, menus), radial_paint.py (sectors, plate).
- Commands: none of its own (the press calls the same commands as the list of attacks).
- Views: the radial menu only.
- Numbers: BAND 90, BEYOND 24, BACK 6, a cell 96 px with a name, 56 px with a picture, at most 12 on a page.
- Rules: RULES/combat.md "Special attacks"; UI/DESIGN_DECISIONS_2026-12-23.md.
- Tests: model/test_p83i (geometry), ui/test_p83j; breaks/pkg83.py.
- Limits: the sector is held while the mouse is in the band; further out than the margin only the direction counts and
  the INNER item is lit; a grey cell does nothing and says why.

## Attack and damage as two throws, movement, the wheel of the attacks (package 87A)
- What: the damage is a throw of the LAST attack; switches change its macro; movements are counted; an own wheel for F2.
- Data: `Status.strike` (dict, model/strike.py names its keys), `ends_on_move`, `iterative_limit`; `Character.moves_round`,
  `moves_last_round`, `round_uses`, `target_counts`; `Maneuver / Feat / Spell / ClassActive.moves`; `Special.iterative_step,
  first_free, targets, per_use_*, max_damage, if_*`. Settings roll_damage_way, roll_lucky_apart, radial_size; menu "repeat".
- Commands: move, set_moves (move_cmds), throw_damage (strike_cmds: pays the ticked prices; one line of the log).
- Code: model/movement.py, model/strike.py, app/strikes.py (Moment = the attack with the character of THAT moment, from the
  combat log), app/roll_text.py (Mods, damage_formula, confirm), app/strike_wheel.py (87B: arms, cells, pages, repeat, geometry, Qt-free),
  ui/strike_strip.py (the ticks), ui/strike_wheel.py + strike_paint.py. Other wheels: radial_window.py (repeat, size).
- Rules: RULES/combat.md "Damage as a throw of its own", "Movement", "The wheel of the attacks".
- Tests: model/test_p87m, app/test_p87d, test_p87w, ui/test_p87a, test_p87w; breaks/pkg87.py.
- FOR THE CLASS PACKAGE (88), an ability that adds dice, in 10 lines:
  1. The ability brings a status (`give_status` / `brought`) with `strike`; no code. Example «Доп. урон» of a scout:
  2. {"name": "Доп. урон", "strike": {"dice": "1d8", "condition": "moved_ge:2", "text": "после движения"}}.
  3. Free = it stays on until switched off; `cost_*` = paid by the throw of the damage, then it goes off.
  4. `charges` of the status = its uses; `kinds` / `groups` / `weapon_kinds` / `maneuvers` = the attacks it fits.
  5. The counter: condition `moved_ge:N` or `still`, in `strike.condition` or in any effect; formulas: the same words.
  6. The numbers are read BEFORE a press: a marked technique (`moves`) sees the movements before it.
  7. The small circle of the wheel: every switch with `dice` or `flat` whose condition is met has one by itself (3 at most);
  8. a click there throws the damage with it at once, whether it is on or not (never twice).
  9. `max`, `double` never get a circle: they are ticks, statuses, cells of the quick panel.
  10. The same status put on the quick panel or a key is the same switch: one state everywhere.
- Views: none of its own (attacks, maneuvers, combat); the wheel is built by app/strike_wheel.kinds.
- Numbers: the wheel 430 px at 100 %, circles 32 px, names 11-12 px; confirmation +0 / +4 / +8; `targets` 1-10.
- Limits: a spell has no field "needs a roll to hit", so spells have no two circles (Q589).

## Organisations and the end of a mission (package 84 A, B)
- What: a thing has an organisation (brand); exactly one among the counted things makes it active and its effects work.
  The end of a mission wears the things, with a chance not to lose item HP rolled thing by thing.
- Data: records wp/model/org_types.py; Character.organisations (a copy with the ticks), Item.org (beside the old text
  Item.brand). Shipped: wp/catalog/data/organizations.json.
- Commands: wp/commands/org_cmds.py (take_org, edit_org, tick_org_line, remove_org, set_item_org, org_press);
  end_mission (mechanics_cmds, the wear in wp/model/mission.py).
- Views: one count function wp/model/organisations.py (active): its effects join derived_view.other_sources, its
  triggers trigger_view. Window: wp/app/org_data.py (what is shown), wp/ui/stamp.py (drawn stamps, tokens stamp_*),
  brand_strip.py, org_cards.py, brand_field.py, org_boxes.py, mission_window.py.
- Numbers: constants mechanics.wear_hp, mechanics.wear_charges; d100 through wp/core/dice.py (SystemRandom; a test
  gives its own source with dice.using).
- Rules: RULES/modules.md "Organisations", RULES/items_tabs.md.
- Tests: model/test_p84k, test_p84m, ui/test_p84l; breaks/pkg84.py.
- Limits: other rule sets show and count nothing, the data stay; no message when a bonus comes or goes.

## What an ability gives and does by one press (package 87A2)
- What: grades of armor / shield / weapon as data of the ability (`grants`), the kinds of its choice (skill, stat, list, weapon),
  one press = the price, the throw, the status, the resource that comes back.
- Data: class_abilities entries `grants`, `choice`, `does`, `actives` (at_cast, choose, throw, ask_pool, status_amount). Code:
  wp/model/grades.py, throws.py; wp/commands/press_cmds.py; wp/app/throw_rows.py, strikes.py; ui/throw_ui.py. Old files learn a
  new field: wp/storage/entry_fill.py + rules_data/entry_changes.json (made by the package, never by hand).
- Commands: use_active, cast_spell (ticks), throw_damage (ends).
- Views: reminders (`actives`), attacks; the marks on the tab Class and in the catalog.
- Numbers: in the entries only; the code never names an ability.
- Rules: RULES/classes.md "One press of an ability".
- Tests: model/test_p87a2a, model/test_p87a2w, ui/test_p87a2u; breaks/pkg87a2.py.
- Limits: a price that cannot be paid refuses the press; a missing weapon only warns.

## The ways of moving (package 87A2)
- What: the list beside "Movement": each way has its price in actions and says whether it is a movement of the round.
- Data: rules_data/moves.json (id, cost = a preset of actions.cost_presets, moves, status); wp/model/moving.py.
- Commands: move (way, name, note).
- Views: combat; the arrow (ui/moving_menu.py), cells of the panel, wheels and keys (quick_commands.json, how "moving").
- Numbers: the presets of actions.cost_presets.
- Rules: RULES/combat.md "The ways of moving".
- Tests: ui/test_p87m2; breaks/pkg87a2.py.
- Limits: the status of a way goes on only in combat; "+2 against the chosen enemy" is a text.

## The trace of a crash (package 87A2)
- What: <data>/log/running.txt while the program runs: journal lines + faulthandler; removed at a normal end; the next start
  writes it into the usual log and says so once.
- Data: the file itself (never saved with a character). Code: wp/app/crash_trace.py, report_log.crashed, ui/app.py.
- Commands: none.
- Views: the status line (shell.crashed).
- Numbers: KEEP = 60 journal lines.
- Rules: none (not a rule of the game).
- Tests: core/test_p87e_crash; breaks/pkg87a2.py.
- Limits: the file belongs to the first copy of the program; a shutdown of Windows is no crash.

## Modes, options by points, devices (package 89B)
- What: a mode of an ability paid in rounds; options taken by points; a weapon held by a device; a creature with things.
- Data: class_abilities entries points / limit / repeatable / brings, actives toggle / add_status / status_pay_every, creatures
  shares / gear / keeps / pay; wp/app/data/option_groups.json. A mode: an ability press with toggle + add_status; its effects stand on the options with the condition status_tag:<tag>; the
  status pays charge_per_round every pay_every rounds (effects.pay_round; the start pays the first time, so the press has
  no price of its own). summons.tick leaves the reminder "status_payment" one round before.
- Views: wp/app/options_view.py (Qt-free), wp/ui/options_dialog.py (window and creation); the card: wp/app/creature_view.py.
- Commands: change_options, factory_choice, creature_press, creature_give, creature_take, use_active, pool_action.
- Numbers: constants.json class.rebuild_ov; everything else in the entries.
- Rules: RULES/classes.md "Options by points", RULES/summons.md "A creature with things and a shared mode".
- Tests: model/test_p89b_mekhanik.py, ui/test_p89b_ui.py; breaks/pkg89b.py.
- Limits: too many points or copies are said, never refused; a price that cannot be paid refuses the press.
- A device = a natural attack with with_item (a weapon of the character held by something else): to_hit, cost_balance, per_round.
- A creature with things / a shared mode: wp/model/creature_gear.py.
- A pool action: gives (one point gives a formula), rest (out of combat, stands in the short rest window), empties (another pool).
- Sizes: core/derived.SIZES has huge; the target size_category; a dice step = special.step_die.

## Weapon groups with mechanics of their own (package 87D)
- What: a line changes its weapon, brings a switch or a button; loading; the strength of a bow; numbers of a technique.
- Data: catalog weapon_groups lines `props`, `switches`, `after`, `qualified`, `until_level`; special `count_damage`, `dice_times`,
  `if_dice_times`, `if_formula`, `damage_double`, `damage_half`, `maneuver`, `later_to_hit`, `after`; stances `level`, `kinds`; weapons
  `reload`, `str_rating`, `price_per_str`. Files weapon_groups__godbound.json, weapons__godbound.json, `contact` in weapon_groups.json.
- Code: wp/model/weapon_props.py (card, shown, loading, bow_lack), wp/commands/weapon_cmds.py, wp/app/weapon_words.py, wp/ui/weapon_ask.py,
  strikes.after_buttons, group_sources._sync_switches, stance_view.stance_need.
- Commands: reload_weapon, after_attack. State: Item.unloaded, Character.combat_uses (cleared with the combat).
- Views: attacks (rows with `extra_dice`, `after`, the reason a line is off), items (the weapon as its lines made it).
- Numbers: weapons.bow_lack_attack; the rest in the entries.
- Rules: RULES/weapons.md "The groups of Godbound", RULES/combat.md "Loading", "After an attack".
- Tests: model/test_p87d_weapons (the tables and the list of the owner), ui/test_p87d_rules, ui/test_p87d_press; breaks/pkg87d.py.
- Limits: who was hit, killed or lies is said by the player; `props` are read by the attack with the group of the line.

## Extra damage, a gauge, free choices of an ability, modes, a bound animal (package 88)
- What: an attack add-on; a resource the fight changes by itself; choices a class ability asks; one of N modes for a session; an animal
  that follows its owner.
- Data: a status with strike {addon, dice_count, dice_size, flat, hit, btype, one_of, covered_by, condition, not_free}; a pool with
  `auto`, `auto_off`; an ability entry with `asks` (the asks of a template: weapon_group with upto / hard, grade, listed_skill, feat),
  `on_still`, `after` (pool, pays, again, says), `choice_own`, `names_choice`, `bond` {part, natural, btype, below}; actives `per_round`,
  `once_pool`; the class entry `caster_less`; prof_card.json kind "modes".
- Code: wp/model/strike.py, wp/app/strike_after.py, wp/model/gauge.py, races.take_ability (a Template with group "" keeps the choices),
  pool_sources.anew, wp/model/creature_bond.py.
- Commands: set_pool_rule, set_addon_free, bond_creature; summon_from_template / create_creature take `bond`; the line "gauge" is made by
  commands/gauge_cmds.follow after every command of a combat.
- Views: wp/ui/combat_gauge.py (the strip and Lite), the cell kind "pool" (app/quick_more.py), strike_wheel (the outer ring), bond_block.py,
  prof_card, template_block (free choices).
- Numbers: all in the entries; armor of the bond, floors: Feat.bond.
- Rules: RULES/classes.md "Скаут", "Рейнджер", RULES/combat.md "Extra damage of an attack", RULES/summons.md "A bound animal".
- Tests: app/test_p88a, model/test_p88b, test_p88k, test_p88r, test_p88c, test_p88n, ui/test_p88w; breaks/pkg88.py.
- Limits: distance, anatomy, "in the back" are said by the player; the animal's re-rolls are taken from the owner's charges by hand.

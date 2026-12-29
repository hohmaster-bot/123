# Buffs / effects [OWNER]
Buff = status = debuff = situational: one concept, "Status" [OWNER]. Everything from spells, DoT and heal per tick are ordinary statuses. One generic effect system for ALL sheet parts (race, class, feat, item, injury, quirk, spell, buff).

## What an effect can change
Any parameter: stats, initiative, attack bonus, AC, actions, saves, skills, resources (max, regen, current), speed, etc.
Several at once or separately. May give penalties (e.g. -2 AC). May give a one-shot (e.g. temp HP) AND a timed part
(e.g. +4 Str for 8 rounds).

## Duration kinds
- N ticks (zero-initiative ticks). Duration is typed in by hand as a number; no "level x minutes" formulas [OWNER].
  Long statuses are removed by hand.
- [OWNER, package 8] Ticks, the zero-initiative phase and overload belong to the combat system. Long effects (5 min and
  more) are not simulated: they sit on the panel and the player lowers their duration with ticks or by hand
  (command set_status_duration; example: a spell lasting 10 min/level, the GM says 20 minutes passed, two ticks remove
  20 minutes), or deletes the buff. DoT and regen tick exactly like buff durations: a DoT for N ticks hits N times and
  ends. Tests: DoT -3 for 3 ticks -> 3 hits, then gone; regen 20 ticks set by hand to 2 -> 2 heals, then gone.
  ("Gone" = inactive since package 11: the entry stays in the container.)
- [OWNER, package 8] An N-ticks status needs its number: adding one without ticks is refused with a clear message.
  A status id already on the sheet cannot be added a second time.
- [OWNER 2026-12-14, package 63, Q444 changed] The long rest ends every ACTIVE status counted in rounds (N ticks), e.g.
  the rage aftermath «Утомлён», unless the status has the field «Не снимается длинным отдыхом» (keep_on_long_rest,
  default off; in the status forms, the status catalog schema and the spell status block). Until-ended statuses (and
  until end of combat, instant) are not touched by the long rest. Details and tests: rest.md "Long rest".
- Until end of combat; until the short rest; until the long rest [OWNER, package 72]: "When a status ends" below.
- Narrative infinite: until the GM cancels.
- Instant/one-shot (applied once, e.g. temp HP).
- Duration drops by 1 each zero-initiative phase automatically (resources.md).
- [OWNER package 44, decision 2] Refresh on reuse (a status flag, data): a status with the flag used again while it
  is active does not stack and is not refused: its duration starts again (Heavy swing, Dragon tail: back to 2 ticks).

## Value from the current overload [OWNER]
- A status/ability may read the CURRENT overload as its number. Example: bonus to attack and damage with natural weapons
  equal to the current overload.

## Value from a stat modifier [OWNER, package 11 B; closes Q65]
- An effect value is a plain number OR {stat_mod: <stat>, multiplier: 1 (default)}, computed on read from the CURRENT
  stat modifier (stat damage changes it at once). Works for every effect target (skills, attacks, damage, saves, AC
  layers, speed...) with the usual type / stacking rules.
- It is a bonus ON TOP, never a replacement (e.g. "+Str mod to Intimidation" adds to the skill's own Cha).
- A negative modifier gives a negative value, as is.
- Assumption (OPEN_QUESTIONS Q71): a non-whole result (multiplier 0.5) is rounded down.
- Tests: +Str to Intimidation (Str 16, Cha 12) -> 4; +Dex to damage (Dex 18) -> 4; Str 16 with 4 damage -> +1;
  Str 6 -> -2; untyped +3 and +1 add up -> 4; competence +3 and +2 -> 3; multiplier 2 -> 6; dodge +Wis 14 -> AC 12.

## Skills target [OWNER]
- An effect may target one skill (e.g. +2 to Stealth only) or all skills.

## Condition [OWNER, package 8]
- There is NO "combat only" condition: a status works while it is active and not expired, in or out of combat.
  The old "in combat / out of combat" field is removed (an "out of combat" item bonus is switched on/off by hand).
- Condition tag [OWNER, package 9, closes Q36]: abilities (feats), items and statuses have an optional display-only
  field condition_tag: none / combat_only / out_of_combat_only. It changes NO calculation; derived views show it so
  the UI can draw an icon. The player sets it by hand (command set_condition_tag). Test: a tagged item and status give
  the same numbers in and out of combat as untagged ones.

## Status container [OWNER, package 11 A; closes Q63]
Mechanism: ARCH/mechanisms.md#statuses-and-ticks.
- A status is either ACTIVE or not. There is NO on/off toggle and NO pause.
- A status with a duration runs its full duration (ticks by the rules above) unless the player removes it earlier by
  hand (narrative reasons). A status with no duration (e.g. a situational bonus) stays active until the player removes it.
- An inactive status gives no effects and does not tick. The end of the duration makes the status inactive; the entry
  stays in the container.
- The CONTAINER is one list of every status of the character from every source (race, class, items, injuries, manual,
  catalog): a place to activate, remove, add new, take from the catalog.
- Fields per entry: id, source, active, duration kind, charges (count, duration per charge = full_ticks; optional),
  hidden (DISPLAY ONLY: hidden on the panel but still active, still gives effects, still
  ticks), favorite (pin for panel / screen), condition_tag.
- Commands: activate_status(sid): with charges, one is spent and the status starts with the full duration per charge;
  refused with a clear reason when no charge is left or when it is already active; an entry without charges just
  becomes active. remove_status(sid): ends it now (inactive, remaining time cleared, its temp
  HP gone), the entry stays. set_status_hidden, set_status_favorite. delete_status(sid): removes the entry entirely
  (by hand). add_status (catalog / by hand): a new entry starts INACTIVE unless the caller passes active=True.
- Injuries and item effects are only SHOWN in the container view (kind "injury" / "item"); they keep working as
  injuries.md and gear.md say (item effects stay tied to item activation, Q2).
- A STATUS HAS NO COST [OWNER, package 12, Q69]. A status is only the display of things that already exist (abilities
  with charges, spell / potion effects, debuffs, injuries). The ability or spell that creates it pays its own cost.
  Activation spends one charge (if it has charges) and nothing else.
- Injuries in the view use their stable id (injuries.md, package 12, Q70).
- Tests: activation with and without charges; refusals (no charge, already active); no cost (spirit unchanged);
  remove early; a 3-tick status
  is active 2 ticks with its bonus and inactive after the 3rd; an inactive status does not tick; hidden still gives the
  bonus and ticks; favorite flag; charges: see "Charges and activation" (Q108).

## Charges and activation
Mechanism: ARCH/mechanisms.md#charges-usage-and-recharge.
- A buff source (ability/item) may have charges (e.g. rage 2/3). If placed on screen/slot, tapping activates it;
  shows remaining rounds and remaining charges.
- ONE rule for status charges [OWNER, Q108, package 16 G3; the package 8 line "every status is restored by the long
  rest" is REPLACED]: a status linked to a source (Status.source_ref) follows that source's recharge rule; a status
  without a source is NOT refilled by rests. The short rest option "restore charges" (2 BP) stays a choice of the
  player (Q121). Item usage charges follow the item's recharge rule (gear.md "Charges and cooldown").

## Rerolls [OWNER, package 38, decisions 6, 7; shown as a resource row, package 68: resources.md "Resources from sources"]
Mechanism: ARCH/mechanisms.md#rerolls.
- Rerolls are a resource-like list: any source (race ability, feat, item, status, quirk, injury, training; classes
  later) may grant reroll charges with a recharge rule of the existing list (short_rest, long_rest, combat_start,
  combat_end, manual). The player sees each reroll (name, source, left / max) and spends one by a button (command,
  journal, undo); rests and the combat events refill by the rule like usage charges; manual only by hand. The program
  never rolls, it only counts.
- Mordon type 5: the reroll once per long rest is its own charge (1, long rest), separate from the -4 counter (5).
  Tests: spend -> 0 left, the -4 counter stays 5; the short rest keeps 0; the long rest -> 1.

## Stacking (see defense.md)
- Same type: the value with the larger absolute value wins, equal absolute values give 0; only flat stacks
  (on AC dodge also stacks; weapon proficiency stacks with itself). Details: defense.md "Stacking".

## Ready-made buffs
- Any ability can be exported as a buff; catalog keeps templates (Entangled, Haste, Rage ...).

## Stacking flags [OWNER]
- Temp HP from buffs may or may not stack: per-effect flag. Same for DR, energy resistances, spell resistance.
  [OWNER 2026-12-28] Without the flag the largest counts (resources.md "HP and temp HP"; DR 3 and 5 -> 5; spell resistance 12 and 15 -> 15, Q709).
- Duration is usually given in rounds.
- Spells, abilities, racial abilities are editable: mark "is buff" in the editor; buff list is searchable for activation
  when the source is not pinned to the panel. No charges left -> cannot activate.
- Test: removing an injury must NOT bring OT back.

## Block effects [OWNER, package 13 B; closes Q82]
- New effect kinds in the usual effect structure. They work from any source that is ACTIVE now: an active status, an
  owned feat (a stance feat only while it is the active stance), the acting tab of a worn / held item (an activated
  item: its "activated" tab), an injury (package 14 D, Q89).
- A block drops only POSITIVE values, never penalties.
- block_balance_regen: while at least one is active the balance does not regenerate (as with overload). The derived
  view lists the reasons: "overload" (when overload > 0) and the source ids. Overload works as before.
- block_bonus {block_type: a bonus type (morale, luck, sacred, dodge...) or "any"; block_scope: "all" or a list of
  targets: attack, damage, ac, save, save:fort, skill, skill:<id>, lucky, crit_range...}: before stacking, positive
  bonuses of that type to that scope are dropped. Type dodge on scope ac also drops the positive Dex part of the dodge
  layer (dodge + Dex are netted, defense_layers.md); the low-Dex penalty stays. The same for a positive size modifier
  when type size (or "any") is blocked on AC.
- block_stat_bonus {block_stats: stat names or "all"}: a positive modifier of those stats counts as 0 everywhere derived
  numbers use it (Dex in AC and Reflex, Str in attack and damage, carrying capacity...); a negative modifier stays.
- cannot_be_flanked (flag): the flank AC option behaves exactly like a front attack (no shield loss, no dodge loss).
  [OWNER 2026-12-23] The automatic condition can_be_flanked holds while the character has no such flag: the status
  «Фланкирован» takes the dodge in all AC cells only while it holds (defense.md "Positioning").
- Tests: regen blocked / overload + block / inactive source; no morale at all (attack and save); no sacred to attacks
  only (AC keeps it); no luck; no dodge to AC (Dex 14 + dodge 1: 13 -> 10; Dex 8: 10 -> 9); skill scope; two sources;
  penalties stay; Dex / Str / "all" stat blocks; cannot_be_flanked; the "Me Liquescit" stance.

## Per-round cost [OWNER, package 13 C]
- Status fields charge_source ("own" = its own charges, or a resource pool id, resources.md) and charge_per_round
  (default 0).
- [OWNER, package 14 A; replaces Q83, Q85, Q91] The ACTIVATION pays charge_per_round for the FIRST round; then
  every tick pays the next round. The source is a pool or the status's own charges; with source "own" the activation
  pays charge_per_round from the own charges INSTEAD of the usual single charge (no extra charge). If the source
  cannot pay at activation, the activation is refused with a reason.
- The tick payment happens in the zero-initiative phase at the duration step, BEFORE the duration drops. If it cannot
  pay, the status ends at once (inactive, the entry stays) and does not act in this tick (Q84). The player may remove
  it earlier by hand: then nothing more is paid and there is no effect.
- [OWNER, package 15, Q95] A per-round status that lasts D rounds pays for exactly D rounds in total: the activation
  pays round 1; a tick pays for the next round only if the status will still be active after that tick; the tick on
  which the duration ends pays nothing. Examples: aura of 3 rounds at 1 Ki costs 3 Ki; duration 1 costs 1 Ki at the
  activation and ends at the first tick without paying. A status without a duration pays at every tick.
  Acting rounds (checked, package 15 report): a duration-D status gives its bonuses in the activation round and the
  next D-1 rounds (D rounds), and its per-tick part (DoT / heal / restore) acts on ticks 1..D (D times, also on the
  tick it ends). A 1-round buff is active in the round it was activated in.
- [OWNER, Q97] Statuses have NO recharge field: the charges of a status follow the rule of its SOURCE (feat, race,
  pool, item); a plain buff without a source has no recharge rule.
- [OWNER, Q108, package 16 G3] Status.source_ref links a status to its source ("feat:<id>", "item:<id>",
  "attack:<id>", "maneuver:<id>" -> that source's usage recharge; "pool:<id>" -> the pool's restore rule;
  "template:<id>" -> none). Rests and start_combat refill a status only when its source's rule fires; a status without
  a source is NOT refilled by the long rest (the short rest option "restore charges" stays a choice of the player).
  Tests: unlinked 0/2 stays 0 after the long rest; feat long_rest -> 2; pool short_rest -> 2 after the short rest;
  item manual -> 0; feat combat_start -> 2 at start_combat.
- A status has no other cost (Q69).
- Tests: pool 3 at 1 per round gives exactly 3 rounds (activation 2, ticks 1 and 0, the 3rd tick ends it); own source
  2 per round, charges 4 -> activation 2; refused when the source cannot pay; monk aura, cursed darkness (3 per round),
  barbarian rage (formula pool max).

## Formulas [OWNER, package 14 C]
- An effect value may be a number, a stat_mod value, or a FORMULA string; a resource pool's max may be a number or a
  formula. A small safe evaluator reads it (no eval / exec).
- Variables: level (also lvl), str_mod, dex_mod, con_mod, int_mod, wis_mod, cha_mod (CURRENT modifiers, block effects
  included), bab. Operators + - * /, parentheses, unary minus. Functions: min(a, b, ...), max(a, b, ...), floor(x).
- Numbers may be whole or decimal; + - * are exact. "/" is integer division rounding DOWN (towards minus infinity):
  7/2 = 3, -7/2 = -4. The final result is rounded DOWN to a whole number: level*0.5 at level 3 = 1; -level*0.5 = -2.
- A formula is validated when it is added or edited (add_status, add_maneuver / edit_maneuver, add_pool / edit_pool,
  the feat catalog): a clear error. A broken formula stored by hand never crashes a derived view: it counts as 0.
- Pool max on read: the formula on the current sheet. The stored current is stored AND shown as it is, also above
  the max (resources.md "Over max") [OWNER, package 16 A6]; spend starts from it, a restore never lowers it.
- Tests: rage pool max con_mod + 2*(level+1) with Con mod 3, level 4 -> 13; Con mod 1 -> 11 and the current stays 13 (over max);
  2*lvl, min / max, the rounding examples above; unknown names and quotes refused.

## Action and restore blocks, restore by effect [OWNER, package 14 F]
- block_action {block_actions: attack | move | spell_cast | heal | any}: the derived view exposes blocked_actions with
  the reasons (source ids). cast_spell refuses while spell_cast is blocked; restore(resource "hp") refuses while heal
  is blocked. attack and move have no command: only the flag is exposed.
- block_restore {block_resources: hp | mana | spirit | balance | pool:<id> | any}: ticks, rests, start_combat pool
  restores and restore effects do not raise those resources while active (lowering is never blocked); the restore and
  restore_pool commands refuse with a reason (assumption Q98). block_balance_regen keeps working as the balance case
  (the old name is an alias).
- Restore by effect: per_tick_restore {mana | spirit | balance | pool:<id>: n} on a status restores every tick while
  the status acts; the one-shot part at activation may restore mana, spirit, balance, hp, pool:<id> (temp HP as
  before). Never above the max. Both honour block_restore. Unknown keys are refused when the status is added.
- Injuries carry effects too (injuries.md), so an injury can be the source of any block.


## Effect targets of every sheet number [OWNER, package 16 A2]
- Owner: ALL sheet numbers have effect targets. The new targets are DATA: wp/catalog/data/sheet_targets.json (id and
  meaning): stat:<str..cha> (ability score), hp_max, extra_hit_dice, bp_max, balance_max, balance_regen, spirit_max,
  mana_max, slots:<circle>, pool_max:<pool id>, comfort_max, comfort_rate_bonus, parry, max_dex, armor_skill_penalty,
  load_mod, reactions, base_slots, attention_per_cycle, crit_mult, iterative_penalty, dr, resist:<type>,
  spell_resistance, spell_price_discount. Older ones: ac, attack, damage, save, save:<id>, skill, skill:<id>,
  initiative, cmb, cmd, speed, crit_range, lucky, touch_armor, armor_slowdown_reduction, spell_penalty_mana,
  spell_failure_pct, twf_reduction, block_*.
- [OWNER 2026-12-23, package 83] Also: no_iterative (above 0: no iteration penalty), no_dodge (no dodge bonus to AC),
  cannot_be_flanked, maneuver:<id> (one of the ten maneuvers everybody has; combat.md "Standard attacks and maneuvers").
- Sources and stacking: ARCH/mechanisms.md#effects-and-targets (the package 16 text: ARCH/rules_archive.md).
- Ability scores: score = stored score + stat:<id> effects; the modifier and everything built on it follow. A stat
  effect whose value comes from a stat modifier or a formula reads the STORED scores (no loops, assumption Q118).
- Tests (test_pkg16a.py): +4 Str -> 14 / +2 / CMB 2; enhancement +4 and +2 -> +4; Con +4 -> HP 10; hp_max +5 -> 13,
  BP 4; mana 0/4 + 2 -> long rest 6; slots 2 + 1 -> 3; Ki 3 + 2 -> 5; armor penalty -3 + 2 -> -1 (never above 0).
- [OWNER, package 17, closes Q125] Also targets: pain_cap, pain_penalty_per_pain, damage_per_pain, item_hp and
  item_hardness (Effect.weapon = one item id, none = every item; read from statuses, feats, injuries, quirks and
  templates, not from item tabs, with no stat modifiers: Q127), morale_scale ("count morale X higher"),
  short_rest_heal, short_rest_bp, spell_cost, spell_overload, spell_armor_penalty_free (package 53, owner Q383: above 0
  the armor adds no extra spell cost; the normal circle cost is paid), mana_level, percent:<damage type>.
  Tests (test_pkg17.py): pain 10 dies at cap 8, alive at cap 12; pain 2 -> -2, per pain +1 -> -4; sword HP 10 + 3 ->
  13, axe stays 10; hardness 5 + 2 -> 7; scale 4 + 2 -> morale +3; free heal 3 + 2; circle 2 mana 3 + 1; overload 2 + 1.

## Formulas over sheet numbers, conditions, situational [OWNER, package 36, decisions 7, 8, 12, 13, 17]
Mechanism: ARCH/mechanisms.md#conditions, ARCH/mechanisms.md#situational-bonuses.
- An effect value may be a formula over other sheet numbers: level (lvl), the stat modifiers, bab, hp_max, mana_max,
  base_slots, pain, morale, balance_max, spirit_max, bp_max, comfort_max and tagged_base_slots:<tag> (the BASE slots
  taken by the items with that tag lying at the base: trophies of 2 + 3 + 2 slots = 7, not the number of items).
  "/" is integer division rounding down. Cycles are NOT blocked: one pass, a value read while it is computed counts 0,
  and the Sources dialog warns "cycle in formulas". The GM watches cheats.
- Tests: mana_max 25 -> mana_max / 10 = 2; skerde HP = min(base slots, 4 x level): level 1 with 10 slots -> 4.
- Condition of an effect: automatic ones the core can read (HP is max, BP is max, pressure = / >= / <= N, in combat,
  pain >= N) or manual ones (a checkbox with the condition text). No other automatic conditions. The effect counts
  only while the condition holds; the Sources dialog shows the condition and whether it holds.
- Situational bonuses (vs magic, vs death effects, mounted ...) are NEVER in a total: hovering the cell lists them
  ("+2 vs magic"), a small star marks the cell, the Sources dialog has a "situational" row.
- An unknown bonus type is untyped (stacks with everything); a view never raises (decision 17, closes Q245).

## Triggers [OWNER, package 36, decision 6]
Mechanism: ARCH/mechanisms.md#triggers-and-reminders.
- Any carrier (item, race, class, feat, spell, status, injury, quirk) may have triggers: a reminder text, an OPTIONAL
  action button (always pressed by the player) and a handled mark; unhandled reminders stay visible.
- Events: cycle_end, combat_start, combat_end, zero_initiative, level_up, short_rest, long_rest, hp_below_one, plus a
  MANUAL trigger = a button on the ability card (there is no "end of session" button: Q122).
- Actions (closed list): add_status(id), change_resource(id, n), add_reminder(text), add_pain(n),
  reduce_injury_points(n) (= OT, never below 0), run_command(name, params) from an allowlist (data).
  [OWNER, package 73] + add_injury_points(n), change_typed(id) (the player types what they rolled), and change_resource
  reaches every counter of "One-time changes" below, up and down.
- Test: cycle_end reminder "+2 comfort" with its button; unhandled stays visible.

## Reminders from effects [OWNER, package 38, decision 4]
- A carrier may hold a standing reminder (effect target reminder:<key>, its text in the locale files): it stands
  while its effects add up above 0; a condition makes it count only while it holds; a source that removes it adds -1
  (a buy-out). The automatic condition status_tag:<tag> holds while an active status carries that tag (the catalog
  status Bleeding has the tag bleeding). Test: Mordon Wall of Bones + Bleeding -> "bleeding x2"; bleeding off or
  the buy-out -> no reminder.

## Held by [OWNER, package 36, decision 14]
Mechanism: ARCH/mechanisms.md#held-by.
- Any ability / bonus may be held by another ability, an item or a quirk (or a text holder with a manual kept / lost
  checkbox). If the holder disappears the dependent gets a "not backed" mark and a reminder; nothing is removed
  automatically.

## Rule constants as targets, links shown both ways [OWNER, package 37, decisions 1, 5]
Mechanism: ARCH/mechanisms.md#rule-constants-as-targets.
- Every rule number that lives in data (wp/rules_data/constants.json) is also an effect target const:<id>: a source adds
  to it, or replaces it (the note "replace"). The Sources dialog lists such sources like any other. Test: the comfort
  rate base 5 + 50 -> a level-1 exchange gives 60 training instead of 10.
- Links are shown both ways: on hover "held by: X" and "holds: A, B"; a lost holder in red ("not backed"); the
  Feats tab lists a dependent under its parent ability; the link is set or removed by a command (journal, undo).
- damage_per_pain may be scoped to melee or ranged attacks (Ulstanger Rage: melee).

## Status window [OWNER 2026-12-08, package 56]
Mechanism: ARCH/mechanisms.md#statuses-and-ticks (package 56 lines). Owner words: "A STATUS WINDOW with a table that
pulls the character's EXISTING statuses and can be switched BY SOURCE: Класс, Заклинания, Квирк, Предмет (and the other
sources), plus the STATUS CATALOG, plus the owner's own saved source (for example "Союзники")."
- Menu Character > "Окно статусов...". Sources: active now, all statuses of the character, Класс, Раса, Заклинания,
  Квирк, Предмет, by hand / other, the player's own saved sources, the status catalog, the statuses of the spell
  catalog. One status of the sheet is ONE record: the Class tab, the statuses panel and the window switch the same one.
- A status of the catalog is applied to oneself with the duration ENTERED BY HAND (0 = its own duration); applied
  again it gets the new rounds (no second copy). "Просто таймер": the rounds and the text only, no effect on the sheet.
- "Сохранить как источник...": the status (or an inactive copy of a catalog entry) goes to an own source of the
  player. Own sources live in the CATALOG shared by all characters [OWNER, Q405 answer, package 57]: a user catalog
  file of the status kind (catalogs/statuses.json, the entry field own_source = the source name); a character whose
  status names an own source missing from the catalog is opened with a warning (never blocked).
- The hover of every row: the source, buff / debuff / timer, the state and the rounds left, the escape DC, the
  aftermath, the effect text and the effect lines.
- A status has: kind (buff / debuff / timer), escape DC (a text: an ability or a number; shown, never rolled), a
  one-time part applied ONCE at activation (temp HP of a status live with it and go when it ends), a duration in
  rounds or until ended, the aftermath.

## Filters and colours [OWNER 2026-12-17, package 72; closes Q457]
Mechanism: ARCH/mechanisms.md#statuses-and-ticks (package 72). Colours: UI/DESIGN_DECISIONS_2026-12-17.md.
- There is NO short / long filter. The statuses are filtered BY SOURCE KIND: class, race, items, feats, stances, spells,
  abilities, quirks, injuries, trainings, templates, rules, other; only the kinds that have statuses right now are shown,
  plus «Все». «Свои» (made by the player) and «Базовые» (basic conditions, e.g. «Фланкирован») always stand there.
- The kind comes from the source of the status; a catalog status says its kind itself (field source_kind); a status without
  any source is the player's own.
- The colour of the box depends on the kind. With room: picture, name, what is left; without room: the name alone.
- [OWNER, Q712 yes; queue task 80] A status is good, bad or neutral (Status.tone; "" = by its kind): a buff is good, a debuff or a condition bad,
  a stance, a switch of the damage, a timer neutral; own statuses: chosen in the form. A status taken before the field asks the catalog. Good is
  green with an arrow up, bad red with an arrow down; in the plain styles a coloured left edge. Tests: Bless good, sickened bad, a poison bad.
- Hover: the source, the end, the effects with their sources. Click: the status window. Pain stands among the statuses.
- [OWNER, package 87B] Always in sight: a status that an ability of the class, the race or a talent switches on (its source is
  a record of the sheet and it does something) stays in the list when it is off: grey, one click = on, with the price of its
  ability; it never goes into «Выключенные». Not: a plain mark, the aftermath of another status, conditions, spells, things
  put on by «+ Статус». The right button «Всегда на виду» changes it for one status (Status.standing "yes" / "no").
- Tests: Flanked + Haste + a class status + an own one: each filter shows exactly its one; the kinds shown = class, race
  (off on the sheet), spells, own, basic.

## How a status starts [OWNER 2026-12-17, package 72]
- By itself, when a spell, a consumable, an item or an ability that has a status is used. A CAST starts the buffs of the
  spell on the caster (from the Spells tab and from a quick button); a debuff lies on the enemies and starts nothing
  (Q500, the owner: yes for one's own cast; a buff from the story or another player is put on by «+ Статус» or «Применить к себе»).
  A spell learned by its name alone takes the status block of the catalog spell of that name.
- «+ Статус»: a ready one (catalog, «Базовые», spells, own) or a new own one: name, picture, effects, the end, what starts
  after it (Aftermath).
- A cast and its status are ONE record and one undo [OWNER, package 75]. [OWNER 2026-12-28, package 95 N3, replaces the question
  «На себя?»]: «Каст» is always on the hero himself and asks nothing. The small button «Другому» stands only where the spell gives a status,
  temporary HP or healing and may touch others (not range "personal", not target "you"): «Другому» = the cost only; a creature of the hero =
  the cost and the status on it, with the rounds and the numbers of the hero's caster level; a spell for many = ticks («Вы» and all
  creatures), one cost for all. More than the spell allows is not blocked.
- «+ Статус», a status of a spell: «Произнести» = the cost of the spell and the status; «Только эффект» = the status, free. The
  statuses of the character's own spells stand first, each with its effects.
- The Spells tab names the status of a spell and its effects; a click there = «Только эффект». There are no macros [OWNER]: a
  buff is a spell with its status. The basic conditions are not linked to the spells of the catalog by the program (Q512).
- A spell cast again while its status runs is paid; its rounds are RENEWED, never added: the length by the caster level of this cast
  (Q515) [OWNER, package 76]. Tests: 1 round per level, level 6: 6 rounds, 4 rounds later 2 are left, cast again: 6, not 8; again at
  level 9: 9. «Только эффект» does the same.
- Assumption of package 75: a cast whose status cannot start is still paid, with a warning.
- «Применить к себе» of a catalog spell (an enemy's spell on the character too): every status of its block with its real
  effects, a debuff included. A spell without a block gives a plain status with its name and N rounds.
- Tests: Shield cast on oneself: mana -1 circle cost, its status is on, one undo takes both back; Mage Armor «Другому»: only
  the cost; on the wolf: the cost and its status, one undo; «Только эффект»: the mana is untouched.
- Tests: Doom applied to oneself for 5 rounds: attack, saves, skills -2; a cast Mage Armor -> its status is on, a cast Doom
  -> nothing new.

## When a status ends [OWNER 2026-12-17, package 72]
- ONE field: a number of ROUNDS, or one of «Вручную», «Конец боя», «Короткий отдых», «Длинный отдых». Nothing chosen =
  «Вручную».
- The rounds run out: the status ends by itself. The end of combat / short rest / long rest: ends when that button is
  pressed; a button ends its own statuses; the long rest also ends the round ones (package 63) and those «до короткого
  отдыха» (owner, package 74, Q502). «Вручную»: by hand only.
- By hand it ends at once, without a question; undo brings it back.
- A running status that gets a number of rounds counts them from now.
- [OWNER 2026-12-23, package 83 D] One more end: "after N attacks". In combat every press of an attack (a free one too)
  counts; the status goes after the N-th. The special attack that gives the status does not count itself. Test: 2
  attacks: on after the first, off after the second.
- The older kinds stay for what already has them: instant, rounds asked when it starts, "more than 20 rounds = until ended"
  (package 58), keep_on_long_rest (Q498).
- Tests: 3 rounds: on after ticks 1 and 2, off after tick 3; five statuses with the five ends: 3 ticks, end of combat, short
  rest, long rest take one each, «Вручную» stays; the long rest alone takes the short-rest one too.

## Basic conditions [OWNER 2026-12-21, package 74, Q497]
The catalog «Базовые» has the conditions of PF1e, 31 of them (and «Уязвимость» of the owner, "Stacks of a status") (wp/catalog/data/statuses/classic.json); not "Broken" (items) and
not dying / stable (the state below 0 HP). A number stands as an effect where the sheet has a target; the rest is the text
of the status. Where RULES differ from PF1e, RULES win:
- Confused, Fascinated, Incorporeal: text only (Fascinated: -4 to Perception as a reaction is situational).
- Cowering: AC -2 and no Dex bonus. Flat-Footed: no Dex bonus to the AC and to the CMD. Pinned: AC -4 and no Dex bonus. The
  loss of the Dex bonus takes the dodge bonuses too, in all 8 cells of the AC; a Dex PENALTY stays.
- Deafened: initiative -4; the 20 % spell failure only for a slot caster (a mana caster has none, classes_magic.md).
- Staggered, Disabled: a standard action = 2 of the 3 actions (combat.md), so the maximum of the actions is 1 less.
- Energy Drained: ONE negative level: -1 to attack, CMB, CMD, saves and skills, HP -5 and HP max -5.
- Exhausted: Str and Dex -6; it ends in Fatigued (asked). Grappled: Dex -4, attack and CMB -2.
- Panicked: -2 to saves and skills. Prone: attack -4; the AC +4 against ranged / -4 against melee stands
  beside the number (situational).
- Helpless, Petrified, Unconscious: Dex IS 0. Paralyzed: Str and Dex ARE 0.
- "The stat IS n": an effect on stat:<id> with the mode "replace" sets the score whatever else adds to it; two of them:
  the lowest. The same mode as for a rule constant.
- Tests: Str 14, Dex 16: Exhausted -> 8 and 10; Helpless -> Dex 0; Paralyzed -> Str 0, Dex 0.

## Stacks of a status [OWNER 2026-12-23, package 81]
- ONE number per status (Status.stacks; 0 = 1). The player hangs any status 1-9 times (constant
  effect.status_stacks_max): the FIRST ROW of its right-click menu is 1 2 3 ... 9, the present number lit; one click
  sets it and closes the menu. No digit keys (they belong to the quick panel). From 2 the number stands beside the name
  everywhere ("Уязвимость ×2"). A command: journal and undo.
- Every AMOUNT of the status counts N times, multiplied INSIDE its own source; the rules between sources stay (two
  statuses of one typed bonus do not add, the larger wins). Damage and healing by rounds (numbers, dice "1d4" x3 = 3d4,
  restores) count N times too. One duration for all stacks; ending the status forgets the number.
- NOT multiplied: what is no amount (cells lost, flags, blocks, "all", a "replace"), one-time changes at the start,
  temporary HP they give, resources and attacks the status brings.
- A status whose formulas read "stacks" (cumulative, package 37) takes the same number from the row, and nothing is
  multiplied a second time. A spell cast again still only renews the rounds.
- Base status «Уязвимость» (module classic, «Базовые», debuff; until the combat ends, never by rounds): per stack
  damage taken +2 (defense.md: every hit and every status that deals damage by rounds, package 83) and the MAXIMUM of
  reactions -1 (never below 0). In combat its menu has «Снять одну
  (1 действие)»: 1 action (constant effect.status_shed_actions) takes one stack off, at one the status ends.
- Tests: two stacks, a hit of 1 -> 5 HP and 5 balance; DR 3: 1 + 4 = 5 -> 2; +1 x3 = +3; morale +1 x3 and +2 x1 -> 3;
  "1d4" x3, all fours -> 12; stacks 10 refused.

## A status for N attacks [OWNER 2026-12-24, package 84]
- A status without an end in time, shown «×N» (the mark of stacks): N attacks left, the numbers are NOT multiplied.
  Every counted attack takes 1; at 0 it goes; it stays over rounds; the end of the combat removes it. One press = one
  attack. «только в этом раунде» (off by default).
- Which attacks: «этого стиля / группы» (default for a technique that belongs to one) or «любые». An attack not counted
  takes nothing and gets nothing. A free attack takes nothing.
- While it takes away the iterative penalty, counted attacks do not move the iteration either.
- The player sets the number by hand in the status menu, any whole number; 0 removes.
- Test: attack (0), dragon (x3), attack 0 (x2), new round (x2), attack 0 (x1), attack 0 (gone), attack 0, attack -5.

## One roll to hit: True Strike [OWNER 2026-12-28 11:51, package 95R]
- «1 бросок» instead of rounds: gone after the next attack roll of the hero (weapon, ray, wheel, a free attack too); a maneuver without a roll to
  hit takes nothing. Several rolls in one press (two weapons, strikes, rays): only the FIRST has it.
- True Strike: insight, +5 for each full 5 caster levels, at least +5, in all rule sets; the number of the cast.
- Test: level 1 / 4 / 5 / 9 / 10 / 19 / 20 -> +5 / +5 / +5 / +5 / +10 / +15 / +20.

## One-time changes [OWNER, package 73; L2]
Owner words: "любой источник может влиять на любой. Снижать хп, давать дебаф (статус) по окончанию с другим статусом".
Mechanism: ARCH/mechanisms.md#hits-and-one-time-changes.
- The one-time part of a status (when it starts), of an item or a consumable (at every use) and a trigger action change ANY
  counter of the sheet up or down: HP, temporary HP, balance, BP, spirit, mana, overload, comfort, attention, training,
  experience, ОВ, morale (in combat), ОТ, pain, money, a class resource, spell slots of a circle, damage and drain of a stat.
  A number that is computed (AC, speed, maximums ...) is changed by an effect, not once (Q508).
- A row = what, how much (minus = take away), and a die if there is one: "1d8" = the program asks what the player rolled and
  adds it to the number; "-1d8" takes it away. The program rolls nothing. Not answered: a reminder with a button waits.
- Up: not above the maximum, nothing while the restoring of that resource is blocked. Temporary HP do not add up: the bigger
  stays. Down: not below 0; HP, morale and money may go below. Permanent pain stays.
- A one-time loss of HP is a change, not a hit: no reductions, no balance, no pain (Q507). Stat damage and drain go the
  way of every stat damage (balance, ОТ, pain).
- Example: a potion "HP 1d8, ОТ +3": the player rolled 6: HP 10 -> 16, ОТ 1 -> 4. Use and number = one undo.
- A status may start another one when it ends: "Aftermath" below; the other one may have its own one-time part. Example: a
  debuff of 2 rounds, after it a status with HP -4 once.

## Aftermath [OWNER 2026-12-08, package 56]
Owner words: "On end (manual or automatic) an AFTERMATH debuff can be applied (rage fatigue) ... it is an optional field
of the status / consumable ("после окончания: статус X"), with a switch whether it is applied automatically or asked."
- When a status ends - its rounds ran out at the tick, the player ended it, its rounds were set to 0, the end of
  combat, a per-round payment failed, an active switched it off - its aftermath (a status of the sheet or of the
  status catalog) is switched on for its OWN duration (automatic), or a reminder asks with the button "apply"
  (asked). An automatic aftermath that cannot start by itself (N rounds without a number, no charges) is asked.
  A deleted entry has no aftermath.
- A consumable (Разгрузка) may name an aftermath: it comes when the status of the use ends; a consumable without a
  status gets it right after the use.
- Example (owner): rage +4 Str, +2 temp HP once at activation, -2 AC, 6 rounds; started in round 1 it ends at the
  start of round 7; then "Утомлён" (catalog seed: -2 Str, -2 Dex) for 12 rounds (below). The example numbers are
  FIXED (the real rage scales with level): the player corrects them at level-up.
- Duration of the aftermath [OWNER, Q404 answer, package 57]: "the AFTERMATH duration = TWICE the number of rounds the
  source status ACTUALLY lasted (rage lasted 6 rounds -> Утомлён 12 rounds; rage ended by hand after 3 rounds -> 6)".
  Every active status counts the rounds it ran (the zero-initiative tick; an interrupted status counts the rounds it
  did run; switched on again it counts from 0). The status names the duration rule of its aftermath: its own duration
  (default), N rounds, until ended by hand, or "× прошедших раундов" (a factor; 0 = the rule constant
  tick.aftermath_lasted_factor = 2; the rage example: × 2). 0 rounds ran × a factor = 0 rounds: no aftermath (Q412).

## Spell status block [OWNER 2026-12-08, package 56]
Owner words: "A SPELL carries its status block in its OWN card: name, text, buff / debuff, duration formula (like the
damage formula, e.g. "caster level rounds"), escape DC (fields: ability or number, can differ per status)."
- A buff (Haste) has the button "На себя": on oneself for the rounds of its formula on the current sheet (the formula
  variable level = the caster level: Q403); its effects come from the catalog status the row names.
- A debuff (Entangle) is on enemies: there is no enemy list; the spell hover shows the effect; the player may add it
  to the statuses as a TIMER ONLY ("просто таймер"); the hover of the timer shows the rounds left and the effect.
- The statuses of a catalog spell are copied into the spell card when it is taken; the spell catalog statuses are
  also a source of the status window (an ally's spell: applied with the rounds typed by hand).

## Long spell statuses [OWNER 2026-12-09, package 58]
Owner rule: a spell status (and any status applied from a spell block) whose duration is MORE THAN 20 ROUNDS is
treated as practically INFINITE.
- When it is applied (the spell card "На себя" / "Только таймер", the status window, "Применить" of a spell catalog
  status) it gets the duration "until ended": no round countdown, no timer shown; it ends by hand.
- The hover says "Длительность: <the original text, e.g. 1 hour/level> (условно бесконечно)"; the original duration
  text of the spell is kept on the status.
- 20 rounds or less keeps the timer. The limit is the constant `tick.spell_until_ended_over` (20).
- Examples: Mage Armor (600 x level) and Bull's Strength (10 x level) are until ended at any level; Haste (level
  rounds) keeps its timer up to level 20 and is until ended at level 21+; Entangle (10 x level): level 2 = 20 rounds
  (timer), level 3 = 30 (until ended).
- A status of the plain status catalog (not a spell) keeps the rounds typed by hand (Q420).

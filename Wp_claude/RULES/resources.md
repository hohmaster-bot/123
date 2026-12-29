# Resources

## HP and temp HP [OWNER]
- Temp HP = a SEPARATE pool "HP on top of normal". This is why HP can look above max: store temp_hp as its own field,
  never hp_current > hp_max.
- Damage hits temp HP first. Absorbed part does NOT reduce balance.
- Example: 3 temp HP, 7 damage -> temp 0, HP -4, balance -4.
- [OWNER, package 4] Two kinds of temp HP:
  - from a buff: given for N rounds, they live as long as the buff lives; a buff "until end of combat" loses its temp HP
    at the end of combat [OWNER, package 8 R1]. Test: such a buff gives 6 temp HP -> 6 in combat, 0 after end_combat.
    An instant buff keeps nothing itself: its temp HP go to the "by button" pool (until the short rest);
  - "by button" (entered by hand): live until the SHORT rest; the end of combat does NOT clear them.
  The short rest clears all temp HP after its spends (rest.md).
- [OWNER 2026-12-28, queue task 40; the old order of Q23 is REPLACED] Temporary HP from different sources do NOT add up: the largest
  counts; only those whose text says that they stack are added to it (a flag of the effect "adds up", as for DR). The sources are
  the typed ones, the own effects (abilities, things, manual rows) and every status. The ones that do not add lie over each
  other: damage takes the same from each of them, so a smaller one does not come back after the larger is spent; then the
  stacking ones pay. A status keeps its own number: when the larger one ends, what is left of the smaller counts again.
  Tests: 5 and 8 -> 8; 8 and a stacking 3 -> 11; 8 and 5 after 4 damage -> 4 (4 and 1), the 8 ends -> 1. (model/test_p96r_temp)
- Temporary HP by dice («1d10 + level»): the die is no number of the sheet. It is thrown with the spell, or asked when the status
  starts; dice + the rest go to the status and end with it. Not typed = 0 and a reminder with a button.
- HP can go below 0.

## Damage pipeline [OWNER]
The ONE current order (all steps, data rules_settings.damage_order) is in defense.md "Damage pipeline" (package 22 B6).
What this section adds:
1. (Percent steps: defense.md, the old percent text of this list is REPLACED there.)
2. Flat reduction BY DAMAGE TYPE [OWNER]: one mechanism. "DR/-" is just the flat resist to PHYSICAL damage; fire resist etc. are other types.
   DR does not work on fire. Damage may have several components, each handled by its own type:
   fire sword hit = 8 physical + 3 fire -> physical part uses DR/physical resist, fire part uses fire resist.
   Overlap of two reductions on one component is not modeled for now. Before taking damage the player can pick which
   reduction applies (gear icon next to Take damage); a setting may allow summing them.
3. Temp HP.
4. Temp-HP analogs (e.g. racial: damage hits MANA first; others possible), in a configurable order.
5. HP (and balance, see below). Only the part that reaches HP touches balance.
Rounding [OWNER]: damage is never fractional; round UP (against the player). 10 dmg, 25% -> 7.5 -> 8.
Example (with the defense.md order): 10 fire, a percent reduction 50% -> 5, flat 2 -> 3, temp HP 0 -> HP -3, balance -3.
Spell Resistance is separate (vs spells, not a damage step).

## A hit from parts [OWNER, package 73; L1, UI/DESIGN_SYSTEM.md 10.3]
Mechanism: ARCH/mechanisms.md#hits-and-one-time-changes.
- ONE hit may have several parts. A part = a number and up to three tags: damage types (the 12), or a stat with a kind:
  "урон" (ability damage), "истощение" (ability drain), "иное". The owner's example: `2 | огонь | дробящее`, `1 | —`,
  `3 | Сила | истощение` with no reductions: HP -(2 + 1) = -3, balance -(2 + 1 + 3 x 3) = -12, Strength drain 3.
- Balance, overflow and pain are counted ONCE for the whole hit: balance 5 in the example: -5, overflow 12 - 5 = 7 -> ОТ,
  pain +1 (one hit = one pain). One journal line, one undo.
- Every part gets ONE reduction: the biggest of DR (when a physical type is among its tags) and the flat resistance of each of
  its types (Q119). The player may switch a reduction off for this hit (the gear). A part without a type gets no DR (Q504).
- "иное" = ability damage that does not touch the balance (Q505, confirmed by the owner, package 74).
- Stat parts go the same way as every ability damage (x 2) and drain (x 3), "Balance" below. They do not lower the combat
  maximum of the balance (Q450); the HP parts do, as any hit.
- Two forms of one window: simple (a number, Enter: every Enter is its own hit with its own pain, no type) and complex.
  The result is shown before «Применить» by the same command.
- The old single damage is the case of one part; its numbers did not change.

## HP by hand [OWNER 2026-12-21, package 74, Q507]
- A click on the HP number or its flask: a number (set) or +N / -N, with the box «Не начислять ОТ» (on by default).
- On: a plain change: no reductions, no balance, no ОТ, no pain. Off: a LOSS is an ordinary hit of that number without a
  type (the simple hit of the damage window); a gain stays a plain change. One journal line, one undo.
- A one-time "HP -N" of a source (a status, a consumable) stays a plain change.
- Test: HP 20, balance 3, -7: on: HP 13, nothing else; off: HP 13, balance 0, ОТ +4, pain +1.

## Balance [OWNER]
- Second bar next to HP, lost together with HP. Usually balance < HP max.
- Damage that would push balance to -1 or lower: +1 pain (per such hit, even if balance is already 0). Excess goes to trauma points.
- Restored at zero initiative (blocked while overload > 0).
- Trauma points: GM issues penalties for them unless removed otherwise (after session). Injury editor in Rest GUI [BETA].
- Balance FLOORS at 0 (never negative). Overflow = damage - balance. Pain +1 per hit with overflow > 0
  (also when balance is already 0). Overflow -> trauma points (ОТ). HP always loses the full damage.
- Example [OWNER]: balance 1, hit 10 -> HP -10, balance 0, overflow 9 -> trauma +9, pain +1.
- [OWNER 2026-12-10, package 61] Ability damage lowers the current balance by 2 x the points, ability drain by
  3 x. [OWNER 2026-12-14, package 63, Q440 changed] "истощение и урон наносит боль и ОТ": the part below 0 becomes
  OT and +1 pain, exactly like a hit (one ability damage / drain entry = one hit, Q450). Details: stats.md "Ability
  damage lowers the balance".
  Then hits of 1 and 1 (balance not restored): each HP -1, pain +1, trauma +1 -> totals HP -12, pain 3, trauma 11.
- Damage input: button "take damage" + optional DR/- and Resistance selector (by damage type) applied before the above.
  DR/Resistance come from the sheet's effects. [UI wish]
- [OWNER, package 16 D] Damage types are data (wp/catalog/data/damage_types.json): piercing, slashing, bludgeoning,
  fire, cold, lightning, acid, sound, force, positive, negative, pure (12; "water" does not exist, owner); DR works on the physical ones (piercing,
  slashing, bludgeoning and the old default "physical"). Effect targets: "dr" (value; Effect.note = bypass text: a
  physical damage type in it works, "DR bypass by type" below; cold iron, silver, magic stay narrative), "resist:<type>" (value), "spell_resistance" (value, shown
  only). take_damage applies them per part: the larger of DR (physical) and resist:<type> (one reduction per part,
  assumption Q119); skip=("dr", "resist:fire", "percent:fire") = the player's choice for this hit. The defense view
  lists every entry.
- [OWNER, package 17, Q115] DR: every DR entry has the flag "stacks" (default false). Total DR = the largest
  NON-stacking entry + the sum of all stacking entries. Example: DR 1/- stacking + DR 10/piercing: a slashing part
  gets 11, a piercing part only 1 (package 74). Resistances to elements (resist:<type>) NEVER stack: the larger wins.
- DR bypass by type [OWNER 2026-12-21, package 74, Q504]: "через дробь - способ игнорировать DR". DR works ONLY on
  piercing, slashing, bludgeoning; a part without a type gets no DR. An entry whose bypass text names one of these types
  ("DR 5/дробящее", also "bludgeoning" / "slashing" / "piercing") does not work on a part of THAT type; the other entries
  still count. Any other bypass text (silver, cold iron, magic, "-") changes nothing. The total on the sheet stays the one
  nobody bypasses. Several types named: each of them goes through [OWNER, package 75, Q510]; a part with two types goes through
  when one of them is named. The flat resistance to the type still works. The damage window names, before the hit, the DR
  that worked and every ignored one with its reason.
  Tests: DR 5/bludgeoning: 12 bludgeoning -> 12, 12 slashing -> 7, 12 without a type -> 12.
- Percent modifiers per element: see defense.md "Damage order and percent modifiers".
  Tests: DR 3, 10 physical -> HP 8 -> 1; 10 fire -> -2; resist fire 5 -> 3; 8 slashing + 3 fire with DR 3 and resist
  fire 2 -> 6 damage.
- Balance cap in combat [OWNER homerule, package 9, closes Q35; the stored snapshot accepted, Q54]: start of combat
  takes a SNAPSHOT of the balance max
  (armor + current BP + bonuses at that moment). During combat the cap changes ONLY by hits (below); it does NOT change
  from a max HP change (e.g. Con lowered), spending BP, taking armor off/on or any bonus change. End of combat
  recomputes the cap from scratch and clears the snapshot. Balance REGEN stays live (current Con etc.).
  Tests: snapshot 7 (armor 2 + BP 5); spend 2 BP -> 7; armor off -> 7; bonus +3 and Con 14 -> 8 -> 7 (regen 3 -> 1);
  a hit -> 6; end of combat with BP 3 and no armor -> 3.
  [OWNER, package 22 A3] While combat is active the balance never stays above the current cap: restores and
  manual sets are clamped to it (not refused). Outside combat the overcap rules stay.
  Hits: Each hit on the character lowers the cap by 1 until the end of
  combat, ONLY if the damage reached the balance (after percent, flat reductions, temp HP and analogs, HP were really
  lost). A fully blocked hit does not lower it. The current balance is NOT lowered by the cap drop. DoT does not lower
  the cap unless its effect has the flag "lowers cap". Counted only while combat is active; start and end of combat
  reset the counter. Example: balance 6/6, hit 5 -> 1/6, then cap 5 -> 1/5.
- Paying balance (maneuvers, abilities: command spend_balance) is a payment, not damage: the cap does not drop.
  More than the current balance cannot be paid: refused [OWNER, package 10, closes Q43]; for rare exceptions the
  player uses the "damage to balance" button.
- HP cost of an ability (command pay_hp_cost) [OWNER, package 9]: it lowers the CURRENT balance first, HP untouched;
  the part above the balance -> OT = the WHOLE overflow and +1 pain by the standard damage rules, exactly like
  "damage to balance"; it never lowers the cap [OWNER, package 10, closes Q41]. Test: balance 7,
  cost 9 -> balance 0, HP unchanged, OT +2, pain +1, cap 7; cost 3 -> balance 4, no OT, no pain.
- Empty-hand parry and damage to balance [OWNER]: parrying with an empty hand is allowed. The player sees that the
  enemy roll landed in the parry number (armor/parry layer, defense_layers.md) and presses "take damage to balance".
  Command damage_to_balance(amount): the damage goes straight to the balance; HP are not touched; percent and DR are
  not applied (the player types the number). If the balance would go below 0, the overflow goes to OT and gives
  +1 pain (like an ordinary overflow). In combat the balance cap drops by 1 if the balance really lost points.
  Examples: balance 6, damage 4 -> 2, HP unchanged; balance 2, damage 5 -> 0, OT +3, pain +1, HP unchanged.
- Heal/consumables without a special flag never exceed max; "over max" is an explicit exception flag on the effect.

## Pain [OWNER]
- Death at 8 pain (cap can be changed by race/class/feat -> must be editable).
- Pain is stored as a list of entries (amount, source, permanent or temporary); total pain = sum of all entries.
  Pain can be the price for activating an ability or an item.
- Death: total pain >= cap (default 8). The cap is changed by race, template, feat (e.g. 12; some have "pain gives no penalties").
- Pain penalty: -1 to ALL rolls per pain (saves, damage, attacks, skills, anything with a die), EXCEPT the lucky attack.
  Races may ignore pain or morale, or get a damage bonus per pain.
- [package 10, R6] Attack damage = Str mod by grip + pain penalty (-1 per pain) + race bonus (PainProfile
  damage_per_pain * total pain) + typed bonuses. Tests (numbers by hand from this text): Str -2, pain 2, +1 per pain
  -> -2 - 2 + 2 = -2; Str +2, pain 3, +1 per pain -> 2 - 3 + 3 = 2; the same without the race bonus -> -1.
- In the editor one pain entry can be turned into a status (change the property of one pain).
- Sources: balance overflow; ability costs; GM punishment; curses/injuries (permanent, not removed by rest);
  temporary (situational); +1 temporary pain per 3 FULL HP below 0.
- Temp pain from HP = floor(-hp / 3) when hp < 0, else 0. Computed live from CURRENT hp, adds to other pain.
  Examples [OWNER]: hp 0 -> 0; -2 -> 0; -5 -> 1; -7 -> 2; -12 -> 4. Heal -7 by 2 -> -5 -> 1 temp pain gone.
  Do not store it; derive on read (D6).
- Statuses at hp < 0 [OWNER] (player sets manually, no auto-switch assumed). They exist only while HP < 0: at HP >= 0
  there is no HP loss per tick and the state is cleared (healing to 0+, long rest):
  * "resting in negatives": unconscious, cannot act until healed to 0+. Loses 1 HP per tick.
    Tooltip: d100 roll of 90+ stabilizes (rolled outside).
  * "stabilized": lies unconscious, no HP loss. Replaces the two others. Text: "you are stabilized and unconscious".
  * "dying" (below) = acting while in negatives.
- "Dying" is the BASE acting state for everyone (player picks: dying / resting in negatives / stabilized).
  Dying: -2 HP per tick (hits balance as usual, overflow -> trauma). Actions: 1 clean (first slot); 2nd and 3rd cost pain if used.
  Concentration DC 20 (rolled outside): each success clears one more action slot, repeat until all cleared or first failure, no limit.
- Pain per painful action = 1. Spending actions marks slots; painful slots (beyond clean ones) highlight RED in dying.
  Player rolls himself; app only records spent actions. Example: move (1 action, clean) + special attack (2 actions)
  in base dying -> 2 pain at the end of the calc.
- Pain removal: rest / long rest options, rare spells, events.
- Diehard (checkbox) changes dying: 2 clean actions, 3rd still costs pain, HP loss per tick 0 (custom amount possible).
- Auto-stabilize (separate trait): player may always choose "stabilized" while negative.
- [OWNER 2026-12-14, package 63, Q426] "в статусах нет?": the status catalog has no such states (checked: core.json,
  classic.json, spells_auto.json), so the combat tab defense / state line has the control «Ниже 0 ХП:» (shown only
  while HP < 0): не выбрано / при смерти / без сознания, отдых / стабилизирован (command set_negative_state). The
  state changes the HP loss of the zero initiative tick (-2 dying, -1 resting, 0 stabilized; constant dying.hp_loss;
  Diehard as above). It is refused at HP >= 0 (it exists only below 0 and is cleared at 0+). Stabilized without
  auto-stabilize is set with a warning (the d100 90+ roll is made at the table; warn, never block). The statuses
  window shows the chosen state in «Активные сейчас» (and «Все»), source «Состояние». HP below 0 with no state
  chosen loses no HP per tick (unchanged; Q453). Tests: HP -3, dying -> a tick -> HP -5; resting -> -4; stabilized
  -> -3; HP 2, dying -> refused; healed to 0 -> the state cleared.
- [OWNER 2026-12-15, package 64, Q453 changed] "when HP drop BELOW 0 and no state is chosen, the program ASKS at once
  (the moment of the drop, any command that causes it: take damage, balance overflow, ability damage, a tick):
  «ХП ниже 0. Продолжаете сражаться (при смерти) или теряете сознание?» with the choices «При смерти» (default) /
  «Без сознания». If the question cannot be shown (quiet mode, tests, scheduled tick) the state becomes «при смерти»
  with a warning. «Стабилизирован» stays a later manual choice (package 63 control). The state is cleared when HP
  reach 0 or more (unchanged). So HP below 0 never stays without a state: a tick always takes the HP of RULES
  (−2 / −1 / 0)." Built: the command that leaves HP below 0 with no state sets dying and asks (a set value by hand
  too); «Без сознания» runs set_negative_state in the same undo step (one undo takes back the drop and the choice);
  no answer: dying + the warning «ХП ниже 0: состояние «при смерти» (−2 ХП за тик) ...»; the control «Ниже 0 ХП:»
  has no «не выбрано» any more (set_negative_state "" below 0 is refused, reason negative_state_needed); an old file
  with HP below 0 and no state ticks as dying. A dead character (pain at the cap) is not asked (assumption, Q454).
  A race / ability switch at_negative_hp other than dying ("Rule switches of races and abilities": status:<id>
  INSTEAD of dying, or nothing) keeps that rule: no state set, no question, no HP per tick (assumption, Q456).
  Tests: HP 2, damage 5 -> HP -3, asked; «Без сознания» -> resting, a tick -> -4; quiet -> dying, a tick -> -5;
  healed to 1 -> cleared; already below 0 and hit again -> not asked again.
- Damage UI [OWNER]: [Take damage][gear icon]; gear opens DR/- and Resistance selection.
- Some abilities ignore death for a couple of rounds (not modeled), some change the cap (modeled).

## Zero initiative phase [OWNER]
After everyone acted, in this order [OWNER]:
1. Durations: statuses lose 1 duration (expired ones are removed).
2. Balance restoration (if spell overload == 0) and the damage of the tick (DoT statuses, the dying / resting loss),
   in the order MOST FAVOURABLE for the player [OWNER, package 22 A4]: the order with the smallest overflow (OT, then
   pain) and then the highest final balance (Q150). Every order is tried up to 6 items (data tick.max_order_items),
   beyond that a greedy order (damages ascending, the regen tried at every place). Only the tick; ordinary commands
   apply at once.
3. Heals per tick (fast healing, regeneration; sheet numbers, effect targets fast_healing / regeneration, e.g.
   Неостановимое чудовище fast healing 2 x max circle) - package 55 [OWNER: "in the order best for the player with
   respect to ОТ"]: the program computes both orders, (A) the heals AFTER step 2 (balance regen, DoT, dying loss) and
   (B) the heals FIRST (then step 2; the dying / resting loss happens only if HP is still below 0 after the heal), and
   keeps the order with the lower ОТ, then pain, then the higher balance, then the higher HP; a tie keeps (A) (a heal
   before the damage is lost at full HP). Assumption Q398 (also: regeneration heals like fast healing).
   Tests (by hand, tests/model/test_pkg55a.py): HP 10/20, balance 0, bleed 3, fast healing 5: the bleed with no
   balance gives ОТ 3, pain 1 in both orders; HP 10 - 3 + 5 = 12 both: a tie, (A). HP 20/20: (A) 20, (B) 17 (the heal
   lost): (A). Dying at HP -4: (A) ОТ 5, pain 2; (B) +5 = 1 (not dying, no loss), bleed -> -2: ОТ 3, pain 1: (B).
   Regeneration 2 + fast healing 3 = 5 per tick (HP 10 - 3 + 5 = 12).
   Tests: balance 5/5, dying -2, bleeding -4, regen +1 -> -2, +1, -4 = 3, 4, 0: no OT, no pain (regen first would
   give 5, 3, -1: OT 1, pain 1); balance 3 (cap 5), regen +1, damage -4 -> regen first: 0, no OT; at the cap the regen
   does not go above it; no DoT: plain regen.
- DoT and regen last exactly their duration [OWNER]: N rounds = N ticks (bleed for 3 rounds hits exactly 3 times).
- Spell overload (from casting, B4 name) is a number: -1 per zero-initiative tick; at 0 it is gone. End of combat resets it to 0 [OWNER].
  Order inside the tick: the regen check uses the overload at the START of the tick, then overload drops by 1
  (overload 1: no regen in this tick, overload 0, regen in the next tick).
- Damage from the "dying" state and from DoT goes through temp HP and balance like an ordinary hit (temp HP and
  analogs first, then HP and balance; overflow -> OT and +1 pain).

## Spirit, mana, overload [OWNER]
- Everyone has: HP, balance, balance regen, spirit, trauma points. Spirit pays item activations (1 spirit per "day" = until the short rest, or 5 per "decade" = until the long rest).
- Spirit max [OWNER 2026-12-10, package 61; replaces "5 + 5 * Cha modifier"] = (level + Cha MODIFIER) * 5, never
  below 0, plus bonuses/penalties by source (owner: "(уровень + Хар) x 5", the old document confirmed; Cha = the
  modifier). Constant spirit.multiplier (5).
  [OWNER, package 9, closes Q33] Order: max(0, (level + Cha mod) * 5) FIRST, THEN the bonuses (race, class, feats,
  other; may be negative); the total is never below 0. Not typed in by hand.
  Tests [package 61]: level 1, Cha mod +1 -> 10; level 3, Cha mod +2 -> 25; level 1, Cha mod -2 -> 0; level 1,
  Cha mod -2 with bonus +3 -> 3; level 1, Cha mod +2 with bonus +3 -> 18; level 1, Cha mod -1 with penalty -2 -> 0.
- Casters (mage): mana instead of slots. Divine casters: slots.
- Mage cast cost: mana 1/3/5 by circle AND the same amount of balance. Gains X overload
  (X = casting time in ACTIONS, usually 2; spell duration does not matter) [OWNER, changed].
- Overload > 0 forbids balance regen. New casts add. Other sources add; player may raise it deliberately.
- Non-mage: slots, no balance loss, gets 2X overload. Must be changeable (rule may change).
- The overload value is computed by the formula by default and can be typed in by hand at the cast.
- Examples: mage casts a 3-mana standard-action spell (2 actions): mana -3, balance -3, overload +2.
  Non-mage same spell: slot spent, balance unchanged, overload +4.

## Class resources [OWNER]
- Class pools (Ki, Darkness, Paladin defense points + Holiness) look/work like HP, mana, spirit. Players define in editor/catalog.
- Rage-like buffs show charges left (2/3) and duration; duration ticks with initiative.

## Comfort [OWNER]
- Resource burned during play or exchanged for training. [OWNER 2026-12-10, package 61; replaces "Max formula
  5 + 5*level"] "максимум комфорта 10 (на начало цикла, игрок просто следит, чтобы потратить лишнее)": comfort max =
  10 (constant training.comfort_max) at every level, still changed by effects "comfort_max" (class/race/items).
  The exchange rate is unchanged: 1 comfort = 5 + 5 x level training (training.md).
  Tests: level 1 / 3 / 7 -> max 10; effect +2 -> 12; 13 comfort -> shown red (over max), never blocked.
- Chip goes red when current > max; player spends it down by the next session (see Over max).

## Comfort per fight [OWNER, package 38, decision 5; closes Q280]
Mechanism: ARCH/mechanisms.md#comfort-per-fight.
- A general rule for every character: during a combat the program keeps the largest absolute morale (combat
  pressure) reached; above 5 counts as 5. At the combat end: comfort = max(0, that value - 1), at most 4
  (|morale| 1 -> 0, 2 -> 1, 5 -> 4, 8 -> 4). The numbers (cap 5, minus 1, at most 4) are rule data
  (comfort.fight_cap / fight_minus / fight_max), so they are const: targets.
- The comfort is never added silently: the combat end leaves a reminder with a button "take +N comfort"; the
  button is a command (journal, undo); the next combat start forgets an unaccepted gain.
- The end of a combat says two numbers in the journal and in the combat log [OWNER, package 93]: «Бой окончен: мораль −2, ОТ за
  бой 3»: the MORALE of that moment (half of the scale + effects, the number of the screen, never the pressure) and the OT GAINED in this
  fight (package 94 C3): what an injury or attention takes does not lower it, an undo takes it back. The character keeps both
  until the next combat begins. A combat begun by an older version: nothing is said.
- [OWNER 2026-12-23] Mordon Banner of Blood (not Wall of Bones): 1 more off and at most 3 (2 -> 0, 5 -> 3); the buy-out
  brings the normal rule back.

## Over max [OWNER, confirmed]
- ANY resource (HP, mana, spirit, comfort, ...) may exceed max: usually consumable effects, sometimes narrative (rare).
- Normal gameplay (regen, healing, rest, tick) never raises above max: clamp.
- Manual set / overfill is allowed and must NOT be clamped. Design: two ops: restore(clamps) and set(no clamp, flagged over-max).
- Over-max is shown (red chip), not auto-trimmed. Comfort: player must spend down before next session
  (starts session at its start value); no engine enforcement, only the red indicator.
- Temp HP is still its own pool (see above); over-max HP is a different, rare case.
- So audit A054 (no clamp) is NOT a bug; A053 (crash on HP setter) still is.

## Base, attention, money -> gear.md / narrative.md

## Resource pools [OWNER, package 13 C]
Mechanism: ARCH/mechanisms.md#pools.
- A pool is a character-level counter (Ki-like): id (made by the program), name, max (a number or a formula, buffs.md
  "Formulas"), current (shown as is, also above the max, package 16 A6), restore: "short_rest" | "long_rest" | "combat_start" | "manual";
  restoring sets it to max (an over-max value is not lowered).
- Commands: add_pool (current = max unless given), edit_pool, remove_pool, spend_pool(pool_id, n) (refused below 0),
  restore_pool(pool_id). The short rest restores "short_rest" pools; the long rest restores "short_rest" AND
  "long_rest" pools (a long rest includes a short one) [OWNER, Q88]; start_combat restores "combat_start" pools;
  "manual" pools never restore by themselves. Default restore of a new pool: "manual" [OWNER, Q90 accepted].
- Statuses may pay their per-round cost from a pool (buffs.md "Per-round cost").

## Resources from sources [OWNER, package 68; L3, L5, Q461, Q464, Q467]
Mechanism: ARCH/mechanisms.md#resources-from-sources.
- Any source (a class or race ability, an item, a feat, a status) may ADD a resource, say WHERE it is shown and give
  ACTIONS on it. The hover of the resource names its source.
- Places: "resources" = the combat column (HP, balance / energy, spirit, mana, mana grab, reservoir, rerolls, class pools);
  "account" = the group «Учёт» under it (comfort, training, attention, the player's own counters); "class_tab" = the Class
  tab only; "reminder" = a reminder line only. The default place is in the data of the source.
- Narrative and monthly abilities are NOT combat resources (L3, owner: "это нарративное, а значит максимум напоминалка"):
  a resource that comes back per month, per operation, per cycle, or is narrative stands on the Class tab + a
  reminder line (Research of spells, Inspiration and Adoration of the muse); the rest in the column.
- Actions: spend n, restore n (never above the max), transfer between two resources with a ratio, one way or both
  ways. The cost in actions is shown only (a record), nothing is spent by itself. A transfer is refused when the giving
  side has too little or the getting side would go above its max (Q335). One action = one journal line, one undo step.
- The resource of an item lives as long as the character has the item; of a status while the status is active; it starts
  full unless the source names a start; an edit of the source keeps the current value. It is removed at its source.
- Rerolls (buffs.md "Rerolls") are an ordinary resource row of the column, shown only when the character has some; no
  block of their own. The mechanics and the numbers are unchanged.
- Own counters of the player (Q464): «Название (число)», an optional maximum; add, rename, change, reorder, delete; below
  0 refused, above the maximum kept and shown as over max [OWNER, package 69, Q485]. No game rule touches them.
- [OWNER, package 69, Q485] Comfort may go above its maximum: the part above it is drawn on the bar like temporary HP on the
  HP bar. Test: 13 of 10 -> a strip of 3.
- [OWNER, package 69, Q487] The resource of an item exists while the item is owned (bag included); Q488: «Обожание музы»
  keeps its monthly counter. Q486: «ОВ» means only «Очки времени» (narrative.md "Cycle end button (idea)"), attention is «Внимание».
- «Резервуар магии» (staff; "Обмен магической энергией производится одним действием"): mana <-> reservoir
  1:1 both ways, max = the wizard level.
- Tests: Clementine (level 1): mana 8, reservoir 0/1 -> 7 and 1/1 -> back 8 and 0/1; a second point in is refused;
  ratio 2:1: mana 7, gem 0/5 -> at most 3 gems (mana 1); level 3: the reservoir holds 3.

## Rule switches [OWNER, package 14 G]
Mechanism: ARCH/mechanisms.md#rule-switches.
- Character.rules_settings holds rule switches as DATA (easy to extend; every NEW rule constant or switch goes there):
  - ignore_pain: pain gives no penalties; the pain count itself stays (REUSES PainProfile.no_penalty: death by pain
    still counts);
  - ignore_negative_morale: a negative morale scale counts as 0 (a positive one still works);
  - speed_multiplier (default 1): derived speed = floor(speed * multiplier);
  - rest_regen_multiplier and rest_regen_bonus: the HP one rest command gives -> floor(gain * multiplier) + bonus,
    never above the max; nothing when the rest gave no HP (assumption Q99);
  - hp_regen_per_tick (default 0): HP healed every tick (honours block_restore hp);
  - overload_enabled (default true): when false a cast adds no overload and the overload never blocks the regen;
  - log_limit (default 0 = unlimited): the journal keeps the last N entries.
- Tests: pain 2 -> attack 0 (count 2); scale -4 -> 0, +4 -> +2; 1.5 -> 30 ft, 0.5 of 25 -> 12; short rest 3 HP with
  x2 + 1 -> 7; hp_regen_per_tick 2; overload off: no overload from a cast, regen not blocked.

## Journal [OWNER, package 14 H]
- One journal for everything: every command that CHANGES the character logs itself through the command base (dispatch):
  order counter, kind (item / item_damage / spell / damage / heal / status / charges / rest / injury / stance / combat /
  other), command id, short params, result, combat round (1 at start_combat, +1 per tick, 0 out of combat).
- Entries store ids and numbers only, no texts (the UI translates through wp/i18n). Old text entries load with their
  command id only. Read-only or softly refused commands (nothing changed) are not logged. No cap by default
  (log_limit 0). No revert.
- [OWNER 2026-12-15, package 64, Q448] "the Journal tab in Russian. Every journal line shows a Russian name of its
  command and its values by name, never the command id or raw parameters: e.g. «Получен урон: 3 (огонь)» instead of
  «take_damage (amount=3)», «Произнесено заклинание: Сон (круг 1, мана −1)», «Покупка: Грамотность (−100
  тренировки)». One i18n key per command (journal.cmd.<command>) with placeholders; the values through the package
  60 shown() (names of stats, resources, slots, statuses, items). A command without its own text falls back to a
  generic Russian line «<Русское название команды>: <значения по именам>», never English. Undo / redo keep working."
  Built: wp/app/journal_text.py; an entry also keeps the names of the records its id params name (LogEntry.names: a
  removed item still reads by name; user data, not UI text); spell names stay English (Q445); the time shows as
  «14.12.2026 23:08»; undo / redo read «Отмена: <name>» / «Повтор: <name>».

## Rule switches of races and abilities [OWNER, package 36, decisions 3, 17]
- A declared list in data (wp/rules_data/switches.json), read through one function: at_negative_hp (dying / nothing /
  status:<id>: HP below 0 turns that status of the character on instead of dying), death_pain_cap (= pain_cap),
  heal_percent (every heal by the Heal button is positive energy: -50 = half), exp_percent (-25 = a quarter less
  experience), pain_reduction (effective pain lowered by N, never below 0), natural_regen_percent (the HP of a rest:
  100 = double), injury_points_reduction (a trigger action: OT - N by a button).
- Tests: heal 10 at -50 % -> 5; xp 100 at -25 % -> 75; pain 3 - 2 = 1; a rest gain 3 at +100 % -> 6.
- Damage absorbers (classes_magic.md "Racial damage absorbers") may be limited to damage types and stand after temp HP,
  before HP: the static pool of an azana takes only electricity (7 electric -> the pool -7, HP untouched); mana before
  HP for a ragmal.

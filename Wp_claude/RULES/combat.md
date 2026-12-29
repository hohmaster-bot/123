# Combat

## Actions [OWNER]
- Swift (shift) 1, Move 1, Standard 2, Full-round 3, Complete round 4 actions. ("Shift" in the older texts = the swift action
  of Pathfinder: one and the same thing.)
- The price of a cast [OWNER 2026-12-28, queue task 40; 2026-12-29 21:27, package 99] = its casting time: standard 2, a full
  round ("1 full round", "1 full-round action") 3, ONE ROUND ("1 round", the summons) 4, swift EXACTLY 1, move 1, free 0;
  immediate = 1 reaction and no action; minutes and hours have no price in a fight, the program only says so. Several rounds:
  the price of this round (3) and a word about the rest. No casting time on the card = standard. The number of the spell
  itself and the number typed for one cast win. Data: `wp/rules_data/cast_times.json`. Tests: model/test_p96r_time.
- A cast of one round [OWNER 2026-12-29: "4 actions are split over the rounds"]: 3 actions (or what is left) in this round, the
  rest at once at the start of the hero's next round; until then "Casting: ..., 1 action left" stands in "Possible now" with
  "Break off" (what was paid does not come back). The creatures it calls come when the cast is finished [ARCHITECT]; its
  statuses begin at once (Q725). Warn, never block; the end of the fight clears it. Tests: model/test_p99_cast.
  Example: 3 actions, Summon Monster I: 0 left, 1 to go; the next round begins with 2 actions and the wolf.
- [OWNER, package 26 A] Actions are a resource: 3 per turn (data constant), effects "actions_max" add more (spells,
  abilities, items, statuses; typed stacking). They come back on the zero-initiative tick and at the end of combat.
  Attack records, maneuvers, quick buttons and spells show a cost in actions (the costs above are presets).
- [OWNER 2026-12-23, package 83 B; replaces "nothing is spent automatically"] In combat a press spends its actions by
  itself, one undo: an attack 1 (a two-weapon pair is one press), a special attack what it says, a standard maneuver 1
  or 2, a spell its casting time, a free attack 0. The number of a record can be changed. Not enough: the actions stop
  at 0 and it is said ("needed 2, had 1"); never refused. Out of combat nothing is spent. "Spend / give back an action"
  stay.

## Free attack [OWNER 2026-12-24, package 84]
A free attack is ALWAYS the ordinary attack with the weapon of the player's choice: no aimed, aggressive or special
attack through «Свободная атака», by no way (list, wheel, reactions, Lite). A feat that allows more is a special attack
with the price "0 actions, 1 reaction". A free attack takes nothing from a status for N attacks.

## Attack tag and iteration [OWNER]
- Options spent in own turn may carry tag "attack" (player sets tags himself, spells needing attack roll too).
- [OWNER 2026-12-22, package 79b: "-20 is the last"] The attacks of one round take +0, -5, -10, -20 (not -15); the
  fifth and every later one -20 too. As data: the step times the factor 0, 1, 2, 4 of the attack's number, the last
  factor stays (constant attack.iterative_factors). Paired (two-weapon) attacks: the penalty applies to both.
- [OWNER 2026-12-25, package 87B: "all attacks and spells move the iteration, except maneuvers that have none"] The tag stands
  from the start on every attack with a weapon, every spell and every ability with a roll to hit, of every class; a maneuver by
  its tick «Считается атакой». It takes the present penalty and moves the row by one (in combat); several rays of one press =
  one place in the row. No roll to hit (a line, a cone, only a save, a buff): no tag. The player changes the tag in the form.
  Test: five casts of any of the 92 spells with a roll: 0 / -5 / -10 / -20 / -20.
- Abilities without the tag take no iterative penalty.
- [OWNER, package 22 A5] A paired (two-weapon) combination is ONE action and ONE use: the iterative counter +1 per
  combination (not +2); the TWF table penalties stay. Test: a combination, then a normal attack -> -5, not -10.
- Some abilities/effects ignore the iterative penalty WITHOUT being tagged as an attack (effect flag, e.g. master bonus: one attack per turn has no [attack] tag).
- [OWNER, package 16 C] The iterative penalty is its own NEGATIVE line "iterative" on the attack, never typed by the
  player: Character.iterative_count = attacks already used in this round's series. use_attack(rid) (the "attack"
  button) adds 1; the zero-initiative tick (new round) and end_combat set it to 0; set_iterative_count(n) sets it by
  hand. Step: rules_settings.iterative_step (default -5, data) or the record's own iterative_step; effects
  "iterative_penalty" make each step smaller (a step never goes above 0). Penalty of the next attack = step * factor of
  its number (above). A status with ignores_iterative: no penalty. Effect.when_iterative is stored only (no formula yet).
  Tests: five attacks 0 / -5 / -10 / -20 / -20; reduction 2 -> 0 / -3 / -6 / -12; record step -3 -> 0 / -3 / -6 / -12;
  reset by the tick; manual set 2 -> -10.
- [OWNER, package 79b] The number of the next attack can be set by hand: four buttons beside the attack list (the
  penalties of the rule, the present one lit). In combat it moves by itself after each attack.
- [OWNER, package 79b] Copying: in combat copying an attack IS the attack (the text with the penalty of now, then the
  count goes on); out of combat copying counts nothing. A refused attack copies nothing. The program rolls no dice.
- [OWNER, package 79b] Free attack ("on a press on a reaction one can choose a free attack, then it takes no iterative
  penalty"): one reaction is spent, no iterative penalty, the count does not change; one weapon. Not qualified with the
  weapon = no free attacks (weapons.md). No reaction left = refused.

## Crit [OWNER]
- Notation 19+ / 20+ = threat range, x2. "x2/x3/x4" alone = crit on 20.
- [OWNER, package 17, closes Q113] Weapon mastery gives +1 crit range per "crit +1" pick, at most 3 picks (one in
  each tier: specialist, expert, master). Keen property or similar feat doubles the BASE threat range only.
- Item must store: base crit + modifiers from mastery and properties. Crit range must be modifiable by feats.
- [package 10, R8] The attack view shows the crit range: the weapon's base range, "keen" (item property) doubles the
  BASE range, each mastery pick "crit +1" and each feat effect (target "crit_range", for this weapon) widen it by 1;
  never below 2; next to the multiplier hint. Tests: dagger 19+ -> 19 (x2, hint +0); with "crit +1" -> 18; keen -> 17;
  feat +1 -> 18.
- The crit confirmation roll already includes bonuses and penalties (rolled by the player); the core does not touch it [OWNER].
- Tooltip only (house-rule note, no calculation) when confirming a crit: x2 -> +0, x3 -> +4, x4 -> +8.
  [OWNER 2026-12-24, package 87A] The tick «крит» throws this confirmation; see "Damage as a throw of its own".

## Lucky attack [OWNER]
- Separate die, no bonuses/penalties. Base 20.
- +1 (lowers threshold) up to 3 times from mastery, plus X where X = weapon enchant level.
- Class/race/feat/ability can add +N for a specific weapon.
- [package 10, R7] Such an effect has target "lucky" (with a weapon id = that weapon only; no weapon id = every
  weapon). The cap 3 is for MASTERY picks only, as written above [OWNER, Q60: keep as written]. Tests: enchant +2 -> 18;
  + one mastery pick -> 17; + a feat +1 for this weapon -> 16; a feat for another weapon -> no change; 4 mastery picks
  (forced) + enchant 2 + feat 1 -> 20 - 3 - 2 - 1 = 14. Never below 2.

## Attack records [OWNER]
- An attack record = weapon + chosen weapon group + grip (one hand, off-hand, two hands) + attack stat (default Str).
  One weapon may have several records (e.g. "Longsword + Long swords" and "Longsword + Heavy blades").
  Each record shows to hit, damage and parry with sources.
- Attacks are shown only for weapons held in the hands (doll: two hands, gear.md), plus the unarmed attack always.
- [package 78, assumption of the architect] A weapon in the hands without a record of its own (bought, picked up, made by the
  player) has an attack at once: the way of use with the highest mastery level (a tie: the first one; weapons.md "Ways of
  use"), one hand (two hands for a two-handed one), Str. It is computed, never stored; the first record the player makes
  for it takes its place. A shield gets an attack only by a record.
- Primary records: the player marks up to two records as primary (e.g. one per hand). A single record is primary
  automatically. Passive group bonuses (balance regen +1 etc.) come from the primary records. Two primary records
  with DIFFERENT weapon groups: their passive bonuses add up; the same group counts once [OWNER, Q16].
- Grip [OWNER, Q19]: a one-handed weapon may be held with two hands (Str x1.5) only if it is NOT a finesse weapon.
  A finesse weapon: one hand or off-hand only. A two-handed weapon: two hands only.
- Str to damage by grip [OWNER]: one hand 1x, off-hand 0.5x, two hands 1.5x of the Str modifier; a positive value is
  multiplied and rounded DOWN (mod 3: two hands 4, off-hand 1); a negative modifier is NOT multiplied (-2 with any grip).

## Two-weapon fighting [OWNER, verbatim]
"If you wield a second weapon in your off hand, you can get one extra attack per round with that weapon. You suffer a -6 penalty with your regular attack or attacks with your primary hand and a -10 penalty to the attack with your off hand when you fight this way. You can reduce these penalties in two ways. First, if your off-hand weapon is light, the penalties are reduced by 2 each. An unarmed strike is always considered light. Second, the Two-Weapon Fighting feat lessens the primary hand penalty by 2, and the off-hand penalty by 6. Double Weapons: You can use a double weapon to make an extra attack with the off-hand end of the weapon as if you were fighting with two weapons. The penalties apply as if the off-hand end of the weapon was a light weapon. Thrown Weapons: The same rules apply when you throw a weapon from each hand. Treat a dart or shuriken as a light weapon, and a bolas, javelin, net, or sling as a one-handed weapon."

| Case | Primary hand | Off hand |
|---|---|---|
| Normal penalties | -6 | -10 |
| Off-hand weapon is light | -4 | -8 |
| Two-Weapon Fighting feat | -4 | -4 |
| Off-hand weapon is light and Two-Weapon Fighting feat | -2 | -2 |

- [OWNER] Both attacks are ONE combination (one action, one attack tag). Class and race features may lower the
  penalty down to 0: effect "two-weapon penalty reduction" (a number; the final penalty is never below 0, never a bonus).
- Feat "Two-Weapon Fighting" (base) is in the catalog (default price 200, editable). II and III: training.md "Feats that count".
- An attack record has the toggle "combination of two attacks" (available with two weapons in the hands or a double
  weapon). A weapon takes 1 or 2 hand slots. When on, both attacks get the table penalties (feat? light/finesse off
  hand?). The second attack of a double weapon uses the lower damage row. The view marks which attack is the main
  hand and which the off hand.
- WHO IS FIRST [OWNER 2026-12-24, package 87B, stands above the table]: "with which weapon you begin, that one is thrown first";
  "the full Strength gets the weapon you attacked with first, less damage the second one"; "if one is light and the other not,
  it is counted as is best for the player". So: the weapon the attack is begun with = the FIRST (penalty of the primary hand,
  the whole Str), the other = the SECOND (penalty of the off hand, half of Str rounded down: +3 -> +1). The relief for a light
  weapon is given when AT LEAST ONE of the two is light, in whichever hand it is. Either weapon can begin. One press = both
  attacks, one action, one step of the iteration; the damages first weapon first, each also alone.
- A DOUBLE WEAPON [OWNER, owner_docs/combat_inventory.txt: "attacks of the left hand deal the full Strength modifier, not the
  half"]: in the double attack both ends do the full Str (x1, not x1.5); the second end is light and uses the lower row. A
  normal attack with it in two hands stays x1.5. A shield or two separate weapons are no double weapon.
- PAIRED WEAPONS AS A TECHNIQUE [OWNER 2026-12-24, 87B]: fields of Special: `pair_kinds` (both weapons of one of these kinds;
  "unarmed" = both bare hands; "any" = two of one kind), `pair_less` (the penalties of the table N less), `pair_free` (0 / 0),
  `pair_full_str` (the second one the whole Str). Both weapons must reach the level; no feat is needed, with the feat the better
  table is the base; never above 0. Where it works the cell "Double" of the wheel steps aside for it.
- Tests: Str 18: sword + axe begun with either -6 / -10 (feat -4 / -4); sword + dagger, dagger + sword begun with either
  -4 / -8 (feat -2 / -2), damage +4 and +2; staff -4 / -8, +4 and +4; two short swords, less 2: -2 / -6, with the feat 0 / 0.
- Attack records [OWNER, package 12 B; replaces the package 9 record kinds]: every attack record of an item is a
  main attack record (its own group, grip and stat). The item-bound "maneuver" records of packages 9-11 are removed;
  old files drop them on load (D1). With several records of one item, the record whose group changes the item's HP
  and hardness is the PRIMARY one, else the first (assumption Q76).
- Maneuver list [OWNER, package 10 design, closes Q44; built in package 12]: maneuvers live in a CHARACTER-level list,
  not inside items. Each has: name, description, required tags (weapon groups, weapon kinds, unarmed), attack
  modifiers (to-hit, damage, other bonuses/penalties), cost in actions and in balance. A maneuver is AVAILABLE when a
  weapon in the hands has any matching tag (a weapon is in many groups, e.g. a long sword in "long swords" and "heavy
  weapons", so both maneuver lists open). It uses the numbers of that weapon's main attack. Losing the weapon never
  deletes it: it is only unavailable (grey).
- Maneuver fields [OWNER, package 12 B]: id (made by the program), name, description, required_tags (weapon group ids,
  weapon kind ids = the catalog card id of the weapon, and the special tag "unarmed"), tag_mode ("any" default |
  "all"), modifiers (to_hit and damage numbers, untyped, plus an optional effects list in the usual effect structure,
  applied to this maneuver's attack only with the usual stacking), cost_actions, cost_balance, cost_spirit (package 83:
  the press pays them, see "Special attacks"), required_feat (optional feat id: unavailable unless the feat is owned; a
  feat's granted_maneuvers ids are shown on the maneuver as "granted by"), condition_tag, favorite, source (free
  label: style / class / feat), notes, extra (unknown future keys, kept on save/load, never interpreted).
  Commands: add_maneuver, edit_maneuver (any field), remove_maneuver.
- Weapon tags = all groups of the weapon (a shield without groups: Contact) + its own kind id. maneuver_view: for every
  maneuver, available yes / no; ONE ENTRY PER matching weapon in the hands (numbers differ per weapon): to-hit and
  damage = that weapon's main attack record numbers (BAB, stat, pain, the record group's mastery, enchantment...)
  + the maneuver's modifiers, plus the CMB of that record. "unarmed" matches while the unarmed attack is possible: no
  weapon (an item with weapon groups) in the hands. Unavailable -> reason ids: no_matching_weapon, feat_missing,
  unarmed_not_possible, no_attack_record.
- Assumptions (OPEN_QUESTIONS Q77-Q79): a shield or other item without weapon groups in the hand does not block
  "unarmed"; a matching weapon without any attack record gives no numbers (no_attack_record); a maneuver with no
  required tags fits any weapon in the hands and the unarmed attack.
- Tests: tag any / all; one weapon in two groups opens both; the weapon kind id is a tag; two matching weapons -> two
  entries (the expert one +3); numbers = main attack + modifiers; effects stack by type; unarmed with empty hands and
  refused with a sword; required_feat; weapon put away -> unavailable but kept; costs not spent; save / load with extra.
- What a combat STYLE can give [OWNER examples, package 12]: stances with restrictions, its own counters, maneuvers
  costing actions / balance / spirit with their own damage or number of attacks, changed weapon properties (finesse,
  free draw, damage die up), conditions on targets (vulnerability, burning), crit range overrides, start-of-round
  effects. These are intentionally NOT modeled: the player writes a maneuver with a name, cost, modifiers and a
  description and plays the rest by hand. The extra dict and the tags are the only stubs. Not built on purpose:
  automatic spending of actions / balance / spirit, stance restrictions, custom counters (like "Spark"), target
  conditions, start-of-round triggers, weapon property overrides.
- A style or an own weapon group made in the program [OWNER, package 79b: "a style with grades IS a weapon group"]:
  an entry of weapon_groups, a style only carries the word "style". Trained like any group: the same prices, levels and
  bonuses, nothing new in the numbers. The entry can carry maneuvers (each with the level from which it works; name,
  text, to hit, damage, actions, balance, spirit, reactions, effects), stances (as stance feats) and resources (pools).
  The group on the sheet brings them: a maneuver fits the weapons of the group (and an unarmed strike if so marked),
  below its level it is unavailable ("needs: <level>"); the group taken off = they go. They are edited in the group,
  not one by one on the sheet (the favorite mark and notes stay the player's). Costs stay a record, as above.
- Attack list [OWNER, package 10, closes Q37]: shows what is in the hands plus unarmed combat (all_attacks); the full
  list with unavailable records greyed out stays available (all_records). A "what is worn" tab with item pictures is
  an idea only (ROADMAP).
- Attack availability [OWNER, package 8]: setting the toggle is not checked against the hands; instead a record is
  AVAILABLE only while every weapon it needs is in the hands (two-weapon: both weapons, in either hand order; double
  weapon: the one weapon; an unarmed off-hand strike needs a free hand). An unavailable record tells which weapons it
  needs and what is in the hands (ids, the UI greys it out and explains, e.g. "in hands: sword A, shield A").
  Tests: A+B and B+A available; only A -> missing B; sword + shield -> missing B; double weapon in / out of hands;
  a weapon in the bag -> unavailable.

## Empty-hand parry [OWNER]
- Empty-hand parry and damage to balance [OWNER]: parrying with an empty hand is allowed. The player sees that the
  enemy roll landed in the parry number (armor/parry layer, defense_layers.md) and presses "take damage to balance".
  Command damage_to_balance(amount): the damage goes straight to the balance; HP are not touched; percent and DR are
  not applied (the player types the number). If the balance would go below 0, the overflow goes to OT and gives
  +1 pain (like an ordinary overflow). In combat the balance cap drops by 1 if the balance really lost points.
  Examples: balance 6, damage 4 -> 2, HP unchanged; balance 2, damage 5 -> 0, OT +3, pain +1, HP unchanged.
- [OWNER, package 78] A free hand gives no parry bonus. Parrying with a hand = «Урон в баланс».
- [OWNER 2026-12-26 20:40, package 93; changes package 78 "or with anything else"] Parried with a WEAPON: the damage goes into the weapon:
  -1 HP of the thing for every full hardness (hardness 11: damage 12 = -1, damage 22 = -2; the command hit_item). One way everywhere (package 94 C5):
  the damage window with the weapon chosen in the row «Куда» («Получить урон» in the full window, «Лайт», the wheel, the quick panel; or
  «Парировал оружием: ...» in the menu of the attack). With the bare hand: «Урон в баланс».

## Unarmed [OWNER]
- Unarmed combat is always available: the attack list always has the unarmed attack next to the weapons in hand.
- [OWNER, package 87A2] Its damage always has a die: a sheet without the card takes the dice of the catalog card (1d2 small, 1d3 medium).

## Natural attacks [OWNER, package 76 D]
- Claws, a bite, a tail, horns ... are NOT a doll slot. They are attack rows like the unarmed attack, given by a source: an ability
  or a feat (also a racial one) always, a status (a transformation) while it is on, an item while it is worn.
- Always ready, take no hands and need nothing in them; shown with the name of the source; never a primary record.
- The player changes every setting in the editor mode, and makes his own in the form of any source of his (the table «Природные
  атаки»).
- [OWNER 2026-12-22, package 77] Configured exactly like a weapon attack: ANY stat to hit, ANY stat (or none) to damage, ANY
  multiplier of that stat (0.5 / 1 / 1.5 ...). By the same rule as a weapon attack ("Attack kinds"): a positive modifier is multiplied
  and rounded down, a negative one counts once. Defaults: Str to hit, Str x1 to damage.
- The other settings of a weapon attack, given the same way (package 77): the kind (melee / ranged / thrown with their default
  stats), keen, finesse (with the Finesse feat), its own series penalty, the reactions it spends, the actions (shown only).
- Otherwise counted like a melee attack: BAB, pain, morale and the iterative penalty as usual. "Доп. урон" is shown beside, not
  summed. Crit 20 x2 unless the source says otherwise.
- [OWNER, package 78; closes Q517, Q518] A natural attack does what the player sets in its editor; nothing is preset. So:
  no weapon group (no mastery, no qualification) and no penalty for several natural attacks (Dragon
  tail says so itself, RACES_SOURCE.md).
- Dragon tail (Rahim): 1d8, the damage type is not given (Q517). The status of the tail (AC -2) stays a button of its own.
- [OWNER 2026-12-28 16:27, package 94B] A blow without a weapon is NOT a weapon, but it IS a natural attack, for every hero: what is
  given to natural attacks (to hit, damage, the touch AC of the first one of a round) is given to it; what asks for a weapon is not.
  Brass knuckles and battle gloves are weapons. An effect names natural attacks with weapon "natural".
- Transmutation (classes.md): "+ overload" to the damage of natural attacks is counted by the program (it was a situational bonus).
  Test: the mark is on, overload 3 -> 4: the unarmed strike +1 to hit and +1 damage, a staff +1 to hit and no damage.
- Tests: Str 16, Dragon tail -> +3 to hit, 1d8+3, crit 20 x2, available with a two-handed sword in the hands; used once -> the next
  one -5. Own claws with Dex 14: +2 to hit, 1d6+3 slashing, 1d4 fire beside, crit 19 x3.
- Tests (package 77): Str 16, Dex 14: Dex to hit and to damage +2 / +2; no damage stat +3 / 0; Str x0.5 = 1, x1.5 = 4, x2 = 6; Str 6 x1.5
  = -2; ranged +2 / 0; thrown +2 / +3; crit 19 keen = 17; own series penalty -3: +3, then 0; 1 reaction: the second use refused.

## Maneuvers
- CMB / CMD / SR (SR not added yet, trait of race/class/feat).
- CMD does NOT follow AC rules. CMB gets weapon-group bonuses and others.
- [OWNER 2026-12-14, package 63, Q439 closed: "keep as built"] The old document ББМ = ББА + Сил and БЗМ = 10 + ББА +
  Сил + Лов has no size; the program adds the size (and Finesse) as RULES say: RULES win, no change.
- Attack and CMB can use Dex instead of Str via option on the Attack/CMB or settings ("has finesse"):
  then the better of Str/Dex is used.
- Size (small/medium/large) affects attack, CMB, CMD.
  [package 10, R9] The attack roll gets the size modifier (the same number as the AC size layer).
  [OWNER, package 93, Q663] The general numbers of melee and ranged attack (Параметры, creation, Sources, Lite) count it too.
  Tests: model/test_p93_size.

## A maneuver that is an attack [OWNER, package 80, Q529]
A maneuver with an attack roll counts as an attack of the round: copying it in combat uses the present penalty (in the
number too) and moves the iteration, like a weapon attack; its price is paid by the press (package 83). Tick
"counts as an attack": on by default with weapon tags or a to-hit number, else off; the combat maneuver roll follows the
same tick. A free attack by a maneuver is not built.

## Size and speed [OWNER, package 11 C; closes Q57, Q66]
- The race (the character's race fields) holds the size: small | medium | large only, and the base speed in feet
  (default 20). The hand-typed size CMB field is removed (old files: dropped on read).
- Size modifiers: attack and AC small +1, medium 0, large -1. CMB and CMD small -1, medium 0, large +1 (opposite sign).
- Effect target "speed": typed bonuses / penalties from any source (items, abilities, statuses, feats), stacked by the
  usual rules. Derived speed = base + bonuses; encumbrance gives -10 ft (gear.md). Speed is not a roll: no pain, no morale.
- [OWNER 2026-12-28, queue task 40] The size as an EFFECT = so many steps up or down (target "size_step"; "size_category" of package
  89B only up). Hit, AC, CMB, CMD and the dice of the weapons follow from the size alone: a status never writes "-1 to hit" beside
  it. The own size of the hero is no bonus: a large hero enlarged is huge. Several enlargements: the largest; the largest up and
  the largest down are added with their signs. "Becomes large" (target "size") of a status is
  an enlargement too: with Enlarge together still large; of a template it is the own size.
  Smaller than small = tiny: hit and AC +2, CMB and CMD -2 (Pathfinder; Q706). Beyond huge nothing changes any more (Q706).
  A creature: the numbers of its card are those of its own size, the difference is added; the first die of its blows changes.
  Tests: model/test_p96r_size: Enlarge on a medium hero of 10 / 10: hit -1, AC 8, CMB 2, CMD 11.
- One move = 1 action.
- Armor slowdown: REPLACED by gear.md "Armor" (package 12, Q72): the worn armor's speed_penalty_ft lowers the speed,
  minus effects "armor_slowdown_reduction" (the old line "stored but not counted" no longer applies).
- Tests: BAB 2, Str/Dex 12 -> (attack, AC, CMB, CMD) small (+1, 12, 2, 13), medium (0, 11, 3, 14), large (-1, 10, 4, 15);
  base 20; +10 ft item -> 30; -5 ft status -> 15 (inactive: 20); encumbrance -> 10.
- CMB / CMD in the sheet [package 10; Q58 and Q59 answered in package 12]:
  CMB = BAB + Str mod (with the Finesse feat: the better of Str / Dex) + size CMB mod + bonuses with target "cmb"
  + pain + morale (CMB is a roll). This is the general CMB without a weapon.
  CMB per attack record [OWNER, package 12 C, Q58]: every attack record view also shows its CMB = the general CMB
  + the record group's mastery attack bonus (the same "attack +1" picks the record gets). The UI may use either or
  both; a maneuver view shows the CMB of the matching weapon. Tests: two swords, one with mastery +3: CMB 7 and 4,
  general 4; with pain 1 and morale scale 4 in combat: 8, 5, 5.
  CMD [OWNER, Q59] = 10 + BAB + Str mod + Dex mod + size CMB mod + bonuses with target "cmd"; no pain, no morale.
  Tests: BAB 3, Str 16, size large (+1), +2 -> CMB 9 (pain 1 -> 8); Finesse and Dex 18 -> 8; CMD 10 + 3 + 3 + 2 + 1 + 1 = 20.

## Spells damage
- Standard PF, but dice damage is affected by morale and pain. Editor unfinished [BETA]:
  level-scaled damage, damage types, areas, range.

## Special attacks [OWNER 2026-12-23, package 83 C]
- A maneuver record with its own way of pressing. Fields: the roll ("attack" / "CMB maneuver" / "no roll"); with what
  (weapon tags / unarmed / natural / anything, and only some weapon kinds); the stance it needs; the damage (of the
  weapon / plus dice / own dice only / none), dice steps, Str on own dice, the type; wider critical; strikes, fewer or
  more with a penalty, "once per natural attack"; extra strikes "if it hit" with an own number (added to the penalty,
  never instead of it); no iteration penalty / does not move the iteration; price: actions, balance (or all of it),
  spirit, mana, reactions, a resource (or all of it), charges; it gives: a resource, balance, a status on oneself; the
  enemy's save with a DC (a formula); text "if it hit"; "offer at the start of combat".
- A press: the text of the roll is copied, the price is paid, what it gives is given, in combat the actions are spent and
  the iteration moves. One undo. A special attack that cannot be paid is refused (the one exception to "warn, never
  block"); it is grey with the reason in words.
- Seen under its weapon in the attack list (folding "Special: N"), in the outer circle of the wheels, on the quick panel;
  a record with the roll "CMB" or "no roll" stands with the maneuvers.
- "No roll" [package 91]: it throws its own dice or nothing, never the damage of the weapon (shipped: 20, own dice 4). The tick "heals"
  (`Special.heals`): the text says healing and no bonus or penalty of the damage goes with it.

## Standard attacks and maneuvers [OWNER 2026-12-23, package 83 E]
- Shipped as data, not copied onto the sheet, nothing to buy or delete; every rule set.
- For every weapon: "aimed attack" (1 action): -N to hit, +N to the lucky attack (its number goes down by N); N = 1,
  from level 4: 2, from 8: 3, every 4 levels (constants way.aimed.*). "Aggressive attack" (1 action): an ordinary attack;
  you get a status -2 AC for 1 round (used again: renewed, not added); text "two raises on this attack: a chance of a
  critical". No "all natural attacks".
- Ten maneuvers against CMD, all with the tag attack (they move the iteration): trip 1, disarm 1, bull rush 1, feint 1,
  overrun 1, sunder 1, grapple 2, dirty trick 2, drag 2, reposition 2 actions (wp/rules_data/maneuvers.json).
- The number without a weapon = the general CMB (all statuses) + effects "maneuver:<id>" (typed stacking, one pile with
  "cmb") + the iteration. With an armed thing: the same + the mastery attack bonus of the group it is used with + effects
  limited to this weapon; a weapon one is not qualified with: -4. An effect limited to a weapon counts only with it.
  Test: BAB 2, Str +2, medium: CMB 4; trip 4, with a sword (mastery +1) 5, a fist (qualified) 4, an axe without the
  qualification 0; +2 to CMB: 6 / 7 / 6 / 2; +2 to trip on the sword: sword 7, others unchanged; second attack -5.
- [OWNER 2026-12-28 13:08 "partly", package 94B; the list as in PF1e] The enchantment +N of an ACTIVATED weapon counts for trip, disarm
  and sunder made with it (type enhancement: it does not add up with another one); the other seven do not get it, a masterwork +1 is no
  enchantment. Test: the sword above with +2, activated: trip 7, disarm 7, sunder 7, bull rush 5; not activated: trip 5.

- [OWNER 2026-12-24, package 87A M7] A technique may have: its own step of the series (-4: 0/-4/-8/-16 for THIS press, the
  others keep -5); the first press of a round outside the series (no penalty, the count stands), by kind of weapon; "how many
  targets" (1-10, one press, one price, one attack of the series); a bonus that grows with every use in the round (+2, +4,
  +6); always the maximum of its dice; a second number «при условии» in words, never added silently. A status may limit the
  penalty of the next attack ("at most -2").

## Styles: level lines and the stance of a style [OWNER 2026-12-23, package 83 D]
- A style / weapon group has level lines: level, weapon kinds (optional), "only in the stance", effects, text, a trigger
  (optional). From its level a line works by itself while a weapon of the style (or of the kinds) is in use: its effects
  have the source "Style: <name>".
- A style may say "works only in the stance": without the active stance its special attacks and lines are off (single
  ones can be excluded).
- The resource of a style is an ordinary resource; it changes only by hand and where a special attack says.

- Three styles of Ranniag ship in the catalog [OWNER 2026-12-24, package 85] (the documents of the owner; active only
  in the rules «Ранниаг»): Mē liquescit (hand to hand, the counter Искра), Nīnia Agit (wand and instruments, the
  counter Ритм), Semper Elīgit (bows and CQB). Data: wp/catalog/data/weapon_groups__ranniag.json. A technique or a
  line may have «до уровня»: an improved one replaces it. A counter may have its number for the start of a fight.

## Start of combat [OWNER 2026-12-23, package 83 D]
- At the start of a combat a quiet strip (not a window) stands at the top of "Reminders" (opened by itself even when
  folded; in Lite the panel "Reminders", or the panel "Fight" on a page without it): "A fight begins: use, if you can".
  Buttons: stances (style stances first, with the price), class abilities and special attacks with the tick "show at the
  start of combat", the reminders of the event combat_start. A pressed button is marked. It goes away by itself with the
  first attack / maneuver / spell, the first zero initiative, the end of combat, or its cross. Nothing to offer = no
  strip.

## Stances
- Special feats with checkbox. ONE active stance per character [OWNER, package 13, Q81]: classic (class) stances are
  ordinary stance feats.
- Attack records, maneuvers and feats may carry charges and a cooldown (gear.md "Charges and cooldown", package 14 B).
- Example: "defensive": +2 dodge, -4 attack (flat). Player toggles by hand at fight start.
- No automatic stance prerequisites.
- [OWNER, package 12, Q74; replaces earlier stance notes] A stance is a FEAT with the flag is_stance. The character
  has one field active_stance (a feat id or none). Command set_active_stance(feat id | none): refused when the feat
  is not owned or is not a stance. A stance feat's effects apply ONLY while it is the active stance; ordinary feats
  always. No lock flag and no combat rule: the player decides when to change it; end_combat does not change it.
  Removing the stance feat clears active_stance. Stances are NOT statuses in the container. The derived view lists the
  stances and the active one (the UI gives stances their own visual element).
- [package 13, Q82] Style "Me Liquescit" (no dodge bonus to AC, cannot be flanked) is expressed with block effects
  (buffs.md "Block effects"): block_bonus {type dodge, scope ac} + cannot_be_flanked on the stance feat. Test: Dex 14,
  dodge +1, shield 2: stance off -> front 15, flank 10 [OWNER 2026-12-23: flanked loses the dodge]; stance on ->
  front 12, flank 12.
- [OWNER 2026-12-23, package 83 D] A stance can have a price, also a choice ("10 spirit / 1 BP / 4 mana": a small
  question which); it is paid when the stance is taken. Changing the stance in combat costs no action, no warning.
- Tests: the stance effect applies only while active; switching stances; refusals (not owned, not a stance); removing
  the feat clears active_stance; end_combat keeps it; the view; not in the container.


## Attack kinds [OWNER, package 17, part of Q122]
- A weapon card (Item.attack_kind) and an attack record (AttackRecord.kind, "" = the card's) are melee | ranged |
  thrown. Defaults are data (rules_settings): ranged = attack with Dex, NO stat to damage; thrown = attack with Dex,
  Str to damage x1; melee unchanged (Str by grip x1 / x0.5 / x1.5, Finesse rule).
- Record overrides: stat (the attack stat), damage_stat ("none" or a stat id), damage_mult (a number). A positive
  stat modifier is multiplied and rounded down, a negative one counts once as is. This replaces the old "own damage
  stat and multiplier".
- Tests: Str 16, Dex 14: bow (ranged) -> Dex, damage 0; dagger (thrown) -> Dex, +3; sword one hand +3, two hands +4;
  bow with damage_stat str -> +3; sword damage_mult 2 -> +6; thrown with Str 6 -> -2.

## Reactions [OWNER, package 22 A2]
- Reactions are a resource with the fixed id "reactions": max = the bought reactions (start 1; +1 for 200 * the new
  number, training.md) + effects "reactions"; what counts is the number of SPENT ones [OWNER 2026-12-23, package 81]:
  present = max(0, maximum - spent). A penalty of a status (Уязвимость) lowers the maximum only: 1 of 1 -> 0 of 0 -> gone:
  1 of 1; spent, then the penalty, then gone -> 0 of 1 (it does not come back by it); 2 of 2 -> one: 1 of 1, two: 0 of 0.
- spend_reaction(n) (readied attacks and others: the player presses; refused at 0, reason not_enough_reactions);
  free_attack(record) = a free attack on one reaction (above, "Attack tag and iteration"); restore_reactions (manual, edit level). The zero-initiative tick (a new round) and the end of
  combat bring them back to max.
- Attack records, maneuvers and feats may carry cost_reactions: an attack record spends them in use_attack (refused
  when not enough); a maneuver is shown unavailable (reason not_enough_reactions); a feat keeps it as a record.
- Tests: start 1/1; spend -> 0, again refused; tick -> 1; 2 reactions for 400; an attack of opportunity record costs 1.

## Damage roll and pain [package 22 B5]
- The damage roll is a roll with a die: the pain penalty and morale apply to it, like to the attack roll
  (resources.md "Pain", defense.md "Morale").
- [package 25 F] Spell damage as data: components {dice count (formula, may use level), die size, flat
  (formula), damage type (one of the 12), area (single / cone / line / burst / other), range, save, save effect}.
  The spell view gives them for the caster level with the pain penalty and morale of the damage roll; the app
  never rolls dice.

## Damage as a throw of its own [OWNER 2026-12-24, package 87A M6]
- Setting «Урон»: by its own button (default, the same in every rule set) or together with the attack. Apart: a press on
  an attack throws the attack and the lucky attack and pays its price; the damage button throws ONE text with everything
  ticked. A miss = nothing pressed, nothing paid. The numbers of the damage are those of the moment of the attack.
- A switch of the damage (a status with the field `strike`): every die at its maximum; the whole damage x2; more dice; actions
  back, morale, a status, a resource; a price, uses, "works only if", which attacks. On = in the next damage, wherever it is
  thrown from. A switch with a price is paid by the throw and goes off; a free one stays on. First the maximum with all
  bonuses, then x2; the x2 takes the add-ons too. Tests (3d6+9): `3d6+9`, `(3d6+9)*2`, `18+9`, `(18+9)*2` = 54,
  `(3d6+9+1d8)*2`.
- NO CRIT IN THE PROGRAM [OWNER 2026-12-24, 87B, replaces the tick «крит» of 87A: "I would forget the crit and remove it, too
  much trouble. Write into the description of the attack that the confirmation is such and such, and that is all"]. The line of
  an attack says «крит 19-20 ×2, подтверждение +0» (×3: +4, ×4: +8); the player throws it himself; no damage is multiplied.
- Several strikes or targets: «Попало: 1 2 3», the damage that many times. A new round takes the last attack away (the
  combat log still throws its damage again).
- Together (the old way): the free switches that are on are in the first damage; the ticks throw a new one «вместо прошлого».

## Reading the own throw [OWNER 2026-12-28 12:42, 13:07, 17:46, package 95R]
- Only the player's own message, sent by the program a moment ago, only while the setting «Читать результат моих бросков» is on. Not read =
  one message, nothing happens by itself. The number stands beside the weapon for the round and in the combat log: «18 + 5 = 23».
- The confirmation of a crit is thrown ONLY then: the natural d20 lies in the crit range of that attack = at once 1d20 + the bonuses of the same
  attack + the hint (×2 +0, ×3 +4, ×4 +8), for each strike of a press by itself. It costs no action and does not move the iteration. The
  crit does not multiply the damage (above, "NO CRIT IN THE PROGRAM").
- «КД врага» (empty at first, emptied at the end of the fight): the total at or above it = «Попал», else «Мимо»; the same for the
  confirmation. Only words: no damage and no HP depend on them. A natural 20 or 1 has no word of its own here (Q689).
- Lucky: read at or above its number = «Счастливая!». Temporary HP and healing of the hero: the number read is written in, one undo with its throw.
- Tests: die 19, crit 19-20, +3 -> confirmation 1d20+3; ×3: die 20 -> 1d20+3+4; AC 21: 22 hits, confirmation 21 yes, 20 no.

## The look of a throw in the chat [OWNER 2026-12-28 23:38-23:42, package 95]
- One message of several lines, without the name of the hero: the thing and its way («Длинный лук, меткая»), then a line for each throw
  with a dash: «Попадание - [[..]]», «Урон - [[..]]», «Счастливая 18+ - [[..]]»; two strikes: the block 1, then the block 2. Damage thrown
  alone says so in the head and names its kinds: «Колющий - », «Огонь - ». A creature says its own name: «Волк: укус».
- The crit stands in words (the last line) only while the results are not read. The distance is not written for weapons.
- Spells: right under the name «КС 16 (Воля половина), CL 6»: the DC only of a spell with a save, the caster level always, also when the
  spell throws nothing. Abilities: the DC alone. A half of a damage (rounded once) stays ONE box: its kinds are not split.
  A save marked «harmless» has no DC in the chat (Q697, 29 December): «Will negates (harmless)» = no DC, «Will half (harmless) or Will half» = Will half.

## Miss chance on the hero [OWNER 2026-12-28 12:42, package 95R]
- The effect `miss_chance` N (percent) of a status or a thing: a button «Промах N %» in «Можно сейчас», with the largest N; it throws 1d100, 1-N =
  the enemy missed. Never counted in a damage or the AC. Blur 20, Displacement 50, Entropic Shield 20 (ranged only, in words), Shield of
  Darkness 50, Concealing Amorpha 20 and greater 50. What depends on the light or the place stays text.

## Movement [OWNER 2026-12-24, package 87A M1-M5]
- Counters of the round and of the last round; a new round: last = this, this = 0; the start and the end of a combat: 0, 0.
  «Движение» = 1 action, +1. A step of 5 feet is no movement here. Out of combat nothing is counted.
- The mark «движение» on a technique, an ability with a button or a spell: its press is one movement too (its actions stay
  its own). The movement INSIDE a technique counts only from the next press on: the numbers are read before the press.
- A status may end by a movement. Conditions: `moved_ge:N` (this round), `still` (none in this and the last round).
- Tests: two movements 2 / new round 0 and 2; +4 with moved_ge:1 on a marked technique: first press +0, the second +4.

### The ways of moving [OWNER 2026-12-24, package 87A2 D; his document of actions]
| Way | Actions | A movement | What else |
|---|---|---|---|
| Движение | 1 | yes | up to the base speed |
| Шаг | 1 | no | 5 feet |
| Шаг из зоны угрозы | 1 | yes | the same step out of a threatened cell |
| Встать; Ползти; Сесть / слезть | 1 | yes | |
| Разбег | 2 | yes | until the end of the round «+2 к атакам по выбранному противнику» (words, the player adds it) |
| Бег | 3 | yes | no dodge bonus until the start of the next round |
| Ускользание | 3 | yes | double speed |
- One press = one movement, whatever its price. «Кувырок», «Сальто» and the reaction «Кувырок (движение)» are words with the
  button «+1 движение» (no actions). A teleport is no movement; the tick in the form of a spell stays for the player.
- Tests: ui/test_p87m2.

## The wheel of the attacks [OWNER 2026-12-24, package 87B; replaces the shape of 87A]
- From the inside: the MIDDLE = the last attack again (before the first: the ordinary one); the ring = every attack of ONE thing
  (ordinary, double, aimed, aggressive, the techniques: marked ones first, what cannot be paid last and grey with the reason).
  The middle and every cell have three parts: the big one = attack and damage at once, "+5" = only the attack, "Damage" = only
  the damage. What does not exist (no roll, no damage) leaves its place to the other part.
- Behind the cell under the mouse ONE ring, only for a boost and only what it changes: of the damage alone one part ("+1d8"), of
  both three ("+9" / both / "Damage"). A boost that is switched on already is in every throw and has no part. What a boost costs
  is paid by the press that throws the damage. Status.strike `hit` = a number to the attack.
- The mouse wheel or the right button = the next thing in use NOW: right hand, left hand, natural attacks, the fist. Free. What
  is not in the hands is not here. The middle button = the star, out of the wheel, the copy, the free attack.
- One look everywhere: the picture of the weapon left (accent colour), beside it the picture of the technique (`Maneuver.icon`,
  or the player's own file, else its weapon), under them the name. 8 attacks a page, more by the last cell.
- While the key is held a click does not close the wheel, and after a click letting the key go does nothing more. Letting go
  over a part = its throw, over the middle or over nothing = nothing.
- A spell with a roll to hit in the wheels of spells: the same three parts.

## Dice: who rolls [OWNER, package 42, decision 1]
- The program never rolls dice, with ONE exception: damage from statuses (e.g. bleeding d4) may be rolled by the
  program. Damage dice of items and attacks are TEXT only, never rolled.
- Today (checked in package 42): a status deals a fixed number per tick (the status field per_tick_hp: below 0 = HP
  lost every tick, paid in the tick order of buffs.md / resources.md); nothing is rolled; the shipped Bleeding has 0
  (the player sets the number).
- [OWNER package 44, decision 4] Status damage dice: a status may carry per-tick damage as dice text ("1d4",
  "2d6+1"; field per_tick_dice). The program rolls it at each zero-initiative tick, applies it like the fixed
  per_tick_hp (same order, same reductions and blocks; with both on one status they make one damage of their sum),
  and writes the roll and the result to the journal; undo restores. A bad dice text is refused with a message. The
  fixed per_tick_hp keeps working. Item / attack dice stay text. Tests: bleeding 1d4 rolling 3 -> HP -3, the journal
  names "1d4 = 3"; 2d6+1 rolling 2 and 5 -> 8; the fixed per_tick_hp -2 -> HP -2.

## General attack numbers (package 30) [OWNER; closes Q198]
- MELEE = Str modifier + BAB by default; RANGED = Dex modifier + BAB. Each is editable per character: the source may
  be another stat + BAB (e.g. Dex + BAB for melee) or a SPECIFIC WEAPON (an attack record: its to-hit, and the view
  names the weapon). Command set_attack_source(kind, source).
- PAIN is always counted in these numbers (not only in combat). MORALE applies only DURING combat (the combat view
  has the flag morale_active = in combat).
- Tests: Str 14 (+2), BAB +2 -> melee +4; Dex 20 (+5), BAB +2 -> ranged +7; with pain 1 (penalty -1) -> +3 / +6;
  morale scale 4 out of combat -> no change, in combat +2.

## Combat log and undo [OWNER 2026-12-24, package 84 L]
- While combat runs, every step is kept with the character before and after it, from «Начало боя» until the next combat
  starts or the character is closed; not saved in the file.
- One line can be cancelled by itself: ITS changes are turned round and put on the state of NOW; nothing after it is
  recomputed. A number: now + (before - after), not under the least and not over the maximum of now; what was taken
  from a layer goes back to that layer; a record the line put is taken away, a record it took away comes back; other
  fields of a changed record go back only when nobody changed them since.
- Actions, reactions and iteration belong to a round: they come back only when the line is of the present round.
  «Нулевая инициатива» is cancelled like any line (what happened by itself is turned round; actions spent in the new
  round stay spent). «Закончить бой» too. A cancelled line can be put back («Вернуть»). Both are ordinary undo steps.
- «Откатить всё до этого места»: the state before that line, one undo step.
- Example: Dragon (action -1, balance -10, x3), attack (action -1, x2), damage 12: cancel ONLY the attack -> actions +1,
  x3, iteration back, the damage stays. Damage 6 with 4 temporary HP, heal 1, cancel the damage: 4 temporary back, HP +2
  not over the maximum.

## The size and the dice [OWNER 2026-12-25, package 87C G1]
- Every size above medium turns the damage dice of a weapon, of the unarmed blow and of a natural attack one step up:
  1d4 -> 1d6, 1d6 -> 1d8, 1d8 -> 2d6, 1d10 -> 2d8, 1d12 -> 3d6, 2d4 -> 2d6, 2d6 -> 3d6, 2d8 -> 3d8. The own dice of a technique do not grow.
- [OWNER 2026-12-28, queue task 40; replaces "every size one step of that list" where they differ] The table of the dice: 1, 1d2, 1d3, 1d4,
  1d6, 1d8, 1d10, 2d6, 2d8, 3d6, 3d8, 4d6 ... (constant size.die_ladder; 1d12 counts as 2d6, 2d4 as 1d8). A step up is ONE place of
  the table when the own size is small or less, or the die is 1d6 or less; else TWO places (the list above is exactly that).
  Down is the same way back: one place from medium and below or up to 1d8, else two. A body attack 1d8 of a small hero enlarged: 1d10.
- Steps of the DIE of a weapon alone, no size (target "weapon_die_step": Gravity Bow, Lead Blades +1; Strong Jaw +2; Hollow Blades -1),
  only for its attacks (scope: ranged = bows, crossbows; melee; natural). With an enlargement together the largest counts, not
  the sum; with a reduction they are added: medium hero, longbow 1d8: Reduce 1d6, Reduce + Gravity Bow 1d8, Enlarge + Gravity Bow 2d6.
- The size counts from the race or from an effect, the larger one. A natural attack is written for the size of the race and grows
  only by what comes on top, so nothing counts twice. Small characters: the small die, as before.
## The hymn, a hit taken back, half of a damage [OWNER 2026-12-25, package 87C T]
- «Боевой гимн»: one action to begin; while it hangs every new round begins with one action less (3 -> 2); it can be taken off at
  any moment, the end of the combat takes it off. HP lost under it: concentration, DC 10 + the damage; failed = the hymn goes.
- «Я переживу это»: a reaction and 6 spirit take back ONE hit of this round with everything it brought.
- «от нежити: половина»: a tick of the window of the damage; half of the damage, rounded down, before the resistances (Q635).

## Loading [OWNER 2026-12-25, package 87D N5; 2026-12-26, package 93]
- EVERY crossbow of EVERY character is loaded by hand (Q643). The actions are data of the kind in its rule set
  (`wp/rules_data/loading.json`): light 1 (Ranniag 2), hand 1, heavy 3. The number typed at the thing wins; a technique of its group
  sets its own («Выверенные действия»: 1 or 2); the effect «Перезарядка, действий» (feat «Быстрая перезарядка»: -1) is added,
  never below 0; 0 = it loads itself, nobody asks.
- A crossbow is loaded or empty: an attack empties it, loading costs 1 action (hand, light) or 3 (heavy). Outside a combat it is free;
  a combat begins and ends with everything loaded. «Патронташ» (two hand crossbows, Специалист 2): one press loads both.
- An attack with an empty one is asked about (load / anyway), never blocked. 0 in the settings of the weapon switches it off.

## After an attack [OWNER 2026-12-25, package 87D N9]
- Buttons under the last attack say what the program cannot know: «Убит: +1 действие», «Обе попали: +1 мораль», «Промах: урон = Сила»,
  «4 попадания: +2d4». Each once for an attack; undo takes it back.

## Techniques: numbers of their own [OWNER 2026-12-25, package 87D N1-N4, N6, N10, N11]
- Damage by the number of the attack in the round (Моментум: +0, +2, +4 and on). The dice of the weapon x2 (Крушение), the Str is not
  doubled; under a condition only said (Жатва: +1d6). The whole damage of the press x2 or x1/2, down (Встретить, Прицельное метание).
- A pair of one kind of weapon has its own penalty: two short swords -2 / -6, two hand crossbows and two fists 0 / 0.
- A switch of the damage kind stays where the player put it (Нокаут: nonlethal, Крушение of the halberds: blunt, Тяжёлые удары: lethal).
- A maneuver against so many targets, a maneuver AND an attack by one press (Хвост дракона, Сноп).
- A penalty after the first use in this combat (the net: -4), gone with the next combat.

## Extra damage of an attack [OWNER 2026-12-24 / 25, package 88 A]
- A class ability, a feat, a status may bring it. The word is always «Доп. урон» [OWNER 14:56], the source stands in the hover.
- It is read before the press: the movement of the technique itself does not count for its own die [OWNER].
- In the wheel it has a part only for what it changes [OWNER 23:41]: only the damage = one part, attack and damage = three.
- A press of the part = this one attack; switched on = every attack; both together count once. Of several favoured enemies the largest.
- Grey with its reason while its condition does not hold; a grey one adds nothing. "Within 30 feet, with an anatomy" is only said.
- Free attacks have it too; a tick (the right button on it) switches that off [OWNER: "probably yes"].
- Example: weapon 1d8+4, pace 3, one movement: 1d8+4+1d6. Tests: app/test_p88a.

## One name for one kind of bonus [OWNER, package 93]
On the screen (ladder, sources, kinds of bonus, effect form, hints) the names of the owner's combat document: размер, уклонение, предвидение,
мораль, компетентность, удача, обстоятельства, отклонение, щит, доспех, натуральный доспех. His documents' own texts keep their words.
Tests: storage/test_p93_words.

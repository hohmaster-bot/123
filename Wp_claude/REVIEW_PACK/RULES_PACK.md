# WipeFinder rules pack for an independent review

## What this is
WipeFinder is a character-tracking app for a homebrew tabletop RPG based on Pathfinder 1e with MANY house rules.
The app tracks resources (HP, balance, pain, mana, spirit, comfort...), statuses, abilities, items and training
purchases for one character. It does NOT roll dice and does NOT run the game: the players roll, the app records the
results and computes the derived numbers.

## What you get
- Every rule file of the project (the owner's rules; the text is the truth, the app follows it), in a fixed order.
- A glossary of the house terms.
- The data tables that hold rule numbers (each number can be changed per character in the app's settings).
Owner quotes in Russian are kept verbatim; the English text around them is the working translation.
Tags: [OWNER] = stated by the owner; [?] = unclear; [BETA] = unfinished; "package N" = the work step that added it;
"Qnn" = a question that was asked and answered (the answer is written next to it).

## What this is NOT
Not a play-test report, not the program code, not the test suite, not a design document of the screens.

## Your review task
1. Find contradictions between files and inside a file.
2. Find ambiguous rules that two readers would implement differently: quote the line and give both readings.
3. Find missing rules: a mechanic that is mentioned but has no numbers or no owner decision.
4. Find rules that are likely to cause bad play or exploits (stacking, resource loops, the balance cap, free actions)
   and say why.
5. Find unnecessary complexity: rules that could be merged or dropped without losing the intent.
6. Rate each domain 1-10 for clarity: combat, defense, resources, rest, gear, training, skills, spells, narrative;
   then give a top-10 list of fixes.

Please answer in one table:

| id | file / section | type (contradiction / ambiguity / missing / balance / complexity) | quote | suggested fix |
|---|---|---|---|---|

then the domain ratings and the top-10 list.

## Кратко по-русски

Это полный набор правил WipeFinder для независимой проверки. Приложение ведёт персонажа (ресурсы, статусы, способности) и не бросает кубики. Задача проверяющего: найти противоречия, неясности, пробелы, дыры в балансе и лишнюю сложность, оценить каждую область от 1 до 10 и дать список из 10 главных правок. Ответ — в таблице выше.

## Contents

- index.md
- defense_layers.md
- defense.md
- combat.md
- buffs.md
- rest.md
- injuries.md
- classes_magic.md
- classes.md
- resources.md
- items_tabs.md
- gear.md
- progression.md
- skills.md
- weapons.md
- narrative.md
- catalog.md
- spells.md
- skills_list.md
- stats.md
- training.md
- crafting.md
- doll.md
- races.md
- modules.md
- creation.md
- summons.md
- CURRENT.md
- Appendix (drafts, not built): ac_zones.md
- Data tables

## Glossary

| term | meaning |
|---|---|
| Balance | a second bar next to HP, lost together with HP; regenerates every round (zero-initiative tick). |
| Balance cap | the balance max taken at the start of combat; each hit lowers it by 1 until the end of combat. |
| BP | pain threshold points (cur / max); spent in the short rest; can be above max (overcap). |
| OT | trauma points: damage that went past the balance; removed by injuries, comfort, attention. |
| Pain | a counter; -1 to all rolls per pain (default); death at the death cap (default 8). |
| Temp HP | absorb damage first; 'by button' temp HP last to the short rest, a buff's temp HP last with the buff. |
| Spirit | pays item activations ('day' = until the short rest, 'decade' = until the long rest). |
| Overload | a counter from spell casting; blocks the balance regen while above 0; -1 per tick. |
| Comfort | a resource exchanged for training or for removing OT. |
| Attention | a narrative resource from the end of a cycle; converted into OV, training, base points, OT removal. |
| OV | time points (narrative); burn at the end of a cycle. |
| Zero-initiative tick | the end of a round: durations -1, balance regen, damage over time, overload -1. |
| Status | a buff / debuff / situation with effects, duration, charges; active or not. |
| Effect | a typed bonus on a target (any sheet number); same type: the larger wins; flat and dodge add. |
| AC ladder / layers | AC is built in layers (base, flat, armor/parry, natural, shield, dodge...); the layer an attack roll landed in decides what happens. |
| Parry | an AC layer from proficiency (armor grades, odd levels, tower shields) and weapon mastery. |
| Weapon mastery | grades 0-12 per weapon group; picks at specialist (5-7), expert (8-11) and master (12). |
| Training | points spent on purchases (stats, skills, weapon grades, feats, spells...). |
| Base | a home with slots for items and blessings; items at the base give effects. |
| Doll | 22 equipment slots; one item per slot; the hands slot holds up to 2 hands of items. |
| Court | a narrative parameter 'Name LtT' (level, tier). |
| Lens | a narrative goal counter 0..X; 0 = red end, X = green end. |
| Drive | a narrative motive, level 0..5; drives at 4+ give attention at the end of a cycle. |
| Quirk / seed | a narrative ability (may carry effects); a seed is bought and later sprouted into a quirk. |
| Template | a race / class-like package of effects, hit dice, feats, pools, statuses. |
| Pool | a character resource such as Ki (max may be a formula). |
| Iterative penalty | each further attack in a round: -5 (data), reset every round. |
| Package N / Qnn | the work step that added a rule / a question the owner answered. |

## File: index.md

### RULES index

WipeFinder = Pathfinder 1e + many house rules. Owner's rules are the truth; code and audit are not.
Which rules are in force, and the old ones that are cancelled: [CURRENT.md](CURRENT.md).
Status tags: [OWNER] stated by owner; [?] unclear, see OPEN_QUESTIONS; [BETA] owner says unfinished.
Each file: rules, then numeric examples (use them as tests).

| File | Covers |
|---|---|
| defense_layers.md | AC ladder: which layer an attack roll landed in, owner texts per layer |
| ac_zones.md | AC by direction, 3x3 cells, shield coverage (owner draft); variants and settings built in package 24 |
| defense.md | AC types, positioning, touch, typed bonuses, morale |
| combat.md | actions, iterative attacks, crit, lucky attack, maneuvers, size, spells dmg |
| buffs.md | effects, buffs, duration, charges |
| rest.md | short rest, long rest, BP |
| injuries.md | trauma points, injuries |
| classes_magic.md | class editor tabs, mana/slots restore |
| classes.md | the classes catalog: class entries, class abilities, level packs, choice groups (package 45; sources classes_src/) |
| resources.md | HP, temp HP, balance, pain, trauma points, spirit, mana, overload, comfort, class resources, zero initiative, buffs |
| items_tabs.md | the tabs Inventory, Unload, Doll, Base: where an item lives (the bag, «Нематериальный» at the base), quantity or charges, money, food (packages 69, 70) |
| gear.md | doll, hands, belt, bag, weight/load, base, armor, qualification, item codes |
| progression.md | level up, training, weapon mastery, spell mastery |
| skills.md | skill categories and costs |
| weapons.md | weapon proficiency levels, costs, bonuses |
| narrative.md | quirks, stories, courts, quests, drives, attention |
| catalog.md | catalogs, sharing, sorting |
| spells.md | spell record, effect link, damage editor [BETA], stance = feat checkbox |
| skills_list.md | default skill catalog (45 templates, data, owner text) |
| stats.md | stat damage, current/max, permanent stat damage |
| training.md | modes (play/training/edit), sources and cost, ability/armor/shield/language prices, seeds, qualification, professionalism, attention course |
| crafting.md | recipes, OV, craft DC, unusual items, ILVL |
| doll.md | 22 doll slots |
| races.md | races: what a race stores, taking / changing a race, paid traits, languages, movement (package 36) |
| modules.md | the rule sets Классик / Годбаунд / Ранниаг (catalog tab "Механики", package 47) |
| creation.md | the window of a new character: the start per rule set, drafts, what «Создать» does (package 82) |
| summons.md | summons: creature cards, templates, lifetime, companions (owner decisions, package 48) |

Cross-cutting: ANY part of the sheet (item, feat, race, class, injury, quirk, buff) can change ANY base parameter
(stats, resources, regen, caps, forbid recovery, add resources). Model this as one generic effect system.

## File: defense_layers.md

### Defense layers (AC ladder) [OWNER]
Mechanism: ARCH/mechanisms.md#ac-ladder.

Base [OWNER, package 5] = 10 + the sum of ALL PENALTIES (low Dex, a negative dodge sum, any other negative value).
AC = base + size + dodge + insight + morale + competence + luck + circumstance + deflection + shield + armor + flat
+ natural armor. Every layer is >= 0.
(Dodge = dodge bonuses + Dex mod, gear.md "Dex gives dodge". Parry goes into the armor layer: max(armor, parry).)

Layer order: size, dodge, insight, morale, competence, luck, circumstance, deflection, shield, armor (parry here too),
flat, natural.
- Rolls below the base: "did not find a position" (no penalties: 1-9).
- The layers follow the base one after another: layer i covers rolls from base + (sum of the earlier layers) to
  base + (sum including it) - 1.
- A roll exactly equal to AC: "hit just barely" (can be played as a maneuver: disarm, trip).
- A roll above AC: "hit".
- A layer with a zero bonus has an empty range.

- [OWNER 2026-12-28, queue task 40] "Enhancement of natural armor" (target "natural_armor_enhancement": Barkskin) is added to the own
  natural armor (the largest of things and effects) inside the layer "natural"; two enhancements do not add up, the larger counts;
  not at the touch. Barkskin = +2, +1 for each 3 caster levels above 3, at most +5 at 12. Test: own 2, level 5 -> +2 = 4 (AC 14);
  level 12 -> +5 = 7 (AC 17); model/test_p96r_size.
- [Q710, queue task 60] The natural armor a spell gives (target "natural_armor_bonus": Animal Growth 2, Legendary Proportions 6, Frightful
  Aspect 6) is added to the own natural armor too; two such spells do not add up, the larger counts; not at the touch.
  Test: own 2 and Animal Growth -> 4 (AC 14); with Legendary Proportions 2 + 6 = 8 (AC 18).

#### Penalties, dodge, flat [OWNER, packages 4-5]
- No negative layers. Every negative part is a penalty and lowers the base.
- Dodge layer = dodge bonuses + Dex mod (they add up). If the sum is negative, the negative part is a penalty
  (lowers the base) and the dodge layer is 0.
- "flat" = only positive untyped bonuses; it comes after armor, before natural armor.
- Flat-footed: ALL POSITIVE parts of dodge are lost (dodge bonuses and the Dex bonus); the low-Dex penalty stays and
  still lowers the base.
- Enhancement [OWNER, Q26]: armor enhancement raises the armor bonus itself (the "armor" layer).
- Other types without a layer (sacred, profane, ...) are not shown as a layer; a positive one goes to "flat", a
  negative one is a penalty (assumption).
- The ladder is a hint; the real AC = base + the sum of the layers.
- Examples [OWNER]: Dex -2, armor 8: base 8, position 1-7, armor 8-15, hit just barely 16, hit 17+; flat-footed the
  same. Dex -2 and dodge +1: sum -1, base 9, dodge layer 0. Dex +2 and dodge +1: dodge 3, flat-footed 0.
- Tests: the examples above; +2 untyped after armor moves natural armor up by 2; untyped +3 and -1: flat 3, base 9;
  enhancement +2 on armor 4 -> armor layer 6; no layer below 0.

Example, +1 of every type: 1-9 position, 10 size, 11 dodge, 12 insight, 13 morale, 14 competence, 15 luck,
16 circumstance, 17 deflection, 18 shield, 19 armor, 20 natural armor, 21 hit just barely, 22+ hit.

#### Owner texts (bound to the layer TYPE, stored as data: wp/catalog/data/defense_layers.json)
- позиция: "противник не нашёл позиции для атаки или промахнулся мимо стоящего противника"
- размер: "атака промахнулась из-за размера цели"
- уклонение: "цель увернулась и может отойти на 5 футов (малое и среднее), на 10 (большое и выше); при исключительной ловкости можно дальше"
- предвидение: "то же, что уклонение, но без смещения"
- мораль: "цель на кураже или по другим причинам приняла атаку без вреда"
- компетентность: "цель благодаря боевым навыкам не дала себя атаковать"
- удача: "цели повезло, атака прошла без вреда"
- обстоятельства: "обстоятельства помешали попасть, например укрытие"
- отклонение (оно же отражение): "атака отражена (отклонена) в сторону"
- щит: "атака попала в щит, полный урон щиту"
- доспех: "атака попала в доспех"
- flat (беззнаковые бонусы): "текст не задан" (the owner will send it)
- натуральный доспех: "атака попала, но скользнула без вреда, возможны последствия, например отбросить"
- впритык: "атака попала, но обстоятельства не дали полноценный урон, можно как приём без вреда для атакующего"
- попал: "атака попала"

#### The hover [OWNER 2026-12-23]
No field and no click. The mouse over a side in «Класс доспеха» (the sheet window, Lite, the card of a creature) shows ONLY the
ladder as a small table [OWNER 2026-12-26 20:25, package 93]: the side and its numbers, then a row for each step that exists, the
ranges of the ENEMY's attack roll total against THIS side, low to high. The sources stand in the window of a click.
- roll <= AC - 10 (constant ac.vulnerability_margin): «уязвимость врагу» («5−»); - above it, up to base - 1: «мимо»;
- every layer that is not zero, by its short name (уклонение, щит, доспех, парирование, природная броня, удача ...);
- roll == AC: «ровно, решает ГМ»; above: «попал» («16+», bold).
AC above 20: the vulnerability row overlaps the first layers; every other range keeps its full length. The row is ALWAYS there, also
at 0 and below [OWNER 2026-12-23, package 83, Q532: an enemy with a fourth attack rolls low totals]: AC 10 «уязвимость врагу 0−,
мимо 1–9, ровно 10, попал 11+», AC 8 «до −2».
A side with a second number (parry instead of armor): two columns «обычно» and «парирование» in the same rows, «—» where a step does
not exist. The flat-footed and touch numbers have one column each. A situational bonus = one last line.
Examples: AC 15 (dodge 3, shield 2): 5− / 6–9 / уклонение 10–12 / щит 13–14 / 15 / 16+. Dex 8, armor 4 (AC 13): 3− / 4–8 /
доспех 9–12 / 13 / 14+.
The program only shows: it never takes a roll and never puts the status on by itself.

## File: defense.md

### Defense

#### Positioning [OWNER]
- Front attack: full AC.
- Flank (shield side): attacker may ignore shield bonus (incl. spell shields, e.g. weapon-side).
  [OWNER 2026-12-23] A flanked character LOSES its dodge: the Dex BONUS and every dodge bonus to AC (a Dex penalty
  stays), unless something lets it ignore that (effect cannot_be_flanked: a class, a race, a stance). This holds for
  the FLANK mode and for the status «Фланкирован» (all AC cells; it lasts until taken off by hand or the combat ends).
  With cannot_be_flanked the status stays, changes no number and its hover says why. The +2 of the enemies is a text.
  Examples: Dex 14, dodge +1, armor 4: all cells 17 -> 14; Dex 8, armor 4: 13 -> 13; cannot_be_flanked: 17 -> 17.
  [OWNER, package 8] The AC calculation has a checkbox "flank drops shield" (default on). Test: shield 2, flank: 10;
  checkbox off: 12.
- [OWNER, package 8] An attack made with a shield cancels the shield bonus to AC until the next turn (the attack view
  marks it; the AC is computed with the shield switched off).
- Flat-footed ("in surprise"): AC without the Dex BONUS and without ALL dodge bonus; a penalty from low Dex stays [OWNER].
  Shield counts only if attack comes from shield side. Example: Dex -2: front AC 8, flat-footed 8.
- Parry: same bonus type as armor. If no armor or parry > armor, player usually picks parry. Front only.
  Parry value [OWNER, package 5] = armor proficiency (none 0, light 2, medium 4, heavy 6) + 1 per odd level from 3
  + 2 for the "tower shields" proficiency grade + weapon mastery parry picks. It comes from PROFICIENCY, not from an
  item in the hand (training.md).
  [OWNER 2026-12-10, package 61] "Parry: the program is right": the old document ("2 при владении доспехом") does
  not change it; the values above stay (no change).
- Touch: ignores natural armor, shield, parry, armor bonuses; only the armor's "touch AC" bonus counts, as the armor
  layer of the touch AC (gear.md "Armor", package 9).
- Need UI toggle: shield bonus on/off in AC, or show small secondary number "AC with shield".

#### Typed bonus pools [OWNER]
- AC-only types: exactly five: armor (incl. parry), natural armor, shield, dodge, deflection.
  Can come from any ability/class/etc but apply only to AC.
- Other bonuses (list in modifiers.py) apply to rolls: attack, damage (usually not spells), saves, skills.
- Stacking [OWNER decision]: a bonus and a penalty of the SAME type do not add up; the value with the larger
  absolute value wins; equal absolute values -> 0. Examples: +3 and -4 -> -4; +3 and -1 -> +3; +2 and -2 -> 0.
- Only flat stacks with itself; on AC dodge also stacks. Weapon proficiency bonuses stack with themselves and apply
  only to attacks with that weapon.
- Computed separately for each target (attack, damage, save, skill, AC...).
  Example: morale scale +1 on everything and a spell's morale penalty -2 on attacks -> attacks -2, everything else +1.
  Heroism +4 morale on attacks with morale scale -1 -> attacks +4, everything else -1.
- Example: +1 enchanted sword, "magic weapon" status gives +1 enchant -> result +1, not +2.

#### Saves and initiative [package 10; Q55, Q56, Q61 answered in package 11]
- Save (Fort, Ref, Will) = base (typed by hand, like BAB [OWNER, Q61]) + stat mod ([OWNER, Q55] Fort Con, Ref Dex,
  Will Wis, as in PF; stored as data) + typed bonuses (target "save" = all
  saves, "save:fort" / "save:ref" / "save:will" = one save; stacked by the normal rules) + pain + morale.
  Tests: base 3/1/2 with Con 14, Dex 12, Wis 8 -> 5/2/1; +1 resistance to all and +2 resistance to Fort -> Fort 7,
  Ref 3, Will 2; pain 2 -> -2 each; morale scale 4 in combat -> +2 each.
- Initiative = Dex mod + typed bonuses (target "initiative") + pain (resources.md: every roll with a die) + morale.
  [OWNER, Q56] Morale applies to initiative. Morale exists only in combat and starts at 0, so the initiative roll
  before combat has no morale; a reroll during combat includes it. Test: Dex 14 + 2 competence -> 4; pain 1 -> 3;
  morale scale 2 in combat -> 5; the same scale out of combat -> 4.

#### Morale (battle) [OWNER]
- Scale is physically -10..+10. A class effect may "count morale X higher at the player's choice".
  Bonuses and penalties to morale (typed bonuses) are not limited by the scale.
- Bonus to ALL rolls (skills, saves, attacks, maneuvers, CMB, damage, initiative [Q56]), type "morale";
  NOT to the lucky attack die, the crit die or AC.
- bonus = trunc(scale / 2): -10 -> -5, +10 -> +5, +/-1 per 2 steps.
- Only while combat is active. One button start/end combat (text switches). Inactive -> morale ignored.
- End of combat resets the morale scale to 0 [OWNER].
- [OWNER 2026-12-24, package 85] One word, one number: the state line (full and Lite) shows the BONUS / penalty that works on
  the rolls (as the pressure line does), coloured by its sign; the hover names both the bonus and the scale.
- At <= -5 show "We are losing!", at >= +5 "We are winning!". Nice-to-have: record max/min morale of the fight.
- Examples: scale 3 -> +1; scale -4 -> -2; scale 1 -> 0.

#### Does NOT receive roll bonuses
- Crit confirmation die and lucky attack die (see combat.md).


#### Damage pipeline [package 22 B6: the ONE text, checked against the code wp/core/damage.py]
For every part of a hit (each damage type on its own), in this order:
1. the steps of rules_settings.damage_order (data; default):
   a. percent reduction typed for the hit (25 / 50 / 75 %), rounded up;
   b. flat reduction: the larger of the DR (physical types; Q115 stacking; without the entries this type goes through:
      resources.md "DR bypass by type", package 74) and resist:<type> (Q119);
   c. the signed percent modifier "percent:<type>" (-100 immunity ... +50 more), rounded up;
2. the parts are added up; the sum goes to temp HP first;
3. then to the temp-HP analogs (absorbers, e.g. racial mana), in their order;
4. what is left reaches HP, and the same amount lowers the balance (floored at 0);
5. what the balance could not take is the overflow: -> OT, and +1 pain for the hit.
(The owner's list in package 22 named "percent modifier -> flat -> absorbers -> temp HP"; the code does a, b, c as
above and temp HP BEFORE the absorbers; the owner confirmed this order: Q151, closed in package 24, ARCH/decision_log.md.)

#### Damage taken [OWNER 2026-12-23, packages 81 and 83 (Q535 CHANGED)]
- Effect target damage_taken («Урон по вам +»): a flat number, never negative (less damage is DR). It goes BEFORE the
  resistances (percent) and BEFORE DR: it joins the number of the row before every step.
- Once per HIT («Получить урон»), to the MAIN damage = the first row of the hit that takes HP and has damage. A hit
  whose only damage is damage / drain of a characteristic: once to the first such row. Damage to the balance alone:
  nothing. The damage window shows its own line «уязвимость +N».
- Damage by rounds of a status (bleeding, burning, poison ...): once for each status that deals damage in this tick,
  before resistance and DR where they apply; not multiplied by the stacks of that status. The HP loss of «при смерти» /
  «без сознания» is no damage: nothing is added. Healing: nothing.
- Tests: +6 (three vulnerabilities), hit 5 slashing, DR 3 -> 8. Hit 4 slashing + 9 fire, +6: the slashing row takes it.
  Bleeding 2 -> 8; bleeding 2 x3 stacks -> 12; two statuses 2 and 1 -> 8 + 7. Dying -2 -> 2. A hit of 2 damage to Str
  with +2 -> 4.

#### Damage order and percent modifiers [OWNER, package 17]
- Effect target "percent:<damage type>": a SIGNED percent: -100 = immunity, -50 = half, +50 = takes 50% more. One value
  per type on a character: with several sources the larger absolute value wins (equal + and - -> 0, like typed
  bonuses); never below -100. Rounded UP (against the player).
- Steps of one damage part, in the order of rules_settings.damage_order (data; default "percent", "flat", "modifier"):
  1. percent reduction typed for the hit (25 / 50 / 75 %); 2. flat: the larger of DR (physical) and resist:<type>;
  3. the signed percent modifier. Then temp HP, absorbers, HP (resources.md).
- Tests: cold -100: 10 -> 0; fire +50: 10 -> 15; +50 and -25 -> +50; +25 and -50 -> -50; resist fire 2 then +50:
  (10 - 2) * 1.5 = 12; with the modifier first: 15 - 2 = 13; 5 with +50 -> 7.5 -> 8.
- Damage types: data (wp/catalog/data/damage_types.json); "cold" added in package 17 (the owner's immunity example);
  "water" does not exist [OWNER, closes Q130]: 12 types.

## File: combat.md

### Combat

#### Actions [OWNER]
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

#### Free attack [OWNER 2026-12-24, package 84]
A free attack is ALWAYS the ordinary attack with the weapon of the player's choice: no aimed, aggressive or special
attack through «Свободная атака», by no way (list, wheel, reactions, Lite). A feat that allows more is a special attack
with the price "0 actions, 1 reaction". A free attack takes nothing from a status for N attacks.

#### Attack tag and iteration [OWNER]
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

#### Crit [OWNER]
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

#### Lucky attack [OWNER]
- Separate die, no bonuses/penalties. Base 20.
- +1 (lowers threshold) up to 3 times from mastery, plus X where X = weapon enchant level.
- Class/race/feat/ability can add +N for a specific weapon.
- [package 10, R7] Such an effect has target "lucky" (with a weapon id = that weapon only; no weapon id = every
  weapon). The cap 3 is for MASTERY picks only, as written above [OWNER, Q60: keep as written]. Tests: enchant +2 -> 18;
  + one mastery pick -> 17; + a feat +1 for this weapon -> 16; a feat for another weapon -> no change; 4 mastery picks
  (forced) + enchant 2 + feat 1 -> 20 - 3 - 2 - 1 = 14. Never below 2.

#### Attack records [OWNER]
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

#### Two-weapon fighting [OWNER, verbatim]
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

#### Empty-hand parry [OWNER]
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

#### Unarmed [OWNER]
- Unarmed combat is always available: the attack list always has the unarmed attack next to the weapons in hand.
- [OWNER, package 87A2] Its damage always has a die: a sheet without the card takes the dice of the catalog card (1d2 small, 1d3 medium).

#### Natural attacks [OWNER, package 76 D]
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

#### Maneuvers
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

#### A maneuver that is an attack [OWNER, package 80, Q529]
A maneuver with an attack roll counts as an attack of the round: copying it in combat uses the present penalty (in the
number too) and moves the iteration, like a weapon attack; its price is paid by the press (package 83). Tick
"counts as an attack": on by default with weapon tags or a to-hit number, else off; the combat maneuver roll follows the
same tick. A free attack by a maneuver is not built.

#### Size and speed [OWNER, package 11 C; closes Q57, Q66]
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

#### Spells damage
- Standard PF, but dice damage is affected by morale and pain. Editor unfinished [BETA]:
  level-scaled damage, damage types, areas, range.

#### Special attacks [OWNER 2026-12-23, package 83 C]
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

#### Standard attacks and maneuvers [OWNER 2026-12-23, package 83 E]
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

#### Styles: level lines and the stance of a style [OWNER 2026-12-23, package 83 D]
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

#### Start of combat [OWNER 2026-12-23, package 83 D]
- At the start of a combat a quiet strip (not a window) stands at the top of "Reminders" (opened by itself even when
  folded; in Lite the panel "Reminders", or the panel "Fight" on a page without it): "A fight begins: use, if you can".
  Buttons: stances (style stances first, with the price), class abilities and special attacks with the tick "show at the
  start of combat", the reminders of the event combat_start. A pressed button is marked. It goes away by itself with the
  first attack / maneuver / spell, the first zero initiative, the end of combat, or its cross. Nothing to offer = no
  strip.

#### Stances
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


#### Attack kinds [OWNER, package 17, part of Q122]
- A weapon card (Item.attack_kind) and an attack record (AttackRecord.kind, "" = the card's) are melee | ranged |
  thrown. Defaults are data (rules_settings): ranged = attack with Dex, NO stat to damage; thrown = attack with Dex,
  Str to damage x1; melee unchanged (Str by grip x1 / x0.5 / x1.5, Finesse rule).
- Record overrides: stat (the attack stat), damage_stat ("none" or a stat id), damage_mult (a number). A positive
  stat modifier is multiplied and rounded down, a negative one counts once as is. This replaces the old "own damage
  stat and multiplier".
- Tests: Str 16, Dex 14: bow (ranged) -> Dex, damage 0; dagger (thrown) -> Dex, +3; sword one hand +3, two hands +4;
  bow with damage_stat str -> +3; sword damage_mult 2 -> +6; thrown with Str 6 -> -2.

#### Reactions [OWNER, package 22 A2]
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

#### Damage roll and pain [package 22 B5]
- The damage roll is a roll with a die: the pain penalty and morale apply to it, like to the attack roll
  (resources.md "Pain", defense.md "Morale").
- [package 25 F] Spell damage as data: components {dice count (formula, may use level), die size, flat
  (formula), damage type (one of the 12), area (single / cone / line / burst / other), range, save, save effect}.
  The spell view gives them for the caster level with the pain penalty and morale of the damage roll; the app
  never rolls dice.

#### Damage as a throw of its own [OWNER 2026-12-24, package 87A M6]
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

#### Reading the own throw [OWNER 2026-12-28 12:42, 13:07, 17:46, package 95R]
- Only the player's own message, sent by the program a moment ago, only while the setting «Читать результат моих бросков» is on. Not read =
  one message, nothing happens by itself. The number stands beside the weapon for the round and in the combat log: «18 + 5 = 23».
- The confirmation of a crit is thrown ONLY then: the natural d20 lies in the crit range of that attack = at once 1d20 + the bonuses of the same
  attack + the hint (×2 +0, ×3 +4, ×4 +8), for each strike of a press by itself. It costs no action and does not move the iteration. The
  crit does not multiply the damage (above, "NO CRIT IN THE PROGRAM").
- «КД врага» (empty at first, emptied at the end of the fight): the total at or above it = «Попал», else «Мимо»; the same for the
  confirmation. Only words: no damage and no HP depend on them. A natural 20 or 1 has no word of its own here (Q689).
- Lucky: read at or above its number = «Счастливая!». Temporary HP and healing of the hero: the number read is written in, one undo with its throw.
- Tests: die 19, crit 19-20, +3 -> confirmation 1d20+3; ×3: die 20 -> 1d20+3+4; AC 21: 22 hits, confirmation 21 yes, 20 no.

#### The look of a throw in the chat [OWNER 2026-12-28 23:38-23:42, package 95]
- One message of several lines, without the name of the hero: the thing and its way («Длинный лук, меткая»), then a line for each throw
  with a dash: «Попадание - [[..]]», «Урон - [[..]]», «Счастливая 18+ - [[..]]»; two strikes: the block 1, then the block 2. Damage thrown
  alone says so in the head and names its kinds: «Колющий - », «Огонь - ». A creature says its own name: «Волк: укус».
- The crit stands in words (the last line) only while the results are not read. The distance is not written for weapons.
- Spells: right under the name «КС 16 (Воля половина), CL 6»: the DC only of a spell with a save, the caster level always, also when the
  spell throws nothing. Abilities: the DC alone. A half of a damage (rounded once) stays ONE box: its kinds are not split.
  A save marked «harmless» has no DC in the chat (Q697, 29 December): «Will negates (harmless)» = no DC, «Will half (harmless) or Will half» = Will half.

#### Miss chance on the hero [OWNER 2026-12-28 12:42, package 95R]
- The effect `miss_chance` N (percent) of a status or a thing: a button «Промах N %» in «Можно сейчас», with the largest N; it throws 1d100, 1-N =
  the enemy missed. Never counted in a damage or the AC. Blur 20, Displacement 50, Entropic Shield 20 (ranged only, in words), Shield of
  Darkness 50, Concealing Amorpha 20 and greater 50. What depends on the light or the place stays text.

#### Movement [OWNER 2026-12-24, package 87A M1-M5]
- Counters of the round and of the last round; a new round: last = this, this = 0; the start and the end of a combat: 0, 0.
  «Движение» = 1 action, +1. A step of 5 feet is no movement here. Out of combat nothing is counted.
- The mark «движение» on a technique, an ability with a button or a spell: its press is one movement too (its actions stay
  its own). The movement INSIDE a technique counts only from the next press on: the numbers are read before the press.
- A status may end by a movement. Conditions: `moved_ge:N` (this round), `still` (none in this and the last round).
- Tests: two movements 2 / new round 0 and 2; +4 with moved_ge:1 on a marked technique: first press +0, the second +4.

##### The ways of moving [OWNER 2026-12-24, package 87A2 D; his document of actions]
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

#### The wheel of the attacks [OWNER 2026-12-24, package 87B; replaces the shape of 87A]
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

#### Dice: who rolls [OWNER, package 42, decision 1]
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

#### General attack numbers (package 30) [OWNER; closes Q198]
- MELEE = Str modifier + BAB by default; RANGED = Dex modifier + BAB. Each is editable per character: the source may
  be another stat + BAB (e.g. Dex + BAB for melee) or a SPECIFIC WEAPON (an attack record: its to-hit, and the view
  names the weapon). Command set_attack_source(kind, source).
- PAIN is always counted in these numbers (not only in combat). MORALE applies only DURING combat (the combat view
  has the flag morale_active = in combat).
- Tests: Str 14 (+2), BAB +2 -> melee +4; Dex 20 (+5), BAB +2 -> ranged +7; with pain 1 (penalty -1) -> +3 / +6;
  morale scale 4 out of combat -> no change, in combat +2.

#### Combat log and undo [OWNER 2026-12-24, package 84 L]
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

#### The size and the dice [OWNER 2026-12-25, package 87C G1]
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
#### The hymn, a hit taken back, half of a damage [OWNER 2026-12-25, package 87C T]
- «Боевой гимн»: one action to begin; while it hangs every new round begins with one action less (3 -> 2); it can be taken off at
  any moment, the end of the combat takes it off. HP lost under it: concentration, DC 10 + the damage; failed = the hymn goes.
- «Я переживу это»: a reaction and 6 spirit take back ONE hit of this round with everything it brought.
- «от нежити: половина»: a tick of the window of the damage; half of the damage, rounded down, before the resistances (Q635).

#### Loading [OWNER 2026-12-25, package 87D N5; 2026-12-26, package 93]
- EVERY crossbow of EVERY character is loaded by hand (Q643). The actions are data of the kind in its rule set
  (`wp/rules_data/loading.json`): light 1 (Ranniag 2), hand 1, heavy 3. The number typed at the thing wins; a technique of its group
  sets its own («Выверенные действия»: 1 or 2); the effect «Перезарядка, действий» (feat «Быстрая перезарядка»: -1) is added,
  never below 0; 0 = it loads itself, nobody asks.
- A crossbow is loaded or empty: an attack empties it, loading costs 1 action (hand, light) or 3 (heavy). Outside a combat it is free;
  a combat begins and ends with everything loaded. «Патронташ» (two hand crossbows, Специалист 2): one press loads both.
- An attack with an empty one is asked about (load / anyway), never blocked. 0 in the settings of the weapon switches it off.

#### After an attack [OWNER 2026-12-25, package 87D N9]
- Buttons under the last attack say what the program cannot know: «Убит: +1 действие», «Обе попали: +1 мораль», «Промах: урон = Сила»,
  «4 попадания: +2d4». Each once for an attack; undo takes it back.

#### Techniques: numbers of their own [OWNER 2026-12-25, package 87D N1-N4, N6, N10, N11]
- Damage by the number of the attack in the round (Моментум: +0, +2, +4 and on). The dice of the weapon x2 (Крушение), the Str is not
  doubled; under a condition only said (Жатва: +1d6). The whole damage of the press x2 or x1/2, down (Встретить, Прицельное метание).
- A pair of one kind of weapon has its own penalty: two short swords -2 / -6, two hand crossbows and two fists 0 / 0.
- A switch of the damage kind stays where the player put it (Нокаут: nonlethal, Крушение of the halberds: blunt, Тяжёлые удары: lethal).
- A maneuver against so many targets, a maneuver AND an attack by one press (Хвост дракона, Сноп).
- A penalty after the first use in this combat (the net: -4), gone with the next combat.

#### Extra damage of an attack [OWNER 2026-12-24 / 25, package 88 A]
- A class ability, a feat, a status may bring it. The word is always «Доп. урон» [OWNER 14:56], the source stands in the hover.
- It is read before the press: the movement of the technique itself does not count for its own die [OWNER].
- In the wheel it has a part only for what it changes [OWNER 23:41]: only the damage = one part, attack and damage = three.
- A press of the part = this one attack; switched on = every attack; both together count once. Of several favoured enemies the largest.
- Grey with its reason while its condition does not hold; a grey one adds nothing. "Within 30 feet, with an anatomy" is only said.
- Free attacks have it too; a tick (the right button on it) switches that off [OWNER: "probably yes"].
- Example: weapon 1d8+4, pace 3, one movement: 1d8+4+1d6. Tests: app/test_p88a.

#### One name for one kind of bonus [OWNER, package 93]
On the screen (ladder, sources, kinds of bonus, effect form, hints) the names of the owner's combat document: размер, уклонение, предвидение,
мораль, компетентность, удача, обстоятельства, отклонение, щит, доспех, натуральный доспех. His documents' own texts keep their words.
Tests: storage/test_p93_words.

## File: buffs.md

### Buffs / effects [OWNER]
Buff = status = debuff = situational: one concept, "Status" [OWNER]. Everything from spells, DoT and heal per tick are ordinary statuses. One generic effect system for ALL sheet parts (race, class, feat, item, injury, quirk, spell, buff).

#### What an effect can change
Any parameter: stats, initiative, attack bonus, AC, actions, saves, skills, resources (max, regen, current), speed, etc.
Several at once or separately. May give penalties (e.g. -2 AC). May give a one-shot (e.g. temp HP) AND a timed part
(e.g. +4 Str for 8 rounds).

#### Duration kinds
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

#### Value from the current overload [OWNER]
- A status/ability may read the CURRENT overload as its number. Example: bonus to attack and damage with natural weapons
  equal to the current overload.

#### Value from a stat modifier [OWNER, package 11 B; closes Q65]
- An effect value is a plain number OR {stat_mod: <stat>, multiplier: 1 (default)}, computed on read from the CURRENT
  stat modifier (stat damage changes it at once). Works for every effect target (skills, attacks, damage, saves, AC
  layers, speed...) with the usual type / stacking rules.
- It is a bonus ON TOP, never a replacement (e.g. "+Str mod to Intimidation" adds to the skill's own Cha).
- A negative modifier gives a negative value, as is.
- Assumption (OPEN_QUESTIONS Q71): a non-whole result (multiplier 0.5) is rounded down.
- Tests: +Str to Intimidation (Str 16, Cha 12) -> 4; +Dex to damage (Dex 18) -> 4; Str 16 with 4 damage -> +1;
  Str 6 -> -2; untyped +3 and +1 add up -> 4; competence +3 and +2 -> 3; multiplier 2 -> 6; dodge +Wis 14 -> AC 12.

#### Skills target [OWNER]
- An effect may target one skill (e.g. +2 to Stealth only) or all skills.

#### Condition [OWNER, package 8]
- There is NO "combat only" condition: a status works while it is active and not expired, in or out of combat.
  The old "in combat / out of combat" field is removed (an "out of combat" item bonus is switched on/off by hand).
- Condition tag [OWNER, package 9, closes Q36]: abilities (feats), items and statuses have an optional display-only
  field condition_tag: none / combat_only / out_of_combat_only. It changes NO calculation; derived views show it so
  the UI can draw an icon. The player sets it by hand (command set_condition_tag). Test: a tagged item and status give
  the same numbers in and out of combat as untagged ones.

#### Status container [OWNER, package 11 A; closes Q63]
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

#### Charges and activation
Mechanism: ARCH/mechanisms.md#charges-usage-and-recharge.
- A buff source (ability/item) may have charges (e.g. rage 2/3). If placed on screen/slot, tapping activates it;
  shows remaining rounds and remaining charges.
- ONE rule for status charges [OWNER, Q108, package 16 G3; the package 8 line "every status is restored by the long
  rest" is REPLACED]: a status linked to a source (Status.source_ref) follows that source's recharge rule; a status
  without a source is NOT refilled by rests. The short rest option "restore charges" (2 BP) stays a choice of the
  player (Q121). Item usage charges follow the item's recharge rule (gear.md "Charges and cooldown").

#### Rerolls [OWNER, package 38, decisions 6, 7; shown as a resource row, package 68: resources.md "Resources from sources"]
Mechanism: ARCH/mechanisms.md#rerolls.
- Rerolls are a resource-like list: any source (race ability, feat, item, status, quirk, injury, training; classes
  later) may grant reroll charges with a recharge rule of the existing list (short_rest, long_rest, combat_start,
  combat_end, manual). The player sees each reroll (name, source, left / max) and spends one by a button (command,
  journal, undo); rests and the combat events refill by the rule like usage charges; manual only by hand. The program
  never rolls, it only counts.
- Mordon type 5: the reroll once per long rest is its own charge (1, long rest), separate from the -4 counter (5).
  Tests: spend -> 0 left, the -4 counter stays 5; the short rest keeps 0; the long rest -> 1.

#### Stacking (see defense.md)
- Same type: the value with the larger absolute value wins, equal absolute values give 0; only flat stacks
  (on AC dodge also stacks; weapon proficiency stacks with itself). Details: defense.md "Stacking".

#### Ready-made buffs
- Any ability can be exported as a buff; catalog keeps templates (Entangled, Haste, Rage ...).

#### Stacking flags [OWNER]
- Temp HP from buffs may or may not stack: per-effect flag. Same for DR, energy resistances, spell resistance.
  [OWNER 2026-12-28] Without the flag the largest counts (resources.md "HP and temp HP"; DR 3 and 5 -> 5; spell resistance 12 and 15 -> 15, Q709).
- Duration is usually given in rounds.
- Spells, abilities, racial abilities are editable: mark "is buff" in the editor; buff list is searchable for activation
  when the source is not pinned to the panel. No charges left -> cannot activate.
- Test: removing an injury must NOT bring OT back.

#### Block effects [OWNER, package 13 B; closes Q82]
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

#### Per-round cost [OWNER, package 13 C]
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

#### Formulas [OWNER, package 14 C]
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

#### Action and restore blocks, restore by effect [OWNER, package 14 F]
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


#### Effect targets of every sheet number [OWNER, package 16 A2]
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

#### Formulas over sheet numbers, conditions, situational [OWNER, package 36, decisions 7, 8, 12, 13, 17]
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

#### Triggers [OWNER, package 36, decision 6]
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

#### Reminders from effects [OWNER, package 38, decision 4]
- A carrier may hold a standing reminder (effect target reminder:<key>, its text in the locale files): it stands
  while its effects add up above 0; a condition makes it count only while it holds; a source that removes it adds -1
  (a buy-out). The automatic condition status_tag:<tag> holds while an active status carries that tag (the catalog
  status Bleeding has the tag bleeding). Test: Mordon Wall of Bones + Bleeding -> "bleeding x2"; bleeding off or
  the buy-out -> no reminder.

#### Held by [OWNER, package 36, decision 14]
Mechanism: ARCH/mechanisms.md#held-by.
- Any ability / bonus may be held by another ability, an item or a quirk (or a text holder with a manual kept / lost
  checkbox). If the holder disappears the dependent gets a "not backed" mark and a reminder; nothing is removed
  automatically.

#### Rule constants as targets, links shown both ways [OWNER, package 37, decisions 1, 5]
Mechanism: ARCH/mechanisms.md#rule-constants-as-targets.
- Every rule number that lives in data (wp/rules_data/constants.json) is also an effect target const:<id>: a source adds
  to it, or replaces it (the note "replace"). The Sources dialog lists such sources like any other. Test: the comfort
  rate base 5 + 50 -> a level-1 exchange gives 60 training instead of 10.
- Links are shown both ways: on hover "held by: X" and "holds: A, B"; a lost holder in red ("not backed"); the
  Feats tab lists a dependent under its parent ability; the link is set or removed by a command (journal, undo).
- damage_per_pain may be scoped to melee or ranged attacks (Ulstanger Rage: melee).

#### Status window [OWNER 2026-12-08, package 56]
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

#### Filters and colours [OWNER 2026-12-17, package 72; closes Q457]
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

#### How a status starts [OWNER 2026-12-17, package 72]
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

#### When a status ends [OWNER 2026-12-17, package 72]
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

#### Basic conditions [OWNER 2026-12-21, package 74, Q497]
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

#### Stacks of a status [OWNER 2026-12-23, package 81]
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

#### A status for N attacks [OWNER 2026-12-24, package 84]
- A status without an end in time, shown «×N» (the mark of stacks): N attacks left, the numbers are NOT multiplied.
  Every counted attack takes 1; at 0 it goes; it stays over rounds; the end of the combat removes it. One press = one
  attack. «только в этом раунде» (off by default).
- Which attacks: «этого стиля / группы» (default for a technique that belongs to one) or «любые». An attack not counted
  takes nothing and gets nothing. A free attack takes nothing.
- While it takes away the iterative penalty, counted attacks do not move the iteration either.
- The player sets the number by hand in the status menu, any whole number; 0 removes.
- Test: attack (0), dragon (x3), attack 0 (x2), new round (x2), attack 0 (x1), attack 0 (gone), attack 0, attack -5.

#### One roll to hit: True Strike [OWNER 2026-12-28 11:51, package 95R]
- «1 бросок» instead of rounds: gone after the next attack roll of the hero (weapon, ray, wheel, a free attack too); a maneuver without a roll to
  hit takes nothing. Several rolls in one press (two weapons, strikes, rays): only the FIRST has it.
- True Strike: insight, +5 for each full 5 caster levels, at least +5, in all rule sets; the number of the cast.
- Test: level 1 / 4 / 5 / 9 / 10 / 19 / 20 -> +5 / +5 / +5 / +5 / +10 / +15 / +20.

#### One-time changes [OWNER, package 73; L2]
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

#### Aftermath [OWNER 2026-12-08, package 56]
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

#### Spell status block [OWNER 2026-12-08, package 56]
Owner words: "A SPELL carries its status block in its OWN card: name, text, buff / debuff, duration formula (like the
damage formula, e.g. "caster level rounds"), escape DC (fields: ability or number, can differ per status)."
- A buff (Haste) has the button "На себя": on oneself for the rounds of its formula on the current sheet (the formula
  variable level = the caster level: Q403); its effects come from the catalog status the row names.
- A debuff (Entangle) is on enemies: there is no enemy list; the spell hover shows the effect; the player may add it
  to the statuses as a TIMER ONLY ("просто таймер"); the hover of the timer shows the rounds left and the effect.
- The statuses of a catalog spell are copied into the spell card when it is taken; the spell catalog statuses are
  also a source of the status window (an ally's spell: applied with the rounds typed by hand).

#### Long spell statuses [OWNER 2026-12-09, package 58]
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

## File: rest.md

### Rest
Mechanism: ARCH/mechanisms.md#rest.

Terms: BP (БП) = pain threshold, a resource shown "cur of max" (e.g. 4/4). Balance is a separate bar (resources.md).

#### BP and balance [OWNER]
- BP cap = ceil(max HP / 4) [OWNER, corrected]. Tests: 11->3, 15->4, 19->5, 20->5, 21->6.
- Balance max = current armor bonus (worn armor only; PARRY gives NO balance) + current BP (BP above max included)
  [OWNER] + bonuses (race, class, other) + the shield bonus of a heavy/tower shield in a hand (training.md).
  Example [OWNER]: 4 max HP -> BP 1; leather armor bonus 2; race +3 -> balance max 6.
  Note: BP is the CURRENT BP, so spending BP on short rest lowers balance max [confirmed by owner formula].
- Balance regen per zero-initiative tick = current level + Con modifier + other (e.g. +1 from unarmed mastery), min 1.
- BP can be lost to bad weather (GM decides) and during rest. BP cur may exceed max: e.g. 2 pain, BP 2/1,
  spend 2 BP to remove 2 pain -> 0/1.
- Overcap [OWNER, package 8]: BP above max (e.g. narrative temporary BP) is stored simply as BP above max; there is no
  separate temporary BP. Short rest: parameter keep_overcap (default off): off -> the excess is lost at "Apply";
  on -> it is kept. Long rest and end of cycle ALWAYS drop it (BP = max). The player may also fix it by hand.
  Tests: 5/5 short rest (+1) -> 5; keep_overcap -> 6/5 (balance max 6); long rest 7/5 -> 5; end of cycle 7/5 -> 5;
  ordinary BP 7/5 before a short rest -> 5 after.
- Balance shown as cur/max on sheet; PDF export shows only max.

#### Action UI [OWNER]
- App shows the player his actions and which of them cause pain; player taps to mark an action spent
  (or skips if he remembers). Tap when pain is due.

#### Long rest [OWNER]
- [OWNER, package 16 A5] Refused during combat (reason combat_active); the UI asks "end combat?" and then
  calls long_rest_end_combat (ends the combat exactly like end_combat, then the long rest).
- Long rest and end of cycle are separate buttons; one never triggers the other (narrative.md).
- Restores: all HP, all BP (exactly to max), all pain (except permanent pain from injuries and curses), all ability
  charges, all spells and mana (racial mana too, also when the "mana" magic option is off [OWNER, package 8 R18]),
  all spirit, all stats (stat damage; NOT permanent stat damage).
  HP is restored to max, so temp pain from negative HP is gone too.
- Long rest also resets overload to 0 and sets balance to its max [OWNER confirmed].
- [OWNER 2026-12-25 20:18, package 91] ALL resources come back: the pools of classes and races too (the fuel of the Mekhanik,
  the static of the Azana), and the creatures of the hero (summons.md "Playing a creature"). What stays: a COUNTER that is
  collected from 0 (passion, echo, rhythm, spark, tokens, waves, harvest, charges of a barrier) and what a text ties to a
  combat, a month, a session, a cycle or fills by a press of its own. The whole list with reasons:
  tests/model/test_p91_rest.py STAYS; a new entry that is not in it fails the test.
- Does NOT restore only injuries and curses. Temp HP is not touched (a possible checkbox "clear temp HP" later).
- Items with charges get checkbox "restore charges on long rest"; consumables are not restored.
- Long rest NEVER clears trauma points (OT), comfort, or injury charges: those are reset by hand only [OWNER confirmed].
- [OWNER 2026-12-14, package 63, Q444 changed] Statuses that count in ROUNDS end at the long rest by default (e.g. the
  rage aftermath «Утомлён»). A status field «Не снимается длинным отдыхом» (default off) keeps the exceptions the owner
  wants. Until-ended statuses are not touched (unchanged). The long rest message lists what ended («Закончились
  статусы: ...»). It ends the statuses «до короткого отдыха» too (owner, package 74, Q502). A status ended by the long rest gives its aftermath like any end (buffs.md "Aftermath");
  an aftermath that is itself a round status without the flag ends in the same rest (its rounds pass within the
  rest; assumption Q452). Tests: Утомлён 12 rounds -> gone after the long rest; the same with the flag -> stays;
  an until-ended status -> stays.

#### Short rest [OWNER]
- [package 17] Effects "short_rest_heal" (added to the free heal after the "larger of" rule) and
  "short_rest_bp" (extra BP) change the free gains.
1. No limit on how many short rests: narrative element, the GM decides.
2. Free gains: +1 BP (at max it goes above max: overcap) and 2 + level HP
   (if race or an effect gives more, the larger value is used).
3. Then the player spends BP from the table (all in one short rest). A repeated 2 + level HP heal costs 1 BP.
   | Effect | Cost |
   |---|---|
   | Repeat 2+LVL HP heal | 1 BP each |
   | Restore daily/session ability charges | 2 BP |
   | Restore all spirit | 2 BP |
   | Restore 1 stat: returns 1 point of stat damage (stats.md) | 1 BP |
   | Remove 1 pain | 1 BP |
   | Restore mana by regen (the rest regeneration; a GM / ability restore is restore_mana, classes_magic.md) | free (once, package 63) |
   | Restore divine casts (chance from Court; only for a character with divine slots [OWNER, package 8]) | 1 BP |
   [OWNER 2026-12-14, package 63, Q446 changed] EVERY option can be taken ONCE per short rest, EXCEPT the heal
   (2 + level per pick; each pick after the free one costs 1 BP), which can be taken any number of times. Once:
   pain (1 pain), charges, spirit, ability damage (ONE point of ONE ability), mana (so the mana option is always the
   free one: the "then 1 BP" price of the table is never reached), a divine slot. A second take of a once option is
   refused (reason rest_option_taken); the short rest window greys a used option with the hover «уже взято в этом
   отдыхе» (the other abilities once one ability is picked). Tests: pain twice -> refused; heal 3 times -> 3 BP paid
   (3 picks after the free heal); Str and Dex damage in one rest -> refused; mana, then mana -> refused.
4. Only options with something to restore are shown (stat not damaged -> "Restore 1 stat" hidden; same for every option).
5. Other BP sources (allies, skill checks, class, feats) add BP (may go above max). Effects can modify rest
   (e.g. owner's race doubles the natural recovery bonus on short rest).
6. "Apply" applies everything; the short rest window closes; excess BP (above max) is lost unless keep_overcap
   [OWNER, package 8]; ALL temp HP are cleared [OWNER].
7. Example: level 3, HP 1/20: free +5 HP (2+3); a second heal costs 1 BP.

#### What is restored when [package 22 B8: a summary of the current rules, nothing new]
| What | Short rest | Long rest | Combat start | Combat end | Zero-initiative tick | Cycle end | Manual |
|---|---|---|---|---|---|---|---|
| HP | free 2 + level (or the larger effect), more for 1 BP each | to max | - | - | heals per tick; rule switch hp_regen_per_tick | - | restore, set_value |
| Temp HP | ALL cleared | not touched | - | "until end of combat" ones go | ended statuses take theirs | - | set_temp_hp |
| BP | +1 free (may go above max), overcap lost at Apply | exactly to max | - | - | - | BP above max dropped | spend_bp, set_value |
| Balance | - | to max | the cap is taken (snapshot) | the cap is computed again | regen (not while spell overload > 0) | - | restore, set_value, restore_all_balance (master pick) |
| Mana | "restore mana by regen" (free once, then 1 BP) | all | - | - | per_tick_restore of statuses | - | restore_mana |
| Spirit | "restore all spirit" (2 BP) | all | - | - | per_tick_restore of statuses | - | restore, set_value |
| Pools | restore "short_rest" | restore "long_rest" and "short_rest" | restore "combat_start" | - | per-round payments, per_tick_restore | - | restore_pool, edit_pool |
| Usage charges | recharge "short_rest" | "long_rest" and "short_rest" | "combat_start" | "combat_end" (master picks) | cooldowns -1 | "cycle_end" (package 70) | restore_charges, set_charges |
| Status charges | follow the source; option "restore charges" (2 BP) | follow the source (Q108) | follow the source | follow the source | per-round payment | - | set_charges, restore_charges |
| Reactions | - | - | - | to max | to max | - | restore_reactions |
| Stats (damage) | "restore 1 stat" (1 BP) | all (not permanent damage) | - | - | - | - | edit |
| Pain | "remove 1 pain" (1 BP) | all except permanent | - | - | - | - | edit |
| Spell overload | - | 0 | - | 0 | -1 | - | edit |
| Morale scale | - | - | - | 0 | - | - | edit |
| Injuries / OT | never | never | - | - | - | - | add / remove injury, OT by comfort / attention |
| Comfort | never | never | - | - | - | - | exchange, edit |
| Attention, OV | - | - | - | - | - | attention + income, OV burned | convert, spend |

## File: injuries.md

### Injuries and trauma points (OT)
Mechanism: ARCH/mechanisms.md#injuries-and-pain.

#### Trauma points (OT) [OWNER]
- Counter. Source: balance overflow (resources.md). GM turns them into penalties unless the player removes them first.
- OT are zeroed ONLY by hand (and by the removal ways below). Rest does not touch them. Same for comfort and injury charges.
- Removal ways (player follows wiki rules, then removes OT in the app; also manual delete of OT is always allowed):
  * Injury taken: light / medium / heavy removes 2 / 5 / 12 OT and gives an effect.
  * Comfort: 1 comfort removes 3 OT.
  * Attention: 1 attention removes max(2, Str modifier) OT [OWNER; 'strength mod' = Str modifier, confirmed by parallel RL wording].
  * Other ways exist (manual).
- Rules text lives in the wiki: UI should link (small icon) from relevant tabs. [UI wish]
- [OWNER 2026-12-10, package 61] The program only MONITORS injuries and OT; the ways to remove OT (items, checks)
  are the player's. The Injuries tab has the button "Правила травм" that opens the owner's rule document
  (https://docs.google.com/document/d/1l4KyVopdcucCTNUmnr8mIlofrqEBbxVwr96YC7L32Rc) in the browser; the combat tab
  (document 13IL-AgN3BXbVmu9Q2hTuVMk_ZNSY4KP5vp5E6tUqFN8) and the Inventory tab (document
  1iAII8E58KHt60JxRPFJuRODnD54aF6-ulrpxFRlkfh0) have the same kind of button. The links are data the owner edits:
  wp/app/data/rule_links.json (a list: tab -> title -> url), not code.
- NOT BUILT on purpose [OWNER 2026-12-10, package 61: the player handles it]: restoring the balance by a check or
  by spirit, self-hypnosis, OT removal by checks or by destroying items, first aid (already in the short rest BP
  options), alignment / humanity (none; principles are in the drives), a 25-point ability buy (ability prices are
  the training rules only).
- Commands [package 15]: add_injury (take an injury: -2 / -5 / -12 OT), remove_ot_comfort(n) (-3 OT per comfort),
  remove_ot_attention(n) (-(max(2, Str mod) + attention course) OT per attention), raise_heal_rating(injury_id)
  (1 attention -> RL + max(2, Str mod) + attention course). OT never below 0; refused without OT, comfort or
  attention.

#### Injury [OWNER]
- Standard injury: penalty for N sessions, usually physical. Effects (generic effect system):
  -X to attack / damage / morale / any sheet value; lower or raise resource max; forbid options/limbs/actions.
- Roleplay-only injuries are recorded but have no mechanics.
- Permanent injury: separate row "Permanent injury". Cannot be healed normally; narrative removal only. Also feeds permanent pain (resources.md).
- Injuries can be added manually. Catalog may provide templates (light/medium/heavy).
- Injury effects [OWNER, package 14 D, Q89]: an injury has an effects list (the usual effect structure: penalties,
  bonuses, blocks, anything). They apply while the injury exists; the container view shows them; an injury can be a
  block source (e.g. block_balance_regen). The OT price rules stay. Tests: -2 attack, regen blocked, removing the
  injury removes the effect.
- Injury id [OWNER, package 12, Q70]: every injury has a stable id made by the program from its name (a number on a
  collision, the same scheme as other ids), stored on the injury and used by the status container view. Ids of the other injuries never change when one is removed.
  [OWNER, package 13, Q75] Ids are NEVER reused: the character keeps a counter (injury_counter, only grows); an id is
  "<name>_<N>" (cut_1, cut_2, ...). remove_injury(injury_id): manual, editor level, no resource cost; the counter
  stays, so the next injury gets a new number. Tests: remove by id, the others keep their ids, after removing cut_3 a
  new cut is cut_4.

#### Healing rating (RL) [OWNER]
- Each injury has a Healing Rating. Once per cycle (a cycle = a large span of in-world time, e.g. a skip; narrative tool announced by the GM) the player rolls d12 in an outside app; roll <= RL means healed.
- Base RL: light 3, medium 2, heavy 1.
- 1 attention raises RL by max(2, Str modifier) (e.g. light 3 -> 5 at minimum); the course of the healing rating adds to it
  (+1 per course, training.md). Some consumables/items directly reduce OT when used.
- The injury is removed BY HAND by the player. The app tracks its status and the related resources (HP, attention, comfort, sheet state).
- No automatic countdown, no auto-removal, no "end session" button that edits injuries or comfort.
- The app never removes comfort or edits injuries without a player action; no such button for now.

- Active injury gives its persistent penalties while it exists (e.g. broken arm: -1 to attacks).
- [OWNER 30 Dec 2026, package 101] One word on the screen: «Порог лечения». An injury has a description of the player (`Injury.text`), written
  when it is taken or later. It can put a status on the hero while it is there: healed = the status goes (held_by "injury:<id>").

#### Where the attention is spent [OWNER 2026-12-24, package 86]
- The tab "Injuries" has the actions themselves: remove OT by attention (several at once) and by comfort, raise the
  healing rating of the chosen injury (several attention at once). The same commands as in "Downtime".

#### An injury halved, an injury not felt [package 87C, «Сурцессанты»]
- «Лучшая медицина»: the severity of an injury is halved, one injury only once: the numbers of its effects are halved towards 0 (Q636).
- «Крепкое здоровье»: one own injury of choice does nothing until the end of the cycle.

## File: classes_magic.md

### Classes and magic

#### Class editor, 3 tabs [OWNER]
1. Basics: name, HP die (player picks), BAB progression, good saves (Fort/Ref/Will), as in current program.
   Checkboxes: has mana (has spellbook?), has slots, special resource 1, 2, 3 (name entered right here).
2. Abilities: same as race/feats: name + effect. E.g. rage, school of magic. Effects = generic effect system.
3. Maximums per level: slots max, mana max, ki/darkness/etc max; a formula may be used. Editable.
   Current mana/slots displayed elsewhere. Specific prepared spells live in the Spells tab.

#### Restore [OWNER]
- Slots: full rest, some narrative situations, short rest. On short rest slots may or may not return despite resource spent.
- Mana [OWNER, package 22 A1], two separate things:
  1. Rest regeneration (rest.md): the short rest option "Restore mana by regen" (free once, then 1 BP; the amount X is
     typed in, decided by the GM, no formula); the long rest restores all mana.
  2. Manual restore: command restore_mana(amount): a GM narrative effect or an ability gives mana at any time; up to
     the max (an over-max value is kept, never raised); refused while a block_restore covers mana; journaled.
  Tests: 2/10 + 5 -> 7; + 20 -> 10; 12/10 stays 12; blocked -> refused.
- Slots on short rest: the GM decides whether they return (manual).
- Other per-class pools: full restore on long rest (see rest.md).

#### Where abilities live [OWNER]
- Abilities paid with mana or slots belong to SPELLS.
- Abilities paid with ki, adrenaline or other special class pools live in class tab 2, tagged "ability" (RU: "sposobnost").
- Spells vs abilities are separate lists; no overlap in cost types.

#### Mana source [OWNER]
- Each class has its OWN mana table, entered by hand per level. Race/feats/abilities can add mana too.
- [OWNER, package 54] The caster classes carry their level tables (max circle + class mana, classes.md "Owner
  decisions package 54"); the Class tab sets the progression and the mana (by the table / by hand) without the
  catalog.
  Example: race gives 6, class level 1 gives 2 (or put 2 in class and 6 in a racial ability).

#### Spell cost [OWNER, confirmed]
- Circles 0-9 as in Pathfinder. Mana cost per spell is whatever the spell says (1, 3, 5 ... by circle); entered per spell.
  Circle table [OWNER, package 10]: circles 0-9 cost 0, 1, 3, 5, 7, 9, 11, 13, 15, 17 mana (used when no cost is typed).
- Mana level [OWNER, package 10] = the character's level: one mana spell (cost + armor penalty) costs at most that
  much (gear.md "Armor"). Checks (package 10 tests): table 0..17; overload = actions spent (usually 2), double for
  non-mana spells (slots: divine, bardic) and cantrips; a mana spell costs balance = its mana cost; OT from a short
  balance -> concentration DC 10 + 2 * OT or the spell fails; a spell from a magic item: no overload, no balance, no
  mana (item activation still costs spirit).
- Mage (mana user): balance cost = mana cost (0 mana -> 0 balance). Overload X = the actions of the cast [OWNER
  2026-12-29 21:27, replaces Q705: "a spell is read for 1 to 4 actions; if 0 then 0"]: free 0, immediate 0, swift 1, standard 2,
  full round 3, one round 4; several rounds, minutes, hours 4 [ARCHITECT]. Spell duration does not affect overload.
- OUTSIDE A FIGHT a cast adds no overload, whatever its time [OWNER 2026-12-29 21:29]; mana, balance and slots are paid as
  always, the counter can still be changed by hand. Tests: model/test_p99_cast.
  Default from the formula; the player may type another value at the cast.
- Non-mana caster: spends a slot of that circle, no balance loss, overload 2X.
- Cantrips (circle 0): characters with a circle-0 slot spend it, EVEN mana users have slots for circle 0 only.
  Characters who can cast cantrips but have no circle-0 slot at all: unlimited. Cantrip overload 2X for everyone.
- Examples: mage, circle 2 (3 mana), standard action (2): mana -3, balance -3, overload +2.
  Non-mage circle 1, standard action (2): slot -1, overload +4. Full-round (3 actions): mage +3, non-mage +6.
  One round (4 actions): mage +4, non-mage +8. All of these in a fight.
- Mage with less balance than the spell cost [OWNER]: balance drops to 0, +1 pain, OT = the missing part.
  The app shows the DC at once: "Concentration DC = 10 + 2 * OT gained, otherwise the spell fails".
  Example: balance 2, cost 5 -> OT 3, pain 1, DC 16.
- Spells from magic items and consumables give no overload and cost no balance [OWNER]. Item activation still costs spirit.
- Armor and shield spell penalties (extra mana cost, failure chance, failure mode "cancel" / "zero_balance"):
  gear.md "Armor" [OWNER, package 9]; package 54: mana casters have no failure chance.
- Not enough mana / no slot of the circle [OWNER, package 54]: the cast is refused, nothing spent ("Не хватает маны",
  "Нет ячейки этого круга").

#### Racial damage absorbers [OWNER]
- Absorption is 1:1; absorbed part does not hit balance (like temp HP). Other traits/classes/races may add other absorbers.
- Some races redirect damage: after temp HP, before HP, damage hits MANA and acts like temp HP.
  Model damage as an ordered list of absorbers (temp HP -> race pool -> HP), configurable per character.

- [OWNER, package 16 B] Circles 0-9 ONLY: no circle 10 or above anywhere (rules, data, code). cast_spell and
  learn_spell refuse any other circle with a reason.

#### Spells with a roll to hit [OWNER 2026-12-24, package 87A2 C]
- The field «нужен бросок на попадание»: none / ranged touch / melee touch / ordinary ranged / ordinary melee. Touch and
  ordinary take the same number of the sheet (ranged: Dex + BAB, melee: Str + BAB with everything that changes them); the word
  says against which AC the GM compares it.
- The cast pays and throws the hit (with the lucky one); the damage is a throw of its own. Without the field nothing changes.
- The catalog: marked where the text or the range says it (92 spells and powers); a spell that only gives a weapon, a later
  attack or an effect with its own touch is not marked. Tests: ui/test_p87c.

## File: classes.md

### Classes catalog [OWNER 2026-12-07, package 45]

Source texts of the owner (word for word, UTF-8): `Wp_claude/RULES/classes_src/` (koldun.txt, volshebnik.txt,
otstupnik.txt; reindzher, skaut, mekhanik: next packages). They are the source of the class rules: quoted, never
invented. Отступник is the class the owner calls "воин-маг". Mechanism: ARCH/mechanisms.md#class-catalog.

#### Owner decisions [OWNER 2026-12-07]
- D-C1: digitize class abilities of levels 1-6 as a catalog, like races. Digitize: resources, buffs, counters, class
  abilities, professionalism, hit die. NOT needed: BAB / saves / mana / other-energy tables per level. The player
  types those himself; they are already editable, so do not build level tables. Abilities of level 7+ and options
  with a minimum level above 6 are out for now.
  [Package 54, owner decision 1, below] the max spell circle and the class mana are level tables again: each caster
  class has its own (the class text columns); BAB / saves stay typed.
  [Package 102, OWNER 30 Dec 2026, replaces "BAB / saves stay typed"] the numbers of BAB and the saves are NOT typed: they follow the level by
  the tables of the class texts (`classes_src`, columns ББА, Стойкость, Рефлекс, Воля). All six tables equal the growth at all 20 levels: BAB
  high = level, medium = level x 3/4, low = level / 2, rounded down; a good save 2 + level / 2, a poor one level / 3. Колдун and Волшебник: low,
  good Will. Отступник: medium, good Will. Механик and Скаут: medium, good Reflex. Рейнджер: high, good Fortitude and Reflex. An own class
  chooses words: ББА low 1/2 / medium 3/4 / high 1, each save good (+2 at level 1) or poor (+0). An older hero with typed numbers keeps them,
  also when he takes the class again. Test: model/test_p102_class.
- D-C2: Колдун "Сила наследия" in the level table IS "Подход" (one ability, named twice). The player picks ONE of the
  9 approaches at level 1.
- Choice groups (approach, school, bond item, bond creature, secrets): each option is a single entry with a group tag
  and a "pick N" hint. The app WARNS and never blocks (the GM polices it). Package 46 (owner Q342 "режь"): every
  ability of an option is its own catalog entry (field option), plus one ready pack per option; the group / pick
  warnings count OPTIONS: an option counts as taken when any of its abilities is taken.
- Digitizing rule (all classes): mechanical = anything that changes a number on the sheet or needs a counter (a pool
  with a max formula and +/- buttons, charges with max and recharge, a status / buff with effects, counters, formula
  numbers); text with a reminder (a trigger where an event exists) for battlefield effects (other creatures,
  positions, terrain, summons). The app never rolls dice and never automates outcomes.

#### Owner answers [OWNER 2026-12-07, package 46]
- Q342 superseded, owner: "режь". Every ability of a choice option becomes ITS OWN catalog entry: approach, bond item,
  bond creature, school, Волшебник professionalism, Восточный колдун ("Щит тауматургии", "Барьер тауматургии"). Plus
  ONE READY PACK per option ("Тауматургия" = Щит + Барьер), as race packs do. The group / pick warnings keep working:
  an option counts as taken when any of its abilities is taken. Never block.
- Q333: own class professionalism costs 300 (confirmed, as built).
- Q337, owner: "СПИСОК КЛАССОВЫХ НАВЫКОВ, ОРУЖИЯ, БРОНИ, СКП НЕ НУЖНЫ В КЛАССАХ". The classes have no class skills,
  weapon / armor proficiency or skill points per level (entries, the class record, the class view). The source texts
  in classes_src/ stay unchanged. Consequence: the professionalism skills are not checked against a class list (Q346).
- Q339: Магическая башня base slots counted from the tower, which the 2nd professionalism builds: professionalism
  1 -> +0, 2 -> +4, 3 -> +6 (2 x professionalism once professionalism >= 2). Package 47, owner: "Магическая башня
  дает 0 / 4 / 6 и так далее" (package 46 had +0 / +2 / +4 by mistake).
- Q334, Q335, Q336, Q338, Q340, Q341, Q343, Q344: as is.

#### Owner decisions [OWNER 2026-12-07, package 49] (word for word)
- Hard rule: "Если я сказал, что работает определенным образом, значит определенным, и не другим. Не додумывать,
  спрашивать." Where the owner text says how something works, build exactly that; where it does not, no invented
  mechanics: the text stays with a reminder and an open question quoting the owner line. "Я не хочу повторять одно и
  то же по 10 раз": every owner decision goes into RULES/*.md and ARCH/decision_log.md at once.
- Q358, a bug: "Если число жетонов ненависти колдуна превышает его уровень … вызывает зверя". Hate tokens have NO max
  (a counter); the number "Зверь элдримансии: порог" = level.
- Q359: "Если сказано аналогично, значит тот же бонус". The Отступник Фамильяр = the Волшебник familiar (Голос
  фамильяра: the spell discount 2 x level; Компетенция фамильяра: +3 / +1 per 3rd level on the chosen skill; Захват
  маны), computed from the Отступник level.
- Q360: "Да, поэтому когда активна перегрузка и он не снимал метку магии, он будет получать бонус АЦ". Поле защиты:
  the wizard himself gets the deflection AC = overload while the mark is on.
- Q365, a bug: the familiar text "позволяет считать его специализированным и продвинутым": the chosen skill counts as
  specialized and advanced (on read; the stored tier is not changed). Клементин stays Кулинария +9.
- Q345-Q348, Q361-Q364: as is.
- D-C3: "Если мы активируем опцию и она дает баф, то баф применяется как стандартный баф. У нас есть система бафов и
  в ней есть нужные инструменты. Если это активка, то ее нужно вынести на панель и иметь возможность навести мышкой и
  увидеть КС, урон текущий и так далее." A buff-giving option is a standard status; an active is a panel button
  (command use_active) whose hover shows the live numbers (DC, damage, charges left, caps) and why it cannot be pressed.
- Field mark: "некоторые разовые, некоторые работают и у них есть лимит в зависимости от уровня". Every Волшебник
  bond / creature / school ability is classified ONLY by its text: (a) continuous while the mark / overload lasts,
  with the cap the text names, stops when the mark goes; (b) one-shot: the text says the mark is dropped: a button
  drops it and puts the ability's own effect as a status with the duration the text names; (c) per-time limits the
  text names (once per combat / session / month) as charges. No cap or duration named: none added (text + question).
  The table: Wp_claude/tests/PACKAGE49_REPORT.md "Field-mark table".
- Magic tower: "По сути башня дает доп. слоты базы. Эти слоты можно использовать просто как базу, а можно по
  договоренности с мастером заложить туда бафы, которые дают кнопки, или бонусы/бафы/другое." The 10 tower bonuses
  are BASE BUFFS (the Q330 mechanism, RULES/gear.md "Base"): they occupy X base slots (X = the number in brackets) and
  give their bonus until removed; over the slots: the usual over mark. The tower slots: +0 / +4 / +6 (Q339).
- Контроль поля: "мгновенным действием начать свой первый раунд с четырьмя раундами перегрузки, как если бы
  произнес кантрип 0 круга. Это тратит число доступных ему кантрипов в день." An active: the overload becomes 4 and
  1 cantrip charge is spent; refused at 0 cantrips; the hover shows the cantrips left; not blocked after round 1 (the
  GM polices it).
- Professionalism BY NUMBER: "Я поэтому и говорил тебе нарезать все способности". Packs "Профессионализм <Класс> N":
  Волшебник 1 = Научное колдовство + Контроль поля + 1 spell of the max circle; Волшебник 2 = Магическая башня + 1
  spell; Волшебник 3+ = 1 spell; Колдун per its text (odd: spell DC +1; even: a spell a circle above; each: "2
  продвинутых навыка … 1 ранг … 1 заклинание высшего круга" as a reminder). Buy of pack N: pay 300, the count +1, the
  abilities of number N; Add (editor mode): the same for free. Warnings, never blocks: N is not count + 1, or the
  count would exceed the level. The Training tab purchase for an own-professionalism class is the SAME code path as
  Buy of the next number. Клементин: exactly the pack 1 abilities, training 1000 / 0.

#### Owner answers [OWNER 2026-12-08, package 51] (word for word)
- Q380: "Мана — это источник из класса. Как и ББА, как и базовые спасброски (от класса + модификаторы статов +
  остальное)." The class record (Character.class_info) holds the numbers the player types in the class card
  (Character > Class card, editor mode; command set_class_numbers): class mana, caster type (mana / slots) for any
  class; BAB and Fort / Ref / Will for a typed-numbers class (D-C1). They add to the stored sheet base (a correction,
  0 by default); Sources name the class. Taking the same class again keeps them. Klementin: mana 8 = 6 race + 2
  class; BAB 0, Will 2, caster mana. Ragmal absorber order temp HP -> mana -> HP confirmed (kept).
- Q381: "Магия в доспехах" is an effect of the ability with the manual condition "в своём доспехе-фокусе".
  [OWNER, package 53, Q383 closed] "NO extra mana cost for casting in that armor. You pay the NORMAL cost anyway":
  target spell_armor_penalty_free 1: while it is on, the armor spell penalty (extra mana) is 0; the normal circle
  cost (mana / slot, balance) is paid. The failure chance: package 54 (owner decision 4, Q389 closed): a mana
  caster has none at all (gear.md "Armor").
  "Отбросить материалы": no feat text in the owner data: stays text.
- Cast (G4): the Spells tab Cast / Cantrip runs cast_spell; a cantrip (circle 0) spends one charge of the class
  cantrip ability (classes.json cantrip_charge, "5 кантрипов в день"), refused at 0.

#### Owner decisions [OWNER 2026-12-08, package 54] (word for word)
- Decision 1: "волшебнику, колдуну и отступнику дается разный прирост кругов и маны с уровнем. А также в классе нужно
  иметь возможность без каталога настроить себе того же отступника (ставить, например, ману вручную и выбрать
  прогрессию кругов)."
  Built: the class catalog entries Волшебник, Колдун, Отступник carry circle_table and mana_table (the class text
  columns "Круг заклинаний" / "Магическая энергия", index 0 = level 1; above the table = its last row); caster "mana".
  - Волшебник: circle 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 9, 9; mana 2, 4, 7, 11, 16, 24, 33, 44,
    56, 72, 88, 104, 120, 136, 152, 168, 184, 200, 216, 232.
  - Колдун: circle 1, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 9; mana 3, 5, 8, 14, 19, 29, 37, 51, 63, 81,
    97, 115, 131, 149, 165, 183, 199, 217, 233, 249.
  - Отступник: circle 1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 5, 5, 5, 6, 6, 6, 6, 6; mana 1, 2, 3, 5, 6, 9, 14, 17, 22,
    29, 34, 41, 50, 57, 67, 81, 95, 113, 133, 144.
  - The Class tab, without the catalog (button "Магия класса..."): "Прогрессия кругов" (by the own class table /
    Волшебник / Колдун / Отступник / Своя: a level -> circle table of 20 levels the player fills) and "Мана класса"
    (по таблице класса / вручную: a typed number, its source "вручную"); command set_class_magic; saved with the
    character (the chosen table is copied: the file works without the catalog). "Свой класс..." (set_own_class)
    makes a class record by hand (no tables: its progression and mana are set the same way).
  - CHANGED by the owner (package 55, Q393 closed): a class WITHOUT a mana table of its own has NO class mana by
    default ("нет маны класса"); the player chooses: the mana by hand ("вручную") or a mana progression (the mana table
    of Волшебник / Колдун / Отступник, chosen separately: "Мана класса: прогрессия"). The circle progression gives no
    mana (the package 54 fallback is removed). An own class ("Свой класс..."): the mana by hand or none (a table /
    progression is refused "own_class_mana"). A class with a mana table of its own reads it by default.
  - MAX CIRCLE = a sheet number of the chosen progression at the character level, shown on the Class tab with its
    source ("Волшебник, таблица класса" / "прогрессия: Отступник" / "своя прогрессия"); formula variable max_circle
    (0 without a table). Wired (Q366 closed): the school condition "перегрузка ... равна или превышает его удвоенный
    максимальный круг" (ClassActive.min_overload "2 * max_circle": a lower overload WARNS on the button, never
    blocks); the numbers Взрыв барьера 3 x circle (damage cut, Bull Rush), 2d6 x circle (dice count), Шаг через
    измерения 30 ft x circle, Предсказанная фортуна circle d20, Подавление боли 3 x circle temp HP and circle pain,
    Дождь магии circle (+ the target's vulnerabilities by hand), Поход по кошмарам 2 x circle rounds, Старение 2 x
    circle mark and circle damage; Неостановимое чудовище: the status gives +2 x circle to every stat and DR /silver
    2 x circle (fast healing: a number, the sheet has no fast healing); Магический клинок min(overload, circle) and
    min(overload / 2, circle) ("Максимальный бонус зачарования равен кругу волшебника"); a spell above the max circle
    (learn, catalog Buy / Add, the professionalism spell "Вашего максимального круга") WARNS
    (spell_above_max_circle), never refused.
  - Klementin (Волшебник 1): max circle 1, class mana 2 (+ Ragmal 6 = 8).
- Decision 7 (Q367, owner "да"): the worn armor AC bonus is the formula variable armor_ac; Бункерная защита shows the
  number "максимум скопленных временных хитов" = 2 * armor_ac (armor 4 -> 8).

#### Owner answers [OWNER 2026-12-14, package 63] (QUESTIONS_RC.md: "keep as built", the owner did not object)
- Q368: the mark «магического поля» drops when the overload reaches 0 at the zero initiative tick (or by «Стабильная
  магия»); typing the overload 0 by hand does not drop it. Kept as built.
- Q369: the one-shot wizard abilities whose effect is on another creature (Взрыв барьера, Подавление боли, Дождь
  магии, Старение): the button drops the mark only; the effect on the ally / enemy stays text. Kept as built.
- Q371: the 10 tower bonuses are shipped base items; only the numbers the sheet has are effects (Лаборатория,
  Серебряная и Золотая магия); the rest are names / text. Kept as built.
- Q394: metamagic changes the circle and the mana (+2 per circle); Quicken does not change the overload (2 actions);
  Heighten does not raise the DC. Kept as built (spells.md "Metamagic").

#### Structure
- Class entry (catalog kind classes, classes.json): name, hit die, own professionalism (its text; its numbers are class numbers),
  typed_numbers (BAB / saves stay the typed values, D-C1), spellbook, and for Колдун the known spells table
  (spells_known). Taking it sets the class of the character (one class: another class is refused, the same skipped).
- Abilities: single catalog entries (kind class_abilities, class_abilities/core.json), each carrying its pools /
  charges / statuses / effects / triggers / rerolls / numbers, taken like a race ability with the source
  class:<class id>; field level = the class level that gives it, group / pick / min_level / needs / excludes for the
  warnings; repeatable options (Изучение магии, Зона помех) may be taken again (<id>_2 ...).
- Option packs (packs/core.json, pack kind class_option, package 46): one per option, named as the option
  ("Тауматургия", "Связь с предметом: бижутерия", "Магическая школа: Отказ", "Восточный
  колдун"); Add / Buy takes every ability of the option (how the options were cut: Q345). The Волшебник professionalism is not an option pack since
  package 49: the packs "Профессионализм <Класс> N" (pack kind class_prof).
- Packs (packs/core.json, pack kind class_level): "<Класс>, уровень 1 (база)" = the class entry + the fixed level 1
  abilities; "<Класс>, уровень N" only where the level gives a fixed ability (Колдун, уровень 2 = Прямой контакт).
  A level that gives only a pick (Отступник 2, 4, 6: a secret) has no pack (assumption Q338).
- Warnings (view class, and the result of catalog_add / catalog_buy / pack_add / pack_buy): more options of a group
  than its pick allows; fewer (N more may be picked); an option above the character level; a missing "needs"; an
  ability held with one it takes away. Never a refusal.
- Formula numbers: named numbers an ability shows (approach DC ...), computed on read over level, stat modifiers,
  overload, professionalism (the purchases count) and pool:<id> (the current of a pool). Never stored.

#### Колдун (koldun.txt)
- d4; own professionalism BY NUMBER (package 49): the packs "Профессионализм Колдун 1..6" (300 each, Q333; the
  Training purchase = the pack of the next number; warnings, never blocks) with the reminder of the line "Вы
  получаете 2 продвинутых навыка ... 1 заклинание Вашего высшего круга"; "Каждый нечетный раз ... повысьте КС Ваших заклинаний
  на 1; каждый четный - выучите заклинание на круг выше": numbers (professionalism + 1) / 2 and professionalism / 2,
  the spell DC number 10 + Хар + the odd bonus (+ circle).
- Level 1 (base): Заклинания и магическая энергия (text + numbers), Отбросить материалы (text: the bonus feat is not a
  catalog feat), Регенерация маны (alternative loot: text). Level 2: Прямой контакт (status, number level / 2).
- Подход (group koldun_approach, pick 1): 9 options x 2 named abilities (package 46: 18 entries, 9 packs); "КС
  спасброска составляет 10 + ХАР + половина уровня колдуна" = number 10 + cha_mod + level / 2 on the abilities whose
  own text has a save (Щит тауматургии, Облако цераномансии, Волны и Фонтан гидромансии, Идол танатропии, Ненависть
  элдримансии). Тауматургия: pool barrier charges max "уровню
  колдуна/3 (округлить вверх)" = (level + 2) / 3. Экзомансия: pool temporary mana 2 x level refilled at the combat
  start, counter echo points, number echo / 5 (DC). Пиромансия: counter passion (number). Гидромансия: counter wave
  charges, zero-initiative reminder with a -1 button. Танатропия: counter harvest charges, zero-initiative reminder.
  Элдримансия: hate tokens = a counter without a max (package 49, owner Q358), +1 / -1 buttons, the number "порог" =
  level (more tokens than the level = the beast), the beast status (10 ticks, +5 ft speed). Геомансия, Сакромансия, Цераномансия: numbers and text.
- Known spells: the table is data; learning a spell of a circle whose known spells reach the table number costs
  double ("Превысив этот лимит, колдун тратит в два раза больше очков тренировок"; Q336).
- Восточный колдун: 5 entries, one per line (package 46, Q345) and one pack; the line "Вы теряете способность «прямой
  контакт»" warns when held with Прямой контакт.

#### Волшебник (volshebnik.txt)
- d4; spellbook (50%: the class spellbook flag);
  5 cantrips a day = 5 charges, refilled by the long rest; bonus language (text).
- Связь с предметом (group volshebnik_bond_item, pick 1): 5 categories x (the bond itself + 3 abilities; package 46:
  4 entries and a pack each). Overload-scaled bonuses read the
  CURRENT overload (buffs.md "Value from the current overload"): Бижутерия "Магическое сдерживание" luck bonus to AC
  and CMD = min(overload, level); Посох "Поле искажений" saves + overload, Резервуар магии pool max level; Доспех
  "Бронированный маг" armor skill penalty smaller by level / 2; Оружие numbers (overload, overload / 2, level / 2);
  Книга "Стабильная магия" one charge per combat.
- Связь с существом (group volshebnik_bond_creature, pick 1; package 46: the bond + 3 abilities, a pack each): Фамильяр (spell price discount 2 x level, pool Захват
  маны max level by the long rest, number 3 + level / 3), Муза (numbers), Аватар (max HP + level).
  Package 48 (owner: Q354 is a bug): "Компетенция фамильяра" (+3 circumstance, +1 at every 3rd level) is an EFFECT
  on the skill the player chose for the familiar: 3 + level / 3 circumstance on that skill (the ability asks a skill
  choice; the class view warns until it is set; ARCH/mechanisms.md#effects-and-targets "chosen target"). Package 49
  (owner Q365): the chosen skill counts as specialized and advanced (choice_tier, on read).
- Магическая школа (group volshebnik_school, pick 1): 8 schools (package 46: the school entry + its quoted abilities,
  a pack each); the mark "магического поля" is a status (an On button) of the school entry; "КС как 10 + интеллект +
  перегрузка" = number; Превращение «Нечеловеческая мощь»: its own mark button, the mark gives attack + overload and a
  damage + overload of natural attacks, the unarmed strike too (package 94B; "заряд поля" read as the overload, Q340); the first
  natural attack of a round goes against the touch AC: the row says so until it is made.
- Professionalism BY NUMBER (package 49; package 46 had one option pack): packs "Профессионализм Волшебник N" (1 =
  Научное колдовство + Контроль поля (an active: overload 4, a cantrip) + the spell reminder; 2 = Магическая башня +
  the spell reminder; 3-6 = the spell reminder); Магическая башня "+2 слота базы за каждый вложенный профессионализм"
  counted from the tower (the 2nd professionalism, owner Q339): base slots 2 x professionalism once
  professionalism >= 2 (1 -> +0, 2 -> +4, 3 -> +6; package 47 owner), shown also as the separately marked number; package 49 (owner): the 10 tower bonuses are
  BASE BUFFS (catalog items "Башня волшебника: <name> (X)", X base slots; Лаборатория +1 to linguistics / magic
  devices / magic art, Серебряная магия +1 saves, Золотая магия a reroll (1 charge, refilled by hand); the others
  text only).
- Field mark (package 49): every school mark status has the tag field_mark; it drops at overload 0 (the tick, an
  active); Поле защиты = deflection AC = overload while the mark is on (Q360); the one-shot (b) abilities have a button
  "сбросить метку" (+ their own status: Шаг через измерения, Предсказанная фортуна until the end of combat;
  Неостановимое чудовище 5 rounds); Стабильная магия an active (overload 0, its charge per combat).

#### Отступник (otstupnik.txt)
- d6; spellbook; 5 cantrips a day (charges); no own
  professionalism (the 300 option). Фамильяр (secret, package 49 owner Q359) = the Волшебник familiar from the
  Отступник level (discount 2 x level, competence on the chosen skill counted specialized, Захват маны pool level).
- Нестабильная энергия: pool max level + Int mod (manual: "не восстанавливается самостоятельно"); "раз в день ...
  восстановить ... модификатору интеллекта" = one charge by the long rest and a button gain_pool int_mod;
  "сопротивление магии 10 + его количество нестабильной энергии" = effect spell_resistance 10 + pool:unstable;
  "перенести любое количество своей свободной маны в нестабильную энергию и наоборот" = command transfer_pool_mana
  (above the max refused, Q335).
- Магический секрет (group otstupnik_secret, pick 3 + level / 2: three at level 1, then one at each even level):
  every secret with a minimum level <= 6 (41: the main list + Импровизация, Изучение магии продвинутое, Опутывающая
  атака, Упрощение заклинаний продвинутое); a secret that spends unstable energy has a -N button; statuses for
  Магическая точность (insight + Int mod to attacks), Магический щит (shield + Int mod to AC), Теневая вуаль (+5
  stealth); numbers for the damage dice and the scaling. Package 48 self-review: Защита от школы "+1 к спасброскам
  против заклинаний этой школы ... на каждом кратном пятому уровне" = a situational save effect 1 + level / 5;
  Изучение магии, продвинутое "штраф к Искусству Магии -5 для этой проверки" = a situational -5 on Искусство магии.

#### Assumptions
Package 45: Q335 transfer above the max, Q336 the double price, Q338 packs, Q340 Превращение, Q341 "в день" = the long
rest, Q343 durations, Q344 implicit needs: confirmed as is by the owner (package 46; ARCH/questions_archive.md).
Package 46: Q345 how the options were cut, Q346 professionalism skills without class lists (OPEN_QUESTIONS.md).

#### Tests
- tests/model/test_pkg45b.py (structure, warnings, packs), test_pkg45c.py (Колдун), test_pkg45d.py (Волшебник),
  test_pkg45e.py (Отступник): numbers by hand from the quoted owner lines; test_pkg46a.py (the cut options, the option
  packs, the owner answers Q337 / Q339).

#### The card "Professionalism" and the wizard's tower [OWNER 2026-12-24, package 86]
- The card stands on the tab "Class" from the first professionalism of a class that has its own; no professionalism =
  no card. Its parts are data (wp/app/data/prof_card.json), each from a level; the next level is shown in grey. A part
  "one of N modes chosen at the start of a session" (a later class) must fit the same list; not built.
- Wizard 1: "Scientific sorcery", "Field control" with its button, "a spell of the maximum circle: N of M" (free).
  Wizard 2+: one more spell each time and the TOWER section; slots 4, 6, ... (2 per professionalism from the second).
  Koldun: skills (words), a spell of the highest circle, the DC bonus, from 2 the circles above. Otstupnik has no own
  professionalism (Q580).
- Tower: the ten bonuses are a category of the class, not things. Only into the tower slots (the editor mode may go
  over). Making or changing one costs 25 mana, in portions; removing is free. A bonus acts when it is finished AND the
  player is in the tower ("I am in the tower" = a status; a character without that status is in, Q581). Library: the
  player chooses the four knowledge skills. Battle, bronze, source, field, secret, maze: text only (Q579).

#### One press of an ability [OWNER 2026-12-24, package 87A2 A]
- One press = its price, its throw and its status; one undo. A price that cannot be paid refuses the whole press; anything
  else only warns (no weapon in the hands: the energy is paid, the bonus goes nowhere).
- With a roll to hit the press throws the hit and the lucky one, the damage is a throw of its own; without one the damage goes
  with the press. «При заклинании» = a tick for the next cast, paid by the cast, off after it.
- A talent may give a grade of armor, shield or weapon: the higher of the given and the bought one counts; the talent gone =
  the grade gone.
- The save an ability asks for is a formula of its entry (throw.dc); the secrets of the Otstupnik: 10 + Int modifier + half the
  level [OWNER 2026-12-25]. It stands on the button, in the hover, in the text of the roll and in the log.
- A class brings the feats its text gives by itself, free (grants_feats), like a race; taken off with it.
- The number of actions of a button and its tag «Атака» are changed in the form of the ability [OWNER].
- Tests: model/test_p87a2a, ui/test_p87a2u, model/test_p87b_row, model/test_p87b_brings.

#### Механик (mekhanik.txt) [OWNER 2026-12-25, package 89B]
- The text word for word: RULES/classes_src/mekhanik.txt; the entries wp/catalog/data/class_abilities/mekhanik.json (111).
- FUEL: a pool, 3, 5, 7, 10, 13, 16 ... by level (all 20 levels); everything he makes pays from it. 1 BP = a third of the
  maximum rounded up, out of combat. The long rest fills it [OWNER 2026-12-25 20:18,
  package 91, Q616 closed]. At 0 a press is refused with the reason.
- EXOSKELETON: a mode = a status with the effects of the upgrades; off = nothing counts. Start: 1 fuel, 3 actions, no worn
  armor. After every 5 rounds (10 with the economical suit) 1 fuel more by itself, or it goes off; a reminder one round before.
- Difficulty of everything he makes: 10 + level / 2 + Int.
- PROFESSIONALISM: + number of professionalisms on every advanced and specialised craft; the factory (one thing of the catalog
  or one bonus of his own, without a cost, until the next choice); the storage 3 x professionalisms, full after a long rest;
  "destroyed" = both are gone for two long rests, the fuel in the storage too.
- MACHINES: Alpha is a companion with the shared mode; the others are reference cards (RULES/summons.md).

#### Options by points (package 89B)
- A choice group whose options have a price (points) and a limit (a formula, also "one more at 4, 7 ..."): the exoskeleton
  4 + level points, the inventions 1 + level. Data: the entry (group, pick, points, limit, repeatable) and
  wp/app/data/option_groups.json (how the window groups them, which status marks the set as used, for good or not).
- Too many points or copies are said, never refused. A change is one command (change_options) and one step of the undo.
- The exoskeleton: free in the creation and until its first start; after it a change that DROPS something costs 2 time points,
  adding is free. An invention is for good: only the editor mode takes it back.
- The first talent of a branch brings its base ability; the last one taken away takes it along.
- Tests: model/test_p89b_mekhanik, ui/test_p89b_ui.

#### What was only words [OWNER 2026-12-25, package 91]
"Read each text word by word and build what a program can count." Tests: tests/model/test_p91_words.py.
- Ticks of a cast (`at_cast`, `wp/commands/cast_more.py`): "Цепочка заклинаний" = 1 mana and 1 balance off every spell of
  the chain, never below 1 (Q631); "Слезы сакромансии" = HP 2 x circle instead of the mana and balance 2 x circle on top of the
  price; "Резервное заклинание" = paid now, kept in a status, let out by its button: 1 action, no price, once.
- Said at every cast with its circle, no button (`always`): "Фронт цераномансии", "Броня геомансии" for an ally.
- "Броня геомансии" on himself: the typed circle is added to a natural armor (a resource of the status); it goes with the status.
- "Слезы": the reaction gives half of the present HP away (rounded down).
- "Связь музы": 3 mana = 1 spirit for the muse; another muse = 1 OV. "Амбиции аватара": a seed sprouts free, no seed = 1 comfort; the
  end of a mission reminds of it. "Длань призывающего": the rounds of his creatures stand while the field mark is there.
  "Поле аналитики": a reminder with the mark. "Научное колдовство": mute / 20 = rounds of overload, rounded down (Q632).
- "Модуль обороны" (Q625): a shield of the bag in the more arms covers the side he chooses (left 4 7, right 6 9, behind 7 8 9),
  it does not stack with another shield; free arms parry with his usual parry (no other number).
- Races: "Бездонное брюхо" 10 x / 30 x item level; "Очищение крови" 4 HP = 1 round off a chosen negative status; "Гибкость морского
  хищника" the typed actions come back; "Жизнь среди ужасов" 2 actions once per combat; "Сохранение состояния" a warning when a
  characteristic is lowered above 0 HP and BP; "Авангард" a word at the speed.
- "Восточный колдун: магия крови" stays words: its rules are in another document (Q633).

#### The families and the orders of Годбаунд [OWNER 2026-12-25, package 87C T]
- «Жажда» of the Алазар: the button «Выпил кровь» marks the cycle. «Конец цикла» without the mark puts «Жажда» on by itself and
  says so; with the mark it only takes the mark away. Drunk while thirsty: it goes at once. While thirsty the fencing, the given
  steps of the group and the buttons with spirit do not work; the bite and Dexterity 18 stay. A new character is not thirsty.
- «1 БП вместо короткого отдыха» (Хенок): what a short rest gives, for 1 BP. Tests: model/test_p87c_templates.

#### Скаут (skaut.txt) [OWNER 2026-12-24 / 25, package 88 B]
- The pace: 0 .. level + 1. It does not run out by itself and not at the end of a combat [OWNER 14:15]; "empty at the zero initiative" is a
  tick, off by default. In a combat only, by itself: +1 a movement, -1 a received damage whatever takes it (HP, temporary HP, balance
  [OWNER 13:38]), -1 a Vulnerability, -1 flanked when a round begins, everything after a round without a movement, everything when the
  balance falls to 0 into the trauma; each once a hit. By a press: in the back / close to an ally / killed; through the cell of an
  enemy once a round. Each cause can be switched off; each is a line of the log of its own.
- Spending, 1 point each: Рывок (speed +5, not more than his own speed; +2 to the skills of moving), Импульс (dodge +1 against melee,
  Fort +1), Реакция (dodge +2 against ranged, Ref +1), Адаптация (attack +1, Will +1): they add up and go at the next round.
- Прессинг = extra damage (combat.md "Extra damage of an attack"): from pace 2; the die by the movements of the round before the press
  1d4 / 1d6 / 1d8 / 1d12; dice = pace / 2.
- Кипящая кровь (level 2): a round without a movement ends: level + pace (counted before the loss) temporary HP and damage, only with pace > 0.
- Example: level 2, maximum 3; two movements: pace 2, 1d8; a hit: pace 1, the add-on is grey. Tests: model/test_p88b, test_p88k, app/test_p88a.

#### Рейнджер (reindzher.txt) [OWNER 2026-12-24 / 25, package 88 C]
- Every professionalism: a weapon group (weapons.md "A group as a gift", not above Expert 2 [OWNER 13:51], difficulty up to 2), a step of
  armor or shields, 2 points of one skill or one skill of the list advanced. X of the focus = the number of professionalisms.
- The focus: one of five modes, it stays until another is chosen [OWNER]; chosen again it starts anew. Clash: X charges; after an attack
  "the roll again (-1)" and "+10 to the confirmation (-1)"; a favoured enemy switched on gives its bonus as charges once a combat.
- The favoured enemy: +2, at level 5 a second one and +2 for the first: damage, attack, saves, CMD, AC and the skills of the text while it
  is on; of several only the largest; off with the combat. The same as extra damage of one attack.
- The style (levels 2 and 5): a feat without its conditions / four steps of weapons as he likes [OWNER] / words.
- Spells from level 4: caster level = level - 3 (an exception; other casters with mana = level [OWNER, package 93 Q656]).
- The class that casts by an ability [OWNER, package 93]: `reind_spells` (level 4) is the source. With it: in Годбаунд the mana of the class
  table (1, 2, 3, 5, 7 ... = the table of the Проклятый [OWNER 14:56]), in Классик and Ранниаг the slots of the table "1 круг ... 4 круг" of
  the class text ("-" none, "0" only the bonus). Without it neither. Bonus slots: circle c gets (mod - c) div 4 + 1 if the Wisdom
  modifier >= c (Pathfinder). A spell of circle c needs Wisdom 10 + c: a warning. A number typed by hand wins. Data: the ability carries
  `slot_table`, `slot_stat`, `mana_table`; the class entry has `tables_by_ability`. Tests model/test_p93_slots.
- The bound animal: summons.md "A bound animal". Tests: model/test_p88r, test_p88c, test_p88n, ui/test_p88w.

#### All classes are common [OWNER, package 93]
No class, class ability or pack of a class carries a rule set: every class is offered in all three. Only things and templates belong to
Годбаунд; weapon groups, shops, armor and races keep their module.

## File: resources.md

### Resources

#### HP and temp HP [OWNER]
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

#### Damage pipeline [OWNER]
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

#### A hit from parts [OWNER, package 73; L1, UI/DESIGN_SYSTEM.md 10.3]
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

#### HP by hand [OWNER 2026-12-21, package 74, Q507]
- A click on the HP number or its flask: a number (set) or +N / -N, with the box «Не начислять ОТ» (on by default).
- On: a plain change: no reductions, no balance, no ОТ, no pain. Off: a LOSS is an ordinary hit of that number without a
  type (the simple hit of the damage window); a gain stays a plain change. One journal line, one undo.
- A one-time "HP -N" of a source (a status, a consumable) stays a plain change.
- Test: HP 20, balance 3, -7: on: HP 13, nothing else; off: HP 13, balance 0, ОТ +4, pain +1.

#### Balance [OWNER]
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

#### Pain [OWNER]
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

#### Zero initiative phase [OWNER]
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

#### Spirit, mana, overload [OWNER]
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

#### Class resources [OWNER]
- Class pools (Ki, Darkness, Paladin defense points + Holiness) look/work like HP, mana, spirit. Players define in editor/catalog.
- Rage-like buffs show charges left (2/3) and duration; duration ticks with initiative.

#### Comfort [OWNER]
- Resource burned during play or exchanged for training. [OWNER 2026-12-10, package 61; replaces "Max formula
  5 + 5*level"] "максимум комфорта 10 (на начало цикла, игрок просто следит, чтобы потратить лишнее)": comfort max =
  10 (constant training.comfort_max) at every level, still changed by effects "comfort_max" (class/race/items).
  The exchange rate is unchanged: 1 comfort = 5 + 5 x level training (training.md).
  Tests: level 1 / 3 / 7 -> max 10; effect +2 -> 12; 13 comfort -> shown red (over max), never blocked.
- Chip goes red when current > max; player spends it down by the next session (see Over max).

#### Comfort per fight [OWNER, package 38, decision 5; closes Q280]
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

#### Over max [OWNER, confirmed]
- ANY resource (HP, mana, spirit, comfort, ...) may exceed max: usually consumable effects, sometimes narrative (rare).
- Normal gameplay (regen, healing, rest, tick) never raises above max: clamp.
- Manual set / overfill is allowed and must NOT be clamped. Design: two ops: restore(clamps) and set(no clamp, flagged over-max).
- Over-max is shown (red chip), not auto-trimmed. Comfort: player must spend down before next session
  (starts session at its start value); no engine enforcement, only the red indicator.
- Temp HP is still its own pool (see above); over-max HP is a different, rare case.
- So audit A054 (no clamp) is NOT a bug; A053 (crash on HP setter) still is.

#### Base, attention, money -> gear.md / narrative.md

#### Resource pools [OWNER, package 13 C]
Mechanism: ARCH/mechanisms.md#pools.
- A pool is a character-level counter (Ki-like): id (made by the program), name, max (a number or a formula, buffs.md
  "Formulas"), current (shown as is, also above the max, package 16 A6), restore: "short_rest" | "long_rest" | "combat_start" | "manual";
  restoring sets it to max (an over-max value is not lowered).
- Commands: add_pool (current = max unless given), edit_pool, remove_pool, spend_pool(pool_id, n) (refused below 0),
  restore_pool(pool_id). The short rest restores "short_rest" pools; the long rest restores "short_rest" AND
  "long_rest" pools (a long rest includes a short one) [OWNER, Q88]; start_combat restores "combat_start" pools;
  "manual" pools never restore by themselves. Default restore of a new pool: "manual" [OWNER, Q90 accepted].
- Statuses may pay their per-round cost from a pool (buffs.md "Per-round cost").

#### Resources from sources [OWNER, package 68; L3, L5, Q461, Q464, Q467]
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

#### Rule switches [OWNER, package 14 G]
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

#### Journal [OWNER, package 14 H]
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

#### Rule switches of races and abilities [OWNER, package 36, decisions 3, 17]
- A declared list in data (wp/rules_data/switches.json), read through one function: at_negative_hp (dying / nothing /
  status:<id>: HP below 0 turns that status of the character on instead of dying), death_pain_cap (= pain_cap),
  heal_percent (every heal by the Heal button is positive energy: -50 = half), exp_percent (-25 = a quarter less
  experience), pain_reduction (effective pain lowered by N, never below 0), natural_regen_percent (the HP of a rest:
  100 = double), injury_points_reduction (a trigger action: OT - N by a button).
- Tests: heal 10 at -50 % -> 5; xp 100 at -25 % -> 75; pain 3 - 2 = 1; a rest gain 3 at +100 % -> 6.
- Damage absorbers (classes_magic.md "Racial damage absorbers") may be limited to damage types and stand after temp HP,
  before HP: the static pool of an azana takes only electricity (7 electric -> the pool -7, HP untouched); mana before
  HP for a ragmal.

## File: items_tabs.md

### Item tabs: Inventory, Unload, Doll, Base; money and food [OWNER, packages 69, 70]

Mechanism: ARCH/mechanisms.md#item-places. Weight, item HP, activation: gear.md; the list of slots: doll.md.
Window: UI/TABS_INVENTORY.md.

Weights are in balks, «б» (gear.md "Weight", package 72); "L" in the lines below is the same unit.
#### Where an item lives [OWNER, package 70: the correction, replaces Q482 of package 69]
- An item WITHOUT a slot is an ORDINARY item: it lives in the bag («Инвентарь»); it may be put on «База» and taken back. It
  cannot be worn: there is no place for it on the doll.
- The checkbox «Нематериальный» on the item = a base buff: weight 0, it MUST be on «База», cannot be moved out, cannot be
  worn. ONLY these items give bonuses from the base; any other item on the base is only stored and gives nothing.
- «База» is just a second bag from which some things (the «Нематериальный» ones) cannot be taken.
- The slot is read from the card (derived, nothing is rewritten in a file): the typed slot; else the hands (a weapon, a
  shield, anything that needs hands), the armor slot (an armor bonus), the unload (a thing with a quantity). Nothing = no slot.
- Every item has a place: bag, unload, doll, hands or base. Unarmed combat is in none of them (below).
- Tests: a ring without a slot: place bag, refused to wear, moves bag <-> base, +1 AC counts nowhere; the same ring
  «Нематериальный»: place base, weight 0, refused to wear and to move, +1 AC counts; a ring with the slot "fingers": in the
  bag it gives nothing, worn +1.

#### Bag («Инвентарь»)
- Everything that is not worn. Shown: picture, readable name, effects in words, weight, charges, durability, state; only
  the buttons that fit the item. «Надеть» (an item of a slot goes to the doll), «В разгрузку» (a consumable), «На базу».
- «Сбросить сумку» = gear.md "Bag" (the weight of the bag and of the food does not count until it is picked up again).
- Durability: shown as "7 / 10"; the window sets it or takes damage (gear.md "Item HP").

#### Item data never disappears [OWNER, package 69, Q487]
- "An item's resource exists while the item is owned (bag included); taking an item off / moving it between tabs keeps
  all its data (charges, durability, edits, resource values)."
- Worn in another slot than its own: the card keeps its own slot (Item.worn_slot remembers the chosen one).
- Tests: a wand with 3 of 5 charges, 4 of 6 HP, a resource 1 of 2: worn, taken off, to the base, back: the same card.

#### «Количество» or «Заряды» [OWNER, package 70; replaces "a consumable = charges" of package 69, closes Q491]
- «Количество»: what is used up: arrows, potions, scrolls, bought things (the checkbox «Расходуется», Item.consumable, and
  ammunition). It changes only by hand (-1 / +1 / «Задать»: bought more arrows, no maximum, not below 0) and by «Использовать» (-1).
- At 0 the row turns grey and stays (weight 0). The checkbox «Удалять, когда закончится» (per item, off by default) exists
  ONLY for things with a quantity: at 0 the item is deleted by itself, in the SAME undo step (undo brings it back).
- «Заряды»: abilities and items like a wand: now / maximum. Each has a moment when they come back, chosen in its form: «Конец боя»,
  «Короткий отдых», «Длинный отдых», «Конец цикла», «Только вручную» (and «Начало боя», which the core already had:
  rest.md "What is restored when"). Charges at 0 never delete anything.
- A «Нематериальный» item may ALSO have a quantity (a base bonus with a finite supply): it stays on «База», never goes to
  «Разгрузка», gives its bonus while the quantity is above 0; -1 / +1 / «Задать» / «Использовать» work there; at 0 it is grey and
  gives nothing (or is deleted, with the checkbox).
- A thing with both the mark «Расходуется» and charges in its form counts its quantity.
- Tests: arrows 20 -> Use -> 19; 1 -> 0: still there, grey, weight 0; with the checkbox 1 -> 0: gone, one undo -> 1; a wand 1 of 3
  -> 0: still there, the checkbox refused; its charges come back at each chosen moment and at no other; a base item +1 AC with a
  quantity 1: 11; after Use 10, still on the base.

#### Unload («Разгрузка»)
- The material things with a quantity live here: a bought or new one goes here by itself; it may be moved to the bag or to
  the base by hand (there it is only stored).
- «Использовать» also starts the status of the use (gear.md "Consumables").
- Capacity in balks («б»): over it a warning (gear.md "Belt (unload)").

#### Doll («Кукла»)
- Every slot has a picture of its TYPE; a worn item with a picture of its own shows that one. The pictures are simple
  line drawings made for this program (wp/ui/data/slot_icons.json), no foreign licence.
- A click on an empty slot lists the fitting items of the bag (then the items of other slots: allowed with a warning); on
  a filled one: take off, the item card, change, the other hand.
- Wide tab: the tiles around a figure; narrow: a compact grid.
- «Рукопашный бой»: always ready, also with both hands busy; nothing can be put into it; not an item of the bag, cannot be
  moved or dropped. «Изменить» makes an own version BESIDE the base card: the copy is edited or deleted, the base card
  always stays.

#### Base («База»)
- A second inventory. «Слоты базы: занято / всего» instead of the weight; over it a warning, never a block. A click on the
  counter opens the purchase of a base slot, the same window as on «Тренировка».
- ANY item has the number «Слоты базы» (Item.base_slot_cost, 1 unless typed). It matters only while the item lies at the
  base: there only the slots count (no weight, no load); in the bag, on the doll and in the unload only the weight.
- Only the «Нематериальный» items give bonuses at the base, and they cannot be taken from it. Any other item can be moved there
  and back; there it is only stored and gives no bonuses.
- Tests: a chest 100 L with 2 base slots: bag -> load +100, base 0; at the base -> load +0, base 2. A sword with +1 attack at
  the base: attack unchanged. A «Нематериальный» laboratory, skill +2: the skill has +2.

#### Money («Деньги») [OWNER, packages 69, 70; replaces "money is narrative", packages 17 and 42]
- One plain number the player types and changes freely (Character.coins), a fraction too since package 72 (Q503). No silver, no gold, nothing is converted.
- [OWNER, package 70, closes Q489] "Prices are plain conditional units: "15" = 15, "15 пр." = 15." The number of the card is the
  price, the word after it is not read ("3 gp" = 3).
- [OWNER 2026-12-17, package 72] The weapon prices that were in silver are divided by 10 (the scale of the armor now): a
  dagger 1, a crossbow 1, a stiletto 0.5, spiked gauntlets 0.5, a staff 0.2, bolts 0.1. Nothing else changed. Q495: one unit
  later, owner.
- A catalog purchase takes the price of the card. Items without a price are loot: they can only be added for free
  («Добавить»). Below 0: a warning, never a block.
- Tests: 25, a dagger for 1 -> 24; 0 -> -1 and the warning; 1 - 3 x 0.1 = 0.7; undo gives the money back and takes the item away.

#### Food («Еда») [OWNER, package 69]
- The number of pieces and the weight of ONE piece; load += pieces x weight. "Nothing more complex." The food lies in the
  bag: a dropped bag takes its weight away too.
- Tests: 6 pieces of 2 б -> load +12; 5 of 0.1 -> +0.5; the bag dropped -> +0. [OWNER, package 70, closes Q492: yes]

#### Old files [OWNER, package 76; replaces the reading of old files of package 70]
"Нам плевать на старые сохранения и работу над их открытием. Мы приведём всё к общему знаменателю через каталог и связанные с
ним источники и возможность по образцу создавать свои." No code reads an old file in a special way: unknown fields are dropped,
the rest of the file is taken as it is.

#### Brand of a thing [OWNER 2026-12-23, package 84]
The line «Бренд» of a thing is a list: «Без бренда», the organisations of the character, those of the catalog (choosing
one also gives the character its card), «Свой текст...» (the old plain word). An organisation removed while things have
it: the things keep its name as plain text. «Копировать код» carries an own-made organisation. The stamp stands in the
lower right corner of the thing's picture (lower left in a cell of the quick panel), beside the name in lists with small
icons; the strip of stamps at the top of «Инвентарь», «Кукла», «Разгрузка», «База». Count and bonuses: modules.md.

#### Tower bonuses are not things [OWNER 2026-12-24, package 86]
- The list of items and the tab "Base" do not show them; they live in the tower section of the card (RULES/classes.md).
  Their ids stay; a character who has them keeps them, finished.

## File: gear.md

### Gear

The tabs of the items, the place of an item, charges, money and food: items_tabs.md [OWNER, package 69].

[OWNER 2026-12-23] Words on screen (the glossary of package 60): item HP = «ХП» (en HP), hardness = «Прочность» (en hardness). Ids and field names in files keep their old English names (`durability` = hardness, `hp`).

#### Doll [OWNER]
- Doll = worn or ready items. Two hands: items in hands needing > 2 hands total cannot be equipped. Rest of doll is worn.
- Hands [OWNER]: there is no separate shield slot. The two hands are one shared slot for everything that needs hands:
  weapon, shield, any special item (misc). An item has a field "hands" (0, 1 or 2); the hands of items held in the hands
  add up to at most 2 (a two-handed weapon takes both; shield + two-handed is impossible). Allowed: shield + weapon,
  weapon + weapon, two-handed weapon, special item + weapon. The shield bonus to AC (type shield) works only while the
  shield is held in a hand, not while it lies in the bag.
- Armor, helm, glasses, etc. Character slots: see doll.md.
- Magic items may need activation: 1 spirit per "day" (until the short rest) or 5 per "decade" (until the long rest,
  package 10 decision I); cost may scale or have an alternative.
- Requirements: "Qualification N" or Court level X.

#### Qualification
Mechanism: ARCH/mechanisms.md#qualification-abilities.
- Tied to a specific item; does not work for other items (training.md). In levels, each level costs 50 training.
- [package 55, Q385 closed] The item field "Квалификация (нужный уровень)" = the qualification LEVEL this item needs.
  Fewer levels bought for it = the yellow mark and the warning on Надеть / В руки / Использовать / Активировать, never a
  block. Buy the next level from the Inventory: the row button "Квалификация +1"; the hover says "куплено X из N" and
  the price of the next level (50). Tests: level 1 = 50, level 3 = 150.
- [OWNER, package 43, decision 3] The levels unlock the item's QUALIFICATION ABILITIES ("способность квалификации" /
  "квалификация оружия X"; en "qualification ability"; NOT "hidden properties", NOT "specialization"). Most weapons
  have none. An item that has them may give them LEVELS with different bonuses (e.g. qualification 1 = the bonuses of
  feats with this weapon, qualification 2 = a damage bonus). A level acts when the qualification of that level is
  bought for THIS item (training, 50 per level, training.md). The text is ALWAYS visible (no "???"); a level not
  reached yet is shown inactive with "нужна квалификация N". It works ONLY while the item is in a slot (worn or held).
  It is like an activated magic item property, and a magic item may ALSO have qualification abilities: the two are
  independent (the activation tabs never switch them). (The package 25 text: ARCH/rules_archive.md.)
- Tests (tests/model/test_pkg43d.py): a sword held, level 1 = +1 attack, level 2 = +2 damage, training 1000:
  qualification 0 -> nothing, both texts shown, both inactive; 1 (50 -> 950) -> only +1 attack; 2 (50 more -> 900)
  -> both; put away -> nothing; a magic ring (activated deflection +1: AC 10 -> 11) with a level 1 ability (+1
  attack) -> both act independently; undo of the purchase -> 1000, nothing acts.

#### Belt (unload) [OWNER]
- Consumables slots (potions, scrolls). Base 10 б (balks, package 72). Activation usually 1 spirit, can differ.
- Special slot, buffs or injuries can add bonus belt slots.
- [OWNER, package 55, closes Q384] "Разгрузка is part of the inventory, L is weight": the Разгрузка is a part of the
  inventory; its capacity 10 б is a WEIGHT in balks (not a count of slots). Built as package 52: the counter "Разгрузка:
  X из 10 б" sums the weight of the items in it; over the capacity = a warning, never a block; the items count in the
  load like the rest of the inventory.

#### Bag
- Everything not worn and not a weapon. Button "drop bag" excludes its weight until picked up again.
- [OWNER, package 8] The button is the character flag ignore_bag_weight (default off, command set_ignore_bag_weight).
  While on, the bag weight (carried, not worn, not in the hands, not a weapon) is not counted in the carried weight;
  the weight view shows the flag. Tests: bag 30 + sword 20 + armor 50 + axe 15 = 115 L; flag on -> 85 L.

#### Weight [OWNER]
- [OWNER 2026-12-17, package 72] The unit of weight is the BALK, shown «б» («балк»). The stored numbers are the same as before:
  what was called "L" everywhere in RULES is one balk (59 L = 59 б). The old big unit "B = 10 L" is not shown any more (Q501).
  A weight takes decimals, step 0.1; the exact value is stored (one arrow of 20 / 3 б = 0.15), one or two decimals are shown.
  Tests: 14 arrows of 0.15 = 2.1; 3 x 0.1 = 0.3; Str 10: 59 is light, 59.1 heavy.
- Load thresholds [OWNER confirmed; in the old unit B = 10 balks]: base light 0-5.9 B, heavy to 10.9 B, above = encumbrance (weight overload;
  package 22 B4: not the same thing as the spell overload of casting, resources.md).
  Both thresholds shift by Str MODIFIER (in B). Examples: +2 -> 7.9 / 12.9; -2 -> 3.9 / 8.9; +3 -> 8.9 / 13.9; -1 -> 4.9 / 9.9.
  Above heavy: drag only or drop something (encumbrance icon).
- Encumbrance effect: dodge bonus to AC capped at +2; Dex gives dodge; speed -10 ft. [package 11 C: the speed -10 ft is computed, combat.md "Size and speed"]
- HEAVY LOAD [OWNER 2026-12-10, package 61; the old document "Нагрузка": "максимум он может носить до 10+модификатор
  силы, но тогда он теряет 10 футов скорости, снижает свое максимальное уклонение до 2 и получает штраф доспеха +2"]:
  above the light threshold up to the maximum ("Нагрузка" of the load display) the character has: Dex + dodge to AC
  at most +2, speed -10 ft AND the armor check penalty worse by 2 (constant load.heavy_armor_penalty -2; only the
  skills that take the armor penalty). Until package 61 the dodge cap and the -10 ft started above the maximum
  only; now they start above the light threshold. Above the maximum (drag only) the same three apply, not twice
  (package 61; kept, Q441 closed in package 63). The heavy load part of the armor penalty is its own part: the reductions of the armor penalty
  (effect "armor_skill_penalty") reduce the items part only (package 61; kept, Q441 closed in package 63). Sources name it "Тяжёлая нагрузка"
  (skills, speed, the AC cells). Tests: Str 10, 80 L (light max 59) -> speed 20 - 10 = 10, Dex 18 (+4) -> dodge
  +2, a skill with the armor penalty -2 (with armor -3 -> -5), a skill without it unchanged; 59 L -> no change.
- [OWNER 2026-12-14, package 63, Q441 changed] The heavy load armor check penalty (-2) applies ONLY to the skills
  based on Сил and Лов: not to every skill that takes the armor penalty, not to crafting, not to the skills of the
  other abilities. The dodge cap +2 and the -10 ft stay. The items part of the armor penalty is unchanged (the
  skills that take it). A Сил / Лов skill gets the -2 by its ability alone (the shipped Сил / Лов skills all take
  the armor penalty, so both readings give the same numbers; assumption Q451). Tests: heavy load, no armor: Атлетика
  (Сил; the owner's "Climb", the climbing skill of this list) -2, Акробатика (Лов) -2, Восприятие (Муд) 0.
- Armor slowdown [OWNER, package 12, Q72]: a WORN armor (on the doll, not at 0 HP: the same items as the armor bonus)
  subtracts its speed_penalty_ft from the derived speed. Effect target "armor_slowdown_reduction" (feats, abilities,
  statuses, items): a positive value reduces the slowdown, never below 0 slowdown in total; the value "all" ignores it
  completely. The encumbrance -10 ft stacks with it. Assumptions (OPEN_QUESTIONS Q80): with several worn items the
  largest slowdown counts (like the armor bonus); a broken armor still slows fully.
  Tests: worn 5 ft -> 15, in the bag 20; broken 15, at 0 HP 20; reduction 3 -> 18, 10 -> 20; "all" -> 20;
  with encumbrance -> 5.
- Abilities may ignore slowdown from armor/encumbrance (editor/settings/doll section).

#### Base (resource for strengthening) [OWNER]
- Blessings, immaterial and material things at player's home. Start 5 slots, max 10*level.
  [OWNER 2026-12-10, package 61] "Base slots start 5 (+3 Ranniag)": already so, no change (tested).
- Item = 1 slot normally, some items/buffs more. "Grey" items take 0 slots.
- Example: item "Strong" gives +2 Str and takes 10 slots.
- [OWNER package 45, Q330] "Strong works like this: it occupies X base slots, e.g. 10. It gives the character a bonus,
  e.g. +2 Str, until this buff is removed. It is just an example and is not needed in the catalog." A base buff is not
  an equipment item and needs no equipment slot: it takes base slots only (taken from a catalog it lies at the base;
  wearing it or taking it in the hands is refused). The shipped items catalog has no Strong.
- Base can temporarily exceed limit: player must carry something away or drop; show red indicator (like encumbrance).
- [package 22 B7] 1 base point = 1 base slot; attention base points are kept in tenths, every whole point is +1 slot.
- Buffs from base give abilities, permanent parameters, or improve modifiers.

#### Armor [OWNER]
- Skill penalty (Str/Dex skills), arcane spell failure chance (slot magic & mana, NOT ki-like abilities).
- Weight, armor bonus. May slow. Mwk/special may reduce penalty (rarely give bonus).
- Touch AC bonus [OWNER, package 9 H]: armor may have a "touch AC" bonus (catalog column "touch AC"). It adds ONLY to
  the touch AC, as the armor layer of the touch AC; it gives NO balance and does not change other AC types. Worn armor
  only, same rules as the armor bonus (nothing at HP 0, halved down when broken); enchantment does NOT raise it
  [OWNER, package 10, closes Q46]. Other sources may: effects with target "touch_armor" (statuses, spells, items,
  feats) are typed bonuses to the armor layer of the touch AC only, stacked with the armor's touch bonus (type armor)
  by the normal rules. Tests: touch 2 + flat +1 -> 13 (front 14); touch 2 + armor-type +3 -> 13; no armor, +2 -> 12;
  +2 armor activated: front 16, touch 12. Tests: armor 4 touch 2: touch 12, front 14, balance 4; broken: touch 11, front 12; HP 0: 10/10.
- Spell casting penalties [OWNER, package 9 I]: armor and shields have spell_penalty_mana (extra mana cost, >= 0;
  set 1 column "magic") and spell_failure_pct (0-100; "divine" / "spell failure" column). The numbers of worn armor and
  held shields ADD UP, then effects with target "spell_penalty_mana" / "spell_failure_pct" (feats, class traits) change
  them like normal bonus entries (a value -2 lowers by 2; accepted Q47); never below 0; the chance at most 100.
  - Mana casters: the extra cost is added to every mana spell (circle 1+; not cantrips, accepted Q50), paid in any
    mix of mana and balance (the player says how much from balance; the spell's own cost stays mana = balance,
    accepted Q48). Mana level = the character's level [OWNER, package 10, closes Q49]: one spell (its cost + the armor
    penalty after reductions) can cost at most that much; above it the spell CANNOT be cast (clear refusal, no cut).
    Tests: level 5, cost 3 + 2 -> cast; level 4 -> refused; level 4, cost 5 -> refused; level 4, penalty lowered to 1
    -> cast. Source note: the "magic" penalty adds extra mana/balance cost in any combination.
  - [OWNER, package 54, decision 4; Q389 closed; RULE CHANGE] "Механика доспеха для арканных магов (мана) - повышает
    стоимость в мане для закла. А для божественных даёт шанс. Т.к. волшебник использует ману, у него нет шанса
    провала. В доспехе или без." MANA casters NEVER have the armor failure chance (only the extra mana cost above);
    slot / divine casters have the failure chance (their failure modes below). Tests: mana caster, penalty 2 / 20%:
    Sleep costs 1 + 2 = 3 mana, no chance; slot caster: chance 20%.
  - Failure: slot casters always have the failure chance (mana casters: none, package 54). The app rolls no dice:
    the player reports the roll (command resolve_spell_failure). Failure mode of the caster (data): "cancel" = the
    spell is not cast and nothing paid is refunded [OWNER, package 10, closes Q51]; "zero_balance" = the spell still
    works and the balance drops to 0 as an extra cost. A slot caster with chance 0 has nothing to roll (accepted Q52). Divine
    casters default to "zero_balance" (source note: the "divine" penalty does not cancel the spell on failure but
    zeroes all balance), others to "cancel".
  - Tests: armor 2/20% + shield 1/15% -> 3 / 35%; shield in the bag not counted; feat -2 / -50% -> 1 / 0; 60% + 60% ->
    100; mage cost 3 + 2: mana 10 -> 5, balance 6 -> 3; 2 paid with balance: mana 7, balance 1; mana level 4 -> refused (no cut, see above);
    failure modes.
- A shield counts as armor: a shield held in a hand applies its Str/Dex skill penalty too [OWNER, package 8 R4].
  Test: shield -2 in hand -> climb -2; in the bag -> 0; shield -2 + armor -3 -> -5.

#### Masterwork [OWNER, package 8; package 9 closes Q39, Q40]
- An item flag "masterwork" (command set_item_masterwork). The flag is the ONLY way: masterwork is never written into
  the "not activated" tab.
- Masterwork weapon: +1 to attack, type enhancement. While the weapon is ACTIVATED with enchantment +1 or higher,
  masterwork is OFF and cannot turn on (the item view shows masterwork_active = False with the reason id
  "enchant_active"). Not activated, the weapon counts as masterwork. An activated tab without enchantment N (an active
  ability like fire arrow 3/day) does not switch it off. Opposite signs of equal size cancel (+1 masterwork and a -1
  enhancement penalty -> 0). No damage, no lucky attack. Tests: plain +1; +2 not activated +1; +2 activated: off, +2;
  fire tab only: +1.
- Masterwork armor / shield: its Str/Dex skill penalty is permanently 1 smaller, never above 0 (-1 -> 0, 0 -> 0),
  whether activated or not. Enchantment on armor does not lower the penalty; both apply (enchantment adds AC,
  masterwork lowers the penalty). Broken: masterwork -1 first, then x2 (-3 -> -2 -> -4). Test: +2 masterwork armor -3
  activated: penalty -2, AC 10 + 4 + 2.
- Item HP 0: masterwork gives nothing either.

#### Enchantment [OWNER, package 5]
- An item has an enchantment level N (weapons, armor, shields).
- Weapon: +N to attack, damage and the lucky attack (type enhancement).
- Armor and shield: +N to the armor / shield bonus (raises the "armor" / "shield" layer).
- ALL three kinds: hardness (HD) +2*N, item max HP and current HP +1*N.
- Other enchantment effects (crit protection 25%, fire d6 on attacks, ...) are ordinary item effects in the common
  effect system (D14); no code per kind, the number of kinds is not limited. An effect may carry dice and a text note.
- Tests: sword +3 -> hardness +6, HP +3; armor +2 -> armor layer +2, hardness +4, HP +2; shield +1 -> shield bonus +1;
  "fire d6" stays an item effect.
- [OWNER, Q30] Enchantment is an ACTIVATION effect. All bonuses of the enchantment level N (attack, damage, lucky
  attack of a weapon; armor and shield bonus; hardness +2N; item max HP and current HP +N) count ONLY while the item is
  activated.
- A not activated item gives its base values (the item's own armor / shield bonus, weapon damage) plus its "not
  activated" tab (e.g. a special non-magic material writes its non-magic bonus there; masterwork is the item flag,
  see "Masterwork").
- An item with no activation price is an ordinary item: always off, it cannot be activated (soft refusal), and its
  enchantment never counts.
- Extra weapon effects (fire d6 and the like) go into the "activated" tab and work only while activated.
- Deactivation (the short rest for "day" items, the long rest for all) removes the enchantment bonuses.
- Order of item numbers [OWNER, package 9, closes Q38]: the item's own base first, then enchantment N (only while
  activated), then the mastery picks. Hardness = (base + 2N) * (100 + mastery percent) / 100, rounded down; the picks
  "+30%" and "+70%" are ADDITIVE (both = +100%, x2, not x1.3 x1.7). Max HP = base + N + "HP +1" picks.
  Tests: hardness 5, +2 activated, +30% -> (5 + 4) * 1.3 = 11; +30% and +70% -> 18; not activated -> 10.

#### Item HP [OWNER, package 6, closes Q31]
- Item HP is stored as the CURRENT number (not as "damage taken"; no migrations, D1).
  Max = base max + HP from weapon mastery + N from enchantment (enchantment only while the item is activated).
- Switching an enchanted item ON: current HP +N (the enchantment bonus, flat, not proportional).
  Switching OFF: current HP * (new max / old max), rounded to nearest; a positive value is never rounded to 0
  (switching off never breaks the item by itself).
  Example: base 10, enchantment +3, active 13/13, damage 6 -> 7; off -> 7*10/13 = 5; on -> 8.
- Broken = item HP <= 50% of max (and > 0).
  Weapon: -2 to attack and damage with this weapon.
  Armor and shield (a shield counts as armor): the AC bonus is halved, rounded down; the armor skill penalty doubles.
- Item HP 0: the item does not work, no bonuses at all (no base values, no enchantment, no tabs). [OWNER, package 8
  R2] This includes an ACTIVATED item: +N attack/damage/lucky, armor/shield +N, hardness +2N and extra effects are all
  gone. Test: +3 sword activated at HP 8/13: +3/+3, lucky 17, hardness 16; at HP 0: 0/0, lucky 20, hardness 10.
- Mastery in item numbers [OWNER, package 8 R3]: the weapon mastery picks "weapon HP +1" and "durability +30% / +70%"
  of the item's group change its max HP and hardness (weapons.md).
  - A WEAPON [OWNER, package 79, Q524: "Эти бонусы действуют, если оружие надето и выбран правильный тип оружейной
    группы (который дает прочность и хп, например)"]: the picks of the way the weapon is used with now (chosen: its
    main attack record; else automatic, the way with the highest level) work while it is in the hands, with or without
    an attack record. Another way, or not in the hands = no such bonus. The stored HP stays when the weapon is taken
    off: the present HP is only shown limited by the maximum, so taking it off neither damages nor heals. Tests: base
    11 + HP pick, in hands the right way 12, another way 11, off 11, on again 12 and the notches unchanged.
  - A SHIELD (and a thing that is no weapon): the group of its main attack record (package 12: every record is a main
    record; with several, the primary one, else the first, Q76; no record -> no picks). A shield attacks through
    group Contact, so Contact picks reach a shield the same way.
  - Tests: base 11 + HP pick -> 12 (6 of 12 is broken, 6 of 11 is not); hardness 10 with +30% -> 13, with +30% and
    +70% -> 20.
- Item HP below 0: destroyed for good (state "destroyed": cannot be activated, cannot be healed; stays in the list,
  grey, removed only by hand).
- Commands: damage_item(iid, amount), set_item_hp(iid, value) (manual, edit mode).
- Repair [OWNER, Q32]: by hand in edit mode (set_item_hp), or for money ("The common shop" below, queue task 60).
- Notches [OWNER, package 9 G]: command hit_item(item, damage) (damage_item stays the raw HP change). 1 notch = 1 item
  HP lost; notches = floor(damage / FINAL hardness) (base + 2N while activated + mastery). A durable item (flag; default
  yes for armor and shields, no for others) loses at most 1 HP per attack (source note: armor and shields cannot take
  more than one notch per attack). Hardness 0 or not set: no automatic notches, a clear refusal (use damage_item).
  Tests: hardness 5: damage 4 / 5 / 9 / 10 -> 0 / 1 / 1 / 2; durable 10 -> 1; +2 activated (hardness 9): 17 -> 1,
  18 -> 2; broken 5/10 hit 10 -> 3, then 15 -> 0.
- [OWNER, package 7] Armor and a shield at item HP 0 cannot be put on: the equip command refuses with a clear message.
  If such an item is already worn (its HP fell to 0 after damage), it counts as taken off: no AC bonus and no armor
  skill penalty. A weapon at HP 0 can be held, but gives no bonuses and no damage dice.
- A destroyed item (HP below 0) stays in the list, grey, gives nothing, cannot be activated or healed. Only the player
  removes it by hand (command remove_item, works for any item). Items are never removed automatically.
- Tests: the example above; a positive HP is not rounded to 0 when switching off; broken at exactly 50% and below,
  not at 51%; broken sword -2 attack and damage; broken armor 5 -> 2, armor penalty x2; shield like armor; HP 0 gives
  nothing; HP -1 destroyed and cannot be activated; a broken weapon shows -2 in the attack table.
- An item without HP (no base HP and no current HP entered, e.g. a ring) is not tracked: always working.
- Tests (package 7): armor at 0 HP -> equip refused; worn armor that drops to 0 -> AC without armor and no skill
  penalty; a shield the same; a weapon at 0 HP is held without bonuses; a destroyed item stays in the list and is
  removed only by remove_item; remove_item works for an ordinary item.
- Tests: +5 masterwork sword not activated: attack +1 (masterwork flag), damage +0; activated: +5; no price -> cannot be
  activated, no enchantment; +2 armor not activated -> base armor only; fire d6 only while activated; the short rest
  switches a "day" item off and the enchantment is gone.

#### Item codes / sharing [OWNER]
- Any item/ability/etc -> code copied to clipboard. Code -> import as item. [package 18] Built for catalog entries:
  store.export_entry / catalog_import_entry (catalog.md "Catalog files").
- [OWNER, package 78] "Paste a text into the catalog and it makes, in the user folder, an ability or an item. The item
  matters, abilities do not." Every item of the sheet has "Copy the code" (card, Inventory), also outside the editor
  mode; "Paste a code..." stands in the catalogs and in Inventory (there: "added to your catalog, put it into the bag?").
- An item becomes an entry of weapons (has groups or is a weapon), armor_shields (armor or a shield), else items, with
  every field except the state of one character: current charges, rerolls left and HP, worn / held / place, activated,
  bought qualification, "conditions met", the source label, the id and the picture.
- The code carries the OWN entries the entry names (wp/app/data/share_links.json: weapon groups and their parents,
  statuses and what they end into ...), followed to the end, loops safe; shipped entries do not travel. Import: a linked
  entry identical to an own one is reused, else it gets a new id and the links are rewritten; all or nothing.
- A status of use or aftermath of an item is chosen by name; a status from the catalog comes to the sheet (inactive)
  when the item is taken or the field is saved, so "Use" finds it.
- A code is found inside any text (chat quotes, ```, line breaks). Longer than 1900 characters: the copy window warns
  that one Discord message may not hold it and offers a file; "Paste a code..." also reads such a file.
- A code is data of a stranger: the limits of limits.json, the schema of every entry, the formula check; nothing is run.
- Tests: model/test_pkg78c, ui/test_p78c (every item shape -> code -> take gives the same item; broken codes write
  nothing).
- Whole character copy, PDF export. UI must not block copy.

#### Enabled / disabled (activation) [OWNER]
Mechanism: ARCH/mechanisms.md#item-activation-tabs.
- "Enabled/disabled" mainly means activation of enchanted/special items.
- Passive requirements: Qualification, skill X with Y ranks, Court X level Y.
- Activation has two kinds [OWNER]: "day" (active until the end of the SHORT rest) and "decade" (until the end of the LONG rest).
  The item card has a spirit price for each kind (usually 1 for day, 5 for decade, any X possible); a kind without a
  price is not offered. An item with no price for day nor decade is NOT activatable: activation gives a soft refusal
  "activation price not set" and nothing changes. If only one price is set, that one works.
  Short rest switches "day" items off, long rest switches off all.
  Cost may also be stat damage, HP, etc.
- Consumables: usually 1 spirit to activate.
- Not activated items give fewer bonuses. Example: +5 magic sword (+5 attack, damage and lucky attack = enchant bonus):
  inactive it is only a masterwork sword (flag) giving +1 attack, nothing else.
- Item activation data [OWNER, simplified]: item has two tabs: "not activated" and "activated". Either one set of effects or the other, never both.
  (An additive item just repeats the base effects in the activated tab.) No mode flag.

#### Consumables [OWNER, package 13 D]
- Item fields quantity (default 1) and consumable (bool). Weight counts unit weight * quantity (for every item).
- Command use_consumable(item_id, n=1): quantity -n, refused below 0 (and for a non-consumable). At quantity 0 the item
  stays in the list, greyed (derived flag spent) and weighs 0; only remove_item deletes it. Items are never removed
  automatically, except with the checkbox «Удалять, когда закончится» [OWNER, packages 69, 70] (items_tabs.md "«Количество»").
- Optional field throws (package 91): the dice the use throws at somebody ("1d6 cold", "healing 2d6", for the undead), the
  same rows as the damage of a spell. "Use" copies that throw with the press; HP given by dice (on_use, "1d8+2") too.
- Optional field on_use_status (a status id in the container): using the consumable activates that status; if the
  status cannot be activated (already active, no charge...) the whole use is refused (assumption Q87).
  Package 87B: a status that is not on the sheet does not refuse the use, the program only warns.
- Package 87B: a pile of plain things (quantity above 1, no charges) goes by the piece like a consumable when it is used;
  one plain thing only shows its text.
- [OWNER, package 87B] Changing the weapon never costs actions (commands arm, take_hands): the free hand first, else the
  hand it was last in; what is in the way goes into the bag. A remembered set of the hands (Character.hand_sets) is taken by
  one press; what is gone is left out with a warning.
- [OWNER, Q86] The older field count is removed; only quantity remains (old files: count is dropped on load; the
  weapon catalog uses quantity, e.g. bolts x10).
- Tests: 3 potions of 5 L -> 15 L, after one use 10; at 0: spent, weight 0, still in the list; refusals; the status
  starts; remove_item deletes a spent item.

#### Charges and cooldown [OWNER, package 14 B; closes Q94]
Mechanism: ARCH/mechanisms.md#charges-usage-and-recharge.
- Anything usable may have charges and a cooldown: an item (and its abilities), a status entry, a feat, an attack
  record, a maneuver. Optional fields (Usage): charges_max, charges_current, recharge ("short_rest" | "long_rest" |
  "combat_start" | "combat_end" (package 17) | "cycle_end" (package 70) | "manual"), cooldown_rounds, cooldown_current. A status keeps its existing charges (rest rules as
  before, Q97) and gets cooldown_rounds / cooldown_current.
- Commands: spend_charge(owner_kind, owner_id, n=1) (refused below 0 or while cooldown_current > 0; with
  cooldown_rounds > 0 the spending starts the cooldown), set_charges, restore_charges.
- The tick lowers cooldown_current by 1 for every owner. Rests and start_combat restore by the recharge rule (a long rest
  also restores "short_rest" charges, like pools: assumption Q96).
- Item charges live on the item (Q94); the old by-name item charges (Character.charges kind "item") are dropped on
  load (D1). The active list shows charges only of worn / held items.
- There is no separate "class / race ability" entity: such abilities are resource pools or statuses.

#### Base contents [OWNER text above; built in package 16 G7]
- An item left at the base = not carried, not worn, not held. It takes Item.base_slot_cost slots (default 1; grey
  items: spent or destroyed, 0) and gives the effects of its acting tab ("Strong": +2 Str, 10 slots). base_view =
  (used, max, over); max = base slots (+ whole attention base points + effects "base_slots"); over the max is shown red,
  never refused. Tests: Strong at the base -> Str 12, 10 of 5 red; two items + a spent potion -> 2 of 5.
- [OWNER package 44, decision 3, closes Q117] At the base only "base buff" items give bonuses: items that take base
  slots and give permanent bonuses while they lie at the base (flag Item.base_buff, editable in the item form; the
  owner example "Strong" is one; package 45: not a shipped catalog item). Ordinary weapons, armor, activated items and slot items give NOTHING at the base;
  their bonuses act only while worn / held. An item gives either its normal bonuses or, when activated, its activated
  bonuses. [OWNER, package 70] The flag is the checkbox «Нематериальный» of the item (items_tabs.md): the only mark of a base buff. Tests: Strong at the base -> Str 12; a longsword
  with +1 attack at the base -> attack unchanged, held -> +1.

#### Load display (package 30) [OWNER; closes Q197; the numbers do not change]
- From 0 to the light limit: "light". Above light up to the maximum (the heavy limit): "load" (the old "heavy" state,
  shown as "Нагрузка"). Above the maximum: overload, shown as "you are overloaded and can only drag" (red).
- The view gives the carried weight, the category key (light / heavy / overload), both limits and the text "40 of X"
  (X = the maximum). Example: Str 14 (+2): light up to 7.9 B = 79 L, maximum 12.9 B = 129 L.

#### Containers, requirements [OWNER package 52; built in package 52]
Mechanism: ARCH/mechanisms.md#containers-and-requirements.
- Owner: "The base, the inventory, Разгрузка, Кукла and База must be REAL, not stubs." An item is in ONE place: the
  bag, the Разгрузка (Item.pouch), the base (not carried), a doll slot (worn) or the hands. Moving is a command
  (move_item: bag / pouch / base); putting on an item from the base brings it along.
- Разгрузка (Q384, the safest version): consumables, capacity "Base 10 L" (constant items.pouch_capacity_l; effects
  pouch_capacity add); over it or a non-consumable = a warning, never a block; its items are carried (they weigh).
  Tests: potions 3 x 2 L = 6 of 10; + a rope 5 L = 11 of 10, two warnings; a worn belt pouch_capacity +5 -> 15.
- [OWNER, package 67] "Every item has a slot; no slot = a base bonus." Every armor of the catalog goes into the slot "armor"
  («Броня»), a shield into the hands; every worn item is visible on the doll (check: doll_layout.unseen). [OWNER, package 70] CHANGED for own items: no slot = an ordinary thing of the bag (items_tabs.md).
- Кукла: one item per slot (swap takes the old one off); an item put into ANOTHER slot goes in with the warning
  "обычно носят в другом слоте" (warn, never block); the bonuses of a worn item count while it is worn (D-SRC2).
- База: "занято X из Y" on the База tab (and the tower line "Башня: занято X из Y" on the База and Класс tabs,
  Q339 / Q386); a base item "by agreement with the master" is made by hand («Нематериальный»: name, description, slots,
  bonus in the effect editor, a button = charges); over the slots = a warning. Tests: 6 items of 1 slot on 5 slots ->
  6 of 5 with the warning; "Strong" made by hand: 10 slots, +2 Str at the base only.
- Requirements (owner: "requirements of an item can be ANYTHING, so they are written in the item DESCRIPTION"): the
  field "Требования" (free text), the checkbox "Я подхожу под условия" (the player ticks it), the field
  "Квалификация" (a name; the qualification is BOUGHT like a feat: a catalog training, price not set yet, Q385).
  Unticked requirements or a qualification not owned: a yellow mark and a warning, never a block (Q388).

#### Armor and shields of Годбаунд [OWNER 2026-12-25, package 87C W]
- 10 armors and 5 shields of the document stand in the place of the common ones under this rule set. The only number that differs:
  Ламеллярка, max Dex 2.
- An attack with a shield in a combat: its bonus to AC does not count until the next round (a status by itself).
  Light shield 1d4, finesse; heavy 1d6; the tower shield: -2 to every attack while it is held, no blow with it.
- An effect may put other numbers in the place of the two base numbers of the load: Тилахун полнокровный 20 + Str and 30 + Str
  (in the old unit of 10 balks: 200 and 300 balks, +10 for every point of the modifier).
- An activation may cost less spirit («Артефактор» -3, never below 1), a consumable nothing.

#### The common shop [OWNER 2026-12-27, package 93]
An entry with the field `shop` (`rn_common`) has no organisation: it neither gives nor disturbs the bonus of a brand.
- Price without a check (Appraise, Diplomacy, Knowledge (geography and economics)): 150 %. In the creation 100 %, no check.
- [Q673, queue task 60] The card of an own thing has "Sell" and "Repair" with the sum on the button. Selling gives 20 % of the price back
  and the thing leaves the sheet; repair costs 10 % of the price and makes the HP of the thing full (before: 10 % for each HP, words
  only). A pile goes as a whole: its share of the pack the shop sells. A destroyed thing is not repaired. Nobody knows the price = the
  player types the sum. A thing with charges is sold after a question. Money below 0 = a warning. Commands sell_item, repair_item.
  Tests: price 15 -> 3 and 1.5; 5 arrows of a pack of 10 for 0.2 -> 0.02; model/test_p98f_shop, ui/test_p98f_shop_ui.
- Class of access 1-5: 1 = may be bought anywhere, 5 = only from the makers, rare even there.
- Armor and shields of this shop take at most 1 damage at a time (`durable`). The tower shield: -2 to attacks, proficient or not.
  A penalty to attacks written on ANY shield counts for every attack, also when the shield names no weapon (package 94 C1).
- A thing with a range of a throw (TH) can always be thrown, the group «Метательное» on the sheet or not; who is below the level the
  list of that group asks pays the usual -4 (package 94 C4: every dagger of Ranniag, the ritual ones too).
- One rounding of every price: to hundredths, up from half (package 94 C10): food for a day 0.05 without a check = 0.075 = 0.08.
- Food: a ration 0.25, food for a day 0.05; it goes into the line "Food".
- A new hero of Ranniag has the fist of this shop: 1d3 / 1d4, B/P/S, Contact Amateur. Old sheets keep theirs.

## File: progression.md

### Progression

#### Level up [OWNER]
- [OWNER, package 33] A level-up needs exp.level_cost = 1000 experience and SPENDS it; the rest stays (1500 -> 500;
  999 -> refused "not_enough_experience"). The goal shown is always 1000 (the hand-typed goal is retired). Experience
  never goes above exp.max_banked = 1999 (no two banked level-ups): an entry that would pass it counts only up to 1999,
  the result reminds "the excess is not counted" (not a refusal), the log entry keeps what was entered and what was
  counted. The cost is a log entry of kind "level_up" (-1000); the level history keeps the XP before the cost.
  The hit-die roll counts at least 1 (a roll of 0 counts 1). Reminders of the level-up: "distribute the new drive
  points" and "you got X training" (X = 100 * new level).
  Tests: 1000 -> 0; 1500 -> 500; 999 refused; 1700 + 500 -> 1999 (counted 299); level 2 -> 3 gives 300 training;
  roll 0 -> 1.
- Hit die rolled OUTSIDE app, result entered; HP recorded. [OWNER, package 17, Q111] level_up without a roll takes
  1 and its result carries the warning "hit_die_default_used" (the UI shows "die not entered, 1 taken"); the value
  is editable by hand in edit mode. Max HP grows, the current HP is NOT healed. No level cap [OWNER, Q103].
- Max HP [OWNER, package 8; per die since package 16 G1] = the sum over ALL hit dice of max(1, die HP + CURRENT Con
  modifier) + race bonus (may be 0) + other bonuses (feats, class, quirks, items, effects "hp_max"); at least 1.
  Dice: one per level (level 1 = the maximum of the die, later levels = the value the player entered at level up,
  editable, at most the die), plus extra dice from templates and effects "extra_hit_dice" (one die per effect, its
  value = the HP of that die; no level cap).
  Tests (package 16): rolls 8 and 1 with Con 4 (-3) -> 5 + 1 = 6; extra die 6 with Con 14 -> 10 + 8 = 18.
  Training HP (50 per point, training.md) raise the hit-die HP only and never above die * level.
  Tests: rolls 10+6+6, Con 8 (-1), race 2, other 1 -> 22; Con 1 at level 1 with roll 4 -> 1; Con 14 with 4 damage ->
  mod 0; rolls 10+6 at d10: +1 for 50 -> 10+7; rolls 10+10 -> refused.
- Balance regen follows the CURRENT Con live (also after stat damage in combat). Test: Con 12 -> 8 mid-combat: regen
  3 -> 1, balance cap unchanged (9).
- Training gained at level-up = 100 * new level. At creation (level 1) the player gets 1000 training [OWNER]. Spend on almost anything: e.g. raise HP (per level roll up to theoretical hit die max),
  weapon mastery, styles, etc. (list in old editor). Many training options already work.
- Comfort can be exchanged for training.
- [OWNER 30 Dec 2026, package 101] The window of a new level has the line «Записать N тренировок (новый уровень × 100)», ticked; level and
  training are one undo. Unticked = no training (level_up training=False).

#### Weapon mastery
See weapons.md (full rules). Training cost = (30+5X)*difficulty*scale per grade.

#### Spell mastery [OWNER]
- Spell has up to 3 upgrades, each costs 25*(1+circle^2) training, each upgrade takes >= 1 star, spell max 3 stars.
- One upgrade may take all 3 stars.
- Example: circle 2 upgrade = 25*(1+4) = 125.
- Owner text (verbatim, package 4): "Мастерство заклинания - 25*(1+круг^2)". "Вы можете изучить какое-то заклинание на
  продвинутом уровне. Каждое заклинание обладает тремя т.н. "слотами". Вы можете заучить любые улучшения в эти слоты,
  в т.ч. дублирующиеся. Обычно улучшение занимает 1 слот, второе идентичное улучшение занимает 2 слота.
  Метамагия занимает количество слотов, равное своему кругу усложнения. Вам нет необходимости обладать соответствующей
  чертой метамагии, и Вы все еще можете использовать бонусы от других черт метамагии при произнесении этого заклинания
  по обычным правилам."
  ("slots" here = the "stars" above.) Tests for later code: two identical upgrades = 1 + 2 = 3 slots (full);
  a metamagic of +2 circles takes 2 slots.

#### Class system v0 (package 25) [OWNER consent, package 25 B; ASSUMPTION values marked]
- One class per character (no multiclass); a class is a catalog entry (kind "classes"): hit die, BAB growth
  (good / medium / poor), a progression per save (good / poor), spellbook flag, divine flag, spell
  failure mode default, own professionalism flag, notes. Shipped entries are SAMPLES (fighter-like, mage-like with a
  spellbook, cleric-like divine).
- No class: BAB and base saves are typed by hand, as before. With a class they are derived from class + level; a
  hand-typed override wins when it is set.
- ASSUMPTION (data constants, editable): BAB = level * factor (good 1, medium 0.75, poor 0.5), rounded down;
  good save = 2 + level / 2, poor save = level / 3, rounded down. Tests: good level 5 = 4, poor level 5 = 1.
- The class hit die caps level_up. The spellbook flag makes learn_spell half price by default; the divine flag
  makes the spell failure mode default "balance to 0".
- Professionalism (training.md, closes Q104): a class with its own professionalism buys its own professionalism
  (300, RULES/classes.md). Package 46 (owner Q337): the classes have no class skill list, so the chosen skills of the
  300 option are not checked against one (Q346).

## File: skills.md

### Skills [OWNER]
No skill points for classes. Everyone has training points; skills are trained with training.
Skills are SORTED by key stat: Str, Dex, Con, Int, Wis, Cha. Auto-sort can be turned off or changed (by name etc.). "Class" of a skill = tier (normal/advanced/specialized), not a group.

#### Roll bonus
skill = ranks + key stat mod + bonuses (race/class/items...) + armor penalty (if it applies) [+3 if advanced].

#### Categories
- Normal: default for ALL skills (even 0 ranks). Ranks cannot exceed character level.
- Advanced (formerly "class skill"): +3 to the roll, cheaper ranks. Gained via training, specialization, lenses, loot, etc.
  [OWNER, Q64] Advanced ranks are capped by the character level too (like normal); only specialized have no cap.
  Test: level 2, advanced rank 2 -> 3 refused.
- Specialized: only an advanced skill can become specialized. No rank cap; ranks auto rise to character level (floor = level);
  more ranks bought with training above the level limit (cheapest). Twice per cycle after a roll: take 13 or reroll.
  Gained by training (expensive) or class feat "Professionalism" (TBD, cheaper).
- "Cycle" = GM-announced big time span (see injuries.md).

#### Skill catalog [OWNER]
- The default skill catalog (45 templates) is DATA, not hard-coded: the catalog file wp/catalog/data/skills.json,
  made from skills_list.md (package 18; a test checks they agree). [OWNER, package 18] Medicine is an Int skill. The player may add own templates (catalog.md).
- A new character starts with ONLY two skills: Perception (perception) and Search (search), both 0 ranks.
  Every other skill is added by the player from the catalog (picking a template creates the skill with 0 ranks).
- Templates flagged `param` are families: on adding, the player names the sub-skill. Examples: "Craft (smith) III" =
  template craft_3 named "smith"; "Culture knowledge: North"; "Piloting: air". Each sub-skill has its own ranks;
  several sub-skills of one family may exist.

#### Training cost
- Normal +1 rank: 20 * rank.
- Make a skill Advanced: 40 + 20 per OTHER advanced skill; specialized skills count as advanced here (a skill goes
  normal -> advanced -> specialized) [OWNER, package 8]. Advanced +1 rank: 15 * rank.
  Test: 1 advanced + 2 specialized: the next advanced costs 40 + 20*3 = 100; specializing the advanced one 200 + 50*2 = 300.
- Make a skill Specialized: 200 + 50 per OTHER specialized skill. Specialized +1 rank: 10 * rank.
- "rank" in the cost = the NEW rank [OWNER]. Tests: normal 0->1 = 20, 2->3 = 60, 19->20 = 400; advanced 0->1 = 15; specialized: ranks above level only (e.g. level 5, rank 5->6 = 60).
- Specialized ranks up to the character level are free/automatic; the 10*new_rank price applies only to ranks ABOVE the level [OWNER confirmed].
  A rank bought above the level that later becomes free (the level catches up) is NOT refunded [OWNER, Q17].
  So tests: specialized 19->20 = 200 is a purchase only for a level < 20 character. 0->1 is never bought.
- Examples: 2nd advanced skill costs 40+20*1 = 60. 3rd specialization costs 200+50*2 = 300.

#### Creation and free grants [OWNER]
- At character creation (level 1) the player gets 1000 training, spent on anything: feats, new class and race abilities, skills, weapon groups.
- A class feat taken at creation (e.g. Professionalism) can give a specialization of another skill for free.
- Free advanced/specialized skills STILL COUNT as "other" advanced/specialized skills for the price of later ones.
  Example: free specialization + buying 1 more: the second one costs 200 + 50*1 = 250.

## File: weapons.md

### Weapon proficiency (mastery) [OWNER, pasted text]

#### Levels 0-12
0 none, 1 Novice, 2 Apprentice, 3 Amateur, 4 Skilled, 5-7 Specialist I-III, 8-11 Expert I-IV, 12 Master.
Level is per weapon "target" (see scale). Weapon stores required level (qualification level) and difficulty.
- Not qualified (level < required): -4 to hit, no free attacks. There is nothing in between [OWNER, package 78]: «Если Вы не
  квалифицированы на оружии, то Вы получаете -4 к попаданию и не можете делать им свободные атаки. А, других видов штрафа за
  невладение нет. Либо владеешь либо нет.» (The gap of armor / shield proficiency, training.md, is another rule.)
- Qualified: may use maneuvers of the weapon group; some weapons unlock extra bonuses at higher levels.

#### Difficulty and scale
- Difficulty (learning complexity): set by GM, stored on the weapon group. Usually = weapon generation: 1 medieval, 2 first-gen firearms, etc.
  Some weapons have raised difficulty. App only records it.
- Scale: 1 = one named weapon (my sword Nirgod); 2 = a variety (long swords); 3 = a country/school group ("Fatom heavy blades").
  Hierarchy: group (3) contains variety (2) contains named weapon (1).

#### Cost of +1 grade
cost = (30 + 5*X) * difficulty * scale
- X = number of weapon groups already developed to Expert (8) or higher, excluding the group being raised.
  [OWNER] Any node of any scale counts (child or not). Test: three experts (8, 9, 10): each expert X = 2, any other weapon X = 3.
- Cost grows only through OTHER groups at expert+.
- Examples: X=0, difficulty 1, scale 2 -> 60. X=2, difficulty 2, scale 3 -> (30+10)*2*3 = 240.

#### Combat basics (one-time per weapon branch)
- Cost 50 / 100 / 150 for scale 1 / 2 / 3 [OWNER confirmed]. One-time raise by (5 - difficulty) grades
  (difficulty 1 -> +4) for the named weapon / variety / group.
- Does NOT stack with itself [OWNER confirmed]: effective basics bonus of a weapon = max over all its ancestors, never a sum.
  Example: grandpa's sword (scale 1, 50) + long swords (scale 2, 100) + heavy blades (scale 3, 150) -> grandpa's sword level stays 4, not 12.
  Taking the +4 on another ancestor never makes it 8.
- Data need: each weapon stores its parents (variety and group); one variety can sit in several groups
  (e.g. long swords in "Eastern fighting style", scale 3).
#### Bonuses by tier (player picks)
Specialist I/II/III (levels 5,6,7): one pick each, 3 picks total. Need 3 specialist picks before expert picks start.
- Parry +1; weapon durability +30%; proficiency bonus to attacks +1; crit range +1; ranged range +10 ft; balance regen +1/turn.
Expert I-IV (levels 8-11): one pick each, from expert or specialist lists.
- Weapon HP +1; durability +70% (stacks with specialist); damage +3; ignore first vulnerability in a fight; ignore 20% cover;
  lucky attack +1; first ranged attack each round can be parried.
Master (12): one pick from master, expert or specialist lists.
[package 15] Picks without a numeric effect are STORED ONLY (no mechanics): reroll one d20, one attack per turn
without the [attack] tag, once per combat restore all balance as a free action, ignore the first vulnerability,
ignore 20% cover, the first ranged attack can be parried. Combat basics are bought with buy_combat_basics.
- Reroll one d20 with this weapon; one attack per turn without [attack] tag; once per fight free action: restore all balance.
Repeat limits: a specialist bonus may be picked again (2nd time) from expert level; 3rd time at master.
An expert bonus may be picked a 2nd time at master.
Tests: after 3 specialist picks all different, expert picks open; at level 9, picking "crit range +1" a 2nd time is allowed; 3rd is not until 12.

#### Weapon groups and attack records [OWNER]
- A weapon group is a list of weapons sharing bonuses created by mastery (e.g. "Basic/simple": dagger, club, staff,
  light crossbow, bolts). A weapon may be in any number of groups.
- Attack, damage, parry and other bonuses come from ONE chosen group only; bonuses of two groups at once are not
  possible. Bonuses of parent (higher) groups are NOT added. (Grade levels and combat basics still follow D16.)
- Group "Contact" (level 0) is in every new character and in the catalog. "Unarmed combat" is an ordinary WEAPON
  (catalog entry) in group Contact, with its own mastery node of scale 1 (or 2) [OWNER]. Unarmed combat needs no
  weapon in the hands. Its passive bonuses (parry, balance regen) work always, even when armed; its attack and damage
  bonuses work only on the unarmed attack [OWNER, Q18].
- Group "Basic/simple" is special: no qualification, no maneuvers or special abilities, it cannot be trained; attacks
  with these weapons take no -4 qualification penalty.
- A weapon without any group is such a simple weapon (package 80): saved without a group, it gets Basic/simple.
- Weapon card fields (owner's table): name, price (a plain number, package 70), damage small and medium (dice), crit (range and multiplier),
  range, weight (stored in balks, «б»), type (P/S/B), qualification (e.g. "Skilled", "Specialist 2"), finesse, hands (1H/2H),
  hardness (HD), item HP, list of groups. A value "Vary." is allowed: the field stays empty and is marked variable.
  Ammunition (bolts) are separate items with a piece counter.
- Catalog rows (owner's table, more later):
  Contact: Unarmed combat (1d2/1d3, crit 20, B, Skilled, finesse, 1H, no HD/HP); Stiletto (5 sp, 1d3/1d4, x3, weight L,
  P, Skilled, finesse, 1H, HD 10, HP 1); Spiked gauntlets (5 sp, 1d3/1d4, x2, weight L, P, Skilled, finesse, 1H);
  Improvised weapon (damage, weight, type, hands variable, x2, Skilled); Hidden thief weapons (all variable,
  Specialist 2, finesse, 1H).
  Basic/simple: Dagger (1 gp, 1d3/1d4, 19+, 10 ft, weight L, P/S, finesse, 1H, HD 10, HP 1); Club (-, 1d4/1d6, 20+,
  weight 1, B, 1H, HD 5, HP 2); Quarterstaff (2 sp, 1d4/1d4 and 1d6/1d6, 20+, weight 1, B, 2H, HD 5, HP 2);
  Light crossbow (1 gp, 1d6/1d8, 19-20, 80 ft, weight 1, P, 2H, HD 3, HP 2); Bolts x10 (1 sp, weight L, HD 0, HP 1, ammo).

#### A group and what follows it [OWNER 2026-12-24, package 84]
Changing a group never makes the player set attacks up again or take a weapon off and on: groups, techniques, stances,
resources, doll, attacks and wheels follow. A record whose group is not among the thing's groups counts as the automatic
way (nothing in the file is lost). A group changed in the catalog reaches the character through ONE place; a character
that was closed is refreshed on opening from the player's OWN catalog (one journal line). A technique removed from the
group goes without an error and comes back when it is back; a changed name is seen everywhere.

#### A weapon with its own name continues its style [OWNER 2026-12-24, package 85]
Owner words: a personal weapon is of the same style or its direct continuation, and gets all its bonuses.
- The parents of a named node are ALWAYS the groups the thing has now (computed on read, Character.weapon_catalog); the
  stored ones count only when the thing is gone.
- The group it continues: the field of the thing «Продолжает» ("" = automatic: a style before a plain group, then the
  highest level). Shown in the item form beside «Использовать как», for a weapon trained by name with two or more groups.
- Its level = the larger of its own and the level of the continued group. Training prices are counted as before.
- Picks: slot by slot, its own first; an empty slot takes the pick of the continued group. Never both in one slot; a
  taken pick that breaks the rules of repeating is left out (mastery.picks_of, the one place). The sheet says «от стиля X».
- The continued level opens nothing of ANOTHER group of the thing (techniques count the named weapon's own level there).
  Automatic way: at an equal level the weapon by its name wins over the group it continues.
- Tests: style 6 with picks in 5 and 6, knife by name 0 -> level 6 and both picks; knife 7 with its own pick in 5 -> own
  in 5, the style's in 6, 7 free; the style written later; the style taken off; two groups; a status «×3» of the style
  goes down by an ordinary attack. A character without a named weapon: nothing changes.

#### A style has its own list of weapons [OWNER 2026-12-24, package 87B]
Owner words: "the dagger is the same for everybody; when you put it on you choose with which style you use it, one or the
other. There is no sense in separate items for a style".
- The style (field `arms` of the group: kind of weapon + the level it needs HERE) names its weapons; a thing fits its own
  groups and every style of the sheet whose list names its kind, whoever sold it (mastery.groups / needed, the one place).
- The needed level belongs to the pair style + weapon: the plain dagger needs nothing in the basic group and 3 (Любитель)
  in Me liquescit. Without a line in the list: the level of the thing. Below it -4. Nothing changed in the numbers:
  dagger, knuckles, wand, long bow 3; instruments, composite and siege bow 4; liquid flame, CQB 6.
- Which one is used: the choice of the player («Продолжает» = the same field), else the best one without the -4.
- Two or more TRAINED fitting groups and nothing chosen: the question «Каким стилем?» when the thing is taken in the hand;
  the right button on the attack changes it at once, free, one undo. The basic group is not trained: no question.
- The row and the hover say why the -4 stands: the needed level, his level, the price of the next one.
- An entry with `replaced_by` is offered nowhere; who has it keeps the name and the price, it is of the kind of the other.
- Tests: test_p87b_styles.py.

#### Weapon card details [OWNER]
- Shield as a weapon [OWNER, package 5]: a shield can be used as a weapon, improvised (group "Contact") or as a
  separate weapon with its own rules (then the card lists its groups). A shield in a hand has BOTH its shield bonus to
  AC and an attack record; its hands are counted once. By default the shield's attack record is in group "Contact"
  (improvised). Test: shield + sword in hands, the shield has an attack record, AC with the shield stays, 2 hands used.
- Double weapon (quarterstaff): the card has two damage rows, one per end. A normal attack uses the TOP row.
  A double weapon counts as fit for two-weapon fighting; its other end counts as a light weapon.
  Quarterstaff "1d4/1d4 and 1d6/1d6" = small 1d4 on both ends, medium 1d6 on both ends.
- Light and finesse are ONE flag (column "F." of the table). An unarmed strike is always light.
- Spiked gauntlets: you cannot parry with them; it is the same as parrying with an empty hand.
- Unarmed combat has no privileges [OWNER, Q20]: its qualification is Skilled (4); until it is trained to level 4
  the unarmed attack takes the -4 "not qualified" penalty.

#### Damage parts [OWNER, package 73]
Owner words: "если мой меч наносит д6 физ и д6 огонь то нужно иметь возможность это записать. Просто что бы видно было."
- The card of a weapon may have more damage parts: how many dice, the die, a number, the type. The count and the number may be
  formulas of the level, like the damage of a spell. They belong to this weapon and are shown while it works.
- Any other source (an enchantment = the "activated" tab, a status, an ability, a ring ...) adds a part by an effect «Ещё урон:
  <type>» with the value 1d6, 1d6+2 or 2. It stands at every attack; an effect of a weapon or bound to a weapon: only there.
- The attack shows the whole line: «1d6+3 рубящее + 1d6 огонь»; the hover names the source of every part. The type of the first
  part comes from the card (P / S / B = колющее / рубящее / дробящее).
- Shown only: nothing is rolled, added to the damage number or applied by itself.

#### Training any group [OWNER, package 78]
- Any character trains any weapon group, also a non-standard one of his own catalog. The shipped base groups stay as
  they are. Buying a grade or combat basics of a group that is not on the sheet puts it there at level 0 in the same
  command (its parent groups come too, at level 0); prices and refusals: "Cost of +1 grade", "Combat basics".
- The catalog «Группы оружия»: «Добавить» puts the group on the sheet at level 0 (free: level 0 gives nothing), in
  play too. Basic/simple cannot be added.
- The sheet editor (editor mode) sets the bought grades and the basics of a group for free and takes a group off.
- The named weapon (scale 1): every weapon item with groups may be trained. Node "named:<item>": scale 1, parents = the
  groups of the item, difficulty = the lowest difficulty of its groups, title = the name of the item (after the item is
  gone: the stored title; the node stays, it was paid with training). Made by the first purchase.
  Test: basics of the sword 50, of its variety 100, of its group 150 -> the named sword stays at level 4, not 12.

#### Ways of use [OWNER, package 78]
Owner words: a saw-sword is an axe and a sword; we know both, so there are maneuvers of both groups; the player chooses
how he uses it by editing the item («Не думаю что нужна стрелка. Ведь можно просто отредактировать предмет»).
- The ways of a weapon = its groups + its named weapon when that is on the sheet.
- The item field «Использовать как»: Автоматически / a group / «Именное: <name>», shown for a weapon with two or more
  ways. Kept in the attack record of the item. No arrow or combination on the attack row, no question on equip.
- Automatic = the way with the highest level, a tie = the first one (assumption of the architect).
- Bonuses come from the chosen way only; every group of the weapon keeps opening its maneuvers.

#### A weapon is learned inside one group [OWNER 30 Dec 2026, package 102]
Owner words (05:08, 05:11): «Кулаки есть в стиле Mē liquescit. Значит я могу выучить ТЕ кулаки, драться ими по правилам стиля и не уметь по
оружейной группе "Контактное". Так и посохом: был бы он в стиле, я учился бы драться в стиле, а не по оружейной группе».
This is newer than "parents = the groups of the item" above (package 78) for everything bought from now on.
- Three things can be learned, each inside ONE group or style, its only parent: my weapon by its name (scale 1: a grade 30, the basics 50), the bare
  hand (scale 1), a KIND of weapon (scale 2: 60, 100; every thing made from that record or counted as it); or the whole group (scale 3: 90, 150).
- It opens the level, the stances, the techniques, the counter and the lines of THAT group with THAT weapon and gives nothing in another group; both
  can be learned, each is paid. Nodes: `named:<item>@<group>`, `named:fist@<group>`, `named:kind:<card>@<group>`.
- The groups offered for a weapon: every group or style that contains it (its groups, «Считается как», the lists of the styles; for the fists every
  record with `unarmed` and Contact). One group only: no question.
- Inside one way the level = the best of its nodes (named, kind, group); the basics never add up. The attack goes by ONE way: «Использовать как»
  names the ways with their levels, «Автоматически» = the way with the highest level. The -4 counts only for the way in use.
- An older hero: a node `named:<item>` (all groups of the thing) and the old node of unarmed combat stay as they are, with their levels.
- Tests (model/test_p102_ways, ui/test_p102_creation "clementine"): 150 training: fists in Mē liquescit, basics 50 -> level 4 there, Contact 0; staves
  as a kind, basics 100 -> level 4, 0 left; the whole group later for 150 does not make 8.

#### Choosing the bonuses [OWNER, package 78]
- A free slot is chosen by the player in play (the grade was paid); a chosen one is changed or cleared only in the
  editor mode. Test: level 7, picks attack +1, crit +1, parry +1 -> attack +1, crit range one wider, parry +1; an expert
  pick before three specialist ones is refused; the same specialist bonus twice is refused below level 8.

#### Mastery bonuses in the final numbers [OWNER]
- Weapon mastery bonuses stack with themselves by their own rules, then are added as FLAT to AC (parry), attack, damage.
- They change the FINAL durability (hardness) and HP of the item, not the value the author typed into the item.
- Item HP [OWNER, package 6]: the weapon's HP is stored as the CURRENT number; max = base + mastery HP + enchantment N
  (while activated). Broken (HP <= 50% of max, > 0): -2 to attack and damage with the weapon. HP 0: the weapon does
  not work. HP below 0: destroyed for good. Full rules: gear.md "Item HP".
  Durability: specialist +30%, expert +70% (they stack). Item HP: +1 per expert pick.
  Example: +30% and +70% picks -> +100% of the base durability.
  [OWNER, package 9] The percentages ADD (x2, not x1.3 x1.7) and apply after the enchantment: (base + 2N) * (100 + %).
  Only the item's MAIN attack record's group counts (gear.md "Order of item numbers").

#### Notes
- This "qualification" is weapon level; item "Qualification N" in gear.md is a different mechanic (per-item, 50 training/level).
- Styles: similar branch rules; app can record one style per equipped weapon or two attack variants (progression.md).
- Crit range +1 per pick, at most 3 (specialist, expert, master) [OWNER, package 17, Q113]; keen doubles the base range.
- [OWNER, package 17] "Once per combat" picks (reroll one d20, free action "restore all balance", the first ranged
  attack can be parried) are USAGE CHARGES: max 1, recharge at the end of combat; owner kind "pick", id
  "<weapon node id>:<slot>" (spend_charge / set_charges / restore_charges). restore_all_balance(pick_id) spends the
  charge and sets the balance to its max (no dice, nothing else; refused while a block_restore covers the balance,
  Q128). The app tracks abilities and never rolls dice.
- [package 25 E] The stored-only picks "one attack per turn without the [attack] tag", "ignore the first
  vulnerability in a fight" and "ignore 20% cover" are shown as available abilities in the attack and defense
  views. "Ignore the first vulnerability in a fight" is once per fight: a usage charge (max 1, recharge at the end
  of combat). No numbers change.

#### A group as a gift [OWNER 2026-12-25, package 87C G5]
- "You get a group at Опытный": below 4 it becomes 4; 4 or more: +2 grades (4 -> 6, 6 -> 8). "Up to X" is the limit of the
  result: 8 with the limit 9 -> 9; a level above the limit is never lowered. "You raise it to Специалист 2": up to 6, never down.
- The level = trained + given. Training goes on from the total and costs what the total costs; the gift taken away leaves what was
  trained. The professionalism of the classes uses the same rule (`wp/model/group_gift.py`): Опытный + Опытный = Специалист 2.

#### The groups of Godbound [OWNER 2026-12-25, package 87D; the documents word for word: classes_src/weapons_godbound.txt]
- Ten groups (light blades, crossbows, polearms, spears and pikes, clubs and maces, thrown, picks and hammers, heavy blades, axes, bows)
  and the techniques of the common group «Контактное»: scale 3, difficulty 1, the mark Godbound. Other rule sets see none of them.
- A technique or a line of a group opens with its level and only with its weapon; one without a level works with every weapon of the
  group one is qualified with. The group from the catalog brings everything by itself.
- The dagger, the club, the staff and the light crossbow are ONE thing each: free in «Базовое/простое», with a level in their group.

##### A weapon that changes with the level
A line may change the card of its weapon, for the attack with that group: finesse (light mace from Любитель, scimitar from Опытный),
double (staff from Опытный; below it one end only with that group), thrown 10 ft (light mace, Специалист 1), hardness 10 (heavy pick,
Эксперт 1), the dice 2d8 (greatsword, Мастер), one hand beside a shield (spear, Опытный), the whole Str in the second hand (spiked
gauntlets). The thing says which line gave it. The mastery percent of the hardness counts from the changed number.

##### Bows for a Str
A composite bow is made for a Str modifier X, asked when it is taken: price 4 x (X + 1) or 6 x (X + 1) gold. The own Str modifier goes
to damage, at most X; own Str below X: -2 to hit. Example: Str +3 with X = 2: +2; X = 5: +3 and -2 to hit.
«Стрелковая позиция»: +2 / +2 while one has not moved in this and the last round.

#### The common shop of Ranniag [OWNER 2026-12-27, package 93; the document word for word: classes_src/weapons_ranniag_common.txt]
Rule set Ranniag only. Twelve groups, difficulty 1, scale 3: Light blades, Thrown, Crossbows, Bows, Polearms, Spears, Contact (the common
one), Axes, Heavy blades, Hammers and picks, Staves, Chains and flails (`weapon_groups__ranniag.json`, ids `rn_...`). Levels are read by the
NAME: Novice 1, Pupil 2, Amateur 3, Experienced 4, Specialist 1 = 5, Specialist 2 = 6.
- A thing of two groups needs its own level in each. Goods of other shops of the same kind are used with the new group through its list.
- Crit of the table: "20+" = 20 x2, "19+" = 19-20 x2, "+4" = 20 x3, "+8" = 20 x4.
- A thing used with the group Thrown is thrown.
- Bows: a negative Str modifier counts to hit and to the damage (`weak_str`). The short bow at Novice: -2 instead of -4, range 20.
- Crossbows: loading 2 (light), 3 (heavy). Measured actions: 1 (light, Pupil), 2 (heavy, Specialist 2). Distant shooting (Amateur): range 60 / 80.
  Hold at gunpoint: 0 actions, 1 reaction, +2 to the next attack, adds up. Full draw (Experienced): the FIRST attack of the combat does
  maximal damage; it is a switch, on by itself.
- Harpoon (Experienced, 3 balance): attack and trip; the maneuver failed = -1 HP of the harpoon, a button.
- Battle axe (Experienced, 4 balance): +2 damage; missed = 1 vulnerability, a button.
- Longsword: hardness +3 against the damage of a parry. Pressing (Experienced): the row goes by -4.
- Greatsword from Specialist 2: S and B. A masterwork spear, short spear, longspear: crit from 19.
- Scythe: a failed check = -1 to its attacks till the end of the combat, adds up; at -4 it breaks (0 HP).
- Staff: two ends, no penalty for the missing feat; with Hammers a one-handed club 1d4 / 1d6.
- What the program cannot know (a check, a hit, a killed target) stands as words beside the throw.

## File: narrative.md

### Narrative

- Quirk: special narrative ability; like race/feat can change any part of sheet (even another ability, then by hand).
  "Burn": stays in list, grey, status "destroyed", reversible by hand. Deletion only manual.
- Quests, Courts, Stories, Quirks: template-based notes for the player; any can be a chip with tooltip showing text.
- Quests give Drives and Courts. Court-quests live next to quirks/stories tabs; drive-quests in the Drives tab.
- Drives may give roleplay resources such as Attention. Attention can be spent to remove pain(OT?), gain comfort, get bonuses.

#### Courts (Dvory) [OWNER]
- Parameter with Level and Tier, written like "Skull 5t1" = level 5, tier 1. Narrative; player keeps a description note.
- Used for item requirements ("Court X level Y") and to see which items he can activate from the list of his courts.
- Courts give narrative quests. Drives and Lenses also give narrative quests.
- Court chance for divine slot restore: see rest.md (formula TBD).

#### Cycle end button (idea) [OWNER]
- Button "end of cycle" [OWNER]: adds Attention (1 + levels reached that are multiples of 3: 3, 6, 9... + 1 per drive
  at level 4+) and burns unspent time points (OV); it also drops BP above max (overcap, rest.md) [OWNER, package 8].
  [OWNER 2026-12-10, package 61] Attention per cycle = 1 + 1 per drive of level 4+ + 1 per 3 levels: checked, the
  program does exactly this (no change; tests: level 2 -> 1, level 3 -> 2, level 7 with drives 4, 5, 3 -> 5).
  Nothing else. The cycle length is set by the GM (module).
  Example: level 7, two drives at 4+ -> 1 + 2 + 2 = 5.
- The end of a cycle implies a long rest, but they are separate buttons: one never triggers the other [OWNER].
- Attention is its own resource: no cap, never burns, accumulates.
- OV (time points): 1 Attention gives OV equal to the Con modifier (minimum 2). OV are spent on recipes (crafting) and
  narratively; unspent OV burn by hand or with the end-of-cycle button. No cap.

#### Lens [OWNER]
- A quest-like goal with a counter shown on the interface: "New World" 11/15. Only the player changes +/- by hand.
- At 0/max: lens turns red, tooltip says ask the GM for a penalty. At max/max: green, tooltip says ask the GM for a reward.
- Player deletes it after the goal is reached; the GM gives the reward.
- Lens can also give an advanced skill (skills.md).
- Lens counter: starts at 1 of X (X set by the player). Range is strictly 0..X, the app clamps; 0 and X are the END states.
  Examples: new lens 1/15; at 11/15 + 4 -> 15/15 (green); at 1/15 - 1 -> 0/15 (red); cannot go to 16 or -1.

#### Notebook commands [OWNER, package 16 F]
- Records: quests, stories, courts (level + tier, label "Skull 5t1"), quirks (effects like a feat while not burned),
  lenses (counter), drives (level 0..5). add_note(kind, name, ...), change_lens(lid, delta) (clamped 0..X: 0 red,
  X green), set_drive_level(did, level) (0..5, else refused), burn_quirk(kid, burned) (reversible); any field without
  limits: edit_entry / remove_entry (edit mode). Only drives take part in the attention income (+1 per drive at 4+).
- Tests: lens 1/15 -> 11 -> 15 green, +3 stays 15; 1/15 - 1 -> 0 red; drives 4, 5, 3 at level 7 -> 5 attention; quirk
  +2 Str 12 -> burned 10 -> restored 12.

#### Not built on purpose [OWNER, package 17, closes Q122]
- [OWNER, package 69; replaces "money is NARRATIVE"] Money is one number (items_tabs.md "Money"). There is no "start session" and no "end of
  session" button: only the end of cycle (above).
- [OWNER, package 26 C; replaces "XP is narrative"] Experience (XP) is a tracked counter with a log and notes: every
  entry has an amount (may be negative), an optional note and a time stamp; the total is the sum of the log. No
  automatic level-up. [OWNER, package 33; replaces the hand-typed goal] The goal is always 1000 (the level-up cost),
  the total is at most 1999, a level-up spends 1000 as a log entry (progression.md "Level up").
  Every level-up writes the level history (level, XP at that moment, hit-die roll, note, time).

#### Drives: level notes and principles (package 25) [OWNER]
- A drive list with numbers 0-5, the bonus/penalty text beside each level, and a principle = a narrative
  description the player must write when the drive is 2+.
- [package 25 C] The texts are narrative only (no calculation). From level 2 (data constant) the drive shows a
  reminder while the principle is empty; it never blocks anything. The attention income is unchanged.

#### Drives (package 28) [OWNER]
- Story power is narrative and kept OUTSIDE the program: no story-power number in the app; penalties are text only.
- Drive types (catalog drive_types, 10, each with a Russian description shown on hover, the owner may edit it):
  Idealism, Growth, Knowledge, Autonomy, Pleasure, Material, Triumph, Success, Society, Decadence. One drive record =
  one type + level 0-5 + principle (taboo text) + quest + per-level notes. Normally one record per type; a custom
  type by hand is allowed. Levels of different types are NOT summed.
- Start budget 12 points (constant drives.start_points): the view shows "distributed X of 12" as a hint only;
  nothing is blocked or clamped (edit mode changes levels freely).
- Levels (texts in the locale files, keys drive_level.<n>.obligation / bonus / penalty, editable):
  - 0: no obligations; the DM may appeal to the drive to make you oppose an ally's task (reward for success:
    comfort); no penalty.
  - 1: nothing.
  - 2: taboo (the principle). Bonus: may spend spirit for +1 to rolls while the drive is under threat (spirit is
    spent by hand).
  - 3: taboo, may take a quest. Spirit +2. Finishing the quest gives comfort (entered by hand). Penalty text: -1 story
    power each cycle until the quest is closed.
  - 4: taboo, the quest is mandatory. Spirit +3. The quest gives comfort. +1 extra attention per cycle. Penalty
    text: -2 story power each cycle until the quest is closed.
  - 5: as 4, spirit +4, penalty text -3; label "You are obsessed".
- Quest per drive: state none / taken / closed; comfort_received is a flag set by hand.
- Reminders (never blocking): "write the taboo" for a drive at 2+ without a principle; "take a quest" for a drive at
  4+ without a taken or closed quest; level_up reminds "distribute new drive points" (no number, the owner decides);
  the end of cycle lists "open quest of drive X, penalty: <text>" for a drive at 3+ whose quest is taken, not closed.
- Buying a level with comfort: +1 level for 3 comfort (drives.buy_up_cost), -1 level for 2 comfort
  (drives.buy_down_cost); the level stays 0-5 (out_of_range); not enough comfort -> not_enough_comfort. In edit mode
  the level changes for free (edit_drive).
- [OWNER 29 Dec 2026, queue task 80] All ten types are always shown, a type without a record stands at level 0. A press on a digit goes straight
  to that level (`drive_to_level`): every step is paid (3 up, 2 down), one command, one undo; not enough comfort = refused, nothing is spent.
  The editor mode is free. Tests: 0 to 2 with 6 comfort -> level 2, comfort 0; with 5 -> refused; 4 to 2 costs 4.
- The quest of a drive that is taken or closed also stands among the quests of the tab "Narrative": one record, two places.
- Attention at the end of cycle is unchanged: 1 + one per level multiple of 3 + 1 per drive at 4+.
- Tests: level 7 and two drives at 4+ -> 5 attention; level 3 with a taken quest -> the end-of-cycle reminder, closed
  -> none; level 1 -> no flags; level 2 without a principle -> principle missing; level 4 without a quest -> quest
  missing; level 5 -> obsessed; buy up at comfort 3 -> +1 level, comfort 0; at comfort 2 -> refused; buy down at 0 ->
  refused; buy down costs 2; levels 14 of 12 -> no refusal, hint only.

#### Race narrative and end of session [OWNER, package 36]
- Narrative race abilities with no mechanics are text only. "End of session" effects (Azana: injury points - 4) are a
  manual trigger button on the ability (there is no session button, Q122). Comfort per cycle (a reliable rear) is a
  cycle_end trigger with a button "+2 comfort".

## File: catalog.md

### Catalog [OWNER]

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

#### Own things [OWNER 2026-12-29, package 99: "a beta of the builder exists, it only has to be finished"; ergo/ux3_prompt.txt]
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

#### Sources by design [OWNER, package 50, D-SRC / D-SRC2]
- D-SRC (owner, package 50): "Поскольку все изменения чарника у нас имеют конкретный источник, крайне важно, чтобы они (источники) располагались в расе, классе, предметах, квирках и так далее (по списку). И чтобы изменения были именно там. ПО ДИЗАЙНУ."
- D-SRC2 (owner, package 50): "В крайнем случае статусы. Если способности дают временные изменения, то они создают статус (баф) при применении. Если постоянный бонус, то он просто учитывается. Если включить / выключить, то это по сути баф, который при условиях работает."
- Reading: every change of the sheet is a record of its own list (race ability, class ability, item, quirk, feat, status, injury, drive, training, rule set, or a typed sheet value) and shows under that record in Sources; temporary = a status put on use; permanent = an effect counted always; on / off = a conditional buff (a status or an effect with a condition).

#### Feats [OWNER, package 38, decisions 2, 3]
- Toughness: +3 HP; for every Hit Die beyond 3, +1 HP: HP bonus = max(3, Hit Dice); Hit Dice = the character level.
  Tests: level 1 -> +3, level 3 -> +3, level 7 -> +7.
- Endurance: +4 situational (with a note each, never in a total) on Swim checks vs nonlethal damage from exhaustion;
  Con checks to continue running, vs nonlethal damage from a forced march, to hold breath, vs nonlethal damage from
  starvation or thirst; Fort saves vs nonlethal damage from hot or cold environments and vs suffocation damage.
  "May sleep in light or medium armor without becoming fatigued" is text only.

#### Two names [OWNER]
- Everything can store two names: the list name and a short name (used on chips and buttons).
- Plan (not rule): button label may be replaced by an image.

#### Catalog files [OWNER, package 18, D21]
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

#### Sources and filters [OWNER, package 39, decisions 2, 3; D38]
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

#### Search, type tabs, module [OWNER, package 46 P2-P4, 2026-12-07]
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

#### Buy and Add [OWNER, package 39, decision 5; D38]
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

#### Single entries [OWNER, package 40, decisions 1, 2]
- The catalog is a catalog of SINGLE abilities, feats, items, statuses, trainings ...: no sets inside an entry; every
  entry is added on its own and carries everything it needs (races.md "Package 40").

#### Ready packs [OWNER, package 40, decision 3; D39]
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

#### Remove in the editor mode [OWNER, package 40, decision 5]
- In the Editor mode only ("Режим редактора") every taken ability, feat, item, status, quirk and training has a
  "Удалить" button (a command: journal, undo). Removing it removes all its bonuses and changes: its effects, and what
  taking it added (granted feats, statuses, charges, pools, quirks, languages, rerolls; the base speed it replaced
  comes back). No refund of training points (undo is the way to fix a mistake). Not visible outside the Editor mode.
- Tests: remove Wall of Bones -> Toughness gone, CMD back, comfort per fight back to the general rule; remove an item
  -> its effects gone; training points unchanged; undo restores all.

#### Player catalog files [OWNER, package 40, decision 6; closes Q301]
- The user layer loads SEVERAL files per kind (catalogs/<kind>.json and every catalogs/<kind>__<name>.json), each with
  its own source label; every label appears in the source filter (entries counted per label). An id already loaded
  from an earlier file is not loaded twice.
- Creating a new file asks its label (catalog window "Новый файл..." for the chosen type; the file
  <kind>__<label>.json). An entry edited keeps its file; a new entry and an edited shipped entry go to <kind>.json.
- A file without a label has the label "user" ("Свои").

#### Editing the catalog [OWNER, package 41, decision 1; D40]
Mechanism: ARCH/mechanisms.md#generic-form-engine.
- In the Editor mode the catalog window has Edit (the generic form: every field but effects; effects keep their own
  editor), New entry (for the chosen type, into the user file of the chosen source), Duplicate (the copy stays in the
  file of its source), Delete (user entries only; a shipped entry can only be overridden), Reset (drops the user
  override of a shipped entry), Export / Import of a whole user file. An import never asks: an id already present is
  renamed (<id>_2 ...) and listed in the result. Every change goes to the user files; the shipped files never change.

#### Taking weapons, armor, shields and spells [OWNER, package 42 P4; Q304]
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

#### Spell statuses by the tool [OWNER, package 57 P3; Q418]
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

## File: spells.md

### Spell record [OWNER]
A spell is: name + damage (if any) + range or AoE (if any) + optional effect (bonuses/penalties) + link to the spell + description.
- The effect is quick to reach from the spell and from the buffs list (see buffs.md "is buff").
- Damage depends on level, types, areas, range [editor BETA].
- Cost: mana/slot/overload rules in classes_magic.md.
- Stance (combat.md): a feat with a checkbox "is stance". Feats can already give permanent bonuses and penalties through the universal
  bonus/penalty block, so a stance may e.g. disable the Dex bonus to AC. Only a checkbox, no special fields.
  [package 12] Built as combat.md "Stances" (is_stance + active_stance). "Disable a bonus" (Dex to AC, dodge) is a block
  effect since package 13 (buffs.md "Block effects", e.g. block_bonus dodge on ac).

#### Metamagic [OWNER, package 10; built in package 54]
- Metamagic "+1 circle" raises the spell cost by 2 mana (circle table 0, 1, 3, 5, 7, 9, 11, 13, 15, 17 for circles 0-9).
- A cantrip (cost 0) with +1 circle costs 2, so it is available from level 2 (the per-spell limit = level of mana,
  classes_magic.md "Mana level").
- Slot casters use a slot of the needed circle; the same per-spell limit applies.
- [OWNER, Q62 accepted] Each further +1 circle adds another +2 mana.
- [OWNER, package 54, decision 3] "Разделяем источники. Есть заклинания, которые знает персонаж. Они могут быть с
  улучшениями (например, +3 к концентрации или метамагия). Это значит, что заклинание не меняет стоимость в мане, но
  при этом может иметь особые эффекты. Черта позволяет усиливать заклинания. Если открываешь список заклинаний,
  которые знаешь, можешь выбрать «Произнести» или «Метамагия» (две кнопки вплотную к названию заклинания).
  Произнести = как обычно. Метамагия покажет доступные метамагии, и если навести мышкой - считает изменения (тултип:
  есть такая-то метамагия и даёт то-то). Если нет метамагии (черт), этой кнопки даже не будет."
  - Learned upgrades (spell mastery, progression.md, incl. a learned metamagic) are part of the spell: NO mana change
    (Q391 closed); their effects are shown on the row and the hover.
  - Metamagic FEATS: a feat may carry a metamagic (name, circle increase, an optional "up to" increase, effect text,
    damage percent, damage at the maximum). Catalog (module "classic", PF1e circle increases): Усилить заклинание
    (Empower +2, damage x1.5), Максимизировать заклинание (Maximize +3, damage at the maximum), Продлить заклинание
    (Extend +1), Ускоренное заклинание (Quicken +4), Безмолвное заклинание (Silent +1), Неподвижное заклинание
    (Still +1), Увеличить дальность заклинания (Enlarge +1), Расширить заклинание (Widen +3), Повысить круг заклинания
    (Heighten: +1 up to circle 9, the player picks). The player's own ability may be metamagic (the own-ability form:
    +circles, effect, damage %).
  - The known spell row: "Произнести" and "Метамагия" next to the name; "Метамагия" only with a metamagic feat; its
    menu lists the metamagics (every rise of a Heighten-like feat up to circle 9); the hover computes the cast with it
    (new circle, mana = the spell cost + 2 x rise, balance, overload, the effect, the changed damage); choosing one
    casts it (cast_spell metamagic=<feat>): the same rules as a cast (not enough mana = refused; the mana level
    limit; a slot caster spends a slot of the raised circle; a cantrip raised is a circle 1+ spell). "Изменить" and
    "Усиления" are the bottom buttons of the selected row.
  - Example (tested): Sleep (circle 1, 1 mana) with Empower at level 5: circle 3, mana 5, balance 5, overload 2.

#### Spell list [OWNER, package 53]
- The Spells tab is the list: filters circle, school, name, "known / all" (known = the character's spells; all = the
  spell catalog). Hover = the spell card (description, casting time, range, target / area, duration, save, SR,
  components, school), the LIVE cost for this character, the upgrades taken, the source (book / catalog entry).
- "Произнести" on the row spends what the cast rules say (classes_magic.md "Spell cost"; the armor rule: classes.md
  Q381 / Q383). [OWNER, package 54, decision 2; the package 53 warning reverted, Q392 closed] "Если маны не хватает,
  каст невозможно использовать. Должно писать «не хватает маны»." Not enough mana: refused, nothing spent, "Не
  хватает маны: нужно X, есть Y"; a slot caster without a slot: refused, "Нет ячейки этого круга".
- "Изменить": the spell form (name, circle, school, description, range, duration, save, components, own mana cost:
  empty = the circle table); saved with the character; the editor mode: the full form.
- "Усиления": the spell mastery upgrade (progression.md "Spell mastery": 25 * (1 + circle^2), 3 slots) with the price
  and the slots before buying; the taken upgrades on the row. A metamagic upgrade does not change the cast cost: Q391.
- Spell prices (training.md): 20 + 10 x circle^2, book / teacher half, then the spell price discount [OWNER, Q377
  closed as built]. Catalog Buy pays it; Add (free) only in the editor mode.
- The classic spell catalog: Pathfinder 1e OGL data (wp/catalog/data/spells/SOURCE.md), module "classic", English
  texts; the catalog circle = sorcerer / wizard level, else the lowest class level.
- [OWNER, package 54, decision 5; Q390 closed] "В закле укажи в описании, какие классы на каком круге могут брать, и
  всё. Не запрещай брать, но не удаляй описание. Если добавляешь себе спелл, просто выбирай, каким кругом его
  занести." The class levels are kept (card "Круги по классам"); Buy / Add asks the circle (default = the catalog
  circle); the price (training.md) and the cast cost follow the chosen circle, stored on the character's spell; never
  refused by class. Tested: Fireball as circle 3 = price 110, cast 5 mana; as circle 4 = 180, 7 mana.

#### Another cost [OWNER, package 80, Q527]
A spell costs mana unless it says otherwise: its own charges, or a resource (one of the sheet or one it brings). The
cast then spends that instead of mana: no mana, no armor surcharge, no slot; balance and concentration as usual; a
metamagic surcharge stays in mana (assumption, open question). Not enough = refused, nothing spent.

#### Spell damage [OWNER, package 54, decision 6]
- "Урон у заклинаний как правило несколько кубов на уровень или +куб каждые 2 уровня. Надо просто иметь возможность
  добавить это в уроне."
- A damage part (form "Изменить" table "Урон", the catalog card field damage): dice count (a formula, may use level),
  die, "+ кубов" for every "уровней" caster levels, the cap of dice (0 = none), the flat part (a formula), the damage
  type, the save. Caster level = the character level (Q170); [OWNER 2026-12-10, package 61] pain does NOT lower
  the caster level: the pain penalty applies to rolls only (checked: no code lowers it; tested). Shown COMPUTED in the row and the hover ("5d6 огонь"),
  no rolls; Empower shows "x150%", Maximize "максимум N".
- Examples: Fireball 1d6 per level, max 10d6 (level 5 = 5d6, level 12 = 10d6); "+1d6 каждые 2 уровня" = 1 die per 2
  levels; Magic Missile "1d4+1 за ракету, +1 ракета за 2 уровня после 1-го, макс 5" fits the formulas: dice and flat
  min(1 + (level - 1) / 2, 5) (level 9 = 5d4+5).
- [OWNER 2026-12-25 20:18, package 91] "If there is no button of the damage, it should be added." Every shipped spell and
  power whose text names dice has them as data (655 entries) or a written reason why not (240: a duration, a number of
  targets, a check, an example, a weapon ...). The numbers come only from the description. Three more fields of a part:
  what it is (damage, healing, temporary HP, nonlethal damage, bleeding, damage of a characteristic, negative levels ...),
  the case (the living, the undead, every round, after a successful save ...; "with the one before" = one throw with the
  part above it), how many throws one cast makes (rays: each has its own roll to hit and its own tick).
- The throws of a spell: the parts of one thing for one case are one throw. The first throw is the ordinary one: its button
  "Damage 5d6" / "Healing 1d8+5" stands in the row of the list, the others under "v" beside it. The wheel: up to three parts
  behind the sector. The small menu of a quick cell: all of them. After the cast it is "the last spell" (its button, the
  other cases, the ticks of the rays) when the throw follows the cast itself; "every round" and the like are thrown by
  their own button and do not push out the last attack. A throw never costs mana or actions.
- Pain and morale act only on a damage roll (damage, nonlethal damage), not on healing or the rest. [ARCHITECT, Q629]
- "1d6 per two levels" at level 1 is 0 dice, as the text says. [Q630] A power counts the dice of its base price; what more
  points give stays in the text.

#### The statuses of the spells [OWNER 2026-12-28, queue task 40]
- Every spell of circles 0-3 whose text gives numbers starts its status by the cast (339 spells from the audit tables; what stays
  only words: `spells/left_out.tsv` in the archive `ergo/data/prepared.zip`: enchanting a chosen weapon, a choice at the cast, DR that is used up). Of the
  circles above: Enlarge / Reduce Person Mass, Animal Growth, Righteous Might, Legendary Proportions, Frightful Aspect.
- Bless: morale +1 to hit and to saves against fear. Aid: the same + temporary HP 1d8 + caster level (at most +10). They do not add up,
  nor with the morale scale (one kind, morale). Divine Favor: luck, +1 to hit and weapon damage for each 3 caster levels (+1
  to +3), 10 rounds.
- `level` in the effects and the rounds of a spell status = the level of the CASTER (a Ranger: his level - 3), put in at the cast.
- What a status counts since it began (blows, attempts) is the formula word `events`: it starts with 0 (Blood Armor +0, then +1 ...
  +5); `stacks` starts with 1 (how many times it hangs). The number is set in the card of the status.
- Resist Energy (Communal too) asks which energy at the cast and starts that ONE: 10, from caster level 7: 20, from 11: 30.
  Closed without an answer = nothing is cast and nothing is paid. Field of the row: `pick`.
- Tests: model/test_p96r_spells, ui/test_p96r_cast.

## File: skills_list.md

### Skills list (default catalog) [OWNER text, verbatim Russian; structure added]

For Claude (English): this is the DEFAULT catalog of skills, shipped as data (a catalog file), not hard-coded.
The player can edit/add skills (catalog rules: catalog.md). Costs and tiers: skills.md. Each skill has:
id (ASCII), stat, name (RU/EN via i18n), description (owner text), flags.
Flag `param` = "(х)": a family; the player adds named sub-skills, each with its OWN ranks
(e.g. Piloting: air / water / space; Culture knowledge: one per region; Acting: one per art; Craft: three TYPES I/II/III, each with a named craft).
Counts: STR 1, DEX 7, CON 1, INT 23, WIS 5, CHA 8 = 45 entries. [OWNER, package 18] Medicine is an Int skill.
Mechanical hooks mentioned by the owner (only these are rules, the rest is flavor text for the tooltip):
- Concentration: helps to act in negatives (DC 20, see resources.md "Dying").
- Self-hypnosis: may help to restore balance (hook for effects, not an automatic rule).
- Linguistics: for learning languages (training.md "Languages").
- Decipher: finds patterns, good for training (flavor, no automatic rule).
- Flight: useless for people without wings (flag `needs_flight`, informational).

#### СИЛА (STR)
- athletics | Атлетика — Физическая компетенция - плавания, подтягивания, перенос грузов

#### ЛОВКОСТЬ (DEX)
- acrobatics | Акробатика — Контроль собственного тела. Может быть использовано в бою для избегания противника. Обычно считается стрессовым броском, может пригодиться во время падений, контроля собственного тела в воздухе и подобного.
- sleight | Сноровка — Мелкая моторика и умение точно двигать руками. Сюда же могут подойти кража кошельков, подложить что-то, вдеть нитку в иголку, показ карточных фокусов и пр.
- stealth | Скрытность — Умение скрывать себя либо какие-то предметы. Подразумевает как умение выбрать позицию, психологический навык "не отсвечивать", так и физическую подготовку, умение притворяться статуей и так далее.
- piloting (param) | Пилотирование (х) — Использование воздушной техники, водной техники и космической техники. Применяется редко. (каждый вид техники отдельный навык)
- driving | Вождение — Управление любым наземным устройством, способным нести несколько пассажиров - машины, танки, колесницы и т.д.
- siege_operation | Управление — Управление боевой техникой, например, баллистами, катапультами и т.д. Включает в себя компетенцию как стрелять, так и перезаряжать.
- flight (needs_flight) | Полет — Способность эффективно перемещаться в воздухе и справляться со стрессовыми ситуациями, когда тело не касается земли. Для людей без крыльев бесполезно.

#### ВЫНОСЛИВОСТЬ (CON)
- concentration | Концентрация — Умение делать свое дело под внешним стрессом, например, когда тебя трясут, тыкают ножом, заламывают и так далее. Преимущественно боевой навык. Позволяет эфективнее действовать в минусах (кс 20).

#### ИНТЕЛЛЕКТ (INT)
- appraisal | Оценка — Умение отличить дорогое от дешевого, определить цену, теоретическую экономическую базу. Обычно помогает в определении лута.
- decipher | Расшифровка — Умение взламывать шифры, ключи, электронное или магическое ПО. Также это умение позволяет находить паттерны, что позитивно влияет на тренировки.
- mechanics | Механика — Взлом замков + взлом устройств + физические изменения в любой технике. Починить колесо у телеги, заклинить дверь и т.д. Не позволяет создавать что-то новое с нуля, если это только не какая-то простая вещь.
- craft_1 (param) | Ремесло (х) I — Добывающие ремесла (первый тип) позволяют из дикой природы добывать ингредиенты - травы, кожу, руду и пр.
- craft_2 (param) | Ремесло (х) II — Обрабатывающие ремесла (второй тип) позволяют заниматься обслуживающей или поддерживающей активностью - обучать солдат, стричь людей, красить дома, управлять агентурной сетью.
- craft_3 (param) | Ремесло (х) III — Производственные ремесла (третий тип) помогают создавать необычные вещи по рецептам для личного пользования или продажи.
- forgery | Подделка — Найти подлоги, создать подлоги, борьба с активным соперником (вирусы, антивирусы и пр.). Фальшивые документы и подобная техническая база. Узко специализированный навык.
- search | Поиск — Умение искать и находить спрятанные объекты и другие неодушевленные предметы. Ключевой навык мам, ищущих одежду в шкафе или еду в холодильнике. Не позволяет искать живых существ - для этого нужен навык "восприятие", так как поиск больше в себя включает внимательность и методичность, а восприятие - знание психологии и интуицию.
- magic_art | Искусство магии — Умение изменять магию относительно ее классических рамок. Часто используется для магических предметов.
- linguistics | Лингвистика — Навык для изучения новых языков.
- know_magic | Знание (магия) — Теоретические нания о магии, магических существах, псионике, магических предметах, школах магии, мане и подобному. Не включают в себя практические знания.
- know_engineering | Знание (инженерия) — Теоретические знания об архитектуре, технике, зданиях и механизмах.
- know_monsters | Знание (монстроведение) — Теоретические знания о монстрах вообще, довольно широкие и из-за этого менее эффективные, чем профильные. Помогают понять, чем отличается серебрянный медведь от белого, определить какие-то изменения у них, а также что может быть самым ценным на продажу.
- know_geo_econ | Знание (география и экономика) — Теоретические широкие познания в экономических моделях, что дешевле/дороже, чем примечателен какой-то город или населенный пункт. Также может помочь с нахождением какого-то старого местного знакомого, способного о чем-то рассказать или выполнить простое поручение.
- know_history | Знание (история) — Теоретические знания о прошлом, различных сценариях, паттернах вроде "паттерна трех", умение находить аналогии и проецировать опыт на текущую ситуацию.
- know_culture (param) | Знание (культура) (х) — На самом деле это целое дерево навыков, так как для каждого региона нужно свое знание культуры. Наличие знакомых в данной культуре, умение разбираться в их боевых стилях, поведении, одежде, примечательных личностях вроде политиков, медийных личностей и так далее.
- know_nature | Знание (природа) — Умение разбираться в травах, животных, ландшафтах, погоде и так далее. Опять же, в первую очередь это теоретические познания.
- know_politics | Знание (политика) — Знание этикета, умение подстраиваться под окружение, разбираться в геральдике и находить командира/главное лицо. Включает в себя умение держать лицо, вести себя соответствующе образу, подбирать одежду и так далее.
- know_religion | Знание (религия) — Понимание церквей, Дворов и нежити. Часто используется, когда происходит какая-то непонятная белиберда, явно содержащая в себе сверхъестественное. Не помогает определять, какой двор за что отличает.
- know_war | Знание (бой и война) — Понимание стилей боя, армейской и военной рутины, патрулей, военной разведки. Помогает определить, насколько серьезный противник перед вами.
- know_planes | Знание (другие миры) — Они же "планы". Умение разбираться в пришельцах, контрактах, призывах.
- know_it | Знание (IT) — Теоретические познания в том, как работают информационные технологии. Могут косвенно помочь в том числе и в магических устройствах. Позволяют анализировать работы различных "черных ящиков", а также базовые познания в программировании. Обычным людям доступно редко.
- medicine | Медицина — "Тяжелая" медицина. Необходима для обработки полученных травм, ухода за тяжело раненными и так далее. На сессиях применяется редко, обычно работает как "знание", отражающее теоретические познания, либо между сессиями и в пост-обработке.

#### МУДРОСТЬ (WIS)
- first_aid | Первая помощь — Полевая медицина. Экстренно остановить кровотечение союзнику, помочь с ядом или переломом, а также уход за товарищами на отдыхе. Помогает определить характер ран или смерти. С серьезными травмами не помогает.
- perception | Восприятие — Навыки и психология, позволяющие определить, что что-то не так, найти прячущегося человека или кого-то, кто ведет себя подозрительно.
- empathy | Эмпатия — Умение понять, что тебе врут. Сбор информации. Также пригодится для общение с существами, общающихся эмоциями или телепатией, например, с феями.
- survival | Выживание — Полевой навык. Умение найти себе еду, укрытие, определить погоду, очистить воду и так далее.
- self_hypnosis | Самогипноз — Подавление ментальных эффектов, стресса, самообман. Может пригодиться для восстановления баланса.

#### ХАРИЗМА (CHA)
- bluff | Блеф — Умение врать, обманывать и выкручиваться. Бросается только если вас подозревают - если вам достаточно доверяют, необходимости в броске нет. О необходимости броска сообщает мастер.
- intimidate | Запугивание — Умение выдавать себя за кого-то больше, чем ты есть. Умение внушать ужас, убеждать с позиции силы и допытываться информации у враждебно настроенных к вам людям.
- diplomacy | Дипломатия — Базовая "болтология". Умение договариваться, убеждать, торговаться и обещать. Бесполезна, если с вами никто не хочет разговаривать. Не является палочкой-выручалочкой, а просто внушает симпатию.
- disguise | Маскировка — Камуфляж. Умение выдавать себя за кого-то другого или просто скрыть характерные черты. Что-то вроде "социальной скрытности" - не когда нужно проскочить, а когда нужно пройти у всех на виду.
- animal_handling | Обращение с животными — Обращение с животными, верховая езда, эмпатия для диких существ, тренировки существ.
- acting (param) | Актерское мастерство (х) — Дерево навыков. Умение играть на музыкальных инструментах, вести себя определенным образом.
- weapon_tricks | Оружейные трюки — Разновидность актерского мастерства для использования с оружием и магией. Эффектный бой позволяет обнадежить союзников и напугать противников. Кроме того, позволяет разыгрывать сцены для наблюдателей, например, пронзить оппонента в не жизненно важную точку, оставив его в живых, и так далее.
- magic_devices | Магические устройства — Умение перенастраивать магические устройства без активной защиты либо изменять их свойства. Часто пригождаются при определении лута.

## File: stats.md

### Stat damage [OWNER]

- Ability scores can take damage: shown "current/max", e.g. Str 17/18 after a ghost drains 1 (was 18).
- Damage to a stat lowers the CURRENT value only; max stays. It can be restored (short rest: 1 BP restores 1 point, see rest.md).
- Some curses and injuries deal PERMANENT stat damage: they lower the MAX AND the CURRENT value by the same amount
  [OWNER, corrected] (e.g. Con max -1 and current -1). This is what makes them a
  permanent injury (injuries.md): not healed by normal means, narrative removal only.
- Derived values (HP, balance, saves, skills) use the CURRENT stat value.
- Tests: Str 18/18, drain 1 -> 17/18; short rest 1 BP -> 18/18; permanent damage 1 on 18/18 -> 17/17;
  Str 18 with damage 3 (15/18), permanent damage 1 -> 14/17 [OWNER].

#### Stats line colours [OWNER 2026-12-14, package 63, Q443 closed: "keep as built"]
- The stats line of the identity block («Сил 11, Лов 10 ...»): the RACE part counts as the base (Рагмал Хар 13 - 2 =
  11 and Вын 9 + 2 = 11 in the normal colour); red = damage, drain or a negative non-race bonus; green = only positive
  non-race bonuses. The tab «Характеристики» shows the race in its own column.

#### Ability damage lowers the balance [OWNER 2026-12-10, package 61]
- The old document "Баланс": "Получение урона по характеристикам снижает баланс - на удвоенное число потерянных
  характеристик для ability damage и на утроенное для ability drain."
- Ability damage (the field "damage": the current value only) lowers the CURRENT balance by 2 x the points lost;
  ability drain = the PERMANENT damage of this file (the field "permanent": max and current) lowers it by 3 x
  (constants balance.per_ability_damage 2, balance.per_ability_drain 3). Only a rise counts: restoring the points
  gives no balance back. (Package 61 floored the balance at 0 with no pain / OT: REPLACED by the owner line below.)
- [OWNER 2026-12-14, package 63, Q440 changed] "истощение и урон наносит боль и ОТ". The balance loss of ability
  damage / drain works like a hit on the balance (resources.md "Balance"): the balance floors at 0, the part that
  would take it below 0 becomes OT and gives +1 pain; HP are not touched. One ability damage / drain entry (one
  change of one ability) = one hit: +1 pain once, whatever the points (assumption Q450); the combat balance cap does
  not drop from it (assumption Q450: no rule names the cap here). The drain = "permanent" mapping stays (Q440 (a),
  confirmed by the owner: "keep as built"). Where: the sheet editor (command edit_ability), the only place where the window
  records ability damage; the journal line names the balance lost.
- Tests: balance 10, damage 1 -> 8 (-2); drain 1 -> 7 (-3); damage 2 + drain 1 at once -> 3; damage 3 -> 1
  (restore) -> balance unchanged. Package 63: balance 5, Str damage 1 -> 3, no pain; balance 3, damage 2 (needs 4)
  -> 0, OT 1, pain +1; balance 2, drain 1 (needs 3) -> 0, OT 1, pain +1; balance 1, damage 1 -> 0, OT 1, pain +1.

## File: training.md

### Training, modes, purchases [OWNER]

Old beta had no real edit or training mode: just an "add X" button. The new app has three modes.

#### Modes
- Play: normal use.
- Training: spend training points to buy things (feats, race/class abilities, skills, etc.). Needs resources.
- Edit: change anything with NO resources, up to HARD caps (e.g. HP not above level * max hit die value). Counts as fixing mistakes.
  New abilities/spells added in edit mode are treated as obtained at creation or similar.
- Each ability/feat/item stores its SOURCE (race, class, training, loot, quirk, template...) and separately the COST paid
  (editable, e.g. to change what a feat cost).
- Rule: only source = training spends training points. Other sources (race, class, loot, quirk) never spend them
  (old code wrongly spends for any source). Race and class abilities and feats can ALSO be bought with training.
- Price is editable on any purchase except feats (feat price is entered by its author, default 200 [beta behavior]).
- Feat "Finesse training" (finesse_training): 200 [OWNER confirmed].
- Feats with effects [OWNER, package 11 D; closes Q68]: a feat has an effects list with the same structure as statuses
  (buffs.md), permanent while the feat is owned: bonuses to parameters, skills, attacks, damage, speed, any part of the
  sheet; values may be a stat modifier (buffs.md "Value from a stat modifier"). Removing the feat removes its effects
  (command remove_feat; no training refund: the rules give none). A feat may hold granted_maneuvers (a list of
  maneuver ids, used from package 12). Feats have NO toggle modes: "power attack" is a maneuver (package 12) and
  stances already exist. Catalog feats carry their effects and granted_maneuvers to the sheet.
  Tests: feat +1 attack / +2 damage reach the attack view; +Str to Intimidation; +10 ft speed; remove -> gone.

#### Ability score cost
- Score used for pricing = base + RACE bonus. Item and quirk bonuses do NOT raise the price; injuries usually do not lower it.
- Cost of +1 = 150 * max(1, new modifier).
- Example: base 13 + race 2 = 15. 15->16 = 150*3 = 450; 16->17 = 450; 17->18 = 150*4 = 600.
  If a race bonus is lost narratively, the price follows the new score.
- The race bonus = the stored race field AND what the race abilities add (package 82: the price now counts both).

#### Comfort for training [OWNER]
- 1 comfort = 5 + 5 * level training (10, 15, 20 at levels 1, 2, 3). Item and class bonuses change it.

#### Armor / shield grades [OWNER confirmed, package 4]
- Shield: 100 per grade: none -> light -> heavy -> tower.
- Armor: 250 per grade: none -> light -> medium -> heavy.
- Owner text (verbatim):
  "Парирование растет на каждом нечетном уровне на 1."
  "Владение новой категорией доспехов - 250 очков
  Не владеет, 0 парирование -> Легкие, 2 парирование -> Средние, 4 парирование -> Тяжелые, 6 парирование. Парирование растет на 1 каждый нечетный уровень."
  "Владение новой категорией щитов - 100 очков. Тяжелые и ростовые щиты добавляют свой бонус щита к балансу персонажа.
  Легкие -> Тяжелые, рост баланса -> Ростовые, рост баланса, +2 парирование"
- Code reading: parry = armor proficiency parry (0/2/4/6) + 1 per odd level + weapon mastery parry picks.
  [OWNER, Q27] Level 1 does NOT count: growth starts at level 3 (level 1 -> +0, 3 -> +1, 5 -> +2, 7 -> +3).
  Tests: none at level 1 -> parry 0; heavy at level 5 -> 6 + 2 = 8.
- [OWNER, package 5] Parry comes from PROFICIENCY (armor categories 0/2/4/6, the "tower shields" grade +2), not from an
  item in the hand. Tests: level 1, heavy armor + tower shields grade -> 8; level 3 -> 9; without shield proficiency -> 6.
- Shields [OWNER, Q28]: the shield bonus (layer "shield") comes from the shield held in a hand. A shield card has a type:
  light / heavy / tower. Heavy and tower shields ALSO add their shield bonus to the balance max while in a hand
  (in the bag: no). Tests: heavy shield +2 in hand -> balance max +2; in the bag -> +0; light shield -> +0.
- Shield proficiency ranks [OWNER, package 8 D1] (buy_shield_grade, 100 per rank):
  rank 0 (none) = cannot use shields; rank 1 (light) = light shields without penalty; rank 2 (heavy) = heavy shields
  without penalty AND a heavy shield in hand adds its shield bonus to the balance max; rank 3 (tower) = tower shields
  without penalty AND a tower shield in hand adds its shield bonus to the balance max AND parry +2 (from the grade,
  counted once). Light shields never add balance. Below the shield's rank: no balance bonus. Tests: every rank x
  light / heavy / tower.
- Non-proficient armor / shield [OWNER, package 9, closes Q34]: wearing armor or holding a shield with a proficiency
  rank below its type (armor: light 1, medium 2, heavy 3; shield: light 1, heavy 2, tower 3) applies its Str/Dex skill
  penalty (after the masterwork reduction, doubled if broken) ALSO to every attack roll while worn / held. Proficient:
  no attack penalty. An item without a category counts as light [accepted, Q42]. Tests: every rank x type for
  armor (-2) and shields (-3); masterwork -3 -> -2, broken -> -4; the weapon attack gets it too; a shield in the bag
  gives none.

#### Languages [OWNER confirmed]
- First native language free. Further native languages: buy with training or get narratively.
- CHEAP native purchase only while (number of native languages) < Int MODIFIER; otherwise the EXPENSIVE option.
  Int +2: 1 free + 1 cheap = 2 native. Int +3: 1 free + 2 cheap = 3 native. Int +1 or less: only the expensive option.
- Prices [OWNER confirmed, package 4]: cheap 50, expensive 100.
- Non-native language (verbatim): "Выучить язык - 30*число проектов от ближайшего родного."
  Test: 1 project -> 30, 3 projects -> 90. The number of projects is entered at the purchase (no language map yet).
- Native (verbatim): "Сделать язык родным - 50 (если родных меньше Инт). Сверх этого числа - 100." ("Инт" = Int
  MODIFIER, owner confirmed earlier.) Making an already known language native: the command make_language_native (in «Тренировка»).
- Old code compared with the Int SCORE (not the modifier): bug.
- Tests: Int mod 2, natives 1 -> next native 50; natives 2 -> 100. Int mod 3, natives 2 -> 50; natives 3 -> 100. Int mod 1, natives 1 -> 100.

#### Other purchases [OWNER, package 4, verbatim; commands since package 15, see below]
- "Каждый уважающий себя приключенец старается держать себя в форме, оттачивать свое владение оружием, изучать
  подходящие заклинания и подобное. Для этого раз он может обменивать комфорт очки тренировок по курсу (ЛВЛ+1)*5."
  ((level+1)*5 = 5 + 5*level, same as "Comfort for training" above.)
- "Новый прием боя - 250 очков (Вы разрабатываете прием для оружия, которым владеете. Прием на 0-3 уровней сложнее,
  чем выбранный прием в ветке данного оружия. Вы можете выбирать в качестве стартового приема стандартные, вроде
  "базовая атака", "захват", "двойная атака". Минимальный уровень равен требуемому уровню владения оружием. Суть приема
  определяет мастер, и обычно она связана с прошлым приемом в "ветке")."
- "Новая черта или изменение классовых способностей - 200+ очков, по договоренности с ДМом. Вы можете придумывать
  бонусы самостоятельно."
- "Квалификация с предметом - 50*N, где N - указанное в предмете число (требуется для специфических предметов, чтобы
  раскрыть их более потенциал)."
- "Получить +1 реакцию - 200*новое число реакций." Test: 1 reaction -> 2nd costs 400.
- [OWNER, package 8] Command buy_hp: +1 hit-die HP for 50, up to die * level (progression.md "Max HP").
- "Увеличение макс хитов на 1 - 50 очков. Увеличивать макс хиты можно до капа, который можно было получить естественным
  образом (классовый КХП*уровень + ВЫН*уровень)." (КХП = class hit die, ВЫН = Con modifier.)
- "Новое заклинание - 20 + 10*круг^2. Классы с книгой или возможностью изучить заклинание от учителя или из свитка
  получают скидку в 2 раза." Test: circle 2 -> 60, with a book 30.
- "Повысить курс трансформация внимания на 1 - 200 (имеется в виду трансформация внимания в ОВ и пр., складывается с
  бонусом от характеристики)."

#### Base points [OWNER, Q22]
- One base point costs 100 training. Max base points = 10 * level (start 5).

#### Seeds, quirks, stories
- Seed ("new seed" (1), price 200): adds a seed entry to the Quirks tab (a separate tab, plain list).
- Sprout seed: narratively obtain a quirk. Price (verbatim): "Получить зерно - 200." "Прорастить зерно - 200."
- Stories are NOT listed separately in the sheet; a story is part of a quirk. Quirk fields: Seedling, Court, Focus, Story name.
- A quest, if any, is entered by hand.

#### Qualification
- Always tied to a specific item; does not work for other items. 50 training per level. The levels unlock the item's
  qualification abilities (gear.md "Qualification", package 43 decision 3).

#### Professionalism [OWNER confirmed]
- A separate number (professionalism level), bought with training (old code: 300 for the feature).
- Owner text (verbatim, package 4): "Профессионализм - 300 очков. Вы получаете специализированными 1/2/3/4 навыков из
  списка Вашего класса (для классов с 2+, 4+, 6+, 8+ скп). Если у класса прописана иной "профессионализм", то опция в
  классе заменяет данную опцию."
  [OWNER, Q29] This 300-point option applies only IF THE CLASS HAS NO PROFESSIONALISM OF ITS OWN.
  The "professionalism level" number above is a placeholder for classes without their own professionalism:
  do NOT develop it further (no new code for it).
- Cannot exceed character level. [OWNER package 45, closes Q105] Professionalism can be bought at most <character
  level> times (Character.professionalism counts the purchases). Tests: level 3 -> 3 purchases, the 4th refused.
  [OWNER package 49] A class with ITS OWN professionalism buys it BY NUMBER ("Я поэтому и говорил тебе нарезать все
  способности"): the pack "Профессионализм <Класс> N" (Buy 300, the count +1, the abilities of number N; Add free in
  the editor mode); "Warnings, never blocks: N is not count + 1, or the count would exceed the level"; the Training
  tab purchase is the same code path as Buy of the next number. The refusal at the level stays only for the 300
  option of a class without its own professionalism. RULES/classes.md "Owner decisions ... package 49".
- Class abilities (ONLY class abilities) may reference professionalism level instead of character level.
- Professionalism may also be a REQUIREMENT for activating items.
- Example: a wizard gets Mage Tower: gives professionalism x2 slots, spendable on narrative bonuses; effectively base bonuses.

#### Attention course (spend 1 attention; Str/Dex/Con/Int/Wis/Cha = modifiers, never below 2 when converted into something useful)
Mechanical options:
1. Raise injury healing rating by Str (min 2) [already implemented, see injuries.md].
2. Get training as if spending comfort equal to Dex/2 (min 1, rounded to tenths; Dex 3 -> 1.5 comfort).
   Lives next to "spend comfort for training".
3. Get Con (min 2) time points (OV); or double that, but then spend them only on professions, closing drives or lenses.
   OV = time points, a NARRATIVE resource. Unspent OV burn at "end of cycle" (the new cycle starts).
4. Get 0.2 * Int (min 0.4) base points. Fractions are kept (never lost). Example: 5 attention at minimum = 5 * 0.4 = 2.0 = +2 max base slots. Max base = 10*level, start 5, or buy slots with training.
Narrative options (entered by hand when relevant):
1. Get Wis (min 1) quests from courts until the next long rest.
2. Story power options: IGNORE for now (owner).
- THE COURSE IS SEPARATE FOR EVERY EXCHANGE [OWNER 2026-12-24, package 87A: "the exchange (course) improves each stat
  separately (the option)"; closes Q102 and Q578]. Six exchanges: OT off (Str), healing rating (Str), training (Dex),
  time points (Con), base points (Int), court quests (Wis). Buying asks which one: +1 to that one only, 200 training
  each time, again as often as wanted. 1 attention = max(least, ability) + the course of THIS exchange (training and base
  points: the course is added to the ability before the factor and the least). Character.attention_courses.
  Courses bought before 87A (Character.attention_course) were common: they go on counting for every exchange until the
  player shares them out ("Raspredelit'": free, one undo each); no number of an old character changes by itself.
  Tests: a course on OT, Str +3: OT -4, healing rating +3, time points (Con 0) still 2.
- Resources implied: time points (OV, narrative, burn at end of cycle), base points as fractions. Professionalism level: see above.

#### Package 16 additions [OWNER, package 16 G2, G4, G5, A10]
- Comfort for training: the rate is (level + 1) * 5 + effects "comfort_rate_bonus" (closes Q107). Test: level 1, +3,
  2 comfort -> 26.
- New spell price: 20 + 10 * circle^2; a spellbook class (or a teacher / scroll) pays half, rounded down; THEN effects
  "spell_price_discount" subtract X (the old code's class spell_discount_extra); never below 1. Tests: circle 2 -> 60,
  book 30, book and discount 5 -> 25; circle 0 with a book (10) and discount 15 -> 1. (Taken over from the deleted
  legacy draft training_costs_draft.md, package 16 A10; every other number of that draft was already here or in
  skills.md / weapons.md / progression.md.)
- Attention option 2: attention_to_training(n): per attention, training as if spending comfort = (Dex mod + attention
  course) / 2, min 1, tenths; training = floor(comfort * comfort rate) (Q114). Dex 16 -> 1.5 * 10 = 15.
- Attention option 4: attention_to_base_points(n): per attention max(0.4, 0.2 * (Int mod + attention course)) base
  points, kept in tenths (Character.base_points_tenths, never lost); every whole point is +1 base slot. 5 attention at
  the minimum -> 2.0 -> base slots 5 -> 7. (Closes Q110.)

#### Purchase and progression commands [package 15]
Mechanism: ARCH/mechanisms.md#training-purchases.
Every command validates, spends training (a non-training source spends nothing), refuses with a reason, is journaled,
and never refunds. Prices are the constants of wp/core/training.py (data, not scattered literals).
- level_up(hp_roll): needs and spends 1000 experience (progression.md "Level up", package 33), level +1, training
  +100 * the NEW level, the hit-die roll of the new level (at most the die, a roll below 1 counts 1; set_hp_roll edits
  it later). Refused above the die and below 1000 experience. RULES give no level cap (Q103). The
  current HP are not raised (Q111).
- exchange_comfort(n): n comfort -> n * (level + 1) * 5 training. Refused above the comfort the character has. The rate
  bonus: "Package 16 additions" (comfort_rate_bonus; the package 15 note is archived).
- buy_attention_course(exchange): +1 for 200 to ONE exchange; share_attention_course(exchange, n): courses bought before
  package 87A, free ("Attention course").
- buy_reaction: 200 * the new number of reactions (1 -> 2 costs 400, 2 -> 3 costs 600). Character.reactions starts at 1.
- buy_seed(name): 200, a new seed (id from the name); sprout_seed(seed_id): 200, refused twice (the quirk itself is
  narrative).
- make_language_native(lid): first native free, 50 while natives < Int mod, else 100; refused when already native.
- promote_skill(name, to_tier): normal -> advanced 40 + 20 * other advanced or specialized; advanced -> specialized
  200 + 50 * other specialized; normal -> specialized pays both; refused for the same or a lower tier (skills.md).
- buy_professionalism(skills, class_skill_points): 300; class skill points 2+ / 4+ / 6+ / 8+ -> exactly 1 / 2 / 3 / 4
  chosen skills become specialized; refused below 2 points, for a wrong number of skills, for an already specialized
  skill, and above <character level> purchases (owner package 45, Q105). With a class both are checked
  (package 25 B, Q104 closed; the package 15 note is archived).
- learn_spell(name, circle, discount): 20 + 10 * circle^2, half with discount (a class with a book, or learning from a
  teacher or a scroll); circle 0..9. A minimal spell record (id, name, circle, source, cost, upgrades).
  [OWNER 2026-12-08, package 51, Q377] "Клем получает в свою книгу ОДНО заклинание макс. круга за то, что взял себе
  профессионализм. Оно ничего не стоило (300 за профессионализм уплачено)." learn_spell(source="professionalism"):
  cost 0, one spell per professionalism purchase; with none left the spell is still learned with the warning
  "no professionalism spell left" (warn, never block). The max circle is not checked (Q366). The book discount
  50 % was not answered: the price stays (Q377 note in ARCH/decision_log.md).
- buy_spell_upgrade(spid, name, metamagic): 25 * (1 + circle^2) per upgrade; three slots per spell; an upgrade takes 1
  slot, the second identical one 2 (each further identical one 1 more: Q106); a metamagic takes slots = its circles;
  refused when the slots do not fit.
- buy_combat_basics(wid): 50 / 100 / 150 for scale 1 / 2 / 3, once per node, refused for Basic/simple (weapons.md).
- buy_maneuver(name, ...): 250, an entry in the maneuver list (edit its tags and numbers with edit_maneuver). Its
  `source` parameter is the purchase source, so the maneuver's own source label is set with edit_maneuver (Q112).
- buy_item_qualification(iid, to_level): 50 per level, tied to the item, up to its top level (N = Item.qualification_n or
  the highest qualification ability level); to_level 0 = the top at once (50 * N from 0, as in package 15); refused
  without a qualification, above the top and at or below the level bought (package 43 P4; what the levels unlock:
  gear.md "Qualification"). The package 15 / 25 text: ARCH/rules_archive.md.
- Tests: package 15 (test_pkg15.py), every price with the numbers above; package 43 (test_pkg43d.py) per level.

#### Catalog trainings [OWNER, package 37, decision 2]
Mechanism: ARCH/mechanisms.md#training-purchases.
- New kinds of training are catalog entries (kind trainings): name, module, price per unit in training points (a
  number or a formula), repeatable, limit (optional), the effect of one unit (N units = N times, one source row), and
  what unlocks it (an ability, a race, a quirk, an item tag, or nothing = everyone).
- The Training tab lists the built-in trainings and the catalog ones the character can use; locked ones only with
  "show locked", with the reason. Buying spends training points; no refund. First user: Ragmal mana, 200 per unit:
  3 units = 600 training, mana +3.
- Level offsets: a source may count the character one level higher for the comfort exchange or for Attention only
  (const:training.comfort_exchange_level_offset, const:attention.level_offset). Lomit Adaptation: at level 2 the
  exchange gives 5 + 5 x 3 = 20 instead of 15; Attention 1 + 3 / 3 = 2 instead of 1.

#### Every purchase in the catalog [OWNER, package 55 Part 2 (GP07, Q356)]
- Every purchase of this file is ALSO a catalog training (wp/catalog/data/trainings/core.json, module core, 23
  entries: ability +1, skill rank / advanced / specialized, +1 max HP, base point, +1 reaction, attention course,
  weapon / shield / armor grade, language (and native, make native), seed, sprout, combat maneuver, new spell, spell
  upgrade, professionalism, comfort exchange, item qualification). The Training tab search finds them; Buy runs THE
  SAME purchase command as the purchase window (DESIGN.md 7: one code path), so the price formula, the source (D-SRC:
  the purchase's own source row, "тренировка") and the refusals are the rules above, unchanged. An entry with inputs
  (which stat, which skill, which item ...) opens the purchase window of its command; the price column shows the price
  of the command (dry run) or, when it needs the inputs, the rule text ("200 × новое число реакций").
- Not a catalog training: "Новая черта или изменение классовых способностей - 200+ очков, по договоренности с ДМом" (no
  command pays for an own ability; the price is agreed with the master) - assumption Q399.
- The special feat "Грамотность" (package 55 Part 3, owner): a catalog FEAT (feats/core.json gramotnost), price 100,
  gives literacy. Klementin's literacy is this feat (his file rebuilt; paid once, 100).
- Qualification (package 55, Q385 closed): the item field is the qualification LEVEL that THIS item needs (form field
  "Квалификация (нужный уровень)"); the levels are bought for THIS item, 50 per level (level 1 = 50, level 3 = 150);
  the Inventory row button "Квалификация +1" and the item hover show the bought level, the need and the next price.
  The package 52 named qualification and its sample entry "Квалификация (образец)" are gone.

#### The tab "Training" and the tab "Downtime" [OWNER 2026-12-24, package 86]
- "Training" holds only what is bought for training, ONE table: what, choice, price NOW, have, limit, "Buy"; a row
  that cannot be bought is grey with the reason. Catalog trainings of a command are that row. Of the exchanges only those
  that give training stand here (comfort, attention by Dex).
- "Downtime" [OWNER 2026-12-24, package 87A: "there is no clear button, only some counter instead of it"]: every exchange
  is one row with one clear button, a press = exactly 1 attention or 1 comfort, one undo each; the button says what it
  gives ("1 attention -> OT -4"), the words under it where the number comes from ("3 Str + 1 course", "2 least (Str
  +1)"); each attention row has its small "Improve the course (200)". What cannot be done is grey, the reason in the
  row. Then the end of a cycle and of a mission. The same actions also stand in "Injuries" (OT, healing rating)
  and "Base" (base points). One list: wp/app/data/downtime.json; no rule of its own.
- Con, "twice as many, only for craft, drives and lenses": a counter of its own ("craft OV"), burns with the cycle
  (Q577). Wis: max(1, Wis) + the course of quests from courts per attention; only the attention is spent and a line
  is written into the log (package 87A: the course of the quests).
#### The tree of the feats [OWNER 2026-12-28, queue task 60]
- 156 feats of the owner in 13 branches (`feats/core.json`, the tree `feats_tree_catalog.json`, 12 ways `feats_paths_catalog.json`). ALL of
  them are always seen; those with fewer needs stand higher. A need never forbids.
- PRICE = 200 + 50 (constant training.feat_need_cost) for each need that is NOT met; the GM changes it by hand (`own_price`).
  Tests: Power Attack (Str 13, BAB 1): Str 10, BAB 0 -> 300; Str 13 -> 250; both -> 200. A feat out of the tree keeps its price.
- A need in words: `rules_data/feat_needs.json` says what it means for the sheet («Опытный» = some weapon group of level 4); what the
  program cannot know is shown with "?" and is not in the price (Q716).
- Power Attack: a switch of the melee attacks: -1 to hit and to the combat maneuvers; damage +2, both hands +3, a light weapon or the other
  hand +1; each step at BAB 4, 8, 12, 16, 20 the same again. Tests: BAB 4: -2 / +4 (+6, +2); BAB 20: -6 / +12. Deadly Aim: the
  same -1 / +2 for ranged and thrown. Combat Expertise is a real stance: AC +1 (dodge), melee and maneuvers -1, the same steps.
- «Крепкий дух»: the own pain counts 1 less, at least 0; it may be taken again, each time 1 more. Combat Reflexes: +1 reaction.
- 44 feats have a button as data: a technique (`maneuvers`), a button (`actives`), a switch (`statuses`), a reroll. Tests:
  model/test_p98f_feats, ui/test_p98f_tree.

#### Feats that count [OWNER 2026-12-29, queue task 65]
The mechanisms: `wp/model/feat_marks.py`, the data: `feats/core.json`. Tests: model/test_p98g_feats, ui/test_p98g_ui.
- Two-Weapon Fighting II, III: a second and a third strike of the other hand in the double attack, at -5 and -10 (the step of the
  series), with the penalty of the pair. Only with the first attack of the round (Q721). Double Slice: the other hand has the whole Str.
  Tests: BAB 6, Str 18, a light second weapon: 8 / 8 / 3 / -2; damage 4 and 2, with Double Slice 4 and 4.
- Shield Focus I, II: +1 each to the bonus of the shield itself, only with a shield in the hand, not to the balance. Shield
  Specialization I: a kind is chosen (buckler, light, heavy, tower); its base + the focus go into the CMD, not the enchantment.
  Tests: heavy +2 with both: AC +2, CMD +4. A buckler is known by its name (constant shield.buckler_names).
- Fatal Strike I, II, III: a technique, 2 actions, no penalty of the series: the base dice of the weapon once / twice / three times
  more; they follow the size. Devastating Strike: +2 damage for each time, II: +2 to the confirmation for each time.
  Tests: 1d8: 1d8+1d8, 1d8+2d8, 1d8+3d8; large 2d6+2d6; III: +6 and +6.
- The confirmation of a crit = the hint of the multiplier (+0 / +4 / +8) + the effects "crit" + the switches with `confirm`. Critical
  Focus +4 (circumstance); the hating crit +4 while its tick is on. A crit never changes the damage.
- Improved Critical: a weapon group is chosen, its base range doubles (19-20 -> 17-20, 20 -> 19-20), once: not with keen beside it.
- «Как на собаке»: half of the Con modifier, at least 1, more at a short rest and at every healing of the hero (the heal button, a potion).
- «Крепкий орешек»: below 0 HP dying takes no HP and stabilized needs no roll; the 1 HP of a standard action is a reminder (Q722).
- Defensive Combat Training: the CMD has the level in the place of BAB; II: +4 CMD (Q719 answered: CMD).
- Spirited Charge: x2, with a lance x3; a lance is known by its name, the catalogs have none (Q723).
- Deadly Aim: switching it on in a fight costs 1 action.
- Improved Shield Bash: a blow with the shield does not take its AC away. Test: a heavy shield loses 2 without the feat, 0 with it.

## File: crafting.md

### Recipes and crafting [OWNER]

#### Recipe (new entity, tab "Recipes/Crafting")
- Name, linked SKILL (which skill is used, its bonus), cost in OV (time points), money and/or resources.
- A recipe can create: narrative bonuses, buffs (consumables), items, or something for the base.
- Rolls are made OUTSIDE the app. The app only records a crafting attempt: player taps the recipe (spends OV, money, resources);
  optional button "-4 DC for OV": each extra 1 OV gives cumulative -4 to the DC.
- OV also pay for the narrative side. Unspent OV burn at "end of cycle" (also the start of a new one).

#### Unusual items (first six categories only)
Categories of items: Weapons, Armor and Shields, Slotted items, Extra equipment, Knowledge, Consumables (+ others, see doll.md).
- Needs a feature blueprint and an unusual material of level X (ilvl) and a craft check DC 15 + X.
- Without unusual material: DC rises to 15 + 3X.
- Example: X = 2: DC 17 with material, 21 without. With 2 extra OV spent: 17 - 8 = 9 (cumulative -4 per OV).

#### Item level
- Every item has ILVL (item level), recorded and used (e.g. material ilvl X above).

## File: doll.md

### Character doll (slots) [OWNER]
Owner's slot list (22): Hands, Armor/clothes, Belt, Body, Chest, Eyes, Hands (gloves), Head, Neck, Fingers, Back, Shoulders, Legs, Feet,
Belt pouch (unload), Combat companion/squire, Pet/familiar, Modifier, Craft tools, Camp tools, Magic components, Worship item.

Each slot holds ONE item that gives a bonus; items can be swapped for the situation.
- Hands (2 hands total): weapon, shield, voodoo dolls, staves, combat tools, other items. Used in combat, gives parry and light.
  Items needing more than 2 hands cannot be equipped together.
- Armor (or clothes).
- Slotted gear: Belt (belts, straps), Body (robe, vestment), Chest (shirt, vest), Eyes (lenses, glasses), Hands (gloves, shackles),
  Head (helm, hat, hood), Neck (necklace, collar, brooch), Fingers (ring, hidden claw), Back (bag, quiver),
  Shoulders (cloak, pauldrons), Legs (trousers, scabbard), Feet (boots, shoes).
- Belt pouch / unload (consumables): base 10 L slots (gear.md).
- Combat companion / squire (squire, mount, combat pet). Pet / familiar (parrot, rat).
- Modifier (earrings, amulets).
- Craft tools (smithing etc.). Camp tools (tents, dishes).
- Magic components. Worship item (holy symbol etc.).
- Item level ILVL is stored on every item.

- [OWNER, package 16 E] The slot list is data (wp/catalog/data/doll_slots.json; ids hands, armor, belt, body, chest,
  eyes, gloves, head, neck, fingers, back, shoulders, legs, feet, belt_pouch, companion, pet, modifier, craft_tools,
  camp_tools, magic_components, worship_item). Item.slot names its slot. equip_item into an occupied slot is refused
  (reason slot_occupied); equip_item(swap=True) takes the other item off (it stays in the bag). The hands slot is
  equip_hands (2 hands). [OWNER, package 70] An item without a slot is an ordinary
  thing of the bag and cannot be worn (items_tabs.md). Bonuses count only while
  worn / held.
- [OWNER, package 24 A, C] The two hands are two positions, left and right. equip_hands takes an optional side
  (default: a shield goes to the left hand, another item to the first free hand: right, then left); a two-handed
  item takes both. move_hand_item moves an item to the other hand (a taken hand is refused; swap=True swaps).
  A file without stored sides gets them by the order of the held items when read. The main hand of an attack record
  is the right hand by default (set_main_hand); a weapon in the other hand is the off hand.
- [package 24 C] Doll layout = data of the layout profile (coordinates relative to the body picture; SAMPLE values):
  views "basic" (only the two hands) and "body" (every slot on a human figure). Commands equip_to_slot, unequip_slot,
  swap_slots; an item fits only its own slot (Item.slot).

## File: races.md

### Races [OWNER, package 36]

Source texts of the owner: Wp_claude/RACES_SOURCE.md (12 races of two game modules). Nothing about a race, class,
weapon group or module is written in code: a race is catalog data (since package 40 a ready pack of race abilities; the kind races is retired: ARCH/rules_archive.md), every entry names its module.

#### What a race stores [OWNER, decision 1]
- Only what affects the character: name, stat changes, HP, speed, abilities (name, text, effects, price, charges,
  triggers), languages, type tags. NO general description.
- A feat "whose prerequisites you meet" is plain text on the ability; prerequisites are never checked (decision 2).
- Narrative abilities with no mechanics are text only (decision 5), e.g. "does not lower morale from crits and pain".

#### Taking and changing a race [OWNER, decision 15]
- Taking a race copies its entries into the character, each with the source "race:<id>". Stat changes and HP are
  EFFECTS of the race, never edits of base values.
- Changing a race: retired in package 40 (decision 4; the old text in ARCH/rules_archive.md); see "Package 40".
- A catalog change never changes the copies already taken.

#### Paid traits and chains [OWNER, decision 9]
- A paid race trait (fly for 600 training, then good flight for 300; swim; a drawback buy-out) is an ordinary ability
  of the race with a price in training, taken by the normal purchase. A chain = two abilities, the second needs the
  first. Training spent is never refunded automatically (the owner adds training by hand in the editor if needed).
- Mordon histories (6 types by d20) are six separate abilities; the player takes the one the roll gave; the d20 table
  is in the hint text. The program never rolls (decision 11).

#### Languages [OWNER, decision 16]
- A race gives known languages: the first is the native one (free), the others are known, not native
  (training.md "Languages").

#### Movement [OWNER, decision 10]
- The speed cell shows the land speed; the other modes (fly with a quality text, swim, climb) come from abilities /
  effects (move:<mode>, feet) and are listed on hover. Feet only.

#### Combat pressure [OWNER, decision 4]
- Combat pressure IS the morale scale -10..+10 of the core.

#### Tests
- Every race of RACES_SOURCE.md: a character with the race, hand numbers of the stats, HP at level 1, speed and two or
  three key effects (tests/model/test_races36.py).

#### Package 37 [OWNER, decisions 2-6]
- Narrative abilities (resurrect, prophecy, possession ...) are only text on the ability.
- Copying (White maiden) and Universality (humans) are abilities WITHOUT effects: the player takes any feat / racial
  ability from the catalog as usual and links it to them with "held by".
- BP spent by an ability with "restore only by the long rest" (Ankalian Adrenaline) stay missing after a short rest.
- Ragmal mana training is a catalog training (see training.md).
- Package 37 P2 (the 12 races done properly):
  - A charged racial status (Dance with blades, Shadow of Santerra, Eradication of filth) follows its race ability:
    Dance comes back at every combat start, Shadow and Eradication after the long rest. Test: Dance 1 -> 0 -> 1 at
    the next combat; Shadow 2 -> 1, the short rest keeps 1, the long rest -> 2.
  - Heavy swing (Ragmal): 2 temporary HP; Dragon tail (Rahim): -2 AC (the tail itself: combat.md "Natural attacks"). [OWNER
    package 44, decision 2, closes Q286] Both last "until the start of his next turn": the player removes the status
    by hand (its Off button) at the start of his next turn; if he forgets, it ends by itself after the SECOND zero
    initiative (duration 2 ticks); it does not stack with itself; used again while active, the duration is 2 again
    (data: full_ticks 2 + the status flag refresh_on_reuse). Tests: on -> 2 temp HP; one tick -> still on; two -> gone;
    a second use while active -> still 2 temp HP (not 4).
  - Hunt for incarnations (Ragmal): every use costs 4 mana and adds +1 fire or acid damage (cumulative) until the end
    of combat. Test: mana 9 -> 5 -> 1, damage +1 then +2, 0 after the combat. One press pays and adds (package 90; it was
    two buttons, and the button of the statuses was free).
  - Mordon type 5: -4 on the first five attacks of each combat = 5 charges of the history, one spent per attack,
    refilled at the combat start; the buy-out removes the -4. Type 2: no wound penalty = no pain penalty.
  - Lomit Adaptation: one level higher for the comfort exchange and Attention (level 2: 20 instead of 15, Attention 2).
  - Ulstanger Rage: +1 damage per pain on melee attacks only. Northerner: see "Package 38" (the package 37
    placeholder note is in ARCH/rules_archive.md).
  - Races with "two city languages": the text "choose two languages of the region" (added by hand).

#### Package 38 [OWNER, decisions 1-6]
- Mordon type 2 Wall of Bones: "no wound penalty" = no penalty from pain (pain and OT still accrue). It gets the feat
  Toughness for free, held by the ability. Drawbacks, bought out for 300 training: -4 CMD; bleeding hits x2 (NOT
  computed: the player sets the bleeding; the program shows the reminder "bleeding x2" while a bleeding status is
  active). [OWNER 2026-12-23] Wall of Bones does NOT change the comfort per fight (that drawback is only Banner of
  Blood). Tests: |morale| 5 -> comfort 4.
- Ulstanger Northerner: takes the real feats Endurance and Toughness (catalog.md "Feats") and links them (held by).
- Mordon type 5: the reroll once per long rest is its own charge (1, refilled by the long rest), separate from the
  -4 counter of 5 charges (buffs.md "Rerolls").

#### Package 39 [OWNER, decision 7]
- [OWNER 2026-12-23] ONLY Mordon type 3 Banner of Blood: comfort per fight 1 less and at most 3 (two const effects);
  its buy-out (400 training) gives the normal comfort per fight back. Tests: |morale| 2 -> 0, 5 -> 3; bought out
  2 -> 1, 5 -> 4.

#### Package 39 [OWNER, decision 4]
- Every race ability is its own catalog entry (type "race abilities", file race_abilities/<module>.json of the same
  source as its race; field race = the race id, shown in the catalog list). The race entry lists its abilities by
  reference. No number or text of an ability changed in the move (77 abilities: Ranniag 65, Godbound 12).
- The player takes only the abilities he wants from the catalog (e.g. only Mordon type 5) or a whole race pack
  ("Package 40"); abilities of another race may be taken too (Copying / Universality). A taken ability has the
  source race:<its race>. (The package 39 text on taking / changing the whole race: ARCH/rules_archive.md.)
- Old saved characters load unchanged: a taken race keeps its snapshot with the abilities as they were.

#### Package 40 [OWNER, decisions 1, 2]
- The catalog holds SINGLE abilities only. The base of a race is split into ability entries, one per base part the
  race data holds, named "<race>: <part>" (stats, HP, other race effects such as Ragmal mana, speed, languages with
  the race text, type tags), field race = the race id, in the race abilities file of the same source. A race entry is
  only its name and the list of its abilities (moved once by Wp_claude/tools/split_race_bases.py; no number changed).
- Every ability carries everything it needs: taken alone it brings its own statuses, charges / usage, pools,
  rerolls, quirks, languages, speed and granted feats (Dance with blades: its status, refilled at every combat start;
  Dynamo: the static pool; Principledness: the maiden principle quirk). A record whose id the character already has
  is not added twice. Taking every ability a race gave before gives exactly the old totals.
- [decisions 3, 4] The race is a free NAME the player writes (the Race tab: the name field, journal, undo); there is
  no race list to choose from and no take / change race. The Race tab lists the race abilities the character has,
  grouped by their source race:<id>. Every shipped race is a READY PACK (catalog.md "Ready packs") of the abilities
  the race gave when taken (the base parts and the free abilities); taking a race pack sets the race name to the
  pack name. Priced traits, buy-outs and the Mordon histories stay single entries. Renaming the race keeps every
  ability. A character saved before loads with its race as its race name and its abilities and numbers unchanged.

## File: modules.md

### Modules: the rule sets (catalog tab "Механики") [OWNER, package 47, 2026-12-07]
Mechanism: ARCH/mechanisms.md#rule-sets.

#### The tab and the choice [OWNER]
- A catalog tab "Механики" (kind mechanics). Entries: Классик, Годбаунд, Ранниаг. Taking one (Add) switches the
  character's rule set. Exactly one is active; Классик is the default for new and old characters.
- Each entry carries a description text.
- The rule sets are DATA (wp/catalog/data/mechanics.json): each entry lists effects that set declared rule switches
  (wp/rules_data/switches.json, target switch:<id>) and other effect targets (base_slots). A new rule set is a new
  entry where the switches allow it.
- Switching later: editor mode only, with the warning "правила изменятся". NOTHING is converted or deleted. Slots and
  mana are stored separately; the rule set only decides what is shown and what pays. Back to Классик: the slots return
  exactly as they were. Current values are not synced; the player fixes them by hand.
- Built reading (Q353): "later" = after a rule set was taken once; the first choice is free (outside the editor
  mode too); taking the active one again is refused (mechanics_active).

#### Классик [OWNER]
- "Классик это откат работы программы к заводским (классическим, базовым, стартовым) настройкам согласно правилам" =
  every current rule, unchanged (the entry has no effects).

#### Годбаунд [OWNER]
- "дает возможность учить всем классам все заклинания (описание) и запрещает брать слоты в классы".
- Learning any spell is allowed for any class (no class-list limit). Built: switch spell_classes = any; Классик has
  no class-list check either (package 42: the class list of a spell is a label, Q350).
- Slots cannot be taken: the slot purchase set_slots is refused (slots_forbidden); the stored slots are hidden (not
  shown, not paid) and kept (Q349).
- Slot casters use mana and cast by the mage rules (classes_magic.md "Spell cost"): mana cost by the circle table,
  balance = the mana cost, overload X, the mana level limit, the armor mana penalty.
- Example (tests): slot caster, mana 10/10, slots circle 1 2/2, balance 4, circle 1 standard action: Классик -> slot
  1/2, mana 10, balance 4, overload +4; Годбаунд -> mana 9, balance 3, overload +2, slots 2/2 kept and hidden.

#### Ранниаг [OWNER]
- Brand: "добавление Бренда в предмет". In Ранниаг a separate EDITABLE line "Бренд" in the item form and view. "В
  случае перехода в другие механики бренд пишется после имени [название бренда]": in other rule sets the item shows as
  "<name> [<brand>]". The brand is kept, never lost. Example: Меч, brand Бренд -> Классик "Меч [Бренд]".
- "Базовая база растет на 3": +3 base points at the start (effect base_slots +3: base 5 -> 8).
- Gear wear [OWNER 2026-12-23]: an "end of mission" action for everything ON the character (worn / held / carried, not
  at the base). A thing with charges or a quantity loses 1 charge / 1 piece INSTEAD of HP; every other thing loses 1 HP
  (min 0; constants mechanics.wear_hp, mechanics.wear_charges). A counter already at 0 stays 0 and the HP stay too.
  «Удалять, когда закончится» works as after «Использовать». One undo brings everything back.
  Example: armor 10 -> 9, a sword 5 HP -> 4 HP, a sword at 0 stays 0, an item at the base unchanged, a wand 5 HP 3
  charges -> 5 HP 2 charges, potions 3 -> 2 (HP unchanged), a wand with 0 charges unchanged; an item without HP is not
  tracked (Q352).
- Exhaustion: the balance max is shown as "энергия". It does NOT regenerate after combat; a short rest gives +1 (not
  above the natural max); 1 BP restores it to max (constants mechanics.energy_short_rest, mechanics.energy_bp_cost).
  Built reading (Q351): the combat hits that lower the balance max (the homerule cap) stay lost after the combat.
  Owner (package 48, Q351): "Длинный полностью регенит все": the long rest restores the energy fully (lost 0).
  Example: max 4 (BP 1 + bonus 3), two hits -> 2 after combat (Классик: 4 again); short rest -> 3; 1 BP -> lost 0,
  max 0 + 0 + 3 = 3 (the spent BP is part of the max, rest.md).
- Not built: the pursuit counter. Narrative only: level-up ritual, loot identification, merchants, clan help.

#### Организации (бренды), только Ранниаг [OWNER 2026-12-23, package 84 A]
- An organisation: name, link to its shop, text, a base bonus (effects and text), lines ("condition as text" with
  effects and / or text, optionally one trigger or one button, optionally a chance for the end of a mission), a stamp
  (5 forms, 9 colours). The catalog ships five (wp/catalog/data/organizations.json); the player makes his own under
  «Создать...» -> «другое». On the character: a copy with the ticks of its lines. Taking costs nothing.
- A thing has its organisation beside the old text «Бренд» (a plain word of the player, no organisation: gives and
  disturbs nothing).
- COUNT [OWNER 2026-12-24, replaces «the bag and plain things at the base do not count»]: EVERY thing the character owns,
  wherever it lies: the doll, the hands, «Разгрузка», the BAG, the BASE, base buffs («Нематериальный»). NOT counted:
  destroyed things, a quantity of 0, a used up thing with 0 charges. A thing at 0 HP counts. One thing of X anywhere is
  enough to make X active; one thing of another organisation anywhere = no bonus of any. The strip of stamps names every
  counted thing with its place. The end of the mission is not changed: wear touches only what is ON the character.
- Exactly one organisation among the counted things (one thing is enough) -> it is ACTIVE: its base effects and the
  ticked lines are effects of an ordinary source («Источники»: «Организация: ...»); no base slots, not a status. Two or
  more: no bonus of any. The first bonus always works, the others the player ticks himself. No message when it comes or
  goes: only the strip of stamps (one colour = works; all grey = two brands). Other rule sets: nothing shown or counted,
  the data stay.
- The five: Корпус Гача (Выживание +2, Знание (природа) +2; «Монстры 1+» БП +1); Железный Кулак (every thing
  hardness +1; «Материализм 3+» chance 70 %); Архивариусы Мордо (Знание (история) +2, (религия) +2; «Хранитель клятв
  1+» after a fight a button: +2 HP, or 1 BP when HP are full); Лавка Николы (Дипломатия +4, Харизма +1; buttons
  «+1 мана», «+50 опыта»); Врачебный дом Кашит (ХП +4). The words of every line: the catalog file.
- Tests: boots and cloak of Гача worn, a ring without brand: active, Выживание +2; tick «Монстры 1+»: БП max +1; a
  potion of Кашит in «Разгрузка»: off; to the bag: still off; used up: on. A ring of X worn + a foreign thing in the bag
  or at the base: off; the foreign thing sold or destroyed: on; only one thing of X, in the bag: on; every step undone.

#### Конец миссии: шанс не терять ХП [OWNER 2026-12-23, package 84 B]
- A ticked line of the ACTIVE organisation, or an effect of an item / status «Шанс не терять ХП в конце миссии, %».
  Several sources: the LARGEST chance, never added. The program rolls d100 for EACH thing that would lose HP: a result
  at most the chance = loses none. Things that lose charges / quantity instead: no roll. The brand is looked at BEFORE
  the wear. (The second exception of "the program does not roll"; the first: status damage by rounds.)
- After the wear one window (it can be copied), the same in the journal with the rolls: the brand's bonus worked, lost no
  HP, lost 1 HP (left of most), lost 1 charge (left), broken or used up (only what came to 0 by this wear; «сломан» at
  half HP is not listed). A thing with «Удалять, когда закончится» is named before it goes. One undo brings all back.
- Test: chance 70, rolls 43, 88, 70, 71 for four things of 2 HP -> 2, 1, 2, 1.

#### Товары лавок и «Малефикус» [OWNER 2026-12-24, package 85]
- Шестой отдел: «Малефикус» (`maleficus`): сопротивление заклинаниям 8 (не складывается, действует большее: эффект с
  пометкой replace, Q571); строки «Общество 3+» (Стойкость +2), «Мрачный Путь 1+» (квирки дешевле на 1 духа, текст),
  «Вигна Иллюмина 1+» (сопротивление огню 3), «Стальной Змей 1+» (+2 к атакам своих существ, текст).
- Всё, что ложится на лист, из шести лавок: отдельная карточка на лавку, файлы `catalog/data/*__ranniag.json`.
  НЕ взяты «Информация», «Торговые товары», «Покупают», услуги, «Посещение мессы», «любое оружие +25 %».
- Поле записи каталога `organisation` (id организации): бренд приходит вместе с вещью. Куплена или добавлена —
  персонаж без этой организации получает её (без галочек), одна отмена. В других правилах остаётся только слово
  «Бренд». В каталоге печать рядом с названием и фильтр «Бренд».
- Цена — числом в МЗ («Купить» берёт деньги, при нехватке предупреждает). «N сл. Базы», «N б.» — места базы; вес
  «L» = 1 л, «N» = N*10 л. «Редкость» — строка в тексте, ИЛВЛ 0. Требования — в `requirements`, не блокируют.
- Обычные группы оружия — позже [OWNER 2026-12-24]: луки получают Semper Elīgit, палочка и инструменты Nīnia Agit,
  арбалет и кинжалы — «Базовое/простое»; что просит лавка, сказано в тексте.
- Расходники: «при использовании» (хиты броском, ОТ, мана, БП, комфорт), статусы «на час / сутки / цикл» снимаются
  руками, заряды; действие на другого — текст.

#### Names and lists of a rule set [OWNER 2026-12-24, package 86]
- A rule set may name things its own way (Ranniag: the balance is "energy", money is MZ): the words stand in
  wp/i18n/names.json and the field "names" of the rule set; a text marks the place {~balance.gen}.
- A list (catalog, chooser) starts with the things of the present rule set and the common ones; the others by the
  filter "Game module" ("Classic" counts as common, Q576).

#### What the catalog shows, and switching [OWNER 2026-12-24 / 25, package 87C C]
- A rule set says for a kind of the catalog what stands there by itself: the common things and its own (the default) or only its
  own (`mechanics.json`, `seen`). Годбаунд: armor and shields only its own. The filter shows the rest («Ещё N в других модулях»).
- `instead_of`: an entry of a module stands in the place of a common one; where the module is seen, the common one is not.
- A technique or a level line of a common group may carry the mark of a module: it is offered only under that rule set.
- Switching converts and deletes nothing: there and back = the same character. What a style of another rule set brings sleeps
  (not seen, not counted, not offered) and wakes with its counters, stars, order and uses; only an active stance goes off.
- A counter with a number for the start of a combat («Ритм», «Искра») goes back to its start at the END of a combat and is grey
  outside of one. Tests: model/test_p87c_rules.

## File: creation.md

### Creation of a character [OWNER 2026-12-23, package 82]

The window «Создание персонажа»: trying races, classes and purchases is its point ("Что бы поиграться и выбрать
нужное"). Mechanics: ARCH/creation.md. Numbers per rule set: `wp/rules_data/creation.json`.

#### Start per rule set [OWNER]
| Rule set | Training | Money | Scores | Letters |
|---|---|---|---|---|
| Ранниаг | 1000 | 20 МЗ | 6 rolls of d6+8, placed in any order (or typed) | illiterate until bought |
| Классик | 1000 | 0 | typed | reads |
| Годбаунд | 1000 | 0 | typed | reads |

- Level 1 by default. Above 1: the HP rolls are typed by the player; the training of the level-ups (100 x level) is
  offered to be added. The program never rolls dice.
- Legacy points: the player changes money, training, level or a characteristic by hand and writes the rest into the notes.

#### Choices [OWNER]
- A draft is a list of choices. Any of them can be changed at any time; a purchase taken away frees its training.
- Another race or class builds the character again. A choice that no longer works stays in the list, is marked
  «не вышло» with the reason, gives nothing and costs nothing.
- Paid race traits and paid class abilities can be bought at once on the step of the race or the class (the same purse).
- All training is one purse and is spent in one step.

#### «Создать» [OWNER]
- The training that is left burns, under every rule set; the window warns first. Money stays with the character.
- Only an empty name or a name that exists stops it; everything else is a warning.
- The new character has full HP and resources, an empty undo and one journal line «Создан: раса, класс, уровень N».

#### Preview and drafts [OWNER]
- The preview is the real program with a copy of the character: what is done there is not kept.
- A closed window keeps the draft; drafts can be continued, copied, deleted and compared. A draft is not a character.

#### Gifts of the GM [OWNER 2026-12-25, package 87B point 14 and its correction]
- Only the window «Создание персонажа» has gifts. Beside every button with a price stands a button with a gift box: one
  press = the same thing for nothing, also without training left. A condition that is not met is only said.
- The next step costs what it costs from the new state; a gift gives no discount. What is bought stands on the gift.
- Training and money may be given by a number («за что» may be empty); given training burns with the rest if not spent.
- «Подарки: N» lists them, «Убрать» takes back exactly this gift; the draft is built again, bought things stay bought.
  A gift survives a change of the race or the class when the thing itself can stay.
- A ready character has no gifts at all: a note «От ГМ» names them. It is changed for nothing, up and down, by «Режим
  редактора»: scores, HP, grades, skills, languages, seeds, courses, professionalism, spells with their upgrades, trainings,
  levels of the weapon groups (the list «Уровень»), things, training, money and experience (minus takes away).
- Tests: core/test_p87b_gm, core/test_p87b_editor, ui/test_p87b_ui.

#### Templates: a family and an order [OWNER 2026-12-25, package 87C S; only Годбаунд has some]
- The step «Основа» has under the scores the block «Шаблон»: «Род» and «Орден», one of each at most, both together allowed. A
  tier contains the lower ones; its price is a price in EXPERIENCE and is the one of the tier taken, never the sum:
  family 0 / -700 / -1400, order -400 / -800 / -1300. The experience of the start may be below zero («-2200 / 1000», no alarm).
- "Characteristic becomes 18 / 20": it writes the BASE score, before race and things, for good; a higher base stays.
  Test: base 14, Тилахун 20, race +2 -> 22; base 21 stays 21.
- A limit (Хенок: Харизма 12): the sum may be 15, everything that reads the score or its modifier works with 12.
- What a template lets you choose (weapon group, named craft or art, feat) is free and stands on the step «Тренировка» on top,
  «Бесплатно от шаблона»; it is no gift of the GM. An open choice is a warning, never a stop; it can be made later in the class tab.
- In the running game a template is added, changed or removed only in the editor mode. Another rule set: the choice stays in the
  draft and gives and costs nothing; after the way back it works again.
- A higher price than the experience is allowed; the conditions of a feat of choice are shown as a warning.
- Data: `templates__godbound.json`, the document word for word `classes_src/ankaliya.txt`. Tests: model/test_p87c_templates.

## File: summons.md

### Summons [OWNER 2026-11-26, 2026-12-07; package 48]

The owner decisions word for word as recorded by the chat assistant (package 48 text). Mechanism:
ARCH/mechanisms.md#summons. UI sketch: ARCH/summons_ui_memo.md (the windows are not built yet).

#### Owner decisions 2026-11-26 [OWNER]
- A separate tab "Призывы" with a list of creatures. A creature is made from a source (spell / item / race ability /
  class ability, stored as a LINK LABEL) or as an own one.
- Light card: name, picture, HP, AC, saves, speed, attacks, special abilities, lifetime, origin label. No training,
  XP or levels. Edited by hand; defences other than AC / saves are set by hand.
- Abilities with numbers use the existing buffs and charges; no new mechanism.
- A saved card is a TEMPLATE, called with a "Призвать" button. Templates are data and may carry a module.
- No automation: spending charges or mana stays manual.
- In the statuses block:
  - a creature with rounds shows "Призыв X (N раундов)" and ticks at zero initiative;
  - a creature without rounds shows as active while it is active;
  - when its term ends, the creature becomes INACTIVE, a reminder appears, nothing is deleted;
  - at HP 0 it is only highlighted red, never removed automatically.
- Two tiers:
  - simple creature: text attack lines, no inventory;
  - companion (class / race / item): the same card plus optional add-ons (inventory, weapon / armor use,
    proficiency, attack numbers from BAB).
- Animal companions may wear armor (barding gives AC through sources). Bonuses from the owner's class level are
  computed on read and never stored.
- Template numbers may be a plain number or a formula with the owner's level / lvl.

#### Owner decisions 2026-12-07 (UI, for the memo only) [OWNER]
- Classic: the "Призывы" tab with the list; a card opens in a SEPARATE WINDOW.
- Lite: a small window per creature.
  - Left: the picture, under it the name and the HP with an editable HP bar.
  - Right: three tabs:
    - Защита: AC by side (AC zones), saves, CMD and the other defences;
    - Атака: CMB, melee / ranged attacks, the other offensive abilities;
    - Навыки.

#### How it is built (package 48; readings marked with their question id)
- A card number is a text: a plain number or a formula of the OWNER's level (variables level and lvl); computed on
  read, never stored. The current HP is the one stored number.
- AC by side: the base AC of every cell, or a cell's own value (the AC cells 1-4, 6-9 of RULES/ac_zones.md), plus the
  AC bonuses of the card's sources; touch and flat-footed as typed.
- Sources of a card: its special abilities (Feat records: text, charges, effects), its ACTIVE statuses (Status
  records), and for a companion its equipped inventory items (armor bonus + item effects). Stacking as on the sheet.
- HP: damage / heal / set by hand; 0 or below = red, never removed; a heal stops at the HP max.
- A summoning spell of circle 1 [OWNER 2026-12-28 19:21, package 95]: its «Каст» offers ONLY the creatures of its list (`called_by`); 1d3 is thrown by
  the player and typed in; the rounds = the caster level; Mount: 2 hours a level = no rounds, until switched off. One cast = one price, one undo.
  Test: caster level 6, Summon Monster I, the dog: mana -1, HP 6, 6 rounds.
- Lifetime: rounds (0 = none). The zero-initiative tick lowers the rounds left of every ACTIVE creature with a
  lifetime; at 0 the card becomes inactive and a reminder note is added (Q361: the reminder is a trigger note
  "summon_ended" with the creature name). Switched on again with no rounds left, it gets its full lifetime (Q362).
- Templates: the catalog kind summon_templates ("Шаблоны призывов"); the catalog Add of a template = "Призвать" (a
  new active card at its HP max). Saving a card as a template writes a user catalog entry of the card fields (not its
  current HP / rounds; Q363). The shipped templates are SAMPLE entries (shapes, not game data).
- Remove: editor mode only, like the other removals.

#### Playing a creature (package 89A; readings marked with their question id)
- Actions [OWNER 2026-12-26 20:47, package 93, Q611 closed: "all creatures have actions like a player: 3 actions and 1 reaction"]:
  every creature, a simple summoned one too, has its own 3 actions and 1 reaction a round. A number in its text or typed by the
  player wins (the fields `actions`, `reactions`: Альфа 3, Боевая кукла 2, Рой 3). 0 actions = the text says the owner pays (the
  scout drone, the doll of restraint): then its attacks take his. Its attacks never take his actions otherwise.
- A free attack of the creature takes ITS reaction, has no penalty of its earlier attacks and no place in its row. Too few = said,
  never refused. A button of the owner's mode that costs a reaction takes the creature's reaction.
- A reference card shows its actions only when it has a number of its own or an attack that costs an action (the FPV drone).
- Its own row of attacks: the first at 0, then the step and the factors of the character's rule (0 / -5 / -10 / -20). Out
  of combat nothing is spent.
- The zero initiative of the owner is the creature's too: its statuses tick, the damage of a status burns it, its
  actions, its reaction and its row are back. The end of the combat and the long rest end what they end for the character.
- Temporary HP a spell gives it by dice (Aid; Q698, owner 29 December, package 96) are its own field: damage takes them first, the short rest
  clears them, the larger of two counts. Test: 18 HP + 9, damage 11 -> 16 HP, 0 temporary.
- A status stands on the creature, never on the owner by it. A change of a score by a status counts only when the card
  names its scores (Q613).
- Damage to a creature goes through its damage reduction; its HP may go below 0; the owner does not become unstable.
- A long rest is the creature's too [OWNER 2026-12-25 20:18, package 91, Q612 closed]: HP, balance and charges full, statuses
  of rounds and "until a rest" end, its actions are back; a companion below 0 HP is healed like the hero. A destroyed
  creature: one that keeps itself is whole again and off, a simple one stays destroyed. "By hand" charges stay.
- A card of an ability follows the ability (a formula with the owner's level); a field changed by hand stays by hand, and
  the card shows which. A companion of an ability is ONE: called again, the same card is back.
- A reference card (a short-lived thing: many equal pieces) has a number of pieces and no place in the strip.
- A card whose number of HP nobody named (the familiar) shows a dash and is no wounded one (Q614).
- A creature as a gift of the GM: only in the creation of a character (owner, correction of 2026-12-25).
- Tests: Wp_claude/tests/model/test_p89a_play.py, Wp_claude/tests/ui/test_p89a_ui.py.
- [OWNER 30 Dec 2026, package 101] Every companion and called creature that is on stands in the strip above, in «Существа» and in «Лайт» with
  HP and AC. A companion let go («Отпущен») is grey on its tab only. A machine that keeps its card (Альфа) goes when destroyed too.

#### The AC of a creature [OWNER 2026-12-25 20:18, 20:21, package 91, Q626 closed]
- The card: AC, touch, flat-footed and the tick "Loses Dexterity" (on by default; an old card has it on).
- On: from behind (the cells ac_zones.dex_loss_cells, as with a hero), flanked, frightened and the like = the flat-footed
  number. Not written = AC - the Dex modifier of the card (if positive) - every dodge; the Dex not known = the plain AC
  and the hint "write its flat-footed AC". A low Dexterity is not given back.
- Off ("elementals do not lose Dexterity at all"): the full AC on every side and in every state.
- A side written by hand wins. Parry only when somebody writes it (a side by hand or a row of "other defences").
- The hover of a side = the ladder of the enemy's rolls (defense_layers.md); the AC line has the ladders of flat-footed and touch.
- Examples: AC 15, Dex 16: behind 12; written 13: 13; tick off: 15. Alpha of level 1: 16, behind 14. Tests: model/test_p91_ac.py.

#### A creature with things and a shared mode (package 89B)
- SHARED MODE: a creature of an ability may name a mode of its owner (shares = the tag of the mode's status). While the
  creature is on, the effects of that mode act on it, whether the owner has the mode on or not, without a price. A button
  of the mode pressed by the creature takes the owner's price and the creature's actions.
- THINGS: a card with gear takes weapons and armor of the owner; they leave his list and come back with "take back" or when
  the card goes. A weapon hits with its BAB, Str or Dex and the enchantment, with the dice of its size.
- KEEPS: a card that is not deleted when it is destroyed: 0 HP, off, whole again after the long rest. While it is off it may
  weigh something in the owner's bag (weight_off).
- NOT MORE THAN: a card may name how many pieces may live at once (a formula: the drones of a level); more are made and
  the card says "more than allowed: 4 of 3" (warned, never blocked).
- PAYS: a card may cost a pool after every N rounds; what cannot be paid switches it off.
- USED UP: a line that spends a piece: with a roll to hit the piece goes with the damage (a miss: "-1"), without one with the
  throw itself, without dice by "It worked".
- One and the same person has one drone of a kind; the name is asked.

#### A bound animal [OWNER, the text of the Рейнджер, package 88 C2]
- An ability may bind one animal: a sample, one that is there, or an own one. A new bond frees the old animal.
- Its BAB, saves and maximum HP are not lower than half (down) of the owner's; the better number counts. A higher BAB raises its attacks,
  CMB and CMD when the card says its own BAB. Natural armor + level / 2 over its own; not at the touch.
- The bonus of the favoured enemy acts for it while the owner has it on.
- It is a companion (own actions) and does not run out. Its CR has to be below the level: warned. Once a month: words.
- Example: hero of level 6, BAB 6, Fort 5, 48 HP; the wolf (13 HP, AC 14): BAB 3, HP 24, AC 17, touch 12. Tests: model/test_p88n.

#### Morale and pain [OWNER 27 Dec 21:14, package 95.4]
- Two ticks on the card, both OFF at first. "Мораль действует": the morale bonus of the HERO, as it acts on him now (only in
  combat), on every roll of the creature. "Боль действует": its OWN pain, a number the player sets, -1 for each on every roll.
- Rolls = attack, damage, saves, skills, CMB; never AC, CMD, speed. The pain of the hero never acts on it. From HP below 0 a
  creature gets no pain by itself (Q701).
- Example: bite +4, damage +1, Fort +3; the hero's scale 4 in combat (+2), pain of the creature 3: morale alone 6 / 3 / 5; both
  3 / 0 / 2; out of combat with both 1 / -2 / 0. Tests: model/test_p95_mind.py.

#### Examples (tests: Wp_claude/tests/model/test_pkg48b.py)
- A card with HP 13: damage 20 -> -7 (red, kept); heal 5 -> -2; heal 100 -> 13.
- Lifetime 3: tick -> 2, tick -> 1, tick -> inactive + reminder; the card stays.
- Companion: HP "6 + 2 * level": owner level 1 -> 8, level 4 -> 14; AC 13 + barding armor 2 = 15; bite 1 + BAB
  (= level) -> 2 / 5.

## File: CURRENT.md

### Which rules are in force [OWNER, package 78]

#### Where rules live
| Place | What it is |
|---|---|
| `RULES/*.md` | the rules in force |
| `RULES/classes_src/` | class texts of the owner |
| `RULES/owner_docs/` | OLD documents of the owner: words of the interface only |
| `ARCH/questions_archive.md`, `ARCH/decision_log.md` | history: questions and answers |
| `OPEN_QUESTIONS.md` | not decided yet |

#### When two places differ
1. The newest dated [OWNER] line.
2. Then `RULES/*.md`.
3. Then `RULES/classes_src/`.
4. `RULES/owner_docs/` is never a source of a rule by itself. A rule found ONLY there is NOT in force: ask (a Q line in
   `OPEN_QUESTIONS.md`).

#### Cancelled -> now
| old | now |
|---|---|
| D1 "no migrations, ever" | files of a released version open in every later one: only add, upgrades in one place (ARCH/compat.md) |
| one level below the required mastery: -2 | not qualified = -4 and no free attacks; nothing in between (weapons.md) |
| catalog: weapon groups are not taken (greyed), "no weapon group mechanics" | weapon groups can be added and trained (weapons.md "Training any group"); classes: classes.md |
| a free hand gives +1 parry (owner_docs/combat_inventory.txt) | no bonus; parrying with a hand = «Урон в баланс» (combat.md "Empty-hand parry") |
| parrying with a weapon = «Урон в баланс» (package 78) | the damage goes into the weapon: -1 HP of it for every full hardness (package 93, combat.md "Empty-hand parry") |
| quick rings are not built (a record of package 76) | a mistake of the record: the radial menu IS wanted, package 79 |
| "The UI is not built yet" (AC ladder) | built |
| weight in litres or "L" | балк, «б» (gear.md "Weight", package 72); the numbers are the same |
| making a known language native: no command | the command exists (make_language_native) |
| [package 16] the iterative penalty is count x step: the fourth attack -15 | +0, -5, -10, -20 and -20 for every later one (owner 2026-12-22; combat.md "Attack tag and iteration") |
| [package 77] a weapon without a record uses its first weapon group | the way with the highest level; the player chooses it in the item (combat.md "Attack records") |
| the classes Mekhanik, Skaut, Rejndzher belong to Godbound | every class is offered in all three rule sets (package 93; classes.md) |
| the Rejndzher casts with mana in every rule set | by its level 4 ability: mana in Godbound, slots in Klassik and Ranniag (package 93; classes.md) |
| the general melee / ranged numbers have no size | the size counts there too (package 93, Q663; combat.md) |

| the light crossbow, the dagger, the club, the staff, the fist of the common list in Ranniag | in Ranniag the goods of the common shop stand in their place (package 93, weapons.md "The common shop of Ranniag") |

## Appendix: ac_zones.md (DRAFT, not built; review optional)

### AC zones (AC by direction) [OWNER, package 13 H] - DRAFT, NOT IMPLEMENTED

This is a DRAFT of the owner's future AC-by-direction scheme. Nothing here is built yet; the current AC modes
(front, flank, flat-footed, parry, touch, shield side; defense.md) stay in force until the owner gives the full table.

#### Cells
```
[1][2][3]
[4][5][6]
[7][8][9]
```
- Cell 5 is the character; he faces UP (towards 1, 2, 3).
- Cells 1, 2, 3 (front): full AC, or parry.
- Cell 8 (back): no Dex bonus and no dodge, unless a feature says otherwise.

#### Shield coverage (shield in the LEFT hand)
| Shield | Cells with the shield bonus |
|---|---|
| buckler | 1, 2, 4 |
| light shield | 1, 2, 3, 4, 7 (package 15, Q93; was 1, 2, 3, 4) |
| heavy shield | 1, 2, 3, 4, 7 |
| tower shield | 1, 2, 3, 4, 7 |
- Shield in the RIGHT hand: mirror the cells: 1<->3, 4<->6, 7<->9.
- Cells 6, 8, 9 never get the shield bonus (for a left-hand shield).
- A tower shield itself gives NO parry bonus: the +2 parry comes from the tower shield proficiency rank (Q28).

#### Features change cells
- Any feature, ability or status may change the rules of any cell (for example: give dodge in cell 8).
- The block effects (buffs.md "Block effects") must later be able to take a CELL as a scope.

#### Requirement for the implementation
- It must be DATA: a table of cells with flags (Dex / dodge allowed, shield coverage by shield type, parry allowed),
  read by the AC code, NOT new hard-coded conditions per cell.

#### Values per cell [OWNER, package 14, closes Q92]
- Every cell shows BOTH values: Full and Parry (parrying is the player's choice and may be done with an empty hand).
- The current flank / flat-footed / shield-side modes later become PRESETS of cells.

#### Parry and shields [OWNER, package 15, closes Q93]
- Parry is possible with anything held: a weapon, a stick, a torch, an improvised weapon ("junk": the Contact group
  bonuses apply to improvised weapons), or unarmed with the Unarmed combat / Contact bonuses. Parry cells: 1, 2, 3.
- There is NO special "side with no weapon".
- A shield gives its bonus only in the cells it covers (shield in the LEFT hand; mirror for the right hand: 1<->3,
  4<->6, 7<->9): buckler 1, 2, 4; every other shield (light, heavy, tower) 1, 2, 3, 4, 7. Cells 6, 8, 9 never get a
  shield bonus. (The light-shield row of the table above was changed accordingly.)
- The cell logic is NOT implemented yet (a later, data-driven package).

#### Variants and settings (package 24) [OWNER, package 24 B; built]
Mechanism: ARCH/mechanisms.md#ac-cells-and-variants.
- Built as data: cells and variants in wp/rules_data/ac_zones.json; the cell rules are rule constants of group
  ac_zones (constants.json), changeable per character (set_rule_setting) and by effects. The draft above stays as written.
- Every cell returns a LIST of variants {id, label, ac, applies_when (melee | ranged), chance}:
  - melee = the full AC; melee_parry = with parry, only in the parry cells; ranged = parry does NOT work against
    ranged attacks (constant ac_zones.ranged_ignores_parry = 1), the shield counts where it covers
    (ac_zones.ranged_keeps_shield = 1).
  - A chance: in a cell that loses Dex / dodge, a cancel chance > 0 (ac_zones.dex_loss_chance_pct + effects, 0..100)
    gives every variant a second value WITH Dex and dodge and that chance ("AC without Dex / AC with Dex"). The app
    never rolls.
- Settings (defaults): parry cells 1, 2, 3; Dex / dodge lost only in cell 8; shield cells of a LEFT-hand shield:
  buckler 1, 2, 4, every other shield 1, 2, 3, 4, 7 (right hand: mirror); the default shield hand: left.
- Effects (feat, class trait, status, item): parry_cells, shield_cells, dex_loss_cells (effect cells added with
  value >= 0, removed with value < 0); dex_loss_chance_pct (a number); any AC bonus (also the shield type) and the
  parry layer may carry cells = the cells it counts in (empty = every cell). Stacking per cell by the typed rules.
- Hands have sides (gear.md, doll.md): a shield covers the cells of ITS hand; two shields (one per hand): per cell the
  larger shield bonus (one bonus type, the larger wins).
- Display (app settings): the primary variant (big number in the centre of the cell), the secondary (small number
  bottom right), the slash list "A / B / C" (order and visible variants).
- The old modes are presets: cell 2 = front and parry, cell 6 = flank, cell 8 = flat-footed (touch = cell 2).

#### Flank with the shield in either hand (package 27) [OWNER, review 5 F15; built]
- Flank = the cell of the side WITHOUT a shield: cell 6 with the shield in the left hand (or no shield), its mirror
  cell 4 when every held shield is in the right hand. The screen shows one number: the old modes front, flank and
  flat-footed are the melee numbers of their cells, parry the parry number of cell 2 (touch keeps its own ladder).
- Example: heavy shield 2, deflection +3 only in cell 6. Shield left: cell 6 = 13, flank 13. Shield right: cell 6 =
  10 + 2 + 3 = 15, cell 4 = 10, flank = 10.
- [OWNER 2026-12-23] A cell is a direction; being flanked is a state (defense.md): the flank NUMBER is the number of
  the flank cell without the dodge (the cell pictures of the sides keep it until the status «Фланкирован» is on).

## Data tables with rule numbers

### Rule constants (wp/rules_data/constants.json)
Every number can be changed per character (rules_settings). Values as shipped.

| id | value | unit | meaning |
|---|---|---|---|
| training.start | 1000 | training | training points of a new character |
| training.ability_step | 150 | training | +1 ability = step * max(1, new modifier) |
| training.shield_grade_cost | 100 | training | next shield proficiency grade |
| training.armor_grade_cost | 250 | training | next armor proficiency grade |
| training.base_slot_cost | 100 | training | one base slot |
| training.hp_point_cost | 50 | training | max HP +1 (hit-die HP) |
| training.base_start | 5 | slots | base slots of a new character |
| training.language_non_native | 30 | training | non-native language, per project step |
| training.language_native_cheap | 50 | training | native language while natives < Int mod |
| training.language_native_expensive | 100 | training | native language above that |
| exp.level_cost | 1000 | xp | level_up needs and spends this much experience (package 33) |
| exp.max_banked | 1999 | xp | experience never above this: no two banked level-ups (package 33) |
| training.level_up_per_level | 100 | training | training at level-up = this * new level |
| training.reaction_step | 200 | training | +1 reaction = this * the new number |
| training.seed_cost | 200 | training | new seed |
| training.sprout_cost | 200 | training | sprout a seed |
| training.attention_course_cost | 200 | training | attention course +1 |
| training.maneuver_cost | 250 | training | new combat maneuver |
| training.qualification_step | 50 | training | item qualification = this * N |
| training.professionalism_cost | 300 | training | professionalism option |
| training.professionalism_skills | [[8, 4], [6, 3], [4, 2], [2, 1]] | pairs | class skill points -> specialized skills |
| training.spell_base | 20 | training | new spell = base + per_circle_sq * circle^2 |
| training.spell_per_circle_sq | 10 | training | new spell: per circle squared |
| training.spell_discount_divisor | 2 |  | spellbook / teacher / scroll: price divided by |
| training.mastery_base | 25 | training | spell upgrade = base * (1 + circle^2) |
| training.mastery_slots | 3 | slots | upgrade slots per spell |
| training.base_point_tenths_per_int | 2 | tenths | attention option 4: per Int mod |
| training.base_point_tenths_min | 4 | tenths | attention option 4: minimum per attention |
| training.spell_min_price | 1 | training | a new spell costs at least this |
| training.base_max_per_level | 10 | slots | max base slots = this * level |
| training.comfort_max | 10 | comfort | comfort max at every level (owner 2026-12-10, package 61); effects comfort_max change it |
| training.comfort_rate_base | 5 | training | 1 comfort = base + per_level * level training |
| training.comfort_rate_per_level | 5 | training | comfort rate per level |
| training.attention_comfort_min | 1.0 | comfort | attention option 2: at least this |
| comfort.fight_cap | 5 | scale | comfort per fight: the largest absolute morale of a combat counts at most this (package 38) |
| comfort.fight_minus | 1 | comfort | comfort per fight = that morale minus this, never below 0 (package 38) |
| comfort.fight_max | 4 | comfort | comfort per fight at most this (package 38) |
| training.attention_comfort_divisor | 2.0 |  | attention option 2: Dex mod divided by |
| training.tenths_per_point | 10 | tenths | tenths in one base point |
| effect.half_divisor | 2 |  | package 87C: half of a damage, half of the might of an injury |
| gear.activation_spirit_least | 1 | spirit | package 87C: what lowers the spirit price of an activation never makes it smaller than this |
| weapons.gift_at | 4 | grade | package 87C G5: the level a group gets as a gift |
| weapons.gift_more | 2 | grade | package 87C G5: the steps more when the group has that level already |
| weapons.max_level | 12 | grade | highest weapon proficiency grade |
| weapons.expert_level | 8 | grade | first expert grade (grade cost X counts groups at this or above) |
| weapons.specialist_slots | [5, 6, 7] | grades | grades that open a specialist pick |
| weapons.expert_slots | [8, 9, 10, 11] | grades | grades that open an expert pick |
| weapons.master_slot | 12 | grade | grade that opens the master pick |
| weapons.qualified_penalty | 0 | to-hit | penalty when qualified |
| weapons.not_qualified_penalty | -4 | to-hit | below the qualification level (no free attacks) |
| weapons.lucky_base | 20 | d20 | lucky attack threshold |
| weapons.lucky_mastery_max | 3 | picks | mastery picks that lower the lucky threshold |
| weapons.min_threshold | 2 | d20 | crit / lucky threshold never below |
| weapons.basics_cost | [50, 100, 150] | training | combat basics for scale 1 / 2 / 3 |
| weapons.basics_raise_base | 5 | grades | combat basics raise = this - difficulty |
| weapons.grade_cost_base | 30 | training | grade cost = (base + per_expert * X) * difficulty * scale |
| weapons.grade_cost_per_expert | 5 | training | grade cost per OTHER group at expert+ |
| weapons.repeat_second | 2 | ordinal | second pick of the same bonus |
| weapons.repeat_third | 3 | ordinal | third pick of the same bonus |
| weapons.damage_pick | 3 | damage | damage per 'damage +3' pick |
| weapons.range_pick_ft | 10 | ft | range per 'range +10 ft' pick |
| weapons.durability_specialist_pct | 30 | percent | hardness per specialist pick |
| weapons.durability_expert_pct | 70 | percent | hardness per expert pick |
| dice.d100_faces | 100 | faces | the d100 of a miss chance (package 95R) |
| dice.d20_faces | 20 | faces | the d20 (crit base range 20+) |
| weapons.bow_lack_attack | -2 | penalty | to hit with a bow made for more Str than one has (package 87D) |
| weapons.keen_multiplier | 2 |  | keen multiplies the BASE crit range |
| shop.no_check_percent | 150 | % | the price of a thing of a common shop bought without a check (package 93 5.6) |
| shop.sell_percent | 20 | % | a common shop buys a thing for this part of its price (package 93 5.6) |
| shop.repair_percent | 10 | % | a common shop repairs a thing fully for this part of its price (queue task 60) |
| load.light_max_l | 59 | balk | light load up to this |
| load.heavy_max_l | 109 | balk | heavy load up to this |
| load.l_per_b | 10 | balk | the load thresholds shift by Str mod * this |
| load.heavy_armor_penalty | -2 | penalty | heavy load or above: the armor check penalty of the skills changes by this (owner 2026-12-10, package 61) |
| balance.per_ability_damage | 2 | balance | 1 point of ability damage lowers the current balance by this (owner 2026-12-10, package 61) |
| balance.per_ability_drain | 3 | balance | 1 point of ability drain (permanent damage) lowers the current balance by this (owner 2026-12-10, package 61) |
| morale.scale_min | -10 | scale | morale scale lowest |
| morale.scale_max | 10 | scale | morale scale highest |
| pain.hp_step | 3 | HP | 1 pain per this many HP below 0 |
| size.attack_ac | {"small": 1, "medium": 0, "large": -1, "huge": -2} | map | size to attack and AC |
| size.cmb_cmd | {"small": -1, "medium": 0, "large": 1, "huge": 2} | map | size to CMB and CMD |
| size.tiny_attack_ac | 2 | number | the size below small to attack and AC (Pathfinder; queue task 40) |
| size.tiny_cmb_cmd | -2 | number | the size below small to CMB and CMD (Pathfinder; queue task 40) |
| size.die_ladder | ["1", "1d2", "1d3", "1d4", "1d6", "1d8", "1d10", "2d6", "2d8", "3d6", "3d8", "4d6", "4d8", "6d6", "6d8", "8d6", "8d8", "12d6", "12d8", "16d6"] | dice | the table of the weapon dice by size, one place = one step (queue task 40) |
| size.die_like | {"2d4": "1d8", "1d12": "2d6", "3d4": "2d6", "2d12": "4d6"} | dice | a die that is not in the table counts as this one |
| size.die_one_up | "1d6" | dice | up to this die a step up is one place of the table for everybody |
| size.die_one_down | "1d8" | dice | up to this die a step down is one place of the table for everybody |
| speed.base_ft | 20 | ft | default race speed |
| speed.encumbrance_ft | -10 | ft | speed change under the heavy load or above (weight; package 61: above the light threshold) |
| ability.mod_base | 10 | score | modifier = (score - base) // divisor |
| ability.mod_divisor | 2 |  | modifier divisor |
| bp.cap_divisor | 4 | HP | BP cap = ceil(max HP / this) |
| morale.losing_at | -5 | scale | package 58 (defense.md Morale): at this scale or lower the pressure control says 'We are losing!' |
| morale.winning_at | 5 | scale | package 58 (defense.md Morale): at this scale or higher the pressure control says 'We are winning!' |
| morale.divisor | 2 |  | morale bonus = trunc(scale / this) |
| ac.vulnerability_margin | 10 | AC | package 81: an enemy attack roll at the AC minus this or lower gives the enemy Vulnerability (a hint on hover) |
| shield.buckler_names | {"ru": "баклер", "en": "buckler"} | words | a light shield with one of these words in its name is a buckler (queue task 65) |
| shield.kind_words | {"buckler": "Баклер", "light": "Лёгкий", "heavy": "Тяжёлый", "tower": "Башенный"} | words | the kinds of a shield as the feat that asks for one calls them (queue task 65) |
| ac.base | 10 | AC | AC base before layers |
| ac.encumbrance_dodge_cap | 2 | AC | heavy load or above (package 61): Dex + dodge at most |
| ac.armor_grade_parry | {"none": 0, "light": 2, "medium": 4, "heavy": 6} | map | parry by armor proficiency grade |
| ac.tower_grade_parry | 2 | AC | parry of the tower shield proficiency grade |
| ac.odd_level_step | 2 | levels | parry +1 per this many levels from level 3 |
| injuries.severity | {"light": [2, 3], "medium": [5, 2], "heavy": [12, 1]} | map | severity -> (OT removed, base healing rating) |
| injuries.comfort_ot | 3 | OT | 1 comfort removes this much OT |
| injuries.attention_min | 2 |  | attention value = max(this, Str mod) |
| magic.circle_mana | [0, 1, 3, 5, 7, 9, 11, 13, 15, 17] | mana | mana cost by circle 0..9 |
| magic.concentration_base | 10 | DC | concentration DC = base + per_ot * OT |
| magic.concentration_per_ot | 2 | DC | concentration DC per OT gained |
| special.die_next | {"1": "1d2", "1d2": "1d3", "1d3": "1d4", "1d4": "1d6", "1d6": "1d8", "1d8": "2d6", "2d6": "3d6", "3d6": "4d6", "4d6": "6d6", "1d10": "2d8", "2d8": "3d8", "1d12": "3d6", "2d4": "2d6"} | dice | the next weapon die one step higher (special attacks, owner 2026-12-23) |
| special.max_targets | 10 | targets | package 87A: targets of one press of a technique at most |
| special.max_strikes | 5 | strikes | strikes of one special attack at most |
| way.aimed.base | 1 | points | aimed attack: -N to hit and +N to the lucky attack (package 83 E) |
| way.aimed.per_levels | 4 | levels | aimed attack: N grows by one at every so many levels |
| way.aimed.least | 2 | points | aimed attack: the lucky attack never begins under this number (package 94B, ux5 K8) |
| way.aggressive.ac | -2 | AC | aggressive attack: the AC penalty of its status |
| way.aggressive.rounds | 1 | rounds | aggressive attack: how long its status lasts |
| actions.attack | 1 | actions | an attack of the round: the actions a press spends (package 83 B) |
| actions.standard | 2 | actions | a standard action (shift 1, move 1, full-round 3) |
| magic.metamagic_mana_per_circle | 2 | mana | metamagic: each +1 circle raises the spell mana cost by this (RULES/spells.md Metamagic, package 54) |
| magic.let_out_actions | 1 | actions | letting a spell out that was paid and kept before (the text of the ability of the Volshebnik, package 91) |
| magic.slot_overload_mult | 2 |  | slot casters and cantrips: overload = this * actions |
| pain.death_cap | 8 | pain | pain count that kills |
| rest.short_rest_costs | {"heal": 1, "charges": 2, "spirit": 2, "stat": 1, "pain": 1, "mana": 1, "divine": 1} | BP | short rest option prices |
| rest.free_heal_base | 2 | HP | free heal of the short rest = this + level |
| mechanics.wear_hp | 1 | HP | end of mission (Ranniag): every item on the character without charges or a quantity loses this much item HP (min 0) |
| mechanics.wear_charges | 1 | charges | end of mission (Ranniag): a charged item loses this many charges, a consumable this many units INSTEAD of item HP (min 0) |
| mechanics.energy_short_rest | 1 | balance | exhaustion (Ranniag): a short rest gives back this much lost energy (balance max) |
| mechanics.energy_bp_cost | 1 | BP | exhaustion (Ranniag): restoring the energy (balance max) to the max costs this many BP |
| skills.advanced_roll_bonus | 3 | roll | bonus of an advanced / specialized skill |
| skills.rank_price | {"normal": 20, "advanced": 15, "specialized": 10} | map | +1 rank = price * new rank, by tier |
| skills.promote_base | 40 | training | make advanced = base + per_other * others |
| skills.promote_per_other | 20 | training | per OTHER advanced or specialized skill |
| skills.specialize_base | 200 | training | make specialized = base + per_other * others |
| skills.specialize_per_other | 50 | training | per OTHER specialized skill |
| dying.action_slots | 3 | actions | action slots in a turn |
| dying.concentration_dc | 20 | DC | concentration DC to act while dying |
| dying.pain_per_painful_action | 1 | pain | pain per painful action |
| dying.hp_loss | {"dying": 2, "resting": 1, "stabilized": 0} | map | HP lost per tick by state |
| dying.clean_actions | 1 | actions | clean actions while dying |
| dying.diehard_clean_actions | 2 | actions | clean actions while dying with Diehard |
| proficiency.shield_rank | {"none": 0, "light": 1, "heavy": 2, "tower": 3} | map | shield proficiency grade -> rank |
| proficiency.shield_need | {"": 1, "light": 1, "heavy": 2, "tower": 3} | map | shield type -> rank needed |
| proficiency.armor_rank | {"none": 0, "light": 1, "medium": 2, "heavy": 3} | map | armor proficiency grade -> rank |
| proficiency.armor_need | {"": 1, "light": 1, "medium": 2, "heavy": 3} | map | armor type -> rank needed |
| spirit.multiplier | 5 | spirit | spirit max = (level + Cha mod) * this (owner 2026-12-10, package 61) |
| attention.drive_level | 4 | level | a drive at this level or above gives +1 attention |
| items.broken_defense_divisor | 2 |  | a broken armor / shield bonus is divided by this |
| attention.level_offset | 0 | levels | levels added for the Attention per cycle only (package 37: a source changes it through const:attention.level_offset) |
| training.comfort_exchange_level_offset | 0 | levels | levels added for the comfort exchange rate only (package 37: const:training.comfort_exchange_level_offset) |
| attention.level_step | 3 | levels | attention per cycle +1 per this many levels |
| items.broken_weapon_penalty | -2 | to-hit | a broken weapon: attack and damage |
| items.masterwork_attack | 1 | to-hit | masterwork weapon attack bonus |
| items.masterwork_penalty_relief | 1 | skill | masterwork armor: skill penalty smaller by |
| items.pouch_capacity_l | 10 | balk | the unload (belt pouch) capacity in balks (RULES/gear.md Belt (unload): base 10); effects pouch_capacity add to it; over it is a warning |
| items.broken_at_fraction | 2 |  | broken at max HP / this and below |
| items.broken_skill_mult | 2 |  | a broken armor's skill penalty is multiplied by |
| items.hardness_per_enchant | 2 | hardness | hardness + this * enchantment N |
| twf.base_penalties | [-6, -10] | to-hit | two-weapon penalties (primary, off hand) |
| twf.light_relief | 2 | to-hit | a light off-hand weapon: each penalty smaller by |
| twf.feat_relief | [2, 6] | to-hit | the feat: penalties smaller by (primary, off hand) |
| twf.weapons_needed | 2 | weapons | weapons in the hands for a two-weapon combination |
| attack.default_crit_mult | 2 |  | crit multiplier without a weapon card |
| attack.grip_factor | {"one": [1, 1], "off": [1, 2], "two": [3, 2]} | fraction | Str to damage by grip (numerator, denominator) |
| attack.crit_hint | {"2": "+0", "3": "+4", "4": "+8"} | text | house-rule crit confirmation hint by multiplier (tooltip only) |
| attack.iterative_factors | [0, 1, 2, 4] | steps | the iterative penalty of the attacks of a round in steps: the last one stays for every later attack (owner 2026-12-22) |
| attack.max_primary | 2 | records | primary attack records at most |
| cmd.base | 10 | CMD | CMD = base + BAB + Str + Dex + size |
| narrative.drive_max | 5 | level | highest drive level |
| narrative.lens_start | 1 |  | a new lens starts at this value |
| hands.max | 2 | hands | hands of all held items add up to at most this |
| hands.two_handed | 2 | hands | an item needing this many hands is two-handed |
| attention.quests_min | 1 | quests | 1 attention gives max(this, Wis mod) quests from courts |
| tower.bonus_mana | 25 | mana | making or changing one tower bonus |
| tower.library_skills | 4 | skills | the library of the tower: knowledge skills chosen |
| attention.ov_min | 2 | OV | 1 attention gives max(this, Con mod) OV |
| progression.hit_die_min | 1 | HP | a level_up roll below this counts this (package 33) |
| progression.hit_die_default | 1 | HP | level_up without a roll takes this die value (Q111) |
| training.feat_need_cost | 50 | training | added to the price of a feat for each need that is not met (queue task 60 A2) |
| training.feat_default_cost | 200 | training | feat price when the author gives none |
| new.hit_die | 8 | HP | hit die of a new character (and its level-1 HP) |
| new.reactions | 1 | reactions | reactions of a new character |
| tick.aftermath_lasted_factor | 2 | factor | package 57 (owner Q404): an aftermath of the rule lasted runs this many times the rounds its status ran (rage 6 rounds -> fatigue 12) when the status names no factor |
| tick.spell_until_ended_over | 20 | rounds | package 58 (owner 2026-12-09): a spell status lasting MORE than this many rounds is applied until ended (practically infinite, no timer); the hover keeps the original duration text |
| effect.status_stacks_max | 9 | stacks | package 81 (buffs.md Stacks): the largest number the right-click row of a status offers |
| effect.status_shed_actions | 1 | actions | package 81 (buffs.md Stacks): actions it takes to shake off one stack of such a status (Vulnerability) |
| tick.max_order_items | 6 | items | all orders of the tick's balance items are tried up to this many (then greedy) |
| hands.default_shield_side | "left" | hand | a shield taken up without a side goes to this hand (ac_zones.md: shield in the LEFT hand) |
| hands.default_weapon_sides | ["right", "left"] | hands | an item other than a shield goes to the first free hand of this list (assumption Q160) |
| hands.main_default | "right" | hand | the main hand of an attack record without its own main hand (package 24 A3) |
| ac_zones.parry_cells | [1, 2, 3] | cells | cells where parry works (ac_zones.md; Q155) |
| ac_zones.dex_loss_cells | [8] | cells | cells where Dex and dodge are lost (ac_zones.md; Q154) |
| ac_zones.shield_cells | {"buckler": [1, 2, 4], "light": [1, 2, 3, 4, 7], "heavy": [1, 2, 3, 4, 7], "tower": [1, 2, 3, 4, 7], "": [1, 2, 3, 4, 7]} | cells | cells a shield in the LEFT hand covers, by shield type (ac_zones.md); the right hand mirrors |
| ac_zones.ranged_ignores_parry | 1 | flag | 1 = parry does not work against ranged attacks (package 24 B1) |
| ac_zones.ranged_keeps_shield | 1 | flag | 1 = the shield bonus counts against ranged attacks in covered cells (package 24 B1) |
| ac_zones.dex_loss_chance_pct | 0 | percent | chance that the Dex loss is cancelled in a Dex-loss cell; effects add (package 24 B1) |
| class.bonus_slot_step | 4 | points | PF bonus spells: circle c gets (mod - c) div this + 1 |
| class.spell_stat_base | 10 | points | OWNER (class text): a spell needs the stat of this + circle |
| class.bab_factor | {"good": 1.0, "medium": 0.75, "poor": 0.5} | factor | OWNER (the tables of the six classes, package 102): BAB = level * factor, rounded down |
| class.save_good_base | 2 | points | OWNER (the tables of the six classes, package 102): good save = base + level / divisor, rounded down |
| class.save_good_divisor | 2 | levels | OWNER (the tables of the six classes, package 102): good save divisor |
| class.save_poor_divisor | 3 | levels | OWNER (the tables of the six classes, package 102): poor save = level / divisor, rounded down |
| class.rebuild_ov | 2 | points | OWNER (package 89B, Mekhanik): time points of a rebuild of the exoskeleton |
| class.over_limit_spell_factor | 2 | factor | OWNER (package 45, Koldun): over the limit of known spells a new spell costs this many times the training |
| narrative.principle_min_level | 2 | level | a drive at this level or higher expects a principle (reminder only) |
| spells.areas | ["single", "cone", "line", "burst", "other"] | ids | area ids of spell damage components (package 25 F) |
| actions.base | 3 | actions | actions per turn before effects actions_max (owner, package 26 A) |
| actions.cost_presets | {"shift": 1, "move": 1, "standard": 2, "full_round": 3, "complete_round": 4} | actions | action costs (combat.md Actions): presets for cost_actions |
| drives.start_points | 12 | points | drive points of a new character (a hint only: nothing is blocked) |
| drives.buy_up_cost | 3 | comfort | comfort for +1 drive level |
| drives.buy_down_cost | 2 | comfort | comfort for -1 drive level |
| drives.quest_allowed_level | 3 | level | a drive at this level may take a quest |
| drives.quest_mandatory_level | 4 | level | a drive at this level must have a quest (reminder only) |
| drives.spirit_bonus | {"2": 1, "3": 2, "4": 3, "5": 4} | bonus | spirit roll bonus by drive level while the drive is under threat (a hint, spirit is spent by hand) |

### Damage types (damage_types.json)

| type | physical (DR works) |
|---|---|
| piercing | yes |
| slashing | yes |
| bludgeoning | yes |
| fire |  |
| cold |  |
| lightning |  |
| acid |  |
| sound |  |
| force |  |
| positive |  |
| negative |  |
| pure |  |

### Doll slots (doll_slots.json)

| slot id | name |
|---|---|
| hands | Две руки |
| armor | Броня |
| belt | Пояс |
| body | Тело |
| chest | Грудь |
| eyes | Глаза |
| gloves | Руки (перчатки) |
| head | Голова |
| neck | Шея |
| fingers | Пальцы |
| back | Спина |
| shoulders | Плечи |
| legs | Ноги |
| feet | Ступни |
| belt_pouch | Разгрузка |
| companion | Боевой спутник |
| pet | Питомец |
| modifier | Модификатор |
| craft_tools | Инструменты ремесленные |
| camp_tools | Инструменты походные |
| magic_components | Магические компоненты |
| worship_item | Предмет поклонения |

### Weapon qualification levels (weapons.json)

| owner word | grade |
|---|---|
| Новичок | 1 |
| Ученик | 2 |
| Любитель | 3 |
| Опытный | 4 |
| Специалист 1 | 5 |
| Специалист 2 | 6 |
| Специалист 3 | 7 |
| Эксперт 1 | 8 |
| Эксперт 2 | 9 |
| Эксперт 3 | 10 |
| Эксперт 4 | 11 |
| Мастер | 12 |

### Effect targets of sheet numbers (sheet_targets.json)

| target | meaning |
|---|---|
| absorber: | a damage absorber (absorber:mana, absorber:pool:<id>): note = the damage types it takes, comma list ('' = all); after temp HP, before HP (package 36) |
| actions_max | actions per turn (package 26 A): added to the base 3 |
| activation_consumable_free | above 0: activating a consumable costs no spirit (package 87C) |
| activation_spirit | added to the spirit price of activating a thing, never below 1 (package 87C) |
| armor_skill_penalty | added to the armor skill penalty (positive = smaller penalty, never above 0) |
| attack_melee | the general melee attack number of the sheet (package 34: its manual source rows) |
| attack_ranged | the general ranged attack number of the sheet (package 34: its manual source rows) |
| attention_per_cycle | attention at the end of a cycle |
| balance_max | balance max (also inside the start-of-combat snapshot) |
| balance_regen | balance regen per tick |
| base_dice_confirm | the same for the confirmation of a crit (queue task 65) |
| base_dice_damage | damage for each time a technique adds the base dice of the weapon once more (queue task 65) |
| base_slots | base slots |
| bp_max | max BP |
| cannot_be_flanked | you cannot be flanked; the value is not used, write 1 |
| cannot_be_surprised | the status "flat-footed" does nothing (package 88, Supernatural reflexes); the value is not used, write 1 |
| check: | an ability check (check:con): situational texts only, the sheet has no check number (package 38, Endurance) |
| cmd_shield: | the shield of this kind (the word of the kind) counts for the CMD: its base and the focus, not the enchantment (queue task 65); write 1 |
| comfort_max | max comfort |
| comfort_rate_bonus | training per comfort point in exchange_comfort |
| const: | any numeric rule constant (const:<id> of wp/rules_data/constants.json): the value is added, or replaces it with the note 'replace' (package 37, owner decision 1) |
| craft_trained | added to every advanced or specialised craft (package 89B) |
| creature_rounds | above 0: the rounds of the creatures you called do not run out (package 91); write 1 |
| crit | added to the confirmation of a crit (queue task 65); by its type; never a damage |
| crit_double: | the base crit range of this weapon group doubled (queue task 65), not added to another doubling; write 1 |
| crit_mult | crit multiplier (weapon id = that weapon only) |
| damage_mark | the damage of every attack carries this word (the note: magic, silver ...); no number, write 1 (package 87C) |
| damage_part: | one more part of the damage of every weapon attack (package 73): Effect.dice + the value, of this damage type; shown only |
| damage_per_pain | damage bonus per pain point (race rule) |
| damage_taken | added once to every HIT on the character (the first HP row with damage) and once to every status that deals damage by rounds, before resistances and damage reduction (packages 81, 83); never below 0 |
| dex_loss_cells | AC cells losing Dex and dodge: cells added (value >= 0) or removed (value < 0) (package 24 B2) |
| dex_loss_chance_pct | percent chance that the Dex loss is cancelled in a Dex-loss cell (package 24 B2) |
| dr | damage reduction vs physical damage; Effect.note = the bypass text: a physical type named in it goes through this entry (package 74), the rest is narrative; Effect.stacks: total = the largest non-stacking entry + all stacking entries |
| exp_percent | experience received changed by this percent (-25 = a quarter less; package 36, rule switch) |
| extra_hit_dice | one extra hit die per effect; the value is the HP of that die; it counts max(1, value + current Con mod) like every die |
| fast_healing | fast healing: HP healed at every zero-initiative tick (package 55, RULES/resources.md Zero initiative phase) |
| free_charge | above 0: the next charge of a thing is not spent, then the status that says it goes (package 87C) |
| half_damage | the window of received damage offers a tick: half of this damage (the note says of what); write 1 (package 87C) |
| heal_percent | healing by the Heal button changed by this percent (-50 = half; package 36, rule switch) |
| heal_taken | added to every healing of the hero but the rests (queue task 65) |
| hp_max | max HP |
| item_hardness | hardness of items (Effect.weapon = one item id; none = every item); never below 0 |
| item_hp | max HP of items (Effect.weapon = one item id; none = every item); not from item tabs |
| iterative_penalty | makes every step of the iterative penalty smaller (a step never goes above 0) |
| load_light | the base of the light load in balks instead of the usual one (package 87C); + the Str modifier |
| load_mod | added to the Str modifier used for the load thresholds |
| load_most | the base of the maximum load in balks instead of the usual one (package 87C); + the Str modifier |
| mana_level | the most one spell may cost in mana (level + this) |
| mana_max | max mana |
| maneuver: | one of the maneuvers everybody has (package 83 E): maneuver:trip ...; typed like cmb; a weapon limit of the effect counts only with that weapon |
| masterwork_held | a held weapon hits at least as a masterwork one (package 89B); write 1 |
| max_dex | Dex cap of the worn armor (only when a cap exists) |
| miss_chance | the chance in percent that an attack on the hero misses all the same (Blur 20, Displacement 50; package 95R): a button that throws the d100; the largest one counts; never in the AC or a damage; the note = against what |
| morale_penalty_less | a morale below 0 counts as so many grades higher, 0 at most (package 87C) |
| morale_scale | count the morale scale X higher (defense.md; the scale stays -10..10) |
| move: | a movement mode (move:fly, move:swim, move:climb): value in feet, note = the quality text (package 36) |
| natural_armor_bonus | the natural armor of a spell (Animal Growth): added to the own natural armor; two of them do not add up, the larger counts (Q710) |
| natural_armor_enhancement | added to the own natural armor; two of them do not add up, the larger counts (queue task 40) |
| natural_regen_percent | the HP a rest gives changed by this percent (100 = double; package 36, rule switch) |
| no_dodge | no dodge bonus counts (package 83); the value is not used, write 1 |
| no_iterative | attacks without the penalty of the round (package 83); the value is not used, write 1 |
| no_wear_chance_pct | percent chance that a thing loses no item HP at the end of a mission (package 84 B); the largest one counts |
| pain_cap | pain count at which the character dies (default 8) |
| pain_penalty_per_pain | roll penalty per pain point (default 1; -1 makes 0, never below 0) |
| pain_reduction | the effective pain lowered by N, never below 0 (package 36, rule switch) |
| parry | parry layer |
| parry_cells | AC cells where parry works: effect cells added (value >= 0) or removed (value < 0) (package 24 B2) |
| percent: | signed percent damage modifier of one type (percent:fire 50 = 50% more, -100 = immune) |
| pool_max: | max of one resource pool (pool_max:<pool id>) |
| pouch_capacity | the unload (belt pouch) capacity in L (package 52, RULES/gear.md Belt (unload)) |
| proficient | the weapon counts as qualified: no penalty, no techniques (package 89B); a weapon limit counts; write 1 |
| reactions | reactions per round |
| regeneration | regeneration: HP healed at every zero-initiative tick (package 55; the sheet treats it like fast healing, Q398) |
| reload | added to the actions of loading a weapon that is loaded by hand (package 93: -1 = one action less), never below 0; 0 = it loads itself; a weapon limit counts (a thing, a kind, a group) |
| reminder: | a standing reminder (reminder:<key>, text reminder.<key>): shown while the sum of its effects is above 0 (package 38: the Mordon bleeding x2, removed by the buy-out -1) |
| resist: | flat resistance to one damage type (resist:fire ...); never stacks, the larger wins |
| round_actions | added to the actions every new round of a combat begins with (package 87C, a hymn: -1) |
| shield_bonus | added to the bonus of the shield in the hand itself (queue task 65); two of them add up when untyped; nothing without a shield |
| shield_cells | AC cells a held shield covers: cells added (value >= 0) or removed (value < 0) (package 24 B2) |
| shield_off | above 0: the shield bonus does not count (after an attack with the shield, until the next round; package 87C) |
| short_rest_bp | extra BP gained by the short rest |
| short_rest_heal | added to the free heal of the short rest (after the 'larger of' rule) |
| size | the size itself (package 87C, a template): the word small / medium / large / huge in the note; the larger one of this and the race counts; write 1 |
| size_category | the character counts as this many size categories larger (package 89B); the largest value counts |
| size_step | so many steps of size up (1) or down (-1) (queue task 40): hit, AC, CMB, CMD and the dice of the weapons follow by themselves; the largest up and the largest down are added; the own size is no bonus |
| sleep: | the ability with this id does not work while this acts (package 87C, Thirst of the Alazar); write 1 |
| slots: | max spell slots of one circle (slots:1 ... slots:9, slots:0 = cantrips) |
| spell_armor_penalty_free | above 0: the armor adds no extra spell cost; the normal circle cost is paid (package 53, Magiya v dospekhah, owner Q383) |
| spell_cost | mana cost of every circle 1+ spell (never below 0) |
| spell_overload | overload gained by every cast (never below 0) |
| spell_price_discount | training subtracted from a new spell's price after the spellbook half; minimum 1 |
| spell_resistance | spell resistance (shown only, not a damage step) |
| spirit_max | max spirit |
| stat: | ability score (stat:str ... stat:cha): typed bonuses stack by the normal rules; the modifier and everything built on it follow |
| stat_guard | above 0: while HP and BP are above 0 only injuries lower a characteristic: a warning at the damage (package 91); write 1 |
| stat_max: | the most a characteristic counts as (stat_max:cha, a plain number, package 87C); the sum may be more |
| switch: | a choice rule switch (switch:at_negative_hp): the effect note is the value (package 36, switches.json) |
| temp_hp | own temp HP of the character (manual source rows, own feats / items; package 35, owner Q229): added on read, spent by damage after the 'by button' pool and before buff temp HP (counted in temp_hp_spent), cleared by the short rest; temp HP from an external effect is a status (temp_hp_left) |
| touch_shield | 1 = the shield bonus counts for the touch AC too (package 87A2) |
| weapon_die_step | so many steps of the weapon die alone, without a size (queue task 40; Effect.scope = which attacks: melee / ranged / natural / melee_natural); no addition to a size step of the same direction |

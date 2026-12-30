# Summons [OWNER 2026-11-26, 2026-12-07; package 48]

The owner decisions word for word as recorded by the chat assistant (package 48 text). Mechanism:
ARCH/mechanisms.md#summons. UI sketch: ARCH/summons_ui_memo.md (the windows are not built yet).

## Owner decisions 2026-11-26 [OWNER]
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

## Owner decisions 2026-12-07 (UI, for the memo only) [OWNER]
- Classic: the "Призывы" tab with the list; a card opens in a SEPARATE WINDOW.
- Lite: a small window per creature.
  - Left: the picture, under it the name and the HP with an editable HP bar.
  - Right: three tabs:
    - Защита: AC by side (AC zones), saves, CMD and the other defences;
    - Атака: CMB, melee / ranged attacks, the other offensive abilities;
    - Навыки.

## How it is built (package 48; readings marked with their question id)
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

## Playing a creature (package 89A; readings marked with their question id)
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

## The AC of a creature [OWNER 2026-12-25 20:18, 20:21, package 91, Q626 closed]
- The card: AC, touch, flat-footed and the tick "Loses Dexterity" (on by default; an old card has it on).
- On: from behind (the cells ac_zones.dex_loss_cells, as with a hero), flanked, frightened and the like = the flat-footed
  number. Not written = AC - the Dex modifier of the card (if positive) - every dodge; the Dex not known = the plain AC
  and the hint "write its flat-footed AC". A low Dexterity is not given back.
- Off ("elementals do not lose Dexterity at all"): the full AC on every side and in every state.
- A side written by hand wins. Parry only when somebody writes it (a side by hand or a row of "other defences").
- The hover of a side = the ladder of the enemy's rolls (defense_layers.md); the AC line has the ladders of flat-footed and touch.
- Examples: AC 15, Dex 16: behind 12; written 13: 13; tick off: 15. Alpha of level 1: 16, behind 14. Tests: model/test_p91_ac.py.

## A creature with things and a shared mode (package 89B)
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

## A bound animal [OWNER, the text of the Рейнджер, package 88 C2]
- An ability may bind one animal: a sample, one that is there, or an own one. A new bond frees the old animal.
- Its BAB, saves and maximum HP are not lower than half (down) of the owner's; the better number counts. A higher BAB raises its attacks,
  CMB and CMD when the card says its own BAB. Natural armor + level / 2 over its own; not at the touch.
- The bonus of the favoured enemy acts for it while the owner has it on.
- It is a companion (own actions) and does not run out. Its CR has to be below the level: warned. Once a month: words.
- Example: hero of level 6, BAB 6, Fort 5, 48 HP; the wolf (13 HP, AC 14): BAB 3, HP 24, AC 17, touch 12. Tests: model/test_p88n.

## Morale and pain [OWNER 27 Dec 21:14, package 95.4]
- Two ticks on the card, both OFF at first. "Мораль действует": the morale bonus of the HERO, as it acts on him now (only in
  combat), on every roll of the creature. "Боль действует": its OWN pain, a number the player sets, -1 for each on every roll.
- Rolls = attack, damage, saves, skills, CMB; never AC, CMD, speed. The pain of the hero never acts on it. From HP below 0 a
  creature gets no pain by itself (Q701).
- Example: bite +4, damage +1, Fort +3; the hero's scale 4 in combat (+2), pain of the creature 3: morale alone 6 / 3 / 5; both
  3 / 0 / 2; out of combat with both 1 / -2 / 0. Tests: model/test_p95_mind.py.

## Examples (tests: Wp_claude/tests/model/test_pkg48b.py)
- A card with HP 13: damage 20 -> -7 (red, kept); heal 5 -> -2; heal 100 -> 13.
- Lifetime 3: tick -> 2, tick -> 1, tick -> inactive + reminder; the card stays.
- Companion: HP "6 + 2 * level": owner level 1 -> 8, level 4 -> 14; AC 13 + barding armor 2 = 15; bite 1 + BAB
  (= level) -> 2 / 5.

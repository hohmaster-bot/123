# Progression

## Level up [OWNER]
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

## Weapon mastery
See weapons.md (full rules). Training cost = (30+5X)*difficulty*scale per grade.

## Spell mastery [OWNER]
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

## Class system v0 (package 25) [OWNER consent, package 25 B; ASSUMPTION values marked]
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

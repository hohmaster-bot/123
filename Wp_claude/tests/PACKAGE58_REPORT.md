# Package 58 report: combat and tab details (roadmap P53)

Branch `Rework`. Owner text: "PACKAGE 58 — COMBAT AND TAB DETAILS" (the roadmap P53 of GAPS_50) plus the owner rule
of 2026-12-09 (a spell status of more than 20 rounds is put on until ended). The attack list math, the maneuvers and
P9 touch mechanics, so the FULL break_check was run once at the end.

## Part 0: look (before the package)
1. GP20 pressure: the morale scale was stored (Character.morale_scale) and read by derived_view.morale_bonus, but no
   command set it and nothing in the window showed it.
2. GP21 injury heal: `remove_injury` existed, no button reached it; RULES/injuries.md: healing is a d12 <= RL roll
   made at the table, no OT price; a permanent injury is narrative.
3. GP22 add an item: package 52 gave a name prompt plus the long items_own form only.
4. GP24 skills: SkillsPage was not removable and had no Sources; the skill bonus had no source rows.
5. GP26 trigger notes: shown (unhandled ones, package 36) in the reminders block, without Remove and without the
   source.
6. GP27 / GP62: the views `attacks` (AttackView: to_hit_lines, damage_lines, crit_range, crit_mult, lucky, dice ...)
   and `maneuvers` (ManeuverView: weapons with to_hit / damage / CMB, reasons, cost) were used by no window; the combat
   tab showed "unarmed +N (dmg)" buttons from the active attacks of statuses.
7. GP30: tuple warnings (choice groups, needs, levels) were never shown; the catalog PageWindow ignored warnings and
   the combat block would raise on a tuple warning.
8. GP12b / GP69 / GP60: the tabs block did not read the topic "catalogs" (an own training appeared only after
   "show locked" off / on); the module column and the locked text showed ids ("ranniag", "magic_body"); every
   "not enough training" was the general `rule_refused`.
9. Found on the way: the status window "Раунды..." button never showed (it compared `row.rounds` with the tick
   constant); fixed in P9.

## Done
- P9 (owner 2026-12-09, RULES/buffs.md "Long spell statuses" [OWNER]): a status from a spell whose duration is more
  than 20 rounds (constant `tick.spell_until_ended_over` = 20) is put on until ended; the hover says
  "длительность: <the spell text> (условно бесконечно)"; 20 rounds keeps the timer, 21 is until ended. Haste
  (1 round / level): a timer up to caster level 20, until ended from 21. Mage Armor (1 hour / level) level 3 =
  1800 rounds: until ended. The spell status form shows the rule before Apply.
- P1 GP20: `set_morale` (value or delta; only in combat, refused out of combat; clamped to -10..+10 with a warning);
  the pressure row under the round in the combat tab: −1 / +1 / "Задать…", the bonus and the mood ("Мы проигрываем!" /
  "Мы побеждаем!"), the hover names the stored scale and the effects.
- P2 GP21: Injuries tab "Травма вылечена" (remove_injury; the hover gives the RL to roll); a permanent injury warns.
  The OT refusal says "Не хватает ОТ: нужно N, есть M".
- P3 GP22: "Добавить предмет" opens a short form (name, weight, quantity, place bag / pouch / base, slot).
- P4 GP24: skills Remove and "Источники" (ranks, the ability, the tier, the armor, every typed bonus by record).
- P5 GP26: a reminder note has "Убрать" and the hover "Источник напоминания: <name>" (delete_trigger_note; undo).
- P6 GP27 / GP62: the attack list of the combat tab (wp/app/attack_rows.py, wp/ui/attack_list.py): per attack the
  button "<name> +N" (use_attack: the quick weapon button stays; "Безоружный +N"), the damage with the dice of the
  character's size ("урон 1d4+3"), "крит от 19, ×2", the type; hovers name every line and its source (BAB, the
  ability, size, the item, the weapon group, the morale scale); maneuvers with the numbers per weapon and the price.
  No dice rolled.
- P7 GP12b / GP69 / GP60: the Training tab refreshes after a catalog change; the locked state and hover name the
  needed ability, the module column the module name, the locked Buy names the training; every training payment
  refuses with its own reason `not_enough_training` ("Не хватает тренировки: нужно N, есть M").
- P8 GP30: pack Add / class warnings are shown in the window (catalog window, combat block, level up, purchase
  dialog), groups and abilities by name.

## Numbers (tested, by hand from RULES)
| Case | Expected |
|---|---|
| Spell status 20 / 21 rounds | timer 20 / until ended |
| Pressure +1 x3, -1, set 7, set 12 | 3 (+1), 2 (+1), 7 (+3, "Мы побеждаем!"), 10 (warned) |
| Klementin dagger, pressure 7 | "Кинжал +3", "урон 1d4+3", "крит от 19, ×2"; after one attack "Кинжал -2" |
| BAB 5, Str 16, longsword +1, long swords grade 6 | to-hit 10, damage 4; small 11, dice 1d6 |
| Str +1 / a 2nd reaction with 100 training | refused: need 150 / 400, have 100 |
| know_magic of Klementin | ranks 1 + Int 2 + advanced 3 = +6 |

## Tests and breaks
- `python Wp_claude/tests/run_all.py` (run in this session after the last code change): suites 186, passed 186,
  failed 0; test_p47 was tightened after it (below) and rerun alone: passed. New suites: tests/model/test_pkg58a.py
  (13 cases, P9), test_pkg58b.py (18 cases, P1 / P2 / P4 / P5 / P7 / P8), test_pkg58c.py (5 cases, the attack rows),
  tests/ui/test_p58.py (8 cases; the dark screenshots tests/ui_shots/combat_pressure_dark.png (the pressure control),
  combat_attacks_dark.png (the attack list), injuries_tab_dark.png (the injuries tab)).
- `python Wp_claude/tests/break_check.py` FULL run (this package changes mechanics: the attack list numbers, the
  maneuvers, the 20-round rule): entries 1032, caught 1028, missed 4. Three were entries whose search text this
  package moved (p42-spell-remove, p50-source-prefix, p56-spell-hover): patterns updated, rerun: caught. One real
  miss, p47-ui-ask: test_p47 counted ANY new message as "asked", and since P8 the warnings of a command are messages
  too; the test now looks for the question text itself, rerun: caught. Before the full run p35-page-topics,
  p36-race-price and p40-pack-pay were updated to the changed lines. New: breaks/pkg58.py (34 entries, all caught).

## Changes to old rules
- RULES/buffs.md: new section "Long spell statuses" [OWNER 2026-12-09] (a spell status of more than 20 rounds is until
  ended).
- The refusal for too little training is `not_enough_training` (was `rule_refused`); `training_locked` names the
  training only (the condition is in the list); `not_enough_ot` gives the numbers.
- Retargeted tests (not weakened): test_pkg56a entangle timer (level 2 = 20 rounds keeps the timer), test_p50 (the
  OT text with the numbers), test_p52 (the short item form), test_pkg39c / 40c / 41e / 42c / 45a
  (`not_enough_training`), test_p37a (the ability name instead of the id).

## Assumptions
Q420 (only spell statuses follow the 20-round rule), Q421 (a large character sees the medium dice), Q422 (the heal
button: no OT, no roll; a permanent injury warns), Q423 (no "use" button for a maneuver), Q424 (a race lock named by
its module).

## Open questions (ids)
New: Q420, Q421, Q422, Q423, Q424 (assumptions). Closed: none.

## Still open / not done
- P54 = package 59 (Sources and hovers of parameters) and package 60 (the Russian package) not started, as asked.

# Package 61 report: rules sync with the owner's answers (the old rule documents, 2026-12-10)

Branch `Rework`. Owner text: "PACKAGE 61 — RULES SYNC WITH THE OWNER'S ANSWERS (old rule documents, 2026-12-10)".
This package changes mechanics (comfort max, spirit max, the heavy load, the balance on ability damage), so the FULL
break_check was run once at the end, and run_all once at the end (the owner's test budget: during the work only the
suites of the changed parts).

## Part 0: look (before the package)
1. Comfort max: `wp/core/training.py` comfort_max = 5 + 5 x level (constants training.comfort_max_base / _per_level);
   RULES/resources.md "Comfort" said the same. The red chip over the max exists (resources block, tube_logic.over_max).
2. Base slots: stored 5 (training.base_start), the rule set Ranniag +3 (mechanics.json effect base_slots 3).
3. Parry: RULES/defense.md proficiency light 2 / medium 4 / heavy 6 (+ odd levels, tower shields, mastery).
4. Spirit max: `derived_view.spirit_max` = max(0, 5 + 5 x Cha mod) + bonuses (spirit.base / spirit.per_cha).
5. Attention per cycle: `derived_view.attention_per_cycle` = 1 + level // 3 + drives of level 4+ (+ effects):
   exactly the owner line, RULES/narrative.md the same.
6. Load: light / heavy ("Нагрузка") / overload. The dodge cap +2 (ac.encumbrance_dodge_cap) and the -10 ft
   (speed.encumbrance_ft) applied ONLY above the maximum (overload); the armor check penalty had no load part.
7. Ability damage: `Ability.damage` (current only) and `Ability.permanent` (max and current, RULES/stats.md "permanent
   damage"); changed only by the editor command `edit_ability`; the sheet editor form had only "основа" (no window
   path for ability damage at all).
8. Caster level: every formula reads `ch.level` (spell_damage, spell status rounds, formula variables, summons); the
   pain penalty is only the roll modifier of the damage roll. Nothing lowers the caster level by pain.
9. Injuries tab: take / heal / effects; no rule links anywhere.

## Done
- **Answer 1, comfort max 10** (commit "Package 61 P1"): constant `training.comfort_max` = 10 replaces
  comfort_max_base / comfort_max_per_level; effects "comfort_max" and the stored bonus still add; the exchange rate
  unchanged (1 comfort = 5 + 5 x level). Over 10 stays the red chip, never blocked. Sources row «Максимум комфорта
  (правило)»; the hover rule line «10 на любом уровне, меняется классом, расой, предметами».
- **Answer 2, base slots**: no change; tests that a new character has 5 and Ranniag gives 8.
- **Answer 3, parry**: no change (RULES/defense.md got the owner line).
- **Answer 4, spirit max = (level + Cha MODIFIER) x 5** (commit "Package 61 P1"): constant `spirit.multiplier` 5
  replaces spirit.base / spirit.per_cha; never below 0 first, then the bonuses, the total never below 0 (Q33 order
  kept). Sources row «(уровень + мод. Хар) × 5». At level 1 the new formula equals the old one ((1 + m) x 5 =
  5 + 5m), so only characters above level 1 change. No RULES or class text says "the Cha score" (the old document
  «(ЛВЛ+ХАР)*5» is the formula the owner confirmed as the modifier): no question needed.
- **Answer 5, attention**: checked, exactly so; tests.
- **Answer 6, the heavy load** (commit "Package 61 P2"): `load_view.heavy_load` = above the light threshold (the
  load up to the maximum, and above it). It gives: Dex + dodge at most +2 (the AC input), speed -10 ft, and the new
  armor check penalty part `load.heavy_armor_penalty` -2 (`derived_view.load_skill_penalty`) on the skills that take
  the armor penalty. The Sources name «Тяжёлая нагрузка»: a skill (its own row next to the armor row), the speed,
  every AC cell where Dex counts (the dodge row uncapped + the cap as its own row, the rows still add up).
- **Answer 7, ability damage lowers the balance** (commit "Package 61 P3"): `edit_ability` lowers the current
  balance by 2 x the damage points gained (`balance.per_ability_damage`) and 3 x the drain (permanent) points gained
  (`balance.per_ability_drain`); the balance floors at 0, no pain, no OT (Q440); a restore gives nothing back; the
  journal entry keeps `balance_lost`. Window path: the sheet editor (editor mode) has 12 new fields «Сила (урон)» ...
  «Харизма (истощение)» (forms.json, a data line; the label words form.field.ability_damage / _permanent).
- **Answer 8, caster level**: checked, nothing lowers it; tests (level 5, pain 6: caster level 5, 5d6).
- **Answer 9, injuries and rule documents** (commit "Package 61 P4"): `wp/app/data/rule_links.json` (the owner edits
  it: a list of tab -> title -> url) read by `wp/app/rule_links.py` (a broken entry or file is skipped, never an
  error); `wp/ui/rule_links_ui.py` adds the buttons: Injuries «Правила травм» (document 1l4K...), combat «Правила
  боя» (13IL...), Inventory «Правила предметов» (1iAI...); the hover «Открыть документ правил в браузере: <url>»; a
  click opens the address in the system browser. Any other tab id in the file gets its button too (every tab page).
  Not built (the owner: the player handles it): balance by a check or spirit, self-hypnosis, OT by checks or item
  destruction, first aid, alignment / humanity, the 25-point buy; written into RULES/injuries.md.

## Numbers (tested, by hand from RULES)
- Comfort max: level 1 / 3 / 7 -> 10; effect +2 -> 12; 13 of 10 -> red, a fight gain 9 + 4 -> 13 not refused; the
  rate at level 3 -> 20.
- Spirit max: level 1, Cha +1 -> 10; level 3, Cha +2 -> 25; level 1, Cha -2 -> 0; level 1, Cha -2, bonus +3 -> 3;
  the demo (level 2, Cha 12) -> 15 (was 10).
- Base slots: 5; Ranniag -> 8.
- Heavy load (Str 10: light 59 L, maximum 109 L): 59 L -> speed 20, dodge +4, climb 0; 80 L -> speed 10, dodge +2,
  climb -2, with armor -3 -> -5, a skill without the armor penalty 0; 120 L -> the same, not twice.
- Ability damage: balance 10, damage 1 -> 8; drain 1 -> 7; damage 2 + drain 1 -> 3; balance 1, damage 1 -> 0 (pain 0,
  OT 0); damage 3 then restored to 1 -> 4; the sheet editor form: Str damage 1 -> 8, then Dex drain 1 -> 5.
- Attention: level 2 -> 1; level 3 -> 2; level 7, drives 4, 5, 3 -> 5. Caster level: level 5, pain 0 / 6 -> 5, 5d6.

## Tests and breaks
- `python Wp_claude/tests/run_all.py` (run in this session on the final code): suites 194, passed 194, failed 0.
- New suites: tests/model/test_pkg61a.py (14 cases), test_pkg61b.py (11), test_pkg61c.py (11), tests/ui/test_p61.py
  (4; the screenshot tests/ui_shots/rule_links_injuries_dark.png, dark only).
- Old tests retargeted to the owner answers (not weakened): core/test_training (comfort max 10), test_pkg20 (the
  constant spirit.multiplier), test_pkg38c (replace the constant training.comfort_max), test_pkg59a (comfort Sources
  10), ui test_p40a (the comfort row 3 / 10), ui test_resources (the demo spirit 7 / 15). Generated docs rebuilt:
  RULES/index.md, REVIEW_PACK/RULES_PACK.md, TRANSLATION_TODO.md.
- FULL `python Wp_claude/tests/break_check.py` (the package changes mechanics): entries 1086, caught 1085, missed 1.
  The missed one, `spirit-floor-after-bonus` (breaks/model.py), searched the old spirit line (5 + 5 x Cha mod), which this package
  replaced; its pattern now breaks the floor in `spirit_base` (suites test_pkg9 + test_pkg61a) and the rerun of that entry
  caught it (entries 1, caught 1, missed 0). New breaks/pkg61.py: 20 entries, all caught.

## Changes to old rules
- RULES/resources.md "Comfort": the max 5 + 5 x level -> 10 (owner). "Spirit": 5 + 5 x Cha mod -> (level + Cha mod)
  x 5 (owner). "Balance": the ability damage line.
- RULES/gear.md "Weight": the dodge cap +2 and the -10 ft now start above the light threshold (they started above
  the maximum), plus the armor check penalty -2 (owner, the old document "Нагрузка").
- RULES/stats.md: the new section "Ability damage lowers the balance".
- Lines [OWNER 2026-12-10] without a rule change: defense.md (parry), gear.md "Base" (5 slots, +3 Ranniag),
  narrative.md (attention), spells.md (caster level), injuries.md (monitor only, the links, not built).
- Constants: training.comfort_max_base / _per_level -> training.comfort_max; spirit.base / spirit.per_cha ->
  spirit.multiplier; new load.heavy_armor_penalty, balance.per_ability_damage, balance.per_ability_drain. A character
  file that overrode a removed constant loses that override on load (D1, no migrations).

## Assumptions
Q440 (drain = the permanent damage; the balance floors at 0 without pain / OT; only a rise counts; the sheet editor
is the only window path), Q441 (the heavy load from the light threshold; above the maximum the same, not twice;
armor penalty reductions only on the items part; crafting skills take no load penalty), Q442 (the button titles
«Правила боя» and «Правила предметов»).

## Open questions (ids)
New: Q440, Q441, Q442 (assumptions). Q439: the comfort and parry parts answered by the owner (recorded in
ARCH/decision_log.md); the ББМ / БЗМ part stays open.

## Still open / not done
- A play button for ability damage outside the editor mode (Q440 d).
- The light / grey-blue screenshots regenerated by older tests are not committed (owner package 39: dark only).

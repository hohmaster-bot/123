# Stat damage [OWNER]

- Ability scores can take damage: shown "current/max", e.g. Str 17/18 after a ghost drains 1 (was 18).
- Damage to a stat lowers the CURRENT value only; max stays. It can be restored (short rest: 1 BP restores 1 point, see rest.md).
- Some curses and injuries deal PERMANENT stat damage: they lower the MAX AND the CURRENT value by the same amount
  [OWNER, corrected] (e.g. Con max -1 and current -1). This is what makes them a
  permanent injury (injuries.md): not healed by normal means, narrative removal only.
- Derived values (HP, balance, saves, skills) use the CURRENT stat value.
- Tests: Str 18/18, drain 1 -> 17/18; short rest 1 BP -> 18/18; permanent damage 1 on 18/18 -> 17/17;
  Str 18 with damage 3 (15/18), permanent damage 1 -> 14/17 [OWNER].

## Stats line colours [OWNER 2026-12-14, package 63, Q443 closed: "keep as built"]
- The stats line of the identity block («Сил 11, Лов 10 ...»): the RACE part counts as the base (Рагмал Хар 13 - 2 =
  11 and Вын 9 + 2 = 11 in the normal colour); red = damage, drain or a negative non-race bonus; green = only positive
  non-race bonuses. The tab «Характеристики» shows the race in its own column.

## Ability damage lowers the balance [OWNER 2026-12-10, package 61]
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

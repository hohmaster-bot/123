# Stat damage [OWNER]

- Ability scores can take damage: shown "current/max", e.g. Str 17/18 after a ghost drains 1 (was 18).
- Damage to a stat lowers the CURRENT value only; max stays. It can be restored (short rest: 1 BP restores 1 point, see rest.md).
- Some curses and injuries deal PERMANENT stat damage: they lower the MAX AND the CURRENT value by the same amount
  [OWNER, corrected] (e.g. Con max -1 and current -1). This is what makes them a
  permanent injury (injuries.md): not healed by normal means, narrative removal only.
- Derived values (HP, balance, saves, skills) use the CURRENT stat value.
- Tests: Str 18/18, drain 1 -> 17/18; short rest 1 BP -> 18/18; permanent damage 1 on 18/18 -> 17/17;
  Str 18 with damage 3 (15/18), permanent damage 1 -> 14/17 [OWNER].

## Ability damage lowers the balance [OWNER 2026-12-10, package 61]
- The old document "Баланс": "Получение урона по характеристикам снижает баланс - на удвоенное число потерянных
  характеристик для ability damage и на утроенное для ability drain."
- Ability damage (the field "damage": the current value only) lowers the CURRENT balance by 2 x the points lost;
  ability drain = the PERMANENT damage of this file (the field "permanent": max and current) lowers it by 3 x
  (constants balance.per_ability_damage 2, balance.per_ability_drain 3). Only a rise counts: restoring the points
  gives no balance back. The balance floors at 0: no pain, no OT (assumption of package 61, Q440; the drain =
  "permanent" mapping is Q440 too). Where: the sheet editor (command edit_ability), the only place where the window
  records ability damage; the journal line names the balance lost.
- Tests: balance 10, damage 1 -> 8 (-2); drain 1 -> 7 (-3); damage 2 + drain 1 at once -> 3; balance 1, damage 1 ->
  0 (no pain, OT unchanged); damage 3 -> 1 (restore) -> balance unchanged.

# Package 49 report: owner decisions on the built classes + the logic audit

## Done
Part 1, the owner decisions (word for word in RULES/classes.md "Owner decisions [OWNER 2026-12-07, package 49]"):
- Q358 (a bug): the Колдун hate tokens are a counter with no max; the number "Зверь элдримансии: порог" = level.
- Q359: the Отступник "Фамильяр" = the Волшебник familiar (the spell discount 2 x level, Компетенция +3 / +1 per
  3rd level on the chosen skill, the chosen skill counted as specialized and advanced, Захват маны), from the
  Отступник level.
- Q360: Поле защиты gives the wizard himself deflection AC = overload while the field mark is on (effect condition
  `status_tag:field_mark`; every school mark status carries the tag).
- Q365 (a bug): the familiar skill counts as specialized and advanced. It is read through `Feat.choice_tier`; the
  stored tier is not changed. Клементин stays Кулинария +9.
- Q345-Q348, Q361-Q364: archived as is (ARCH/questions_archive.md "Moved in package 49").
- D-C3: a new mechanism, class ACTIVES (ClassActive, command `use_active`).
  - An active is a button on the reminders panel; its hover shows the live numbers (DC, damage, charges left, caps)
    and the reason it cannot be pressed.
  - Pressing it does, in order: spend a feat charge or pool, drop a status (by id or tag), set the overload, add
    the ability's own status.
  - A buff stays a standard status.
- Field mark: every Волшебник bond / creature / school ability was classified a / b / c (the table below).
  - The tick (zero initiative) drops the mark when the overload reaches 0.
- Magic tower: the 10 bonuses are base buff items "Башня волшебника: <name> (X)". Each takes X base slots;
  over the slots there is the usual over mark.
  - The old tower statuses are removed.
  - The tower note now says 1 -> 0, 2 -> 4, 3 -> 6.
- Контроль поля: an active.
  - It sets the overload to 4 and spends 1 cantrip charge.
  - It is refused at 0 cantrips; the hover shows the cantrips left.
  - It is not blocked after round 1.
- Professionalism BY NUMBER: packs "Профессионализм Волшебник 1..6" and "Профессионализм Колдун 1..6" (pack kind
  class_prof).
  - Buy pays 300 and adds 1 to the count; Add is free.
  - Pack N gives its abilities and adds the reminder note.
  - Warnings, never blocks: "N is not count + 1" and "count over the level".
  - The Training tab button for a class with its own professionalism takes the same path (the next number).
  - Клементин: exactly pack 1, training 1000 / 0.

Part 2, the audit: Wp_claude/tests/AUDIT_49.md (50 rows). Fixed in the audit:
- the summons rows ("Призыв X (N раундов)", red at HP 0) are now drawn in the statuses block;
- D-C3 on the three classes: the 25 Отступник secrets were plain "spend N energy" buttons with no hover; now they are
  actives with a hover showing their numbers;
- the stale tower note.

## Field-mark table
Kinds:
- (a) continuous while the mark / overload lasts, with the cap the text names;
- (b) one-shot: a button drops the mark and adds the ability's own status for the duration the text names;
- (c) a per-time limit as charges.

"Not named" = the text names no cap or duration, so none was added (owner: "No cap or duration named: none added").

| ability | kind | cap or duration (quoted) | built as |
|---|---|---|---|
| Магический клинок | a | "Максимальный бонус зачарования равен кругу волшебника" | numbers overload / overload / 2; the circle cap stays text (the circle is not a sheet number, Q366) |
| Магическое сдерживание | a | "Бонус не может превышать уровень волшебника" | effects AC and CMD luck = min(overload, level) |
| Поле искажений | a + c | save bonus = overload: cap not named; "не чаще раза за сессию" | effect save = overload; usage 1 charge, manual (session) recharge |
| Бункерная защита | a | "Максимальное число ... равно удвоенному бонусу к КД от доспеха" | number bunker = overload; the cap stays text (Q367) |
| Поле защиты | a | "Пока у Вас есть метка магического поля" (cap not named) | deflection AC = overload while a field_mark status is on (Q360) |
| Длань призывающего | a | "Пока у Вас есть метка" (not named) | text |
| Кислотная тюрьма | a | "до числа, равное своей перегрузке суммарно" | text + the DC number (school DC) |
| Поле аналитики | a | "равные или ниже Вашей перегрузке" | text |
| Нервный тик | a | "Этот штраф пропадает, когда Вы теряете метку" | text |
| Хаос битвы | a | not named | text |
| Иллюзорная копия | a | "Максимальное число иллюзий равно Вашей перегрузке" | number copies = overload |
| Поле не-смерти | a | "число хитов, равное перегрузке" | text |
| Кровавая чума | a | "равное перегрузке" | text |
| Нечеловеческая мощь | a | "Пока у Вас есть метка" (not named) | the mark status with attack / damage + overload |
| Взрыв барьера | b | the effect is on an ally's damage; duration not named | active drop_mark (hover: school DC) + the hp_below_one trigger; the ally effect stays text (Q369) |
| Шаг через измерения | b | "До конца боя" | active drop_mark + status volsh_step_origin until end of combat |
| Предсказанная фортуна | b | "Броски существуют до конца боя" | active drop_mark + status volsh_fortune_rolls until end of combat |
| Подавление боли | b | "до конца боя" (on an ally) | active drop_mark; the ally effect stays text (Q369) |
| Дождь магии | b | instant, not named | active drop_mark |
| Поход по кошмарам | b | "на число раундов, равное удвоенному кругу" | active drop_mark; the duration by the circle stays text (Q366) |
| Старение | b | "метку, равную удвоенному кругу" (on the target) | active drop_mark; text (Q366, Q369) |
| Неостановимое чудовище | b | "Эффект длится число 5 раундов" | active drop_mark + status volsh_unstoppable, 5 ticks |
| Стабильная магия | c | "Один раз за бой" | active "stable": spends the charge (refilled at combat start), overload 0; hover = "(level + 1) / 2" |
| Исследование заклинаний | c | "одно заклинание ... в месяц"; "Раз в месяц" | pools 1 / 1, manual refill (Q370) |
| Вдохновение музы | c | "в месяц не может превышать удвоенный уровень" | pool 2 x level, manual refill (Q370) |
| Захват маны | c | "равное уровню ... перезаряжается как часть долго отдыха" | pool level, long rest |
| Резервуар магии | c | "количество маны, равное своему уровню" | pool level, manual |
| Контроль поля | active | "Это тратит число доступных ему кантрипов в день" | active: overload 4, spends 1 cantrip, refused at 0 |

## Audit summary
- 50 rows.
- OK: 37.
- Fixed: 11 (A22 tower note; A33 summons rows in the statuses block; A42-A50 the package 49 decisions, including
  A50: the 25 Отступник secrets as actives).
- Questions: 2.
  - A40, DIFFERS: training.md "ONLY class abilities" may reference professionalism, but it is a variable of every
    formula (Q373).
  - A41, MISSING: "Professionalism may also be a REQUIREMENT for activating items" is not built (Q374).
- The check script: Wp_claude/tests/review49/audit49.py.

## Tests and breaks
- New suites:
  - model/test_pkg49a.py: 10 cases.
  - model/test_pkg49b.py: 7 cases.
  - ui/test_p49.py: 2 cases.
  - Each case quotes the owner line.
- run_all (final, alone): suites 165, passed 165, failed 0. An earlier full run, made while the break check ran
  alongside, had ui/test_p35b fail once (journal timing); alone it passed 3 of 3 times, and the final run passed.
- break_check mode: NOT full (owner: "НЕ запускай полный break_check"). Only the touched entries ran:
  - prefixes p49, p48, p47, p46, p45, p44, p25, p15, p38-reroll-store, p37-train, p39-train, p33-remind,
    p27-training, p20-training;
  - plus every entry whose target file changed in this package (89 more).
  - Result: entries 285, caught 280, missed 5 on the first run. Fixes:
    - p43-doc-anchor, p43-doc-template: the doc test failed without a break (the Actives section template); fixed.
    - p45-q105-own: retargeted to pack_cmds (the old own-professionalism lines of buy_professionalism were dead
      code and are removed).
    - p45-vol-tower, p46-tower-number: a new case test_pkg49a tower-at-1 (the tower at professionalism 1 -> +0).
    - Rerun of these 5 plus the 14 progression_cmds entries: 19 of 19 caught.
- Before the run, every break pattern of the whole registry was checked to apply exactly once. 6 old entries whose
  text had moved were retargeted:
  - p45-vol-familiar, p47-cl-familiar, p48-choice-data: their text now appears twice, because the Отступник
    familiar has the same effects;
  - p48-choice-take, p49-hover-refused: the code line changed;
  - p48-sr-gold: Золотая магия moved to items.json.
- New breaks: Wp_claude/tests/breaks/pkg49.py, 26 entries (all caught).

## Changes to old rules
- Q105: for a class WITH its own professionalism, buying above the level is now a WARNING, not a refusal (owner
  "предупреждения, не блок"). A class without its own professionalism keeps the refusal.
- The old pack "Волшебник: профессионализм" (one option pack) is removed: there are now packs by number.
  - Package 46 counts: class option packs 27 -> 26; packs 54 in all (the test counts were updated).
- The tower bonuses are no longer statuses of the tower ability: they are 10 base buff items.
  - The test of package 45 / 48 for "Золотая магия" now uses the item.
- The 25 Отступник "spend unstable energy" manual triggers became actives (the same spend, plus a hover).
- Клементин: Кулинария is no longer promoted by hand (Q365: the familiar counts it as specialized); the build
  script and clementine.json were regenerated.

## Assumptions
- Mark drop at the tick: the text "Метка “магического поля” спадает, когда перегрузка достигнет нуля" is built as
  "at zero initiative, overload 0 drops every field_mark status" (Q368).
- (b) effects on others: "Этот союзник получает ..." is not a status of the character. The button drops the mark;
  the ally effect stays text (Q369).
- Monthly limits as manual pools: owner "(c) per-time limits ... as charges". The sheet has no month, so the refill
  is manual (Q370).
- Tower items: owner "бонусы/бафы/другое ... заложить туда бафы". Only the numbers the sheet has are effects; the
  rest is item text (Q371).
- Professionalism reminders: owner "each purchase = a reminder of the skills/spell line". The spell of the max
  circle and the Колдун DC +1 are reminder notes, not effects, because the circle is not a sheet number (Q372, Q366).

## Open questions (ids)
Q366, Q367, Q368, Q369, Q370, Q371, Q372 (Part 1); Q373, Q374 (audit).

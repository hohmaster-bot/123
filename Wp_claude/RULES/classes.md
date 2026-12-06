# Classes catalog [OWNER 2026-12-07, package 45]

Source texts of the owner (word for word, UTF-8): `Wp_claude/RULES/classes_src/` (koldun.txt, volshebnik.txt,
otstupnik.txt; reindzher, skaut, mekhanik: next packages). They are the source of the class rules: quoted, never
invented. Отступник is the class the owner calls "воин-маг". Mechanism: ARCH/mechanisms.md#class-catalog.

## Owner decisions [OWNER 2026-12-07]
- D-C1: digitize class abilities of levels 1-6 as a catalog, like races. Digitize: resources, buffs, counters, class
  abilities, professionalism, hit die. NOT needed: BAB / saves / mana / other-energy tables per level. The player
  types those himself; they are already editable, so do not build level tables. Abilities of level 7+ and options
  with a minimum level above 6 are out for now.
- D-C2: Колдун "Сила наследия" in the level table IS "Подход" (one ability, named twice). The player picks ONE of the
  9 approaches at level 1.
- Choice groups (approach, school, bond item, bond creature, secrets): each option is a single entry with a group tag
  and a "pick N" hint. The app WARNS and never blocks (the GM polices it).
- Digitizing rule (all classes): mechanical = anything that changes a number on the sheet or needs a counter (a pool
  with a max formula and +/- buttons, charges with max and recharge, a status / buff with effects, counters, formula
  numbers); text with a reminder (a trigger where an event exists) for battlefield effects (other creatures,
  positions, terrain, summons). The app never rolls dice and never automates outcomes.

## Structure
- Class entry (catalog kind classes, classes.json): name, hit die, class skills (skill ids), skill points per level
  (text "2 + Инт"), weapon / armor proficiency text, own professionalism (its text; its numbers are class numbers),
  typed_numbers (BAB / saves stay the typed values, D-C1), spellbook, and for Колдун the known spells table
  (spells_known). Taking it sets the class of the character (one class: another class is refused, the same skipped).
- Abilities: single catalog entries (kind class_abilities, class_abilities/core.json), each carrying its pools /
  charges / statuses / effects / triggers / rerolls / numbers, taken like a race ability with the source
  class:<class id>; field level = the class level that gives it, group / pick / min_level / needs / excludes for the
  warnings; repeatable options (Изучение магии, Зона помех) may be taken again (<id>_2 ...).
- Packs (packs/core.json, pack kind class_level): "<Класс>, уровень 1 (база)" = the class entry + the fixed level 1
  abilities; "<Класс>, уровень N" only where the level gives a fixed ability (Колдун, уровень 2 = Прямой контакт).
  A level that gives only a pick (Отступник 2, 4, 6: a secret) has no pack (assumption Q338).
- Warnings (view class, and the result of catalog_add / catalog_buy / pack_add / pack_buy): more options of a group
  than its pick allows; fewer (N more may be picked); an option above the character level; a missing "needs"; an
  ability held with one it takes away. Never a refusal.
- Formula numbers: named numbers an ability shows (approach DC ...), computed on read over level, stat modifiers,
  overload, professionalism (the purchases count) and pool:<id> (the current of a pool). Never stored.

## Колдун (koldun.txt)
- d4; class skills (Профессия is not a catalog skill: Q337); "2 + Инт"; proficiency text; own professionalism: the
  same buy_professionalism (300, Q333) at most <level> times; "Каждый нечетный раз ... повысьте КС Ваших заклинаний
  на 1; каждый четный - выучите заклинание на круг выше": numbers (professionalism + 1) / 2 and professionalism / 2,
  the spell DC number 10 + Хар + the odd bonus (+ circle).
- Level 1 (base): Заклинания и магическая энергия (text + numbers), Отбросить материалы (text: the bonus feat is not a
  catalog feat), Регенерация маны (alternative loot: text). Level 2: Прямой контакт (status, number level / 2).
- Подход (group koldun_approach, pick 1): 9 entries, each with both of its abilities; "КС спасброска составляет 10 +
  ХАР + половина уровня колдуна" = number 10 + cha_mod + level / 2 on the approaches whose text has a save
  (Тауматургия, Цераномансия, Гидромансия, Танатропия, Элдримансия). Тауматургия: pool barrier charges max "уровню
  колдуна/3 (округлить вверх)" = (level + 2) / 3. Экзомансия: pool temporary mana 2 x level refilled at the combat
  start, counter echo points, number echo / 5 (DC). Пиромансия: counter passion (number). Гидромансия: counter wave
  charges, zero-initiative reminder with a -1 button. Танатропия: counter harvest charges, zero-initiative reminder.
  Элдримансия: pool hate tokens with max = level (over the max = the beast condition), +1 / -1 buttons, the beast
  status (10 ticks, +5 ft speed). Геомансия, Сакромансия, Цераномансия: numbers and text.
- Known spells: the table is data; learning a spell of a circle whose known spells reach the table number costs
  double ("Превысив этот лимит, колдун тратит в два раза больше очков тренировок"; Q336).
- Восточный колдун: one optional entry (text); it warns when held with Прямой контакт ("Вы теряете способность
  «прямой контакт»").

## Волшебник (volshebnik.txt)
- d4; the text gives no class skills, skill points or proficiency (Q337); spellbook (50%: the class spellbook flag);
  5 cantrips a day = 5 charges, refilled by the long rest; bonus language (text).
- Связь с предметом (group volshebnik_bond_item, pick 1): 5 categories x 3 abilities. Overload-scaled bonuses read the
  CURRENT overload (buffs.md "Value from the current overload"): Бижутерия "Магическое сдерживание" luck bonus to AC
  and CMD = min(overload, level); Посох "Поле искажений" saves + overload, Резервуар магии pool max level; Доспех
  "Бронированный маг" armor skill penalty smaller by level / 2; Оружие numbers (overload, overload / 2, level / 2);
  Книга "Стабильная магия" one charge per combat.
- Связь с существом (group volshebnik_bond_creature, pick 1): Фамильяр (spell price discount 2 x level, pool Захват
  маны max level by the long rest, number 3 + level / 3), Муза (numbers), Аватар (max HP + level).
- Магическая школа (group volshebnik_school, pick 1): 8 schools; the mark "магического поля" is a status (an On
  button); "КС как 10 + интеллект + перегрузка" = number; Превращение: the mark gives attack + overload and a
  situational damage + overload (natural attacks; "заряд поля" read as the overload, Q340).
- Professionalism (one entry, not tied to a level): Научное колдовство, Контроль поля (text); Магическая башня "+2
  слота базы за каждый вложенный профессионализм" from the second purchase = base slots 2 x professionalism once
  professionalism >= 2 (Q339), shown also as the separately marked number; the tower bonuses are statuses (On while
  in the tower; Лаборатория +1 to linguistics / magic devices / magic art, Серебряная магия +1 saves).

## Отступник (otstupnik.txt)
- d6; class skills (Профессия: Q337); "2 + Инт"; no armor; spellbook; 5 cantrips a day (charges); no own
  professionalism (the 300 option).
- Нестабильная энергия: pool max level + Int mod (manual: "не восстанавливается самостоятельно"); "раз в день ...
  восстановить ... модификатору интеллекта" = one charge by the long rest and a button gain_pool int_mod;
  "сопротивление магии 10 + его количество нестабильной энергии" = effect spell_resistance 10 + pool:unstable;
  "перенести любое количество своей свободной маны в нестабильную энергию и наоборот" = command transfer_pool_mana
  (above the max refused, Q335).
- Магический секрет (group otstupnik_secret, pick 3 + level / 2: three at level 1, then one at each even level):
  every secret with a minimum level <= 6 (41: the main list + Импровизация, Изучение магии продвинутое, Опутывающая
  атака, Упрощение заклинаний продвинутое); a secret that spends unstable energy has a -N button; statuses for
  Магическая точность (insight + Int mod to attacks), Магический щит (shield + Int mod to AC), Теневая вуаль (+5
  stealth); numbers for the damage dice and the scaling.

## Assumptions of package 45
Q335 transfer above the max, Q336 the double price, Q337 class skills, Q338 packs, Q339 the tower slots, Q340
Превращение, Q341 "в день" = the long rest, Q342 one entry per option, Q343 durations, Q344 implicit needs
(OPEN_QUESTIONS.md).

## Tests
- tests/model/test_pkg45b.py (structure, warnings, packs), test_pkg45c.py (Колдун), test_pkg45d.py (Волшебник),
  test_pkg45e.py (Отступник): numbers by hand from the quoted owner lines.

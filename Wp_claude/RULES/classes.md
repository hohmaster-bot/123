# Classes catalog [OWNER 2026-12-07, package 45]

Source texts of the owner (word for word, UTF-8): `Wp_claude/RULES/classes_src/` (koldun.txt, volshebnik.txt,
otstupnik.txt; reindzher, skaut, mekhanik: next packages). They are the source of the class rules: quoted, never
invented. Отступник is the class the owner calls "воин-маг". Mechanism: ARCH/mechanisms.md#class-catalog.

## Owner decisions [OWNER 2026-12-07]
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

## Owner answers [OWNER 2026-12-07, package 46]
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

## Owner decisions [OWNER 2026-12-07, package 49] (word for word)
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

## Owner answers [OWNER 2026-12-08, package 51] (word for word)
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

## Owner decisions [OWNER 2026-12-08, package 54] (word for word)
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

## Owner answers [OWNER 2026-12-14, package 63] (QUESTIONS_RC.md: "keep as built", the owner did not object)
- Q368: the mark «магического поля» drops when the overload reaches 0 at the zero initiative tick (or by «Стабильная
  магия»); typing the overload 0 by hand does not drop it. Kept as built.
- Q369: the one-shot wizard abilities whose effect is on another creature (Взрыв барьера, Подавление боли, Дождь
  магии, Старение): the button drops the mark only; the effect on the ally / enemy stays text. Kept as built.
- Q371: the 10 tower bonuses are shipped base items; only the numbers the sheet has are effects (Лаборатория,
  Серебряная и Золотая магия); the rest are names / text. Kept as built.
- Q394: metamagic changes the circle and the mana (+2 per circle); Quicken does not change the overload (2 actions);
  Heighten does not raise the DC. Kept as built (spells.md "Metamagic").

## Structure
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

## Колдун (koldun.txt)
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

## Волшебник (volshebnik.txt)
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

## Отступник (otstupnik.txt)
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

## Assumptions
Package 45: Q335 transfer above the max, Q336 the double price, Q338 packs, Q340 Превращение, Q341 "в день" = the long
rest, Q343 durations, Q344 implicit needs: confirmed as is by the owner (package 46; ARCH/questions_archive.md).
Package 46: Q345 how the options were cut, Q346 professionalism skills without class lists (OPEN_QUESTIONS.md).

## Tests
- tests/model/test_pkg45b.py (structure, warnings, packs), test_pkg45c.py (Колдун), test_pkg45d.py (Волшебник),
  test_pkg45e.py (Отступник): numbers by hand from the quoted owner lines; test_pkg46a.py (the cut options, the option
  packs, the owner answers Q337 / Q339).

## The card "Professionalism" and the wizard's tower [OWNER 2026-12-24, package 86]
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

## One press of an ability [OWNER 2026-12-24, package 87A2 A]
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

## Механик (mekhanik.txt) [OWNER 2026-12-25, package 89B]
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

## Options by points (package 89B)
- A choice group whose options have a price (points) and a limit (a formula, also "one more at 4, 7 ..."): the exoskeleton
  4 + level points, the inventions 1 + level. Data: the entry (group, pick, points, limit, repeatable) and
  wp/app/data/option_groups.json (how the window groups them, which status marks the set as used, for good or not).
- Too many points or copies are said, never refused. A change is one command (change_options) and one step of the undo.
- The exoskeleton: free in the creation and until its first start; after it a change that DROPS something costs 2 time points,
  adding is free. An invention is for good: only the editor mode takes it back.
- The first talent of a branch brings its base ability; the last one taken away takes it along.
- Tests: model/test_p89b_mekhanik, ui/test_p89b_ui.

## What was only words [OWNER 2026-12-25, package 91]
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

## The families and the orders of Годбаунд [OWNER 2026-12-25, package 87C T]
- «Жажда» of the Алазар: the button «Выпил кровь» marks the cycle. «Конец цикла» without the mark puts «Жажда» on by itself and
  says so; with the mark it only takes the mark away. Drunk while thirsty: it goes at once. While thirsty the fencing, the given
  steps of the group and the buttons with spirit do not work; the bite and Dexterity 18 stay. A new character is not thirsty.
- «1 БП вместо короткого отдыха» (Хенок): what a short rest gives, for 1 BP. Tests: model/test_p87c_templates.

## Скаут (skaut.txt) [OWNER 2026-12-24 / 25, package 88 B]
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

## Рейнджер (reindzher.txt) [OWNER 2026-12-24 / 25, package 88 C]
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

## All classes are common [OWNER, package 93]
No class, class ability or pack of a class carries a rule set: every class is offered in all three. Only things and templates belong to
Годбаунд; weapon groups, shops, armor and races keep their module.

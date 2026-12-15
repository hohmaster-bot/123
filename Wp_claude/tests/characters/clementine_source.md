# Клементин: owner data (package 47 P3, word for word from the package text, 2026-12-07)

The owner will play this character; build it and use it in tests. The save file clementine.json is made by
make_clementine.py through the normal commands (catalog takes, purchases, spells), never written by hand.

Owner data:

"Клементин" («Клем» Кронцель), level 1, Волшебник, school Трансмутация (Превращение), race Рагмалец (take the Ragmal race abilities from the catalog). Rule set: Ранниаг (ASSUMPTION: Ragmal is a Ranniag race; if not, Классик; say so in the report).
Stats after the race changes: Сила 11, Ловкость 10, Выносливость 11, Интеллект 14, Мудрость 10, Харизма 11.
Training spending (1000 total, must end at 0 left):
Group	Purchase	Cost
Особое	Грамотность	100
Класс	Профессионализм 1	300
Спец	Кулинария	0 (бонус фамильяра, выбрал навык Кулинарии)
Прод	Обработка дерева	40
Прод	Концентрация	60
Прод	Магия	80
Прод	Искусство магии	100
Магия	Круг 0 x7	56
Магия	Круг 1 x13	169
Оружие	Владение руками (Стиль ML)	50
Навыки	Ранги I (прод) x3	45
Circle 0 spells at start: Daze, Message, Spark, Detect magic, Detect poison, Arcane Mark, Prestidigitation (owner wrote "Prestigination").
Circle 1 spells at start: Sleep, Color Spray, Grease, Obscuring Mist, Enlarge Person, Magic Weapon, Mage Armor, Magic Shield, Protection from Evil, Vanish, Liberating Command, Burning Hands, True Strike.
The spell for the professionalism: Expeditious Retreat (circle 1).
Bond creature: Фамильяр (the familiar's skill bonus went to Кулинария). Bond item: посох (the staff, from the owner's sheet).
Owner 2026-12-15 (package 65, UI/DESIGN_SYSTEM.md L4): «Связь с предметом у клементина это посох, а связь с существом - это фамильяр. нету у него связи с книгой, есть стандартная как и у всех волшебников». The mage's book of the sheet is the standard Volshebnik spellbook, an item, not a bond.
Values from the owner's Google sheet, read by the chat assistant; use them as EXPECTED numbers in the tests: HP 4/4, Spirit 5/5, Mana 8/8, BP 1/1, Balance 4/4 (restore +1), HP per 1 BP +6; Fort +2, Ref 0, Will +2; BAB 0, CMB 0, CMD 10; AC 10, touch 10, flat-footed 10; Speed 20; Initiative 0; languages Mordon (native), Lutz; skills Cooking III +9, Carpentry III +6, Concentration +3, Spellcraft +6, Arcana +6; weapons: a stick and fists; other: mage's book, magic components.

Rules for this part:

Where a purchase's price in the app differs from the owner's table, or a computed number differs from the sheet, do NOT force it. Record each difference as an open question with both numbers.
Never invent missing data (drives, courts, quirks from the sheet: leave them out and list them in the report).

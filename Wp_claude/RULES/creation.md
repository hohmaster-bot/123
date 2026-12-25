# Creation of a character [OWNER 2026-12-23, package 82]

The window «Создание персонажа»: trying races, classes and purchases is its point ("Что бы поиграться и выбрать
нужное"). Mechanics: ARCH/creation.md. Numbers per rule set: `wp/rules_data/creation.json`.

## Start per rule set [OWNER]
| Rule set | Training | Money | Scores | Letters |
|---|---|---|---|---|
| Ранниаг | 1000 | 20 МЗ | 6 rolls of d6+8, placed in any order (or typed) | illiterate until bought |
| Классик | 1000 | 0 | typed | reads |
| Годбаунд | 1000 | 0 | typed | reads |

- Level 1 by default. Above 1: the HP rolls are typed by the player; the training of the level-ups (100 x level) is
  offered to be added. The program never rolls dice.
- Legacy points: the player changes money, training, level or a characteristic by hand and writes the rest into the notes.

## Choices [OWNER]
- A draft is a list of choices. Any of them can be changed at any time; a purchase taken away frees its training.
- Another race or class builds the character again. A choice that no longer works stays in the list, is marked
  «не вышло» with the reason, gives nothing and costs nothing.
- Paid race traits and paid class abilities can be bought at once on the step of the race or the class (the same purse).
- All training is one purse and is spent in one step.

## «Создать» [OWNER]
- The training that is left burns, under every rule set; the window warns first. Money stays with the character.
- Only an empty name or a name that exists stops it; everything else is a warning.
- The new character has full HP and resources, an empty undo and one journal line «Создан: раса, класс, уровень N».

## Preview and drafts [OWNER]
- The preview is the real program with a copy of the character: what is done there is not kept.
- A closed window keeps the draft; drafts can be continued, copied, deleted and compared. A draft is not a character.

## Gifts of the GM [OWNER 2026-12-25, package 87B point 14 and its correction]
- Only the window «Создание персонажа» has gifts. Beside every button with a price stands a button with a gift box: one
  press = the same thing for nothing, also without training left. A condition that is not met is only said.
- The next step costs what it costs from the new state; a gift gives no discount. What is bought stands on the gift.
- Training and money may be given by a number («за что» may be empty); given training burns with the rest if not spent.
- «Подарки: N» lists them, «Убрать» takes back exactly this gift; the draft is built again, bought things stay bought.
  A gift survives a change of the race or the class when the thing itself can stay.
- A ready character has no gifts at all: a note «От ГМ» names them. It is changed for nothing, up and down, by «Режим
  редактора»: scores, HP, grades, skills, languages, seeds, courses, professionalism, spells with their upgrades, trainings,
  levels of the weapon groups (the list «Уровень»), things, training, money and experience (minus takes away).
- Tests: core/test_p87b_gm, core/test_p87b_editor, ui/test_p87b_ui.

## Templates: a family and an order [OWNER 2026-12-25, package 87C S; only Годбаунд has some]
- The step «Основа» has under the scores the block «Шаблон»: «Род» and «Орден», one of each at most, both together allowed. A
  tier contains the lower ones; its price is a price in EXPERIENCE and is the one of the tier taken, never the sum:
  family 0 / -700 / -1400, order -400 / -800 / -1300. The experience of the start may be below zero («-2200 / 1000», no alarm).
- "Characteristic becomes 18 / 20": it writes the BASE score, before race and things, for good; a higher base stays.
  Test: base 14, Тилахун 20, race +2 -> 22; base 21 stays 21.
- A limit (Хенок: Харизма 12): the sum may be 15, everything that reads the score or its modifier works with 12.
- What a template lets you choose (weapon group, named craft or art, feat) is free and stands on the step «Тренировка» on top,
  «Бесплатно от шаблона»; it is no gift of the GM. An open choice is a warning, never a stop; it can be made later in the class tab.
- In the running game a template is added, changed or removed only in the editor mode. Another rule set: the choice stays in the
  draft and gives and costs nothing; after the way back it works again.
- A higher price than the experience is allowed; the conditions of a feat of choice are shown as a warning.
- Data: `templates__godbound.json`, the document word for word `classes_src/ankaliya.txt`. Tests: model/test_p87c_templates.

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

## From the GM [OWNER 2026-12-24, package 87A2 B]
- The switch «Бесплатно, решение ГМ» stands on the steps race, class, training and things; off at the start. What is taken
  while it is on costs nothing, has the mark «от ГМ» and can be taken back alone.
- A gift is the base: it is applied before what is bought in the same part, and the price of what is bought stays as if the
  gift were not a purchase. The level of a weapon group may be given at once; the level again replaces the given one.
- While it is on, the limits of a choice (how many talents, "choose one") are not counted. Gifts of the training stay when the
  race or the class changes. After the creation the GM gives with the editor of the program.
- Tests: core/test_p87b_gm, ui/test_p87b_ui.

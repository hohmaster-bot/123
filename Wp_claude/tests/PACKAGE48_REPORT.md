# Package 48 report - class data fixes, the class playbook, the summons core + UI memo

Parts P1-P3; one section per part under each fixed heading. Choices not in RULES / the package text are open questions
Q358-Q365.

## Done
- P1 (the built classes):
  - Q354 is a BUG (owner): "Компетенция фамильяра" is now an EFFECT on the skill chosen for the familiar: the catalog
    ability asks a choice (`choice: "skill"`), its effect targets `skill:@choice` with 3 + level / 3 circumstance;
    the feat stores the pick (Feat.choice_kind / Feat.choice), the command `set_ability_choice(fid, value)` sets it
    (a skill of the character; "" clears); the target is put together on read (`wp/model/ability_choice.py`); the
    class view warns `choice_needed` until it is set. Клементин: make_clementine.py picks Кулинария ->
    Кулинария +6 -> +9 as on the owner's sheet (test_pkg47b updated, clementine.json rebuilt).
  - Q351 (owner "Длинный полностью регенит все"): in Ранниаг the long rest sets energy_lost to 0 before the balance
    is filled (mechanics_cmds.after_long_rest; test_pkg47a rn-energy updated: long rest -> lost 0, energy 4/4).
  - Q349, Q350, Q352, Q353, Q355, Q356, Q357: as is -> ARCH/questions_archive.md "Moved in package 48";
    decision_log line at the end.
  - Self-review of Колдун / Волшебник / Отступник (levels 1-6) against RULES/classes_src/*.txt: table below; 3 more
    clear misses fixed in the data; 3 ambiguous points to OPEN_QUESTIONS (Q358-Q360).
- P2: `Wp_claude/ARCH/class_playbook.md` (source text, what is not digitized, cutting, the text -> mechanism table,
  own professionalism, rule set notes, tests, pre-flight checklist, the self-review table); helper
  `Wp_claude/tools/class_check.py <class id> [--text]` (every ability with its mechanics, the numbers of its text and
  the marks CHECK / NOTEST); linked from CLAUDE.md and ARCH/classes.md. CLAUDE.md: the owner break_check rule (full
  run only for new / changed mechanics, else the affected entries; the report states the mode).
- P3 (the summons core, no windows):
  - RULES/summons.md [OWNER]: the decisions of 2026-11-26 and 2026-12-07 as given, plus how it is built.
  - Data: `wp/model/summon_types.py` (Creature, CreatureAttack, CreatureSkill, CreatureLine; abilities = Feat,
    buffs = Status, inventory = Item), Character.creatures / creature_counter (saved and loaded).
  - Read side `wp/model/summons.py`: numbers = a number or a formula of the owner's level (level / lvl) on read; AC
    per AC cell (the cells of ac_zones.json) + the card sources (abilities, active statuses, a companion's equipped
    items: barding); saves, CMD, CMB, speeds, HP max, BAB, attacks (from BAB for a companion), skills; red at HP <= 0.
  - Commands `wp/commands/summon_cmds.py`: summon_from_template, create_creature, edit_creature, remove_creature
    (editor mode only), creature_damage, creature_heal (stops at the max), set_creature_hp, creature_toggle_active;
    the catalog Add of a template = summon; Session.save_as_template (user catalog). The tick lowers the lifetime of
    active cards; at 0: inactive + a reminder (trigger note summon_ended), nothing deleted. Journal / undo / save as
    every command.
  - Catalog kind summon_templates ("Шаблоны призывов") with 3 SAMPLE templates (a simple wolf with 5 rounds, an
    elemental without rounds, a companion war dog with level formulas and barding); filters tier / origin / module.
  - View `summons` (one block per creature: head + defence / attack / skills + abilities, statuses, companion,
    notes; the statuses rows; the reminders) and `statuses`["summons"]; view contract regenerated.
  - `Wp_claude/ARCH/summons_ui_memo.md` (Russian): which view field feeds which widget, a text sketch of the Classic
    tab + card window and of the Lite window, 4 choices with pros / cons (one window per creature or a switcher, the
    HP bar editing, where the abilities go, the Classic list).
  - ARCH/mechanisms.md: section Summons and the chosen target in Effects and targets; RULES/index.md row.

## Self-review table
Method: `python Wp_claude/tools/class_check.py <class>` for each class, then every CHECK line (a number in the text,
no mechanics) and every ability with mechanics read against the source text.

| Ability | Text says | Data had | Fixed |
|---|---|---|---|
| Волшебник: Компетенция фамильяра | "+3 на выбранный волшебником навык ... растет на +1 на каждом кратному третьему уровне" | a class number 3 + level / 3 only | yes: effect 3 + level / 3 circumstance on the chosen skill (Q354 bug) |
| Волшебник: Магическая башня, Золотая магия | "Вы можете перебросить один бросок в сессию" | a status with text only | yes: a reroll, 1 charge, refilled by hand |
| Отступник: Защита от школы | "+1 к спасброскам против заклинаний этой школы ... +1/+5 на каждом кратном пятому уровне" | numbers save / dispel | yes: + a situational save effect 1 + level / 5 (shown on hover, never in the total) |
| Отступник: Изучение магии, продвинутое | "штраф к Искусству Магии -5 для этой проверки" | min level 6, needs only | yes: a situational -5 on Искусство магии |
| Колдун: Элдримансия, Ненависть | "Если число жетонов ... превышает его уровень" (the beast) | pool max = level (gain_pool never goes over the max) | no: ambiguous -> Q358 |
| Отступник: Фамильяр | "фамильяра, аналогичного фамильяру мага" | text | no: does it bring the 3 familiar abilities? -> Q359 |
| Волшебник: Поле защиты (Отказ) | "Все союзники в ней получают бонус отражения к КД, равный перегрузке" | text | no: the wizard too? -> Q360 |
| Колдун: Отбросить материалы | a bonus feat | text | no: no such catalog feat (RULES/classes.md) |
| Колдун: Регенерация маны, Восточный колдун | alternative loot, the eastern blood system | text | no: narrative / other system |
| Колдун: Фронт цераномансии, Броня геомансии, Слезы сакромансии | numbers by the spell circle | text | no: battlefield (the circle of each cast) |
| Колдун: approaches with numbers (Тауматургия, Экзомансия, Пиромансия, Гидромансия, Танатропия, Сакромансия, Элдримансия, Геомансия) | DC, pools, damage per level | numbers / pools / triggers as RULES/classes.md | checked, match |
| Волшебник: bonds (оружие, книга, бижутерия, посох, доспех), creatures (фамильяр, муза, аватар) | overload / level numbers | effects / numbers / pools / usage | checked, match (the caps "не больше круга" / "2 x бонус доспеха" stay text: no sheet number to read) |
| Волшебник: schools (8 x the head + quoted abilities) | "удвоенный максимальный круг", overload per round | the mark status, DC number, Превращение status | checked: the rest is battlefield text |
| Волшебник: Научное колдовство, Контроль поля, Цепочка заклинаний, Амбиции аватара | battlefield / narrative | text | no change |
| Отступник: secrets with dice / rounds / bonuses (Дестабилизация, Нестабильный удар, Звуковой удар, Поджигание, Кислотная линия, Ледяной конус, Электрическая дуга, Силовая атака, Аура чистоты, Очарование, Разлад, Зона помех) | dice / rounds by level | numbers | checked, match |
| Отступник: Штурм, Упрощение заклинаний (+ продвинутое), Контактный бой, Хаотичная магия, Магическое столкновение, Фильтр, Гибридный щит, Изучение магии | battlefield / proficiency (Q337: not digitized) | text | no change |
| Levels 1-6 coverage (the level tables) | Колдун 1 (Сила наследия = Подход, D-C2), 2 Прямой контакт; Волшебник 1; Отступник 1, 2 / 4 / 6 secrets | entries and packs | checked, none missing |

## Tests and breaks
- Mode: FULL break_check at the end (the package adds engine mechanics: the chosen target of an ability, the summons
  commands, the summons tick, a new catalog kind).
- `python Wp_claude/tests/run_all.py`: suites 162, passed 162, failed 0
- `python Wp_claude/tests/break_check.py`: entries 850, caught 850, missed 0
- New suites: model/test_pkg48a.py (6 cases: the familiar skill 3 / 4 / 5 at levels 1 / 3 / 6 and the warning, the
  choice rules + save / load, the Ранниаг long rest, Золотая магия, Защита от школы 1 / 1 / 2 / 3, Изучение магии
  продвинутое -5); model/test_pkg48b.py (11 cases: create, summon, HP to 0 and below, lifetime -> inactive +
  reminder, no rounds, companion formulas at owner levels 1 / 4 / 6 with barding and BAB, the view shape, edit and
  refusals, the Session (undo, the editor gate, save as template, journal), save / load, the template catalog).
- Updated: model/test_pkg47a.py (rn-energy: the long rest now restores the energy), model/test_pkg47b.py
  (Кулинария +9).
- New breaks: breaks/pkg48.py, 29 entries (p48-choice-*, p48-long-energy*, p48-sr-*, p48-sum-*).
- Retargeted (their text moved in this package, the rule unchanged): p38-reroll-store (character_io type list),
  p44-dice-journal (the tick info now also has summons_ended), p46-option-feat (ability_feat now also sets choice_kind).

## Changes to old rules
- RULES/classes.md: Компетенция фамильяра is an effect on the chosen skill (owner, Q354 bug); Золотая магия reroll;
  Защита от школы situational save; Изучение магии продвинутое situational -5 (self-review).
- RULES/modules.md: the Ранниаг long rest restores the energy (owner Q351).
- RULES/summons.md new; RULES/index.md row.
- CLAUDE.md: the owner break_check rule (replaces the Q314 habit); links to the playbook and the summons docs.

## Assumptions
- Q361 the summons reminder is a trigger note; Q362 switched on again = the full lifetime; Q363 save as template is a
  catalog command (the card fields, not the state); Q364 the card sources count only on the card, touch /
  flat-footed as typed; Q365 the ability choice by a command, the chosen skill not auto-specialized.
- The UI memo variants are proposals only; nothing of the windows is built.

## Open questions (ids)
- Q358 (Элдримансия hate tokens max), Q359 (Отступник Фамильяр), Q360 (Поле защиты for the wizard), Q361-Q365
  (assumptions of this package). Still open from before: Q345-Q348.

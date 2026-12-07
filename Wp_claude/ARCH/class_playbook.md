# Class playbook: adding a class from an owner text (package 48)

The exact, repeatable steps learned from packages 45-47 (Колдун, Волшебник, Отступник, Клементин). Follow them in
order for every new class (Рейнджер, Скаут, Механик ...). Mechanism reference: ARCH/mechanisms.md#class-catalog;
the owner rules: RULES/classes.md. Nothing here is a new rule.

Owner hard rule (package 49): "Если я сказал, что работает определенным образом, значит определенным, и не другим. Не
додумывать, спрашивать." Where the owner text says how something works, build exactly that; where it does not, NO
invented mechanics: keep the text (a reminder where an event exists) and write an open question quoting the owner
line; an assumption may only choose between readings the text allows, and says which. Every owner decision goes to
RULES/*.md and ARCH/decision_log.md at once ("Я не хочу повторять одно и то же по 10 раз").

## 0. Pre-flight checklist
- [ ] The owner text is in the chat / package, complete for levels 1-6 (the level table and every ability it names).
- [ ] `git status` clean; STATUS.md and the last package report read.
- [ ] RULES/classes.md "Owner decisions" and "Owner answers" re-read (D-C1, D-C2, Q337, Q342 "режь").
- [ ] The rule set notes below checked (Godbound, Ranniag) for anything the class touches.
- [ ] A class id chosen: Latin transliteration, lowercase (koldun, volshebnik, otstupnik, reindzher ...); ability ids
      start with a short prefix of it (koldun_, volsh_, otst_ ...).

## 1. The source text
- Put the owner text WORD FOR WORD in `Wp_claude/RULES/classes_src/<id>.txt` (UTF-8). Never edit it later; it is the
  source every catalog text is copied from.
- Add one section `## <Класс> (<id>.txt)` to RULES/classes.md: what was digitized and how (short lines, the owner
  words quoted where a number comes from).

## 2. What is NOT digitized (owner decisions)
- Class skills, weapon / armor proficiency, skill points per level (Q337: "не нужны в классах").
- BAB / saves / mana (other energy) tables per level (D-C1): the player types them; the class entry has
  `typed_numbers: true`.
- Levels 7+ and options whose minimum level is above 6 (D-C1).
- Battlefield outcomes: the app never rolls dice and never automates an outcome (RULES/classes.md "Digitizing rule").

## 3. Cutting the text into catalog data
- Class entry (`wp/catalog/data/classes.json`, kind classes): id, name, name_en, hit_die, spellbook, typed_numbers,
  own_professionalism (+ professionalism_text, word for word), module, spells_known (only when the text has a known
  spells table).
- ONE catalog entry per ability (`wp/catalog/data/class_abilities/core.json`, kind class_abilities): id, class, name,
  level (the class level that gives it), text (word for word from the source, the shared head of an option included
  where it explains the ability).
- A choice (approach, school, bond, secret ...): every option is cut into its abilities (Q342 "режь"): each ability
  of the option is its own entry with `group` (the choice group id), `pick` (a formula over the level: "1",
  "3 + level / 2") and `option` (the option id); the option head (the shared text, the mark status, the DC number)
  is the entry named like the option.
- ONE option pack per option (`wp/catalog/data/packs/core.json`, pack_kind class_option, name = the option name):
  its entries = every ability of the option.
- Level packs (pack_kind class_level): "<Класс>, уровень 1 (база)" = `classes:<id>` + the fixed level 1 abilities;
  "<Класс>, уровень N" ONLY where level N gives a fixed ability. A level that gives only a pick has no pack (Q338).
- Prerequisites: `min_level`, `needs` (an ability id), `excludes` (ids it takes away), `repeatable` (may be taken
  again: copies <id>_2 ...). Group / pick / level / needs / excludes only WARN (view class, catalog / pack results);
  never block.

## 4. Mapping the text to mechanisms (rule of thumb: a number on the sheet is mechanics, the battlefield is text)
| Text says | Data | Mechanism |
|---|---|---|
| a resource with a max, spent / gained ("заряды", "жетоны", "нестабильная энергия") | `pools`: id, name, max (formula; "" = a counter), restore | mechanisms.md#pools |
| "N раз в день / за бой" | `usage`: charges, recharge (long_rest, short_rest, combat_start, combat_end, manual) | #charges-usage-and-recharge |
| a buff with a duration ("до конца хода", "на 1 раунд", "пока есть метка") | `statuses`: id, name, duration, full_ticks, effects, text | #statuses-and-ticks |
| a bonus to a sheet number ("+2 к КД", "бонус удачи = перегрузке") | `effects`: target, value (number or formula), btype | #effects-and-targets |
| a bonus only in a situation ("против заклинаний школы") | `effects` with `situational` text (never in a total) | #situational-bonuses |
| a bonus to a target the player chooses ("на выбранный навык") | `choice: "skill"` + effect target `skill:@choice` (the player sets it: set_ability_choice) | #effects-and-targets |
| "позволяет считать его специализированным и продвинутым" (the chosen skill) | `choice_tier: "specialized"` (counted on read) | #effects-and-targets |
| an option that gives a buff (D-C3: "баф применяется как стандартный баф") | `statuses` (a standard status with its button), never an active | #statuses-and-ticks |
| an active ("мгновенным действием", "сбросить метку", "один раз за бой ... сбросить перегрузку") (D-C3: "вынести на панель и ... навести мышкой и увидеть КС, урон текущий") | `actives`: id, name, text, spend ("feat:<id>"), drop_status (id or "tag:<tag>"), set_overload, add_status, hover (number ids) | #actives |
| a mark / overload ability: (a) continuous "пока у Вас есть метка" with the cap the text names | an effect with `condition: "status_tag:field_mark"` (or a formula with the cap, e.g. min(overload, level)) | #actives |
| (b) one-shot "сбросить метку" | an active drop_status "tag:field_mark" + add_status (only when the text names the duration) | #actives |
| (c) "раз за бой / в сессию / в месяц" | `usage` charges (combat_start / manual) or a pool refilled by hand | #actives |
| a bonus that "занимает слоты базы" (a base buff) | a catalog item with `base_buff: true`, `base_slot_cost: X` | RULES/gear.md "Base" |
| a reroll ("перебросить") | `rerolls`: id, name, charges, recharge | #rerolls |
| a number the player reads (DC, damage dice, rounds, a cap) | `numbers`: id, name, formula | #class-catalog |
| a battlefield event to remember ("в нулевую инициативу", "в начале боя") | `triggers` (an event or manual, text, optional action) | #triggers-and-reminders |
| everything else (positions, other creatures, terrain) | text only | - |

Formula variables: `level`, the stat modifiers (`int_mod`, `cha_mod` ...), `overload`, `professionalism` (the
purchases count), `pool:<id>` (the current of a pool), `bab`. Integer division rounds down ("level / 3"); "round up"
is `(level + 2) / 3`; a cap is `min(a, b)`. A rule number that is not a class number goes into
`wp/rules_data/constants.json` (D23), never into code.

## 5. Own professionalism (BY NUMBER, package 49 owner: "Я поэтому и говорил тебе нарезать все способности")
- A class with its own professionalism: `own_professionalism: true`, the text in `professionalism_text`.
- Cut the text BY NUMBER: what the 1st, 2nd, ... purchase gives ("Когда Вы берете профессионализм первый раз",
  "Начиная со второго профессионализма", "Каждый нечетный / четный раз", "Каждый раз ..."). The abilities are entries
  not tied to a level (level 0, no option); one pack per number N (1-6): pack_kind `class_prof`, fields `class`,
  `number`, `entries` (the abilities of number N, may be empty), `reminder` (what the player does by hand: "1 spell
  of the max circle", skills ...), name "Профессионализм <Класс> N".
- Buy of pack N pays 300 (constant `training.professionalism_cost`), the count +1; Add (editor mode) is free; the
  warnings prof_number / prof_over_level never block; the Training tab purchase (buy_professionalism) of such a class
  is the same code path (the pack of number count + 1). Numbers that grow with the count read `professionalism`
  (e.g. Магическая башня 2 x professionalism once professionalism >= 2).

## 6. Rule set notes (RULES/modules.md)
- Godbound: no slots (set_slots refused, stored slots hidden); any class learns any spell; slot casters cast on mana by
  the mage rules. A class text about slots needs no Godbound variant.
- Ranniag: base +3, the item brand line, gear wear, the energy. A class that touches the balance max reads the
  energy (`rule_set.energy_lost`).
- A class of one rule set gets `module` (godbound / ranniag); a Classic class has none.

## 7. Tests (Wp_claude/tests/model/test_pkg<N>*.py; numbers by hand, never copied from the code)
- One case per ability that has a number: the docstring / comment quotes the owner line (transliterated: test files
  are ASCII only) and the expected value is computed by hand at 2-3 levels (e.g. 1, 3, 6).
- One option pack case: pack_add takes every ability of the option; the group counts the option once.
- One pick warning case: over / under the pick, below the minimum level, needs, excludes (warned, never refused).
- One save / load case: the class, its pools / statuses / choices survive cio.loads(cio.dumps(ch)) unchanged.
- Helpers: Wp_claude/tests/core/class_kit.py (hero, pack, packed, take, taken, at, number, pool, refused).
- Breaks: one break_check entry per new rule (Wp_claude/tests/breaks/pkg<N>.py), aimed at the data line (the number)
  or the code line; ASCII only in the old / new strings.
- A new mechanism (a new command or formula) -> the FULL break_check at the end of the package; data only -> the
  affected entries (CLAUDE.md "Testing").

## 8. Final self-review (the report table)
1. Run `python Wp_claude/tools/class_check.py <id>` (add `--text` for the texts). It lists every ability with its
   mechanics and the numbers found in its text, and marks
   - CHECK: the text has a number but the ability carries no mechanics (look: a sheet number missed?);
   - NOTEST: the ability carries mechanics but no test file names its id.
2. Read every CHECK line against the source text, and every ability with mechanics against its numbers.
3. Fix every clear miss (a number or bonus in the text that changes the sheet and is not in the data); battlefield
   text stays text; anything ambiguous -> OPEN_QUESTIONS.md (new id), never guessed.
4. Put the table in the report: ability | text says | data had | fixed.

## 9. Docs at the end
RULES/classes.md (the class section), ARCH/mechanisms.md#class-catalog (only if a mechanism changed),
OPEN_QUESTIONS.md (the readings), ARCH/history.md, STATUS.md, the package report.

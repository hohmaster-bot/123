# Training, modes, purchases [OWNER]

Old beta had no real edit or training mode: just an "add X" button. The new app has three modes.

## Modes
- Play: normal use.
- Training: spend training points to buy things (feats, race/class abilities, skills, etc.). Needs resources.
- Edit: change anything with NO resources, up to HARD caps (e.g. HP not above level * max hit die value). Counts as fixing mistakes.
  New abilities/spells added in edit mode are treated as obtained at creation or similar.
- Each ability/feat/item stores its SOURCE (race, class, training, loot, quirk, template...) and separately the COST paid
  (editable, e.g. to change what a feat cost).
- Rule: only source = training spends training points. Other sources (race, class, loot, quirk) never spend them
  (old code wrongly spends for any source). Race and class abilities and feats can ALSO be bought with training.
- Price is editable on any purchase except feats (feat price is entered by its author, default 200 [beta behavior]).
- Feat "Finesse training" (finesse_training): 200 [OWNER confirmed].
- Feats with effects [OWNER, package 11 D; closes Q68]: a feat has an effects list with the same structure as statuses
  (buffs.md), permanent while the feat is owned: bonuses to parameters, skills, attacks, damage, speed, any part of the
  sheet; values may be a stat modifier (buffs.md "Value from a stat modifier"). Removing the feat removes its effects
  (command remove_feat; no training refund: the rules give none). A feat may hold granted_maneuvers (a list of
  maneuver ids, used from package 12). Feats have NO toggle modes: "power attack" is a maneuver (package 12) and
  stances already exist. Catalog feats carry their effects and granted_maneuvers to the sheet.
  Tests: feat +1 attack / +2 damage reach the attack view; +Str to Intimidation; +10 ft speed; remove -> gone.

## Ability score cost
- Score used for pricing = base + RACE bonus. Item and quirk bonuses do NOT raise the price; injuries usually do not lower it.
- Cost of +1 = 150 * max(1, new modifier).
- Example: base 13 + race 2 = 15. 15->16 = 150*3 = 450; 16->17 = 450; 17->18 = 150*4 = 600.
  If a race bonus is lost narratively, the price follows the new score.
- The race bonus = the stored race field AND what the race abilities add (package 82: the price now counts both).

## Comfort for training [OWNER]
- 1 comfort = 5 + 5 * level training (10, 15, 20 at levels 1, 2, 3). Item and class bonuses change it.

## Armor / shield grades [OWNER confirmed, package 4]
- Shield: 100 per grade: none -> light -> heavy -> tower.
- Armor: 250 per grade: none -> light -> medium -> heavy.
- Owner text (verbatim):
  "Парирование растет на каждом нечетном уровне на 1."
  "Владение новой категорией доспехов - 250 очков
  Не владеет, 0 парирование -> Легкие, 2 парирование -> Средние, 4 парирование -> Тяжелые, 6 парирование. Парирование растет на 1 каждый нечетный уровень."
  "Владение новой категорией щитов - 100 очков. Тяжелые и ростовые щиты добавляют свой бонус щита к балансу персонажа.
  Легкие -> Тяжелые, рост баланса -> Ростовые, рост баланса, +2 парирование"
- Code reading: parry = armor proficiency parry (0/2/4/6) + 1 per odd level + weapon mastery parry picks.
  [OWNER, Q27] Level 1 does NOT count: growth starts at level 3 (level 1 -> +0, 3 -> +1, 5 -> +2, 7 -> +3).
  Tests: none at level 1 -> parry 0; heavy at level 5 -> 6 + 2 = 8.
- [OWNER, package 5] Parry comes from PROFICIENCY (armor categories 0/2/4/6, the "tower shields" grade +2), not from an
  item in the hand. Tests: level 1, heavy armor + tower shields grade -> 8; level 3 -> 9; without shield proficiency -> 6.
- Shields [OWNER, Q28]: the shield bonus (layer "shield") comes from the shield held in a hand. A shield card has a type:
  light / heavy / tower. Heavy and tower shields ALSO add their shield bonus to the balance max while in a hand
  (in the bag: no). Tests: heavy shield +2 in hand -> balance max +2; in the bag -> +0; light shield -> +0.
- Shield proficiency ranks [OWNER, package 8 D1] (buy_shield_grade, 100 per rank):
  rank 0 (none) = cannot use shields; rank 1 (light) = light shields without penalty; rank 2 (heavy) = heavy shields
  without penalty AND a heavy shield in hand adds its shield bonus to the balance max; rank 3 (tower) = tower shields
  without penalty AND a tower shield in hand adds its shield bonus to the balance max AND parry +2 (from the grade,
  counted once). Light shields never add balance. Below the shield's rank: no balance bonus. Tests: every rank x
  light / heavy / tower.
- Non-proficient armor / shield [OWNER, package 9, closes Q34]: wearing armor or holding a shield with a proficiency
  rank below its type (armor: light 1, medium 2, heavy 3; shield: light 1, heavy 2, tower 3) applies its Str/Dex skill
  penalty (after the masterwork reduction, doubled if broken) ALSO to every attack roll while worn / held. Proficient:
  no attack penalty. An item without a category counts as light [accepted, Q42]. Tests: every rank x type for
  armor (-2) and shields (-3); masterwork -3 -> -2, broken -> -4; the weapon attack gets it too; a shield in the bag
  gives none.

## Languages [OWNER confirmed]
- First native language free. Further native languages: buy with training or get narratively.
- CHEAP native purchase only while (number of native languages) < Int MODIFIER; otherwise the EXPENSIVE option.
  Int +2: 1 free + 1 cheap = 2 native. Int +3: 1 free + 2 cheap = 3 native. Int +1 or less: only the expensive option.
- Prices [OWNER confirmed, package 4]: cheap 50, expensive 100.
- Non-native language (verbatim): "Выучить язык - 30*число проектов от ближайшего родного."
  Test: 1 project -> 30, 3 projects -> 90. The number of projects is entered at the purchase (no language map yet).
- Native (verbatim): "Сделать язык родным - 50 (если родных меньше Инт). Сверх этого числа - 100." ("Инт" = Int
  MODIFIER, owner confirmed earlier.) Making an already known language native: the command make_language_native (in «Тренировка»).
- Old code compared with the Int SCORE (not the modifier): bug.
- Tests: Int mod 2, natives 1 -> next native 50; natives 2 -> 100. Int mod 3, natives 2 -> 50; natives 3 -> 100. Int mod 1, natives 1 -> 100.

## Other purchases [OWNER, package 4, verbatim; commands since package 15, see below]
- "Каждый уважающий себя приключенец старается держать себя в форме, оттачивать свое владение оружием, изучать
  подходящие заклинания и подобное. Для этого раз он может обменивать комфорт очки тренировок по курсу (ЛВЛ+1)*5."
  ((level+1)*5 = 5 + 5*level, same as "Comfort for training" above.)
- "Новый прием боя - 250 очков (Вы разрабатываете прием для оружия, которым владеете. Прием на 0-3 уровней сложнее,
  чем выбранный прием в ветке данного оружия. Вы можете выбирать в качестве стартового приема стандартные, вроде
  "базовая атака", "захват", "двойная атака". Минимальный уровень равен требуемому уровню владения оружием. Суть приема
  определяет мастер, и обычно она связана с прошлым приемом в "ветке")."
- "Новая черта или изменение классовых способностей - 200+ очков, по договоренности с ДМом. Вы можете придумывать
  бонусы самостоятельно."
- "Квалификация с предметом - 50*N, где N - указанное в предмете число (требуется для специфических предметов, чтобы
  раскрыть их более потенциал)."
- "Получить +1 реакцию - 200*новое число реакций." Test: 1 reaction -> 2nd costs 400.
- [OWNER, package 8] Command buy_hp: +1 hit-die HP for 50, up to die * level (progression.md "Max HP").
- "Увеличение макс хитов на 1 - 50 очков. Увеличивать макс хиты можно до капа, который можно было получить естественным
  образом (классовый КХП*уровень + ВЫН*уровень)." (КХП = class hit die, ВЫН = Con modifier.)
- "Новое заклинание - 20 + 10*круг^2. Классы с книгой или возможностью изучить заклинание от учителя или из свитка
  получают скидку в 2 раза." Test: circle 2 -> 60, with a book 30.
- "Повысить курс трансформация внимания на 1 - 200 (имеется в виду трансформация внимания в ОВ и пр., складывается с
  бонусом от характеристики)."

## Base points [OWNER, Q22]
- One base point costs 100 training. Max base points = 10 * level (start 5).

## Seeds, quirks, stories
- Seed ("new seed" (1), price 200): adds a seed entry to the Quirks tab (a separate tab, plain list).
- Sprout seed: narratively obtain a quirk. Price (verbatim): "Получить зерно - 200." "Прорастить зерно - 200."
- Stories are NOT listed separately in the sheet; a story is part of a quirk. Quirk fields: Seedling, Court, Focus, Story name.
- A quest, if any, is entered by hand.

## Qualification
- Always tied to a specific item; does not work for other items. 50 training per level. The levels unlock the item's
  qualification abilities (gear.md "Qualification", package 43 decision 3).

## Professionalism [OWNER confirmed]
- A separate number (professionalism level), bought with training (old code: 300 for the feature).
- Owner text (verbatim, package 4): "Профессионализм - 300 очков. Вы получаете специализированными 1/2/3/4 навыков из
  списка Вашего класса (для классов с 2+, 4+, 6+, 8+ скп). Если у класса прописана иной "профессионализм", то опция в
  классе заменяет данную опцию."
  [OWNER, Q29] This 300-point option applies only IF THE CLASS HAS NO PROFESSIONALISM OF ITS OWN.
  The "professionalism level" number above is a placeholder for classes without their own professionalism:
  do NOT develop it further (no new code for it).
- Cannot exceed character level. [OWNER package 45, closes Q105] Professionalism can be bought at most <character
  level> times (Character.professionalism counts the purchases). Tests: level 3 -> 3 purchases, the 4th refused.
  [OWNER package 49] A class with ITS OWN professionalism buys it BY NUMBER ("Я поэтому и говорил тебе нарезать все
  способности"): the pack "Профессионализм <Класс> N" (Buy 300, the count +1, the abilities of number N; Add free in
  the editor mode); "Warnings, never blocks: N is not count + 1, or the count would exceed the level"; the Training
  tab purchase is the same code path as Buy of the next number. The refusal at the level stays only for the 300
  option of a class without its own professionalism. RULES/classes.md "Owner decisions ... package 49".
- Class abilities (ONLY class abilities) may reference professionalism level instead of character level.
- Professionalism may also be a REQUIREMENT for activating items.
- Example: a wizard gets Mage Tower: gives professionalism x2 slots, spendable on narrative bonuses; effectively base bonuses.

## Attention course (spend 1 attention; Str/Dex/Con/Int/Wis/Cha = modifiers, never below 2 when converted into something useful)
Mechanical options:
1. Raise injury healing rating by Str (min 2) [already implemented, see injuries.md].
2. Get training as if spending comfort equal to Dex/2 (min 1, rounded to tenths; Dex 3 -> 1.5 comfort).
   Lives next to "spend comfort for training".
3. Get Con (min 2) time points (OV); or double that, but then spend them only on professions, closing drives or lenses.
   OV = time points, a NARRATIVE resource. Unspent OV burn at "end of cycle" (the new cycle starts).
4. Get 0.2 * Int (min 0.4) base points. Fractions are kept (never lost). Example: 5 attention at minimum = 5 * 0.4 = 2.0 = +2 max base slots. Max base = 10*level, start 5, or buy slots with training.
Narrative options (entered by hand when relevant):
1. Get Wis (min 1) quests from courts until the next long rest.
2. Story power options: IGNORE for now (owner).
- THE COURSE IS SEPARATE FOR EVERY EXCHANGE [OWNER 2026-12-24, package 87A: "the exchange (course) improves each stat
  separately (the option)"; closes Q102 and Q578]. Six exchanges: OT off (Str), healing rating (Str), training (Dex),
  time points (Con), base points (Int), court quests (Wis). Buying asks which one: +1 to that one only, 200 training
  each time, again as often as wanted. 1 attention = max(least, ability) + the course of THIS exchange (training and base
  points: the course is added to the ability before the factor and the least). Character.attention_courses.
  Courses bought before 87A (Character.attention_course) were common: they go on counting for every exchange until the
  player shares them out ("Raspredelit'": free, one undo each); no number of an old character changes by itself.
  Tests: a course on OT, Str +3: OT -4, healing rating +3, time points (Con 0) still 2.
- Resources implied: time points (OV, narrative, burn at end of cycle), base points as fractions. Professionalism level: see above.

## Package 16 additions [OWNER, package 16 G2, G4, G5, A10]
- Comfort for training: the rate is (level + 1) * 5 + effects "comfort_rate_bonus" (closes Q107). Test: level 1, +3,
  2 comfort -> 26.
- New spell price: 20 + 10 * circle^2; a spellbook class (or a teacher / scroll) pays half, rounded down; THEN effects
  "spell_price_discount" subtract X (the old code's class spell_discount_extra); never below 1. Tests: circle 2 -> 60,
  book 30, book and discount 5 -> 25; circle 0 with a book (10) and discount 15 -> 1. (Taken over from the deleted
  legacy draft training_costs_draft.md, package 16 A10; every other number of that draft was already here or in
  skills.md / weapons.md / progression.md.)
- Attention option 2: attention_to_training(n): per attention, training as if spending comfort = (Dex mod + attention
  course) / 2, min 1, tenths; training = floor(comfort * comfort rate) (Q114). Dex 16 -> 1.5 * 10 = 15.
- Attention option 4: attention_to_base_points(n): per attention max(0.4, 0.2 * (Int mod + attention course)) base
  points, kept in tenths (Character.base_points_tenths, never lost); every whole point is +1 base slot. 5 attention at
  the minimum -> 2.0 -> base slots 5 -> 7. (Closes Q110.)

## Purchase and progression commands [package 15]
Mechanism: ARCH/mechanisms.md#training-purchases.
Every command validates, spends training (a non-training source spends nothing), refuses with a reason, is journaled,
and never refunds. Prices are the constants of wp/core/training.py (data, not scattered literals).
- level_up(hp_roll): needs and spends 1000 experience (progression.md "Level up", package 33), level +1, training
  +100 * the NEW level, the hit-die roll of the new level (at most the die, a roll below 1 counts 1; set_hp_roll edits
  it later). Refused above the die and below 1000 experience. RULES give no level cap (Q103). The
  current HP are not raised (Q111).
- exchange_comfort(n): n comfort -> n * (level + 1) * 5 training. Refused above the comfort the character has. The rate
  bonus: "Package 16 additions" (comfort_rate_bonus; the package 15 note is archived).
- buy_attention_course(exchange): +1 for 200 to ONE exchange; share_attention_course(exchange, n): courses bought before
  package 87A, free ("Attention course").
- buy_reaction: 200 * the new number of reactions (1 -> 2 costs 400, 2 -> 3 costs 600). Character.reactions starts at 1.
- buy_seed(name): 200, a new seed (id from the name); sprout_seed(seed_id): 200, refused twice (the quirk itself is
  narrative).
- make_language_native(lid): first native free, 50 while natives < Int mod, else 100; refused when already native.
- promote_skill(name, to_tier): normal -> advanced 40 + 20 * other advanced or specialized; advanced -> specialized
  200 + 50 * other specialized; normal -> specialized pays both; refused for the same or a lower tier (skills.md).
- buy_professionalism(skills, class_skill_points): 300; class skill points 2+ / 4+ / 6+ / 8+ -> exactly 1 / 2 / 3 / 4
  chosen skills become specialized; refused below 2 points, for a wrong number of skills, for an already specialized
  skill, and above <character level> purchases (owner package 45, Q105). With a class both are checked
  (package 25 B, Q104 closed; the package 15 note is archived).
- learn_spell(name, circle, discount): 20 + 10 * circle^2, half with discount (a class with a book, or learning from a
  teacher or a scroll); circle 0..9. A minimal spell record (id, name, circle, source, cost, upgrades).
  [OWNER 2026-12-08, package 51, Q377] "Клем получает в свою книгу ОДНО заклинание макс. круга за то, что взял себе
  профессионализм. Оно ничего не стоило (300 за профессионализм уплачено)." learn_spell(source="professionalism"):
  cost 0, one spell per professionalism purchase; with none left the spell is still learned with the warning
  "no professionalism spell left" (warn, never block). The max circle is not checked (Q366). The book discount
  50 % was not answered: the price stays (Q377 note in ARCH/decision_log.md).
- buy_spell_upgrade(spid, name, metamagic): 25 * (1 + circle^2) per upgrade; three slots per spell; an upgrade takes 1
  slot, the second identical one 2 (each further identical one 1 more: Q106); a metamagic takes slots = its circles;
  refused when the slots do not fit.
- buy_combat_basics(wid): 50 / 100 / 150 for scale 1 / 2 / 3, once per node, refused for Basic/simple (weapons.md).
- buy_maneuver(name, ...): 250, an entry in the maneuver list (edit its tags and numbers with edit_maneuver). Its
  `source` parameter is the purchase source, so the maneuver's own source label is set with edit_maneuver (Q112).
- buy_item_qualification(iid, to_level): 50 per level, tied to the item, up to its top level (N = Item.qualification_n or
  the highest qualification ability level); to_level 0 = the top at once (50 * N from 0, as in package 15); refused
  without a qualification, above the top and at or below the level bought (package 43 P4; what the levels unlock:
  gear.md "Qualification"). The package 15 / 25 text: ARCH/rules_archive.md.
- Tests: package 15 (test_pkg15.py), every price with the numbers above; package 43 (test_pkg43d.py) per level.

## Catalog trainings [OWNER, package 37, decision 2]
Mechanism: ARCH/mechanisms.md#training-purchases.
- New kinds of training are catalog entries (kind trainings): name, module, price per unit in training points (a
  number or a formula), repeatable, limit (optional), the effect of one unit (N units = N times, one source row), and
  what unlocks it (an ability, a race, a quirk, an item tag, or nothing = everyone).
- The Training tab lists the built-in trainings and the catalog ones the character can use; locked ones only with
  "show locked", with the reason. Buying spends training points; no refund. First user: Ragmal mana, 200 per unit:
  3 units = 600 training, mana +3.
- Level offsets: a source may count the character one level higher for the comfort exchange or for Attention only
  (const:training.comfort_exchange_level_offset, const:attention.level_offset). Lomit Adaptation: at level 2 the
  exchange gives 5 + 5 x 3 = 20 instead of 15; Attention 1 + 3 / 3 = 2 instead of 1.

## Every purchase in the catalog [OWNER, package 55 Part 2 (GP07, Q356)]
- Every purchase of this file is ALSO a catalog training (wp/catalog/data/trainings/core.json, module core, 23
  entries: ability +1, skill rank / advanced / specialized, +1 max HP, base point, +1 reaction, attention course,
  weapon / shield / armor grade, language (and native, make native), seed, sprout, combat maneuver, new spell, spell
  upgrade, professionalism, comfort exchange, item qualification). The Training tab search finds them; Buy runs THE
  SAME purchase command as the purchase window (DESIGN.md 7: one code path), so the price formula, the source (D-SRC:
  the purchase's own source row, "тренировка") and the refusals are the rules above, unchanged. An entry with inputs
  (which stat, which skill, which item ...) opens the purchase window of its command; the price column shows the price
  of the command (dry run) or, when it needs the inputs, the rule text ("200 × новое число реакций").
- Not a catalog training: "Новая черта или изменение классовых способностей - 200+ очков, по договоренности с ДМом" (no
  command pays for an own ability; the price is agreed with the master) - assumption Q399.
- The special feat "Грамотность" (package 55 Part 3, owner): a catalog FEAT (feats/core.json gramotnost), price 100,
  gives literacy. Klementin's literacy is this feat (his file rebuilt; paid once, 100).
- Qualification (package 55, Q385 closed): the item field is the qualification LEVEL that THIS item needs (form field
  "Квалификация (нужный уровень)"); the levels are bought for THIS item, 50 per level (level 1 = 50, level 3 = 150);
  the Inventory row button "Квалификация +1" and the item hover show the bought level, the need and the next price.
  The package 52 named qualification and its sample entry "Квалификация (образец)" are gone.

## The tab "Training" and the tab "Downtime" [OWNER 2026-12-24, package 86]
- "Training" holds only what is bought for training, ONE table: what, choice, price NOW, have, limit, "Buy"; a row
  that cannot be bought is grey with the reason. Catalog trainings of a command are that row. Of the exchanges only those
  that give training stand here (comfort, attention by Dex).
- "Downtime" [OWNER 2026-12-24, package 87A: "there is no clear button, only some counter instead of it"]: every exchange
  is one row with one clear button, a press = exactly 1 attention or 1 comfort, one undo each; the button says what it
  gives ("1 attention -> OT -4"), the words under it where the number comes from ("3 Str + 1 course", "2 least (Str
  +1)"); each attention row has its small "Improve the course (200)". What cannot be done is grey, the reason in the
  row. Then the end of a cycle and of a mission. The same actions also stand in "Injuries" (OT, healing rating)
  and "Base" (base points). One list: wp/app/data/downtime.json; no rule of its own.
- Con, "twice as many, only for craft, drives and lenses": a counter of its own ("craft OV"), burns with the cycle
  (Q577). Wis: max(1, Wis) + the course of quests from courts per attention; only the attention is spent and a line
  is written into the log (package 87A: the course of the quests).
## The tree of the feats [OWNER 2026-12-28, queue task 60]
- 156 feats of the owner in 13 branches (`feats/core.json`, the tree `feats_tree_catalog.json`, 12 ways `feats_paths_catalog.json`). ALL of
  them are always seen; those with fewer needs stand higher. A need never forbids.
- PRICE = 200 + 50 (constant training.feat_need_cost) for each need that is NOT met; the GM changes it by hand (`own_price`).
  Tests: Power Attack (Str 13, BAB 1): Str 10, BAB 0 -> 300; Str 13 -> 250; both -> 200. A feat out of the tree keeps its price.
- A need in words: `rules_data/feat_needs.json` says what it means for the sheet («Опытный» = some weapon group of level 4); what the
  program cannot know is shown with "?" and is not in the price (Q716).
- Power Attack: a switch of the melee attacks: -1 to hit and to the combat maneuvers; damage +2, both hands +3, a light weapon or the other
  hand +1; each step at BAB 4, 8, 12, 16, 20 the same again. Tests: BAB 4: -2 / +4 (+6, +2); BAB 20: -6 / +12. Deadly Aim: the
  same -1 / +2 for ranged and thrown. Combat Expertise is a real stance: AC +1 (dodge), melee and maneuvers -1, the same steps.
- «Крепкий дух»: the own pain counts 1 less, at least 0; it may be taken again, each time 1 more. Combat Reflexes: +1 reaction.
- 44 feats have a button as data: a technique (`maneuvers`), a button (`actives`), a switch (`statuses`), a reroll. Tests:
  model/test_p98f_feats, ui/test_p98f_tree.

## Feats that count [OWNER 2026-12-29, queue task 65]
The mechanisms: `wp/model/feat_marks.py`, the data: `feats/core.json`. Tests: model/test_p98g_feats, ui/test_p98g_ui.
- Two-Weapon Fighting II, III: a second and a third strike of the other hand in the double attack, at -5 and -10 (the step of the
  series), with the penalty of the pair. Only with the first attack of the round (Q721). Double Slice: the other hand has the whole Str.
  Tests: BAB 6, Str 18, a light second weapon: 8 / 8 / 3 / -2; damage 4 and 2, with Double Slice 4 and 4.
- Shield Focus I, II: +1 each to the bonus of the shield itself, only with a shield in the hand, not to the balance. Shield
  Specialization I: a kind is chosen (buckler, light, heavy, tower); its base + the focus go into the CMD, not the enchantment.
  Tests: heavy +2 with both: AC +2, CMD +4. A buckler is known by its name (constant shield.buckler_names).
- Fatal Strike I, II, III: a technique, 2 actions, no penalty of the series: the base dice of the weapon once / twice / three times
  more; they follow the size. Devastating Strike: +2 damage for each time, II: +2 to the confirmation for each time.
  Tests: 1d8: 1d8+1d8, 1d8+2d8, 1d8+3d8; large 2d6+2d6; III: +6 and +6.
- The confirmation of a crit = the hint of the multiplier (+0 / +4 / +8) + the effects "crit" + the switches with `confirm`. Critical
  Focus +4 (circumstance); the hating crit +4 while its tick is on. A crit never changes the damage.
- Improved Critical: a weapon group is chosen, its base range doubles (19-20 -> 17-20, 20 -> 19-20), once: not with keen beside it.
- «Как на собаке»: half of the Con modifier, at least 1, more at a short rest and at every healing of the hero (the heal button, a potion).
- «Крепкий орешек»: below 0 HP dying takes no HP and stabilized needs no roll; the 1 HP of a standard action is a reminder (Q722).
- Defensive Combat Training: the CMD has the level in the place of BAB; II: +4 CMD (Q719 answered: CMD).
- Spirited Charge: x2, with a lance x3; a lance is known by its name, the catalogs have none (Q723).
- Deadly Aim: switching it on in a fight costs 1 action.
- Improved Shield Bash: a blow with the shield does not take its AC away. Test: a heavy shield loses 2 without the feat, 0 with it.

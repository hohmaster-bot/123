# Package 49 P2: logic audit of the owner requirements (time-boxed)

Scope:
- the owner decisions of packages 40-48 in ARCH/decision_log.md;
- the [OWNER] lines of RULES/classes.md, RULES/modules.md, RULES/summons.md, RULES/catalog.md "Search, type tabs,
  module" and RULES/training.md "Professionalism";
- the owner lines of the package 49 text.

How to read the table:
- "How checked" names a test case (suite: case), a break entry, or a row of `Wp_claude/tests/review49/audit49.py`
  (a short script for the lines that had no test of their own).
- Status:
  - OK: built as written;
  - FIXED: fixed in this package;
  - MISSING: not built;
  - DIFFERS: built in another way;
  - QUESTION: the line itself is unclear.
- The requirement column quotes the owner line in short (the full text is at the file:line).

| id | requirement (quoted, file:line) | where built | how checked | status | action |
|---|---|---|---|---|---|
| A01 | Q301 "the user layer loads several files per kind ... each with its own source label" (decision_log.md:71) | wp/catalog/store.py | test_pkg40* user-file cases (run_all) | OK | - |
| A02 | Q305 "every catalog entry carries everything it needs: a race ability taken alone brings its own statuses, charges, pools..." (decision_log.md:72) | wp/model/races.py ability_feat | test_pkg40b; p40-ability-statuses break | OK | in package 49 the status `tags` are now carried too (p49-status-tags) |
| A03 | Q307 "Azana's HP is the stated +12" (decision_log.md:73) | race data | test_pkg41* | OK | - |
| A04 | Q320 "every training purchase with a structured input that has a command gets a button with a choice dialog in the Training tab" (decision_log.md:74) | wp/ui training tab | ui test_p42* | OK | the professionalism button now goes the BY NUMBER path (test_pkg49b: training-same-path) |
| A05 | Q316 "the character NAME is apart from the file name" (decision_log.md:75) | set_character_name | test_pkg42* | OK | - |
| A06 | Q304 "weapons, armor / shields ... and spells ... are taken from the catalog; classes and weapon groups stay greyed" (decision_log.md:76) | catalog take | test_pkg42* | OK | classes are takeable since package 45 (D-C1); the newer owner decision wins |
| A07 | Q169 "the item's qualification abilities act at their level, only in a slot" (decision_log.md:77) | qualification | test_pkg43c/d | OK | - |
| A08 | Q117 "at the base only 'base buff' items give bonuses" (decision_log.md:79) | Item.base_buff | test_pkg44* | OK | the tower bonuses are base buff items (package 49) |
| A09 | Q286 "Heavy swing and Dragon tail ... end after the second zero initiative (full_ticks 2); no stack; used again ... refreshed" (decision_log.md:80) | race statuses | audit49 A09: 2 refresh_on_reuse statuses, full_ticks 2 | OK | - |
| A10 | Q330 "the sample 'Strong' is not a catalog item"; a base buff "occupies X base slots" (decision_log.md:81) | items.json, base view | audit49 A10: no strong item; equipping a base buff refused | OK | - |
| A11 | Q105 "Professionalism can be bought at most <character level> times" (training.md:117) | progression_cmds.buy_professionalism | audit49 A11: 2nd purchase at level 1 refused for a class WITHOUT own professionalism | OK | for a class WITH its own professionalism, package 49 changes it to a WARNING (owner "предупреждение, но не блок") |
| A12 | Q303 "no price = Add only" (classes.md, package 45) | catalog_buy | audit49 A12: Buy refused | OK | - |
| A13 | D-C1 "digitize class abilities of levels 1-6 as a catalog like races" (decision_log.md:82) | class_abilities/core.json | test_pkg45a-e | OK | - |
| A14 | D-C1 "levels 1-6" | data | audit49 A14: nothing above 6 | OK | - |
| A15 | D-C2 "Сила наследия = Подход" (classes.md) | koldun_approach group | audit49 A15: no own entry, 9 options, pick 1 | OK | - |
| A16 | choice groups "warn, never block" (classes.md, package 46) | class_view.warnings group_over | audit49 A16 | OK | - |
| A17 | Q342 "режь": every ability of a choice option is its own entry (decision_log.md:84) | data | test_pkg46a option-packs 26/26 | OK | the Волшебник professionalism is no longer an option; it is packs BY NUMBER (package 49) |
| A18 | catalog search "case-insensitive substring, Russian and English names ... live ... TOGETHER with every other filter" (catalog.md:76) | catalog tab | ui test_p46 | OK | - |
| A19 | Q337: no class skills / skill points / proficiency in the classes | classes data | audit49 A19 | OK | - |
| A20 | "Types as TABS ... each tab shows only ITS filters" (catalog.md:79) | catalog_filters.json | ui test_p46 | OK | - |
| A21 | "an entry WITHOUT a module is NOT found by the module filter"; "Классы вне модуля работают" (catalog.md:84) | catalog filter | ui test_p46; test_pkg46b | OK | - |
| A22 | Q333 / package 47 "Магическая башня дает 0 / 4 / 6 и так далее" (decision_log.md:88) | base slots formula | test_pkg46a tower by number; test_pkg49a tower-base-buffs | FIXED | the stale note (1 -> +1 ...) of the tower ability now says 1 -> 0, 2 -> 4, 3 -> 6 |
| A23 | modules.md:4 "Exactly one is active; Классик is the default" | mechanics | test_pkg47a | OK | - |
| A24 | modules.md:10 "Switching later: editor mode only ... NOTHING is converted or deleted" | mechanics_cmds | test_pkg47a | OK | - |
| A25 | modules.md:17 Классик "every current rule, unchanged" | mechanics.json (no effects) | test_pkg47a; p47-default-classic | OK | - |
| A26 | modules.md:21 Годбаунд: any class learns any spell; slots refused and hidden, kept | switches | test_pkg47a | OK | - |
| A27 | modules.md:32 Ранниаг brand, base +3, wear, energy | mechanics_cmds | test_pkg47a, test_pkg48a | OK | - |
| A28 | Q351 "Длинный полностью регенит все" (modules.md) | long rest | test_pkg48a; p48-long-energy | OK | - |
| A29 | Q354 "Компетенция фамильяра ... an EFFECT on the skill chosen for the familiar" (decision_log.md:91) | Feat.choice, skill:@choice | test_pkg48a familiar-skill | OK | - |
| A30 | summons.md:8 "A separate tab 'Призывы' ... a creature is made from a source ... or as an own one" | summons core (cards, templates) | test_pkg48b | OK (core) | the tab and windows are out of scope of package 49 (package text) |
| A31 | summons.md:13 "A saved card is a TEMPLATE, called with a 'Призвать' button" | summon_from_template | test_pkg48b; ui test_p49 summon-row | OK | - |
| A32 | summons.md:15 "No automation: spending charges or mana stays manual" | summon_cmds | audit49 A33 | OK | - |
| A33 | summons.md:16 "a creature with rounds shows 'Призыв X (N раундов)' and ticks at zero initiative" | summons.status_rows, tick | test_pkg48b (tick); ui test_p49 summon-row | FIXED | the rows existed in the view but the statuses block did not draw them; now it draws them (status_blocks StatusesBlock) |
| A34 | summons.md:19 "when its term ends, the creature becomes INACTIVE, a reminder appears, nothing is deleted" | summons.tick | test_pkg48b | OK | - |
| A35 | summons.md:20 "at HP 0 it is only highlighted red, never removed automatically" | summons.down; the summon row gets the danger style | ui test_p49 (row built), visual check by the owner | OK | - |
| A36 | summons.md:26 "Bonuses from the owner's class level are computed on read and never stored" | summons.value | test_pkg48b | OK | - |
| A37 | training.md:110 "A separate number (professionalism level), bought with training (300)" | prof_take | test_pkg49b prof-packs; p49-prof-pay | OK | - |
| A38 | package 49 "Buy pays 300 and adds 1 to the count; Add is free" | pack_cmds.prof_take | test_pkg49b prof-packs | OK | - |
| A39 | package 49 warnings "N is not count + 1" and "the count would exceed the level", never blocks | prof_take, class_view.warnings | test_pkg49b prof-over-level | OK | - |
| A40 | training.md:124 "Class abilities (ONLY class abilities) may reference professionalism level instead of character level." | formulas.variables: `professionalism` is a variable of EVERY formula carrier | audit49 A40 | DIFFERS | not closed silently: Q373 (should a race ability / item formula that names professionalism be refused?) |
| A41 | training.md:125 "Professionalism may also be a REQUIREMENT for activating items." | not built (items have no professionalism requirement field) | audit49 A41 | MISSING | Q374 (what the requirement is and what happens when it is not met) |
| A42 | D-C3 "Бафф это стандартный статус. Если это активка, то ее нужно вынести на панель и иметь возможность навести мышкой и увидеть КС, урон текущий и так далее" (package 49) | ClassActive + reminders panel buttons with a hover | test_pkg49a, test_pkg49b hover, ui test_p49 active-button | FIXED | see A50 |
| A43 | Q358 "hate tokens: a counter with no max" (package 49) | koldun_eldri_hate pool max "" | test_pkg49a hate-over-level | FIXED | - |
| A44 | Q359 "Отступник Фамильяр = the Волшебник familiar, by the Отступник level" | otst_familiar data | test_pkg49a otst-familiar | FIXED | - |
| A45 | Q360 "Поле защиты: deflection AC = overload while the mark is on" | abjuration_1 effect, condition status_tag:field_mark | test_pkg49a field-defence | FIXED | - |
| A46 | Q365 "the familiar skill counts as specialized and advanced; Клементин stays Кулинария +9" | ability_choice.counted_tiers | test_pkg49a familiar-spec-adv; test_pkg49b clementine | FIXED | - |
| A47 | "Контроль поля: an active that sets overload to 4 and spends 1 cantrip; refused at 0; the hover shows cantrips left" | prof_field_control active | test_pkg49a field-control; ui test_p49 | FIXED | - |
| A48 | "Волшебник 1 = Научное колдовство + Контроль поля + 1 spell; Волшебник 2 = Магическая башня + 1 spell; 3+ = 1 spell" | packs volsh_prof_1..6 | test_pkg49b prof-packs; p49-prof-pack-data | FIXED | - |
| A49 | "Колдун: odd = spell DC +1; even = a spell a circle above; each purchase = a reminder" | packs koldun_prof_1..6 (reminder notes) | test_pkg49b koldun-prof | FIXED | the DC +1 stays a reminder: Q372 |
| A50 | D-C3 on the three classes (Волшебник, Колдун, Отступник) | class_abilities/core.json | audit49 A50: 35 actives with a hover | FIXED | the 25 Отступник secrets were plain "spend N" trigger buttons with no hover; now they are actives (spend the unstable energy, hover = their numbers). Left as plain pool buttons: the hate +1 / -1 and the unstable energy gain (bookkeeping counters, not abilities) |

## Summary
- Rows: 50.
- OK: 37.
- FIXED in this package: 11 (A22, A33, A42-A50).
- DIFFERS / MISSING, sent to questions: 2 (A40 -> Q373, A41 -> Q374).

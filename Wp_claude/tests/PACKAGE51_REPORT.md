# Package 51 report: character creation and cast in the window, owner answers Q376-Q381, DESIGN.md, docs, tokens

## Done
- Owner answers recorded: RULES/classes.md "Owner answers [OWNER 2026-12-08, package 51]" (Q380, Q381, cast),
  RULES/training.md learn_spell (Q377), RULES/buffs.md target spell_balance_free (Q381); closed in
  ARCH/decision_log.md (end) and word for word in ARCH/questions_archive.md "Moved in package 51".
- Part 1, character creation (GP03-GP06):
  - Character > "Новый персонаж" asks the name and starts from factory.new_character() (Q376; Session.new_player).
  - The class card (Character > Class card, and Catalog > "Class card", editor mode; form "class"; command
    set_class_numbers): BAB, Fort / Ref / Will (typed-numbers classes), caster type (mana / slots) and class mana
    (any class). The numbers live in the class record (Character.class_info) and add to the stored base; Sources of
    mana / BAB / saves name the class ("Волшебник"). The sheet form has no class numbers. The same class taken again
    keeps them.
  - Migration with no data loss: Klementin (tests/characters/make_clementine.py, clementine.json): mana 8 = 6 race +
    2 class, BAB 0, Will 2, caster mana; the demo character's mana 8 moved into its class. Found on the way: the old
    Klementin caster "mage" was not a caster type (the core names "mana" / "slots"), so he could never cast.
  - The level HP roll: the experience strip button "Хиты уровня" (level 1 for everyone, later in the editor mode),
    the roll 1..the class die, journaled (set_hp_roll); Character > HP rolls.
  - The choice window (Character > Choices, the Race / Feats tab "Выбор...", and at once after a catalog / pack Add of
    an ability that asks a choice): skill choices (the familiar skill) and the new kind "stat" (one of the six).
  - Menu enabling refreshed after every command (the class card was grey after taking a class until the language or
    the editor mode changed).
- Part 2, cast (GP01, GP29):
  - Spells tab: "Произнести" (the selected spell, cast_spell with its id) and "Заговор (cur/max)" (circle 0, spends the
    class cantrip charge, 5 a day; refused at 0). The hover of a spell and the result: circle, spell DC, mana, balance,
    overload, slot, armor penalty, failure chance, and with too little balance OT / pain / concentration DC: a dry run
    of the core (ui_data.cast_offer), no rule in the UI. A failure chance asks the player's roll (resolve_spell_failure).
  - Магия в доспехах: the effect spell_balance_free 1 with the manual condition "в своём доспехе-фокусе" (Q381).
  - Learn-spell dialog: the source training / professionalism; professionalism = free, one per professionalism
    purchase, none left -> learned with a warning shown in the window (Q377). Klementin 1.11 ends at 0.
  - There is no spell list on the combat tab, so the button is only on the Spells tab.
- Part 3: the autosave setting (Settings tab check box, default on). Off: closing the window, opening another
  character or making a new one with changes asks "Сохранить / Не сохранять / Отмена"; Cancel keeps everything (Q379).
  The status dice: the field per_tick_dice already existed (package 44) in the status form (editor mode); the
  walkthrough now types 1d4 there and the program rolls at every zero initiative (Q378, D41).
- Part 4: Wp_claude/DESIGN.md (11 principles, each with its source); working docs cut and archived (table below);
  GAPS_50 rows of P51 closed.
- Part 5: start-cost measurement from the session logs; CLAUDE.md is now the one start file with the reading
  discipline and a "Now" block (numbers below).

## Walkthrough steps re-run (ok / failed)
Driver: Wp_claude/tests/walkthrough/run_walkthrough.py -> Wp_claude/tests/WALKTHROUGH_51.md (78 rows: 68 work,
4 partly, 6 no; driver errors 0). The steps of this package:

| step | result | note |
|---|---|---|
| 1.1 New character | ok | Character > Новый персонаж, factory start (Восприятие, Поиск, Безоружный бой) |
| 1.8 / 1.8b familiar skill | ok | Feats tab "Выбор..." -> the choice window -> Кулинария |
| 1.9 class numbers | ok | the class card: BAB 0, saves 0 / 0 / 2, caster mana, class mana 2; Sources: "Волшебник"; mana max 8 |
| 1.10 level 1 HP | ok | "Хиты уровня" -> 4 (class die d4); HP 4 / 4 |
| 1.11 training | ok | Expeditious Retreat free (professionalism); training left 0 (owner 0) |
| 2.2 close asks | ok | autosave off: asked; Cancel kept the window; Save wrote spirit 4 |
| 4.1 learn Shield | partly | price 13 in every case: the book discount is not answered (Q377, kept) |
| 4.2 spell hover | ok | circle, DC, mana, overload in the hover |
| 4.3 spell upgrade | ok | paid 25 |
| 4.4 Cast | ok | mana 8 -> 7, balance 4 -> 3, overload 0 -> 2; the result names circle 1, DC 13 |
| 4.5 Cantrip | ok | "Заговор (5/5)" -> "(4/5)"; overload +4 (2 x 2) |
| 6.2 bleeding 1d4 | ok | dice typed in the status form; the program rolled at each zero initiative |

Still "no" (not in this package): 1.11a training catalog (G6, Q356), 2.4 the hand-made file differs in items, 3.1 /
5.1 Class tab placeholder (P52), 5.2 field mark drop (Q368), 7.4 the base (P52). The Russian-text flag on 1.1 / 1.8b /
3.1 is the factory weapon record "unarmed" (latin, known since package 50).

## Docs table
| file | size before | size after | what changed |
|---|---|---|---|
| CLAUDE.md | 8957 | 5930 | the one start file: hard rules short, "Now" block, reading discipline, task table by section; old text word for word in archive/CLAUDE_before_51.md |
| Wp_claude/START.md (owner guide) | 8040 | 6837 | untrue parts fixed (modes D20, file size 500, D1-D44, DESIGN.md); the old plan and legacy-code notes to archive/start_old_sections.md |
| Wp_claude/ROADMAP.md | 15444 | 6605 | Phases 0-3, the old "class system not built" note and the per-package lines of 32-47 (duplicates of history) to archive/roadmap_done.md; P51 marked done |
| Wp_claude/GOTCHAS.md | 2554 | 1287 | 17 legacy tkinter lines to archive/gotchas_legacy.md; 2 new lines (caster types, menu enabling) |
| Wp_claude/STATUS.md | 2633 | 2853 | package 51 |
| Wp_claude/OPEN_QUESTIONS.md | 9697 | 7911 | Q376, Q378-Q381 closed; Q377 cut to the discount part; Q382, Q383 new |
| Wp_claude/PROMPT_TEMPLATE.md | 1279 | 1389 | reading rule (CLAUDE.md only, sections) |
| Wp_claude/DESIGN.md | 0 | 5033 | new: 11 principles with sources |
| ARCH/ui_gaps.md | 13948 | 0 | every row done since package 31: moved to archive/ui_gaps.md (links fixed) |
| ARCH/ac_variants.md | 187 | 0 | a pointer only: moved to archive/ |
| ARCH/mechanisms.md | 46597 | 47913 | Class catalog and Training purchases: package 51 lines |
| ARCH/settings.md | 4858 | 5302 | autosave and closing |
| ARCH/decision_log.md | 27003 | 28985 | package 51 owner answers; the CLAUDE.md working rules kept |
| ARCH/questions_archive.md | 92214 | 97347 | Q376-Q381 word for word |
| ARCH/history.md | 19486 | 20243 | one line |
| ARCH/view_contract.md | 45609 | 45866 | regenerated (view choices) |
| ARCH/decisions.md, surfaces.md, panels.md | 19359 / 12085 / 2736 | +13 each | link to archive/ui_gaps.md |
| ARCH/rules_archive.md, class_playbook.md, summons_ui_memo.md | 10526 / 11535 / 7343 | same | checked: current, no duplicates of the working docs |
| REVIEW_PACK/RULES_PACK.md | 263929 | 266123 | regenerated (RULES changes) |
| tests/PACKAGE1-22 reports (15 files) | 169178 | 0 in tests/ | moved to archive/reports/ (old format; test_reports checks 23+) |
| tests/GAPS_50.md | 14036 | 14788 | P51 rows closed |

No owner decision was deleted: everything moved is word for word in Wp_claude/archive/.

## Token numbers
Estimate: characters / 3.5 (English), / 2 (Russian). Measured from the session logs (assistant calls deduplicated by
message id; context = input + cache read + cache creation tokens).

Start of a fresh session (before the first real work):
| what | before | after |
|---|---|---|
| CLAUDE.md (loaded by itself) | 8502 chars, ~2530 tokens | 5891 chars, ~1690 tokens |
| STATUS.md (was: "any task") | ~750 tokens | 0 (the "Now" block; read only when needed) |
| GOTCHAS.md (was: "any task") | ~730 tokens | 0 at start (~370 tokens before code changes) |
| memory / skill files of the project | none | none |
| project start files total | ~4000 tokens | ~1700 tokens |
| the package text (package 51) | ~2500 tokens | ~2500 tokens |
| the first call of a fresh session, measured (system prompt, tools, CLAUDE.md, git status) | 76-80k tokens | ~77k (expected) |

So the project files are ~5 % of the start; the rest is the app's system prompt and tool list (not ours to cut).
The files read at the start stay in the context of EVERY later call: ~2300 tokens less per call x ~300 calls
(package 51) = ~0.7M context tokens per package (~1 %).

Per package (packages 48-51):
| package | session | calls | first call context | average context per call | context tokens summed |
|---|---|---|---|---|---|
| 48 | continued (after 45-47) | 203 | 123k | 230k | 46.8M |
| 49 | continued | 446 | 106k | 212k | 94.7M |
| 50 | continued | 98 | 189k | 286k | 28.0M |
| 51 | NEW session | 300 | 80k | 207k | 62.1M |
(earlier, for comparison: 43 new 76k / 253k; 44 new 79k / 211k; 46 continued 113k / 265k.)

Comparison: a package in a continued session starts with 95-190k of old context instead of ~80k: 15-110k more on each
call until the next automatic compaction (the context is now capped near 366k by compaction; the 10-day session of
packages 1-44 averaged ~450k per call). Package 50: ~110k extra x 98 calls = ~10M of its 28M (~40 %). A new session
costs the start once (~80k, of which our files ~1.7k).

Recommendation: a NEW session (/clear) for every package; CLAUDE.md as the only start file; read by section. The
main cost is the working context of a package (average ~210-290k per call), not the start: keep tool output short
(no long logs, grep instead of whole files, run tests into files and read the summary line).

## Tests and breaks
- `python Wp_claude/tests/run_all.py`: suites 168, passed 168, failed 0 (re-run after the docs moves: the same)
- `python Wp_claude/tests/break_check.py` FULL (package 51 changed engine mechanics: class numbers, cast, cantrip
  charge, the professionalism spell, autosave): FULL (package 51 changed engine mechanics): entries 902, caught 900, 2 "not applied" (p45-cls-typed, p47-gb-caster: their lines moved by the package 51 edits of classes.py / rule_set.py); both retargeted, re-run: 2 / 2 caught. Final: 902 / 902 caught.
- During the parts: break_check p51 (17 entries; the first run missed p51-prof-free: the test now checks the stored
  cost of the spell, then caught) and p50.
- New tests: model/test_pkg51a.py (14 cases, numbers by hand: Klementin mana 6 + 2 = 8, BAB 0, Will 2; cast circle 1
  mana -1 balance -1 overload +2, DC 10 + 1 + Int 2 = 13; cantrip 5 -> 4, 0 refused; professionalism spell 0 then a
  warning, training spell 20 + 10 = 30; Magiya v dospekhah balance 0), ui/test_p51.py (12 cases through the window).
- New breaks: Wp_claude/tests/breaks/pkg51.py (17 entries).
- Changed old tests: test_pkg47b (the professionalism spell source is now "professionalism", Q377), test_p42e (the
  spell hover has the cast lines after the text), topics table (set_class_numbers; set_hp_roll refreshes training).

## Changes to old rules
- RULES/classes.md: new section "Owner answers [OWNER 2026-12-08, package 51]" (class numbers by the class record,
  Magiya v dospekhah as an effect, the cantrip charge).
- RULES/training.md learn_spell: the professionalism source (free, one per purchase, warning when none left).
- RULES/buffs.md: the target spell_balance_free.
- Klementin's sheet numbers (mana +2, BAB, Will, caster) moved from the sheet into his class (same totals).

## Assumptions
- Q380 "Мана — это источник из класса. Как и ББА, как и базовые спасброски (от класса + модификаторы статов +
  остальное).": the class numbers ADD to the stored sheet base (0 by default) so nothing typed earlier is lost; class
  mana and caster type count for any class, BAB / saves only for typed-numbers classes (D-C1: the others grow by level).
- The class card is an editor-mode window like the sheet editor (owner package 41 decision 2: free changes only in the
  editor mode).
- Q377 "Клем получает в свою книгу ОДНО заклинание макс. круга за то, что взял себе профессионализм. Оно ничего не
  стоило": with none left the spell is learned with a warning (the package allowed "refused or warned"; DESIGN 4: warn,
  never block). The max circle is not checked (Q366: the circle is not a number of the sheet).
- Q381 "no balance penalty from casting in the focus armor": the whole balance cost of the cast is 0 while the manual
  condition is on (Q383 asks to confirm).
- The spell DC shown = the class number spell_dc_base + circle (the existing class data); a class without it shows no DC.
- The cantrip charge is linked by the class data (classes.json cantrip_charge = the ability that holds "5 кантрипов
  в день").
- Q379 "Off: on closing with changes, ask": opening another character or a new one with changes asks the same.
- The choice "+2 to a stat" (package text): built as the choice kind "stat"; no shipped race entry uses it yet (Q382).
- Отбросить материалы: no feat text in the owner data, stays text (Q381 as answered).

## Open questions (ids)
- Q377 (the book discount part only), Q382 (which race entries ask "+2 to a stat"), Q383 (the reading of Магия в
  доспехах). Still open from before: Q366-Q374.

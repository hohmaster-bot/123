# Package 63 report: the owner answers to the release-candidate questions (QUESTIONS_RC.md)

Branch `Rework`. Owner text: "PACKAGE 63 — OWNER ANSWERS TO THE RELEASE-CANDIDATE QUESTIONS (QUESTIONS_RC.md)", owner
answers 2026-12-14. Classic stays a RELEASE CANDIDATE: nothing is called v1.0 (the owner declares it). This package
changes engine mechanics (the balance of ability damage, the skill penalty of the heavy load, the short and the long
rest, the state below 0 HP), so the FULL break_check ran once at the end; during the work only the suites of the
changed parts ran (owner test budget).

## Part 0: look (before the package)
1. Ability damage / drain: `edit_ability` (wp/commands/edit_cmds.py) lowered the balance by 2 / 3 per point and
   floored it at 0 (package 61, Q440 (b)): no pain, no ОТ.
2. The heavy load -2 (package 61): `derived_view.armor_skill_penalty` = the items part + the load part, given to every
   skill that takes the armor penalty (the mark armor_penalty_applies).
3. The short rest (package 62 dialog): the heal and the pain any number of times, the ability damage per point per
   ability; the core `rest.spend` had no "taken" record.
4. The long rest did not touch statuses: a status in rounds (Утомлён) stayed until ended by hand (Q444).
5. Sources: the model view already had the zero rows (ББА 0, Сил 0, Боль 0, Мораль 0); the DIALOG hid every row of
   value 0 (show all off) and the hover said «источников нет (0)» (Q449).
6. The state below 0 HP (`Character.negative_state`, dying / resting / stabilized; the tick takes 2 / 1 / 0 HP) was
   only shown on the combat tab line; no command set it. "в статусах нет?" - checked: the status catalog
   (wp/catalog/data/statuses/core.json, classic.json, spells_auto.json) has NO such states, so the control was added.

## Done
Closed as built (the owner did not object; RULES lines [OWNER 2026-12-14]): Q368, Q369, Q371, Q394 (RULES/classes.md
"Owner answers [OWNER 2026-12-14, package 63]"), Q439 (RULES/combat.md "Maneuvers"), Q443 (RULES/stats.md "Stats line
colours").

P1 - Q440 CHANGED («истощение и урон наносит боль и ОТ»): `edit_ability` sends the balance loss (2 x damage points,
3 x drain points) through the balance hit of `damage_to_balance` (core damage.balance_hit): the balance floors at 0,
the part below 0 becomes ОТ and gives +1 pain (pain entry «урон / истощение характеристики: перелив баланса»); HP
untouched; a restore gives no balance back. One ability change = one hit (Q450). The message and the journal line:
«Урон Силе 2: Сила 14/16, баланс −3, ОТ +1, боль +1». RULES/stats.md, resources.md "Balance".

P2 - Q441 CHANGED: the heavy load -2 only on the skills of Сил and Лов (`load_skill_penalty(ch, skill)`; the items
part of the armor penalty unchanged); the skill Sources name the load row only there. The dodge cap +2 and -10 ft
stay. RULES/gear.md "Weight". (The owner's "Climb" is Атлетика (Сил) in this skill list, Q451.)

P3 - Q446 CHANGED: every short rest option once per rest except the heal: `rest.REPEATABLE = (heal,)`,
`ShortRest.taken`, `option_taken`; a second take is refused with «Уже взято в этом отдыхе: ...» (reason
rest_option_taken). The dialog: every box but the heal 0..1; ability damage one point of ONE ability: picking one
greys the others with the hover «уже взято в этом отдыхе»; the texts say «один раз за отдых». Mana: once (so always
the free one). RULES/rest.md "Short rest".

P4 - Q444 CHANGED: the long rest ends every active status counted in rounds (`effects.ends_on_long_rest`), unless the
new status field «Не снимается длинным отдыхом» (`keep_on_long_rest`, default off) is on: in the status forms
(statuses, statuses_own), the catalog schema of statuses, the spell status block (the form table and the catalog
table; a yes / no value), race statuses. Until-ended statuses untouched. The message of the Rest tab button: «Долгий
отдых: всё восстановлено. Закончились статусы в раундах: Утомлён.» A status the long rest ends gives its aftermath;
an aftermath in rounds ends in the same rest (Q452; the dispatch skips what the long rest handled). RULES/rest.md
"Long rest", buffs.md "Duration kinds".

P5 - Q449 YES: a number whose parts are all 0 shows its zero parts in the Sources table (never empty) and the line
«Все части равны 0: Волшебник (класс) 0 + Сил 0 + боль 0 + мораль 0 = 0»; the hovers show the same formula instead
of «источников нет (0)». (The class row is named by the class, Q380: «Волшебник (класс)» is the ББА part.)

P6 - Q426 ADD: the combat tab defense / state line has «Ниже 0 ХП: [не выбрано / при смерти / без сознания /
стабилизирован]» while HP < 0 (each item's hover gives the HP per tick from the constant: −2, −1, 0); one command
`set_negative_state` (journal, undo); refused at HP 0+ (the state exists only below 0); stabilized without
auto-stabilize is set with the warning «нужен успешный бросок d100 от 90 ...» (warn, never block). The statuses
window shows the state in «Активные сейчас» and «Все» (source «Состояние», state «пока ХП ниже 0»). The tick takes
the HP of RULES (dying 2, resting 1, stabilized 0). RULES/resources.md "Pain".

## Numbers (tested, by hand from RULES)
- P1: balance 5, Str damage 1 -> 3, no pain; balance 3, damage 2 (needs 4) -> 0, ОТ 1, pain +1; balance 2, drain 1
  (needs 3) -> 0, ОТ 1, pain +1; balance 0, damage 1 -> ОТ 2, pain 1; balance 0, damage 3 -> ОТ 6, pain 1; HP 10
  unchanged everywhere; restore 2 -> no balance back.
- P2: 80 L with Str 10 (light max 59): Атлетика (Сил) -2, Акробатика (Лов) -2, Восприятие (Муд) 0 (also with the
  armor penalty mark on); 59 L: 0.
- P3: pain twice -> refused; heal 3 picks -> BP 5 + 1 - 3 = 3, HP 1 + 5 x 4 = 21; Str then Dex damage -> refused; Str
  once -> Str 0, Dex 1. Window: Klementin HP max 24, damage 25 (mana 8 first) -> the dialog: Str picked, Dex greyed.
- P4: Утомлён 12 rounds -> off after the long rest; with the flag -> on, 12 left; until-ended -> on; the catalog rage
  example (6 rounds, aftermath x lasted) after 3 ticks and the long rest: nothing active.
- P5: Klementin melee attack: 4 rows (class, Сил, боль, мораль), the formula line; the hover ends «... 0 = 0».
- P6: HP -3, a tick: dying -> -5, resting -> -4, stabilized -> -3, none -> -3; HP 2 dying -> refused; healed to 0 ->
  cleared.

## Tests and breaks
All run in this session.
- During the work (owner test budget): only the suites of the changed parts: the new test_pkg63a (35 of 35) and
  test_p63 (4 of 4, window), and the suites that touch the changed code (ability damage, heavy load, rests, statuses,
  aftermath, Sources, combat line, status window, i18n, ASCII, rule literals, module size, view contract: 66 suites, all
  pass after the changes below). Two stale tests changed with the owner rules: test_pkg61c "floor" (balance 1, damage
  1 -> 0, ОТ 1, pain 1) and test_p62b "rest-options" (one point of Str per rest: damage 1, BP 1). Two generated files
  regenerated (tools/i18n_report.py -> TRANSLATION_TODO.md, tools/make_view_contract.py -> ARCH/view_contract.md).
- End, run_all (once): suites 199, passed 198, failed 1: test_review_pack r-up-to-date (the review pack is a generated
  copy of RULES; my RULES changes made it stale). Regenerated with tools/make_review_pack.py; test_review_pack rerun:
  6 of 6. (After run_all one text changed: the stabilized item hover «стабилизирован ({n} ХП за тик)» instead of
  «−0»; test_i18n and test_i18n_p60 rerun: pass.)
- FULL break_check (once, at the end, mechanics changed): entries 1132, caught 1130, missed 2, both MOVED patterns of
  this package's edits (not a lost rule): p35-zero-rows (the zero rows filter of dialog_logic.visible_rows, now with
  the all-zero fallback) and p61-heavy-skill-row (the heavy load Sources row, now outside the armor penalty block).
  Both entries updated to the new place and rerun: 2 of 2 caught. Earlier moved and updated before the run:
  p61-balance-floor, p61-heavy-armor-penalty (both caught in the full run).
  New: `Wp_claude/tests/breaks/pkg63.py` (24 entries, all caught in the full run).
- Not run (not changed by this package): the walkthrough and the button sweep of package 62.

## Changes to old rules
- RULES/stats.md, resources.md "Balance": the package 61 floor «no pain, no OT» REPLACED by the owner line (Q440).
- RULES/gear.md "Weight": the heavy load -2 no longer on every skill with the armor penalty: Сил / Лов skills only.
- RULES/rest.md "Short rest": the heal any number of times, everything else once (the pain was any number of times,
  the ability damage one point per ability); mana "free once, then 1 BP" -> free, once.
- RULES/rest.md "Long rest", buffs.md: round statuses end at the long rest (were kept until ended by hand).
- RULES/resources.md "Pain": the state below 0 HP has a control (was shown only).
- Tests changed with the rules: test_pkg61c "floor" (balance 1, damage 1 -> 0, ОТ 1, pain 1), test_p62b
  "rest-options" (one point of Str: damage 1, BP 1). Break entries moved: p61-balance-floor,
  p61-heavy-armor-penalty, p61-heavy-skill-row, p35-zero-rows.

## Assumptions
Q450 (one ability damage / drain entry = one hit; the combat cap does not drop), Q451 (a Сил / Лов skill gets the
load -2 by its ability alone), Q452 (the aftermath of a status ended by the long rest; a round aftermath ends in the
same rest), Q453 (HP below 0 with no state chosen: no HP per tick, unchanged - open, needs the owner).

## Open questions (ids)
New: Q450, Q451, Q452, Q453. Closed: Q368, Q369, Q371, Q394, Q426, Q439, Q440, Q441, Q443, Q444, Q446, Q449 (word for
word: ARCH/questions_archive.md "Closed in package 63"; ARCH/decision_log.md). Still open and not in this package:
Q448 (the Journal in Russian; the owner did not answer). All 50 open: QUESTIONS_RC.md (regenerated).

## Screenshots (dark)
rest_dialog_once_dark.png (the short rest dialog: Сила picked, Ловкость greyed), sources_zero_dark.png (the melee
attack of Klementin: the zero parts and the formula), combat_negative_dark.png (the combat tab: «Ниже 0 ХП: при
смерти»), status_window_state_dark.png («Активные сейчас»: «При смерти (ХП ниже 0)», source «Состояние»).

## Готовы ли мы
Да, для игры Клементин в Классике, ещё ближе, чем в пакете 62. Ответы владельца 2026-12-14 встроены: урон и
истощение характеристик теперь дают боль и ОТ, если баланса не хватает; штраф тяжёлой нагрузки только у навыков
Сил и Лов; в коротком отдыхе каждый вариант, кроме лечения, берётся один раз (окно это показывает); долгий отдых
снимает статусы в раундах (Утомлён после ярости), кроме отмеченных «Не снимается длинным отдыхом»; окно «Источники»
больше не бывает пустым; состояние ниже 0 ХП выставляется на вкладке «Бой» и видно в окне статусов. Что осталось до
1.0 - решать тебе: 1) Q453 - считать ли «при смерти» без выбора (сейчас без выбора ХП на тике не теряются) и Q448 -
русский журнал; 2) одна пробная игровая сессия с Клементин. Если после неё нет замечаний - можно объявлять версию
1.0.

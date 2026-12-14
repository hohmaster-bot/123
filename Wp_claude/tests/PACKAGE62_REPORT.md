# Package 62 report: the full check of Classic (release candidate)

Branch `Rework`. Owner text: "PACKAGE 62 — FULL CHECK OF CLASSIC (release candidate; NOT v1.0)". Owner 2026-12-14:
"версия 1.0 будет, когда я решу, что мы готовы". This package makes a RELEASE CANDIDATE and the list the owner needs to
decide; nothing is called v1.0, nothing is tagged. The package changes engine mechanics (ability damage / drain through
edit_ability, the drain notes, the short rest options in the window), so the FULL break_check ran once at the end.

## Done
P0 (allowed fix and addition, commit 4f60a5a):
1. Ability damage / drain in play: HP «Получить урон» lists «Урон характеристике: Сила ... Харизма» and «Истощение:
   <six>»; the points go to the ability through `edit_ability` (damage x2, drain x3 balance loss, floor 0), never to
   HP; the journal line and the message: «Урон Силе 2: Сила 14/16, баланс −4». The drain keeps its entries (when,
   points, the source text: `Ability.drain_notes`); no rest restores drain; the short rest «1 стат — 1 БП» restores
   damage only. Injuries tab section «Истощение характеристик» (ability, points, when, source) with «Снять
   истощение...» (max and current back, no balance back).
2. The stats line of the identity block: «Сил 11, Лов 10, Вын 11, Инт 14, Муд 10, Хар 11» (current values), red if
   lowered, green if only bonuses (theme tokens stat_good / stat_bad in the 3 themes), hover = the breakdown, a click
   opens the Sources of that ability (new Sources prefix `ability:`). Abbreviations Сил, Лов, Вын, Инт, Муд, Хар
   everywhere (Лвк -> Лов, Мдр -> Муд; Q432 closed).
3. The tab «Характеристики»: rows «Сила: 13 (+1)», columns base / race / bonuses / damage / drain / mod, a Sources
   button per ability, buttons «Урон характеристике...», «Истощение...», «Восстановить...».
4. Fix found on the way: N pinned tab rows are exactly N rows (16 tabs in 5 rows were 4 rows).

P1 walkthrough (commit 8b06c63): `tests/walkthrough/wt_62.py` + `wt_62c.py` (the owner scenario a-d through the
window, Russian, dark) and `run_walkthrough.py` writes `Wp_claude/tests/WALKTHROUGH_62.md` (every step, expected from
RULES, real result, PASS / FAIL) plus the re-run of the old sections 0-10 (stale checks of packages 50/51 updated:
1.11a Грамотность is a catalog feat, 5.1 the Class tab exists, 10.3 «Травма вылечена» exists).

P2 every button (commit 8b06c63): `tests/walkthrough/button_sweep.py` writes `Wp_claude/tests/BUTTON_SWEEP_62.md`.

P3 fixes (commit 19bf23f), each with a test (`ui/test_p62b.py`) and a break entry:
1. The catalog entry codes were unreachable from the window: buttons «Копировать код» / «Вставить код...» in the
   catalog window (gear.md "Item codes / sharing"; a broken code is refused with the reason).
2. «Короткий отдых» ran only the free gains: no BP option of rest.md could be bought. Now a dialog lists the options
   the rest view offers (heal, charges, spirit, ability damage per ability, pain, mana, divine slot) and runs one
   short_rest command; nothing to restore -> the status bar says so (it was a silent button).
3. Settings and the theme editor named the shipped themes «Dark / Light / Grey-blue»: now Тёмная / Светлая /
   Серо-синяя.
4. «Выбор способностей...» listed skill ids (perception, magic_art ...): now the Russian skill names.

P4: `Wp_claude/tests/QUESTIONS_RC.md`: every open question (58) in one Russian line (assumption, meaning for play,
recommendation), groups «Нужно ответить до игры» (13) and «Можно потом» (45).

P5: STATUS.md (Classic release candidate, waiting for the owner), ROADMAP.md (release candidate, the owner declares
v1.0, the list «После выпуска»), START.md section 9 «Как играть» (start, new character, a session, backups on
Windows), ARCH/history.md, the CLAUDE.md "Now" block, OPEN_QUESTIONS (Q443-Q449 new, Q432 closed, Q440 (d) done;
decision_log and questions_archive appended).

## Walkthrough (WALKTHROUGH_62.md)
- The package 62 scenario: before the fixes 29 steps, 17 PASS, 12 FAIL (2 program bugs: the short rest options and
  the entry codes unreachable; 10 errors of my driver or my expectation: e.g. Ragmal damage hits mana first, a cantrip
  with metamagic needs level 2, the status window opens on "active now"). After the fixes: 32 steps, 32 PASS.
- The old sections 0-10 re-run: before 80 steps, 76 works; after 81 steps, 74 works, 4 partly, 3 no. The non-works
  are not program bugs: 1.12 (the brand line exists only with Ranniag; the driver checks it on Classic), 2.4 (the
  hand-made Klementin vs the made one differ in Грамотность and items: two ways of building the same sheet), 3.2
  (Sources of a number whose parts are all 0 open with an empty table: Q449), 4.1 (the bond book discount: Q377 was
  answered by the price staying), 5.2 (the field mark is an until-ended status, ticks do not end it), 6.3 / 7.1
  (old "partly" notes of package 51, the buttons exist). The "Russian text: no" marks of 0.5, 1.1, 1.3, 1.5, 8.1 are
  proper names (font names, the typed name "Klementin", module names "Pathfinder 1e (OGL)", "Psionics (SRD 3.5, OGL)").

## Every button (BUTTON_SWEEP_62.md)
- Every tab (16), every page window opened from the menu, every main menu item, every enabled button / menu item once,
  safe answers. Before the fixes: 512 presses, 480 clean, 0 exceptions, 0 raw keys, 4 English, 28 silent. After the
  fixes (and the sweep also watching the style, the font and the toggles): 512 presses, 506 clean, 0 exceptions,
  0 raw keys, 2 English (proper names only: module names; font names and «English» as the language's own name),
  4 silent, each checked by hand: «Все» (already the filter), «Бой» (already the tab), «Тёмная» (already the theme),
  «Сохранить как...» (the safe answer cancels the file dialog).
- Not covered by the sweep: the texts inside table cells and list rows (only labels, buttons, tabs, combo items and
  messages). Known English there: the Journal tab lines (Q448), spell data (stays English).

## Tests and breaks
All run in this session.
- During the work (owner test budget): only the suites of the changed parts (test_pkg62a 15/15, test_p62 3/3,
  test_p62b 4/4, i18n, ASCII, rule literals, module size, shell, view contract, themes, resources, combat34,
  ui_logic35, p35a, review pack) and the break entries `p62-` (22 of 22 caught).
- End, run_all: my first attempt crashed inside the runner because I had set PYTHONIOENCODING=utf-8 (the runner
  reads the suites in cp1251); not a suite failure. The run with the plain command: suites 197, passed 194, failed 3,
  all caused by this package: test_i18n_p60 r-placeholders (the English ability hit texts had other placeholders than
  the Russian: fixed in en.json), test_ui_logic35c r-heavy (I had added the tab «Характеристики» to the expand-button
  tabs, not in UI_WISHES 9: reverted), test_tabs35 t-rest («Короткий отдых» now opens the options dialog: the test
  accepts the dialog, the expectation short_rest unchanged). After the fixes: those suites pass; the final run_all:
  suites 197, passed 197, failed 0.
- FULL break_check (once, at the end, mechanics changed): entries 1108, caught 1107, missed 1: p35-tab-rest MOVED
  (the short rest now runs from wp/ui/rest_dialog.py); the entry updated to the new place and rerun: caught.
  New: `Wp_claude/tests/breaks/pkg62.py` (22 entries).
- Not in run_all (discovery runs, run here): `walkthrough/run_walkthrough.py` (WALKTHROUGH_62.md) and
  `walkthrough/button_sweep.py` (BUTTON_SWEEP_62.md).
- Screenshots (dark): identity_stats*_dark.png, tab_abilities_dark.png, injuries_drain_dark.png, ru_tab_<every
  tab>_dark.png (16 tabs), dark.png and wt_62_main.png (the main screen), wt_*.png of the walkthrough.

## Changes to old rules
- None of RULES changed. The texts: Лвк -> Лов, Мдр -> Муд (owner, package text).

## Assumptions
Q443 (the race part counts as the base in the stats line colours), Q444 (round statuses stay through the long rest),
Q445 (the spell school words stay English), Q446 (the short rest options: how many times each), Q447 (the button
words of the entry codes).

## Open questions (ids)
New: Q443, Q444, Q445, Q446, Q447, Q448, Q449. Closed: Q432; Q440 (d) done. All 58 open: QUESTIONS_RC.md.

## Not in the release candidate
- The Journal tab lines in Russian (Q448); the zero parts in Sources (Q449); a button for the state below 0 HP (Q426).
- From the owner list «После выпуска» (ROADMAP.md): the shared catalog from spreadsheets, the site «Предметы» inbox,
  summons windows, Lite, the settings simplification, classes Рейнджер / Скаут / Механик, multiclass, Russian race
  ability texts (Q436), the main window wider than 1280 px.
- The doll picture (the doll is a list), PDF export; on purpose: money, session start / end.
- The light / grey-blue screenshots regenerated by the tests are left uncommitted (owner: dark only).

## Готовы ли мы
Да, для игры Клементин в Классике. Проход игрока по сценарию пакета (снаряжение, тренировка, бой с давлением,
атаками, заклинаниями, метамагией, уроном характеристикам, статусами, яростью; отдых, травмы, конец цикла, новый
уровень; каталог) проходит целиком через окно: 32 шага из 32. Каждая кнопка нажата: ни одной ошибки программы, ни
одного сырого ключа. Найденные ошибки исправлены и закрыты тестами. Что мешает назвать это 1.0 - решать тебе:
1) ответы на 13 вопросов «нужно ответить до игры» в `tests/QUESTIONS_RC.md` (главное: Q444 - снимать ли статусы в
раундах долгим отдыхом, Q448 - журнал пока на служебном английском); 2) одна пробная игровая сессия с Клементин.
Если после неё нет замечаний - можно объявлять версию 1.0.

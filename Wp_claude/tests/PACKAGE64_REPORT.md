# Package 64 report: the state below 0 HP asked, the Russian journal

Branch `Rework`. Owner text: "PACKAGE 64 — STATE BELOW 0 HP ASKED, RUSSIAN JOURNAL", owner answers 2026-12-15 (Q453
changed, Q448 yes). Classic stays a RELEASE CANDIDATE: nothing is called v1.0 (the owner declares it). P1 changes
engine mechanics (the HP per tick below 0 with no state chosen), so the FULL break_check ran once at the end; during the
work only the suites of the changed parts ran (owner test budget).

## Done
P1 - Q453 CHANGED («программа СПРАШИВАЕТ сразу»): any command that leaves HP below 0 with no state chosen (a hit, HP set
by hand, a tick with bleeding, a quick button) sets «при смерти» at once (`commands/base.py` `_negative_default`, in
dispatch) and the window asks «ХП ниже 0. Продолжаете сражаться (при смерти) или теряете сознание?» with «При смерти»
(default) / «Без сознания» (`app/negative_ask.py`, `MainWindow.ask_negative_state`). «Без сознания» runs
`set_negative_state` in the SAME undo step (one undo takes back the drop and the choice). No window or no answer (quiet
mode, tests, a closed box): «при смерти» with the warning «ХП ниже 0: состояние «при смерти» (−2 ХП за тик). Сменить
можно в строке «Ниже 0 ХП:» на вкладке «Бой»». «Стабилизирован» stays a later choice on the combat tab. Already below 0
and hit again: not asked again. Healed to 0 or more: cleared (as before). HP below 0 is never without a state: the
combat tab control has no «не выбрано» item while a state is set, `set_negative_state` with no state below 0 is refused
(«нужно состояние», warn-and-refuse like every refusal), an OLD file below 0 with no state ticks as dying (−2). The
tick takes −2 / −1 / 0 (dying / resting / stabilized). RULES/resources.md "Statuses at hp<0" [OWNER 2026-12-15].

P2 - Q448 YES («журнал по-русски»): every journal line is «<русское название команды>: <значения по именам>»
(`wp/app/journal_text.py`). One i18n key per command `journal.cmd.<command>` with placeholders (199 commands + undo /
redo = 201 keys, ru and en); values through the package 60 names (Сил, Лов, ..., resources, damage types, slots,
statuses, skills, rules); a command without its own text gets the Russian fallback «Действие: ...», never the English
id. `LogEntry.names` keeps the names of the records a command names (a removed item still reads «Предмет удалён:
Верёвка»); prices that are rule constants are written as numbers («Покупка: ... (−100 тренировки)»); old lines (before
this package) look names up in the open character. The Journal tab shows these lines with the time «15.12.2026 23:08»;
the text filter searches the Russian words. Undo / redo work and read «Отмена: Получен урон» / «Повтор: Получен урон».
Owner examples: «Получен урон: 3 (огонь)», «Произнесено заклинание: Sleep (круг 1, мана −1)» (spell names stay English,
Q445; the line goes on with what was paid, Q455). RULES/resources.md "Journal" [OWNER 2026-12-15].

## Numbers (tested, by hand from RULES)
- P1: HP 2, damage 5 -> HP −3, asked once; «Без сознания» -> resting; a tick -> −4. Quiet: dying with the warning, a
  tick -> −5. Healed to 1 -> no state. Resting at −3, damage 1 -> −4, not asked, still resting. One undo -> HP 2, no
  state. Bleeding 3 at HP 1, a tick -> −2, asked. HP set to −1 -> asked. Old file −3, no state, a tick -> −5.
- P2: every registered command has a text in ru and en; the Klementin Session walkthrough (50+ lines) and the FULL window
  walkthrough (tool `tests/walkthrough/journal_check.py`: 6336 journal lines, 57 commands): 0 lines with a Latin word
  outside the allowlist (spell names, proper names).

## Tests and breaks
All run in this session.
- During the work (owner test budget): only the suites of the changed parts: the new test_pkg64a (22 of 22) and test_p64
  (4 of 4, window), and the suites that touch the changed code (dispatch, statuses below 0, ticks, combat line, journal,
  Journal tab, i18n, ASCII, rule literals, module size, view contract: 79 suites, all pass after the fixes). Changed with
  the owner rule: test_pkg63a "p6-ticks" (no state below 0 is refused; an old file ticks as dying) and test_p63
  "negative-state" (no «не выбрано» item while a state is set). Regenerated: TRANSLATION_TODO.md
  (tools/i18n_report.py), ARCH/view_contract.md (tools/make_view_contract.py), tests/characters/clementine.json
  (make_clementine.py: its journal now keeps the names).
- End, run_all (once): suites 201, passed 200, failed 1: test_review_pack r-up-to-date (the review pack is a generated
  copy of RULES; the RULES/resources.md change made it stale). Regenerated with tools/make_review_pack.py;
  test_review_pack rerun: 6 of 6.
- FULL break_check (once, at the end, mechanics changed): entries 1154, caught 1154, missed 0 (every
  moved pattern was updated before the run; nothing to rerun).
  New: `Wp_claude/tests/breaks/pkg64.py` (22 entries, all caught in the full run). Moved before the run (this package's edits): p27-journal-stamp
  (the record line now passes the names), p35-journal-kind, p35-journal-newest (the filter now also searches words).
- Not run (not changed by this package): the button sweep of package 62. The window walkthrough ran inside
  journal_check.py (journal lines checked, the walkthrough steps passed).

## Changes to old rules
- RULES/resources.md "Statuses at hp<0": Q453 of package 63 («no state: no HP per tick») REPLACED by the owner line:
  asked at once, default «при смерти», never without a state.
- The Journal: lines were the command id and raw values (English); now Russian by name.
- Tests changed with the rules: test_pkg63a "p6-ticks", test_p63 "negative-state". Break entries moved:
  p27-journal-stamp, p35-journal-kind, p35-journal-newest. Fixture clementine.json regenerated.

## Assumptions
Q454 (a character DEAD at the drop is not asked; the state is set silently), Q455 (journal lines name more numbers than
the owner examples when there are any; spell names English; removed records by their stored name), Q456 (a race switch
at_negative_hp other than «dying», e.g. Azana confused: no state, no question, no HP per tick, as before: the race rule
says "instead of dying").

## Open questions (ids)
New: Q454, Q455, Q456. Closed: Q448, Q453 (word for word: ARCH/questions_archive.md "Closed in package 64";
ARCH/decision_log.md). All 51 open: QUESTIONS_RC.md (regenerated; «нужно ответить до игры» is empty).

## Screenshots (dark)
negative_ask_dark.png (the question «ХП ниже 0. Продолжаете сражаться (при смерти) или теряете сознание?», «При смерти»
default), journal_ru_dark.png (the Journal tab: Russian lines with dates), combat_negative_dark.png (updated: the
combat line without «не выбрано»).

## Готовы ли мы
Да, для игры Клементин в Классике. Оба ответа владельца 2026-12-15 встроены: когда ХП падают ниже 0, программа сразу
спрашивает «При смерти» или «Без сознания» (если окна нет - «при смерти» с предупреждением), и ниже 0 персонаж больше
никогда не остаётся без состояния; журнал теперь по-русски: каждая строка - название действия и значения по именам
(«Получен урон: 3 (огонь)»), отмена и повтор работают. Вопросов «нужно ответить до игры» не осталось (все 51 открытых -
«можно потом», три новых Q454-Q456 - допущения, как сейчас). Что осталось до 1.0 - решать тебе: одна пробная игровая
сессия с Клементин; если после неё нет замечаний - можно объявлять версию 1.0.

# Package 56 report: statuses - the window, the catalog, the spell status block, buffs, timers, aftermath

Branch `Rework`. Owner text: "PACKAGE 56 — STATUSES: WINDOW, CATALOG, SPELL STATUS BLOCK, BUFFS, TIMERS, AFTERMATH"
(owner design 2026-12-08). This package adds mechanics (the aftermath after the end of a status, the rounds of a spell
status), so the FULL break_check was run once at the end.

## Part 0: look (before the package)
1. **Statuses, buffs, effects**: ONE model already carried everything: `Status` (wp/core/effects.py) = buff = debuff:
   effects (target, value or formula, bonus type, condition, situational), a one-time part `one_shot` (OneShot:
   temp HP and resources, applied once by `combat_cmds._start`), `duration` (ticks / until end of combat / infinite /
   instant), `remaining`, `full_ticks`, charges, per-round cost, per-tick HP / dice, triggers, tags, held_by,
   `refresh_on_reuse`. Character.statuses is the container; commands `add_status`, `activate_status`,
   `set_status_duration`, `remove_status`, `delete_status`, `set_status_hidden`, `set_status_favorite`.
2. **Rounds / ticks**: the zero-initiative `tick` command (wp/core/tick.py + combat_cmds.tick): durations -1, an
   expired status becomes inactive (the entry stays), the combat round +1. No clock exists and none was added.
3. **Toggles (class abilities on / off)**: a class / own ability "on / off" is a feat that BROUGHT its own status
   (`Feat.brought` "statuses:<sid>", races.take_ability with source class:<id>; the own ability `add_own_ability`
   mode toggle). Switching it = activate_status / remove_status of that status (the statuses panel). Неостановимое
   чудовище is such a status (source class:volshebnik, effects incl. fast_healing 2 x max circle).
4. **Actives**: `ClassActive` (use_active: spend, drop_status, set_overload, add_status, ask / ask_adds).
5. **Quirks**: Quirk records with effects (not statuses). **Consumables**: `use_consumable` activates
   `Item.on_use_status`.
6. **A sheet number with a source**: every carrier's effects feed derived_view / sheet_targets; the Sources dialog
   names the carrier (D34).
7. **Prompts**: window.ask_int / ask_text (package 55, quiet answers for tests); the trigger reminder notes
   (TriggerNote with an action button) for "ask the player later".
8. **Catalog**: kind `statuses` was ONE file (statuses.json, 4 samples); feats / spells were folders.

**Which model carries the status of the window: the existing `Status` record in Character.statuses** (new fields:
kind, escape_dc, aftermath, aftermath_ask, own_source). The aftermath "ask" reuses the TriggerNote reminder
(action add_status); the round countdown is the existing tick; the one-time temp HP is the existing OneShot; the spell
duration formula is the existing formula engine (class_view.formula_value); the class toggle is the existing brought
status. No second system.

## Done
- **P1, data model** (commit "Package 56 P1/P2"): `Status.kind` ("" / buff / debuff / timer; a timer gives no bonus),
  `escape_dc` (text: an ability or a number; shown, never rolled), `aftermath` (a status id) + `aftermath_ask`
  (automatic / asked), `own_source`. A catalog status may carry `one_shot` ([{"resource": "temp_hp", "amount": 2}]) and
  `text`. **Aftermath** (wp/model/aftermath.py): commands/base.dispatch compares the statuses before / after EVERY
  command; a status that ended (the tick ran out, remove_status, set_status_duration 0, end of combat, a failed
  per-round payment, an active) applies its aftermath: automatic = switched on for its own duration, asked = a reminder
  "Закончился «X»: применить последствие «Y»?" with the button "Включить Y"; a deleted entry has none. The aftermath
  status comes from the sheet or the status catalog (added when needed). Item fields `aftermath` / `aftermath_ask`:
  the aftermath of a consumable comes when its status ends, or right after the use when it has none.
- **P2, status catalog** (same commit): `wp/catalog/data/statuses/` is a folder like feats: `core.json` (the old
  samples + the owner's example "Ярость (пример)": +4 Str, -2 AC, +2 temp HP once, 6 rounds, aftermath Утомлён) and
  `classic.json` (module classic, OGL, marked "Семя, автор заполнит"): Фланкирован, Ускорение, Запутан, Утомлён,
  Испуган, Ошеломлён, Невидимость, Замедление, Тошнота - only the numbers of the OGL text (Q409).
- **P3, the status window** (commit "Package 56 P3/P5"): menu Персонаж > "Окно статусов..." (wp/ui/status_window.py
  on the PageWindow; data wp/app/status_window.py). Switcher: Активные сейчас / Все статусы персонажа / Класс / Раса /
  Заклинания / Квирк / Предмет / Вручную / прочее / own sources ("Свой источник: Союзники") / Каталог статусов /
  Каталог заклинаний (статусы). Columns: name, kind, state (on, rounds left), escape DC, source. Buttons (only what
  the row allows): Вкл, Закончить, Раунды..., Применить к себе... (rounds typed, 0 = its own), Просто таймер...,
  На себя, Сохранить как источник..., Изменить... (short form statuses_own, also in play), Удалить. The hover of every
  row: source, kind, state / rounds left, escape DC, aftermath, the text, the effect lines.
- **P4, spell status block** (commit "Package 56 P4"): `Spell.status_block` = SpellStatus (name, text, kind buff /
  debuff, rounds formula, escape_dc, the catalog status giving the effects); in the spell forms (spells, spells_own:
  the table "Статусы заклинания") and the catalog entry (`status_block`, copied when the spell is taken). Seeded:
  Haste (buff, "level"), Entangle (debuff, "10 * level", escape "Сила или Мастер побега, КС заклинания"), Slow (debuff,
  "level"). Spells tab: the row button "Статусы" (only with a block): "На себя: X (N раундов)" for a buff, "Просто
  таймер: X (N раундов)" for every row (command `spell_status`); the spell hover lists "Статус: X (бафф, N раундов)",
  the escape DC and the text; the bottom button "Копировать описание" copies the description and the statuses.
- **P5, class toggle, consumable** (commit "Package 56 P3/P5"): the Class tab buttons "Вкл / выкл" and "Статус..."
  for an own on / off ability: the SAME status record as the window (one state, two places); the mode column shows
  "вкл / выкл, N раундов". Ended in the window = off in the Class tab. Неостановимое чудовище is listed under Класс in
  the window and keeps its fast healing (2 x circle = 6 at circle 3). The item forms have "Статус при использовании",
  "После окончания: статус", "Последствие: спросить".

## Numbers (tested, by hand from the owner text / RULES / OGL)
| case | expected |
|---|---|
| rage on (Str 10) | Str 14, AC -2, temp HP +2 once (still 2 after a tick), 6 rounds |
| rage started in round 1 | 5 ticks: on, 1 left, round 6; the 6th tick: off at round 7 |
| rage aftermath (automatic) | Утомлён on: Str 8, Dex 8 (mod -1: AC -1), the rage temp HP gone (0) |
| rage ended by hand | Утомлён on (automatic) |
| asked aftermath | a reminder add_status; Утомлён off until pressed; pressed: on, Str 8 |
| Haste on myself (spell, "level") | level 5: 5 rounds; level 1: 1 round; AC +1 (dodge), Ref +1 |
| Entangle as a timer (spell, "10 * level") | level 3: 30 rounds, kind timer, Dex 10 (no effect) |
| Запутан from the catalog, 3 rounds typed | Dex 6 (mod -2: AC -2), 3 rounds; again 5: the same entry, 5 rounds; 0 refused |
| consumable with a 2-round status + aftermath | Утомлён after the 2nd tick; no status: at once |
| Неостановимое чудовище (circle 3) from the window | source Класс; fast healing 6, 5 rounds |

## Tests and breaks
- `python Wp_claude/tests/run_all.py`: suites 178, passed 178, failed 0 (run in this session after the last code change).
- `python Wp_claude/tests/break_check.py` FULL run (package 56 adds engine mechanics: aftermath hook in dispatch,
  timer statuses without effects, one-time effects from the catalog, the consumable aftermath): entries 979, caught 976,
  missed 3 = moved patterns of old entries updated and rerun, each caught: p44-refresh-field (races.py STATUS_FIELDS
  gained the package 56 fields), p44-dice-view (container_view Entry gained status_kind), p54-meta-button (the row
  button filter gained the "status" button). Before that `break_check.py p56`: entries 23, caught 22 + p56-spell-rounds
  (stale pattern after the duration -> rounds rename) fixed and rerun, caught.
- Fixed during the run: D25 (wp/ui imported wp.core: the words now come from wp/app/status_window.py), D23 (a literal
  slice in sources()), the catalog count in ui/test_p39b (3423 -> 3433: + 9 seed statuses + the rage example), the
  review pack rebuilt after the RULES change.

## Changes to old rules
- None of the old numbers changed. New RULES sections (the package text is the consent): RULES/buffs.md "Status
  window", "Aftermath", "Spell status block".
- The status catalog moved from statuses.json to the folder statuses/ (same entries + the new ones).
- The topics of set_status_duration (now like remove_status: it may end a status and start its aftermath) and
  use_consumable ("all": the aftermath may change any number).

## Assumptions
Q402 (Haste Ref +1 untyped: dodge counts only for the AC here), Q403 (caster level = the character level in the
rounds formula), Q404 (the aftermath runs for its own duration; Утомлён until ended by hand), Q405 (own sources live
in the character file), Q406 (the aftermath names a sheet or shipped catalog status), Q407 (what a timer keeps), Q408
(the rage temp HP once, gone at the end), Q409 (seed numbers only from the OGL sheet numbers), Q410 (applied again =
new rounds, no copy), Q411 (the three seeded spells; the Class tab switches own abilities, catalog class statuses in
the window / panel / active). Q399, Q400, Q401 untouched.

## Open questions (ids)
New: Q402, Q403, Q404, Q405, Q406, Q407, Q408, Q409, Q410, Q411 (assumptions). Closed: none.

## Still open / not done
- No enemy list (by design): a debuff on enemies is a timer only.
- The other 2900 catalog spells have no status block (the author fills them); the seed statuses are "семя".
- The roadmap P53 (combat and tab details) is not started.

# Package 57 report: statuses follow-up, spell status data by a tool, spell coverage, enemy-side numbers

Branch `Rework`. Owner text: "PACKAGE 57 PROMPT" (statuses follow-up, spell status data circles 0-3 by a tool, spell
coverage of the classes, enemy-side numbers). Parts 1 and 4 change mechanics (the aftermath duration, the rounds-lasted
counter, the psionic import), so the FULL break_check was run once at the end.

## Part 0: look (before the package)
1. Status record: `wp/core/effects.py` `Status` (name, source, active, duration ticks / end_of_combat / infinite /
   instant, remaining, full_ticks, effects, one_shot, per-tick HP / dice, charges, cooldown, kind buff / debuff / timer,
   escape_dc, aftermath, aftermath_ask, own_source, group, hidden, favorite). No counter of the rounds a status lasted.
2. Aftermath hook: `wp/commands/base.dispatch` runs `wp/model/aftermath.after_end` after every command: a status active
   before and inactive after -> its aftermath (automatic = added and started; asked = a TriggerNote). The aftermath ran
   for ITS OWN duration (Утомлён: until ended by hand).
3. Own sources: the field `own_source` of a status in the CHARACTER file (package 56); not shared between characters.
4. Spell catalog fields: id, name, module, circle, school, mana_cost, description, classes, levels, casting_time,
   components, range, target, duration, save, sr, book, area, status_block (rows name, kind, rounds, escape_dc,
   status, text).
5. `spell_full.tsv` (the PF1 spell database, 93 columns): name, school, subschool, descriptor flags, spell_level and
   one column per class, casting_time, components, range, area / effect / targets, duration, saving_throw,
   spell_resistance, description, source. No effect data (bonus numbers are only in the description text).
6. Spells per class: the `classes` text of every entry; the table is below (Part 4).

## Done
- **Part 1 (Q404 closed).** `Status.rounds_lasted`: every zero-initiative tick adds 1 to every ACTIVE status (also the
  ones that are not counted down: until ended / end of combat); activation resets it. New status fields
  `aftermath_rule` (own / "rounds" N / "until_ended" / "lasted" x factor) and `aftermath_n` (N or the factor; 0 = the
  constant `tick.aftermath_lasted_factor` = 2). The rule lives on the source status, on an item that gives a status and
  on a catalog status (forms statuses, statuses_own, items, items_own; the catalog schema). `model/aftermath.rounds_of`.
  The status window hover shows the rule and the rounds lasted. "Ярость (пример)": aftermath Утомлён, rule x lasted 2
  (6 rounds -> 12, by hand after 3 -> 6). RULES/buffs.md "Aftermath" updated.
- **Part 2 (Q405 closed).** Own sources live in the user catalog of statuses shared by all characters (entries with the
  field `own_source` = the group name). "Сохранить как источник" writes a catalog entry (`catalog_add_entry`,
  `convert.entry_from_status`) and keeps the sheet status in the group; the window lists the catalog groups for every
  character. A character with a status whose own source is not in the catalog gets a warning on open
  (`status_window.own_source_missing`), never blocked. Migration: no character file with an own source exists (the user
  folder and the repo were searched), so no conversion code (D1); Q417.
- **Part 3 (tool).** Ready data looked for: the Foundry VTT PF1 buffs pack (72 buffs with changes) has no clear licence
  for the data file (GPLv3 code, OGL content, Community Use Policy) -> not imported (Q415). Built
  `Wp_claude/tools/build_spell_statuses.py` (+ `spell_status_ru.json`: 535 Russian status names, the mark, the save
  words): circles 0-3 -> buff 325, debuff 210, with effects 33 (catalog `statuses/spells_auto.json`), hand-made kept 6,
  no status 1019. Every generated row: made "auto", text "[авто, проверить] ...". Re-run = the same files; a block with
  any row not "auto" is never touched; `build_spells.py` keeps the status blocks on a rebuild. Hand-made: Mage Armor
  (AC +4 armor, 600 * level rounds), Shield (AC +4 shield, 10 * level rounds, Magic Missile immunity as text), Color
  Spray (debuff, Воля, text only); the three package 56 seeds stay. New OGL condition seeds: Shaken, Sickened, Dazzled,
  Blinded, Stunned. The catalog form keeps the column "made". RULES/catalog.md "Spell statuses by the tool".
- **Part 4.** `Wp_claude/tools/spell_coverage.py` (the table below). Druid, paladin, ranger lists checked: every
  circle of their class line is present (paladin / ranger circles 1-4, druid 0-9). Psion: the SRD 3.5 psionic powers
  (OGL 1.0a, Open Game Content; Product Identity words checked: none in the texts) imported by
  `Wp_claude/tools/build_psionics.py` -> `spells/psionic.json`, 287 powers, module psionics (label "Psionics (SRD 3.5,
  OGL)"), the discipline is the school (clairsentience 43, metacreativity 32, psychokinesis 39, psychometabolism 64,
  psychoportation 41, telepathy 68), circle = the lowest level (Q413), mana from the circle table (Q414). Licences in
  `spells/SOURCE.md`. The owner's class texts were not touched.
- **Part 5 (Q400 closed).** Хаос битвы: the button asks the failure margin, shows "1 + asked / 5" vulnerabilities;
  Облако цераномансии: asks "бонусы от самой уязвимости", shows level + that number (`ClassActive.ask_formula`,
  `ask_adds`); the formula is in the hover. Q416.
- **Part 6.** The "Ярость (пример)" text says its numbers are FIXED (the example of a level) and the player corrects
  them at level-up.

## Numbers (tested, by hand from RULES and the owner text)
| case | expected | test |
|---|---|---|
| rage 6 rounds, aftermath x lasted 2 | Утомлён 12 rounds | model/test_pkg57a lasted-6 |
| rage ended by hand after 3 rounds | Утомлён 6 rounds | test_pkg57a by-hand-3 |
| rage ended before any tick | no aftermath (Q412) | test_pkg57a zero |
| Mage Armor, level 3 | 1800 rounds, AC +4 (with Shield +8) | model/test_pkg57b mage-armor |
| Bull's Strength, level 5 | 50 rounds, Str 10 -> 14 | test_pkg57b |
| Хаос битвы, margin 0 / 4 / 7 / 10 | 1 / 1 / 2 / 3 | test_pkg57a chaos |
| Облако цераномансии, level 4, typed 2 / none | 6 / 4 | test_pkg57a cloud |
| psionic powers | 287; Mind Thrust telepathy, circle 1, 1 pp | model/test_pkg57c |

## Spells per class and circle (catalog, `python Wp_claude/tools/spell_coverage.py`)
| class | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | total |
|---|---|---|---|---|---|---|---|---|---|---|---|
| sorcerer/wizard | 35 | 236 | 310 | 309 | 269 | 224 | 152 | 128 | 79 | 71 | 1813 |
| cleric/oracle | 18 | 149 | 206 | 185 | 150 | 127 | 96 | 58 | 53 | 37 | 1079 |
| druid | 16 | 117 | 157 | 132 | 99 | 71 | 60 | 33 | 30 | 27 | 742 |
| paladin | 0 | 86 | 76 | 61 | 58 | 0 | 0 | 0 | 0 | 0 | 281 |
| ranger | 0 | 114 | 113 | 97 | 44 | 0 | 0 | 0 | 0 | 0 | 368 |
| bard | 25 | 173 | 228 | 162 | 110 | 70 | 67 | 0 | 0 | 0 | 835 |
| inquisitor | 16 | 124 | 153 | 132 | 101 | 56 | 51 | 0 | 0 | 0 | 633 |
| alchemist | 0 | 68 | 107 | 84 | 61 | 39 | 33 | 0 | 0 | 0 | 392 |
| magus | 17 | 94 | 101 | 93 | 65 | 45 | 44 | 0 | 0 | 0 | 459 |
| witch | 16 | 162 | 221 | 211 | 164 | 128 | 92 | 75 | 51 | 38 | 1158 |
| summoner | 12 | 53 | 67 | 73 | 46 | 36 | 42 | 0 | 0 | 0 | 329 |
| psion/wilder (package 57) | 0 | 66 | 52 | 37 | 38 | 26 | 22 | 16 | 14 | 16 | 287 |

Other class lines (totals): antipaladin 267, bloodrager 309, shaman 601, psychic 1100, medium 384, mesmerist 563,
occultist 654, spiritualist 406; small groups (skald 4, adept 9 ...). The catalog circle is the LOWEST class level of a
spell, so a spell of another class can sit lower than its paladin / ranger / druid level (the tool prints both counts).

Review list of the generated statuses: `Wp_claude/tools/spell_status_review.md`.

## Tests and breaks
- `python Wp_claude/tests/run_all.py`: suites 182, passed 182, failed 0 (the last run, after the count fixes; one
  later change: test_pkg57a got the case until-after-timed, that suite run alone: 10 / 10).
- `python Wp_claude/tests/break_check.py` FULL run (Parts 1 and 4 change mechanics): entries 998, caught 973,
  missed 25. 24 of them were not applied because 5 suites still failed on the clean copy when the run started (catalog
  counts, the module list; fixed afterwards) -> rerun of those 24: caught 24. A real miss: p57-until-ended (no test had a
  timed aftermath status on the sheet) -> new case test_pkg57a until-after-timed, rerun: caught. Moved patterns updated
  before the run: core status-inactive-ticks, pkg55 p55-rain-asked, pkg56 p56-consumable-aftermath. New:
  breaks/pkg57.py (19 entries).
- New suites: model/test_pkg57a (10), test_pkg57b (9), test_pkg57c (4), app/test_p57 (4). Changed expectations: catalog
  counts +327 (287 psionic powers, 5 conditions, 2 hand-made statuses, 33 tool statuses; test_pkg39b, test_pkg46b,
  test_pkg53a, ui/test_p39b), the new module psionics in the module lists, test_pkg56a / ui/test_p56 tick once before
  ending the rage (0 rounds lasted = no aftermath).
- `python Wp_claude/tools/make_view_contract.py` re-run: ARCH/view_contract.md unchanged (no view changed its
  fields); the review pack and TRANSLATION_TODO.md rebuilt.
- Screenshots (dark): `ui_shots/status_window_catalog_dark.png` (the catalog groups), `ui_shots/catalog_dark.png`
  (the module Psionics).

## Changes to old rules
- The aftermath of a status that lasted 0 rounds under the rule "x lasted" is not applied (Q412); package 56 applied it
  always.
- Own sources moved from the character file to the shared user catalog (Q405).
- Items and catalog statuses got the aftermath rule fields (Q419).

## Assumptions
Q412-Q419 (OPEN_QUESTIONS.md).

## Open questions (ids)
New: Q412, Q413, Q414, Q415, Q416, Q417, Q418, Q419. Closed: Q400, Q404, Q405 (ARCH/decision_log.md,
ARCH/questions_archive.md).

## Still open / not done
- The Russian texts of the 287 psionic powers and of the OGL statuses (TRANSLATION_TODO; the Russian package).
- The 535 generated status blocks wait for the owner check (the review list); circles 4-9 have no status blocks.

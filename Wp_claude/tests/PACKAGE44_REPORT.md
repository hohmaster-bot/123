# Package 44 report - bulk-confirmed assumptions archived, Q117 / Q286 owner decisions, status damage dice, the derived_view split, the skill family sub-skill

Parts P1-P5; one section per part under each fixed heading. Owner away: choices not in RULES / UI_WISHES / the package
text are written as open questions (Q330 and later).

## Done
- P1 (archive the confirmed assumptions, owner decision 1):
  - 176 entries moved word for word from OPEN_QUESTIONS.md to the END of ARCH/questions_archive.md under the heading
    "Confirmed by the owner in bulk 2026-12-06 (may be revised on request)": the 174 "as is" ids of the package 43
    grouped table minus Q117 and Q286 (decided in P2), plus Q326-Q329. Each got one added line
    "status: confirmed in bulk"; Q152, Q206, Q268, Q269 got "status: obsolete, package 40".
  - OPEN_QUESTIONS.md keeps the 13 still open entries (Q102, Q105, Q117, Q150, Q286, Q303, Q309, Q313, Q314, Q315,
    Q317, Q321, Q323) and a one-line pointer to the archive heading.
  - CLAUDE.md: the archive is not read in normal work; an entry is found by id only when the owner asks.
- P2 (the derived_view split; owner decisions 3 and 2):
  - wp/model/derived_view.py (478 lines) -> the item part (picks, works, worn / held lists, ItemView, item_view,
    armor / shield / touch values, proficiency, item_effects) moved to the new wp/model/item_view.py (204 lines;
    206 after P2); derived_view (now 293 lines) re-exports every name; no behaviour change, all hand numbers unchanged (own commit).
  - Decision 3 (Q117): new Item.base_buff (catalog field, schema, item form field "Бафф базы"); only a base buff at
    the base gives its acting tab (sheet_numbers.base_buffs, used by the item effects and the blocks); weapons, armor,
    activated and slot items at the base give nothing. The shipped sample item "Strong" (10 base slots, +2 Str,
    base_buff) added to the items catalog. Old files: an item without the flag is not a base buff.
  - Decision 2 (Q286): new Status.refresh_on_reuse (race data, statuses catalog schema, status form field);
    activate_status / the trigger action on an ACTIVE status with the flag starts it again (full duration, no stack,
    temp HP up to the amount); Heavy swing and Dragon tail: full_ticks 2 + the flag, texts updated; the existing
    On / Off button of the status (remove_status) is the remove button.
  - Tests: new model/test_pkg44a (12 cases, hand numbers); test_races37 heavy-swing / rahim-tail / plain-again moved
    to decision 2; test_pkg16b Strong gets the flag; catalog counts 290 -> 291 (test_pkg39b, ui/test_p39b,
    test_catalogs). Breaks: 10 new (p44-base-*, p44-refresh-*, p44-swing-ticks, p44-tail-ticks); p21-ilvl-dropped and
    p37-race-source-ref retargeted to the new line.
- P3 (status damage dice, owner decision 4):
  - New wp/core/dice.py: parse / validate the dice text, roll through ONE injectable random source (dice.using(source)
    takes any object with randint: a fake roller or random.Random(seed)), the journal line.
  - New Status.per_tick_dice (statuses catalog field of the new schema type "dice", race data, the status form field
    "Кости урона за тик"); add_status and edit_entry refuse a bad text (reason bad_dice, Russian and English text).
  - The tick (wp/core/tick.py) rolls the dice of every ACTING status once and adds the roll to its fixed per_tick_hp
    as one damage item: the same favourable order, the same reductions (Reductions) and temp HP first;
    TickReport.rolls -> the journal result "dice" ("bleeding 1d4 = 3 (3)"); undo restores (Session undo).
  - The statuses view (container entry) gives per_tick_dice; the status hover shows "Урон за тик: 1d4".
  - Tests: new model/test_pkg44b (16 cases, a fake roller) and ui/test_p44c (hover, form field, refusal). Breaks: 9
    new (p44-dice-*); p30-status-note and p44-refresh-field retargeted.
- P4 (the skill family sub-skill, owner decision 5):
  - wp/app/ui_data.needs_sub (a skills catalog entry with param); the catalog window Add / Buy of such an entry asks
    the sub-skill name (window.ask_text, Russian / English texts) and passes it as `sub` to catalog_add /
    catalog_buy (the core already refused a family without a name); catalog_offer dry-runs a family with a probe name,
    so its buttons are not greyed.
  - Tests: new ui/test_p44d (Add asks; refused without a name; air + water = two sub-skills; the same name twice
    refused; Buy asks too; only a family asks). Breaks: 3 new (p44-sub-*); p39-ui-take retargeted.
- P5 (docs): Q117 and Q286 moved word for word to ARCH/questions_archive.md "Moved in package 44"; decision_log: the
  bulk confirmation, Q117 and Q286 closed; D44 (the status damage dice, Item.base_buff, Status.refresh_on_reuse);
  ARCH/history.md, ROADMAP.md (the status dice no longer a future item; the derived_view split done), STATUS.md;
  TRANSLATION_TODO.md regenerated (tools/i18n_report.py: the new catalog field labels catalog.field.base_buff /
  refresh_on_reuse / per_tick_dice wait for a Russian text), the view contract regenerated (unchanged: the new
  fields are inside nested records), the review pack rebuilt. No screenshots: the UI changes are a form field, a
  hover line and a standard text dialog (checked by ui/test_p44c, test_p44d).

## Tests and breaks
- P1: run_all: suites 145, passed 145, failed 0. break_check: no entry changed (docs only; none run).
- P2: run_all: suites 146, passed 146, failed 0. break_check p44 + p37-data-tail: entries 11, caught 11, missed 0;
  the entries of every changed suite (races37, pkg39b, p39b, catalogs, pkg16b, i18n) and the two retargeted:
  entries 62, caught 62, missed 0 (plus p21-ilvl / p37-race-source alone: 2 caught).
- P3: run_all: suites 148, passed 148, failed 0. break_check p44-dice + p30-status-note + p44-refresh-field: entries
  11, caught 11, missed 0.
- P4: run_all: suites 149, passed 149, failed 0. break_check p44-sub + p39-ui-take: entries 4, caught 4, missed 0.
- P5: run_all: suites 149, passed 149, failed 0 (docs only).
- Final (the whole package): run_all: suites 149, passed 149, failed 0. break_check (full run, once at the end,
  Q314): entries 734, caught 734, missed 0.

## Changes to old rules
- P1: none (docs only).
- P2 (consent: the package text): RULES/gear.md "Base contents": only base buffs give bonuses at the base (was:
  every item at the base gave its acting tab, Q117); RULES/races.md: Heavy swing / Dragon tail last 2 ticks, removed
  by hand, refresh on reuse (was: one tick, a second use refused, Q286); RULES/buffs.md "Duration kinds": the refresh
  on reuse flag. ARCH/mechanisms.md "Item activation tabs", "Statuses and ticks".
- P3 (consent: the package text): RULES/combat.md "Dice: who rolls": the status damage dice are built (was: "not
  built yet"); ARCH/mechanisms.md "Statuses and ticks".
- P4: none (RULES/skills.md already says a family asks the sub-skill name on adding); ARCH/mechanisms.md "Catalog
  kinds sources Buy Add packs".
- P5: none (docs: decision_log, D44, archive).

## Assumptions
- P1: none new. The set moved = the ids of the package 43 grouped table (its 174) - Q117 - Q286 + Q326-Q329 = 176.
- P2: Q330 (the sample Strong was added: no such shipped item existed; a base buff gives its acting tab and its
  block effects; the reuse pays a charge if any and applies the one-shot again, temp HP by the Q23 non-stacking rule;
  the On / Off button is the remove button).
- P3: Q331 (the dice text forms; total >= 0; dice + fixed = one damage; only acting statuses roll; the roll lives in
  the journal only; the hover shows the text, the Sources dialog nothing new; unseeded random unless a test sets one).
- P4: Q332 (the dialog on the click, the probe dry run, the name trimmed, empty -> refused, Buy still refused for a
  skill: no catalog price).
- P5: none new.

## Open questions (ids)
- P1: none new. OPEN_QUESTIONS.md size: before 57308 bytes, 189 entries; after P1 7159 bytes, 13 entries.
  ARCH/questions_archive.md: 5553 -> 61220 bytes.
- P2: new Q330; Q117 and Q286 decided by the owner (closed in P5).
- P3: new Q331.
- P4: new Q332.
- P5: closed Q117 (owner decision 3) and Q286 (owner decision 2), moved to ARCH/questions_archive.md; new in the
  package: Q330, Q331, Q332.

### OPEN_QUESTIONS.md size before / after
| file | bytes before | bytes after | entries before | entries after |
|---|---|---|---|---|
| OPEN_QUESTIONS.md | 57308 | 8866 | 189 | 14 |
| ARCH/questions_archive.md | 5553 | 61732 | 9 sections | + 2 sections (bulk 176, package 44 2) |

Open now (14): Q102, Q105, Q150, Q303, Q309, Q313, Q314, Q315, Q317, Q321, Q323, Q330, Q331, Q332.
